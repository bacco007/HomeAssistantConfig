"""Diagnostics support for the BOM integration."""
from __future__ import annotations

from typing import Any

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_LATITUDE, CONF_LONGITUDE
from homeassistant.core import HomeAssistant

from .const import COLLECTOR, DOMAIN
from .PyBoM.collector import Collector

# Redact the home coordinate; the BOM identifiers are needed to diagnose.
TO_REDACT = {CONF_LATITUDE, CONF_LONGITUDE}


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: ConfigEntry
) -> dict[str, Any]:
    """Return diagnostics for a config entry."""
    collector: Collector | None = (
        hass.data.get(DOMAIN, {}).get(entry.entry_id, {}).get(COLLECTOR)
    )

    diagnostics: dict[str, Any] = {
        "entry": {
            "version": entry.version,
            "data": async_redact_data(dict(entry.data), TO_REDACT),
            "options": async_redact_data(dict(entry.options), TO_REDACT),
        }
    }

    if collector is None:
        return diagnostics

    diagnostics["identifiers"] = {
        "place_id": collector.place_id,
        "grid_x": collector.grid_x,
        "grid_y": collector.grid_y,
        "station": collector.station,
        "aacs": collector.aacs,
        "timezone": collector.timezone,
    }
    diagnostics["observations"] = collector.observations_data
    diagnostics["daily_forecasts"] = collector.daily_forecasts_data
    diagnostics["hourly_forecasts"] = collector.hourly_forecasts_data
    diagnostics["warnings"] = collector.warnings_data

    try:
        diagnostics["observations_raw"] = await collector.async_raw_observations()
    except Exception as err:  # noqa: BLE001 - diagnostics must never raise
        diagnostics["observations_raw"] = f"fetch failed: {err}"

    return diagnostics
