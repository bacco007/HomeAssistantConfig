import json
import logging

from homeassistant.components.geo_location import GeolocationEvent
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import (
    ATTR_DISTANCE,
    ATTR_EVENT_TYPE,
    ATTR_LOCATION_PRECISION,
    ATTR_SEVERITY,
    ATTR_SOURCE_AGENCY,
    ATTR_SOURCE_STATE,
    ATTR_STATUS,
    ATTR_WARNING_LEVEL,
    ATTR_WARNING_LEVEL_STATED,
    DOMAIN,
)
from .coordinator import EmergencyAPICoordinator
from .distance import feature_distance_km, feature_point, location_precision

_LOGGER = logging.getLogger(__name__)

SOURCE = "emergencyapi"


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator: EmergencyAPICoordinator = hass.data[DOMAIN][entry.entry_id]

    # Until v1.0.6 every pin was registered, and stayed in the entity registry after its incident ended (issue 3: one
    # user had over 11,000). A pin has no unique_id now, so it is never registered. This clears the ones left behind.
    registry = er.async_get(hass)
    for registered in er.async_entries_for_config_entry(registry, entry.entry_id):
        if registered.domain == "geo_location":
            registry.async_remove(registered.entity_id)

    pins: dict[str, EmergencyAPIGeoLocation] = {}

    @callback
    def _async_update() -> None:
        # On a rate limit or a failed update the coordinator keeps the last incidents, so no pin goes with them.
        current_ids = dict.fromkeys(f.get("id", "") for f in coordinator.incidents)
        for incident_id in pins.keys() - current_ids.keys():
            hass.async_create_task(pins.pop(incident_id).async_remove(force_remove=True))
        new_pins = {i: EmergencyAPIGeoLocation(coordinator, i) for i in current_ids if i not in pins}
        pins.update(new_pins)
        if new_pins:
            async_add_entities(new_pins.values())

    # Unloaded with the entry: a listener left behind kept the old coordinator polling after a change of the options.
    entry.async_on_unload(coordinator.async_add_listener(_async_update))
    _async_update()


class EmergencyAPIGeoLocation(CoordinatorEntity, GeolocationEvent):

    _attr_source = SOURCE

    def __init__(
        self,
        coordinator: EmergencyAPICoordinator,
        incident_id: str,
    ) -> None:
        super().__init__(coordinator)
        self._incident_id = incident_id

    @property
    def _feature(self) -> dict | None:
        for f in self.coordinator.incidents:
            if f.get("id") == self._incident_id:
                return f
        return None

    @property
    def available(self) -> bool:
        return self._feature is not None

    @property
    def name(self) -> str:
        feature = self._feature
        if feature is None:
            return self._incident_id
        props = feature.get("properties") or {}
        return props.get("title") or self._incident_id

    @property
    def latitude(self) -> float | None:
        # The same point the distance is measured to (distance.py), so the pin and the distance agree.
        feature = self._feature
        point = feature_point(feature) if feature is not None else None
        return point[0] if point else None

    @property
    def longitude(self) -> float | None:
        feature = self._feature
        point = feature_point(feature) if feature is not None else None
        return point[1] if point else None

    @property
    def state(self) -> str | None:
        feature = self._feature
        if feature is None:
            return None
        props = feature.get("properties") or {}
        event_type = props.get("eventType") or ""
        status = props.get("status") or ""
        if event_type and status:
            return f"{event_type.replace('_', ' ').title()} ({status})"
        return event_type.replace("_", " ").title() or status or None

    @property
    def distance(self) -> float | None:
        feature = self._feature
        if feature is None:
            return None
        # DataQuoll sends no distance: km from the configured home point (distance.py).
        return feature_distance_km(feature, self.coordinator.home_latitude, self.coordinator.home_longitude)

    @property
    def extra_state_attributes(self) -> dict:
        feature = self._feature
        if feature is None:
            return {}
        props = feature.get("properties") or {}
        source = props.get("source") or {}
        # `geometry: null` is a record with no location logged: no geometry attributes.
        geom = feature.get("geometry") or {}
        attrs = {
            ATTR_EVENT_TYPE: props.get("eventType"),
            ATTR_SEVERITY: props.get("severity"),
            ATTR_WARNING_LEVEL: props.get("warningLevel"),
            ATTR_WARNING_LEVEL_STATED: props.get("warningLevelStated"),
            ATTR_STATUS: props.get("status"),
            ATTR_SOURCE_STATE: source.get("state"),
            ATTR_SOURCE_AGENCY: source.get("agency"),
            # HA shows a geo_location's distance as its state, which this entity uses for the event type instead.
            ATTR_DISTANCE: self.distance,
            ATTR_LOCATION_PRECISION: location_precision(feature),
        }
        if geom.get("type") in ("Polygon", "MultiPolygon", "GeometryCollection"):
            attrs["geometry_type"] = geom.get("type")
            attrs["geometry_json"] = json.dumps(geom)
        return attrs
