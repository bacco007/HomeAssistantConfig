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
from copy import deepcopy
from dataclasses import dataclass, replace
from datetime import UTC, datetime, timedelta
from typing import TYPE_CHECKING, Literal, NamedTuple, TypedDict, cast

from homeassistant.components.binary_sensor import BinarySensorEntity
from homeassistant.const import ATTR_LATITUDE, ATTR_LONGITUDE, STATE_UNAVAILABLE, STATE_UNKNOWN
from homeassistant.core import CALLBACK_TYPE, CoreState, HomeAssistant, callback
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
from .helpers import (
    bearing_to_direction,
    calculate_distance,
    get_bearing,
    get_states_for_radius,
    sanitize_plain_text,
    sanitize_web_url,
)
from .helpers_geo import point_in_incident, prepare_incident_geometry
from .models import Coordinate, CoordinatorData, EmergencyIncident
from .notification import AnnouncedWarnings, select_notification_incident
from .warning_levels import (
    abc_local_radio_url,
    highest_hazard_severity,
    official_warning_url,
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


# The documented source IDs are ``AUREMER-`` and 32 hex digits. This grammar is wider
# than that but ASCII only: letters, digits and ``-._~``, 1 to 128 characters. It is
# a safety limit for diagnostics, not a claim about what the source may send. An ID
# outside it only withholds a count; the warning itself is handled as before.
_SAFE_SOURCE_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9._~-]{0,127}")


def _has_ambiguous_ids(response: Mapping[str, object]) -> bool:
    """Return whether the raw lists repeat an ID or hold one outside the safe grammar.

    Run on both raw lists before any state filter, so a copy that the filter drops is
    still seen. The filter keeps the last state row of a feature ID, so a repeated or
    unreadable feature row makes the filtered list depend on row order. A feature
    state must be one of the known state codes, and a nested ID must equal the row ID.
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
    seen: set[str] = set()
    for emergency in emergencies:
        emergency_id = emergency.get("id") if isinstance(emergency, dict) else None
        if not isinstance(emergency_id, str) or _SAFE_SOURCE_ID.fullmatch(emergency_id) is None:
            return True
        if emergency_id in seen:
            return True
        seen.add(emergency_id)
    seen_features: set[str] = set()
    for feature in features:
        properties = feature.get("properties") if isinstance(feature, dict) else None
        feature_id = feature.get("id") if isinstance(feature, dict) else None
        state = properties.get("state") if isinstance(properties, dict) else None
        if (
            not isinstance(properties, dict)
            or not isinstance(feature_id, str)
            or _SAFE_SOURCE_ID.fullmatch(feature_id) is None
            # The same fold that the state filter applies; an unknown code is unplaced
            or not isinstance(state, str)
            or state.lower() not in STATES
            # A nested ID, when present, must be the same literal as the row ID
            or ("id" in properties and properties["id"] != feature_id)
            or feature_id in seen_features
        ):
            return True
        seen_features.add(feature_id)
    return False


async def _async_fetch_state(
    hass: HomeAssistant, client: ABCEmergencyClient, state: str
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
    try:
        # Unlike awaiting the task, wait() does not forward our cancellation
        await asyncio.wait([request.task])
        response: EmergencySearchResponse = request.task.result()
    finally:
        request.waiters -= 1
        if not request.waiters and not request.task.done():
            del requests[key]
            request.task.cancel()
    # The last caller can take the original; the others need their own copy
    return _copy_response(response) if request.waiters else response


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
        super().__init__(hass, version, key)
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
        await super().async_save(data)
        if deferred:
            return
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
        # Live map marker entity IDs that sensors reference (#255)
        self.marker_ids = MarkerEntityIds(hass)
        self._instance_type = instance_type
        self._state = state
        self._latitude = latitude
        self._longitude = longitude
        self._person_entity_id = person_entity_id

        # Radii configuration (for zone/person modes)
        self._radii: dict[str, int] = self._load_radii()
        self._last_feed_incomplete: bool = False
        self._announced_warnings = AnnouncedWarnings()
        self._prepared_geometry_by_id: dict[str, tuple[list[StoredPolygon], list[object]]] = {}
        self._geometry_work_generation = 0
        self._geometry_cache_valid = True
        self._geometry_generation_lock = threading.Lock()
        self._refresh_lock = asyncio.Lock()
        self._logged_failure_signature: tuple[tuple[str, int | None], ...] = ()
        self._single_mode_error_key: tuple[str, int | None] | None = None
        # Core 2024.12 lets refreshes overlap: see _async_refresh (#260).
        # Held around the whole refresh, outside _refresh_lock.
        self._publish_lock = asyncio.Lock()

        # Incident tracking for event firing
        # Maps incident ID to ISO timestamp of when it was last seen
        self._seen_incidents: dict[str, str] = {}
        self._persisted_seen_incidents: dict[str, str] = {}
        self._has_persisted_seen_incidents: bool = False
        self._history_removed: bool = False
        self._first_refresh: bool = True

        # Last time an ABC response was fetched and processed successfully (UTC).
        # Not advanced by failed requests, parse failures, or skipped GPS polls.
        self._last_successful_feed_check: datetime | None = None
        # Last snapshot that listed warnings, for diagnostics only (#253)
        self.seen_snapshot: CoordinatorData | None = None

        # Containment tracking for enter/exit events
        # Maps incident ID to its previous containment state (was_containing, alert_level)
        # This tracks actual containment state, not just ID presence, to detect:
        # - Polygon expansion (incident exists but wasn't containing -> now containing)
        # - Polygon contraction (incident was containing -> still exists but not containing)
        # - Severity changes (alert level changed while containing)
        self._previous_containment_state: dict[str, ContainmentState] = {}
        # Cache of incident objects from previous cycle for exit event data
        self._previously_containing_incidents: dict[str, EmergencyIncident] = {}
        self._first_containment_check: bool = True

        # Storage for persisting seen incident IDs with timestamps
        self._store = _HistoryStore(
            hass,
            STORAGE_VERSION,
            f"{STORAGE_KEY_PREFIX}_{entry.entry_id}",
        )
        # Serializes writes with retirement, so no write outlives removal
        self._history_lock = asyncio.Lock()

    def async_invalidate_geometry_cache(self) -> None:
        """Invalidate geometry after config-entry unload or replacement."""
        with self._geometry_generation_lock:
            self._geometry_work_generation += 1
            self._geometry_cache_valid = False
        self._prepared_geometry_by_id.clear()

    def _is_current_entry(self) -> bool:
        """Return whether this coordinator still belongs to the loaded entry."""
        with self._geometry_generation_lock:
            return self._geometry_cache_valid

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
    def _feature_alert_metadata(
        features: list[Feature],
    ) -> dict[str, _FeatureMetadata]:
        """Map feature fields to source incidents by matching feature ID.

        Joins the AWS tier evidence used for warning resolution together with
        the optional affected-area description, plain-text summary, and
        attributed source agency fields the feature array carries but the
        emergency card does not (issue #141), plus the affected ABC local
        radio region, if the feed provides one (issue #147). A feature with
        no matching ID contributes nothing; a feature missing one of these
        optional fields leaves that slot None for the caller to handle
        without error.
        """
        metadata: dict[str, _FeatureMetadata] = {}
        for feature in features:
            properties = feature.get("properties", {})
            feature_id = feature.get("id") or properties.get("id")
            if feature_id:
                nested = properties.get("alertLevelInfoPrepared")
                metadata[feature_id] = _FeatureMetadata(
                    alert_level=properties.get("alertLevel"),
                    alert_type=properties.get("alertType"),
                    alert_info=nested,
                    area_description=properties.get("areaDesc"),
                    summary=properties.get("textSummary"),
                    source_name=properties.get("orgName"),
                    source_url=properties.get("orgWeb"),
                    affected_abc_region=properties.get("affectedAbcRegion"),
                )
        return metadata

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

        # An unidentified card cannot be assigned to a state or safely ignored.
        if any(not emergency.get("id") for emergency in emergencies):
            self._last_feed_incomplete = True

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
            emergency_id = emergency.get("id", "")
            if not emergency_id:
                self._last_feed_incomplete = True
                continue
            emergency_state = feature_state_map.get(emergency_id, "")
            if not emergency_state:
                # A card with no matching feature cannot be safely excluded.
                self._last_feed_incomplete = True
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
        data = await self._store.async_load()
        if data is None:
            return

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
                _LOGGER.debug(
                    "Removing incident %s with invalid timestamp: %s",
                    incident_id,
                    timestamp_str,
                )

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
            if self._seen_incidents == self._persisted_seen_incidents and (
                self._has_persisted_seen_incidents or self._first_refresh
            ):
                return
            snapshot = dict(self._seen_incidents)
            try:
                await self._store.async_save({"seen_incidents": snapshot})
            except WriteError as err:
                _LOGGER.warning("Incident history not saved, will retry: %s", err)
                return
            self._persisted_seen_incidents = snapshot
            self._has_persisted_seen_incidents = True

    async def async_retire_history(self) -> None:
        """Stop history writes and events, and wait for a write in progress."""
        self._history_removed = True
        async with self._history_lock:
            pass

    async def async_remove_storage(self) -> None:
        """Remove storage file when config entry is removed."""
        await self.async_retire_history()
        await self._store.async_remove()

    @staticmethod
    async def async_remove_entry_storage(hass: HomeAssistant, entry_id: str) -> None:
        """Remove the incident history store for a permanently removed entry.

        Args:
            hass: Home Assistant instance.
            entry_id: Config entry id whose history store is removed.
        """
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
        await store.async_remove()

    @callback
    def async_update_listeners(self) -> None:
        """Notify the marker manager first and binary sensors last.

        New markers must exist before entities publish references to them
        (#255). Automations trigger on a binary sensor and then read the sensor
        entities, for example ``notification_incident`` (#245). Platforms set up
        concurrently, so registration order does not guarantee either.
        """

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
        super().async_update_listeners()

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
        async with self._publish_lock:
            was_successful = self.last_update_success
            try:
                await super()._async_refresh(
                    log_failures=log_failures,
                    raise_on_auth_failed=raise_on_auth_failed,
                    scheduled=scheduled,
                    raise_on_entry_error=raise_on_entry_error,
                )
            except asyncio.CancelledError:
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
                # Only a failed refresh publishes unavailable. Core 2024.12 keeps
                # the state on a cancel, so its number must stay too (#286).
                if not self.last_update_success:
                    self._announced_warnings.interrupt()
            self._remember_seen_warnings()

    def _remember_seen_warnings(self) -> None:
        """Keep listed warnings until a later check without a gap lists none."""
        data = self.data
        if not self.last_update_success or data is None or not data.location_available:
            return
        if data.total_count or data.containing_incidents:
            self.seen_snapshot = data
        elif not data.feed_incomplete:
            self.seen_snapshot = None

    async def _async_update_data(self) -> CoordinatorData:
        """Serialize each fetch and processing transaction for HA refreshes."""
        async with self._refresh_lock:
            if not self._is_current_entry():
                return CoordinatorData(
                    incidents=[],
                    instance_type=self._instance_type,
                    location_available=False,
                    current_latitude=self._latitude,
                    current_longitude=self._longitude,
                )
            # Marked last, so only a snapshot that is returned is remembered.
            return self._announced_warnings.mark(await self._async_update_data_serialized())

    async def _async_update_data_serialized(self) -> CoordinatorData:
        """Fetch and process data while holding the refresh lock.

        Returns:
            Processed coordinator data with all emergency information.

        Raises:
            UpdateFailed: If fetching or processing data fails.
        """
        if self._instance_type == INSTANCE_TYPE_STATE:
            data = await self._update_state_mode()
        elif self._instance_type == INSTANCE_TYPE_ZONE:
            data = await self._update_zone_mode()
        elif self._instance_type == INSTANCE_TYPE_PERSON:
            data = await self._update_person_mode()
        else:
            raise UpdateFailed("Unknown instance type")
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
        if data.feed_incomplete and preserve_snapshot:
            data = self._preserve_incomplete_snapshot(self.data, data)
            data = self._preserve_previous_aggregates(self.data, data)
        if data.feed_incomplete:
            self._last_feed_incomplete = True
            data = replace(data, alert_unclassified=True)

        # Ignore a refresh that completes after the entry was unloaded or removed.
        if not self._is_current_entry() or self._history_removed:
            return data

        # Detect new incidents and fire events
        await self._handle_new_incident_detection(data)

        # Unload or a newer location poll can supersede this result while the
        # seen-incident store is saving. Never publish stale containment state.
        if not self._is_current_entry():
            return data
        with self._geometry_generation_lock:
            result_is_current = (
                self._geometry_cache_valid
                and data.geometry_generation == self._geometry_work_generation
            )
        if not result_is_current:
            return data

        # Partial feeds can confirm positive containment and escalation events,
        # but cannot establish an exit from coverage that may be missing.
        self._fire_containment_events(data)

        return data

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

    @staticmethod
    def _preserve_incomplete_snapshot(
        previous: CoordinatorData, current: CoordinatorData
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
        current_containing_by_id = {incident.id: incident for incident in containing}
        for previous_incident in previous.containing_incidents:
            current_incident = observed_by_id.get(previous_incident.id)
            if current_incident is None:
                continue
            previous_priority = ALERT_LEVEL_PRIORITY.get(previous_incident.alert_level, 0)
            current_priority = ALERT_LEVEL_PRIORITY.get(current_incident.alert_level, 0)
            if current_priority == previous_priority:
                continue
            retained = (
                current_incident if current_priority > previous_priority else previous_incident
            )
            current_containing_by_id[previous_incident.id] = retained
            containing = [
                retained if incident.id == previous_incident.id else incident
                for incident in containing
            ]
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
        return replace(
            current,
            incidents=incidents,
            total_count=max(current.total_count, previous.total_count),
            containing_incidents=containing,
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
            self._cleanup_old_incidents()
            await self._save_seen_incidents()
            return

        # Get current incident IDs
        current_ids = {incident.id for incident in data.incidents}

        # Detect new incidents (skip first refresh to avoid spam on startup)
        if not self._first_refresh:
            new_ids = current_ids - self._seen_incident_ids
            if new_ids:
                new_incidents = [i for i in data.incidents if i.id in new_ids]
                await self._fire_new_incident_events(new_incidents)

        # Merge current IDs into history: refresh last-seen timestamps for
        # current incidents and keep absent ones until retention expires.
        now = datetime.now(UTC).isoformat()
        self._seen_incidents.update(dict.fromkeys(current_ids, now))
        self._cleanup_old_incidents()
        self._first_refresh = False
        await self._save_seen_incidents()

    async def _update_state_mode(self) -> CoordinatorData:
        """Fetch data for state mode (all incidents in a state)."""
        if not self._state:
            raise UpdateFailed("No state configured")

        try:
            _LOGGER.debug("Fetching emergency data for configured state")
            response = await _async_fetch_state(self.hass, self._client, self._state)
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
        filtered_emergencies = self._filter_emergencies_by_state(
            response["emergencies"], response.get("features", []), self._state
        )
        data = self._process_state_emergencies(filtered_emergencies, response.get("features", []))
        data = replace(
            data,
            feed_incomplete=data.feed_incomplete or self._last_feed_incomplete,
            ambiguous_ids=_has_ambiguous_ids(response),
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
    ) -> tuple[list[Emergency], list[Feature], bool]:
        """Fetch states concurrently with a shared cap and finite time budget.

        Results merge in request order, not completion order. A failed state is
        logged and skipped while other states still succeed, so
        successful incidents are kept (issue #122 review). UpdateFailed is raised
        only when every requested state fails.

        Raises:
            UpdateFailed: If every requested state fetch fails.
        """
        self._last_feed_incomplete = False
        filtered_all: list[Emergency] = []
        features_all: list[Feature] = []
        seen_ids: set[str] = set()
        failures: list[tuple[str, Exception]] = []

        async def fetch(
            state: str,
        ) -> tuple[str, EmergencySearchResponse | None, Exception | None]:
            try:
                response = await _async_fetch_state(self.hass, self._client, state)
                return state, response, None
            except (ABCEmergencyConnectionError, ABCEmergencyAPIError, TimeoutError) as err:
                return state, None, err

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
        for state, response, err in results:
            if err is not None:
                failures.append((state, err))
                continue
            assert response is not None
            # Filter to incidents tagged with this state (Issue #117)
            features = response.get("features", [])
            features_all.extend(features)
            emergencies = response["emergencies"]
            for emergency in self._filter_emergencies_by_state(emergencies, features, state):
                emergency_id = emergency.get("id", "")
                if emergency_id and emergency_id in seen_ids:
                    continue
                seen_ids.add(emergency_id)
                filtered_all.append(emergency)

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
        return filtered_all, features_all, not failures and len(results) == len(states)

    async def _update_zone_mode(self) -> CoordinatorData:
        """Fetch data for zone mode (incidents near a fixed location)."""
        if self._latitude is None or self._longitude is None:
            raise UpdateFailed("No location configured")

        # Fetch every state whose box meets the largest configured radius (Issue #122)
        states = get_states_for_radius(self._latitude, self._longitude, max(self._radii.values()))
        if not states:
            raise UpdateFailed("Could not determine state from coordinates")

        _LOGGER.debug("Fetching emergency data for configured zone")
        filtered_emergencies, features, feed_complete = await self._fetch_states_filtered(states)

        data = await self._async_process_location_emergencies(
            filtered_emergencies,
            self._latitude,
            self._longitude,
            INSTANCE_TYPE_ZONE,
            features,
        )
        data = replace(data, feed_incomplete=data.feed_incomplete or not feed_complete)
        if feed_complete and not data.feed_incomplete:
            self._last_successful_feed_check = datetime.now(UTC)
        return data

    async def _update_person_mode(self) -> CoordinatorData:
        """Fetch data for person mode (incidents near a person's location)."""
        if not self._person_entity_id:
            raise UpdateFailed("No person entity configured")

        # Get person's current location
        person_state = self.hass.states.get(self._person_entity_id)
        if person_state is None:
            raise PersonEntityNotFoundError("Configured person entity was not found")

        latitude: object = person_state.attributes.get(ATTR_LATITUDE)
        longitude: object = person_state.attributes.get(ATTR_LONGITUDE)

        # A person state can retain coordinates even when its location is unknown.
        # Bounded comparisons also reject NaN and infinities before geometry work.
        if (
            person_state.state in (STATE_UNKNOWN, STATE_UNAVAILABLE)
            or not isinstance(latitude, (int, float))
            or isinstance(latitude, bool)
            or not -90 <= latitude <= 90
            or not isinstance(longitude, (int, float))
            or isinstance(longitude, bool)
            or not -180 <= longitude <= 180
        ):
            # Unknown location cannot prove that any previously known alert cleared.
            # Keep last known snapshot; entity availability communicates stale data.
            _LOGGER.debug("Configured person has no valid location data")
            if self.data is not None:
                return replace(
                    self.data,
                    instance_type=INSTANCE_TYPE_PERSON,
                    location_available=False,
                    feed_incomplete=True,
                    # Never carry a stale winner for an unknown location.
                    notification_incident=None,
                    # This refresh fetched nothing: it confirms no feed (#124).
                )
            return CoordinatorData(
                instance_type=INSTANCE_TYPE_PERSON,
                location_available=False,
                feed_incomplete=True,
            )

        # Fetch every state whose box meets the largest configured radius (Issue #122)
        states = get_states_for_radius(latitude, longitude, max(self._radii.values()))
        if not states:
            # Coordinates are known but outside supported coverage, so absence
            # of Australian feeds cannot establish global incident absence.
            _LOGGER.debug("Configured person is outside the supported area")
            return CoordinatorData(
                incidents=[],
                total_count=0,
                nearby_count=0,
                instance_type=INSTANCE_TYPE_PERSON,
                location_available=True,
                feed_incomplete=True,
                alert_unclassified=True,
                current_latitude=latitude,
                current_longitude=longitude,
            )

        _LOGGER.debug("Fetching emergency data for configured person")
        filtered_emergencies, features, feed_complete = await self._fetch_states_filtered(states)

        data = await self._async_process_location_emergencies(
            filtered_emergencies,
            latitude,
            longitude,
            INSTANCE_TYPE_PERSON,
            features,
        )
        data = replace(data, feed_incomplete=data.feed_incomplete or not feed_complete)
        if not feed_complete:
            data = replace(
                data,
                alert_unclassified=True,
                feed_incomplete=True,
            )
        if feed_complete and not data.feed_incomplete:
            self._last_successful_feed_check = datetime.now(UTC)
        data = replace(data, last_successful_feed_check=self._last_successful_feed_check)
        return data

    def _process_state_emergencies(
        self,
        emergencies: list[Emergency],
        features: list[Feature] | None = None,
    ) -> CoordinatorData:
        """Process emergencies for state mode (no distance filtering).

        Args:
            emergencies: List of emergency objects from the API.

        Returns:
            Processed coordinator data.
        """
        incidents: list[EmergencyIncident] = []
        feature_metadata = self._feature_alert_metadata(features or [])

        for emergency in emergencies:
            matched = feature_metadata.get(emergency.get("id", ""), _EMPTY_FEATURE_METADATA)
            incident = self._create_incident(
                emergency,
                latitude=None,
                longitude=None,
                feature_alert_level=matched.alert_level,
                feature_alert_type=matched.alert_type,
                feature_alert_info=matched.alert_info,
                feature_area_description=matched.area_description,
                feature_summary=matched.summary,
                feature_source_name=matched.source_name,
                feature_source_url=matched.source_url,
                feature_affected_abc_region=matched.affected_abc_region,
            )
            if incident:
                incidents.append(incident)
            else:
                self._last_feed_incomplete = True

        # Keep legacy bucket but publish the explicit official tier separately.
        highest_alert_level = self._get_highest_alert_level(incidents)
        highest_official_warning_tier = self._get_highest_official_warning_tier(incidents)
        highest_severity = highest_hazard_severity([i.hazard_severity for i in incidents])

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
        emergencies: list[Emergency],
        latitude: float,
        longitude: float,
        instance_type: Literal["zone", "person"],
        features: list[Feature] | None = None,
    ) -> CoordinatorData:
        """Prepare polygon geometry in bounded worker batches before loop work."""
        with self._geometry_generation_lock:
            self._geometry_work_generation += 1
            generation = self._geometry_work_generation
            geometry_cache_valid = self._geometry_cache_valid
        if not geometry_cache_valid:
            incidents = self._create_location_incidents(emergencies, latitude, longitude, features)
            return self._process_location_emergencies_from_incidents(
                incidents, latitude, longitude, instance_type
            )
        incidents = self._create_location_incidents(emergencies, latitude, longitude, features)
        active_polygons = {
            incident.id: incident.polygons
            for incident in incidents
            if incident.has_polygon and incident.polygons
        }
        self._prepared_geometry_by_id = {
            incident_id: value
            for incident_id, value in self._prepared_geometry_by_id.items()
            if incident_id in active_polygons and value[0] == active_polygons[incident_id]
        }
        work: list[EmergencyIncident] = []
        for incident in incidents:
            if not incident.has_polygon or not incident.polygons:
                continue
            cached = self._prepared_geometry_by_id.get(incident.id)
            if cached is not None and cached[0] == incident.polygons:
                incident._prepared_polygons = cached[1]
                incident._prepared_polygon_source = cached[0]
            else:
                work.append(incident)
        for offset in range(0, len(work), 8):
            batch = work[offset : offset + 8]
            await self.hass.async_add_executor_job(_prepare_geometry_batch, batch)
            await asyncio.sleep(0)
        with self._geometry_generation_lock:
            entry_is_valid = self._geometry_cache_valid
        if not entry_is_valid:
            self._prepared_geometry_by_id.clear()
            return CoordinatorData(
                incidents=[],
                instance_type=instance_type,
                location_available=False,
                current_latitude=latitude,
                current_longitude=longitude,
            )
        result = self._process_location_emergencies_from_incidents(
            incidents, latitude, longitude, instance_type
        )
        result.geometry_generation = generation
        for incident in incidents:
            if incident.has_polygon and incident.polygons:
                geometry_snapshot = incident._prepared_polygon_source
                prepared = incident._prepared_polygons
                if geometry_snapshot is not None and prepared is not None:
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
            self._create_location_incidents(emergencies, latitude, longitude, features),
            latitude,
            longitude,
            instance_type,
        )

    def _create_location_incidents(
        self,
        emergencies: list[Emergency],
        latitude: float,
        longitude: float,
        features: list[Feature] | None,
    ) -> list[EmergencyIncident]:
        """Create parsed incidents and preserve incomplete-feed tracking."""
        incidents: list[EmergencyIncident] = []
        feature_metadata = self._feature_alert_metadata(features or [])
        for emergency in emergencies:
            matched = feature_metadata.get(emergency.get("id", ""), _EMPTY_FEATURE_METADATA)
            incident = self._create_incident(
                emergency,
                latitude=latitude,
                longitude=longitude,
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
                incidents.append(incident)
            else:
                self._last_feed_incomplete = True
        return incidents

    def _process_location_emergencies_from_incidents(
        self,
        all_incidents: list[EmergencyIncident],
        latitude: float,
        longitude: float,
        instance_type: Literal["zone", "person"],
    ) -> CoordinatorData:
        """Compute containment and publish the location snapshot on the loop."""
        # CRITICAL: Check containment for ALL incidents BEFORE radius filtering
        # This is required because a polygon's centroid may be far away but the
        # polygon itself may still contain the monitored point (issue #73)
        containing_incidents: list[EmergencyIncident] = []
        for incident in all_incidents:
            if incident.has_polygon:
                # Use cached prepared geometries for efficient containment check
                contains = point_in_incident(latitude, longitude, incident)
                # Use object.__setattr__ to modify frozen-like dataclass field
                object.__setattr__(incident, "contains_point", contains)
                if contains:
                    containing_incidents.append(incident)
            else:
                # Point geometry cannot contain the monitored point
                object.__setattr__(incident, "contains_point", False)

        # Calculate containment summary fields
        containment_data = self._calculate_containment_summary(containing_incidents)

        # Sort by distance (nearest first)
        all_incidents.sort(
            key=lambda i: i.distance_km if i.distance_km is not None else float("inf")
        )

        # Calculate nearby incidents based on per-type radii
        nearby_incidents = [
            i
            for i in all_incidents
            if i.distance_km is not None
            and i.distance_km <= self._get_radius_for_incident(i.event_type)
        ]

        # Find nearest incident
        nearest_incident: EmergencyIncident | None = None
        nearest_distance: float | None = None
        if all_incidents:
            nearest_incident = all_incidents[0]
            nearest_distance = nearest_incident.distance_km

        # One notification incident per update across containment OR proximity.
        notification_incident = select_notification_incident(containing_incidents, nearby_incidents)

        # Determine compatibility alert level and explicit official AWS tier.
        highest_alert_level = self._get_highest_alert_level(nearby_incidents)
        highest_official_warning_tier = self._get_highest_official_warning_tier(nearby_incidents)
        highest_severity = highest_hazard_severity([i.hazard_severity for i in nearby_incidents])

        # Count incidents by type (for nearby incidents)
        incidents_by_type: dict[str, int] = {}
        for incident in nearby_incidents:
            event_type = incident.event_type
            incidents_by_type[event_type] = incidents_by_type.get(event_type, 0) + 1

        return CoordinatorData(
            incidents=nearby_incidents,  # Only include incidents within configured radii
            total_count=len(all_incidents),  # Total in the state for reference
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
            alert_unclassified=any(
                not incident.alert_level
                for incident in [*nearby_incidents, *containment_data["containing_incidents"]]
            ),
            containing_incidents=containment_data["containing_incidents"],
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
        if updated is None:
            freshness, age_seconds = "unknown", None
        else:
            freshness, age_seconds = warning_freshness(updated)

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

        return EmergencyIncident(
            id=emergency["id"],
            headline=emergency["headline"],
            alert_level=warning_levels.alert_level,
            alert_text=warning_levels.alert_text,
            hazard_severity=warning_levels.hazard_severity,
            official_warning_tier=warning_levels.official_warning_tier,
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
            area_description=sanitize_plain_text(feature_area_description),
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

    def _in_event_order(self, incidents: list[EmergencyIncident]) -> list[EmergencyIncident]:
        """Return incidents in the order their events fire.

        Snapshots are nearest first, which would rank them by a person's position.
        """
        if self._instance_type == INSTANCE_TYPE_PERSON:
            return sorted(incidents, key=lambda incident: incident.id)
        return incidents

    async def _fire_new_incident_events(
        self,
        new_incidents: list[EmergencyIncident],
    ) -> None:
        """Fire events for new incidents.

        Fires both a generic abc_emergency_new_incident event and a
        type-specific event (e.g., abc_emergency_new_bushfire) for each
        new incident detected.

        Args:
            new_incidents: List of newly detected incidents.
        """
        for incident in self._in_event_order(new_incidents):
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
                "warning_url": incident.warning_url,
            }

            # Fire generic event
            self.hass.bus.async_fire(
                "abc_emergency_new_incident",
                event_data,
            )

            # Fire type-specific event
            type_slug = self._slugify_event_type(incident.event_type)
            self.hass.bus.async_fire(
                f"abc_emergency_new_{type_slug}",
                event_data,
            )

            _LOGGER.info("New emergency incident detected")

    def _fire_containment_events(self, data: CoordinatorData) -> None:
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

        # Build map of current incidents for lookup. Containing incidents are
        # included even when their centroid is outside every radius (issue #127);
        # data.incidents (nearby) is left untouched so counts keep their meaning.
        current_incident_map = {inc.id: inc for inc in data.incidents}
        for inc in data.containing_incidents:
            current_incident_map[inc.id] = inc

        # Build set of currently containing incident IDs
        current_containing_ids = {inc.id for inc in data.containing_incidents}

        # Unknown person coordinates are not evidence that the person left a zone.
        # Preserve prior state and sensor/event semantics until coordinates return.
        if self._instance_type == INSTANCE_TYPE_PERSON and not data.location_available:
            return

        # Handle first containment check - populate state without firing events
        if self._first_containment_check:
            self._previous_containment_state = {
                inc.id: ContainmentState(
                    was_containing=True,
                    alert_level=inc.alert_level,
                    alert_text=inc.alert_text,
                )
                for inc in data.containing_incidents
            }
            self._previously_containing_incidents = {
                inc.id: inc for inc in data.containing_incidents
            }
            self._first_containment_check = False
            return

        # Get monitored coordinates
        monitored_lat = data.current_latitude
        monitored_lon = data.current_longitude

        # Detect ENTERED polygons:
        # - New incident that contains the point, OR
        # - Existing incident that wasn't containing but now is (polygon expanded)
        for incident_id in sorted(current_containing_ids):
            incident = current_incident_map.get(incident_id)
            if not incident:  # pragma: no cover - defensive guard for impossible state
                continue

            prev_state = self._previous_containment_state.get(incident_id)

            # Fire entered event if:
            # 1. Incident is new (no previous state), OR
            # 2. Incident existed but wasn't containing (polygon expanded to include point)
            if prev_state is None or not prev_state["was_containing"]:
                self._fire_entered_polygon_event(incident, data, monitored_lat, monitored_lon)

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
            if incident_id in current_containing_ids:
                continue

            # Was containing, now not containing - fire exit event
            # Use current incident if still exists, otherwise cached incident
            incident = current_incident_map.get(
                incident_id
            ) or self._previously_containing_incidents.get(incident_id)
            if incident:
                self._fire_exited_polygon_event(incident, data, monitored_lat, monitored_lon)

        # Fire inside events for all currently containing incidents
        for incident in self._in_event_order(data.containing_incidents):
            self._fire_inside_polygon_event(incident, data, monitored_lat, monitored_lon)

        # Check for severity changes while inside polygon (Issue #92)
        # Fire severity_changed event when alert level changes for containing incidents
        for incident_id in sorted(current_containing_ids):
            incident = current_incident_map.get(incident_id)
            if not incident:  # pragma: no cover - defensive guard for impossible state
                continue

            prev_state = self._previous_containment_state.get(incident_id)
            if prev_state is None or not prev_state["was_containing"]:
                # New containment or wasn't containing - no severity comparison
                continue

            # Check if alert level changed
            if prev_state["alert_level"] != incident.alert_level:
                self._fire_severity_changed_event(
                    incident=incident,
                    previous_alert_level=prev_state["alert_level"],
                    previous_alert_text=prev_state["alert_text"],
                    data=data,
                    monitored_lat=monitored_lat,
                    monitored_lon=monitored_lon,
                )

        # Update tracking state for next cycle
        # Track state for ALL incidents we know about, marking whether they contain
        new_containment_state: dict[str, ContainmentState] = {}
        for incident in current_incident_map.values():
            is_containing = incident.id in current_containing_ids
            previous_state = self._previous_containment_state.get(incident.id)
            if (
                data.feed_incomplete
                and not is_containing
                and previous_state is not None
                and previous_state["was_containing"]
            ):
                new_containment_state[incident.id] = previous_state
                continue
            new_containment_state[incident.id] = ContainmentState(
                was_containing=is_containing,
                alert_level=incident.alert_level,
                alert_text=incident.alert_text,
            )

        if data.feed_incomplete:
            for incident_id, previous_state in self._previous_containment_state.items():
                new_containment_state.setdefault(incident_id, previous_state)
        self._previous_containment_state = new_containment_state
        previous_incidents = dict(self._previously_containing_incidents)
        previous_incidents.update({inc.id: inc for inc in data.containing_incidents})
        self._previously_containing_incidents = (
            previous_incidents
            if data.feed_incomplete
            else {inc.id: inc for inc in data.containing_incidents}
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
        data: CoordinatorData,
        monitored_lat: float | None,
        monitored_lon: float | None,
    ) -> None:
        """Fire event when alert level changes while inside a polygon.

        This event fires when the severity of an incident changes while the
        monitored point remains inside its polygon. This enables automations
        to respond to escalation (e.g., Advice -> Emergency Warning) or
        de-escalation events.

        Args:
            incident: The incident whose severity changed.
            previous_alert_level: The previous alert level (extreme, severe, moderate, minor).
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
            }
        )

        self.hass.bus.async_fire("abc_emergency_containment_severity_changed", event_data)

        direction = "escalated" if escalated else "de-escalated"
        _LOGGER.info("Emergency warning severity %s", direction)
