import logging

from homeassistant.components.binary_sensor import BinarySensorDeviceClass, BinarySensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import (
    ATTR_INCIDENT_COUNT,
    ATTR_INCOMPLETE,
    ATTR_MAX_SEVERITY,
    ATTR_MAX_WARNING_LEVEL,
    ATTR_MAX_WARNING_LEVEL_STATED,
    ATTR_NEAREST_DISTANCE,
    ATTR_NEAREST_LOCATION_PRECISION,
    DOMAIN,
    SEVERITY_ORDER,
)
from .coordinator import EmergencyAPICoordinator
from .distance import location_precision, nearest_feature
from .levels import warning_over

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator: EmergencyAPICoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([EmergencyAPIAlertSensor(coordinator, entry)])


class EmergencyAPIAlertSensor(CoordinatorEntity, BinarySensorEntity):

    _attr_device_class = BinarySensorDeviceClass.SAFETY
    _attr_has_entity_name = True
    _attr_name = "Emergency Alert"

    def __init__(self, coordinator: EmergencyAPICoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{DOMAIN}_{entry.entry_id}_alert"

    @property
    def is_on(self) -> bool:
        return self.coordinator.incident_count > 0

    @property
    def extra_state_attributes(self) -> dict:
        incidents = self.coordinator.incidents
        if not incidents:
            return {
                ATTR_INCIDENT_COUNT: 0,
                ATTR_INCOMPLETE: False,
                ATTR_NEAREST_DISTANCE: None,
                ATTR_NEAREST_LOCATION_PRECISION: None,
                ATTR_MAX_SEVERITY: None,
                ATTR_MAX_WARNING_LEVEL: None,
                ATTR_MAX_WARNING_LEVEL_STATED: None,
            }

        severities = [(f.get("properties") or {}).get("severity", "Unknown") for f in incidents]
        max_sev = max(severities, key=lambda s: SEVERITY_ORDER.get(s, 0))

        # Over the levels DataQuoll publishes, with its warningLevelStated reason (levels.py): a not-stated record
        # gives no level and hides none, a not-confirmed one keeps the maximum unknown below an Emergency Warning, and
        # so does an incomplete answer (more records within the radius than the limit sent).
        incomplete = self.coordinator.incomplete
        max_warn, max_warn_stated = warning_over(incidents, incomplete)

        # DataQuoll sends no distance: km from the configured home point (distance.py).
        nearest = nearest_feature(incidents, self.coordinator.home_latitude, self.coordinator.home_longitude)

        return {
            ATTR_INCIDENT_COUNT: len(incidents),
            ATTR_INCOMPLETE: incomplete,
            ATTR_NEAREST_DISTANCE: nearest[0] if nearest else None,
            ATTR_NEAREST_LOCATION_PRECISION: location_precision(nearest[1]) if nearest else None,
            ATTR_MAX_SEVERITY: max_sev,
            ATTR_MAX_WARNING_LEVEL: max_warn,
            ATTR_MAX_WARNING_LEVEL_STATED: max_warn_stated,
        }
