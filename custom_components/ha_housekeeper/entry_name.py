"""What to call a config entry whose title is empty: its integration."""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.loader import IntegrationNotLoaded, async_get_loaded_integration


def integration_name(hass: HomeAssistant, domain: str) -> str:
    try:
        return async_get_loaded_integration(hass, domain).name
    except IntegrationNotLoaded:
        return domain


def entry_name(hass: HomeAssistant, entry: ConfigEntry) -> str:
    return entry.title or integration_name(hass, entry.domain)
