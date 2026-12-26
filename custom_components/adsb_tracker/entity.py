"""Shared coordinator entity and device."""
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from .const import DOMAIN


class ADSBEntity(CoordinatorEntity):
    _attr_has_entity_name = False

    def __init__(self, coordinator, key, name, icon):
        super().__init__(coordinator)
        entry = coordinator.entry
        self._attr_unique_id = f"{entry.entry_id}_{key}"
        self._attr_name = name
        self._attr_icon = icon
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)}, name="ADS-B",
            manufacturer="readsb / dump1090", model="ADS-B Aircraft Tracker")
