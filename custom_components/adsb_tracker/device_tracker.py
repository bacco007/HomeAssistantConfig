"""Optional bounded GPS trackers, one per nearest-aircraft rank."""
from homeassistant.components.device_tracker.config_entry import TrackerEntity
from homeassistant.components.device_tracker.const import SourceType
from .entity import ADSBEntity
from .model import public_plane


async def async_setup_entry(hass, entry, async_add_entities):
    c = entry.runtime_data
    async_add_entities([AircraftTracker(c, rank) for rank in range(c.settings["tracker_count"])])


class AircraftTracker(ADSBEntity, TrackerEntity):
    _attr_source_type = SourceType.GPS

    def __init__(self, coordinator, rank):
        super().__init__(coordinator, f"tracker_{rank+1}", f"ADS-B Aircraft {rank+1}", "mdi:airplane")
        self.rank = rank
        self.entity_id = f"device_tracker.adsb_aircraft_{rank+1}"

    @property
    def plane(self):
        planes = (self.coordinator.data or {}).get("positioned", [])
        return planes[self.rank] if len(planes) > self.rank else None

    @property
    def available(self):
        return super().available and self.plane is not None

    @property
    def latitude(self):
        return self.plane["lat"] if self.plane else None

    @property
    def longitude(self):
        return self.plane["lon"] if self.plane else None

    @property
    def location_accuracy(self):
        return max(0, self.plane.get("accuracy") or 0) if self.plane else 0

    @property
    def extra_state_attributes(self):
        return public_plane(self.plane) or {}
