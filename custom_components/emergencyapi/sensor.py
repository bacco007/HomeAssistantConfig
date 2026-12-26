import logging

from homeassistant.components.sensor import SensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import (
    ATTR_EVENT_TYPE,
    ATTR_INCOMPLETE,
    ATTR_LOCATION_PRECISION,
    ATTR_MAX_SEVERITY,
    ATTR_SEVERITY,
    ATTR_WARNING_LEVEL,
    ATTR_WARNING_LEVEL_STATED,
    DOMAIN,
    SEVERITY_ORDER,
)
from .coordinator import EmergencyAPICoordinator
from .distance import location_precision, nearest_feature

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator: EmergencyAPICoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([
        EmergencyAPIIncidentCountSensor(coordinator, entry),
        EmergencyAPINearestSensor(coordinator, entry),
    ])


class EmergencyAPIIncidentCountSensor(CoordinatorEntity, SensorEntity):

    _attr_has_entity_name = True
    _attr_name = "Nearby Incidents"
    _attr_icon = "mdi:alert-circle"
    _attr_native_unit_of_measurement = "incidents"

    def __init__(self, coordinator: EmergencyAPICoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{DOMAIN}_{entry.entry_id}_count"

    @property
    def native_value(self) -> int:
        return self.coordinator.incident_count

    @property
    def extra_state_attributes(self) -> dict:
        incidents = self.coordinator.incidents
        if not incidents:
            return {ATTR_MAX_SEVERITY: None, ATTR_INCOMPLETE: False}

        severities = [(f.get("properties") or {}).get("severity", "Unknown") for f in incidents]
        max_sev = max(severities, key=lambda s: SEVERITY_ORDER.get(s, 0))
        # The count stops at the limit the coordinator sends: incomplete says more records were within the radius.
        return {ATTR_MAX_SEVERITY: max_sev, ATTR_INCOMPLETE: self.coordinator.incomplete}


class EmergencyAPINearestSensor(CoordinatorEntity, SensorEntity):

    _attr_has_entity_name = True
    _attr_name = "Nearest Emergency"
    _attr_icon = "mdi:map-marker-alert"
    _attr_native_unit_of_measurement = "km"

    def __init__(self, coordinator: EmergencyAPICoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{DOMAIN}_{entry.entry_id}_nearest"

    def _nearest(self) -> tuple[float, dict] | None:
        # DataQuoll sends no distance: km from the configured home point to each incident's point (distance.py).
        return nearest_feature(self.coordinator.incidents, self.coordinator.home_latitude, self.coordinator.home_longitude)

    @property
    def native_value(self) -> float | None:
        nearest = self._nearest()
        return nearest[0] if nearest else None

    @property
    def extra_state_attributes(self) -> dict:
        nearest = self._nearest()
        if not nearest:
            return {}
        props = nearest[1].get("properties") or {}
        return {
            "title": props.get("title"),
            ATTR_EVENT_TYPE: props.get("eventType"),
            ATTR_SEVERITY: props.get("severity"),
            ATTR_WARNING_LEVEL: props.get("warningLevel"),
            ATTR_WARNING_LEVEL_STATED: props.get("warningLevelStated"),
            ATTR_LOCATION_PRECISION: location_precision(nearest[1]),
        }
