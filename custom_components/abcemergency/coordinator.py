"""DataUpdateCoordinator for ABC Emergency.

This module provides the coordinator that manages polling the ABC Emergency API
and distributing data to all entities. It handles distance calculations, data
transformation, and aggregation of emergency incident information.

The coordinator supports three instance types:
- State: Monitors all incidents in a selected state
- Zone: Monitors incidents near a fixed location
- Person: Monitors incidents near a person's dynamic location
"""

from __future__ import annotations

import asyncio
import logging
import re
import threading
from collections.abc import Callable
from copy import deepcopy
from dataclasses import dataclass, field, replace
from datetime import UTC, datetime, timedelta
from time import monotonic
from typing import TYPE_CHECKING, Literal, NamedTuple, TypedDict, cast

from homeassistant.components.binary_sensor import BinarySensorEntity
from homeassistant.const import (
    ATTR_LATITUDE,
    ATTR_LONGITUDE,
    EVENT_HOMEASSISTANT_STOP,
    EVENT_STATE_CHANGED,
    STATE_UNAVAILABLE,
    STATE_UNKNOWN,
)
from homeassistant.core import (
    CALLBACK_TYPE,
    CoreState,
    Event,
    EventStateChangedData,
    HomeAssistant,
    State,
    callback,
)
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.json import json_bytes
from homeassistant.helpers.storage import Store
from homeassistant.helpers.update_coordinator import (
    DataUpdateCoordinator,
    UpdateFailed,
)
from homeassistant.util.file import WriteError
from homeassistant.util.hass_dict import HassKey
from homeassistant.util.json import json_loads, load_json

from .activity_anchor import activity_anchor_entity_id
from .api import ABCEmergencyClient
from .const import (
    CHECK_OVERDUE_SECONDS,
    CONF_PERSON_ENTITY_ID,
    CONF_PERSON_NAME,
    CONF_RADIUS_BUSHFIRE,
    CONF_RADIUS_EARTHQUAKE,
    CONF_RADIUS_FIRE,
    CONF_RADIUS_FLOOD,
    CONF_RADIUS_HEAT,
    CONF_RADIUS_OTHER,
    CONF_RADIUS_STORM,
    CONF_ZONE_NAME,
    DEFAULT_RADIUS_BUSHFIRE,
    DEFAULT_RADIUS_EARTHQUAKE,
    DEFAULT_RADIUS_FIRE,
    DEFAULT_RADIUS_FLOOD,
    DEFAULT_RADIUS_HEAT,
    DEFAULT_RADIUS_OTHER,
    DEFAULT_RADIUS_STORM,
    DEFAULT_SCAN_INTERVAL,
    DOMAIN,
    INCIDENT_TYPE_TO_RADIUS_CATEGORY,
    INSTANCE_TYPE_PERSON,
    INSTANCE_TYPE_STATE,
    INSTANCE_TYPE_ZONE,
    MARKER_MANAGER_CONTEXT,
    STATES,
    AffectedAbcRegion,
    AlertLevel,
    AlertLevelInfo,
    ContainmentState,
    Emergency,
    EmergencySearchResponse,
    Feature,
    FeatureAlertTypeLiteral,
    Geometry,
    GeometryCollectionGeometry,
    PolygonGeometry,
    StoredPolygon,
    TopLevelMultiPolygonGeometry,
    TopLevelPointGeometry,
    TopLevelPolygonGeometry,
)
from .entity_ids import MarkerEntityIds
from .exceptions import (
    ABCEmergencyAPIError,
    ABCEmergencyConnectionError,
    PersonEntityNotFoundError,
)
from .feed_validation import ValidatedFeed, feature_id, geometry_valid, validate_search_feed
from .helpers import (
    bearing_to_direction,
    calculate_distance,
    get_bearing,
    get_states_for_radius,
    sanitize_plain_text,
    sanitize_web_url,
)
from .helpers_geo import (
    ExclusionHull,
    boundary_settled,
    check_incident_boundary,
    check_incident_containment,
    prepare_incident_geometry,
)
from .marker_absence import MarkerAbsenceLedger
from .models import (
    Coordinate,
    CoordinatorData,
    DiagnosticCounts,
    EmergencyIncident,
    notice_time_attributes,
)
from .notification import AnnouncedWarnings, select_notification_incident
from .warning_levels import (
    abc_local_radio_url,
    highest_hazard_severity,
    official_warning_url,
    parse_source_time,
    parse_source_updated,
    resolve_warning_levels,
    warning_freshness,
)

if TYPE_CHECKING:
    from collections.abc import Mapping

    from aiohttp import ClientSession
    from homeassistant.config_entries import ConfigEntry

_LOGGER = logging.getLogger(__name__)

# Bound the aggregate load when multiple entries refresh at the same time.
_STATE_FETCH_TIMEOUT = 45
_STATE_FETCH_LIMIT = asyncio.Semaphore(4)
_STATE_FETCH_LIMIT_LOOP: asyncio.AbstractEventLoop | None = None


def _state_fetch_limit() -> asyncio.Semaphore:
    """Return a semaphore attached to the current event loop."""
    global _STATE_FETCH_LIMIT, _STATE_FETCH_LIMIT_LOOP
    loop = asyncio.get_running_loop()
    if _STATE_FETCH_LIMIT_LOOP is not loop:
        _STATE_FETCH_LIMIT = asyncio.Semaphore(4)
        _STATE_FETCH_LIMIT_LOOP = loop
    return _STATE_FETCH_LIMIT


# Priority order for alert levels (highest to lowest)
ALERT_LEVEL_PRIORITY: dict[str, int] = {
    AlertLevel.EMERGENCY: 4,
    AlertLevel.WATCH_AND_ACT: 3,
    AlertLevel.ADVICE: 2,
    AlertLevel.INFORMATION: 1,
    "": 0,
}

# Storage configuration for incident ID persistence
STORAGE_VERSION = 2  # v2: dict with timestamps instead of list
STORAGE_KEY_PREFIX = f"{DOMAIN}_seen_incidents"

# Seen incident retention (days) - incidents older than this are cleaned up
SEEN_INCIDENT_RETENTION_DAYS = 30


@dataclass(slots=True)
class _StateRequest:
    """One in-flight state read and the number of callers awaiting it."""

    task: asyncio.Task[EmergencySearchResponse]
    waiters: int = 0


# Keyed by state and by what the client talks to (session and endpoint)
_STATE_REQUESTS: HassKey[dict[tuple[str, tuple[ClientSession, str]], _StateRequest]] = HassKey(
    f"_{DOMAIN}_state_requests"
)


def _copy_response(response: EmergencySearchResponse) -> EmergencySearchResponse:
    """Copy a parsed response so no two callers share nested data."""
    try:
        # A JSON round trip is far cheaper on the event loop than deepcopy
        return cast(EmergencySearchResponse, json_loads(json_bytes(response)))
    except TypeError:
        # orjson rejects some text the response parser accepts, such as lone surrogates
        return deepcopy(response)


def _matches_state_request(response: object, state: str, feed: ValidatedFeed) -> bool | None:
    """Return False for a contradiction, None for missing evidence (#253, #485)."""
    if not isinstance(response, dict):
        return False
    name = response.get("stateName")
    scope = state.lower()
    cards = {card["id"] for card in feed.emergencies}
    # State searches can also include neighbouring states. The search count
    # describes all cards; the state count describes only the requested state.
    outside = {
        feature["id"]
        for feature in feed.features
        if (feature["properties"].get("state") or state).lower() != scope
    }
    total = response.get("incidentsNumber")
    local = response.get("stateCount")
    if (
        ("stateName" in response and (not isinstance(name, str) or name.lower() != scope))
        or ("incidentsNumber" in response and (type(total) is not int or total != len(cards)))
        or ("stateCount" in response and (type(local) is not int or local != len(cards - outside)))
    ):
        return False
    if name is None or total is None or local is None:
        return None
    return True


# The documented source IDs are ``AUREMER-`` and 32 hex digits. This grammar is wider
# than that but ASCII only: letters, digits and ``-._~``, 1 to 128 characters. It is
# a safety limit for diagnostics, not a claim about what the source may send. An ID
# outside it only withholds a count; the warning itself is handled as before.
_SAFE_SOURCE_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9._~-]{0,127}")


def _has_ambiguous_ids(response: Mapping[str, object]) -> bool:
    """Return whether raw IDs or feature states are unsafe even before filtering.

    Run on both raw lists before any state filter, so a copy that the filter drops is
    still seen. Distinct usable repeats are checked after pairing separately. A feature
    state must be one of the known state codes. If both IDs exist they must agree.
    Known rows of another state are filtered on purpose, so a count that passes this
    check still describes only the records that the filter kept. Any Unicode, format, invisible, control or non-text ID is treated
    as one that cannot be attributed to one warning (#282, #298).
    """
    # A present container must be a list. A missing ``features`` key, or an empty
    # list, is the plain baseline; any other present value (``{}``, ``""``, ``None``)
    # hides rows from the loops below and so is treated as unreadable.
    emergencies = response.get("emergencies")
    features = response.get("features", [])
    if not isinstance(emergencies, list) or not isinstance(features, list):
        return True
    for emergency in emergencies:
        emergency_id = emergency.get("id") if isinstance(emergency, dict) else None
        if not isinstance(emergency_id, str) or _SAFE_SOURCE_ID.fullmatch(emergency_id) is None:
            return True
    for feature in features:
        properties = feature.get("properties") if isinstance(feature, dict) else None
        source_id = feature_id(feature)
        state = properties.get("state") if isinstance(properties, dict) else None
        if (
            source_id is None
            or _SAFE_SOURCE_ID.fullmatch(source_id) is None
            # The same fold that the state filter applies; an unknown code is unplaced
            or not isinstance(state, str)
            or state.lower() not in STATES
        ):
            return True
    return False


@dataclass(frozen=True, slots=True)
class _SourceObservation:
    """A validated card and its match from the same source response."""

    card: Emergency
    feature: Feature | None


def _location_extreme(incident: EmergencyIncident) -> bool:
    """Prefer extreme reports in location projections, not the State inventory."""
    return incident.hazard_severity == "extreme" and (
        incident.contains_point or incident.distance_km is not None
    )


def _project_incidents(incidents: list[EmergencyIncident]) -> list[EmergencyIncident]:
    """Keep one whole observation per source ID for legacy entity IDs and counts."""
    selected: dict[str, EmergencyIncident] = {}

    def rank(incident: EmergencyIncident) -> tuple[int, bool, int, bool, float, str, str, str]:
        priority = ALERT_LEVEL_PRIORITY.get(incident.alert_level, 0)
        official = priority >= ALERT_LEVEL_PRIORITY[AlertLevel.ADVICE]
        # Keep AWS tiers first. Neither a covering nor a nearby extreme should
        # lose to the compatibility label for minor information (#278, #281).
        return (
            -priority if official else 0,
            official or not _location_extreme(incident),
            -priority,
            not incident.contains_point,
            incident.distance_km if incident.distance_km is not None else float("inf"),
            incident.headline,
            incident.source_name or incident.source,
            incident.warning_url or "",
        )

    for incident in incidents:
        prior = selected.get(incident.id)
        if prior is incident:
            # One report can be both nearby and covering (#477).
            continue
        if prior is None:
            selected[incident.id] = incident
            continue
        candidate_rank, prior_rank = rank(incident), rank(prior)
        # The final tie-breaker formats the whole report, including its boundary.
        if candidate_rank < prior_rank or (
            candidate_rank == prior_rank and repr(incident) < repr(prior)
        ):
            selected[incident.id] = incident
    return list(selected.values())


def _exact(value: datetime | None) -> str | None:
    """Compare times as published, so a different offset is a disagreement."""
    return value.isoformat() if value is not None else None


def _withhold_disputed_notice_times(incidents: list[EmergencyIncident]) -> None:
    """Publish no time that reports of one ID disagree on, never pick one (#479).

    Each time is checked on its own, including its offset; a missing value
    disagrees with a present one. The reports themselves are unchanged.
    """
    by_id: dict[str, list[EmergencyIncident]] = {}
    for incident in incidents:
        by_id.setdefault(incident.id, []).append(incident)
    for copies in by_id.values():
        if len(copies) < 2:
            continue
        if len({_exact(copy.notice_effective) for copy in copies}) > 1:
            for copy in copies:
                copy.notice_effective = None
        if len({_exact(copy.notice_sent) for copy in copies}) > 1:
            for copy in copies:
                copy.notice_sent = None


def _age_retained_reports(snapshot: CoordinatorData, now: datetime | None) -> CoordinatorData:
    """Advance source ages without changing earlier publications or joining conflicting IDs."""
    if now is None:
        return snapshot
    aged: dict[int, EmergencyIncident] = {}

    def advance(report: EmergencyIncident) -> EmergencyIncident:
        if report.updated is None:
            return report
        key = id(report)
        if key not in aged:
            freshness, seconds = warning_freshness(report.updated, now)
            # Clock rollback must not rejuvenate the same retained observation.
            aged[key] = (
                replace(report, warning_freshness=freshness, warning_age_seconds=seconds)
                if seconds > (report.warning_age_seconds or 0)
                else report
            )
        return aged[key]

    return replace(
        snapshot,
        incidents=[advance(report) for report in snapshot.incidents],
        containing_incidents=[advance(report) for report in snapshot.containing_incidents],
        nearest_incident=advance(snapshot.nearest_incident) if snapshot.nearest_incident else None,
    )


def _retain_prior_alert(prior: EmergencyIncident, observed: EmergencyIncident) -> bool:
    """Protect prior tiers without mistaking information for an official tier."""
    # Untiered extreme has an empty compatibility level. Its zero priority
    # must not cause a previous 'minor' observation to hide the new hazard.
    if prior.alert_level == AlertLevel.INFORMATION and _location_extreme(observed):
        return False
    # Neither a lower nor an unrecognised severity can confirm a covering
    # extreme's downgrade during a gap. Keep the whole aged observation,
    # but let a new extreme refresh its details or an explicit tier take priority.
    if (
        prior.contains_point
        and prior.hazard_severity == "extreme"
        and not prior.official_warning_tier
        and not observed.official_warning_tier
        and observed.hazard_severity != "extreme"
    ):
        return True
    return ALERT_LEVEL_PRIORITY.get(observed.alert_level, 0) < ALERT_LEVEL_PRIORITY.get(
        prior.alert_level, 0
    )


def _nonmatching_containment(
    nearby: list[EmergencyIncident], containing: list[EmergencyIncident]
) -> frozenset[str]:
    """Do not link a containing observation to a different observation's marker."""
    markers = {incident.id: incident for incident in nearby}
    return frozenset(
        incident.id
        for incident in containing
        if incident.id in markers and markers[incident.id] is not incident
    )


async def _async_fetch_state(
    hass: HomeAssistant,
    client: ABCEmergencyClient,
    state: str,
    reads: set[asyncio.Task[EmergencySearchResponse]] | None = None,
) -> EmergencySearchResponse:
    """Share identical in-flight state reads within this Home Assistant instance.

    Finished responses are never cached. A cancelled caller leaves the read
    running for the others; the read is cancelled when the last caller leaves.
    Each caller owns the response it receives.
    """
    requests = hass.data.setdefault(_STATE_REQUESTS, {})
    key = (state.lower(), client.request_scope)
    request = requests.get(key)
    if request is None or request.task.done():

        async def fetch() -> EmergencySearchResponse:
            async with asyncio.timeout(_STATE_FETCH_TIMEOUT):
                async with _state_fetch_limit():
                    return await client.async_get_emergencies_by_state(state)

        request = requests[key] = _StateRequest(hass.async_create_task(fetch()))

        def release(task: asyncio.Task[EmergencySearchResponse]) -> None:
            if not task.cancelled():
                task.exception()  # Every caller may be gone; do not log it as lost
            if (current := requests.get(key)) is not None and current.task is task:
                del requests[key]

        request.task.add_done_callback(release)

    request.waiters += 1
    if reads is not None:
        reads.add(request.task)
    try:
        # Unlike awaiting the task, wait() does not forward our cancellation
        await asyncio.wait([request.task])
        response: EmergencySearchResponse = request.task.result()
    finally:
        if reads is not None:
            reads.discard(request.task)
        request.waiters -= 1
        if not request.waiters and not request.task.done():
            del requests[key]
            request.task.cancel()
    # The last caller can take the original; the others need their own copy
    return _copy_response(response) if request.waiters else response


class _PersonSourceChanged(Exception):
    """The location used by a person poll changed before publication completed."""


@dataclass
class _PersonPublication:
    """Hold one candidate across synchronous state and event listeners."""

    previous: CoordinatorData | None
    last_feed_check: datetime | None
    check: CALLBACK_TYPE | None = None
    unsubscribe: CALLBACK_TYPE | None = None
    announcements: AnnouncedWarnings | None = None
    observed_containing_ids: frozenset[str] = frozenset()
    delivered_new_incident: bool = False
    diagnostics_revision: tuple[_PersonFix, datetime, str] | None = field(default=None, repr=False)


class _PersonFix(NamedTuple):
    """Exact source of a person poll, independent of presentation attributes."""

    latitude: float
    longitude: float
    person_id: object
    source: object


def _person_fix(state: State | None) -> _PersonFix | None:
    """Read a valid location from a captured or live HA state."""
    if state is None or state.state in (STATE_UNKNOWN, STATE_UNAVAILABLE):
        return None
    latitude: object = state.attributes.get(ATTR_LATITUDE)
    longitude: object = state.attributes.get(ATTR_LONGITUDE)
    # Bounded comparisons also reject NaN and infinities before geometry work.
    if (
        not isinstance(latitude, (int, float))
        or isinstance(latitude, bool)
        or not -90 <= latitude <= 90
        or not isinstance(longitude, (int, float))
        or isinstance(longitude, bool)
        or not -180 <= longitude <= 180
    ):
        return None
    return _PersonFix(
        latitude, longitude, state.attributes.get("id"), state.attributes.get("source")
    )


class _ContainmentSummary(TypedDict):
    """TypedDict for containment summary data."""

    containing_incidents: list[EmergencyIncident]
    inside_polygon: bool
    inside_emergency_warning: bool
    inside_watch_and_act: bool
    inside_advice: bool
    highest_containing_alert_level: str
    highest_containing_official_warning_tier: str


class _FeatureMetadata(NamedTuple):
    """Optional per-incident metadata joined from the matched GeoJSON feature.

    Carries AWS tier evidence alongside the affected-area description, plain
    text summary, and attributed source agency fields that the feature array
    provides but the emergency card omits (issue #141), plus the affected ABC
    local radio region, if any (issue #147).
    """

    alert_level: str | None
    alert_type: FeatureAlertTypeLiteral | None
    alert_info: AlertLevelInfo | None
    area_description: str | None
    summary: str | None
    source_name: str | None
    source_url: str | None
    affected_abc_region: AffectedAbcRegion | None


# Shared default when a card's id has no matching feature; every field is None.
def _prepare_geometry_batch(incidents: list[EmergencyIncident]) -> None:
    """Prepare one bounded set of polygon geometries in the executor."""
    for incident in incidents:
        prepare_incident_geometry(incident)
        incident._prepared_polygon_source = [
            {
                "outer_ring": [list(point) for point in polygon["outer_ring"]],
                "inner_rings": (
                    None
                    if polygon.get("inner_rings") is None
                    else [[list(point) for point in ring] for ring in polygon["inner_rings"] or []]
                ),
            }
            for polygon in (incident.polygons or [])
        ]


_EMPTY_FEATURE_METADATA = _FeatureMetadata(
    alert_level=None,
    alert_type=None,
    alert_info=None,
    area_description=None,
    summary=None,
    source_name=None,
    source_url=None,
    affected_abc_region=None,
)


class _HistoryStore(Store[dict[str, dict[str, str] | list[str]]]):
    """Incident history store with safe migration and confirmed saves."""

    def __init__(self, hass: HomeAssistant, version: int, key: str) -> None:
        """Initialize the store and track failed migration writes."""
        # Incident IDs and sighting times can identify a monitored area.
        # Core's default writer learns the temporary name after write() returns.
        # Use its rollback path for partial writes too, not only failed renames.
        super().__init__(hass, version, key, private=True, atomic_writes=True)
        self.migration_pending = False
        self.migration_failed = False
        self.migrated_data: dict[str, dict[str, str] | list[str]] | None = None

    async def async_load(self) -> dict[str, dict[str, str] | list[str]] | None:
        """Load history and retain converted data when its migration save fails."""
        try:
            return await super().async_load()
        except WriteError:
            if not self.migration_failed or self.migrated_data is None:
                raise
            self._data = None
            return self.migrated_data

    async def _async_migrate_func(  # type: ignore[override, unused-ignore]
        self,
        old_major_version: int,
        old_minor_version: int,
        old_data: dict[str, dict[str, str] | list[str]],
    ) -> dict[str, dict[str, str] | list[str]]:
        """Migrate supported v1 incident history to the current store format."""
        if old_major_version == 1:
            seen_ids = old_data.get("seen_ids")
            if isinstance(seen_ids, list) and all(
                isinstance(incident_id, str) and incident_id for incident_id in seen_ids
            ):
                now = datetime.now(UTC).isoformat()
                self.migration_pending = True
                self.migrated_data = {"seen_incidents": dict.fromkeys(seen_ids, now)}
                return self.migrated_data
        if old_major_version == STORAGE_VERSION:
            return old_data
        raise HomeAssistantError(
            f"Unsupported incident history storage version {old_major_version}.{old_minor_version}"
        )

    async def async_save(self, data: dict[str, dict[str, str] | list[str]]) -> None:
        """Save data and confirm that it reached storage.

        Raises:
            WriteError: If the data cannot be read back.
        """
        # A stopping Core defers the write, so there is nothing to read yet.
        deferred = self.hass.state is CoreState.stopping
        migration_write = self.migration_pending
        self.migration_failed = False
        if deferred:
            await super().async_save(data)
            # Entry unload can drop this coordinator before Core fires FINAL_WRITE.
            # Keep every pending writer, including a previous load of the entry.
            self.hass.data.setdefault(_DEFERRED_HISTORY, {}).setdefault(self.key, set()).add(self)
            return
        # Cancelling Store's executor wait cannot stop an atomic rename. Don't
        # release the caller's history lock (or finish a cancelled setup-time
        # migration) while that rename could still undo permanent removal.
        writer = self.hass.async_create_task(super().async_save(data), eager_start=True)
        try:
            await asyncio.shield(writer)
        except asyncio.CancelledError:
            while not writer.done():
                try:
                    await asyncio.wait([writer])
                except asyncio.CancelledError:
                    continue
            if not writer.cancelled():
                writer.exception()
            raise
        try:
            stored = await self._async_read_saved_data()
        except HomeAssistantError as err:
            self.migration_failed = migration_write
            raise WriteError(f"Cannot read back {self.key}") from err
        if stored != data:
            self.migration_failed = migration_write
            raise WriteError(f"{self.key} was not written")
        if migration_write:
            self.migration_pending = False
            self.migration_failed = False
            self.migrated_data = None

    @staticmethod
    async def async_drain_shutdown_writes(hass: HomeAssistant, key: str) -> None:
        """Discard pending data and wait for any final rename before permanent removal."""
        for writer in hass.data.get(_DEFERRED_HISTORY, {}).pop(key, set()):
            # Store.async_remove neither waits for its writer nor clears data
            # for a callback that Core has already scheduled. FINAL_WRITE consumes
            # _data and awaits the executor under this lock on all supported Cores.
            async with writer._write_lock:
                writer._data = None

    async def _async_read_saved_data(self) -> dict[str, dict[str, str] | list[str]] | None:
        """Read saved history without rerunning a failed file migration."""
        try:
            stored = await self.hass.async_add_executor_job(load_json, self.path)
        except HomeAssistantError:
            raise
        if isinstance(stored, dict):
            data = stored.get("data")
            if isinstance(data, dict):
                result: dict[str, dict[str, str] | list[str]] = {}
                for key, value in data.items():
                    if isinstance(value, dict):
                        typed_mapping = {
                            item_key: item
                            for item_key, item in value.items()
                            if isinstance(item_key, str) and isinstance(item, str)
                        }
                        if len(typed_mapping) != len(value):
                            raise HomeAssistantError(
                                f"Invalid incident history storage in {self.key}"
                            )
                        result[key] = typed_mapping
                    elif isinstance(value, list):
                        typed_list = [item for item in value if isinstance(item, str)]
                        if len(typed_list) != len(value):
                            raise HomeAssistantError(
                                f"Invalid incident history storage in {self.key}"
                            )
                        result[key] = typed_list
                    else:
                        raise HomeAssistantError(f"Invalid incident history storage in {self.key}")
                return result
            if stored:
                raise HomeAssistantError(f"Invalid incident history storage in {self.key}")
        elif stored:
            raise HomeAssistantError(f"Invalid incident history storage in {self.key}")

        reader: Store[dict[str, dict[str, str] | list[str]]] = Store(
            self.hass, self.version, self.key
        )
        return await reader.async_load()


_DEFERRED_HISTORY: HassKey[dict[str, set[_HistoryStore]]] = HassKey(f"{DOMAIN}_deferred_history")
_RETIRING_HISTORY: HassKey[dict[str, set[asyncio.Task[None]]]] = HassKey(
    f"{DOMAIN}_retiring_history"
)


async def _drain_retiring_history(hass: HomeAssistant, entry_id: str) -> None:
    """Core can stop waiting for unload callbacks before disk I/O finishes."""
    if pending := hass.data.get(_RETIRING_HISTORY, {}).get(entry_id):
        # Cancelling this setup or removal must not cancel another load's writer.
        await asyncio.wait(tuple(pending))


class ABCEmergencyCoordinator(DataUpdateCoordinator[CoordinatorData]):
    """Coordinator for ABC Emergency data.

    This coordinator polls the ABC Emergency API at regular intervals and
    processes the data for consumption by entities. It supports three modes:
    - State mode: Fetches all incidents for a state
    - Zone mode: Fetches incidents and filters by distance from a fixed location
    - Person mode: Fetches incidents and filters by distance from a person's location
    """

    def __init__(
        self,
        hass: HomeAssistant,
        client: ABCEmergencyClient,
        entry: ConfigEntry,
        *,
        instance_type: Literal["state", "zone", "person"],
        state: str | None = None,
        latitude: float | None = None,
        longitude: float | None = None,
        person_entity_id: str | None = None,
    ) -> None:
        """Initialize the coordinator.

        Args:
            hass: Home Assistant instance.
            client: ABC Emergency API client.
            entry: Config entry for this coordinator.
            instance_type: Type of instance (state, zone, person).
            state: Australian state/territory code (for state mode).
            latitude: Latitude of the monitored location (for zone mode).
            longitude: Longitude of the monitored location (for zone mode).
            person_entity_id: Person entity ID (for person mode).
        """
        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            update_interval=timedelta(seconds=DEFAULT_SCAN_INTERVAL),
        )

        self._client = client
        self._entry = entry
        # Core replaces these mappings before the asynchronous reload. Keep
        # their identity so reverting a change cannot revive an old snapshot.
        self._setup_data = entry.data
        self._setup_options = entry.options
        # Live map marker entity IDs that sensors reference (#255)
        self.marker_ids = MarkerEntityIds(hass)
        self._publication_token: object | None = None
        self._checked_at = monotonic()
        # Start of the check that runs, and of the last one that finished, on
        # both clocks. A sleeping host stops one and a time change moves the other.
        self._check_started: tuple[datetime, float] = (datetime.now(UTC), monotonic())
        self._last_check: tuple[datetime, float] = self._check_started
        self._pending_zone_containment: tuple[CoordinatorData, frozenset[str]] | None = None
        self._unpublished_location: CoordinatorData | None = None
        self._location_inputs_pending: bool = False
        self._active_state_reads: set[asyncio.Task[EmergencySearchResponse]] = set()
        self._state_publication_pending: bool = False
        self._publication_cancelled: bool = False
        self._diagnostics_recovery: CoordinatorData | None = None
        self._instance_type = instance_type
        self._state = state
        self._latitude = latitude
        self._longitude = longitude
        self._person_entity_id = person_entity_id

        # Radii configuration (for zone/person modes)
        self._radii: dict[str, int] = self._load_radii()
        self._last_feed_incomplete: bool = False
        self._identity_conflicts: set[str] = set()
        self._source_conflict: bool = False
        self._split_layers: set[str] = set()
        self._raw_identity_uncertain: bool = False
        self._state_responses_verified = False
        # Per-state evidence is session-only. The disk flag does not identify a state.
        self._states_with_scope_metadata: set[str] = set()
        self._persisted_scope_required = False
        self._verified_checkpoint = False
        self._malformed_feed: bool = False
        self._announced_warnings = AnnouncedWarnings()
        self._prepared_geometry_by_id: dict[str, tuple[list[StoredPolygon], list[object]]] = {}
        # Beside the entry above, only for a set with distant broken parts.
        self._exclusion_hulls_by_id: dict[str, list[ExclusionHull]] = {}
        self._geometry_work_generation = 0
        self._geometry_cache_valid = True
        self._geometry_generation_lock = threading.Lock()
        self._source_clock_lock = threading.Lock()
        self._latest_source_check: datetime | None = None
        self._refresh_lock = asyncio.Lock()
        self._logged_failure_signature: tuple[tuple[str, int | None], ...] = ()
        self._single_mode_error_key: tuple[str, int | None] | None = None
        # Core 2024.12 lets refreshes overlap: see _async_refresh (#260).
        # Held around the whole refresh, outside _refresh_lock.
        self._publish_lock = asyncio.Lock()
        self._person_publication: _PersonPublication | None = None
        self._person_diagnostics_revision: tuple[_PersonFix, datetime, str] | None = None

        # Incident tracking for event firing
        # Maps incident ID to ISO timestamp of when it was last seen
        self._seen_incidents: dict[str, str] = {}
        self._persisted_seen_incidents: dict[str, str] = {}
        self._has_persisted_seen_incidents: bool = False
        # IDs that covered this location when that could last be proven. None
        # means the history cannot say, for example from an older release (#253).
        self._covering_ids: set[str] | None = set()
        self._persisted_covering_ids: set[str] | None = set()
        self._history_removed: bool = False
        self._first_refresh: bool = True
        # Absence of unchanged markers from complete checks (#124). Saved with
        # the history above, never in a store of its own.
        self.marker_absence = MarkerAbsenceLedger()
        self._persisted_marker_absence: tuple[dict[str, str], list[str]] = ({}, [])

        # Last time an ABC response was fetched and processed successfully (UTC).
        # Not advanced by failed requests, parse failures, or skipped GPS polls.
        self._last_successful_feed_check: datetime | None = None
        # Keep only redacted counts across gaps, never an earlier fix (#276).
        self.seen_snapshot: DiagnosticCounts | None = None

        # Containment tracking for enter/exit events
        # Maps incident ID to its previous containment state (was_containing, alert_level)
        # This tracks actual containment state, not just ID presence, to detect:
        # - Polygon expansion (incident exists but wasn't containing -> now containing)
        # - Polygon contraction (incident was containing -> still exists but not containing)
        # - Severity changes (alert level changed while containing)
        self._previous_containment_state: dict[str, ContainmentState] = {}
        # Cache of incident objects from previous cycle for exit event data
        self._previously_containing_incidents: dict[str, EmergencyIncident] = {}
        # IDs whose same-source continuity was contradicted by issuer/type/time.
        # Keep the last trusted observation until a newer clean baseline arrives.
        self._severity_rollback_watermarks: dict[str, datetime] = {}
        self._severity_identity_candidates: dict[str, tuple[str | None, str]] = {}
        self._first_containment_check: bool = True

        # Storage for persisting seen incident IDs with timestamps
        self._store = _HistoryStore(
            hass,
            STORAGE_VERSION,
            f"{STORAGE_KEY_PREFIX}_{entry.entry_id}",
        )
        # Serializes writes with retirement, so no write outlives removal
        self._history_lock = asyncio.Lock()
        self._history_retirement: asyncio.Task[None] | None = None

    def async_invalidate_geometry_cache(self) -> None:
        """Invalidate geometry after config-entry unload or replacement."""
        with self._geometry_generation_lock:
            self._geometry_work_generation += 1
            self._geometry_cache_valid = False
        self._prepared_geometry_by_id.clear()
        self._exclusion_hulls_by_id.clear()

    def source_age_clock(self) -> datetime | None:
        """Withhold age estimates during an observed UTC rollback (#434).

        Keep one high-water mark per loaded coordinator, not per incident or
        location. Keep sampling, comparison and update together for both
        incident parsing and State diagnostics.
        """
        with self._source_clock_lock:
            now = datetime.now(UTC)
            if self._latest_source_check is not None and now < self._latest_source_check:
                return None
            self._latest_source_check = now
            return now

    def _is_current_entry(self) -> bool:
        """Return whether this coordinator still belongs to the loaded entry."""
        with self._geometry_generation_lock:
            return self._geometry_cache_valid

    @property
    def coverage_config_current(self) -> bool:
        """Whether this coordinator still describes the entry's coverage settings."""
        return (
            self._is_current_entry()
            and self._entry.data is self._setup_data
            and self._entry.options is self._setup_options
        )

    @property
    def instance_type(self) -> Literal["state", "zone", "person"]:
        """Return the instance type.

        Returns:
            The instance type (state, zone, or person).
        """
        return self._instance_type

    @property
    def selected_state(self) -> str | None:
        """Return the configured state code, or None when not in state mode.

        Returns:
            The state/territory code used for state mode, otherwise None.
        """
        return self._state

    @property
    def largest_radius_km(self) -> int:
        """Return the largest configured alert radius."""
        return max(self._radii.values())

    def _load_radii(self) -> dict[str, int]:
        """Load radius configuration from entry data/options."""

        def get_radius(key: str, default: int) -> int:
            value = self._entry.options.get(key, self._entry.data.get(key, default))
            return int(value) if value is not None else default

        return {
            "bushfire": get_radius(CONF_RADIUS_BUSHFIRE, DEFAULT_RADIUS_BUSHFIRE),
            "earthquake": get_radius(CONF_RADIUS_EARTHQUAKE, DEFAULT_RADIUS_EARTHQUAKE),
            "storm": get_radius(CONF_RADIUS_STORM, DEFAULT_RADIUS_STORM),
            "flood": get_radius(CONF_RADIUS_FLOOD, DEFAULT_RADIUS_FLOOD),
            "fire": get_radius(CONF_RADIUS_FIRE, DEFAULT_RADIUS_FIRE),
            "heat": get_radius(CONF_RADIUS_HEAT, DEFAULT_RADIUS_HEAT),
            "other": get_radius(CONF_RADIUS_OTHER, DEFAULT_RADIUS_OTHER),
        }

    def _get_radius_for_incident(self, event_type: str) -> int:
        """Get the configured radius for an incident type."""
        category = INCIDENT_TYPE_TO_RADIUS_CATEGORY.get(event_type, "other")
        return self._radii.get(category, self._radii["other"])

    @staticmethod
    def _feature_alert_metadata(feature: Feature | None) -> _FeatureMetadata:
        """Read authority and display metadata from this card's own feature."""
        if feature is None:
            return _EMPTY_FEATURE_METADATA
        properties = feature.get("properties", {})
        return _FeatureMetadata(
            alert_level=properties.get("alertLevel"),
            alert_type=properties.get("alertType"),
            alert_info=properties.get("alertLevelInfoPrepared"),
            area_description=properties.get("areaDesc"),
            summary=properties.get("textSummary"),
            source_name=properties.get("orgName"),
            source_url=properties.get("orgWeb"),
            affected_abc_region=properties.get("affectedAbcRegion"),
        )

    def _filter_emergencies_by_state(
        self,
        emergencies: list[Emergency],
        features: list[Feature],
        target_state: str,
    ) -> list[Emergency]:
        """Filter emergencies to only include those from the target state.

        The ABC Emergency API returns incidents from neighboring states when
        querying for a specific state. This method filters them out using the
        state field from the features array, which has a 1:1 mapping with
        emergencies via the id field.

        Args:
            emergencies: List of emergency objects from the API.
            features: List of feature objects from the API (contain state info).
            target_state: The state code to filter for (e.g., 'nsw', 'vic').

        Returns:
            List of emergencies that belong to the target state.
        """
        # Build mapping from feature ID to state
        feature_state_map: dict[str, str] = {}
        for feature in features:
            feature_id = feature.get("id", "")
            properties = feature.get("properties", {})
            state = properties.get("state", "")
            if feature_id and state:
                feature_state_map[feature_id] = state.lower()

        # If no feature-to-state mapping is available, return all emergencies
        # This handles edge cases where the API response doesn't include features
        if not feature_state_map:
            _LOGGER.debug(
                "No feature state mapping available, returning all %d emergencies",
                len(emergencies),
            )
            return emergencies

        # Filter emergencies to only include those from the target state
        target_state_lower = target_state.lower()
        filtered: list[Emergency] = []
        excluded_count = 0

        for emergency in emergencies:
            emergency_state = feature_state_map.get(emergency["id"], "")
            if not emergency_state:
                # A card with no matching feature cannot be safely excluded.
                self._note_malformed_feed()
                filtered.append(emergency)
                continue

            if emergency_state == target_state_lower:
                filtered.append(emergency)
            else:
                excluded_count += 1

        if excluded_count > 0:
            _LOGGER.debug(
                "Filtered out %d incidents from other states (keeping %d)",
                excluded_count,
                len(filtered),
            )

        return filtered

    @property
    def _seen_incident_ids(self) -> set[str]:
        """Return the set of seen incident IDs for backwards compatibility."""
        return set(self._seen_incidents.keys())

    async def async_load_seen_incidents(self) -> None:
        """Load previously seen incident IDs from storage.

        This allows the coordinator to resume tracking after a Home Assistant
        restart without re-announcing previously seen incidents.

        Handles migration from v1 (list of IDs) to v2 (dict with timestamps).
        """
        await _drain_retiring_history(self.hass, self._entry.entry_id)
        data = await self._store.async_load()
        if data is None:
            return
        self._persisted_scope_required = "scope_required" in data
        covering = data.get("covering_ids")
        self._covering_ids = (
            set(covering)
            if isinstance(covering, list) and all(isinstance(item, str) for item in covering)
            else None
        )
        self._persisted_covering_ids = self._covering_ids
        self.marker_absence.load(data.get("marker_absent_since"), data.get("marker_checked"))
        self._persisted_marker_absence = self.marker_absence.export()

        # Handle v2 format: dict with timestamps
        if "seen_incidents" in data and isinstance(data["seen_incidents"], dict):
            self._seen_incidents = dict(data["seen_incidents"])
            self._persisted_seen_incidents = dict(self._seen_incidents)
            self._has_persisted_seen_incidents = True
            if isinstance(self._store, _HistoryStore) and self._store.migration_pending:
                self._has_persisted_seen_incidents = False
            if self._cleanup_old_incidents():
                await self._save_seen_incidents()
            self._first_refresh = False
            _LOGGER.debug(
                "Loaded %d previously seen incident IDs from storage (v2 format)",
                len(self._seen_incidents),
            )
            return

        # Handle v1 format: list of IDs - migrate to v2
        if "seen_ids" in data and isinstance(data["seen_ids"], list):
            now = datetime.now(UTC).isoformat()
            self._seen_incidents = dict.fromkeys(data["seen_ids"], now)
            self._first_refresh = False
            _LOGGER.debug(
                "Loaded %d previously seen incident IDs from storage (migrated from v1)",
                len(self._seen_incidents),
            )
            # Save in v2 format to complete migration
            await self._save_seen_incidents()

    def _cleanup_old_incidents(self) -> bool:
        """Remove incidents not seen in the retention period.

        Cleans up the _seen_incidents dict by removing entries with
        timestamps older than SEEN_INCIDENT_RETENTION_DAYS.
        """
        cutoff = datetime.now(UTC) - timedelta(days=SEEN_INCIDENT_RETENTION_DAYS)
        to_remove: list[str] = []

        for incident_id, timestamp_str in self._seen_incidents.items():
            try:
                timestamp = datetime.fromisoformat(timestamp_str)
                # Ensure timezone-aware comparison
                if timestamp.tzinfo is None:
                    timestamp = timestamp.replace(tzinfo=UTC)
                if timestamp < cutoff:
                    to_remove.append(incident_id)
            except (ValueError, TypeError):
                # Invalid timestamp - remove it
                to_remove.append(incident_id)

        for incident_id in to_remove:
            del self._seen_incidents[incident_id]

        if to_remove:
            _LOGGER.debug("Cleaned up %d old incident IDs", len(to_remove))
        return bool(to_remove)

    async def _save_seen_incidents(self) -> None:
        """Save seen incident IDs to storage in v2 format when they change.

        A snapshot counts as persisted only after a successful save, so a
        failed write is retried by the next poll. An empty history is written
        once, so that a restart does not treat the next poll as the first.
        """
        async with self._history_lock:
            if self._history_removed:
                return
            await self._checkpoint_seen_incidents()

    async def _checkpoint_seen_incidents(self, *, retiring: bool = False) -> None:
        """Write accepted history while holding the history lock."""
        marker_absence = self.marker_absence.export()
        # Capability-only writes must not enter the Person publication path.
        scope_required = self._persisted_scope_required or (retiring and self._verified_checkpoint)
        if (
            not self._history_needs_checkpoint()
            and marker_absence == self._persisted_marker_absence
            and scope_required == self._persisted_scope_required
        ):
            return
        snapshot = dict(self._seen_incidents)
        covering = self._covering_ids
        history: dict[str, dict[str, str] | list[str]] = {"seen_incidents": snapshot}
        if scope_required:
            # Presence alone is the bit; the history format accepts string lists.
            history["scope_required"] = []
        if covering is not None and self._instance_type != INSTANCE_TYPE_STATE:
            history["covering_ids"] = sorted(covering)
        absent_since, marker_checked = marker_absence
        if marker_checked:
            history["marker_absent_since"] = absent_since
            history["marker_checked"] = marker_checked
        try:
            await self._store.async_save(history)
        except WriteError as err:
            _LOGGER.warning("Incident history not saved, will retry: %s", err)
            return
        self._persisted_seen_incidents = snapshot
        self._persisted_scope_required = scope_required
        self._persisted_covering_ids = covering
        self._persisted_marker_absence = marker_absence
        self._has_persisted_seen_incidents = True

    async def async_save_marker_absence(self) -> None:
        """Persist the marker absence ledger with the incident history (#124).

        Incident history keeps its own retry schedule; only a changed ledger
        writes from here.
        """
        if self.marker_absence.export() != self._persisted_marker_absence:
            await self._save_seen_incidents()

    @property
    def history_retired(self) -> bool:
        """Whether this coordinator's entry is unloading or has unloaded."""
        return self._history_removed

    @property
    def covering_ids(self) -> frozenset[str] | None:
        """IDs that covered the location when last proven; None if unknown (#253)."""
        covering = self._covering_ids
        return None if covering is None else frozenset(covering)

    @property
    def previously_containing_ids(self) -> frozenset[str]:
        """IDs whose last containment state was inside the location."""
        return frozenset(self._previously_containing_incidents)

    def _history_needs_checkpoint(self) -> bool:
        return (
            self._seen_incidents != self._persisted_seen_incidents
            or self._covering_ids != self._persisted_covering_ids
            or (not self._has_persisted_seen_incidents and not self._first_refresh)
        )

    def _queue_person_history_checkpoint(self) -> asyncio.Task[None]:
        """Start an accepted-history write that outlives a cancelled poll waiter."""
        # The child, not the poll, owns the lock until the Store's executor
        # write actually completes. A reload waits for that lock before loading.
        task: asyncio.Task[None] = self.hass.async_create_task(self._save_seen_incidents())

        def consume_exception(done: asyncio.Task[None]) -> None:
            if not done.cancelled():
                done.exception()

        task.add_done_callback(consume_exception)
        return task

    @callback
    def async_register_history_stop(self) -> None:
        """Core stops loaded entries without unloading them; Store flushes at FINAL_WRITE."""

        async def retire_on_stop(_: Event) -> None:
            await self.async_retire_history()

        # Keep the unsubscribe valid even if unload follows STOP. Retirement
        # itself is idempotent and shares its task with concurrent callers.
        self._entry.async_on_unload(
            self.hass.bus.async_listen(EVENT_HOMEASSISTANT_STOP, retire_on_stop)
        )

    async def async_retire_history(self) -> None:
        """Stop history writes and events, and wait for a write in progress."""
        self._history_removed = True
        if self._history_retirement is None:
            entry_id = self._entry.entry_id
            retiring = self.hass.data.setdefault(_RETIRING_HISTORY, {})
            pending = retiring.setdefault(entry_id, set())
            self._history_retirement = self.hass.async_create_task(self._finish_history())
            pending.add(self._history_retirement)

            def finished(task: asyncio.Task[None]) -> None:
                pending.remove(task)
                if not pending:
                    del retiring[entry_id]

            self._history_retirement.add_done_callback(finished)
        # Share one retirement even after caller cancellation or permanent removal.
        await asyncio.shield(self._history_retirement)

    async def _finish_history(self) -> None:
        async with self._history_lock:
            if self._instance_type == INSTANCE_TYPE_PERSON or self._verified_checkpoint:
                # An orderly unload/reload can persist the last accepted poll.
                await self._checkpoint_seen_incidents(retiring=True)

    async def async_remove_storage(self) -> None:
        """Remove storage file when config entry is removed."""
        await self.async_retire_history()
        await _HistoryStore.async_drain_shutdown_writes(self.hass, self._store.key)
        await self._store.async_remove()

    @staticmethod
    async def async_remove_entry_storage(hass: HomeAssistant, entry_id: str) -> None:
        """Remove the incident history store for a permanently removed entry.

        Args:
            hass: Home Assistant instance.
            entry_id: Config entry id whose history store is removed.
        """
        await _drain_retiring_history(hass, entry_id)
        # A successful unload retires and drops the coordinator. One that is
        # still registered belongs to a failed unload and can still write.
        coordinator = hass.data.get(DOMAIN, {}).get(entry_id)
        if isinstance(coordinator, ABCEmergencyCoordinator):
            await coordinator.async_remove_storage()
            return
        store: Store[dict[str, dict[str, str] | list[str]]] = Store(
            hass,
            STORAGE_VERSION,
            f"{STORAGE_KEY_PREFIX}_{entry_id}",
        )
        await _HistoryStore.async_drain_shutdown_writes(hass, store.key)
        await store.async_remove()

    @property
    def fixed_publication(self) -> object | None:
        """Return an in-memory poll identity, not proof of warning eligibility."""
        data = self.data
        if (
            self._instance_type != INSTANCE_TYPE_ZONE
            # The next poll can already contain new instructions while its
            # history save leaves the previous snapshot visible to listeners.
            or self._unpublished_location is not None
            or not self.coverage_config_current
            or not self.last_update_success
            or data is None
            or data.instance_type != INSTANCE_TYPE_ZONE
            or not data.location_available
            or not data.feed_complete
            or data.malformed_feed
            or data.ambiguous_ids
            or data.conflicting_source_ids
            or data.unmatched_containment_marker_ids
            or (data.current_latitude, data.current_longitude) != (self._latitude, self._longitude)
        ):
            return None
        return self._publication_token

    def fixed_publication_age(self) -> float:
        """Elapsed seconds since the Zone check, including publication delays."""
        return monotonic() - self._checked_at

    @property
    def check_overdue(self) -> bool:
        """Whether no check, good or failed, has finished for too long (#253)."""
        started, ticks = self._last_check
        elapsed = max((datetime.now(UTC) - started).total_seconds(), monotonic() - ticks)
        return elapsed > CHECK_OVERDUE_SECONDS

    @callback
    def _async_refresh_finished(self) -> None:
        """Date the result before listeners read it. A cancelled check has none."""
        super()._async_refresh_finished()
        self._last_check = self._check_started

    @property
    def _feed_result_pending(self) -> bool:
        """Include shared task completion before asyncio.wait resumes this entry."""
        return self._location_inputs_pending or any(
            task.done() for task in self._active_state_reads
        )

    @property
    def diagnostics_publication_gap(self) -> str | None:
        """Explain a pending publication or a cancelled check in any mode."""
        if (
            self._feed_result_pending
            or self._unpublished_location is not None
            or self._state_publication_pending
        ):
            return "publication_pending"
        return "publication_cancelled" if self._publication_cancelled else None

    def location_miss_uncertain(self, event_type: str | None) -> bool:
        """Reject absence while inputs are unchecked or a pending result contradicts it."""
        if self._feed_result_pending:
            return True
        pending = self._unpublished_location
        return pending is not None and (
            pending.feed_incomplete
            or any(
                event_type is None or incident.event_type == event_type
                for incident in pending.containing_incidents
            )
        )

    @callback
    def async_update_listeners(self) -> None:
        """Notify the marker manager first and binary sensors last.

        New markers must exist before entities publish references to them
        (#255). Automations trigger on a binary sensor and then read the sensor
        entities, for example ``notification_incident`` (#245). Platforms set up
        concurrently, so registration order does not guarantee either.
        """

        # Listener notification alone (including async_set_updated_data) is
        # not evidence of a new feed check. Only a matching poll can qualify.
        self._publication_token = None

        # Core has now installed both the snapshot and its success flag. Keep
        # the existing ordering before entity callbacks, but let inline event
        # conditions read this poll, not the preceding one. Consume once, even
        # if a bus callback synchronously notifies listeners again.
        if (
            self._diagnostics_recovery is not None
            and self._diagnostics_recovery is self.data
            and self.last_update_success
            and self._is_current_entry()
            and not self._history_removed
        ):
            self._publication_cancelled = False
            self._state_publication_pending = False
            self._diagnostics_recovery = None
        pending = self._pending_zone_containment
        if pending is not None and pending[0] is self.data:
            self._pending_zone_containment = None
            self._unpublished_location = None
            if self.last_update_success and self._is_current_entry() and not self._history_removed:
                self._publication_token = object()
                self._dispatch_current_containment_events(*pending)

        def order(item: tuple[int, tuple[CALLBACK_TYPE, object]]) -> int:
            update_callback, context = item[1]
            if context == MARKER_MANAGER_CONTEXT:
                return 0
            return (
                2
                if isinstance(getattr(update_callback, "__self__", None), BinarySensorEntity)
                else 1
            )

        self._listeners = dict(sorted(self._listeners.items(), key=order))
        publication = self._person_publication
        if publication is None or publication.check is None:
            super().async_update_listeners()
            return

        try:
            for update_callback, _ in list(self._listeners.values()):
                publication.check()
                update_callback()
            publication.check()
        except _PersonSourceChanged:
            self._reject_person_publication(publication)
            super().async_update_listeners()

    def _reject_person_publication(self, publication: _PersonPublication) -> None:
        """Republish the previously accepted positives without confirming a clear."""
        self._last_successful_feed_check = publication.last_feed_check
        self.data = self._unavailable_person_snapshot(publication.previous)
        self._announced_warnings.interrupt()
        publication.announcements = None
        publication.check = None

    async def _async_refresh(
        self,
        log_failures: bool = True,
        raise_on_auth_failed: bool = False,
        scheduled: bool = False,
        raise_on_entry_error: bool = False,
    ) -> None:
        """Run one refresh at a time on every supported Core (#260).

        Core 2024.12 compares each result with the state it saw when that
        refresh started. Overlapping refreshes could then leave a failure
        unannounced, or let an older response replace a newer warning. Every
        refresh path, scheduled or requested, goes through this method.
        """
        checkpoint: asyncio.Task[None] | None = None
        async with self._publish_lock:
            # A shared read may already hold changed instructions before the
            # first result reaches this coordinator. Only publication of a new
            # Zone poll can restore private eligibility, even after cancellation.
            self._publication_token = None
            publication = self._person_publication = (
                _PersonPublication(self.data, self._last_successful_feed_check)
                if self._instance_type == INSTANCE_TYPE_PERSON
                else None
            )
            was_successful = self.last_update_success
            try:
                await super()._async_refresh(
                    log_failures=log_failures,
                    raise_on_auth_failed=raise_on_auth_failed,
                    scheduled=scheduled,
                    raise_on_entry_error=raise_on_entry_error,
                )
                if (
                    publication is not None
                    and publication.announcements is not None
                    and self.last_update_success
                ):
                    assert self.data is not None
                    try:
                        self._check_person_dispatch()
                        self._record_new_incidents(self.data, dispatch_containment=True)
                    except _PersonSourceChanged:
                        # State entities already exposed the candidate's
                        # number, even though its remaining events were stale.
                        self._announced_warnings.reserve_published_numbers(
                            publication.announcements
                        )
                        self._reject_person_publication(publication)
                        self.async_update_listeners()
                    else:
                        self._announced_warnings = publication.announcements
                if publication is not None and self.last_update_success:
                    self._person_diagnostics_revision = (
                        publication.diagnostics_revision
                        if self.data is not None and self.data.location_available
                        else None
                    )
            except asyncio.CancelledError:
                # Core 2024.12 keeps the previous success flag even when the
                # fetch itself was cancelled, before a candidate existed. Only
                # a new publication, not a listener replay, closes this gap.
                self._publication_cancelled = True
                # Newer Core marks a cancelled read as failed without telling
                # listeners, and later failures then stay silent too.
                if (
                    was_successful
                    and not self.last_update_success
                    and not self._shutdown_requested
                    and not self.hass.is_stopping
                ):
                    self.async_update_listeners()
                raise
            finally:
                self._state_publication_pending = False
                self._diagnostics_recovery = None
                self._pending_zone_containment = None
                self._unpublished_location = None
                self._person_publication = None
                if publication is not None and publication.unsubscribe is not None:
                    publication.unsubscribe()
                # Only a failed refresh publishes unavailable. Core 2024.12 keeps
                # the state on a cancel, so its number must stay too (#286).
                if not self.last_update_success:
                    self._announced_warnings.interrupt()
            self._remember_seen_warnings()
            if (
                self._instance_type == INSTANCE_TYPE_PERSON
                and self.last_update_success
                and self._history_needs_checkpoint()
                and self.data is not None
                and (
                    self.data.location_available
                    or (publication is not None and publication.delivered_new_incident)
                )
            ):
                # Persist accepted sightings, including generic events already
                # delivered before a dispatch interruption. Do not hold the
                # publication lock across the save.
                checkpoint = self._queue_person_history_checkpoint()
        if checkpoint is not None:
            await asyncio.shield(checkpoint)
        # Do not attach a new contract to an unconfirmed history write or to
        # a Person observation that was rejected during publication.
        if (
            self.last_update_success
            and self.data is not None
            and self.data.location_available
            and self.data.state_responses_verified
            and not self.data.feed_incomplete
            and not self._history_needs_checkpoint()
        ):
            self._verified_checkpoint = True

    def _check_person_dispatch(self) -> None:
        """An inline event callback may change the fix before the next event."""
        publication = self._person_publication
        if publication is not None and publication.check is not None:
            publication.check()

    def person_diagnostics_location(self) -> tuple[bool, bool]:
        """Report live fix availability and best-effort match to the last poll.

        The accepted fix and revision are never exported. Identical state writes
        keep the same revision in Core, but do not prove continuous coverage.
        """
        entity_id = self._entry.data.get(CONF_PERSON_ENTITY_ID)
        state = self.hass.states.get(entity_id) if isinstance(entity_id, str) else None
        fix = _person_fix(state)
        if fix is None or state is None:
            return False, False
        data = self.data
        revision = self._person_diagnostics_revision
        return True, bool(
            entity_id == self._person_entity_id
            and data is not None
            and data.location_available
            and (fix.latitude, fix.longitude) == (data.current_latitude, data.current_longitude)
            and revision is not None
            and revision[0] == fix
            # A return after GPS loss can reuse both the context and the
            # timestamp value. Core keeps this datetime object on identical
            # writes but replaces it on changes. Avoid retaining a whole State.
            and revision[1] is state.last_updated
            and revision[2] == state.context.id
        )

    def _remember_seen_warnings(self) -> None:
        """Keep listed warnings until a later check without a gap lists none."""
        data = self.data
        if not self.last_update_success or data is None or not data.location_available:
            return
        if data.total_count or data.containing_incidents:
            self.seen_snapshot = DiagnosticCounts.from_data(data)
        elif not data.feed_incomplete:
            self.seen_snapshot = None

    async def _async_update_data(self) -> CoordinatorData:
        """Serialize each fetch and processing transaction for HA refreshes."""
        async with self._refresh_lock:
            self._check_started = (datetime.now(UTC), monotonic())
            if not self._is_current_entry():
                return CoordinatorData(
                    incidents=[],
                    instance_type=self._instance_type,
                    location_available=False,
                    current_latitude=self._latitude,
                    current_longitude=self._longitude,
                )
            data = await self._async_update_data_serialized()
            publication = self._person_publication
            announcements = publication.announcements if publication is not None else None
            marked = (announcements or self._announced_warnings).mark(data)
            if (
                self._publication_cancelled or self._state_publication_pending
            ) and self._publish_lock.locked():
                # Only this poll's marked result can close the diagnostics gap.
                self._diagnostics_recovery = marked
            if self._instance_type == INSTANCE_TYPE_ZONE and self._publish_lock.locked():
                prior = self.data.conflicting_source_ids if self.data is not None else frozenset()
                self._pending_zone_containment = (marked, prior)
            return marked

    async def _async_update_data_serialized(self) -> CoordinatorData:
        """Fetch and process data while holding the refresh lock.

        Returns:
            Processed coordinator data with all emergency information.

        Raises:
            UpdateFailed: If fetching or processing data fails.
        """
        self._malformed_feed = False
        self._identity_conflicts.clear()
        self._source_conflict = False
        self._split_layers.clear()
        self._raw_identity_uncertain = False
        self._state_responses_verified = True
        if self._instance_type == INSTANCE_TYPE_STATE:
            data = await self._update_state_mode()
        elif self._instance_type == INSTANCE_TYPE_ZONE:
            self._check_zone_configuration()
            data = await self._update_zone_mode()
            self._check_zone_configuration()
        elif self._instance_type == INSTANCE_TYPE_PERSON:
            try:
                data = await self._update_person_mode()
            except _PersonSourceChanged:
                # This poll had a fix, but cannot vouch for observations based on it.
                # Do not treat it as a sighting, expiry, or containment transition.
                return self._unavailable_person_snapshot(self.data)
            if self._person_publication is not None:
                self._person_publication.observed_containing_ids = frozenset(
                    incident.id for incident in data.containing_incidents
                )
        else:
            raise UpdateFailed("Unknown instance type")
        data = replace(
            data,
            ambiguous_ids=data.ambiguous_ids
            or self._raw_identity_uncertain
            or bool(self._identity_conflicts),
            conflicting_source_ids=data.conflicting_source_ids | self._identity_conflicts,
            # Transition guards retain earlier disputes. Diagnostics describe
            # this check only, before merging any retained IDs.
            source_conflict=self._source_conflict,
            state_responses_verified=self._state_responses_verified,
        )
        if not data.feed_incomplete:
            self._last_successful_feed_check = datetime.now(UTC)
        data = replace(
            data,
            last_successful_feed_check=self._last_successful_feed_check,
            geometry_generation=(
                data.geometry_generation
                if data.geometry_generation is not None
                else self._geometry_work_generation
            ),
        )
        preserve_snapshot = self.data is not None and (
            self._instance_type != INSTANCE_TYPE_PERSON
            or self._person_location_matches(self.data, data)
        )
        if data.feed_incomplete and self.data is not None:
            # Source-ID uncertainty does not depend on a person's coordinates.
            data = replace(
                data,
                ambiguous_ids=data.ambiguous_ids or self.data.ambiguous_ids,
                conflicting_source_ids=(
                    data.conflicting_source_ids | self.data.conflicting_source_ids
                ),
            )
        if data.feed_incomplete and preserve_snapshot:
            data = replace(data, malformed_feed=self._malformed_feed or self.data.malformed_feed)
            # GPS loss keeps an exact historical snapshot; HA suppresses its
            # detail attributes until the monitored location is available.
            previous = (
                _age_retained_reports(self.data, self.source_age_clock())
                if data.location_available
                else self.data
            )
            data = self._preserve_incomplete_snapshot(previous, data, self._recheck_boundary)
            data = self._preserve_previous_aggregates(previous, data)
        if data.feed_incomplete:
            self._last_feed_incomplete = True
            data = replace(
                data,
                alert_unclassified=True,
                malformed_feed=data.malformed_feed or self._malformed_feed,
            )

        # Ignore a refresh that completes after the entry was unloaded or removed.
        if not self._is_current_entry() or self._history_removed:
            return data

        if self._instance_type == INSTANCE_TYPE_PERSON and data.location_available:
            publication = self._person_publication
            if publication is not None:
                # A callback while entities are written can still invalidate
                # this candidate. Keep sightings and selection tentative so
                # rejection cannot suppress a notification on recovery.
                publication.announcements = deepcopy(self._announced_warnings)
                return data
            # The person poll waited for the previous accepted checkpoint while
            # observing its source. From that validation to publication there is
            # no suspension: no current ID is written on behalf of a stale fix.
            self._record_new_incidents(data)
        else:
            # Generic event listeners can check coverage before the history
            # save returns. Do not publish the candidate or reorder events.
            if self._instance_type == INSTANCE_TYPE_ZONE and self._publish_lock.locked():
                # Pair elapsed age with the feed check above, before waiting
                # for storage. Cancellation must not revive the old token.
                self._publication_token = None
                self._checked_at = monotonic()
                self._unpublished_location = data
            elif self._instance_type == INSTANCE_TYPE_STATE and self._publish_lock.locked():
                # Until Core publishes, State counts and freshness still belong
                # to the previous check. No candidate details are needed here.
                self._state_publication_pending = True
            await self._handle_new_incident_detection(data)

        # Unload or a newer location poll can supersede this result while the
        # seen-incident store is saving. Never publish stale containment state.
        if not self._is_current_entry():
            return data
        if self._instance_type == INSTANCE_TYPE_ZONE:
            self._check_zone_configuration()
        # Zone refreshes dispatch when Core publishes the marked result. A
        # standalone data read has no Core publication phase.
        if self._instance_type != INSTANCE_TYPE_ZONE or not self._publish_lock.locked():
            self._dispatch_current_containment_events(data)
        return data

    def _dispatch_current_containment_events(
        self, data: CoordinatorData, zone_prior_conflicts: frozenset[str] | None = None
    ) -> None:
        with self._geometry_generation_lock:
            result_is_current = (
                self._geometry_cache_valid
                and data.geometry_generation == self._geometry_work_generation
            )
        if not result_is_current:
            return

        # Partial feeds can confirm positive containment and escalation events,
        # but cannot establish an exit from coverage that may be missing.
        self._fire_containment_events(data, zone_prior_conflicts)

    @staticmethod
    def _person_location_matches(
        previous: CoordinatorData | None, current: CoordinatorData
    ) -> bool:
        """Treat small GPS jitter as the same monitored location."""
        if previous is None:
            return False
        if (
            previous.current_latitude is None
            or previous.current_longitude is None
            or current.current_latitude is None
            or current.current_longitude is None
        ):
            return False
        return (
            calculate_distance(
                previous.current_latitude,
                previous.current_longitude,
                current.current_latitude,
                current.current_longitude,
            )
            <= 0.1
        )

    def _recheck_boundary(
        self, latitude: float, longitude: float, incident: EmergencyIncident
    ) -> tuple[bool, bool]:
        """Retire a failed prepared set without evicting newer geometry for this ID."""
        matches, failed, _, retry = check_incident_boundary(latitude, longitude, incident)
        if retry:
            cached = self._prepared_geometry_by_id.get(incident.id)
            if cached is not None and cached[1] is incident._prepared_polygons:
                del self._prepared_geometry_by_id[incident.id]
        return matches, failed

    @staticmethod
    def _preserve_incomplete_snapshot(
        previous: CoordinatorData,
        current: CoordinatorData,
        recheck: Callable[
            [float, float, EmergencyIncident], tuple[bool, bool]
        ] = check_incident_containment,
    ) -> CoordinatorData:
        """Retain prior alerts and containment when coverage is incomplete."""
        observed_nearby_by_id = {incident.id: incident for incident in current.incidents}
        observed_containing_by_id = {
            incident.id: incident for incident in current.containing_incidents
        }
        observed_by_id = {**observed_nearby_by_id, **observed_containing_by_id}
        current_ids = {incident.id for incident in current.incidents}
        incidents = [*current.incidents]
        incidents.extend(
            incident
            for incident in previous.incidents
            if incident.id not in current_ids and incident.id not in observed_by_id
        )
        current_contained = {incident.id for incident in current.containing_incidents}
        containing = [*current.containing_incidents]
        containing.extend(
            incident
            for incident in previous.containing_incidents
            if incident.id not in current_contained
        )
        current_by_id = {incident.id: incident for incident in incidents}
        for prior in previous.incidents:
            if not current.malformed_feed and prior.id not in current.conflicting_source_ids:
                continue
            observed = current_by_id.get(prior.id)
            if observed is not None and _retain_prior_alert(prior, observed):
                # Preserve the entire older observation. Do not copy its
                # tier onto the new geometry or promote the old marker.
                current_by_id[prior.id] = prior
        replacements: dict[str, EmergencyIncident] = {}
        for previous_incident in previous.containing_incidents:
            # Only an observation that covers the location can change the
            # retained containment tier. A nearby report is independent evidence.
            current_incident = observed_containing_by_id.get(previous_incident.id)
            if current_incident is None:
                continue
            if _retain_prior_alert(previous_incident, current_incident):
                replacements[previous_incident.id] = previous_incident
        if replacements:
            # Keep display order and whole observations without rescanning
            # every polygon for each downgrade on the event loop.
            containing = [replacements.get(incident.id, incident) for incident in containing]
        incidents = list(current_by_id.values())
        retained_containing_levels = [incident.alert_level for incident in containing]
        if current.feed_incomplete:
            current = replace(
                current,
                inside_polygon=bool(containing),
                inside_emergency_warning=any(
                    incident.alert_level == AlertLevel.EMERGENCY for incident in containing
                ),
                inside_watch_and_act=any(
                    incident.alert_level in (AlertLevel.EMERGENCY, AlertLevel.WATCH_AND_ACT)
                    for incident in containing
                ),
                inside_advice=any(
                    incident.alert_level
                    in (AlertLevel.EMERGENCY, AlertLevel.WATCH_AND_ACT, AlertLevel.ADVICE)
                    for incident in containing
                ),
            )
        retained_containing_official_tiers = [
            incident.official_warning_tier
            for incident in containing
            if incident.official_warning_tier is not None
        ]
        retained_containing_highest = max(
            retained_containing_levels,
            key=lambda level: ALERT_LEVEL_PRIORITY.get(level, 0),
            default="",
        )
        retained_official_highest = max(
            retained_containing_official_tiers,
            key=lambda tier: {"Advice": 1, "Watch and Act": 2, "Emergency Warning": 3}.get(tier, 0),
            default="",
        )
        # Preserve fresh hazard matches even when the display retains a
        # higher tier in place of a new covering report with the same ID.
        hazards = {report.event_type for report in current.containing_incidents}
        hazards.update(current._polled_covering_hazards or ())
        rejected = current.polygon_rejected
        if current.instance_type == INSTANCE_TYPE_PERSON and current.location_available:
            # A retained polygon must independently cover this fix.
            lat, lon = current.current_latitude, current.current_longitude
            if lat is not None and lon is not None:
                for report in containing:
                    if report.event_type in hazards:
                        continue
                    matches, failed = recheck(lat, lon, report)
                    rejected |= failed
                    if matches:
                        hazards.add(report.event_type)
        elif current.instance_type == INSTANCE_TYPE_ZONE:
            # The fixed location also keeps its retained matches.
            hazards.update(report.event_type for report in containing)
        return replace(
            current,
            _polled_covering_hazards=frozenset(hazards),
            polygon_rejected=rejected,
            incidents=incidents,
            total_count=max(current.total_count, previous.total_count),
            containing_incidents=containing,
            unmatched_containment_marker_ids=_nonmatching_containment(incidents, containing),
            highest_alert_level=max(
                (previous.highest_alert_level, current.highest_alert_level),
                key=lambda level: ALERT_LEVEL_PRIORITY.get(level, 0),
            ),
            highest_official_warning_tier=ABCEmergencyCoordinator._higher_official_tier(
                previous.highest_official_warning_tier, current.highest_official_warning_tier
            ),
            highest_hazard_severity=ABCEmergencyCoordinator._higher_hazard_severity(
                previous.highest_hazard_severity, current.highest_hazard_severity
            ),
            incidents_by_type={
                key: max(
                    previous.incidents_by_type.get(key, 0), current.incidents_by_type.get(key, 0)
                )
                for key in previous.incidents_by_type.keys() | current.incidents_by_type.keys()
            },
            alert_unclassified=previous.alert_unclassified or current.alert_unclassified,
            inside_polygon=current.inside_polygon or previous.inside_polygon,
            inside_emergency_warning=(
                current.inside_emergency_warning or previous.inside_emergency_warning
            ),
            inside_watch_and_act=(current.inside_watch_and_act or previous.inside_watch_and_act),
            inside_advice=current.inside_advice or previous.inside_advice,
            highest_containing_alert_level=max(
                (
                    previous.highest_containing_alert_level,
                    current.highest_containing_alert_level,
                    retained_containing_highest,
                ),
                key=lambda level: ALERT_LEVEL_PRIORITY.get(level, 0),
            ),
            highest_containing_official_warning_tier=ABCEmergencyCoordinator._higher_official_tier(
                ABCEmergencyCoordinator._higher_official_tier(
                    previous.highest_containing_official_warning_tier,
                    current.highest_containing_official_warning_tier,
                ),
                retained_official_highest or "",
            ),
        )

    @staticmethod
    def _higher_official_tier(first: str, second: str) -> str:
        """Return the more severe explicitly issued warning tier."""
        priorities = {"Advice": 1, "Watch and Act": 2, "Emergency Warning": 3}
        return max((first, second), key=lambda tier: priorities.get(tier, 0))

    @staticmethod
    def _higher_hazard_severity(first: str, second: str) -> str:
        """Return the higher recognized source hazard severity."""
        priorities = {"minor": 1, "moderate": 2, "severe": 3, "extreme": 4}
        return max((first, second), key=lambda severity: priorities.get(severity, 0))

    @staticmethod
    def _preserve_previous_aggregates(
        previous: CoordinatorData, current: CoordinatorData
    ) -> CoordinatorData:
        """Keep totals and proximity winners from potentially missing states."""
        incidents_by_type = {
            key: max(previous.incidents_by_type.get(key, 0), current.incidents_by_type.get(key, 0))
            for key in previous.incidents_by_type.keys() | current.incidents_by_type.keys()
        }
        return replace(
            current,
            total_count=max(previous.total_count, current.total_count),
            nearby_count=max(previous.nearby_count or 0, current.nearby_count or 0),
            nearest_distance_km=(
                current.nearest_distance_km
                if current.nearest_distance_km is not None
                and (
                    previous.nearest_distance_km is None
                    or current.nearest_distance_km <= previous.nearest_distance_km
                )
                else previous.nearest_distance_km
            ),
            nearest_incident=(
                current.nearest_incident
                if current.nearest_distance_km is not None
                and (
                    previous.nearest_distance_km is None
                    or current.nearest_distance_km <= previous.nearest_distance_km
                )
                else previous.nearest_incident
            ),
            highest_alert_level=max(
                (previous.highest_alert_level, current.highest_alert_level),
                key=lambda level: ALERT_LEVEL_PRIORITY.get(level, 0),
            ),
            highest_official_warning_tier=ABCEmergencyCoordinator._higher_official_tier(
                previous.highest_official_warning_tier, current.highest_official_warning_tier
            ),
            highest_hazard_severity=ABCEmergencyCoordinator._higher_hazard_severity(
                previous.highest_hazard_severity, current.highest_hazard_severity
            ),
            incidents_by_type=incidents_by_type,
            alert_unclassified=previous.alert_unclassified or current.alert_unclassified,
        )

    async def _handle_new_incident_detection(self, data: CoordinatorData) -> None:
        """Detect new incidents and fire events for them.

        Args:
            data: The processed coordinator data.
        """
        # GPS loss carries a stale snapshot for display, but is not a fresh sighting.
        if self._instance_type == INSTANCE_TYPE_PERSON and not data.location_available:
            if self._cleanup_old_incidents():
                await asyncio.shield(self._queue_person_history_checkpoint())
        else:
            self._record_new_incidents(data)
            await self._save_seen_incidents()

    def _record_new_incidents(
        self, data: CoordinatorData, *, dispatch_containment: bool = False
    ) -> None:
        """Accept current IDs and emit their new-incident events without yielding."""
        now = datetime.now(UTC).isoformat()
        # Get current incident IDs
        current_ids = {incident.id for incident in data.incidents}

        # Detect new incidents (skip first refresh to avoid spam on startup)
        if not self._first_refresh:
            new_ids = current_ids - self._seen_incident_ids
            if new_ids:
                new_incidents = [
                    i
                    for i in data.incidents
                    if i.id in new_ids and i.id not in data.conflicting_source_ids
                ]
                self._fire_new_incident_events(new_incidents, now)
                # Inline listeners can reconfigure a Zone. Checkpoint only
                # delivered sightings before the post-save publication guard.
                if self._instance_type == INSTANCE_TYPE_ZONE and not self.coverage_config_current:
                    return

        if dispatch_containment:
            self._dispatch_current_containment_events(data)

        # Merge current IDs into history: refresh last-seen timestamps for
        # current incidents and keep absent ones until retention expires.
        self._seen_incidents.update(dict.fromkeys(current_ids, now))
        covering_ids = {incident.id for incident in data.containing_incidents}
        if not data.feed_incomplete:
            self._covering_ids = covering_ids
        elif self._covering_ids is not None:
            # A check with a gap cannot prove that a report stopped covering.
            self._covering_ids = self._covering_ids | covering_ids
        self._cleanup_old_incidents()
        self._first_refresh = False

    async def _update_state_mode(self) -> CoordinatorData:
        """Fetch data for state mode (all incidents in a state)."""
        if not self._state:
            raise UpdateFailed("No state configured")

        try:
            _LOGGER.debug("Fetching emergency data for configured state")
            response = await _async_fetch_state(
                self.hass, self._client, self._state, self._active_state_reads
            )
        except (ABCEmergencyConnectionError, TimeoutError) as err:
            category = (
                "timeout"
                if isinstance(err, TimeoutError)
                or (err.__cause__ and isinstance(err.__cause__, TimeoutError))
                else "connection"
            )
            self._log_single_api_failure(category, None)
            raise UpdateFailed("Connection error: ABC Emergency API request failed") from err
        except ABCEmergencyAPIError as err:
            self._log_single_api_failure("api", err.status)
            raise UpdateFailed("API error: ABC Emergency API request failed") from err

        self._last_feed_incomplete = False
        self._logged_failure_signature = ()
        feed = self._validated_observation_feed(response, self._state)
        self._block_scope_free_poll()
        observations = self._coalesce_observations(self._state_observations(feed, self._state))
        data = self._state_snapshot(
            self._parse_observations(observations, latitude=None, longitude=None)
        )
        if not data.feed_incomplete:
            self._last_successful_feed_check = datetime.now(UTC)
        self._single_mode_error_key = None
        return data

    def _log_single_api_failure(self, category: str, status: int | None) -> None:
        """Log a single-state API failure once until a successful request."""
        key = (category, status)
        if key == self._single_mode_error_key:
            return
        self._single_mode_error_key = key
        if status is None:
            _LOGGER.error("ABC Emergency %s request failed", category)
        else:
            _LOGGER.error("ABC Emergency API request failed: HTTP %s", status)

    async def _fetch_states_filtered(
        self, states: list[str]
    ) -> tuple[list[_SourceObservation], bool]:
        """Fetch states concurrently with a shared cap and finite time budget.

        Results merge in request order, not completion order. A failed state is
        logged and skipped while other states still succeed, so
        successful incidents are kept (issue #122 review). UpdateFailed is raised
        only when every requested state fails.

        Raises:
            UpdateFailed: If every requested state fetch fails.
        """
        self._last_feed_incomplete = False
        self._state_responses_verified = True
        observations: list[_SourceObservation] = []
        failures: list[tuple[str, Exception]] = []

        async def fetch(
            state: str,
        ) -> tuple[str, EmergencySearchResponse | None, Exception | None]:
            error: Exception | None = None
            try:
                response = await _async_fetch_state(
                    self.hass, self._client, state, self._active_state_reads
                )
            except (ABCEmergencyConnectionError, ABCEmergencyAPIError, TimeoutError) as err:
                response = None
                error = err
            finally:
                # Keep the veto until all workers drain, even for cancellation
                # or an unexpected exception that must still reach Core.
                self._publication_token = None
                self._location_inputs_pending = True
            return state, response, error

        tasks = [asyncio.create_task(fetch(state)) for state in states]
        try:
            done, pending = await asyncio.wait(tasks, timeout=_STATE_FETCH_TIMEOUT)
            for task in pending:
                task.cancel()
            if pending:
                await asyncio.gather(*pending, return_exceptions=True)
                self._last_feed_incomplete = True
            if not done:
                raise UpdateFailed("No state feeds completed within the refresh budget")
            results = [task.result() for task in tasks if task in done]
        except asyncio.CancelledError:
            for task in tasks:
                task.cancel()
            await asyncio.gather(*tasks, return_exceptions=True)
            raise
        finally:
            self._location_inputs_pending = False
        for state, response, err in results:
            if err is not None:
                failures.append((state, err))
                continue
            feed = self._validated_observation_feed(response, state)
            observations.extend(self._state_observations(feed, state))
        self._block_scope_free_poll()

        # Partial failure keeps successful incidents (issue #122), but the snapshot is
        # incomplete: an empty result must not read as No alert (issue #149).
        self._last_feed_incomplete = (
            (bool(failures) and len(failures) < len(states))
            or self._last_feed_incomplete
            or len(results) < len(states)
        )
        if not any(response is not None for _, response, _ in results) and len(results) < len(
            states
        ):
            raise UpdateFailed("No state feeds returned data")
        failure_signature = tuple(
            sorted(
                [
                    (
                        type(err).__name__,
                        err.status if isinstance(err, ABCEmergencyAPIError) else None,
                    )
                    for _, err in failures
                ],
                key=lambda item: (item[0], item[1] is not None, item[1] or 0),
            )
        )
        if failure_signature != self._logged_failure_signature:
            self._logged_failure_signature = failure_signature
            if failure_signature:
                category, status = failure_signature[0]
                if status is None:
                    _LOGGER.warning(
                        "ABC Emergency request failed for %d configured state(s) (%s)",
                        len(failures),
                        category,
                    )
                else:
                    _LOGGER.warning(
                        "ABC Emergency request failed for %d configured state(s) (%s, HTTP %s)",
                        len(failures),
                        category,
                        status,
                    )
        if failures and len(failures) == len(states):
            _, first_err = failures[0]
            if isinstance(first_err, ABCEmergencyConnectionError):
                raise UpdateFailed(
                    "Connection error: ABC Emergency API request failed"
                ) from first_err
            raise UpdateFailed("API error: ABC Emergency API request failed") from first_err
        return self._coalesce_observations(observations), not self._last_feed_incomplete

    def _validated_observation_feed(self, response: object, state: str) -> ValidatedFeed:
        feed = validate_search_feed(response)
        # Compare the raw scope and counters before border filtering or merging.
        # Never use a counter to discard an observed warning.
        matches = _matches_state_request(response, state, feed)
        self._state_responses_verified &= matches is True
        # Legacy feeds without scope metadata remain readable (#146). Explicit
        # metadata establishes the contract even if incomplete or contradictory.
        # A search-wide total alone says nothing about state scope. Malformed
        # cards can also make that total differ from the validated card count.
        scope = state.lower()
        if isinstance(response, dict) and (
            "stateName" in response
            or "stateCount" in response
            or (matches is False and not feed.malformed)
        ):
            self._states_with_scope_metadata.add(scope)
        if matches is False or (matches is None and scope in self._states_with_scope_metadata):
            self._last_feed_incomplete = True
        if feed.malformed:
            self._note_malformed_feed()
        self._identity_conflicts.update(feed.conflicting | feed.blocked)
        # A lone malformed feature can be blocked without competing reports.
        self._source_conflict |= bool(feed.conflicting)
        self._split_layers.update(feed.split_layers)
        self._raw_identity_uncertain |= not isinstance(response, dict) or _has_ambiguous_ids(
            response
        )
        return feed

    def _block_scope_free_poll(self) -> None:
        """After a fully verified baseline, require proof on every restored search."""
        if self._persisted_scope_required and not self._state_responses_verified:
            self._last_feed_incomplete = True

    def _state_observations(self, feed: ValidatedFeed, state: str) -> list[_SourceObservation]:
        carded = {card["id"] for card in feed.emergencies}
        if any(
            feature["id"] not in carded
            and (feature["properties"].get("state") or state).casefold() == state.casefold()
            for feature in feed.features
        ):
            # Incidents are built only from cards. Map data for this state with
            # no card is an incident we cannot show, not a complete check (#476).
            self._last_feed_incomplete = True
        first_card: dict[str, Emergency] = {}
        disputed: set[str] = set()
        for card in feed.emergencies:
            incident_id = card["id"]
            if (
                first_card.setdefault(incident_id, card) != card
                or incident_id in feed.unreadable_cards
            ):
                disputed.add(incident_id)
        if not disputed:
            cards = self._filter_emergencies_by_state(feed.emergencies, feed.features, state)
            return self._pair_observations(cards, feed.features)

        self._identity_conflicts.update(disputed)
        self._source_conflict = True
        self._last_feed_incomplete = True
        # A shared feature cannot supply issuer or tier to any one of these
        # cards. Preserve the existing state filter and negative authority
        # conservatively: neither may become positive evidence on detachment.
        quarantined = {
            feature["id"]
            for feature in feed.features
            if feature["id"] in disputed
            and (
                (
                    (feature_state := feature["properties"].get("state"))
                    and feature_state.lower() != state.lower()
                )
                or (
                    (alert_type := feature["properties"].get("alertType"))
                    and alert_type.casefold() not in {"warning", "watch", "advice"}
                )
            )
        }
        features = [feature for feature in feed.features if feature["id"] not in disputed]
        cards = self._filter_emergencies_by_state(
            [card for card in feed.emergencies if card["id"] not in quarantined], features, state
        )
        return self._pair_observations(cards, features)

    @staticmethod
    def _pair_observations(
        cards: list[Emergency], features: list[Feature] | None
    ) -> list[_SourceObservation]:
        by_id = {
            feature.get("id") or feature["properties"].get("id"): feature
            for feature in features or []
        }
        return [_SourceObservation(card, by_id.get(card.get("id"))) for card in cards]

    def _coalesce_observations(
        self, observations: list[_SourceObservation]
    ) -> list[_SourceObservation]:
        by_id: dict[str, list[_SourceObservation]] = {}
        accepted: list[_SourceObservation] = []
        for observation in observations:
            incident_id = observation.card["id"]
            copies = by_id.setdefault(incident_id, [])
            if observation in copies:
                continue
            if copies:
                self._identity_conflicts.add(incident_id)
                self._source_conflict = True
                self._last_feed_incomplete = True
            copies.append(observation)
            accepted.append(observation)
        return accepted

    def _note_malformed_feed(self) -> None:
        """Retain positives without using malformed input to confirm containment."""
        self._last_feed_incomplete = True
        self._malformed_feed = True

    def _check_zone_configuration(self) -> None:
        """Reject old coordinates or radii while waiting for Core to reload."""
        if self._is_current_entry() and not self.coverage_config_current:
            raise UpdateFailed("Zone configuration changed; awaiting reload")

    async def _update_zone_mode(self) -> CoordinatorData:
        """Fetch data for zone mode (incidents near a fixed location)."""
        if self._latitude is None or self._longitude is None:
            raise UpdateFailed("No location configured")

        # Fetch every state whose box meets the largest configured radius (Issue #122)
        states = get_states_for_radius(self._latitude, self._longitude, max(self._radii.values()))
        if not states:
            raise UpdateFailed("Could not determine state from coordinates")

        _LOGGER.debug("Fetching emergency data for configured zone")
        observations, feed_complete = await self._fetch_states_filtered(states)
        if not self._is_current_entry():
            # Do not fall back to synchronous containment for an obsolete poll.
            return CoordinatorData(
                instance_type=INSTANCE_TYPE_ZONE,
                location_available=False,
                feed_incomplete=True,
                current_latitude=self._latitude,
                current_longitude=self._longitude,
            )

        data = await self._async_process_location_emergencies(
            observations,
            self._latitude,
            self._longitude,
            INSTANCE_TYPE_ZONE,
        )
        data = replace(data, feed_incomplete=data.feed_incomplete or not feed_complete)
        if feed_complete and not data.feed_incomplete:
            self._last_successful_feed_check = datetime.now(UTC)
        return data

    @staticmethod
    def _unavailable_person_snapshot(previous: CoordinatorData | None) -> CoordinatorData:
        """Retain last known positives without confirming a location or clear."""
        return replace(
            previous if previous is not None else CoordinatorData(),
            instance_type=INSTANCE_TYPE_PERSON,
            location_available=False,
            feed_incomplete=True,
            alert_unclassified=True,
            notification_incident=None,
        )

    async def _update_person_mode(self) -> CoordinatorData:
        """Fetch data for person mode (incidents near a person's location)."""
        # Reconfiguration precedes reload. An unchanged fix on the previous
        # person cannot authorise a fetch or a sighting for the new settings.
        if not self.coverage_config_current:
            raise _PersonSourceChanged
        entity_id = self._person_entity_id
        if not entity_id:
            raise UpdateFailed("No person entity configured")
        entity_id = entity_id.lower()

        person_state = self.hass.states.get(entity_id)
        if person_state is None:
            raise PersonEntityNotFoundError("Configured person entity was not found")

        fix = _person_fix(person_state)
        if fix is None:
            _LOGGER.debug("Configured person has no valid location data")
            return self._unavailable_person_snapshot(self.data)

        # Fetch every state whose box meets the largest configured radius (Issue #122)
        latitude, longitude = fix.latitude, fix.longitude
        states = get_states_for_radius(latitude, longitude, max(self._radii.values()))
        source_changed = False

        @callback
        def is_person(event_data: EventStateChangedData) -> bool:
            return event_data["entity_id"] == entity_id

        @callback
        def observe_source(event: Event[EventStateChangedData]) -> None:
            nonlocal source_changed
            if _person_fix(event.data["new_state"]) != fix:
                source_changed = True

        def check_source() -> None:
            # The live read also catches changes not yet seen by the callback.
            if (
                source_changed
                or _person_fix(self.hass.states.get(entity_id)) != fix
                or self._history_removed
                or not self.coverage_config_current
            ):
                raise _PersonSourceChanged

        # Listen inline as older Core's indexed helper defers state callbacks.
        # Re-reading only after awaits would miss a fix that leaves and returns.
        unsubscribe = self.hass.bus.async_listen(
            EVENT_STATE_CHANGED, observe_source, event_filter=is_person
        )
        publication = self._person_publication
        if publication is not None:
            publication.unsubscribe = unsubscribe
            assert person_state is not None
            publication.diagnostics_revision = (
                fix,
                person_state.last_updated,
                person_state.context.id,
            )

        try:
            if not states:
                # Known coordinates outside supported coverage do not establish
                # world-wide incident absence, but still depend on this fix.
                _LOGGER.debug("Configured person is outside the supported area")
                feed_complete = False
                data = CoordinatorData(
                    incidents=[],
                    total_count=0,
                    nearby_count=0,
                    instance_type=INSTANCE_TYPE_PERSON,
                    location_available=True,
                    feed_incomplete=True,
                    # Nothing was requested, so the zeros are not a check (#287).
                    alert_unclassified=True,
                    current_latitude=latitude,
                    current_longitude=longitude,
                )
            else:
                try:
                    _LOGGER.debug("Fetching emergency data for configured person")
                    observations, feed_complete = await self._fetch_states_filtered(states)
                except UpdateFailed:
                    check_source()
                    raise
                check_source()
                data = await self._async_process_location_emergencies(
                    observations,
                    latitude,
                    longitude,
                    INSTANCE_TYPE_PERSON,
                )
                check_source()
                if self._history_needs_checkpoint() or self._history_lock.locked():
                    # While earlier history drains, a processed warning or a
                    # failed state fetch can invalidate an old negative. Do
                    # not publish this candidate until the fix is rechecked.
                    self._unpublished_location = (
                        data if feed_complete else replace(data, feed_incomplete=True)
                    )
                    try:
                        await asyncio.shield(self._queue_person_history_checkpoint())
                    finally:
                        self._unpublished_location = None
                    check_source()
            if publication is not None:
                publication.check = check_source
        finally:
            if publication is None:
                unsubscribe()
        data = replace(data, feed_incomplete=data.feed_incomplete or not feed_complete)
        if not feed_complete:
            data = replace(
                data,
                alert_unclassified=True,
                feed_incomplete=True,
            )
        return data

    def _process_state_emergencies(
        self, emergencies: list[Emergency], features: list[Feature] | None = None
    ) -> CoordinatorData:
        """Process cards and features from one state response."""
        return self._state_snapshot(
            self._parse_observations(
                self._pair_observations(emergencies, features), latitude=None, longitude=None
            )
        )

    def _state_snapshot(self, observations: list[EmergencyIncident]) -> CoordinatorData:
        # Keep legacy bucket but publish the explicit official tier separately.
        highest_alert_level = self._get_highest_alert_level(observations)
        highest_official_warning_tier = self._get_highest_official_warning_tier(observations)
        highest_severity = highest_hazard_severity([i.hazard_severity for i in observations])
        incidents = _project_incidents(observations)

        # Count incidents by type
        incidents_by_type: dict[str, int] = {}
        for incident in incidents:
            event_type = incident.event_type
            incidents_by_type[event_type] = incidents_by_type.get(event_type, 0) + 1

        return CoordinatorData(
            incidents=incidents,
            total_count=len(incidents),
            nearby_count=None,  # Not applicable for state mode
            nearest_distance_km=None,  # Not applicable for state mode
            nearest_incident=None,  # Not applicable for state mode
            highest_alert_level=highest_alert_level,
            highest_official_warning_tier=highest_official_warning_tier,
            highest_hazard_severity=highest_severity,
            incidents_by_type=incidents_by_type,
            instance_type=INSTANCE_TYPE_STATE,
            location_available=True,
            alert_unclassified=(
                bool(incidents) and any(not incident.alert_level for incident in incidents)
            ),
            feed_incomplete=self._last_feed_incomplete,
        )

    async def _async_process_location_emergencies(
        self,
        observations: list[_SourceObservation],
        latitude: float,
        longitude: float,
        instance_type: Literal["zone", "person"],
    ) -> CoordinatorData:
        """Prepare polygon geometry in bounded worker batches before loop work."""
        with self._geometry_generation_lock:
            self._geometry_work_generation += 1
            generation = self._geometry_work_generation
            geometry_cache_valid = self._geometry_cache_valid
        incidents = self._parse_observations(observations, latitude=latitude, longitude=longitude)
        if not geometry_cache_valid:
            return self._process_location_emergencies_from_incidents(
                incidents, latitude, longitude, instance_type
            )
        active_polygons = {
            incident.id: incident.polygons
            for incident in incidents
            if incident.has_polygon
            and incident.polygons
            and incident.id not in self._identity_conflicts
        }
        self._prepared_geometry_by_id = {
            incident_id: value
            for incident_id, value in self._prepared_geometry_by_id.items()
            if incident_id in active_polygons and value[0] == active_polygons[incident_id]
        }
        self._exclusion_hulls_by_id = {
            incident_id: hulls
            for incident_id, hulls in self._exclusion_hulls_by_id.items()
            if incident_id in self._prepared_geometry_by_id
        }
        work: list[EmergencyIncident] = []
        for incident in incidents:
            if not incident.has_polygon or not incident.polygons:
                continue
            cached = self._prepared_geometry_by_id.get(incident.id)
            if cached is not None and cached[0] == incident.polygons:
                incident._prepared_polygons = cached[1]
                incident._prepared_polygon_source = cached[0]
                incident._exclusion_hulls = self._exclusion_hulls_by_id.get(incident.id, [])
            else:
                work.append(incident)
        if work:
            # The new reports are here but their boundaries are not checked.
            # Do not let a previous miss or private Zone grant survive the wait.
            self._publication_token = None
            self._location_inputs_pending = True
            try:
                for offset in range(0, len(work), 8):
                    batch = work[offset : offset + 8]
                    await self.hass.async_add_executor_job(_prepare_geometry_batch, batch)
                    await asyncio.sleep(0)
                    if not self._is_current_entry():
                        break
            finally:
                self._location_inputs_pending = False
        if not self._is_current_entry():
            self._prepared_geometry_by_id.clear()
            self._exclusion_hulls_by_id.clear()
            return CoordinatorData(
                incidents=[],
                instance_type=instance_type,
                location_available=False,
                feed_incomplete=True,
                current_latitude=latitude,
                current_longitude=longitude,
            )
        rejected_ids: set[str] = set()
        result = self._process_location_emergencies_from_incidents(
            incidents, latitude, longitude, instance_type, rejected_ids=rejected_ids
        )
        result.geometry_generation = generation
        # Even a fully prepared set can raise during containment. Retire the
        # cached set and prevent re-admission until a fresh check succeeds.
        for incident_id in rejected_ids:
            self._prepared_geometry_by_id.pop(incident_id, None)
            self._exclusion_hulls_by_id.pop(incident_id, None)
            active_polygons.pop(incident_id, None)
        for incident in incidents:
            if incident.id in active_polygons:
                geometry_snapshot = incident._prepared_polygon_source
                prepared = incident._prepared_polygons
                # A preparation error may be transient. Keep usable parts for
                # this poll, but retry incomplete sets on the next poll (#278).
                if (
                    geometry_snapshot is not None
                    and prepared is not None
                    and boundary_settled(incident)
                ):
                    if incident._exclusion_hulls:
                        self._exclusion_hulls_by_id[incident.id] = incident._exclusion_hulls
                    self._prepared_geometry_by_id[incident.id] = (
                        geometry_snapshot,
                        cast(list[object], prepared),
                    )
        return result

    def _process_location_emergencies(
        self,
        emergencies: list[Emergency],
        latitude: float,
        longitude: float,
        instance_type: Literal["zone", "person"],
        features: list[Feature] | None = None,
    ) -> CoordinatorData:
        """Keep synchronous compatibility for existing integrations and tests."""
        return self._process_location_emergencies_from_incidents(
            self._parse_observations(
                self._pair_observations(emergencies, features),
                latitude=latitude,
                longitude=longitude,
            ),
            latitude,
            longitude,
            instance_type,
        )

    def _parse_observations(
        self,
        observations: list[_SourceObservation],
        *,
        latitude: float | None,
        longitude: float | None,
    ) -> list[EmergencyIncident]:
        """Create parsed incidents and preserve incomplete-feed tracking."""
        incidents: list[EmergencyIncident] = []
        for observation in observations:
            matched = self._feature_alert_metadata(observation.feature)
            feature_geometry = observation.feature.get("geometry") if observation.feature else None
            incident = self._create_incident(
                observation.card,
                latitude=latitude,
                longitude=longitude,
                # Private handoffs require an intact matching representation.
                # Normal containment still uses the card, not the map layers.
                geometry_corroborated=(
                    self._instance_type == INSTANCE_TYPE_ZONE
                    and observation.card["id"] not in self._split_layers
                    and feature_geometry == observation.card["geometry"]
                    and geometry_valid(feature_geometry)
                ),
                feature_alert_level=matched.alert_level,
                feature_alert_type=matched.alert_type,
                feature_alert_info=matched.alert_info,
                feature_area_description=matched.area_description,
                feature_summary=matched.summary,
                feature_source_name=matched.source_name,
                feature_source_url=matched.source_url,
                feature_affected_abc_region=matched.affected_abc_region,
            )
            if incident is not None:
                # Private veto only. Null is not proof of an active warning.
                if observation.feature is not None:
                    properties = observation.feature["properties"]
                    incident._archive_explicitly_null = (
                        "systemArchivedTime" in properties
                        and properties["systemArchivedTime"] is None
                    )
                    # Display only (#479). A future effective time is normal;
                    # a sent time beyond the clock skew is untrusted, as updated.
                    incident.notice_effective = parse_source_time(properties.get("effective"))
                    incident.notice_sent = parse_source_updated(properties.get("sent"))
                incidents.append(incident)
            else:
                self._last_feed_incomplete = True
        _withhold_disputed_notice_times(incidents)
        return incidents

    def _process_location_emergencies_from_incidents(
        self,
        all_incidents: list[EmergencyIncident],
        latitude: float,
        longitude: float,
        instance_type: Literal["zone", "person"],
        *,
        rejected_ids: set[str] | None = None,
    ) -> CoordinatorData:
        """Compute containment and publish the location snapshot on the loop."""
        # CRITICAL: Check containment for ALL incidents BEFORE radius filtering
        # This is required because a polygon's centroid may be far away but the
        # polygon itself may still contain the monitored point (issue #73)
        containing_incidents: list[EmergencyIncident] = []
        polygon_rejected = False
        rejected_polygon_count = 0
        # A hull can only rule a location out. It cannot show that a report
        # which covered this location has stopped covering it (#253).
        # The saved IDs keep that true after a restart.
        known_covering = self._covering_ids
        for incident in all_incidents:
            if incident.has_polygon:
                # Use cached prepared geometries for efficient containment check
                contains, failed, rejected, retry = check_incident_boundary(
                    latitude, longitude, incident
                )
                rejected_polygon_count += rejected
                if (
                    rejected
                    and not contains
                    and (
                        known_covering is None
                        or incident.id in known_covering
                        or incident.id in self._previously_containing_incidents
                    )
                ):
                    failed = True
                if failed:
                    polygon_rejected = True
                    if retry and rejected_ids is not None:
                        rejected_ids.add(incident.id)
                    self._note_malformed_feed()
                # Use object.__setattr__ to modify frozen-like dataclass field
                object.__setattr__(incident, "contains_point", contains)
                if contains:
                    containing_incidents.append(incident)
            else:
                # Point geometry cannot contain the monitored point
                object.__setattr__(incident, "contains_point", False)

        # Calculate containment summary fields
        # A single displayed winner per ID cannot answer every hazard filter.
        # Capture only actual polygon matches, without linking IDs or tiers.
        covering = containing_incidents
        containing_incidents = _project_incidents(covering)
        polled_hazards = (
            frozenset(report.event_type for report in covering)
            if len(covering) != len(containing_incidents)
            else None
        )
        containment_data = self._calculate_containment_summary(containing_incidents)

        # Sort by distance (nearest first)
        all_incidents.sort(
            key=lambda i: i.distance_km if i.distance_km is not None else float("inf")
        )

        # Calculate nearby incidents based on per-type radii
        nearby_observations = [
            i
            for i in all_incidents
            if i.distance_km is not None
            and i.distance_km <= self._get_radius_for_incident(i.event_type)
        ]
        nearby_incidents = sorted(
            _project_incidents(nearby_observations),
            key=lambda incident: (
                incident.distance_km if incident.distance_km is not None else float("inf")
            ),
        )

        # Find nearest incident
        nearest_incident: EmergencyIncident | None = None
        nearest_distance: float | None = None
        if all_incidents:
            ordered_incidents = iter(all_incidents)
            nearest_incident = next(ordered_incidents)
            nearest_distance = nearest_incident.distance_km
            # Keep the nearest ID and distance, but use the same conservative
            # projection as markers for conflicting observations at that distance.
            tied_observations = [nearest_incident]
            for incident in ordered_incidents:
                if incident.distance_km != nearest_distance:
                    break
                if incident.id == nearest_incident.id:
                    tied_observations.append(incident)
            if len(tied_observations) > 1:
                nearest_incident = _project_incidents(tied_observations)[0]

        # One notification incident per update across containment OR proximity.
        notification_incident = select_notification_incident(containing_incidents, nearby_incidents)

        # Determine compatibility alert level and explicit official AWS tier.
        highest_alert_level = self._get_highest_alert_level(nearby_observations)
        # Read every observation, not one winner per ID. A warning or hazard that
        # covers the location counts even when its centre is outside the radius
        # (#278, #482).
        highest_official_warning_tier = self._get_highest_official_warning_tier(
            [*nearby_observations, *covering]
        )
        highest_severity = highest_hazard_severity(
            [i.hazard_severity for i in (*nearby_observations, *covering)]
        )

        # Count incidents by type: nearby or covering the location, once per ID (#477).
        incidents_by_type: dict[str, int] = {}
        for incident in _project_incidents([*nearby_incidents, *containing_incidents]):
            event_type = incident.event_type
            incidents_by_type[event_type] = incidents_by_type.get(event_type, 0) + 1

        return CoordinatorData(
            incidents=nearby_incidents,  # Only include incidents within configured radii
            total_count=len({incident.id for incident in all_incidents}),
            nearby_count=len(nearby_incidents),
            nearest_distance_km=nearest_distance,
            nearest_incident=nearest_incident,
            highest_alert_level=highest_alert_level,
            highest_official_warning_tier=highest_official_warning_tier,
            highest_hazard_severity=highest_severity,
            incidents_by_type=incidents_by_type,
            instance_type=instance_type,
            location_available=True,
            current_latitude=latitude,
            current_longitude=longitude,
            feed_incomplete=self._last_feed_incomplete,
            polygon_rejected=polygon_rejected,
            rejected_polygon_count=rejected_polygon_count,
            alert_unclassified=any(
                not incident.alert_level
                for incident in [*nearby_incidents, *containment_data["containing_incidents"]]
            ),
            containing_incidents=containment_data["containing_incidents"],
            _polled_covering_hazards=polled_hazards,
            unmatched_containment_marker_ids=_nonmatching_containment(
                nearby_incidents, containing_incidents
            ),
            inside_polygon=containment_data["inside_polygon"],
            inside_emergency_warning=containment_data["inside_emergency_warning"],
            inside_watch_and_act=containment_data["inside_watch_and_act"],
            inside_advice=containment_data["inside_advice"],
            highest_containing_alert_level=containment_data["highest_containing_alert_level"],
            highest_containing_official_warning_tier=containment_data[
                "highest_containing_official_warning_tier"
            ],
            notification_incident=notification_incident,
        )

    def _calculate_containment_summary(
        self,
        containing_incidents: list[EmergencyIncident],
    ) -> _ContainmentSummary:
        """Calculate containment summary fields from containing incidents.

        Args:
            containing_incidents: List of incidents whose polygons contain the point.

        Returns:
            Dictionary with containment summary fields.
        """
        inside_polygon = len(containing_incidents) > 0

        # Check alert levels in containing incidents
        inside_emergency_warning = False
        inside_watch_and_act = False
        inside_advice = False

        for incident in containing_incidents:
            level = incident.alert_level
            if level == AlertLevel.EMERGENCY:
                inside_emergency_warning = True
                inside_watch_and_act = True  # Emergency implies Watch and Act
                inside_advice = True  # Emergency implies Advice
            elif level == AlertLevel.WATCH_AND_ACT:
                inside_watch_and_act = True
                inside_advice = True  # Watch and Act implies Advice
            elif level == AlertLevel.ADVICE:
                inside_advice = True

        # Calculate highest containing alert level
        highest_containing_alert_level = self._get_highest_alert_level(containing_incidents)
        highest_containing_official_warning_tier = self._get_highest_official_warning_tier(
            containing_incidents
        )

        return _ContainmentSummary(
            containing_incidents=containing_incidents,
            inside_polygon=inside_polygon,
            inside_emergency_warning=inside_emergency_warning,
            inside_watch_and_act=inside_watch_and_act,
            inside_advice=inside_advice,
            highest_containing_alert_level=highest_containing_alert_level,
            highest_containing_official_warning_tier=highest_containing_official_warning_tier,
        )

    def _create_incident(
        self,
        emergency: Emergency,
        *,
        latitude: float | None,
        longitude: float | None,
        feature_alert_level: str | None = None,
        feature_alert_type: FeatureAlertTypeLiteral | None = None,
        feature_alert_info: AlertLevelInfo | None = None,
        feature_area_description: str | None = None,
        feature_summary: str | None = None,
        feature_source_name: str | None = None,
        feature_source_url: str | None = None,
        feature_affected_abc_region: AffectedAbcRegion | None = None,
        geometry_corroborated: bool = False,
    ) -> EmergencyIncident | None:
        """Create an EmergencyIncident from raw API data.

        Args:
            emergency: Emergency object from the API.
            latitude: Reference latitude for distance calculation (None for state mode).
            longitude: Reference longitude for distance calculation (None for state mode).
            feature_area_description: Matched feature's affected-area description
                (``areaDesc``), or None when the source omits it (issue #141).
            feature_summary: Matched feature's plain-text summary (``textSummary``),
                or None when the source omits it (issue #141).
            feature_source_name: Matched feature's attributed agency name
                (``orgName``), or None when the source omits it (issue #141).
            feature_source_url: Matched feature's attributed agency homepage
                (``orgWeb``), or None when the source omits it (issue #141).
            feature_affected_abc_region: Matched feature's affected ABC local
                radio region (``affectedAbcRegion``), or None when the source
                omits it (issue #147). A station lookup failure here never
                affects the warning tier or instructions.

        Returns:
            Processed EmergencyIncident or None if coordinates can't be extracted.
        """
        # Cards without a stable id cannot be tracked or de-duplicated (issue #146).
        # Skip them rather than merge unidentified warnings under one entity.
        if not emergency.get("id"):
            _LOGGER.warning("Skipping emergency card without an id")
            return None

        # Extract coordinates and geometry from raw geometry
        location, geometry_type, polygons = self._extract_location_and_geometry(
            emergency["geometry"]
        )
        if location is None:
            _LOGGER.warning("Could not extract location for emergency")
            return None

        # Calculate distance and bearing if reference location provided
        distance: float | None = None
        bearing: float | None = None
        direction: str | None = None

        if latitude is not None and longitude is not None:
            distance = calculate_distance(
                latitude,
                longitude,
                location.latitude,
                location.longitude,
            )
            bearing = get_bearing(
                latitude,
                longitude,
                location.latitude,
                location.longitude,
            )
            direction = bearing_to_direction(bearing)

        # Parse timestamp
        # A missing or malformed source time stays unknown: substituting the
        # poll time would present an undated warning as freshly updated (#282).
        timestamp_block = emergency.get("emergencyTimestampPrepared")
        raw_updated = (
            timestamp_block.get("updatedTime") if isinstance(timestamp_block, dict) else None
        )
        updated = parse_source_updated(raw_updated)

        # cardBody fields may be missing in some incidents
        card_body = emergency.get("cardBody", {})
        alert_info = emergency["alertLevelInfoPrepared"]
        warning_levels = resolve_warning_levels(
            alert_info["level"],
            alert_info["text"],
            feature_alert_level,
            feature_alert_type,
            feature_alert_info,
        )
        freshness: str
        age_seconds: int | None
        if updated is None or (age_clock := self.source_age_clock()) is None:
            freshness, age_seconds = "unknown", None
        else:
            freshness, age_seconds = warning_freshness(updated, age_clock)

        # Affected ABC local radio station: a plain brand name plus a verified
        # user-initiated link, built only from feed data already present on
        # the matched feature. A missing or unsafe region slug (station
        # lookup failure) silently yields no link; it never raises and never
        # affects the warning tier/instructions computed above (issue #147).
        abc_radio_station: str | None = None
        abc_radio_url: str | None = None
        if feature_affected_abc_region is not None:
            abc_radio_station = sanitize_plain_text(feature_affected_abc_region.get("brandName"))
            abc_radio_url = abc_local_radio_url(feature_affected_abc_region.get("region"))

        area = sanitize_plain_text(feature_area_description)
        # Display cleanup can consume geographic constraints between < and >.
        # For private attempts allow only cosmetic runs of ordinary spaces.
        area_preserved = (
            area is not None
            and feature_area_description is not None
            and feature_area_description.isprintable()
            and " ".join(feature_area_description.split()) == area
        )
        return EmergencyIncident(
            id=emergency["id"],
            headline=emergency["headline"],
            alert_level=warning_levels.alert_level,
            alert_text=warning_levels.alert_text,
            hazard_severity=warning_levels.hazard_severity,
            official_warning_tier=warning_levels.official_warning_tier,
            _tier_consistent=warning_levels.tier_consistent,
            _tier_absent=warning_levels.tier_absent,
            _geometry_corroborated=geometry_corroborated,
            _area_preserved=area_preserved,
            warning_freshness=freshness,
            warning_age_seconds=age_seconds,
            event_type=emergency["eventLabelPrepared"]["labelText"],
            event_icon=emergency["eventLabelPrepared"]["icon"],
            status=card_body.get("status"),
            size=card_body.get("size"),
            source=card_body.get("source", "Unknown"),
            instructions=card_body.get("instructions") or None,
            warning_url=official_warning_url(emergency.get("to")),
            location=location,
            updated=updated,
            distance_km=distance,
            bearing=bearing,
            direction=direction,
            geometry_type=geometry_type,
            polygons=polygons,
            has_polygon=polygons is not None and len(polygons) > 0,
            area_description=area,
            summary=sanitize_plain_text(feature_summary),
            source_name=sanitize_plain_text(feature_source_name),
            source_url=sanitize_web_url(feature_source_url),
            abc_radio_station=abc_radio_station,
            abc_radio_url=abc_radio_url,
        )

    def _extract_location_and_geometry(
        self, geometry: Geometry
    ) -> tuple[Coordinate | None, str | None, list[StoredPolygon] | None]:
        """Extract location coordinates AND polygon geometry from geometry.

        Handles various geometry types:
        - GeometryCollection: Uses first Point geometry for location, extracts all Polygon members
        - Point: Uses coordinates directly, no polygon
        - Polygon/MultiPolygon: Calculates centroid, extracts polygon coordinates

        Args:
            geometry: Geometry object from the API.

        Returns:
            Tuple of (location, geometry_type, polygons).
        """
        geom_type = geometry["type"]
        location: Coordinate | None = None
        polygons: list[StoredPolygon] | None = None

        if geom_type == "GeometryCollection":
            collection = cast(GeometryCollectionGeometry, geometry)
            geometries = collection["geometries"]

            # First pass: find Point for location
            for geom in geometries:
                if geom["type"] == "Point":
                    coords = geom["coordinates"]
                    if len(coords) >= 2:
                        location = Coordinate(latitude=coords[1], longitude=coords[0])
                    break

            # Collect every supported Polygon and MultiPolygon member in order.
            # Preserve holes and flatten MultiPolygon members into stored polygons.
            polygon_geometries = [geom for geom in geometries if geom["type"] == "Polygon"]
            multipolygon_geometries = [
                geom for geom in geometries if geom["type"] == "MultiPolygon"
            ]
            polygon_members_present = bool(polygon_geometries or multipolygon_geometries)
            if polygon_members_present:
                polygons = [
                    self._extract_stored_polygon(polygon["coordinates"])
                    for polygon in polygon_geometries
                ]
                for multipolygon in multipolygon_geometries:
                    polygons.extend(
                        self._extract_stored_polygon(coordinates)
                        for coordinates in multipolygon["coordinates"]
                    )

            # Use the first polygonal member only when no point is present.
            if location is None:
                if polygon_geometries:
                    location = self._calculate_polygon_centroid_from_polygon(polygon_geometries[0])
                elif multipolygon_geometries:
                    first_multipolygon = cast(
                        TopLevelMultiPolygonGeometry, multipolygon_geometries[0]
                    )
                    location = self._calculate_multipolygon_centroid(first_multipolygon)

        elif geom_type == "Point":
            point = cast(TopLevelPointGeometry, geometry)
            coords = point["coordinates"]
            if len(coords) >= 2:
                location = Coordinate(latitude=coords[1], longitude=coords[0])
            # No polygon for Point geometry

        elif geom_type == "Polygon":
            poly = cast(TopLevelPolygonGeometry, geometry)
            polygons = [self._extract_stored_polygon(poly["coordinates"])]
            location = self._calculate_polygon_centroid(poly)

        elif geom_type == "MultiPolygon":
            multi = cast(TopLevelMultiPolygonGeometry, geometry)
            polygons = [
                self._extract_stored_polygon(poly_coords) for poly_coords in multi["coordinates"]
            ]
            location = self._calculate_multipolygon_centroid(multi)

        return (location, geom_type, polygons)

    def _extract_stored_polygon(self, coordinates: list[list[list[float]]]) -> StoredPolygon:
        """Convert GeoJSON polygon coordinates to StoredPolygon.

        Args:
            coordinates: GeoJSON polygon coordinates [[outer_ring], [hole1], ...].

        Returns:
            StoredPolygon with outer_ring and optional inner_rings.
        """
        outer_ring = coordinates[0] if coordinates else []
        inner_rings = coordinates[1:] if len(coordinates) > 1 else None

        return StoredPolygon(
            outer_ring=outer_ring,
            inner_rings=inner_rings if inner_rings else None,
        )

    def _calculate_polygon_centroid(self, geometry: TopLevelPolygonGeometry) -> Coordinate | None:
        """Calculate the centroid of a top-level polygon."""
        coords = geometry["coordinates"]
        if not coords:
            return None

        all_points: list[tuple[float, float]] = []

        if len(coords) > 0:
            ring = coords[0]  # Outer ring
            for point in ring:
                if len(point) >= 2:
                    all_points.append((point[0], point[1]))

        if not all_points:
            return None

        avg_lon = sum(p[0] for p in all_points) / len(all_points)
        avg_lat = sum(p[1] for p in all_points) / len(all_points)

        return Coordinate(latitude=avg_lat, longitude=avg_lon)

    def _calculate_multipolygon_centroid(
        self, geometry: TopLevelMultiPolygonGeometry
    ) -> Coordinate | None:
        """Calculate the centroid of a multipolygon."""
        coords = geometry["coordinates"]
        if not coords:
            return None

        all_points: list[tuple[float, float]] = []

        for polygon in coords:
            if polygon and len(polygon) > 0:
                ring = polygon[0]  # Outer ring
                for point in ring:
                    if len(point) >= 2:
                        all_points.append((point[0], point[1]))

        if not all_points:
            return None

        avg_lon = sum(p[0] for p in all_points) / len(all_points)
        avg_lat = sum(p[1] for p in all_points) / len(all_points)

        return Coordinate(latitude=avg_lat, longitude=avg_lon)

    def _calculate_polygon_centroid_from_polygon(
        self, geometry: PolygonGeometry
    ) -> Coordinate | None:
        """Calculate the centroid of a nested polygon geometry."""
        coords = geometry["coordinates"]
        if not coords:
            return None

        all_points: list[tuple[float, float]] = []

        if len(coords) > 0:
            ring = coords[0]  # Outer ring
            for point in ring:
                if len(point) >= 2:
                    all_points.append((point[0], point[1]))

        if not all_points:
            return None

        avg_lon = sum(p[0] for p in all_points) / len(all_points)
        avg_lat = sum(p[1] for p in all_points) / len(all_points)

        return Coordinate(latitude=avg_lat, longitude=avg_lon)

    def _get_highest_alert_level(
        self,
        incidents: list[EmergencyIncident],
    ) -> str:
        """Get the highest alert level among incidents.

        Args:
            incidents: List of emergency incidents.

        Returns:
            The highest alert level string, or empty string if no incidents.
        """
        if not incidents:
            return ""

        highest_priority = 0
        highest_level = ""

        for incident in incidents:
            level = incident.alert_level
            priority = ALERT_LEVEL_PRIORITY.get(level, 0)
            if priority > highest_priority:
                highest_priority = priority
                highest_level = level

        return highest_level

    def _get_highest_official_warning_tier(
        self,
        incidents: list[EmergencyIncident],
    ) -> str:
        """Return highest tier explicitly issued by an upstream authority."""
        tier_priority = {
            "Emergency Warning": 3,
            "Watch and Act": 2,
            "Advice": 1,
        }
        highest_tier = ""
        highest_priority = 0
        for incident in incidents:
            tier = incident.official_warning_tier
            priority = tier_priority.get(tier or "", 0)
            if priority > highest_priority:
                highest_tier = tier or ""
                highest_priority = priority
        return highest_tier

    def _slugify_event_type(self, event_type: str) -> str:
        """Convert event type to slug format for event names.

        Args:
            event_type: Event type like "Bushfire", "Extreme Heat".

        Returns:
            Slugified string like "bushfire", "extreme_heat".
        """
        return event_type.lower().replace(" ", "_")

    def _position_fields(self, incident: EmergencyIncident) -> dict[str, str | float | None]:
        """Return the event fields that place an incident, unknown for a person.

        The Recorder keeps events after entity purge and entry removal. Each
        distance, direction or incident point narrows where a person was, and
        several together can locate them closely. So none is published, and
        no number stands in for an unknown one.
        """
        fields: dict[str, str | float | None] = {
            "distance_km": incident.distance_km,
            "direction": incident.direction,
            "bearing": incident.bearing,
            "latitude": incident.location.latitude,
            "longitude": incident.location.longitude,
        }
        if self._instance_type == INSTANCE_TYPE_PERSON:
            return dict.fromkeys(fields)
        return fields

    def _notice_time_fields(self, incident: EmergencyIncident) -> dict[str, str | None]:
        """Return the notice times, always none for a person (#479).

        An exact source time can identify a public warning, and Recorder keeps
        events after entity purge and entry removal. ``updated`` is already
        there, but a new field must not add another way to match the warning.
        """
        if self._instance_type == INSTANCE_TYPE_PERSON:
            return {"notice_effective": None, "notice_sent": None}
        return notice_time_attributes(incident)

    def _in_event_order(self, incidents: list[EmergencyIncident]) -> list[EmergencyIncident]:
        """Return incidents in the order their events fire.

        Snapshots are nearest first, which would rank them by a person's position.
        """
        if self._instance_type == INSTANCE_TYPE_PERSON:
            return sorted(incidents, key=lambda incident: incident.id)
        return incidents

    def _fire_new_incident_events(
        self,
        new_incidents: list[EmergencyIncident],
        seen_at: str,
    ) -> None:
        """Fire events for new incidents.

        Fires both a generic abc_emergency_new_incident event and a
        type-specific event (e.g., abc_emergency_new_bushfire) for each
        new incident detected.

        Args:
            new_incidents: List of newly detected incidents.
        """
        for incident in self._in_event_order(new_incidents):
            if self._instance_type == INSTANCE_TYPE_ZONE and not self.coverage_config_current:
                return
            event_data = {
                "config_entry_id": self._entry.entry_id,
                "instance_name": self._entry.title or "ABC Emergency",
                "instance_type": self._instance_type,
                "incident_id": incident.id,
                "headline": incident.headline,
                "event_type": incident.event_type,
                "event_icon": incident.event_icon,
                "alert_level": incident.alert_level,
                "alert_text": incident.alert_text,
                "hazard_severity": incident.hazard_severity,
                **self._position_fields(incident),
                "status": incident.status,
                "size": incident.size,
                "source": incident.source,
                "updated": incident.updated.isoformat() if incident.updated else None,
                **self._notice_time_fields(incident),
                "warning_url": incident.warning_url,
            }

            # Recorder filters both halves of a Person sighting by the same
            # anchor, even if a listener renames it during the first dispatch.
            if self._instance_type == INSTANCE_TYPE_PERSON and (
                anchor := activity_anchor_entity_id(self.hass, self._entry.entry_id)
            ):
                event_data["entity_id"] = anchor

            # Fire generic event
            self.hass.bus.async_fire(
                "abc_emergency_new_incident",
                event_data,
            )

            # The generic sighting was already sent, even if a listener made
            # its companion stale. Never replay the generic event on recovery.
            self._seen_incidents[incident.id] = seen_at
            if self._person_publication is not None:
                self._person_publication.delivered_new_incident = True
            self._check_person_dispatch()

            # Fire type-specific event
            if self._instance_type == INSTANCE_TYPE_ZONE and not self.coverage_config_current:
                return
            type_slug = self._slugify_event_type(incident.event_type)
            self.hass.bus.async_fire(
                f"abc_emergency_new_{type_slug}",
                event_data,
            )
            self._check_person_dispatch()

            _LOGGER.info("New emergency incident detected")

    def _fire_containment_events(
        self, data: CoordinatorData, zone_prior_conflicts: frozenset[str] | None = None
    ) -> None:
        """Fire events for containment state changes.

        Fires events when the monitored location enters, exits, or is inside
        an emergency polygon. Only fires for zone/person modes.

        This method tracks ACTUAL containment state, not just incident IDs.
        This enables detection of:
        - Polygon expansion: incident existed but wasn't containing, now is
        - Polygon contraction: incident was containing, still exists but isn't
        - Severity changes: alert level changed while still containing (Issue #92)

        Args:
            data: The processed coordinator data.
        """
        # Skip containment events for state mode (no monitored point)
        if self._instance_type == INSTANCE_TYPE_STATE:
            return

        containing = data.containing_incidents
        if (publication := self._person_publication) is not None and data.feed_incomplete:
            # A partial feed can retain display positives from before a
            # dispatch interruption. An already-issued exit must not become
            # a re-entry unless the new feed actually confirms containment.
            containing = [
                incident
                for incident in containing
                if incident.id in publication.observed_containing_ids
                or incident.id in self._previously_containing_incidents
            ]

        # Build map of current incidents for lookup. Containing incidents are
        # included even when their centroid is outside every radius (issue #127);
        # data.incidents (nearby) is left untouched so counts keep their meaning.
        current_incident_map = {inc.id: inc for inc in data.incidents}
        for inc in containing:
            current_incident_map[inc.id] = inc

        # Build set of currently containing incident IDs
        current_containing_ids = {inc.id for inc in containing}

        # Unknown person coordinates are not evidence that the person left a zone.
        # Preserve prior state and sensor/event semantics until coordinates return.
        if self._instance_type == INSTANCE_TYPE_PERSON and not data.location_available:
            return

        # The first clean snapshot after a conflict establishes a new baseline;
        # it cannot prove which earlier observation this ID continued.
        # For a Zone publication self.data is already the current result.
        previous = publication.previous if publication is not None else self.data
        prior_conflicts = zone_prior_conflicts
        if prior_conflicts is None:
            prior_conflicts = (
                previous.conflicting_source_ids if previous is not None else frozenset()
            )
        skip_transitions = data.conflicting_source_ids | prior_conflicts

        # Handle first containment check - populate state without firing events
        if self._first_containment_check:
            self._previous_containment_state = {
                inc.id: self._containment_state(inc, True, None) for inc in containing
            }
            self._previously_containing_incidents = {inc.id: inc for inc in containing}
            self._first_containment_check = False
            return

        # Get monitored coordinates
        monitored_lat = data.current_latitude
        monitored_lon = data.current_longitude

        delivered_containment: dict[str, EmergencyIncident] = {}
        delivered_exits: set[str] = set()

        def check_dispatch() -> None:
            try:
                self._check_person_dispatch()
            except _PersonSourceChanged:
                # Advance only the transitions that already reached the bus.
                # Unsent entries, exits, and tier changes must remain eligible
                # on the next verified poll.
                for incident_id, delivered in delivered_containment.items():
                    self._previous_containment_state[incident_id] = self._containment_state(
                        delivered, True, self._previous_containment_state.get(incident_id)
                    )
                    self._previously_containing_incidents[incident_id] = delivered
                for incident_id in delivered_exits:
                    self._announced_warnings.record_delivered_exit(incident_id)
                    self._previous_containment_state.pop(incident_id, None)
                    self._previously_containing_incidents.pop(incident_id, None)
                    self._severity_rollback_watermarks.pop(incident_id, None)
                    self._severity_identity_candidates.pop(incident_id, None)
                raise

        # Detect ENTERED polygons:
        # - New incident that contains the point, OR
        # - Existing incident that wasn't containing but now is (polygon expanded)
        for incident_id in sorted(current_containing_ids - skip_transitions):
            incident = current_incident_map.get(incident_id)
            if not incident:  # pragma: no cover - defensive guard for impossible state
                continue

            prev_state = self._previous_containment_state.get(incident_id)

            # Fire entered event if:
            # 1. Incident is new (no previous state), OR
            # 2. Incident existed but wasn't containing (polygon expanded to include point)
            if prev_state is None or not prev_state["was_containing"]:
                self._fire_entered_polygon_event(incident, data, monitored_lat, monitored_lon)
                delivered_containment[incident_id] = incident
                check_dispatch()

        # Incomplete coverage cannot prove exit. Preserve previous containment
        # entries while still processing positive entered/inside/escalation state.
        # Detect EXITED polygons:
        # - Incident was containing and is now gone, OR
        # - Incident was containing and still exists but no longer contains (polygon shrank)
        for incident_id, prev_state in (
            () if data.feed_incomplete else sorted(self._previous_containment_state.items())
        ):
            if not prev_state[
                "was_containing"
            ]:  # pragma: no cover - already skipped at state update
                continue

            # Check if still containing
            if incident_id in current_containing_ids or incident_id in skip_transitions:
                continue

            # Was containing, now not containing - fire exit event
            # Use current incident if still exists, otherwise cached incident
            incident = current_incident_map.get(
                incident_id
            ) or self._previously_containing_incidents.get(incident_id)
            if incident:
                self._fire_exited_polygon_event(incident, data, monitored_lat, monitored_lon)
                delivered_exits.add(incident_id)
                check_dispatch()

        # Fire inside events for all currently containing incidents
        for incident in self._in_event_order(containing):
            # A partial snapshot can carry a warning across many small GPS
            # moves. Keep that warning, but do not repeat an inside claim
            # beyond its own polygon. A missed reminder is not an exit.
            if self._instance_type == INSTANCE_TYPE_PERSON and data.feed_incomplete:
                if monitored_lat is None or monitored_lon is None:
                    continue
                matches, failed = self._recheck_boundary(monitored_lat, monitored_lon, incident)
                data.polygon_rejected |= failed
                if not matches:
                    continue
            self._fire_inside_polygon_event(incident, data, monitored_lat, monitored_lon)
            check_dispatch()

        # The native severity event is exclusively an AWS tier transition.
        skip_severity_ids: set[str] = set()
        recovered_severity_ids: set[str] = set()
        severity_watermarks = self._severity_rollback_watermarks.copy()
        severity_candidates = self._severity_identity_candidates.copy()
        for incident_id in sorted(current_containing_ids - skip_transitions):
            incident = current_incident_map.get(incident_id)
            if not incident:  # pragma: no cover - defensive guard for impossible state
                continue

            prev_state = self._previous_containment_state.get(incident_id)
            if prev_state is None or not prev_state["was_containing"]:
                # New containment or wasn't containing - no severity comparison
                continue

            previous_incident = self._previously_containing_incidents.get(incident_id)
            if previous_incident is not None:

                def issuer(incident_value: EmergencyIncident) -> str | None:
                    """Return a normalized known issuer, safely handling bad values."""
                    for value in (incident_value.source_name, incident_value.source):
                        if (
                            isinstance(value, str)
                            and value.strip()
                            and value.casefold() != "unknown"
                        ):
                            return value.strip().casefold()
                    return None

                previous_identity = (issuer(previous_incident), previous_incident.event_type)
                current_identity = (issuer(incident), incident.event_type)
                issuer_changed = (
                    previous_identity[0] is not None
                    and current_identity[0] is not None
                    and previous_identity[0] != current_identity[0]
                )
                event_type_changed = (
                    isinstance(previous_identity[1], str)
                    and isinstance(current_identity[1], str)
                    and previous_identity[1].casefold() != current_identity[1].casefold()
                )
                identity_changed = issuer_changed or event_type_changed
                previous_update = previous_incident.updated or prev_state.get("last_dated_update")
                if (
                    incident.updated is not None
                    and previous_update is not None
                    and incident.updated < previous_update
                ):
                    severity_watermarks[incident_id] = max(
                        severity_watermarks.get(incident_id, previous_update),
                        previous_update,
                    )
                    severity_candidates.pop(incident_id, None)
                    skip_severity_ids.add(incident_id)
                    continue
                poisoned_at = severity_watermarks.get(incident_id)
                if poisoned_at is not None:
                    if (
                        data.feed_incomplete
                        or incident.updated is None
                        or incident.updated <= poisoned_at
                        or identity_changed
                    ):
                        skip_severity_ids.add(incident_id)
                        continue
                    # A strictly newer timestamp ends rollback quarantine as a
                    # baseline, never as an event-worthy transition.
                    severity_watermarks.pop(incident_id, None)
                    recovered_severity_ids.add(incident_id)
                    skip_severity_ids.add(incident_id)
                    continue
                candidate = severity_candidates.get(incident_id)
                if candidate is not None:
                    if data.feed_incomplete:
                        skip_severity_ids.add(incident_id)
                        continue
                    if current_identity != candidate:
                        severity_candidates[incident_id] = current_identity
                        skip_severity_ids.add(incident_id)
                        continue
                    # Repeated source identity establishes a fresh baseline.
                    severity_candidates.pop(incident_id, None)
                    recovered_severity_ids.add(incident_id)
                    continue
                if identity_changed:
                    severity_candidates[incident_id] = current_identity
                    skip_severity_ids.add(incident_id)
                    continue

            # Check if alert level changed
            previous_tier = prev_state.get("official_warning_tier")
            current_tier = incident.official_warning_tier
            previous_priority = ALERT_LEVEL_PRIORITY.get(prev_state["alert_level"], 0)
            current_priority = ALERT_LEVEL_PRIORITY.get(incident.alert_level, 0)
            # An explicit official warning replacing an unclassified/minor
            # snapshot is positive evidence; don't infer a transition from
            # a known AWS tier that has merely gone untiered.
            newly_official = (
                previous_tier is None
                and current_tier is not None
                and not prev_state.get("tier_continuity_unknown", False)
                and previous_priority < ALERT_LEVEL_PRIORITY[AlertLevel.ADVICE]
            )
            known_tier_change = (
                previous_tier is not None
                and current_tier is not None
                and previous_tier != current_tier
                and previous_priority != current_priority
                and not prev_state.get("tier_continuity_unknown", False)
            )
            if newly_official or known_tier_change:
                self._fire_severity_changed_event(
                    incident=incident,
                    previous_alert_level=prev_state["alert_level"],
                    previous_alert_text=prev_state["alert_text"],
                    previous_official_warning_tier=previous_tier,
                    data=data,
                    monitored_lat=monitored_lat,
                    monitored_lon=monitored_lon,
                )
                delivered_containment[incident_id] = incident
                check_dispatch()

        self._severity_rollback_watermarks = severity_watermarks
        self._severity_identity_candidates = severity_candidates

        # Update tracking state for next cycle
        # Track state for ALL incidents we know about, marking whether they contain
        new_containment_state: dict[str, ContainmentState] = {}
        for incident in current_incident_map.values():
            is_containing = incident.id in current_containing_ids
            previous_state = self._previous_containment_state.get(incident.id)
            if incident.id in skip_severity_ids and incident.id not in recovered_severity_ids:
                if previous_state is not None:
                    new_containment_state[incident.id] = previous_state
                continue
            if (
                data.feed_incomplete
                and not is_containing
                and previous_state is not None
                and previous_state["was_containing"]
            ):
                new_containment_state[incident.id] = previous_state
                continue
            new_containment_state[incident.id] = self._containment_state(
                incident, is_containing, previous_state, incident.id in recovered_severity_ids
            )
            if incident.id in skip_transitions:
                new_containment_state[incident.id]["last_dated_update"] = incident.updated

        if data.feed_incomplete:
            for incident_id, previous_state in self._previous_containment_state.items():
                new_containment_state.setdefault(incident_id, previous_state)
        self._previous_containment_state = new_containment_state
        verified_exits = (
            set(self._previously_containing_incidents) - current_containing_ids
            if not data.feed_incomplete
            else set()
        )
        previous_incidents = dict(self._previously_containing_incidents)
        previous_incidents.update({inc.id: inc for inc in containing})
        self._previously_containing_incidents = (
            previous_incidents if data.feed_incomplete else {inc.id: inc for inc in containing}
        )
        if not data.feed_incomplete:
            for incident_id in verified_exits:
                self._severity_rollback_watermarks.pop(incident_id, None)
                self._severity_identity_candidates.pop(incident_id, None)

    @staticmethod
    def _containment_state(
        incident: EmergencyIncident,
        is_containing: bool,
        previous_state: ContainmentState | None,
        recovered_severity: bool = False,
    ) -> ContainmentState:
        return ContainmentState(
            was_containing=is_containing,
            # Only bridge an undated observation within a continuous stay.
            # An exit or newly established identity starts a new comparison.
            last_dated_update=incident.updated
            or (
                previous_state.get("last_dated_update")
                if is_containing
                and previous_state
                and previous_state["was_containing"]
                and not recovered_severity
                else None
            ),
            alert_level=incident.alert_level,
            alert_text=incident.alert_text,
            official_warning_tier=(
                incident.official_warning_tier
                if incident.official_warning_tier is not None or recovered_severity
                else previous_state.get("official_warning_tier")
                if previous_state is not None
                else None
            ),
            tier_continuity_unknown=(
                incident.official_warning_tier is None
                and previous_state is not None
                and (
                    previous_state.get("tier_continuity_unknown", False)
                    or previous_state.get("official_warning_tier") is not None
                )
            ),
        )

    def _build_containment_event_data(
        self,
        incident: EmergencyIncident,
        data: CoordinatorData,
        monitored_lat: float | None,
        monitored_lon: float | None,
    ) -> dict[str, str | float | None]:
        """Build event data for containment events.

        Args:
            incident: The incident that the point entered/exited/is inside.
            data: The coordinator data.
            monitored_lat: The monitored point latitude.
            monitored_lon: The monitored point longitude.

        Returns:
            Dictionary of event data.
        """
        # A person's position is never published: the Recorder keeps events
        # after the entry is removed and after purge_entities.
        if self._instance_type == INSTANCE_TYPE_PERSON:
            monitored_lat = monitored_lon = None
        event_data: dict[str, str | float | None] = {
            "config_entry_id": self._entry.entry_id,
            "instance_name": self._entry.title or "ABC Emergency",
            "location_name": self._entry.data.get(CONF_ZONE_NAME)
            or self._entry.data.get(CONF_PERSON_NAME)
            or self._entry.title,
            "instance_type": self._instance_type,
            "incident_id": incident.id,
            "headline": incident.headline,
            "event_type": incident.event_type,
            "event_icon": incident.event_icon,
            "alert_level": incident.alert_level,
            "alert_text": incident.alert_text,
            "hazard_severity": incident.hazard_severity,
            "official_warning_tier": incident.official_warning_tier,
            "monitored_latitude": monitored_lat,
            "monitored_longitude": monitored_lon,
            "status": incident.status,
            "source": incident.source,
            "updated": incident.updated.isoformat() if incident.updated else None,
            **self._notice_time_fields(incident),
            "warning_url": incident.warning_url,
        }
        # Containment events have no distance, direction or bearing to publish
        place = self._position_fields(incident)
        event_data["latitude"] = place["latitude"]
        event_data["longitude"] = place["longitude"]
        # Activity filters stored events on "entity_id"
        if anchor := activity_anchor_entity_id(self.hass, self._entry.entry_id):
            event_data["entity_id"] = anchor
        return event_data

    def _fire_entered_polygon_event(
        self,
        incident: EmergencyIncident,
        data: CoordinatorData,
        monitored_lat: float | None,
        monitored_lon: float | None,
    ) -> None:
        """Fire event when monitored point enters a polygon.

        Args:
            incident: The incident polygon that was entered.
            data: The coordinator data.
            monitored_lat: The monitored point latitude.
            monitored_lon: The monitored point longitude.
        """
        event_data = self._build_containment_event_data(
            incident, data, monitored_lat, monitored_lon
        )
        self.hass.bus.async_fire("abc_emergency_entered_polygon", event_data)
        _LOGGER.info("Monitored location entered an emergency polygon")

    def _fire_exited_polygon_event(
        self,
        incident: EmergencyIncident,
        data: CoordinatorData,
        monitored_lat: float | None,
        monitored_lon: float | None,
    ) -> None:
        """Fire event when monitored point exits a polygon.

        Args:
            incident: The incident polygon that was exited.
            data: The coordinator data.
            monitored_lat: The monitored point latitude.
            monitored_lon: The monitored point longitude.
        """
        event_data = self._build_containment_event_data(
            incident, data, monitored_lat, monitored_lon
        )
        self.hass.bus.async_fire("abc_emergency_exited_polygon", event_data)
        _LOGGER.info("Monitored location exited an emergency polygon")

    def _fire_inside_polygon_event(
        self,
        incident: EmergencyIncident,
        data: CoordinatorData,
        monitored_lat: float | None,
        monitored_lon: float | None,
    ) -> None:
        """Fire event while monitored point is inside a polygon.

        Args:
            incident: The incident polygon containing the point.
            data: The coordinator data.
            monitored_lat: The monitored point latitude.
            monitored_lon: The monitored point longitude.
        """
        event_data = self._build_containment_event_data(
            incident, data, monitored_lat, monitored_lon
        )
        self.hass.bus.async_fire("abc_emergency_inside_polygon", event_data)

    def _fire_severity_changed_event(
        self,
        incident: EmergencyIncident,
        previous_alert_level: str,
        previous_alert_text: str,
        previous_official_warning_tier: str | None,
        data: CoordinatorData,
        monitored_lat: float | None,
        monitored_lon: float | None,
    ) -> None:
        """Fire event for a proven official warning tier transition.

        The event is directional and consumed by notification automations and
        Logbook. It must only carry explicit, ranked official warning tiers.

        Args:
            incident: The incident whose severity changed.
            previous_alert_level: Previous ranked warning compatibility level.
            previous_alert_text: The previous human-readable alert text.
            data: The coordinator data.
            monitored_lat: The monitored point latitude.
            monitored_lon: The monitored point longitude.
        """
        # Determine if this is an escalation or de-escalation
        previous_priority = ALERT_LEVEL_PRIORITY.get(previous_alert_level, 0)
        current_priority = ALERT_LEVEL_PRIORITY.get(incident.alert_level, 0)
        escalated = current_priority > previous_priority

        # Build event data with severity change specific fields
        event_data = self._build_containment_event_data(
            incident, data, monitored_lat, monitored_lon
        )
        event_data.update(
            {
                "previous_alert_level": previous_alert_level,
                "previous_alert_text": previous_alert_text,
                "new_alert_level": incident.alert_level,
                "new_alert_text": incident.alert_text,
                "escalated": escalated,
                "previous_official_warning_tier": previous_official_warning_tier,
                "new_official_warning_tier": incident.official_warning_tier,
            }
        )

        # Callers only reach this method for an official-tier transition with
        # distinct, ranked compatibility priorities.
        self.hass.bus.async_fire("abc_emergency_containment_severity_changed", event_data)

        direction = "escalated" if escalated else "de-escalated"
        _LOGGER.info("Emergency warning severity %s", direction)
