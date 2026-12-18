"""Replacing the references to one entity by another: pure rewriting and read-only discovery.

Housekeeper only replaces what it can recognise exactly: a string that *is* the old entity ID
(or a key of a mapping, or one item of a comma-separated list of entity IDs). Templates that
merely mention the old ID are never rewritten; they are reported so that the person can adjust
them by hand. Nothing here writes; the write functions live in ``cleanup_exec``.
"""

from __future__ import annotations

import copy
import hashlib
import json
import re
from collections.abc import Mapping
from pathlib import Path
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from homeassistant.util.yaml import dump, load_yaml

from .cleanup import USAGE_RELATIONS, registry_fingerprint
from .const import MAX_FILE_BACKUP, MAX_PLAN_SNAPSHOTS
from .dashboard_analysis import HELPER_DOMAINS
from .service_check import SERVICE_KEYS, SERVICE_SHAPE, SKIPPED_KEYS

MAX_LISTED = 50  # changes and mentions kept per source in a plan; totals stay exact
YAML_FILES = {"automation": "automations.yaml", "script": "scripts.yaml", "scene": "scenes.yaml"}
ENERGY_PARTS = ("energy_sources", "device_consumption", "device_consumption_water")
# Targets that are plain identifiers and are replaced only under the key that names them.
ID_KEYS = {"area": "area_id", "floor": "floor_id", "label": "label_id"}
_ENTITY_ID = re.compile(r"^[a-z0-9_]+\.[a-z0-9_]+$")
_TAGS = re.compile(r"!\s*(secret|include\w*|env_var)\b")


class SourceError(Exception):
    """A configuration cannot be rewritten safely; the message is a reason code."""


def mentions(text: str, entity_id: str) -> bool:
    """Whether ``text`` contains ``entity_id`` as a whole word."""
    return re.search(rf"(?<![\w.]){re.escape(entity_id)}(?![\w])", text) is not None


def rewrite_id(
    value: Any, old: str, new: str, key: str
) -> tuple[Any, list[dict[str, str]], list[str]]:
    """Return ``value`` with the identifier ``old`` replaced by ``new`` where it stands under ``key``.

    An area, a floor or a label is a plain identifier that any text could equal, so only the value of the key
    that names it (alone, in a list or in a comma-separated text) is replaced; templates are never touched.
    """
    changes: list[dict[str, str]] = []

    def walk(node: Any, path: str) -> Any:
        if isinstance(node, Mapping):
            result: dict[Any, Any] = {}
            for name, child in node.items():
                child_path = f"{path}/{name}" if path else str(name)
                if name == key and isinstance(child, str) and "{{" not in child:
                    tokens = [token.strip() for token in child.split(",")]
                    if old in tokens:
                        rest = [new if token == old else token for token in tokens]
                        joined = ", ".join(dict.fromkeys(rest)) if "," in child else new
                        changes.append({"location": child_path, "from": child, "to": joined})
                        result[name] = joined
                        continue
                if name == key and isinstance(child, list) and old in child:
                    rest = list(dict.fromkeys(new if token == old else token for token in child))
                    changes.append(
                        {"location": child_path, "from": json.dumps(child), "to": json.dumps(rest)}
                    )
                    result[name] = rest
                    continue
                result[name] = walk(child, child_path)
            return result
        if isinstance(node, list):
            return [
                walk(child, f"{path}/{index}" if path else str(index))
                for index, child in enumerate(node)
            ]
        return node

    return walk(value, ""), changes, []


def rewrite_action(value: Any, old: str, new: str) -> tuple[Any, list[dict[str, str]], list[str]]:
    """Return ``value`` with the called action ``old`` replaced by ``new``.

    Only the key that calls an action is rewritten; content (``data``, ``target``, ``variables``) never is.
    A call inside content (a popup keeps whole cards there), a template that names the old action and a
    blueprint input that is it are reported for the person.
    """
    changes: list[dict[str, str]] = []
    manual: list[str] = []

    def walk(node: Any, path: str, content: bool, blueprint: bool) -> Any:
        if isinstance(node, str):
            template = any(mark in node for mark in ("{{", "{%", "[[[")) and mentions(node, old)
            if template or (blueprint and node == old):
                manual.append(path)
            return node
        if isinstance(node, Mapping):
            result: dict[Any, Any] = {}
            for key, child in node.items():
                child_path = f"{path}/{key}" if path else str(key)
                if key in SERVICE_KEYS and child == old:
                    if content:
                        manual.append(child_path)
                        result[key] = child
                    else:
                        changes.append({"location": child_path, "from": old, "to": new})
                        result[key] = new
                    continue
                result[key] = walk(
                    child,
                    child_path,
                    content or key in SKIPPED_KEYS,
                    blueprint or key == "use_blueprint",
                )
            return result
        if isinstance(node, list):
            return [
                walk(child, f"{path}/{index}" if path else str(index), content, blueprint)
                for index, child in enumerate(node)
            ]
        return node

    return walk(value, "", False, False), changes, manual


def rewrite(
    value: Any, old: str, new: str, target_kind: str = "entity"
) -> tuple[Any, list[dict[str, str]], list[str]]:
    """Return ``value`` with ``old`` replaced by ``new``, the changes made and the manual mentions.

    The input is never modified. Changes are ``{"location", "from", "to"}``; manual mentions are
    the locations of templates that contain the old ID.
    """
    if target_kind in ID_KEYS:
        return rewrite_id(value, old, new, ID_KEYS[target_kind])
    if target_kind == "action":
        return rewrite_action(value, old, new)
    changes: list[dict[str, str]] = []
    manual: list[str] = []

    def change(path: str, before: str, after: str) -> None:
        changes.append({"location": path, "from": before, "to": after})

    def walk(node: Any, path: str) -> Any:
        if isinstance(node, str):
            if node == old:
                change(path, old, new)
                return new
            if "," in node:
                tokens = [token.strip() for token in node.split(",")]
                if old in tokens and all(_ENTITY_ID.match(token) for token in tokens):
                    joined = ", ".join(new if token == old else token for token in tokens)
                    change(path, node, joined)
                    return joined
            if ("{{" in node or "{%" in node) and mentions(node, old):
                manual.append(path)
            return node
        if isinstance(node, Mapping):
            result: dict[Any, Any] = {}
            for key, child in node.items():
                child_path = f"{path}/{key}" if path else str(key)
                new_key = key
                if key == old:
                    if new in node:
                        manual.append(child_path)  # the new ID is already a key: do not merge
                    else:
                        new_key = new
                        change(child_path, old, new)
                result[new_key] = walk(child, child_path)
            return result
        if isinstance(node, list):
            return [
                walk(child, f"{path}/{index}" if path else str(index))
                for index, child in enumerate(node)
            ]
        return node

    return walk(value, ""), changes, manual


def text_hash(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()[:16]


def yaml_hash(item: Any) -> str:
    """Hash of a YAML item as it would be written; stable across a write and a reload."""
    return text_hash(dump(item))


def json_hash(item: Any) -> str:
    return text_hash(json.dumps(item, sort_keys=True, default=str))


def load_file(path: str) -> tuple[Any, str]:
    """Blocking: parse a YAML file and return its text too, to look for tags."""
    text = Path(path).read_text(encoding="utf-8")
    if has_tags(text):  # parsing would resolve secrets and includes, and a write would keep that
        raise SourceError("yaml_uses_tags")
    return load_yaml(path), text


def has_tags(text: str) -> bool:
    """Whether a YAML file uses ``!secret`` or ``!include``: writing it back would resolve them."""
    return _TAGS.search(text) is not None


def find_yaml_item(kind: str, data: Any, ref: str) -> Any | None:
    """Locate one automation, script or scene in the parsed file."""
    if kind == "script":
        return data.get(ref) if isinstance(data, Mapping) else None
    if not isinstance(data, list):
        return None
    return next((i for i in data if isinstance(i, Mapping) and str(i.get("id")) == str(ref)), None)


def _energy_item(preferences: Mapping[str, Any] | None) -> dict[str, Any]:
    return {key: preferences[key] for key in ENERGY_PARTS if preferences and key in preferences}


def _person_store(hass: HomeAssistant) -> Any:
    """The persons made in the user interface. Home Assistant offers no other way to change them."""
    return hass.data["person"][1]


def _load_person(hass: HomeAssistant, entity_id: str) -> dict[str, Any]:
    """The device trackers of a person; nothing else of it is read. One from YAML is not editable."""
    state = hass.states.get(entity_id)
    if state is not None and state.attributes.get("editable") is False:
        raise SourceError("person_yaml")
    try:
        ref = state.attributes["id"] if state else None
        person = next(p for p in _person_store(hass).async_items() if p["id"] == ref)
        item = {"device_trackers": list(person["device_trackers"])}
    except Exception as err:
        raise SourceError("not_editable") from err
    return {"format": "person", "ref": ref, "item": item, "hash": json_hash(item)}


async def write_person(hass: HomeAssistant, ref: str, item: dict[str, Any]) -> None:
    """Set the device trackers of a person; one that was there already is not listed twice."""
    trackers = list(dict.fromkeys(item["device_trackers"]))
    await _person_store(hass).async_update_item(ref, {"device_trackers": trackers})


async def load_source(
    hass: HomeAssistant, snapshot: dict[str, Any], source_key: str
) -> dict[str, Any]:
    """Read the configuration behind one source of references, or raise ``SourceError``.

    The result holds everything needed to rewrite and later write it back: ``item`` (the
    current configuration), ``hash`` and, for files, ``path`` and ``ref``.
    """
    kind, _, ident = source_key.partition(":")
    objects = {(o["object_type"], o["object_id"]): o for o in snapshot["objects"]}
    obj = objects.get((kind, ident))
    base = {
        "source": source_key,
        "type": kind,
        "id": ident,
        "name": (obj or {}).get("name") or ident,
    }
    if kind in YAML_FILES:
        ref = {
            "automation": (obj or {}).get("automation_id"),
            "script": ident.split(".", 1)[1] if "." in ident else None,
            "scene": (obj or {}).get("scene_id"),
        }[kind]
        if not ref:
            raise SourceError("not_in_yaml")
        path = hass.config.path(YAML_FILES[kind])
        try:
            data, text = await hass.async_add_executor_job(load_file, path)
        except SourceError:
            raise
        except Exception as err:  # missing file, unreadable or invalid YAML
            raise SourceError("not_in_yaml") from err
        item = find_yaml_item(kind, data, str(ref))
        if item is None:
            raise SourceError("not_in_yaml")
        return {
            **base,
            "format": "yaml",
            "path": path,
            "ref": str(ref),
            "item": item,
            "hash": yaml_hash(item),
            "file_bytes": len(text.encode("utf-8")),
        }
    if kind == "config_entry":
        # A helper entry keeps the entities it reads in its options; they are rewritten like any source.
        entry = hass.config_entries.async_get_entry(ident)
        if entry is None:
            raise SourceError("not_editable")
        if entry.domain not in HELPER_DOMAINS:  # only the integration itself may change these
            raise SourceError("integration_settings")
        item = copy.deepcopy(dict(entry.options))
        return {**base, "format": "config_entry", "item": item, "hash": json_hash(item)}
    if kind == "entity" and ident.startswith("person."):
        return {**base, **_load_person(hass, ident)}
    if kind == "device":  # a sub-entry of an integration that stands for one device
        raise SourceError("integration_settings")
    if kind == "dashboard" and ident == "energy":
        try:
            from homeassistant.components.energy.data import async_get_manager

            manager = await async_get_manager(hass)
        except Exception as err:
            raise SourceError("not_editable") from err
        item = _energy_item(manager.data)
        return {**base, "format": "energy", "item": item, "hash": json_hash(item)}
    if kind == "dashboard":
        try:
            from homeassistant.components.lovelace.const import LOVELACE_DATA

            dashboard = hass.data[LOVELACE_DATA].dashboards.get(
                obj.get("url_path") if obj else None
            )
        except Exception as err:
            raise SourceError("not_editable") from err
        if dashboard is None or getattr(dashboard, "mode", None) != "storage":
            raise SourceError("yaml_mode")
        try:
            item = await dashboard.async_load(False)
        except Exception as err:
            raise SourceError("not_editable") from err
        return {
            **base,
            "format": "dashboard",
            "dashboard": dashboard,
            "item": item,
            "hash": json_hash(item),
        }
    raise SourceError("not_editable")


def target_exists(snapshot: dict[str, Any], target_kind: str, ident: str) -> bool:
    """Whether an area, a floor or a label with this identifier exists in the last scan."""
    return any(
        o["object_type"] == target_kind and o["object_id"] == ident for o in snapshot["objects"]
    )


def action_exists(hass: HomeAssistant, ident: str) -> bool:
    """Whether Home Assistant has this action registered now."""
    return bool(SERVICE_SHAPE.match(ident)) and hass.services.has_service(*ident.split(".", 1))


def source_keys(snapshot: dict[str, Any], entity_id: str, target_kind: str = "entity") -> list[str]:
    """Objects that use ``entity_id``, in a stable order.

    A missing area, floor or label has no object to hang edges on: its users are the findings about it.
    A called action is not an object either: its users are those the scan saw calling it, and the findings.
    """
    if target_kind == "action":
        return sorted(
            set(snapshot.get("action_calls", {}).get(entity_id, ()))
            | {
                f"{finding['rule_id'].partition('.')[0]}:{finding['object_id']}"
                for finding in snapshot.get("findings", [])
                if finding["rule_id"].endswith(".missing_service")
                and finding.get("affected_object") == entity_id
            }
        )
    if target_kind in ID_KEYS:
        return sorted(
            {
                f"{finding['rule_id'].partition('.')[0]}:{finding['object_id']}"
                for finding in snapshot.get("findings", [])
                if finding["rule_id"].endswith(f".missing_{target_kind}")
                and finding.get("affected_object") == entity_id
            }
        )
    return sorted(
        {
            edge["source"]
            for edge in snapshot["edges"]
            if edge["target"] == f"entity:{entity_id}" and edge["relation"] in USAGE_RELATIONS
        }
    )


def _mark_item_level_undo(sources: list[dict[str, Any]]) -> None:
    """Flag the YAML sources whose whole file the journal will not keep.

    Mirrors the executor: files over ``MAX_FILE_BACKUP`` never are, and further files stop once a
    plan holds ``MAX_PLAN_SNAPSHOTS``. Undo then restores such a source item by item, so comments
    and formatting of that file do not come back. Only a hint for the preview.
    """
    kept = 0
    for source in sources:
        size = source.get("file_bytes")
        if not source["writable"] or not source.get("change_count") or size is None:
            source["undo_per_item"] = False
            continue
        whole = size <= MAX_FILE_BACKUP and kept + size <= MAX_PLAN_SNAPSHOTS
        if whole:
            kept += size
        source["undo_per_item"] = not whole


def original_hash(lineage: dict[str, dict[str, str]] | None, key: str, value: str | None) -> Any:
    """The hash a source had before the steps of this run rewrote it (``lineage``: key -> after
    hash -> hash before that write), so an earlier step's own edit does not look like a foreign one."""
    steps = (lineage or {}).get(key, {})
    seen = set()
    while value in steps and value not in seen:
        seen.add(value)
        value = steps[value]
    return value


async def collect_sources(
    hass: HomeAssistant,
    snapshot: dict[str, Any],
    old: str,
    new: str,
    lineage: dict[str, dict[str, str]] | None = None,
    target_kind: str = "entity",
) -> tuple[str, list[dict[str, Any]]]:
    """Preview a replacement: every source with the changes it would get.

    Returns a fingerprint over all sources (to detect edits made after the preview) and the
    list of sources. Sources that cannot be rewritten are listed with the reason.
    """
    sources: list[dict[str, Any]] = []
    names = {
        f"{o['object_type']}:{o['object_id']}": o.get("name") for o in snapshot.get("objects", ())
    }
    for key in source_keys(snapshot, old, target_kind):
        kind, _, ident = key.partition(":")
        entry: dict[str, Any] = {
            "source": key,
            "type": "energy" if key == "dashboard:energy" else kind,
            "id": ident,
        }
        try:
            loaded = await load_source(hass, snapshot, key)
        except SourceError as err:
            sources.append(
                {
                    **entry,
                    "name": names.get(key) or ident,
                    "writable": False,
                    "reason": str(err),
                    "hash": None,
                    "changes": [],
                    "manual": [],
                    "change_count": 0,
                }
            )
            continue
        _, changes, manual = rewrite(loaded["item"], old, new, target_kind)
        # The scan saw this source call the action, but it holds no call to rewrite: it comes from a blueprint,
        # or the source changed since the scan. Named for adjusting by hand, so nothing looks complete.
        elsewhere = None
        if target_kind == "action" and not changes and not manual:
            blueprint = isinstance(loaded["item"], dict) and "use_blueprint" in loaded["item"]
            elsewhere = "call_elsewhere" if blueprint else "call_not_found"
        sources.append(
            {
                **entry,
                "name": loaded["name"],
                "writable": not elsewhere,
                "reason": elsewhere,
                "hash": loaded["hash"],
                "changes": changes[:MAX_LISTED],
                "change_count": len(changes),
                "manual": manual[:MAX_LISTED],
                "file_bytes": loaded.get("file_bytes"),
            }
        )
    _mark_item_level_undo(sources)
    fingerprint = text_hash(
        json.dumps(
            [
                [s["source"], original_hash(lineage, s["source"], s["hash"]), s["change_count"]]
                for s in sources
            ]
        )
    )
    return fingerprint, sources


def entity_print(hass: HomeAssistant, entity_id: str) -> str:
    """Registry fingerprint of an entity, or ``gone`` for one that only exists as a reference."""
    entry = er.async_get(hass).async_get(entity_id)
    return registry_fingerprint(entry) if entry else "gone"


async def preview_replacement(
    hass: HomeAssistant,
    snapshot: dict[str, Any],
    old: str,
    new: str,
    lineage: dict[str, dict[str, str]] | None = None,
    target_kind: str = "entity",
) -> tuple[str, list[dict[str, Any]]]:
    """Fingerprint and sources of a replacement; the fingerprint also covers both targets."""
    sources_print, sources = await collect_sources(hass, snapshot, old, new, lineage, target_kind)
    if target_kind in ID_KEYS:
        both = f"{target_exists(snapshot, target_kind, old)}|{target_exists(snapshot, target_kind, new)}"
    elif target_kind == "action":
        both = f"{action_exists(hass, old)}|{action_exists(hass, new)}"
    else:
        both = f"{entity_print(hass, old)}|{entity_print(hass, new)}"
    return text_hash(f"{sources_print}|{both}"), sources
