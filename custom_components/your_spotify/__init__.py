"""Your Spotify integration."""

from datetime import UTC, datetime

from homeassistant.helpers import config_validation as cv
from homeassistant.helpers import device_registry as dr

from .const import DOMAIN, PLATFORMS
from .coordinator import SpotifyCoordinator, entry_store
from .entity import account_device_info

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)


async def async_setup_entry(hass, entry):
    store = entry_store(hass, entry)
    cache_enabled = entry.options.get("persistent_cache", True)
    if not cache_enabled:
        await store.async_remove()
    coordinator = SpotifyCoordinator(
        hass, entry, await store.async_load() if cache_enabled else None
    )
    now = datetime.now(UTC)
    coordinator.async_set_updated_data(coordinator.poller.cached_view(now))
    entry.runtime_data = coordinator
    dr.async_get(hass).async_get_or_create(
        config_entry_id=entry.entry_id, **account_device_info(entry)
    )
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(_reload))
    entry.async_create_task(
        hass, coordinator.async_refresh(), "your_spotify initial refresh"
    )
    return True


async def _reload(hass, entry):
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass, entry):
    unloaded = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unloaded:
        await entry.runtime_data.async_flush_cache()
    return unloaded


async def async_remove_entry(hass, entry):
    await entry_store(hass, entry).async_remove()
