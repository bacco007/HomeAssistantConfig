"""Receiver connectivity and aircraft alerts."""
from homeassistant.components.binary_sensor import BinarySensorDeviceClass, BinarySensorEntity
from homeassistant.const import EntityCategory
from .entity import ADSBEntity


async def async_setup_entry(hass, entry, async_add_entities):
    c = entry.runtime_data
    async_add_entities([
        ADSBBinary(c, "receiver_connected", "ADS-B Receiver Connected", None,
                   BinarySensorDeviceClass.CONNECTIVITY),
        ADSBBinary(c, "aircraft_overhead", "ADS-B Aircraft Overhead", "overhead"),
        ADSBBinary(c, "aircraft_emergency", "ADS-B Aircraft Emergency", "emergency",
                   BinarySensorDeviceClass.PROBLEM),
    ])


class ADSBBinary(ADSBEntity, BinarySensorEntity):
    def __init__(self, coordinator, key, name, group, device_class=None):
        super().__init__(coordinator, key, name, "mdi:airplane-alert" if group else "mdi:antenna")
        self.group = group
        self._attr_device_class = device_class
        self.entity_id = f"binary_sensor.adsb_{key}"
        if group is None:
            self._attr_entity_category = EntityCategory.DIAGNOSTIC

    @property
    def available(self):
        return True if self.group is None else super().available

    @property
    def is_on(self):
        if self.group is None:
            return self.coordinator.last_update_success
        return bool((self.coordinator.data or {}).get(self.group))

    @property
    def extra_state_attributes(self):
        if self.group is None:
            return {"last_success": self.coordinator.last_success}
        return {"count": len((self.coordinator.data or {}).get(self.group, []))}
