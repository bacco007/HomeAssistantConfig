"""Data models for ABC Emergency integration.

This module defines dataclasses for representing emergency incidents
and coordinator data in a type-safe manner.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import TYPE_CHECKING, Any, Protocol, get_args

from .const import EventLabelLiteral

if TYPE_CHECKING:
    from .const import StoredPolygon
    from .helpers_geo import ExclusionHull


class _NoticeTimes(Protocol):
    """Anything that carries the source notice times (#479)."""

    @property
    def notice_effective(self) -> datetime | None: ...

    @property
    def notice_sent(self) -> datetime | None: ...


def notice_time_attributes(record: _NoticeTimes) -> dict[str, str | None]:
    """Return both notice times in the ``updated`` format: ISO 8601 or None.

    ``notice_effective`` is when the notice takes effect according to the
    source. It is not a hazard start time and the feed has no expiry (#479).
    """
    return {
        "notice_effective": (
            record.notice_effective.isoformat() if record.notice_effective else None
        ),
        "notice_sent": record.notice_sent.isoformat() if record.notice_sent else None,
    }


@dataclass
class Coordinate:
    """Geographic coordinate.

    Represents a point on Earth using latitude and longitude.

    Attributes:
        latitude: Latitude in degrees (-90 to 90).
        longitude: Longitude in degrees (-180 to 180).
    """

    latitude: float
    longitude: float


@dataclass
class EmergencyIncident:
    """Processed emergency incident.

    Represents a single emergency incident with all relevant details
    for display and alerting purposes.

    Attributes:
        id: Unique identifier for the incident (e.g., "AUREMER-...").
        headline: Brief headline describing the incident location.
        alert_level: Compatibility AWS level; empty when source does not explicitly provide a known tier.
        alert_text: Human-readable official tier label; empty when no known AWS tier is provided.
        hazard_severity: Raw ABC prepared hazard severity, independent from the AWS tier.
        official_warning_tier: Explicit recognized AWS tier (Emergency Warning, Watch and Act, Advice) or None.
        event_type: Type of incident (e.g., Bushfire, Flood, Storm).
        event_icon: Icon category (fire, weather, heat, other).
        status: Current status of the incident (e.g., "Being controlled").
        size: Affected area size (e.g., "100 ha").
        source: Reporting agency (e.g., "NSW Rural Fire Service").
        location: Geographic coordinates of the incident centroid.
        updated: Last update timestamp.
        distance_km: Distance from monitored location in kilometers.
        bearing: Bearing from monitored location in degrees (0-360).
        direction: Compass direction from monitored location (N, NE, E, etc.).
        geometry_type: Original geometry type (Point, Polygon, MultiPolygon, GeometryCollection).
        polygons: List of stored polygons for point-in-polygon testing.
        has_polygon: Whether this incident has polygon data for containment testing.
        area_description: Concise plain-text description of the affected area
            (feature ``areaDesc``), or None when the source omits it.
        summary: Plain-text incident summary (feature ``textSummary``), or None
            when the source omits it. Never the official protective action.
        source_name: Attributed source agency name (feature ``orgName``), or
            None when the source omits it. Falls back to ``source`` for display.
        source_url: Attributed source agency homepage (feature ``orgWeb``), or
            None when the source omits it. Never the official warning action.
        abc_radio_station: Affected ABC local radio station brand name
            (feature ``affectedAbcRegion.brandName``), or None when the source
            omits regional metadata. Never a frequency or streaming address.
        abc_radio_url: Public, user-initiated ABC local radio live-audio link
            built only from a safe region slug, or None when no safe link can
            be built. Never fetched, polled, or autoplayed by the integration.
        notice_effective: When the notice takes effect according to the source
            (feature ``effective``), or None. Not when the hazard starts, and
            never used to delay, hide, rank or deactivate anything (#479).
        notice_sent: When the source sent the notice (feature ``sent``), or None.
    """

    id: str
    headline: str
    alert_level: str
    alert_text: str
    event_type: str
    event_icon: str
    status: str | None
    size: str | None
    source: str
    location: Coordinate
    updated: datetime | None
    hazard_severity: str = ""
    official_warning_tier: str | None = None
    warning_freshness: str = "current"
    warning_age_seconds: int | None = None
    instructions: str | None = None
    warning_url: str | None = None
    distance_km: float | None = None
    bearing: float | None = None
    direction: str | None = None
    geometry_type: str | None = None
    polygons: list[StoredPolygon] | None = None
    has_polygon: bool = False
    contains_point: bool | None = None
    area_description: str | None = None
    summary: str | None = None
    source_name: str | None = None
    source_url: str | None = None
    abc_radio_station: str | None = None
    abc_radio_url: str | None = None
    # Display only (#479). Excluded from repr and equality so that a time can
    # never influence selection, de-duplication or any existing comparison.
    notice_effective: datetime | None = field(default=None, repr=False, compare=False)
    notice_sent: datetime | None = field(default=None, repr=False, compare=False)
    # Cache for prepared Shapely geometries (not serializable, excluded from repr)
    _prepared_polygons: list[Any] | None = field(default=None, repr=False, compare=False)
    _prepared_polygon_source: list[StoredPolygon] | None = field(
        default=None, repr=False, compare=False
    )
    # Set only by the worker step, for parts that are not prepared (#253).
    _exclusion_hulls: list[ExclusionHull] = field(default_factory=list, repr=False, compare=False)
    _tier_consistent: bool = field(default=False, repr=False, compare=False)
    _tier_absent: bool = field(default=False, repr=False, compare=False)
    _geometry_corroborated: bool = field(default=False, repr=False, compare=False)
    _area_preserved: bool = field(default=False, repr=False, compare=False)
    _archive_explicitly_null: bool = field(default=False, repr=False, compare=False)


@dataclass(frozen=True)
class NotificationIncident:
    """The one incident a notification should describe for a monitored location.

    Selected once per coordinator update across incidents whose polygon contains
    the monitored point OR whose centroid is within the configured radius. Every
    field is copied from that single incident, so a notification never pairs one
    incident's tier with another incident's headline or distance.

    Attributes:
        id: Stable incident id; the identity of the selected incident.
        headline: The incident's own headline (may be blank).
        official_warning_tier: Explicitly issued AWS tier, or None when the source
            issued no recognized tier (a hazard, never an inferred warning).
        contains_point: True only when this incident's polygon contains the point.
        distance_km: Distance to the incident's reported location, or None.
        event_type: Incident type (e.g. Bushfire, Flood).
        hazard_severity: Raw source hazard severity, independent from the tier.
        warning_url: Validated absolute ABC warning link copied from the
            selected incident, or None when the source path was empty or
            unsafe (issue #140). Never a synthesized or guessed link.
        notice_id: Selection number of this feed record (issue #286),
            constant while it stays selected. A new number means a tiered record,
            level or covering area newly selected here, not a newly issued
            warning. None when untiered, or selected again after it had one.
        notice_effective: The selected incident's own source ``effective`` time,
            or None. Not a hazard start time (#479).
        notice_sent: The selected incident's own source ``sent`` time, or None.
    """

    id: str
    headline: str
    official_warning_tier: str | None
    contains_point: bool
    distance_km: float | None
    event_type: str
    hazard_severity: str
    warning_url: str | None = None
    notice_id: int | None = None
    notice_effective: datetime | None = field(default=None, compare=False)
    notice_sent: datetime | None = field(default=None, compare=False)


@dataclass
class CoordinatorData:
    """Data returned by the coordinator.

    Contains all processed emergency data for consumption by entities.

    Attributes:
        incidents: List of all processed emergency incidents.
        total_count: Total number of incidents in the state.
        nearby_count: Number of incidents within the configured radius.
        nearest_distance_km: Distance to the nearest incident in kilometers.
        nearest_incident: Reference to the nearest incident, if any.
        highest_alert_level: Compatibility level bucket for explicit AWS tiers.
        highest_official_warning_tier: Highest explicit AWS tier or empty when none is issued.
        highest_hazard_severity: Highest source severity, separate from an official tier.
        incidents_by_type: Count of incidents grouped by event type. Zone and
            Person entries count incidents that are nearby or cover the location,
            one per ID (#477). Used by diagnostics; count sensors read the lists.
        instance_type: Type of instance (state, zone, person).
        location_available: Whether location is available (for person mode).
        current_latitude: Current latitude used for calculations.
        current_longitude: Current longitude used for calculations.
        containing_incidents: List of incidents whose polygons contain the monitored point.
        inside_polygon: True if monitored point is inside any incident polygon.
        inside_emergency_warning: True if inside polygon with extreme alert level.
        inside_watch_and_act: True if inside polygon with severe or higher alert level.
        inside_advice: True if inside polygon with moderate or higher alert level.
        highest_containing_alert_level: Compatibility level bucket among containing incidents.
        highest_containing_official_warning_tier: Highest explicitly issued AWS tier in containment.
        notification_incident: Single incident selected for notifications (zone/person only).
        last_successful_feed_check: UTC time of the last ABC response processed successfully,
            or None before the first success. Separate from incident update times.
        feed_complete: Whether all source records could be parsed.
        feed_incomplete: Whether source data may omit warnings or records.
    """

    incidents: list[EmergencyIncident] = field(default_factory=list)
    total_count: int = 0
    nearby_count: int | None = None
    nearest_distance_km: float | None = None
    nearest_incident: EmergencyIncident | None = None
    highest_alert_level: str = ""
    highest_official_warning_tier: str = ""
    highest_hazard_severity: str = ""
    incidents_by_type: dict[str, int] = field(default_factory=dict)
    instance_type: str = "state"
    location_available: bool = True
    current_latitude: float | None = None
    current_longitude: float | None = None
    containing_incidents: list[EmergencyIncident] = field(default_factory=list)
    inside_polygon: bool = False
    inside_emergency_warning: bool = False
    inside_watch_and_act: bool = False
    inside_advice: bool = False
    highest_containing_alert_level: str = ""
    highest_containing_official_warning_tier: str = ""
    notification_incident: NotificationIncident | None = None
    last_successful_feed_check: datetime | None = None
    alert_unclassified: bool = False
    feed_incomplete: bool = False
    # A malformed refresh makes borrowed containment evidence unsafe until a
    # subsequent complete refresh validates it again (#298).
    malformed_feed: bool = False
    # Containment can remain positive while its one marker represents a different,
    # nearby observation. No link does not mean no containment (#298).
    unmatched_containment_marker_ids: frozenset[str] = frozenset()
    # Source identity is not established for every observation in this snapshot.
    # Exact repeats do not by themselves make an ID ambiguous (#282, #298).
    ambiguous_ids: bool = False
    conflicting_source_ids: frozenset[str] = frozenset()
    geometry_generation: int | None = None
    # Current check only, not a property of retained warnings or the location.
    polygon_rejected: bool = False
    # Unusable boundary parts in this check, including distant ones ruled out.
    rejected_polygon_count: int = 0
    source_conflict: bool = False
    # Positive evidence for Data Check, not a guarantee about upstream omissions.
    state_responses_verified: bool = False
    # Partial polls can hide overlapping hazards behind one displayed ID or
    # carry retained Person polygons from a different fix.
    # Empty means no verified match; None uses the normal containing list.
    _polled_covering_hazards: frozenset[str] | None = field(default=None, repr=False)
    _sensor_projection: object | None = field(default=None, init=False, repr=False, compare=False)
    _binary_projection: object | None = field(default=None, init=False, repr=False, compare=False)

    @property
    def feed_complete(self) -> bool:
        """Whether this snapshot can prove that no warning is active."""
        return not self.feed_incomplete


_EVENT_TYPES: frozenset[str] = frozenset(get_args(EventLabelLiteral))


@dataclass(frozen=True, slots=True)
class DiagnosticCounts:
    """Earlier counts need neither the monitored fix nor individual warnings."""

    total_count: int
    nearby_count: int | None
    containing_count: int
    inside_polygon: bool
    incidents_by_type: tuple[tuple[str, int], ...]

    @classmethod
    def from_data(cls, data: CoordinatorData) -> DiagnosticCounts:
        """Discard upstream labels before retaining or reporting counts."""
        known: dict[str, int] = {}
        for label, count in data.incidents_by_type.items():
            key = label if label in _EVENT_TYPES else "unrecognised"
            known[key] = known.get(key, 0) + count
        return cls(
            data.total_count,
            data.nearby_count,
            len(data.containing_incidents),
            data.inside_polygon,
            tuple(known.items()),
        )
