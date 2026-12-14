"""Redacted diagnostics download for the ABC Emergency integration.

The download is an allowlist. It reports integration status, the selected
state code, refresh health and counts only. It never includes config entry
data, coordinates, zone or person names, person entity IDs, incident IDs,
headlines or upstream payloads.
"""

from __future__ import annotations

import re
from typing import TYPE_CHECKING

from homeassistant.helpers import entity_registry as er
from homeassistant.loader import async_get_integration
from homeassistant.util import slugify

from .const import DOMAIN, INSTANCE_TYPE_STATE, SOURCE
from .entity import entity_source_for_entry

if TYPE_CHECKING:
    from homeassistant.config_entries import ConfigEntry
    from homeassistant.core import HomeAssistant

    from .coordinator import ABCEmergencyCoordinator

# Settings domains where Home Assistant itself stores a "should_expose" flag.
_ASSISTANTS = frozenset({"conversation", "cloud.alexa", "cloud.google_assistant"})


def _is_customised(row: er.RegistryEntry) -> bool:
    """Return whether a marker row differs from what Home Assistant creates."""
    # Newer Core gives every row a "computed name" alias; older Core gives none.
    computed_name = getattr(er, "COMPUTED_NAME", None)
    default_aliases = [] if computed_name is None else [computed_name]
    # Releases before 0.4.4 let Home Assistant build the ID from the headline.
    default_ids = {slugify(row.unique_id), slugify(row.original_name or row.unique_id)}
    object_id = row.entity_id.partition(".")[2]
    return bool(
        row.name is not None
        or row.icon is not None
        or row.area_id is not None
        or row.labels
        or row.categories
        or list(row.aliases) != default_aliases
        or row.entity_category is not None
        or row.hidden_by is not None
        or row.disabled_by is not None
        or (object_id not in default_ids and re.sub(r"_\d+$", "", object_id) not in default_ids)
    )


def _marker_registry_report(
    hass: HomeAssistant,
    entry: ConfigEntry,
    coordinator: ABCEmergencyCoordinator | None,
) -> dict[str, int]:
    """Count this entry's marker registry rows without changing any of them.

    ABC omitting an incident does not prove that it cleared, so
    ``unmatched_restored`` is not a list of rows that are safe to delete.
    Rows are only classified against a successful, complete snapshot.
    """
    rows = [
        row
        for row in er.async_entries_for_config_entry(er.async_get(hass), entry.entry_id)
        if row.platform == DOMAIN and row.domain == "geo_location"
    ]
    report = {"total": len(rows)}
    if coordinator is None:
        return report
    data = coordinator.data
    if (
        data is None
        or not coordinator.last_update_success
        or not data.feed_complete
        or not data.location_available
    ):
        return report

    # SOURCE is the unique ID prefix that v0.1.0 used for every entry.
    prefixes = (f"{entity_source_for_entry(entry)}_", f"{SOURCE}_")
    current_ids = {
        f"{prefix}{incident.id}"
        for prefix in prefixes
        for incident in data.incidents + data.containing_incidents
    }
    report |= dict.fromkeys(
        (
            "current",
            "customised",
            "assistant_settings_only",
            "not_restored",
            "unrecognised",
            "unmatched_restored",
        ),
        0,
    )
    for row in rows:
        state = hass.states.get(row.entity_id)
        if row.unique_id in current_ids:
            bucket = "current"
        elif _is_customised(row) or any(
            domain not in _ASSISTANTS or set(options) != {"should_expose"}
            for domain, options in row.options.items()
        ):
            bucket = "customised"
        elif row.options:
            bucket = "assistant_settings_only"
        elif state is None or not state.attributes.get("restored"):
            bucket = "not_restored"
        elif not row.unique_id.startswith(prefixes):
            bucket = "unrecognised"
        else:
            bucket = "unmatched_restored"
        report[bucket] += 1
    return report


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant,
    entry: ConfigEntry,
) -> dict[str, object]:
    """Return redacted diagnostics for a config entry.

    Args:
        hass: Home Assistant instance.
        entry: Config entry to describe.

    Returns:
        A JSON serializable dict with status fields and counts only.
    """
    integration = await async_get_integration(hass, DOMAIN)
    coordinator: ABCEmergencyCoordinator | None = hass.data.get(DOMAIN, {}).get(entry.entry_id)

    diagnostics: dict[str, object] = {
        "integration_version": integration.version,
        "loaded": coordinator is not None,
        "instance_type": None,
        "selected_state": None,
        "last_refresh_succeeded": None,
        "location_available": None,
        "total_count": None,
        "nearby_count": None,
        "containing_count": None,
        "inside_polygon": None,
        "incidents_by_type": None,
        "marker_registry": _marker_registry_report(hass, entry, coordinator),
    }

    if coordinator is None:
        return diagnostics

    data = coordinator.data
    diagnostics["instance_type"] = coordinator.instance_type
    diagnostics["selected_state"] = (
        coordinator.selected_state if coordinator.instance_type == INSTANCE_TYPE_STATE else None
    )
    diagnostics["last_refresh_succeeded"] = coordinator.last_update_success

    if data is not None:
        diagnostics["location_available"] = data.location_available
        diagnostics["total_count"] = data.total_count
        diagnostics["nearby_count"] = data.nearby_count
        diagnostics["containing_count"] = len(data.containing_incidents)
        diagnostics["inside_polygon"] = data.inside_polygon
        diagnostics["incidents_by_type"] = dict(data.incidents_by_type)

    return diagnostics
