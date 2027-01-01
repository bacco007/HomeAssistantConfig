"""Diagnostics for Storage Manager."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.core import HomeAssistant

from . import StorageConfigEntry
from .overview_types import Overview
from .store import InfluxState, LogEntry

# names people give their backups, file paths and own folders can be private:
# a diagnostics file is meant to be posted in an issue
TO_REDACT = {
    "notify_services",  # the names of phones and their people
    "extra_folders",
    "name",
    "path",
    "paths",
    "backup",
    "filename",
    "directory",
    "file",
}


def _numbers(data: Overview | None) -> dict[str, Any]:
    """The coordinator's data; how many small backups, not where."""
    if not data:
        return {"backups": {"small": []}, "database": {}}
    backups, base = data["backups"], data["database"]
    schema: Mapping[str, Any] | None = base["schema"]
    if schema and schema.get("error"):
        # what the driver said may name the server, its address and the user
        schema = {**schema, "error": True}
    return {
        **data,
        "backups": {**backups, "small": sorted(backups["small"].values())},
        "database": {**base, "schema": schema},
    }


def _entry(item: LogEntry) -> dict[str, Any]:
    """One entry of the activity without the names of backups and their places."""
    details = dict(item.get("details") or {})
    if "backups" in (details.get("targets") or []):
        details["errors"] = len(details.get("errors") or [])
        if "failed" in details:
            details["failed"] = True  # the text may name a backup or its place
        deleted = dict(details.get("deleted") or {})
        for key in ("backups", "backups_skipped"):
            if key in deleted:
                deleted[key] = len(deleted[key])
        details["deleted"] = deleted
    # the name of a series is the user's as well
    if "series" in details:
        details["series"] = bool(details["series"])
    return {**item, "details": details}


def _influx(found: InfluxState) -> dict[str, Any]:
    """InfluxDB: how many, not which; the address is not known here."""
    archive, refused = found["archive"], found["refused"]
    shown: dict[str, Any] = {
        **found,
        "archive": {**archive, "on": len(archive["on"]), "held": len(archive["held"])},
        "refused": {
            "at": refused["at"],
            "error": refused["error"],
            "reasons": sorted(one["reason"] for one in refused["entities"].values()),
            "ignored": len(refused["ignored"]),
            "healed": len(refused["healed"]),
        },
    }
    for key in ("target", "watched", "keep_target", "keep_open", "refill"):
        del shown[key]
    return {
        k: len(v)
        if k in ("keep_own", "keep_tags", "off_at") or (isinstance(v, list) and k != "gap")
        else v
        for k, v in shown.items()
    }


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: StorageConfigEntry
) -> dict[str, Any]:
    """Return diagnostics (no file contents or paths, no backup names; entity
    ids are kept for support)."""
    coordinator = entry.runtime_data
    analysis = coordinator.store.data.analysis or {}
    top = sorted(
        (analysis.get("entities") or {}).items(),
        key=lambda kv: kv[1].get("est_bytes", 0),
        reverse=True,
    )[:25]
    found = {
        "options": coordinator.options,
        "data": _numbers(coordinator.data),
        "recorder": coordinator.recorder_status(),
        "retention": coordinator.store.data.retention,
        "group_rules": coordinator.store.data.group_rules,
        "event_retention": coordinator.store.data.event_retention,
        "excluded": coordinator.store.data.excluded,
        "dismissed": coordinator.store.data.dismissed,
        "hidden_checks": sorted(coordinator.store.data.hidden_checks),
        "kept_files": coordinator.store.data.kept_files,
        "kept_backups": len(coordinator.store.data.kept_backups),
        "external_backups": sorted(coordinator.store.data.external_backups),
        "small_backups": {
            # places carry the names people gave their storage: only how many
            k: len(v) if k == "agents" and isinstance(v, list) else v
            for k, v in coordinator.store.data.small_backups.items()
            if k != "detail"
        },
        "influx": _influx(coordinator.store.data.influx),
        "grafana": {
            # neither the address nor the token, nor what someone named a dashboard
            "set_up": coordinator.store.data.grafana["url"] is not None,
            "app": coordinator.store.data.grafana["app"],
            "own_access": coordinator.store.data.grafana["token"] is not None,
            "source_made": coordinator.store.data.grafana["source_made"],
            "readers": len(coordinator.store.data.grafana["readers"]),
            "influx_readers": len(coordinator.store.data.grafana["influx_readers"]),
        },
        "db_samples": coordinator.store.data.db_samples[-10:],
        "analysis": {
            "generated_at": analysis.get("generated_at"),
            "duration_s": analysis.get("duration_s"),
            "dialect": analysis.get("dialect"),
            "totals": analysis.get("totals"),
            "table_sizes": analysis.get("table_sizes"),
            "top_entities": dict(top),
            "events": analysis.get("events"),
        },
        "history": [_entry(item) for item in coordinator.store.data.history[-10:]],
        "samples": len(coordinator.store.data.samples),
    }
    return async_redact_data(found, TO_REDACT)
