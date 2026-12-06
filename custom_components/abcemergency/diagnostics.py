"""Redacted diagnostics download for the ABC Emergency integration.

The download is an allowlist. It reports integration status, the selected
state code, refresh health and counts only. It never includes config entry
data, coordinates, zone or person names, person entity IDs, incident IDs,
headlines or upstream payloads.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from homeassistant.loader import async_get_integration

from .const import DOMAIN, INSTANCE_TYPE_STATE

if TYPE_CHECKING:
    from homeassistant.config_entries import ConfigEntry
    from homeassistant.core import HomeAssistant

    from .coordinator import ABCEmergencyCoordinator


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
