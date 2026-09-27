"""NSW Hazard Watch integration."""
import asyncio
from homeassistant.const import Platform
from .const import DEFAULTS, FEEDS
from .coordinator import HazardCoordinator

PLATFORMS = [Platform.SENSOR]

async def async_setup_entry(hass, entry):
    settings = {**DEFAULTS, **entry.data, **entry.options}
    coordinators = {feed: HazardCoordinator(hass, entry, feed, settings) for feed in FEEDS}
    # Load the entity even after an initial failure so it can subscribe
    # and recover on its next scheduled refresh.
    await asyncio.gather(*(coordinator.async_refresh() for coordinator in coordinators.values()))
    entry.runtime_data = coordinators
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(async_reload_entry))
    return True

async def async_unload_entry(hass, entry):
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)

async def async_reload_entry(hass, entry):
    await hass.config_entries.async_reload(entry.entry_id)
