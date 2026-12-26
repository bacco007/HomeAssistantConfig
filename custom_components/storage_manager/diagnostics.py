"""Diagnostics for Storage Manager."""

from __future__ import annotations

from typing import Any

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.core import HomeAssistant

from . import StorageConfigEntry

# names people give their backups, file paths and own folders can be private:
# a diagnostics file is meant to be posted in an issue
TO_REDACT = {
    "extra_folders",
    "name",
    "path",
    "paths",
    "backup",
    "filename",
    "directory",
    "file",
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
        "data": coordinator.data,
        "recorder": coordinator.recorder_status(),
        "retention": coordinator.store.data.retention,
        "group_rules": coordinator.store.data.group_rules,
        "event_retention": coordinator.store.data.event_retention,
        "excluded": coordinator.store.data.excluded,
        "dismissed": coordinator.store.data.dismissed,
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
        "history": coordinator.store.data.history[-10:],
        "samples": len(coordinator.store.data.samples),
    }
    return async_redact_data(found, TO_REDACT)
