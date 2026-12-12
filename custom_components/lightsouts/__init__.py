"""The Lightsouts motorsport calendar integration."""
from __future__ import annotations

import asyncio

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant

from .const import DOMAIN
from .coordinator import LightsoutsCoordinator, history_store

PLATFORMS: list[Platform] = [Platform.BINARY_SENSOR, Platform.CALENDAR]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up Lightsouts from a config entry."""
    coordinator = LightsoutsCoordinator(hass, entry)
    # Fetch the first data in the background so Home Assistant startup does
    # not wait for a slow API. If it fails, try again after 30 s, then 1, 2,
    # 4 min and so on, at most every 30 min, instead of waiting for the
    # regular update.
    async def _first_refresh() -> None:
        delay = 30
        await coordinator.async_refresh()
        while not coordinator.last_update_success:
            await asyncio.sleep(delay)
            delay = min(delay * 2, 1800)
            await coordinator.async_refresh()

    entry.async_create_background_task(
        hass, _first_refresh(), "lightsouts first refresh"
    )

    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = coordinator

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(_async_update_listener))
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a Lightsouts config entry."""
    unloaded = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unloaded:
        hass.data[DOMAIN].pop(entry.entry_id, None)
    return unloaded


async def async_remove_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Delete the kept sessions along with the integration."""
    await history_store(hass, entry.entry_id).async_remove()


async def _async_update_listener(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Reload the entry when options change."""
    await hass.config_entries.async_reload(entry.entry_id)
