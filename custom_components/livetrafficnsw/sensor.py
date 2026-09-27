"""Native traffic count sensors."""
from homeassistant.components.sensor import SensorEntity
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from .const import FEEDS

PARALLEL_UPDATES = 0

async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities(TrafficSensor(entry, feed, coordinator)
                       for feed, coordinator in entry.runtime_data.items())

class TrafficSensor(CoordinatorEntity, SensorEntity):
    _attr_native_unit_of_measurement = "Incidents"
    _unrecorded_attributes = frozenset({"data", "distances", "lastcheck", "last_published"})

    def __init__(self, entry, feed, coordinator):
        super().__init__(coordinator)
        self._attr_unique_id = f"{entry.entry_id}_{feed}"
        self._attr_name = f"Live Traffic NSW - {FEEDS[feed][0]}"
        self._attr_icon = FEEDS[feed][1]
        self.entity_id = f"sensor.getdata_livetrafficnsw_{feed}"

    @property
    def native_value(self):
        if self.coordinator.data is None:
            return None
        return len(self.coordinator.data["data"])

    @property
    def extra_state_attributes(self):
        return {**(self.coordinator.data or {}), "category": "livetrafficnsw",
                "source_url": self.coordinator.url,
                "radius_km": self.coordinator.settings["radius_km"]}
