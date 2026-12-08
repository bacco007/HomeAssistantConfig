"""Geo location platform for ABC Emergency integration.

This module provides geo location entities that display emergency incidents
as markers on the Home Assistant map.
"""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING, Any

from homeassistant.components.geo_location import GeolocationEvent
from homeassistant.const import UnitOfLength
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from homeassistant.util import slugify

from .const import DOMAIN, GeoJSONMultiPolygon, GeoJSONPolygon
from .coordinator import ABCEmergencyCoordinator
from .models import CoordinatorData, EmergencyIncident

if TYPE_CHECKING:
    from homeassistant.config_entries import ConfigEntry

_LOGGER = logging.getLogger(__name__)


def _get_instance_source(entry: ConfigEntry) -> str:
    """Generate an instance-based source identifier for geo-location filtering.

    Uses the config entry title directly (e.g., "ABC Emergency (Your Zone)")
    as the source for map card filtering.

    Args:
        entry: The config entry for this integration instance.

    Returns:
        The entry title as the source string, or a default if no title.
    """
    return entry.title or "ABC Emergency"


def _marker_incidents(data: CoordinatorData) -> list[EmergencyIncident]:
    """Return nearby incidents plus containing incidents outside every radius.

    Containing incidents whose centroid is beyond the configured radius are not
    in ``data.incidents`` (nearby), but containment sensors advertise their
    geo_location entity IDs, so a marker must exist for them (issue #127).

    Args:
        data: The coordinator data.

    Returns:
        Unique incidents in nearby order, followed by containing-only incidents.
    """
    incidents = list(data.incidents)
    seen = {incident.id for incident in incidents}
    for incident in data.containing_incidents:
        if incident.id not in seen:
            seen.add(incident.id)
            incidents.append(incident)
    return incidents


class _MarkerIndex:
    """Shared ID lookup over the marker incidents of one coordinator refresh.

    The coordinator hands out one ``CoordinatorData`` object per refresh, so
    the index is rebuilt only when that object identity changes. Every marker
    of a refresh then shares one feed pass instead of each marker scanning
    the feed for its own ID (issue #135).
    """

    def __init__(self) -> None:
        """Initialize an empty index with no cached refresh."""
        self._data: CoordinatorData | None = None
        self._by_id: dict[str, EmergencyIncident] = {}

    def lookup(self, data: CoordinatorData | None) -> dict[str, EmergencyIncident]:
        """Return the marker incidents keyed by ID for the given refresh.

        Args:
            data: The coordinator data of the current refresh, or None.

        Returns:
            Mapping of incident ID to its marker incident, built once per
            distinct ``data`` object and reused for every marker that shares it.
        """
        if data is not self._data:
            by_id: dict[str, EmergencyIncident] = {}
            if data is not None:
                for incident in _marker_incidents(data):
                    by_id[incident.id] = incident
            self._data = data
            self._by_id = by_id
        return self._by_id


class ABCEmergencyGeolocationEvent(
    CoordinatorEntity[ABCEmergencyCoordinator],
    GeolocationEvent,
):
    """Geo location event for an emergency incident."""

    _attr_should_poll = False
    _attr_unit_of_measurement = UnitOfLength.KILOMETERS

    def __init__(
        self,
        coordinator: ABCEmergencyCoordinator,
        incident: EmergencyIncident,
        instance_source: str = "abc_emergency",
        index: _MarkerIndex | None = None,
    ) -> None:
        """Initialize the geo location event.

        Args:
            coordinator: The data update coordinator.
            incident: The emergency incident data.
            instance_source: The source identifier for this instance (e.g., abc_emergency_your_zone).
            index: Shared per-refresh incident index; a private one is used when omitted
                (e.g. when an entity is constructed outside the manager, such as in tests).
        """
        super().__init__(coordinator)
        self._incident = incident
        self._index = index if index is not None else _MarkerIndex()
        self._instance_source = instance_source
        self._attr_unique_id = f"{instance_source}_{incident.id}"
        self._attr_name = incident.headline
        # Force predictable entity_id from unique incident ID to match sensor entity_ids
        # attribute format and avoid collisions from duplicate headlines (#103)
        self.entity_id = f"geo_location.{slugify(f'{instance_source}_{incident.id}')}"

    @property
    def source(self) -> str:
        """Return source of the event for map filtering."""
        return self._instance_source

    @property
    def latitude(self) -> float | None:
        """Return latitude of the event."""
        return self._incident.location.latitude

    @property
    def longitude(self) -> float | None:
        """Return longitude of the event."""
        return self._incident.location.longitude

    @property
    def available(self) -> bool:
        """Return whether this marker has current data for its monitored location.

        Issue #162: in person mode, ``CoordinatorData.location_available`` is
        False while the tracked person's GPS coordinates are unknown. Without
        this override the marker stayed available and kept reporting
        distance/direction computed from the last known position. State and
        zone instances always report ``location_available=True``, so they are
        unaffected.
        """
        if not super().available:
            return False
        data = self.coordinator.data
        return data is None or data.location_available

    @property
    def distance(self) -> float | None:
        """Return distance from home in km."""
        return self._incident.distance_km

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return extra state attributes."""
        attrs: dict[str, Any] = {
            "alert_level": self._incident.alert_level,
            "alert_text": self._incident.alert_text,
            "official_warning_tier": self._incident.official_warning_tier,
            "hazard_severity": self._incident.hazard_severity,
            "warning_freshness": self._incident.warning_freshness,
            "warning_age_seconds": self._incident.warning_age_seconds,
            "event_type": self._incident.event_type,
            "event_icon": self._incident.event_icon,
            "status": self._incident.status,
            "agency": self._incident.source,  # Renamed from 'source' to avoid conflict with geo_location source property
            "direction": self._incident.direction,
            "updated": self._incident.updated.isoformat(),
            "warning_url": self._incident.warning_url,
        }
        if self._incident.size:
            attrs["size"] = self._incident.size

        # Expose geometry information
        attrs["has_polygon"] = self._incident.has_polygon
        if self._incident.geometry_type:
            attrs["geometry_type"] = self._incident.geometry_type

        # Expose GeoJSON geometry for map rendering
        if self._incident.has_polygon and self._incident.polygons:
            geojson = self._build_geojson()
            if geojson:
                attrs["geojson"] = geojson

        return attrs

    def _build_geojson(self) -> GeoJSONPolygon | GeoJSONMultiPolygon | None:
        """Convert stored polygons to GeoJSON format.

        Returns:
            GeoJSON Polygon or MultiPolygon geometry, or None if no polygon data.
        """
        polygons = self._incident.polygons
        if not polygons:
            return None

        if len(polygons) == 1:
            # Single polygon - return as Polygon type
            poly = polygons[0]
            coordinates: list[list[list[float]]] = [poly["outer_ring"]]
            inner_rings = poly.get("inner_rings")
            if inner_rings:
                coordinates.extend(inner_rings)
            return GeoJSONPolygon(type="Polygon", coordinates=coordinates)
        else:
            # Multiple polygons - return as MultiPolygon type
            multi_coords: list[list[list[list[float]]]] = []
            for poly in polygons:
                coords: list[list[list[float]]] = [poly["outer_ring"]]
                inner = poly.get("inner_rings")
                if inner:
                    coords.extend(inner)
                multi_coords.append(coords)
            return GeoJSONMultiPolygon(type="MultiPolygon", coordinates=multi_coords)

    @callback
    def _handle_coordinator_update(self) -> None:
        """Handle updated data from the coordinator."""
        # Look up this incident in the shared per-refresh index (issue #135)
        # instead of scanning the feed for this marker's own ID.
        incident = self._index.lookup(self.coordinator.data).get(self._incident.id)
        if incident is not None:
            self._incident = incident
            self._attr_name = incident.headline
            self.async_write_ha_state()
            return
        # Incident no longer exists - it will be removed by the manager


class ABCEmergencyGeoLocationManager:
    """Manager for geo location entities.

    This class manages the lifecycle of geo location entities, adding new
    entities when incidents appear and tracking existing ones.
    """

    def __init__(
        self,
        hass: HomeAssistant,
        coordinator: ABCEmergencyCoordinator,
        async_add_entities: AddEntitiesCallback,
        instance_source: str = "abc_emergency",
    ) -> None:
        """Initialize the manager.

        Args:
            hass: Home Assistant instance.
            coordinator: The data update coordinator.
            async_add_entities: Callback to add entities.
            instance_source: The source identifier for this instance (e.g., abc_emergency_your_zone).
        """
        self._hass = hass
        self._coordinator = coordinator
        self._async_add_entities = async_add_entities
        self._instance_source = instance_source
        self._entities: dict[str, ABCEmergencyGeolocationEvent] = {}
        self._index = _MarkerIndex()

    @callback
    def async_update(self) -> None:
        """Update geo location entities based on current data."""
        if self._coordinator.data is None:
            return

        by_id = self._index.lookup(self._coordinator.data)
        current_ids = set(by_id)
        existing_ids = set(self._entities.keys())

        # Add new incidents
        new_ids = current_ids - existing_ids
        if new_ids:
            new_entities = [
                ABCEmergencyGeolocationEvent(
                    self._coordinator,
                    by_id[incident_id],
                    instance_source=self._instance_source,
                    index=self._index,
                )
                for incident_id in new_ids
            ]
            self._async_add_entities(new_entities)
            for entity in new_entities:
                self._entities[entity._incident.id] = entity

        # Remove old incidents
        removed_ids = existing_ids - current_ids
        for incident_id in removed_ids:
            if incident_id in self._entities:
                entity = self._entities.pop(incident_id)
                self._hass.async_create_task(entity.async_remove(force_remove=True))


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up ABC Emergency geo location platform.

    Args:
        hass: Home Assistant instance.
        entry: Config entry being set up.
        async_add_entities: Callback to add entities.
    """
    coordinator: ABCEmergencyCoordinator = hass.data[DOMAIN][entry.entry_id]

    # Generate instance-specific source for map filtering
    instance_source = _get_instance_source(entry)

    manager = ABCEmergencyGeoLocationManager(
        hass, coordinator, async_add_entities, instance_source=instance_source
    )

    # Initial population
    manager.async_update()

    # Subscribe to updates
    entry.async_on_unload(coordinator.async_add_listener(manager.async_update))
