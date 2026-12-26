"""ADS-B Aircraft Tracker."""
from homeassistant.const import Platform
from homeassistant.helpers.storage import Store

from .const import DOMAIN, STORE_VERSION
from .coordinator import ADSBCoordinator

PLATFORMS = [Platform.SENSOR, Platform.BINARY_SENSOR, Platform.DEVICE_TRACKER]


async def async_setup_entry(hass, entry):
    coordinator = ADSBCoordinator(hass, entry)
    await coordinator.load()
    # Load even when the receiver is offline, so its connectivity entity exists.
    await coordinator.async_refresh()
    entry.runtime_data = coordinator
    try:
        await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    except Exception:
        await coordinator.close()
        raise
    return True


async def async_unload_entry(hass, entry):
    if not await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        return False
    await entry.runtime_data.close()
    return True


async def async_remove_entry(hass, entry):
    await Store(hass, STORE_VERSION, f"{DOMAIN}.{entry.entry_id}").async_remove()
