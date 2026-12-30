#!/usr/bin/env python3
"""Read-only HA registry summary; compatible with the existing sensor's keys.

Run in HA Core's command_line environment (PyYAML is part of Home Assistant).
Optionally omit the potentially large live REST request with --no-live.
"""
from __future__ import annotations

import argparse
from collections import Counter
import json
import os
from pathlib import Path
import urllib.error
import urllib.request

REGISTRY_DIR = Path("/config/.storage")
SECRETS_FILE = Path("/config/secrets.yaml")
SECRET_NAME = "ha_llat"
HA_URL = "http://127.0.0.1:8123/api"


def sorted_counter(counter):
    return dict(sorted(counter.items(), key=lambda pair: (-pair[1], pair[0])))


def registry_rows(root, filename, key):
    with (root / filename).open(encoding="utf-8") as fp:
        obj = json.load(fp)
    rows = obj.get("data", {}).get(key) if isinstance(obj, dict) and isinstance(obj.get("data"), dict) else None
    if not isinstance(rows, list) or not all(isinstance(row, dict) for row in rows):
        raise ValueError(f"Invalid {key} registry")
    return rows


def load_secret(path, name):
    # Use a proper YAML loader so quoted tokens and comments are handled.
    # Never print parsing exceptions from secrets.yaml; they may include its contents.
    try:
        import yaml
        with path.open(encoding="utf-8") as fp:
            data = yaml.safe_load(fp)
        token = data.get(name) if isinstance(data, dict) else None
        if isinstance(token, str) and token.strip():
            return token.strip(), ""
        return None, "Required API token is absent"
    except ImportError:
        return None, "PyYAML missing; run in HA Core or install PyYAML for this tool"
    except (OSError, ValueError, TypeError):
        return None, "Cannot read API token from secrets"
    except Exception:
        return None, "Cannot parse secrets YAML"


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def fetch_states(token, url):
    req = urllib.request.Request(
        url.rstrip("/") + "/states",
        headers={"Authorization": "Bearer " + token, "Accept": "application/json"},
    )
    with urllib.request.build_opener(NoRedirect).open(req, timeout=20) as response:
        rows = json.load(response)
    if not isinstance(rows, list) or not rows:
        raise ValueError("Live state response is empty or invalid")
    states = {}
    for item in rows:
        if not isinstance(item, dict) or not isinstance(item.get("entity_id"), str) or not isinstance(item.get("state"), str):
            raise ValueError("Malformed live state object")
        entity_id = item["entity_id"]
        if not entity_id or entity_id in states:
            raise ValueError("Invalid or repeated live entity ID")
        states[entity_id] = item["state"]
    return states


def safe_error(exc):
    # Keep errors useful but do not disclose URLs, token values, response bodies,
    # secret-file parser messages, or the full paths of files on disk.
    if isinstance(exc, urllib.error.HTTPError):
        return f"HTTP {exc.code}"
    if isinstance(exc, FileNotFoundError):
        return "File not found"
    if isinstance(exc, PermissionError):
        return "Permission denied"
    if isinstance(exc, json.JSONDecodeError):
        return "Invalid JSON"
    if isinstance(exc, TimeoutError):
        return "Request timed out"
    if isinstance(exc, urllib.error.URLError):
        return "API connection failed"
    if isinstance(exc, ValueError):
        return "Unexpected data format"
    return type(exc).__name__


def collect(root, secrets_file, secret_name, api_url, no_live=False, fetch=fetch_states):
    try:
        entities = registry_rows(root, "core.entity_registry", "entities")
        ids = [e.get("entity_id") for e in entities]
        if not all(isinstance(e, str) and "." in e for e in ids) or len(set(ids)) != len(ids):
            raise ValueError("Invalid registry entity IDs")
    except Exception as exc:
        return {"schema_version": 2, "state": 0, "registry_ok": False,
                "error": "Entity registry: " + safe_error(exc), "live_states_ok": False,
                "device_registry_ok": False, "area_registry_ok": False, "label_registry_ok": False,
                "live_state_error": "Entity registry unavailable"}

    registries = {}
    errors = {}
    for key, filename in (("devices", "core.device_registry"),
                          ("areas", "core.area_registry"),
                          ("labels", "core.label_registry")):
        try:
            registries[key] = registry_rows(root, filename, key)
        except Exception as exc:
            registries[key] = None
            errors[key] = safe_error(exc)

    devices = registries["devices"]
    areas = registries["areas"]
    labels = registries["labels"]
    device_areas = {d.get("id"): d.get("area_id") for d in devices if d.get("id")} if devices is not None else None

    live = None
    live_error = ""
    if no_live:
        live_error = "Live-state collection disabled"
    else:
        token = os.environ.get("HA_REGISTRY_TOKEN")
        if not token:
            token, live_error = load_secret(secrets_file, secret_name)
        if token:
            try:
                live = fetch(token, api_url)
                if not isinstance(live, dict) or not live:
                    raise ValueError("Invalid live state mapping")
                live_error = ""
            except Exception as exc:
                live = None
                live_error = safe_error(exc)

    integrations, enabled, disabled, hidden = Counter(), Counter(), Counter(), Counter()
    domains, enabled_domains, disabled_domains = Counter(), Counter(), Counter()
    disabled_reasons = Counter()
    unavailable, unknown = Counter(), Counter()
    enabled_entities = disabled_entities = hidden_entities = 0
    without_device = without_unique_id = without_area = without_effective_area = labelled = 0
    enabled_with_state = enabled_without_state = 0

    for entity in entities:
        entity_id = entity["entity_id"]
        platform = str(entity.get("platform") or "unknown")
        domain = entity_id.split(".", 1)[0]
        integrations[platform] += 1
        domains[domain] += 1
        why = entity.get("disabled_by")
        if why is not None:
            disabled_entities += 1
            disabled[platform] += 1
            disabled_domains[domain] += 1
            disabled_reasons[str(why)] += 1
        else:
            enabled_entities += 1
            enabled[platform] += 1
            enabled_domains[domain] += 1
            if live is not None:
                if entity_id not in live:
                    enabled_without_state += 1
                else:
                    enabled_with_state += 1
                    if live[entity_id] == "unavailable":
                        unavailable[platform] += 1
                    elif live[entity_id] == "unknown":
                        unknown[platform] += 1
        if entity.get("hidden_by") is not None:
            hidden_entities += 1
            hidden[platform] += 1
        if not entity.get("device_id"):
            without_device += 1
        if not entity.get("unique_id"):
            without_unique_id += 1
        if not entity.get("area_id"):
            without_area += 1
            if device_areas is not None and not device_areas.get(entity.get("device_id")):
                without_effective_area += 1
        if entity.get("labels"):
            labelled += 1

    return {
        "schema_version": 2,
        # Preserve the original sensor state: number of distinct entity platforms.
        "state": len(integrations),
        "error": "",
        "registry_ok": True,
        "device_registry_ok": devices is not None,
        "area_registry_ok": areas is not None,
        "label_registry_ok": labels is not None,
        "registry_errors": errors,
        "live_states_ok": live is not None,
        "live_state_error": live_error,
        "total_integrations": len(integrations),
        "total_entities": len(entities),
        "enabled_entities": enabled_entities,
        "disabled_entities": disabled_entities,
        "hidden_entities": hidden_entities,
        "unavailable_entities": sum(unavailable.values()) if live is not None else None,
        "unknown_entities": sum(unknown.values()) if live is not None else None,
        "enabled_entities_with_state": enabled_with_state if live is not None else None,
        "enabled_entities_without_state": enabled_without_state if live is not None else None,
        "total_live_entities": len(live) if live is not None else None,
        "live_unregistered_entities": len(set(live) - set(ids)) if live is not None else None,
        "total_devices": len(devices) if devices is not None else None,
        "disabled_devices": sum(d.get("disabled_by") is not None for d in devices) if devices is not None else None,
        "total_areas": len(areas) if areas is not None else None,
        "total_labels": len(labels) if labels is not None else None,
        "labelled_entities": labelled,
        "entities_without_device": without_device,
        "entities_without_unique_id": without_unique_id,
        "entities_without_area": without_area,
        "entities_without_effective_area": without_effective_area if device_areas is not None else None,
        "integration_counts": sorted_counter(integrations),
        "enabled_counts": sorted_counter(enabled),
        "disabled_counts": sorted_counter(disabled),
        "hidden_counts": sorted_counter(hidden),
        "disabled_reason_counts": sorted_counter(disabled_reasons),
        "unavailable_counts": sorted_counter(unavailable) if live is not None else None,
        "unknown_counts": sorted_counter(unknown) if live is not None else None,
        "domain_counts": sorted_counter(domains),
        "enabled_domain_counts": sorted_counter(enabled_domains),
        "disabled_domain_counts": sorted_counter(disabled_domains),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--registry-dir", type=Path, default=REGISTRY_DIR)
    parser.add_argument("--secrets-file", type=Path, default=SECRETS_FILE)
    parser.add_argument("--secret-name", default=SECRET_NAME)
    parser.add_argument("--api-url", default=HA_URL)
    parser.add_argument("--no-live", action="store_true", help="Skip the full REST states scan")
    args = parser.parse_args()
    result = collect(args.registry_dir, args.secrets_file, args.secret_name, args.api_url, args.no_live)
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
