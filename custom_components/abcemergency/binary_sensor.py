"""Binary sensor platform for ABC Emergency integration.

This module provides binary sensor entities that indicate active alert states,
ideal for automations and notifications.

Binary sensors are created for all instance types (state, zone, person).
For state instances, the sensors indicate if any alert is active in the state.
For zone instances, active_alert is on when the monitored point is inside an
incident polygon or an incident centroid is within configured radii. For person
instances, active_alert follows the configured radii only; warning-level sensors
also account for polygon containment.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

from homeassistant.components.binary_sensor import (  # type: ignore[attr-defined,unused-ignore]
    BinarySensorDeviceClass,
    BinarySensorEntity,
    BinarySensorEntityDescription,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN, INSTANCE_TYPE_PERSON, INSTANCE_TYPE_STATE, INSTANCE_TYPE_ZONE, AlertLevel
from .coordinator import ABCEmergencyCoordinator
from .entity import ABCEmergencyEntity, entity_source_for_entry
from .models import CoordinatorData, EmergencyIncident
from .warning_levels import format_warning_age, warning_status_label

if TYPE_CHECKING:
    from homeassistant.config_entries import ConfigEntry


@dataclass(frozen=True, kw_only=True)
class ABCEmergencyBinarySensorEntityDescription(BinarySensorEntityDescription):
    """Entity description for ABC Emergency binary sensors."""

    is_on_fn: Callable[[CoordinatorData], bool]
    attr_fn: Callable[[CoordinatorData], dict[str, Any]] | None = None
    location_only: bool = False  # Only for zone/person instances


@dataclass(frozen=True)
class _BinaryIncidentGroups:
    """Per-snapshot ordered incident lists and serializations."""

    by_level: dict[str, tuple[EmergencyIncident, ...]]
    nearby_by_level: dict[str, tuple[EmergencyIncident, ...]]
    combined_by_level: dict[str, tuple[EmergencyIncident, ...]]
    containing_by_level: dict[str, tuple[EmergencyIncident, ...]]
    containing_ordered: tuple[EmergencyIncident, ...]
    nearby_ordered: tuple[EmergencyIncident, ...]
    nearby_rank: dict[str, int]
    combined_rank: dict[str, int]
    combined_ordered: tuple[EmergencyIncident, ...]
    filtered_by_levels: dict[tuple[str, ...], tuple[EmergencyIncident, ...]]
    containing_attrs_by_incident: tuple[tuple[str, dict[str, Any]], ...]
    inside_polygon_attrs: tuple[dict[str, Any], ...]


def _binary_incident_groups(data: CoordinatorData) -> _BinaryIncidentGroups:
    """Index the unique incident feed for repeated warning-level reads."""
    cached = data._binary_projection
    if isinstance(cached, _BinaryIncidentGroups):
        return cached
    unique: dict[str, EmergencyIncident] = {}
    for incident in [*data.incidents, *data.containing_incidents]:
        unique[incident.id] = incident
    by_level: dict[str, list[EmergencyIncident]] = {}
    for incident in unique.values():
        by_level.setdefault(incident.alert_level, []).append(incident)
    nearby_by_level: dict[str, list[EmergencyIncident]] = {}
    for incident in data.incidents:
        nearby_by_level.setdefault(incident.alert_level, []).append(incident)
    combined_by_level: dict[str, list[EmergencyIncident]] = {}
    for incident in unique.values():
        combined_by_level.setdefault(incident.alert_level, []).append(incident)
    containing_by_level: dict[str, list[EmergencyIncident]] = {}
    containing_attrs_by_incident: list[tuple[str, dict[str, Any]]] = []
    inside_polygon_attrs: list[dict[str, Any]] = []
    for incident in data.containing_incidents:
        containing_by_level.setdefault(incident.alert_level, []).append(incident)
        containing_attrs_by_incident.append(
            (
                incident.id,
                {
                    "id": incident.id,
                    "headline": incident.headline,
                    "event_type": incident.event_type,
                    "instructions": incident.instructions,
                    "warning_url": incident.warning_url,
                },
            )
        )
        inside_polygon_attrs.append(
            {
                "id": incident.id,
                "headline": incident.headline,
                "alert_level": incident.alert_level,
                "alert_text": incident.alert_text,
                "hazard_severity": incident.hazard_severity,
                "official_warning_tier": incident.official_warning_tier,
                "event_type": incident.event_type,
                "source": incident.source,
                "warning_freshness": incident.warning_freshness,
                "warning_age_text": format_warning_age(incident.warning_age_seconds)
                if isinstance(incident.warning_age_seconds, int)
                else None,
                "warning_status": warning_status_label(incident.warning_freshness),
                "instructions": incident.instructions,
                "warning_url": incident.warning_url,
            }
        )
    combined_ordered = (*data.incidents, *data.containing_incidents)
    groups = _BinaryIncidentGroups(
        by_level={key: tuple(items) for key, items in by_level.items()},
        nearby_by_level={key: tuple(items) for key, items in nearby_by_level.items()},
        combined_by_level={key: tuple(items) for key, items in combined_by_level.items()},
        containing_by_level={key: tuple(items) for key, items in containing_by_level.items()},
        combined_ordered=combined_ordered,
        containing_ordered=tuple(data.containing_incidents),
        nearby_ordered=tuple(data.incidents),
        nearby_rank={incident.id: index for index, incident in enumerate(data.incidents)},
        combined_rank={incident.id: index for index, incident in enumerate(unique.values())},
        filtered_by_levels={},
        containing_attrs_by_incident=tuple(containing_attrs_by_incident),
        inside_polygon_attrs=tuple(inside_polygon_attrs),
    )
    data._binary_projection = groups
    return groups


def _get_location_emergency_attrs(
    data: CoordinatorData, levels: str | tuple[str, ...]
) -> dict[str, Any]:
    """Get warning attributes from nearby and containing incidents."""
    if isinstance(levels, str):
        levels = (levels,)
    groups = _binary_incident_groups(data)
    selected_levels = tuple(levels)
    matching = groups.filtered_by_levels.get(selected_levels)
    if matching is None:
        matching_by_id: dict[str, EmergencyIncident] = {}
        for incident in groups.combined_ordered:
            if incident.alert_level in selected_levels:
                matching_by_id[incident.id] = incident
        matching = tuple(matching_by_id.values())
        groups.filtered_by_levels[selected_levels] = matching
    if not matching:
        return {}
    nearest = min(
        matching,
        key=lambda incident: (
            incident.distance_km if incident.distance_km is not None else float("inf")
        ),
    )
    return {
        "count": len(matching),
        "nearest_headline": nearest.headline,
        "nearest_distance_km": (
            round(nearest.distance_km, 1) if nearest.distance_km is not None else None
        ),
        "nearest_direction": nearest.direction,
    }


def _get_emergency_attrs(
    data: CoordinatorData,
    levels: str | tuple[str, ...],
) -> dict[str, Any]:
    """Get attributes for emergency level binary sensors.

    Args:
        data: Coordinator data.
        levels: Alert level(s) to filter by.

    Returns:
        Dictionary of attributes for the nearest matching incident.
    """
    if isinstance(levels, str):
        levels = (levels,)

    # For location-based instances, filter by distance
    groups = _binary_incident_groups(data)
    if data.instance_type == INSTANCE_TYPE_STATE:
        matching = sorted(
            (incident for level in levels for incident in groups.nearby_by_level.get(level, ())),
            key=lambda incident: groups.nearby_rank[incident.id],
        )
    else:
        matching = [
            incident for level in levels for incident in groups.nearby_by_level.get(level, ())
        ]
    if data.instance_type != INSTANCE_TYPE_STATE:
        matching = [incident for incident in matching if incident.distance_km is not None]

    if not matching:
        return {}

    # For location-based, find nearest; for state, just take the first
    if data.instance_type != INSTANCE_TYPE_STATE:
        nearest = min(
            matching,
            key=lambda i: i.distance_km if i.distance_km is not None else float("inf"),
        )
        return {
            "count": len(matching),
            "nearest_headline": nearest.headline,
            "nearest_distance_km": (
                round(nearest.distance_km, 1) if nearest.distance_km is not None else None
            ),
            "nearest_direction": nearest.direction,
        }
    else:
        # For state instances, just return count and first incident
        first = matching[0]
        return {
            "count": len(matching),
            "headline": first.headline,
        }


def _highest_location_alert_level(data: CoordinatorData) -> str:
    """Return the most severe known level among nearby and containing incidents."""
    priorities = {
        AlertLevel.INFORMATION: 0,
        AlertLevel.ADVICE: 1,
        AlertLevel.WATCH_AND_ACT: 2,
        AlertLevel.EMERGENCY: 3,
    }
    known = [
        level
        for level in (data.highest_alert_level, data.highest_containing_alert_level)
        if level in priorities
    ]
    return max(known, key=priorities.__getitem__) if known else ""


def _is_active_alert(data: CoordinatorData) -> bool:
    """Check if there's an active alert in the monitored area.

    State mode: any incident in the state.
    Zone mode (issue #177): the monitored point is inside any incident polygon
    (containing_count > 0) or any incident centroid is within its radius
    (nearby_count > 0).
    Person mode: active_alert follows the configured radius only; warning-level
    binaries include an incident whose polygon contains the monitored point.
    """
    if data.instance_type == INSTANCE_TYPE_STATE:
        return data.total_count > 0
    nearby = data.nearby_count is not None and data.nearby_count > 0
    if data.instance_type == INSTANCE_TYPE_ZONE:
        return nearby or bool(data.containing_incidents)
    return nearby


# Sensors for all instance types (based on highest_alert_level which works for all)
BINARY_SENSOR_DESCRIPTIONS: tuple[ABCEmergencyBinarySensorEntityDescription, ...] = (
    ABCEmergencyBinarySensorEntityDescription(
        key="active_alert",
        translation_key="active_alert",
        device_class=BinarySensorDeviceClass.SAFETY,
        is_on_fn=_is_active_alert,
    ),
    ABCEmergencyBinarySensorEntityDescription(
        key="emergency_warning",
        translation_key="emergency_warning",
        device_class=BinarySensorDeviceClass.SAFETY,
        is_on_fn=lambda data: _highest_location_alert_level(data) == AlertLevel.EMERGENCY,
        attr_fn=lambda data: (
            _get_emergency_attrs(data, AlertLevel.EMERGENCY)
            if data.instance_type == INSTANCE_TYPE_STATE
            else _get_location_emergency_attrs(data, AlertLevel.EMERGENCY)
        ),
    ),
    ABCEmergencyBinarySensorEntityDescription(
        key="watch_and_act",
        translation_key="watch_and_act",
        device_class=BinarySensorDeviceClass.SAFETY,
        is_on_fn=lambda data: (
            _highest_location_alert_level(data)
            in (
                AlertLevel.EMERGENCY,
                AlertLevel.WATCH_AND_ACT,
            )
        ),
        attr_fn=lambda data: (
            _get_emergency_attrs(data, (AlertLevel.EMERGENCY, AlertLevel.WATCH_AND_ACT))
            if data.instance_type == INSTANCE_TYPE_STATE
            else _get_location_emergency_attrs(
                data, (AlertLevel.EMERGENCY, AlertLevel.WATCH_AND_ACT)
            )
        ),
    ),
    ABCEmergencyBinarySensorEntityDescription(
        key="advice",
        translation_key="advice",
        device_class=BinarySensorDeviceClass.SAFETY,
        is_on_fn=lambda data: (
            _highest_location_alert_level(data)
            in (
                AlertLevel.EMERGENCY,
                AlertLevel.WATCH_AND_ACT,
                AlertLevel.ADVICE,
            )
        ),
        attr_fn=lambda data: (
            _get_emergency_attrs(
                data, (AlertLevel.EMERGENCY, AlertLevel.WATCH_AND_ACT, AlertLevel.ADVICE)
            )
            if data.instance_type == INSTANCE_TYPE_STATE
            else _get_location_emergency_attrs(
                data, (AlertLevel.EMERGENCY, AlertLevel.WATCH_AND_ACT, AlertLevel.ADVICE)
            )
        ),
    ),
)


def _get_containment_attributes_for_level(
    data: CoordinatorData,
    levels: tuple[str, ...],
) -> dict[str, Any]:
    """Get containment attributes filtered by alert level(s).

    Args:
        data: Coordinator data.
        levels: Tuple of alert levels to include.

    Returns:
        Dictionary with count and filtered incidents list.
    """
    groups = _binary_incident_groups(data)
    matching = [
        dict(attributes)
        for incident, (_, attributes) in zip(
            groups.containing_ordered, groups.containing_attrs_by_incident, strict=True
        )
        if incident.alert_level in levels
    ]
    return {"count": len(matching), "incidents": matching}


def _get_inside_polygon_attributes(data: CoordinatorData) -> dict[str, Any]:
    """Get attributes for the inside_polygon sensor.

    Args:
        data: Coordinator data.

    Returns:
        Dictionary with containing_count, highest_alert_level, and incidents.
    """
    groups = _binary_incident_groups(data)
    return {
        "containing_count": len(groups.containing_ordered),
        "highest_alert_level": data.highest_containing_alert_level,
        "highest_official_warning_tier": data.highest_containing_official_warning_tier,
        "incidents": [dict(attributes) for attributes in groups.inside_polygon_attrs],
    }


# Containment binary sensors - only for zone/person instances
CONTAINMENT_BINARY_SENSOR_DESCRIPTIONS: tuple[ABCEmergencyBinarySensorEntityDescription, ...] = (
    ABCEmergencyBinarySensorEntityDescription(
        key="inside_polygon",
        translation_key="inside_polygon",
        device_class=BinarySensorDeviceClass.SAFETY,
        is_on_fn=lambda data: data.inside_polygon,
        attr_fn=_get_inside_polygon_attributes,
        location_only=True,
    ),
    ABCEmergencyBinarySensorEntityDescription(
        key="inside_emergency_warning",
        translation_key="inside_emergency_warning",
        device_class=BinarySensorDeviceClass.SAFETY,
        is_on_fn=lambda data: data.inside_emergency_warning,
        attr_fn=lambda data: _get_containment_attributes_for_level(data, (AlertLevel.EMERGENCY,)),
        location_only=True,
    ),
    ABCEmergencyBinarySensorEntityDescription(
        key="inside_watch_and_act",
        translation_key="inside_watch_and_act",
        device_class=BinarySensorDeviceClass.SAFETY,
        is_on_fn=lambda data: data.inside_watch_and_act,
        attr_fn=lambda data: _get_containment_attributes_for_level(
            data, (AlertLevel.EMERGENCY, AlertLevel.WATCH_AND_ACT)
        ),
        location_only=True,
    ),
    ABCEmergencyBinarySensorEntityDescription(
        key="inside_advice",
        translation_key="inside_advice",
        device_class=BinarySensorDeviceClass.SAFETY,
        is_on_fn=lambda data: data.inside_advice,
        attr_fn=lambda data: _get_containment_attributes_for_level(
            data, (AlertLevel.EMERGENCY, AlertLevel.WATCH_AND_ACT, AlertLevel.ADVICE)
        ),
        location_only=True,
    ),
)


class ABCEmergencyBinarySensor(ABCEmergencyEntity, BinarySensorEntity):
    """Binary sensor entity for ABC Emergency."""

    _unrecorded_attributes = frozenset({"incidents"})

    entity_description: ABCEmergencyBinarySensorEntityDescription

    def __init__(
        self,
        coordinator: ABCEmergencyCoordinator,
        config_entry: ConfigEntry,
        description: ABCEmergencyBinarySensorEntityDescription,
    ) -> None:
        """Initialize the binary sensor.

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
        """Unknown incomplete coverage is unavailable, never a false safe state."""
        if not super().available:
            return False
        if self.data.feed_incomplete:
            # A positive individual binary remains useful; otherwise do not
            # infer off because missing Advice/unclassified coverage can hide a
            # higher tier. Only that same binary's positive result is decisive.
            positive = self.entity_description.is_on_fn(self.data)
            return bool(positive)
        return True

    @property
    def is_on(self) -> bool:
        """Return true if there is an active alert."""
        return self.entity_description.is_on_fn(self.data)

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        """Return extra state attributes.

        Includes containing_entity_ids for containment sensors when available,
        enabling map cards to dynamically discover geo_location entities.
        """
        if self.entity_description.attr_fn:
            attrs = self.entity_description.attr_fn(self.data)
            # Add containing_entity_ids for any sensor with an incidents list
            if "incidents" in attrs:
                # An unmatched marker shows the nearby observation, not proof of
                # containment. Keep the sensor and incident attributes positive.
                attrs["containing_entity_ids"] = self._marker_entity_ids(
                    [
                        incident
                        for incident in attrs["incidents"]
                        if incident["id"] not in self.data.unmatched_containment_marker_ids
                    ]
                )
            return attrs
        return None


class ABCEmergencyPersonBinarySensor(ABCEmergencyBinarySensor):
    """Keep Person proximity and incident references live but out of Recorder attributes."""

    _unrecorded_attributes = ABCEmergencyBinarySensor._unrecorded_attributes | frozenset(
        {
            "friendly_name",
            "nearest_distance_km",
            "nearest_direction",
            "nearest_headline",
            "headline",
            "containing_entity_ids",
        }
    )


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up ABC Emergency binary sensors.

    Args:
        hass: Home Assistant instance.
        entry: Config entry being set up.
        async_add_entities: Callback to add entities.
    """
    coordinator: ABCEmergencyCoordinator = hass.data[DOMAIN][entry.entry_id]

    entity_class = (
        ABCEmergencyPersonBinarySensor
        if coordinator.instance_type == INSTANCE_TYPE_PERSON
        else ABCEmergencyBinarySensor
    )
    entities: list[ABCEmergencyBinarySensor] = [
        entity_class(coordinator, entry, description) for description in BINARY_SENSOR_DESCRIPTIONS
    ]

    # Add containment sensors only for zone/person instances
    # State mode doesn't have a monitored point for containment detection
    if coordinator.instance_type in (INSTANCE_TYPE_ZONE, INSTANCE_TYPE_PERSON):
        entities.extend(
            entity_class(coordinator, entry, description)
            for description in CONTAINMENT_BINARY_SENSOR_DESCRIPTIONS
        )

    async_add_entities(entities)
