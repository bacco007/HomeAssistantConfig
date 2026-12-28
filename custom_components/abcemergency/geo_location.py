"""Geo location platform for ABC Emergency integration.

This module provides geo location entities that display emergency incidents
as markers on the Home Assistant map.
"""

from __future__ import annotations

import logging
from collections.abc import Callable
from typing import TYPE_CHECKING, Any
from weakref import WeakValueDictionary

from homeassistant.components.geo_location import GeolocationEvent
from homeassistant.const import STATE_UNAVAILABLE, UnitOfLength
from homeassistant.core import HomeAssistant, State, callback
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from homeassistant.util import slugify
from homeassistant.util.hass_dict import HassKey

from .const import (
    CONF_INSTANCE_TYPE,
    DOMAIN,
    INSTANCE_TYPE_PERSON,
    MARKER_MANAGER_CONTEXT,
    GeoJSONMultiPolygon,
    GeoJSONPolygon,
)
from .coordinator import ABCEmergencyCoordinator
from .entity import entity_source_for_entry, scoped_marker_entity_id, scoped_marker_prefix
from .marker_retirement import MarkerIdentity, MarkerRetirement
from .models import CoordinatorData, EmergencyIncident, notice_time_attributes
from .warning_levels import format_warning_age, warning_status_label

if TYPE_CHECKING:
    from homeassistant.config_entries import ConfigEntry

_LOGGER = logging.getLogger(__name__)


def _get_instance_source(entry: ConfigEntry) -> str:
    """Generate an instance-based source identifier for geo-location filtering.

    Uses the entry's frozen entity-identity source (e.g., "ABC Emergency (Your Zone)")
    as the source for map card filtering. This stays fixed even after
    Reconfigure (#143) replaces the entry's live title, so existing markers
    and automations that reference them are unaffected.

    Args:
        entry: The config entry for this integration instance.

    Returns:
        The frozen entity-identity source string, or a default if none.
    """
    return entity_source_for_entry(entry)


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

    _attr_unique_id: str
    _attr_should_poll = False
    _attr_unit_of_measurement = UnitOfLength.KILOMETERS
    # Keep geometry and derived warning age live, but not in Recorder history.
    _unrecorded_attributes = frozenset({"geojson", "warning_age_seconds", "warning_age_text"})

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
        self._incident_id = incident.id
        self._incident: EmergencyIncident | None = incident
        self._omitted_state: State | None = None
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
        """Return latitude of the event when the incident is in this snapshot."""
        if self._incident is None:
            return None
        return self._incident.location.latitude

    @property
    def longitude(self) -> float | None:
        """Return longitude of the event when the incident is in this snapshot."""
        if self._incident is None:
            return None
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
        return self._incident is not None and (data is None or data.location_available)

    @property
    def distance(self) -> float | None:
        """Return distance from home when the incident is in this snapshot."""
        if self._incident is None:
            return None
        return self._incident.distance_km

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return extra state attributes."""
        if self._incident is None:
            return {}

        attrs: dict[str, Any] = {
            "alert_level": self._incident.alert_level,
            "alert_text": self._incident.alert_text,
            "official_warning_tier": self._incident.official_warning_tier,
            "hazard_severity": self._incident.hazard_severity,
            "warning_freshness": self._incident.warning_freshness,
            "warning_age_seconds": self._incident.warning_age_seconds,
            "warning_age_text": (
                format_warning_age(self._incident.warning_age_seconds)
                if self._incident.warning_age_seconds is not None
                else None
            ),
            "warning_status": warning_status_label(self._incident.warning_freshness),
            "event_type": self._incident.event_type,
            "event_icon": self._incident.event_icon,
            "status": self._incident.status,
            "agency": self._incident.source,  # Renamed from 'source' to avoid conflict with geo_location source property
            "direction": self._incident.direction,
            "updated": self._incident.updated.isoformat() if self._incident.updated else None,
            **notice_time_attributes(self._incident),
            "warning_url": self._incident.warning_url,
        }
        if self._incident.size:
            attrs["size"] = self._incident.size

        # Affected area, plain-text summary, and attributed source (issue #141).
        # Missing fields are omitted rather than shown as empty/placeholder text.
        if self._incident.area_description:
            attrs["area_description"] = self._incident.area_description
        if self._incident.summary:
            attrs["summary"] = self._incident.summary
        if self._incident.source_name:
            attrs["source_name"] = self._incident.source_name
        if self._incident.source_url:
            attrs["source_url"] = self._incident.source_url

        # Affected ABC local radio station: plain brand name plus a verified,
        # user-initiated link only (issue #147). Omitted, not blank, when the
        # source carries no regional metadata.
        if self._incident.abc_radio_station:
            attrs["abc_radio_station"] = self._incident.abc_radio_station
        if self._incident.abc_radio_url:
            attrs["abc_radio_url"] = self._incident.abc_radio_url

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
        polygons = self._incident.polygons if self._incident is not None else None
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

    async def async_added_to_hass(self) -> None:
        """Publish the entity ID HA assigned (issue #255).

        HA removes and re-adds an entity on rename, so this also covers renames.
        """
        await super().async_added_to_hass()
        if (pending := self.coordinator.hass.data.get(_PENDING)) and pending.get(
            self._attr_unique_id
        ) is self:
            del pending[self._attr_unique_id]
        self._omitted_state = None
        # Admission can follow a poll we missed while detached. Sync before
        # publishing the reference or letting HA write the first state.
        self._sync_incident()
        self.async_on_remove(
            self.coordinator.marker_ids.async_add(self._incident_id, self.entity_id)
        )

    @callback
    def _handle_coordinator_update(self) -> None:
        """Handle updated data from the coordinator."""
        self._sync_incident()
        # Do not report thousands of unchanged omissions on every poll. Only
        # skip our own unavailable state; repair removed or replaced states.
        if (
            self._incident is None
            and self._omitted_state is not None
            and self.coordinator.hass.states.get(self.entity_id) is self._omitted_state
        ):
            return
        self._omitted_state = None
        self.async_write_ha_state()
        if self._incident is None:
            state = self.coordinator.hass.states.get(self.entity_id)
            if state is not None and state.state == STATE_UNAVAILABLE:
                self._omitted_state = state

    def _sync_incident(self) -> None:
        """Read the current snapshot without publishing an intermediate state."""
        # Look up this incident in the shared per-refresh index (issue #135)
        # instead of scanning the feed for this marker's own ID.
        # Preserve identity and the last display name, not the entire omitted
        # incident (including its polygon rings) for the lifetime of the entry.
        self._incident = self._index.lookup(self.coordinator.data).get(self._incident_id)
        if self._incident is not None:
            self._attr_name = self._incident.headline


class ABCEmergencyPersonGeolocationEvent(ABCEmergencyGeolocationEvent):
    """Keep the incident point and identifying details out of distance attributes."""

    _unrecorded_attributes = ABCEmergencyGeolocationEvent._unrecorded_attributes | frozenset(
        {
            "direction",
            "latitude",
            "longitude",
            # Geometry classification can narrow a match to a public report.
            "has_polygon",
            "geometry_type",
            "friendly_name",
            # The entry label, free-form card fields and exact source time
            # can identify a public warning even on a renamed marker.
            "source",
            "hazard_severity",
            "event_type",
            "event_icon",
            "status",
            "size",
            "updated",
            "notice_effective",
            "notice_sent",
            "warning_url",
            "agency",
            "area_description",
            "summary",
            "source_name",
            "source_url",
            "abc_radio_station",
            "abc_radio_url",
        }
    )


_PENDING: HassKey[WeakValueDictionary[str, ABCEmergencyGeolocationEvent]] = HassKey(
    f"{DOMAIN}_pending_markers"
)


class ABCEmergencyGeoLocationManager:
    """Submit new geo location entities to Home Assistant once per entry load."""

    def __init__(
        self,
        hass: HomeAssistant,
        coordinator: ABCEmergencyCoordinator,
        async_add_entities: AddEntitiesCallback,
        instance_source: str = "abc_emergency",
        person_mode: bool = False,
        entry_id: str | None = None,
    ) -> None:
        """Initialize the manager.

        Args:
            hass: Home Assistant instance.
            coordinator: The data update coordinator.
            async_add_entities: Callback to add entities.
            instance_source: The source identifier for this instance (e.g., abc_emergency_your_zone).
        """
        self._hass = hass
        self._entry_id = entry_id
        self._pending = hass.data.setdefault(_PENDING, WeakValueDictionary())
        self._coordinator = coordinator
        self._async_add_entities = async_add_entities
        self._instance_source = instance_source
        self._entity_class = (
            ABCEmergencyPersonGeolocationEvent if person_mode else ABCEmergencyGeolocationEvent
        )
        self._submitted_ids: set[str] = set()
        self._index = _MarkerIndex()
        # Runs after each update; set only by a loaded config entry (#124).
        self.after_update: Callable[[], None] | None = None

    @callback
    def async_update(self) -> None:
        """Update geo location entities based on current data."""
        if self._coordinator.data is None:
            return

        by_id = self._index.lookup(self._coordinator.data)
        new_ids = {incident_id for incident_id in by_id if incident_id not in self._submitted_ids}
        if new_ids:
            new_entities = [
                self._entity_class(
                    self._coordinator,
                    by_id[incident_id],
                    instance_source=self._instance_source,
                    index=self._index,
                )
                for incident_id in new_ids
            ]
            if self._entry_id is not None:
                for marker in new_entities:
                    self._reserve_identity(marker, self._entry_id)
            self._async_add_entities(new_entities)
            # HA owns admitted entities. Keep the IDs across omissions, until
            # retirement deletes the marker (#124). Hold no rejected objects.
            self._submitted_ids.update(new_ids)
        if self.after_update is not None:
            self.after_update()

    @callback
    def async_forget(self, incident_id: str) -> None:
        """Let a returning incident get a new marker after its row was deleted."""
        self._submitted_ids.discard(incident_id)

    def _reserve_identity(self, marker: ABCEmergencyGeolocationEvent, entry_id: str) -> None:
        """Resolve ownership before HA can adopt another entry's registry row."""
        registry = er.async_get(self._hass)
        legacy = marker._attr_unique_id
        scoped = scoped_marker_prefix(entry_id) + marker._incident_id.encode().hex()
        # Keep a scoped identity even when the original owner has since gone.
        # Core also restores customizations for recently deleted unique IDs.
        deleted = registry.deleted_entities
        existing = registry.async_get_entity_id("geo_location", DOMAIN, legacy)
        if existing is not None:
            if registry.entities[existing].config_entry_id == entry_id:
                return
        elif (
            (prior := deleted.get(("geo_location", DOMAIN, legacy))) is None
            or prior.config_entry_id == entry_id
        ) and not (
            legacy in self._pending
            or registry.async_get_entity_id("geo_location", DOMAIN, scoped)
            or ("geo_location", DOMAIN, scoped) in deleted
        ):
            # Two callbacks can submit before either entity is registered.
            # Do not keep rejected or detached marker payloads alive.
            self._pending[legacy] = marker
            return

        marker._attr_unique_id = scoped
        # A rename can free the original slug while its history still exists.
        marker.entity_id = scoped_marker_entity_id(marker.entity_id, scoped)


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
        hass,
        coordinator,
        async_add_entities,
        instance_source=instance_source,
        person_mode=entry.data.get(CONF_INSTANCE_TYPE) == INSTANCE_TYPE_PERSON,
        entry_id=entry.entry_id,
    )

    # Initial population
    manager.async_update()

    # Subscribe to updates
    entry.async_on_unload(
        coordinator.async_add_listener(manager.async_update, MARKER_MANAGER_CONTEXT)
    )

    # Delete unchanged markers absent from complete checks for 30 days (#124).
    retirement = MarkerRetirement(
        hass,
        entry,
        coordinator,
        MarkerIdentity(entry.entry_id, instance_source),
        manager.async_forget,
    )
    retirement.async_register()
    manager.after_update = retirement.async_schedule
    retirement.async_schedule()
