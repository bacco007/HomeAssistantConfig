"""Sensor platform for ABC Emergency integration.

This module provides sensor entities that expose emergency incident data
such as counts, distances, and aggregate information.

Sensors created depend on instance type:
- State: Total incidents, highest alert level, incidents by type
- Zone/Person: Above plus nearby count, nearest incident distance
- All: Data Check, which says if the last check read all the data (data_check.py)
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, replace
from datetime import datetime
from typing import TYPE_CHECKING, Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import UnitOfLength
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import (
    CONF_INSTANCE_TYPE,
    DOMAIN,
    INSTANCE_TYPE_PERSON,
    INSTANCE_TYPE_STATE,
    AlertLevel,
)
from .coordinator import ABCEmergencyCoordinator, _project_incidents
from .dashboard_state import (
    dashboard_state_attributes,
    dashboard_state_unknown_attributes,
    dashboard_state_value,
)
from .data_check import data_check_sensor
from .entity import ABCEmergencyEntity, entity_source_for_entry
from .models import CoordinatorData, EmergencyIncident, notice_time_attributes
from .warning_levels import format_warning_age, warning_status_label

if TYPE_CHECKING:
    from homeassistant.config_entries import ConfigEntry


@dataclass(frozen=True, kw_only=True)
class ABCEmergencySensorEntityDescription(SensorEntityDescription):
    """Entity description for ABC Emergency sensors."""

    value_fn: Callable[[CoordinatorData], int | float | str | datetime | None]
    attr_fn: Callable[[CoordinatorData], dict[str, Any]] | None = None
    location_only: bool = False  # Only for zone/person instances
    # True when value_fn already reports its own "unknown" state for a lost
    # GPS/feed, so the entity itself must stay available instead of becoming
    # unavailable (which would hide that explicit unknown behind a blank
    # dashboard tile). See issue #148, review finding 1.
    reports_own_unknown: bool = False
    # A warning count. A 0 is shown only after a complete check; after an
    # incomplete one (including a Person outside the supported area, where
    # nothing is checked) it is unknown. A positive count is shown (#287, #477).
    zero_needs_complete_check: bool = False


def _notification_incident_attr(data: CoordinatorData) -> dict[str, Any] | None:
    """Return the selected notification incident record, or None when none applies."""
    record = data.notification_incident
    if record is None:
        return None
    return {
        "id": record.id,
        "headline": record.headline,
        "official_warning_tier": record.official_warning_tier,
        "contains_point": record.contains_point,
        "distance_km": round(record.distance_km, 1) if record.distance_km is not None else None,
        "event_type": record.event_type,
        "hazard_severity": record.hazard_severity,
        "warning_url": record.warning_url,
        "notice_id": record.notice_id,
        **notice_time_attributes(record),
    }


def _get_nearest_incident_attrs(data: CoordinatorData) -> dict[str, Any]:
    """Get attributes for nearest incident sensor.

    ``notification_incident`` is additive: it may describe a different incident
    than the legacy nearest-incident keys, selected by official tier first.
    """
    if not data.nearest_incident:
        record = _notification_incident_attr(data)
        return {} if record is None else {"notification_incident": record}
    nearest = data.nearest_incident
    attrs: dict[str, Any] = {
        "headline": nearest.headline,
        "alert_level": nearest.alert_level,
        "official_warning_tier": nearest.official_warning_tier,
        "hazard_severity": nearest.hazard_severity,
        "warning_freshness": nearest.warning_freshness,
        "warning_age_seconds": nearest.warning_age_seconds,
        "event_type": nearest.event_type,
        "direction": nearest.direction,
        "contains_point": nearest.contains_point,
        "has_polygon": nearest.has_polygon,
        "notification_incident": _notification_incident_attr(data),
    }
    # Affected area, plain-text summary, and attributed source for this one
    # incident's detail view. Missing fields are omitted, not shown blank
    # (issue #141). This sensor describes a single incident, so the detail
    # text is not repeated across every aggregate incidents-list sensor.
    if nearest.area_description:
        attrs["area_description"] = nearest.area_description
    if nearest.summary:
        attrs["summary"] = nearest.summary
    if nearest.source_name:
        attrs["source_name"] = nearest.source_name
    if nearest.source_url:
        attrs["source_url"] = nearest.source_url
    # Affected ABC local radio station: plain brand name plus a verified,
    # user-initiated link only (issue #147). Omitted, not blank, when the
    # source carries no regional metadata.
    if nearest.abc_radio_station:
        attrs["abc_radio_station"] = nearest.abc_radio_station
    if nearest.abc_radio_url:
        attrs["abc_radio_url"] = nearest.abc_radio_url
    return attrs


def _warning_age_text(age_seconds: int | None) -> str | None:
    """Return a readable source age, or None when no age is known."""
    return None if age_seconds is None else format_warning_age(age_seconds)


def _incident_to_dict(incident: EmergencyIncident) -> dict[str, Any]:
    """Convert an EmergencyIncident to a dictionary with standard key fields.

    Args:
        incident: The emergency incident to convert.

    Returns:
        Dictionary containing id, headline, alert_level, event_type, distance_km,
        direction, contains_point, and has_polygon.
    """
    result: dict[str, Any] = {
        "id": incident.id,
        "headline": incident.headline,
        "alert_level": incident.alert_level,
        "official_warning_tier": incident.official_warning_tier,
        "hazard_severity": incident.hazard_severity,
        "warning_freshness": incident.warning_freshness,
        "warning_age_seconds": incident.warning_age_seconds,
        "warning_age_text": _warning_age_text(incident.warning_age_seconds),
        "warning_status": warning_status_label(incident.warning_freshness),
        "source": incident.source,
        "warning_url": incident.warning_url,
        **notice_time_attributes(incident),
        "event_type": incident.event_type,
        "distance_km": incident.distance_km,
        "direction": incident.direction,
        "contains_point": incident.contains_point,
        "has_polygon": incident.has_polygon,
    }
    # Affected ABC local radio station: plain brand name plus a verified,
    # user-initiated link only (issue #147). Omitted, not blank, when the
    # source carries no regional metadata.
    if incident.abc_radio_station:
        result["abc_radio_station"] = incident.abc_radio_station
    if incident.abc_radio_url:
        result["abc_radio_url"] = incident.abc_radio_url
    return result


@dataclass(frozen=True)
class _SensorProjection:
    """Serialized and grouped incident data for one coordinator snapshot."""

    all_incidents: tuple[dict[str, Any], ...]
    by_type: dict[str, tuple[dict[str, Any], ...]]
    by_level: dict[str, tuple[dict[str, Any], ...]]
    containing_by_type: dict[str, int]
    containing_by_level: dict[str, int]


def _counted_incidents(data: CoordinatorData) -> list[EmergencyIncident]:
    """Return the incidents that the level and type counts include, one per ID.

    State entries count the listed incidents. Zone and Person entries count
    every incident that is nearby or whose area covers the location (#477).
    When a nearby and a covering report share an ID, the one the display
    already prefers wins: the higher official tier first, so a lower report
    never hides a covering Emergency Warning. Levels are only official tiers.
    """
    return _project_incidents([*data.incidents, *data.containing_incidents])


def _projection_incidents(data: CoordinatorData) -> _SensorProjection:
    """Build or retrieve incident groups cached on this snapshot."""
    cached = data._sensor_projection
    if isinstance(cached, _SensorProjection):
        return cached
    by_type: dict[str, list[dict[str, Any]]] = {}
    by_level: dict[str, list[dict[str, Any]]] = {}
    containing_by_type: dict[str, int] = {}
    containing_by_level: dict[str, int] = {}
    serialized: dict[int, dict[str, Any]] = {}

    def attributes(incident: EmergencyIncident) -> dict[str, Any]:
        key = id(incident)
        if key not in serialized:
            serialized[key] = _incident_to_dict(incident)
        return serialized[key]

    listed = tuple(attributes(incident) for incident in data.incidents)
    for incident in _counted_incidents(data):
        by_type.setdefault(incident.event_type, []).append(attributes(incident))
        by_level.setdefault(incident.alert_level, []).append(attributes(incident))
        if incident.contains_point:
            containing_by_type[incident.event_type] = (
                containing_by_type.get(incident.event_type, 0) + 1
            )
            containing_by_level[incident.alert_level] = (
                containing_by_level.get(incident.alert_level, 0) + 1
            )
    projection = _SensorProjection(
        listed,
        {key: tuple(values) for key, values in by_type.items()},
        {key: tuple(values) for key, values in by_level.items()},
        containing_by_type,
        containing_by_level,
    )
    data._sensor_projection = projection
    return projection


def _get_incidents_list_attrs(data: CoordinatorData) -> dict[str, Any]:
    """Get incidents list attribute for count sensors.

    Args:
        data: Coordinator data containing incidents.

    Returns:
        Dictionary with 'incidents' key containing list of incident details,
        plus containment summary fields for zone/person modes.
    """
    projection = _projection_incidents(data)
    result: dict[str, Any] = {
        "incidents": [dict(attributes) for attributes in projection.all_incidents]
    }

    # Add containment summary for zone/person modes (not state mode)
    if data.instance_type != INSTANCE_TYPE_STATE:
        result["containing_count"] = len(data.containing_incidents)
        result["inside_polygon"] = data.inside_polygon
        result["highest_containing_level"] = data.highest_containing_alert_level or None
        result["highest_containing_official_warning_tier"] = (
            data.highest_containing_official_warning_tier or None
        )
        result["highest_hazard_severity"] = data.highest_hazard_severity or None
    else:
        # State mode has no containment info
        result["containing_count"] = None
        result["inside_polygon"] = None
        result["highest_containing_level"] = None
        result["highest_containing_official_warning_tier"] = None
        result["highest_hazard_severity"] = None

    return result


def _get_incidents_list_by_type_attrs(data: CoordinatorData, event_type: str) -> dict[str, Any]:
    """Get incidents list attribute filtered by event type.

    Args:
        data: Coordinator data containing incidents.
        event_type: The event type to filter by (e.g., "Bushfire", "Flood", "Storm").

    Returns:
        Dictionary with 'incidents' key containing list of matching incident details,
        plus containing_count for zone/person modes.
    """
    projection = _projection_incidents(data)
    matching = projection.by_type.get(event_type, ())

    result: dict[str, Any] = {"incidents": [dict(attributes) for attributes in matching]}

    # Add containing_count for zone/person modes
    if data.instance_type != INSTANCE_TYPE_STATE:
        result["containing_count"] = projection.containing_by_type.get(event_type, 0)
    else:
        result["containing_count"] = None

    return result


def _get_incidents_list_by_alert_level_attrs(
    data: CoordinatorData,
    alert_level: str,
) -> dict[str, Any]:
    """Get incidents list attribute filtered by alert level.

    Args:
        data: Coordinator data containing incidents.
        alert_level: The alert level to filter by (e.g., AlertLevel.EMERGENCY).

    Returns:
        Dictionary with 'incidents' key containing list of matching incident details,
        plus containing_count for zone/person modes.
    """
    projection = _projection_incidents(data)
    matching = projection.by_level.get(alert_level, ())

    result: dict[str, Any] = {"incidents": [dict(attributes) for attributes in matching]}

    # Add containing_count for zone/person modes
    if data.instance_type != INSTANCE_TYPE_STATE:
        result["containing_count"] = projection.containing_by_level.get(alert_level, 0)
    else:
        result["containing_count"] = None

    return result


# Sensors for all instance types
_KNOWN_ALERT_STATES: frozenset[str] = frozenset(
    {
        AlertLevel.INFORMATION,
        AlertLevel.ADVICE,
        AlertLevel.WATCH_AND_ACT,
        AlertLevel.EMERGENCY,
    }
)


def _highest_alert_level_state(level: str) -> str:
    """Map the coordinator alert level to a declared enum state.

    Empty means no incidents (none). A known level passes through. Any other
    upstream value is unknown, so it never reads as No alert.
    """
    if not level:
        return "none"
    if level in _KNOWN_ALERT_STATES:
        return level
    return "unknown"


def _highest_alert_level_value(data: CoordinatorData) -> str:
    """Return the highest known level while preserving uncertainty signals.

    Known levels are a lower bound when other incidents are unclassified or the
    feed is incomplete. When the best known level is only Information (minor) or
    Advice, another unclassified incident could carry a higher warning, so the
    result is unknown. A containing incident with no known level must not be
    mistaken for no alert.
    """
    priorities = {
        AlertLevel.INFORMATION: 0,
        AlertLevel.ADVICE: 1,
        AlertLevel.WATCH_AND_ACT: 2,
        AlertLevel.EMERGENCY: 3,
    }
    # Incomplete coverage cannot establish a current warning state, even when
    # retaining the last known positive tier to prevent a false clearance.
    if not data.location_available:
        return "unknown"
    known_levels = [
        level
        for level in (data.highest_alert_level, data.highest_containing_alert_level)
        if level in _KNOWN_ALERT_STATES
    ]
    if known_levels:
        highest = max(known_levels, key=priorities.__getitem__)
        if data.feed_incomplete and highest in (AlertLevel.INFORMATION, AlertLevel.ADVICE):
            return "unknown"
        if data.alert_unclassified and highest in (AlertLevel.INFORMATION, AlertLevel.ADVICE):
            return "unknown"
        return _highest_alert_level_state(highest)
    if data.alert_unclassified or (
        data.inside_polygon and data.highest_containing_alert_level not in _KNOWN_ALERT_STATES
    ):
        return "unknown"
    if data.feed_incomplete:
        return "unknown"
    return _highest_alert_level_state(data.highest_alert_level)


COMMON_SENSOR_DESCRIPTIONS: tuple[ABCEmergencySensorEntityDescription, ...] = (
    ABCEmergencySensorEntityDescription(
        key="incidents_total",
        translation_key="incidents_total",
        zero_needs_complete_check=True,
        native_unit_of_measurement=None,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda data: data.total_count,
        attr_fn=_get_incidents_list_attrs,
    ),
    ABCEmergencySensorEntityDescription(
        key="highest_alert_level",
        translation_key="highest_alert_level",
        device_class=SensorDeviceClass.ENUM,
        options=[
            "none",
            AlertLevel.INFORMATION,
            AlertLevel.ADVICE,
            AlertLevel.WATCH_AND_ACT,
            AlertLevel.EMERGENCY,
            "unknown",
        ],
        value_fn=lambda data: _highest_alert_level_value(data),
    ),
    ABCEmergencySensorEntityDescription(
        key="highest_official_warning_tier",
        translation_key="highest_official_warning_tier",
        value_fn=lambda data: data.highest_official_warning_tier or "unknown",
    ),
    ABCEmergencySensorEntityDescription(
        key="highest_hazard_severity",
        translation_key="highest_hazard_severity",
        value_fn=lambda data: data.highest_hazard_severity or "unknown",
    ),
    ABCEmergencySensorEntityDescription(
        key="bushfires",
        translation_key="bushfires",
        zero_needs_complete_check=True,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda data: len(_projection_incidents(data).by_type.get("Bushfire", ())),
        attr_fn=lambda data: _get_incidents_list_by_type_attrs(data, "Bushfire"),
    ),
    ABCEmergencySensorEntityDescription(
        key="floods",
        translation_key="floods",
        zero_needs_complete_check=True,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda data: len(_projection_incidents(data).by_type.get("Flood", ())),
        attr_fn=lambda data: _get_incidents_list_by_type_attrs(data, "Flood"),
    ),
    ABCEmergencySensorEntityDescription(
        key="storms",
        translation_key="storms",
        zero_needs_complete_check=True,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda data: len(_projection_incidents(data).by_type.get("Storm", ())),
        attr_fn=lambda data: _get_incidents_list_by_type_attrs(data, "Storm"),
    ),
    # Alert-level sensors for map card integration (Issue #101)
    ABCEmergencySensorEntityDescription(
        key="emergency_warnings",
        translation_key="emergency_warnings",
        zero_needs_complete_check=True,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda data: len(
            _projection_incidents(data).by_level.get(AlertLevel.EMERGENCY, ())
        ),
        attr_fn=lambda data: _get_incidents_list_by_alert_level_attrs(data, AlertLevel.EMERGENCY),
    ),
    ABCEmergencySensorEntityDescription(
        key="watch_and_acts",
        translation_key="watch_and_acts",
        zero_needs_complete_check=True,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda data: len(
            _projection_incidents(data).by_level.get(AlertLevel.WATCH_AND_ACT, ())
        ),
        attr_fn=lambda data: _get_incidents_list_by_alert_level_attrs(
            data, AlertLevel.WATCH_AND_ACT
        ),
    ),
    ABCEmergencySensorEntityDescription(
        key="last_successful_feed_check",
        translation_key="last_successful_feed_check",
        device_class=SensorDeviceClass.TIMESTAMP,
        value_fn=lambda data: data.last_successful_feed_check,
    ),
    ABCEmergencySensorEntityDescription(
        key="advices",
        translation_key="advices",
        zero_needs_complete_check=True,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda data: len(_projection_incidents(data).by_level.get(AlertLevel.ADVICE, ())),
        attr_fn=lambda data: _get_incidents_list_by_alert_level_attrs(data, AlertLevel.ADVICE),
    ),
)

# Sensors only for zone/person instances (require location)
LOCATION_SENSOR_DESCRIPTIONS: tuple[ABCEmergencySensorEntityDescription, ...] = (
    ABCEmergencySensorEntityDescription(
        key="incidents_nearby",
        translation_key="incidents_nearby",
        zero_needs_complete_check=True,
        native_unit_of_measurement=None,
        state_class=SensorStateClass.MEASUREMENT,
        # The listed nearby incidents, so the count always matches its list (#477).
        value_fn=lambda data: len(_projection_incidents(data).all_incidents),
        attr_fn=_get_incidents_list_attrs,
        location_only=True,
    ),
    ABCEmergencySensorEntityDescription(
        key="nearest_incident",
        translation_key="nearest_incident",
        device_class=SensorDeviceClass.DISTANCE,
        native_unit_of_measurement=UnitOfLength.KILOMETERS,
        state_class=SensorStateClass.MEASUREMENT,
        # Keep the native value at full precision so small distances (for
        # example 40 metres / 0.04 km) are not rounded away to 0.0 before
        # Home Assistant performs unit conversion or a numeric automation
        # compares it to a threshold. Display rounding is delegated to
        # suggested_display_precision, which HA applies only for display
        # (issue #153).
        suggested_display_precision=1,
        value_fn=lambda data: data.nearest_distance_km,
        attr_fn=_get_nearest_incident_attrs,
        location_only=True,
    ),
    ABCEmergencySensorEntityDescription(
        key="warning_state",
        translation_key="warning_state",
        value_fn=dashboard_state_value,
        attr_fn=dashboard_state_attributes,
        location_only=True,
        reports_own_unknown=True,
    ),
)


class ABCEmergencySensor(ABCEmergencyEntity, SensorEntity):
    """Sensor entity for ABC Emergency."""

    _unrecorded_attributes = frozenset(
        {
            "incidents",
            "notification_incident",
            "warning_age_seconds",
            "warning_age_text",
        }
    )

    entity_description: ABCEmergencySensorEntityDescription

    def __init__(
        self,
        coordinator: ABCEmergencyCoordinator,
        config_entry: ConfigEntry,
        description: ABCEmergencySensorEntityDescription,
    ) -> None:
        """Initialize the sensor.

        Args:
            coordinator: The data update coordinator.
            config_entry: The config entry for this integration.
            description: The entity description.
        """
        super().__init__(coordinator, config_entry)
        self.entity_description = description
        self._attr_unique_id = f"{config_entry.entry_id}_{description.key}"
        self._instance_source = entity_source_for_entry(config_entry)

    @property
    def available(self) -> bool:
        """Return whether this entity is available.

        A sensor whose value function already reports its own explicit
        ``unknown`` state for a lost GPS or feed (``reports_own_unknown``)
        must stay available so that explicit state reaches the dashboard,
        instead of the base per-location ``available`` hiding it behind a
        blank "unavailable" tile (issue #148, review finding 1). It still
        goes unavailable while the coordinator has never completed its
        first refresh, since there is no data at all to derive a value from.
        """
        if self.entity_description.reports_own_unknown:
            return self.coordinator.data is not None
        return super().available

    @property
    def native_value(self) -> int | float | str | datetime | None:
        """Return the sensor value.

        When the entity description reports its own unknown state and the
        coordinator's most recent poll failed (lost GPS, lost feed, or any
        other ``UpdateFailed``), the value function receives a reset dataset
        rather than the coordinator's own stale success-time snapshot.
        """
        data = self._effective_data()
        value = self.entity_description.value_fn(data)
        if (
            self.entity_description.zero_needs_complete_check
            and data.feed_incomplete
            and value == 0
        ):
            # Only a complete check can show that there is nothing: an
            # unconfirmed 0 would be a false all-clear (#287, #477).
            return None
        return value

    def _effective_data(self) -> CoordinatorData:
        """Return the data value_fn/attr_fn should read for this sensor.

        For most sensors this is simply the latest coordinator snapshot. A
        sensor that reports its own unknown state instead receives a reset
        "unavailable" snapshot whenever the coordinator's last poll failed,
        so a failed feed poll reads as unknown rather than silently serving
        stale data because self.available no longer gates the entity.
        """
        data = self.data
        reports_own_unknown = self.entity_description.reports_own_unknown
        if reports_own_unknown and not self.coordinator.last_update_success:
            return replace(
                data,
                location_available=False,
                nearby_count=None,
            )
        return data

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        """Return extra state attributes.

        Includes entity_ids for incidents when available, enabling map cards
        to dynamically discover geo_location entities.
        """
        if self.entity_description.attr_fn:
            if (
                self.entity_description.reports_own_unknown
                and not self.coordinator.last_update_success
            ):
                return dashboard_state_unknown_attributes()
            attrs = self.entity_description.attr_fn(self.data)
            # Add entity_ids for any sensor that has an incidents list
            if "incidents" in attrs:
                attrs["entity_ids"] = self._marker_entity_ids(attrs["incidents"])
            return attrs
        return None


class ABCEmergencyPersonSensor(ABCEmergencySensor):
    """Person-mode sensor that excludes location-derived attributes from Recorder."""

    _unrecorded_attributes = ABCEmergencySensor._unrecorded_attributes | frozenset(
        {
            "friendly_name",
            "direction",
            "nearest_distance_km",
            "distance_km",
            "nearest_direction",
            "entity_ids",
            # Do not pair the native nearest distance with identifying feed text,
            # local links or a direct point-in-polygon result in the same row.
            "headline",
            "hazard_severity",
            "event_type",
            "contains_point",
            "has_polygon",
            "area_description",
            "summary",
            "source_name",
            "source_url",
            "abc_radio_station",
            "abc_radio_url",
        }
    )


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up ABC Emergency sensors.

    Args:
        hass: Home Assistant instance.
        entry: Config entry being set up.
        async_add_entities: Callback to add entities.
    """
    coordinator: ABCEmergencyCoordinator = hass.data[DOMAIN][entry.entry_id]
    instance_type = entry.data.get(CONF_INSTANCE_TYPE, INSTANCE_TYPE_STATE)

    # Determine which sensors to create
    descriptions = list(COMMON_SENSOR_DESCRIPTIONS)

    # Add location-specific sensors for zone/person instances
    if instance_type != INSTANCE_TYPE_STATE:
        descriptions.extend(LOCATION_SENSOR_DESCRIPTIONS)

    entity_class = (
        ABCEmergencyPersonSensor if instance_type == INSTANCE_TYPE_PERSON else ABCEmergencySensor
    )
    async_add_entities(
        [
            *(entity_class(coordinator, entry, description) for description in descriptions),
            data_check_sensor(coordinator, entry),
        ]
    )
