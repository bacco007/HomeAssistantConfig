"""Buttons for the Sleep Estimate (Beta) entry."""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    if entry.data.get("app_type") != "sleep_estimate":
        return
    from .sleep_estimate_ha import async_setup_sleep_buttons

    await async_setup_sleep_buttons(hass, entry, async_add_entities)
