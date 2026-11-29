"""Expose rolling rainfall and observed maximum intensities."""

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity
from homeassistant.const import UnitOfVolumetricFlux
from homeassistant.core import callback
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.dispatcher import async_dispatcher_connect

from .const import DEFAULT_IDS, DOMAIN, DURATIONS, PERIODS, SCALE
from .ifd import classify
from .rainfall import iso

LABELS = {
    "current": "Current", "event": "Event maximum", "weekly": "Weekly maximum",
    "yearly": "Yearly maximum", "all_time": "All-time maximum",
}


async def async_setup_entry(_hass, entry, async_add_entities):
    device = DeviceInfo(
        identifiers={(DOMAIN, entry.entry_id)},
        name="Rainfall IFD · Tamworth",
        model="Rainfall analysis",
    )
    async_add_entities(
        RainfallSensor(entry.runtime_data, device, period, duration)
        for period in PERIODS for duration in DURATIONS
    )


class RainfallSensor(SensorEntity):
    _attr_should_poll = False
    _attr_device_class = SensorDeviceClass.PRECIPITATION_INTENSITY
    _attr_native_unit_of_measurement = UnitOfVolumetricFlux.MILLIMETERS_PER_HOUR
    _attr_suggested_display_precision = 2
    _attr_icon = "mdi:weather-pouring"

    def __init__(self, coordinator, device, period, duration):
        self.coordinator = coordinator
        self._attr_device_info = device
        self.period = period
        self.duration = duration
        self._attr_name = f"Rainfall {LABELS[period]} {duration} min"
        self._attr_unique_id = f"{coordinator.entry.entry_id}_{period}_{duration}"
        pattern = coordinator.entry.data.get("entity_ids", DEFAULT_IDS)[period]
        self.entity_id = "sensor." + pattern.replace("{minutes}", str(duration))
        self.refresh()

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        self.async_on_remove(async_dispatcher_connect(
            self.hass, self.coordinator.signal, self.update_from_archive
        ))
        self.refresh()

    @callback
    def update_from_archive(self):
        self.refresh()
        self.async_write_ha_state()

    def refresh(self):
        window, start, history_start, coverage, event_confirmed = self.coordinator.snapshot[
            self.period, self.duration
        ]
        depth = window.amount / SCALE if window else None
        self._attr_native_value = round(depth * 60 / self.duration, 6) if window else None
        threshold = classify(self.coordinator.tables[self.duration], depth) if window else None
        window_complete = bool(window and window.observed - window.estimated == self.duration)
        complete = window_complete and coverage == 1 and event_confirmed is not False
        self._attr_extra_state_attributes = {
            "reporting_period": self.period,
            "duration_minutes": self.duration,
            "rainfall_depth": depth,
            "depth_unit": "mm",
            "period_start": iso(start),
            "history_start": iso(history_start),
            "recorded_at": iso(window.end) if window else None,
            "frequency": threshold.label if threshold else "Below BoM range" if depth else None,
            "aep": threshold.aep if threshold else None,
            "ey": round(threshold.ey, 6) if threshold else None,
            "frequency_tier": threshold.tier if threshold else None,
            "frequency_is_lower_bound": bool(threshold and not complete and not (window and window.estimated)),
            "data_completeness": round(coverage * 100, 2),
            "window_completeness": round((window.observed - window.estimated) * 100 / self.duration, 2) if window else 0,
            "estimated_meter_minutes": window.estimated if window else 0,
            "complete": complete,
            "source_entity": self.coordinator.source,
            "ifd_location": "Tamworth, NSW",
        }
        if self.period == "current" and self.duration == 5:
            self._attr_extra_state_attributes.update(self.coordinator.diagnostics())
        if event_confirmed is not None:
            self._attr_extra_state_attributes["event_start_confirmed"] = event_confirmed
