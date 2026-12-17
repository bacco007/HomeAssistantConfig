"""Data update coordinator for the ADS-B Station integration."""

from __future__ import annotations

import asyncio
from dataclasses import dataclass, field, replace
from datetime import datetime, timedelta
import logging
from math import atan2, cos, degrees, hypot, radians, sin, sqrt
import sqlite3
from typing import Any, Final, Protocol

from homeassistant.config_entries import ConfigEntry, ConfigEntryState
from homeassistant.const import CONF_SCAN_INTERVAL
from homeassistant.core import CALLBACK_TYPE, HomeAssistant, callback
from homeassistant.helpers import device_registry as dr, issue_registry as ir
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util
from homeassistant.util.hass_dict import HassKey
from homeassistant.util.location import distance

from .aircraft_db import database_of
from .announced import Announced
from .api import AdsbStationClient, AdsbStationError, read_gain, stats_features
from .const import (
    AIRCRAFT_TYPE_GROUPS,
    APPROACH_HORIZON,
    APPROACH_POLLS,
    CATEGORY_ROTORCRAFT,
    CONF_AIRCRAFT_DATABASE,
    CONF_KEEP_PASSAGES,
    CONF_LOOK_UP_PHOTOS,
    CONF_LOOK_UP_ROUTES,
    CONF_PROXIMITY_MAX_ALTITUDE,
    CONF_PROXIMITY_RADIUS,
    CONF_RECEIVER_FEATURES,
    CONF_STATISTICS_INTERVAL,
    CONF_UNITS,
    CONF_WATCHLIST,
    DB_FLAG_INTERESTING,
    DB_FLAG_LADD,
    DB_FLAG_MILITARY,
    DB_FLAG_PIA,
    DEFAULT_KEEP_PASSAGES,
    DEFAULT_LOOK_UP_PHOTOS,
    DEFAULT_LOOK_UP_ROUTES,
    DEFAULT_PROXIMITY_RADIUS,
    DEFAULT_SCAN_INTERVAL,
    DEFAULT_STATISTICS_INTERVAL,
    DEGREE_METRES,
    DOMAIN,
    EARTH_RADIUS_METRES,
    EMERGENCY_SQUAWKS,
    EMERGENCY_STATUSES,
    EVENT_AIRCRAFT_APPROACHING,
    EVENT_AIRCRAFT_EMERGENCY,
    EVENT_AIRCRAFT_PASSAGE,
    EVENT_NEW_AIRCRAFT,
    EVENT_RECORD_BROKEN,
    EVENT_WATCHLIST_LOST,
    EVENT_WATCHLIST_MATCH,
    FEET_TO_METRES,
    GPS_LIKELY,
    GPS_MIN_SPEED,
    GPS_POOR_NAC_P,
    GPS_POSSIBLE,
    GPS_WINDOW,
    GROUND_ALTITUDE,
    ISSUE_BAD_TUNER,
    KNOTS_TO_METRES_PER_SECOND,
    MAX_PLAUSIBLE_RANGE,
    MISSED_READS_TOLERATED,
    OUTLINE_INTERVAL,
    PASSAGE_GAP,
    RADIO_HORIZON_ALLOWANCE,
    RADIO_HORIZON_METRES_PER_ROOT_FOOT,
    RECEIVER_READ_ATTEMPTS,
    RECEIVER_SILENT_AFTER,
    SECTORS,
    STATUS_STALE_AFTER,
    STATUS_TIME_FIELDS,
    TRAFFIC_AIRLINE,
    TRAFFIC_HELICOPTER,
    TRAFFIC_MILITARY,
    TRAFFIC_OTHER,
    UNSET_RECEIVER_VERSION,
    WATCHED_SCAN_INTERVAL,
    WATCHLIST_COUNTRY,
    WATCHLIST_HELICOPTER,
    WATCHLIST_HEX,
    WATCHLIST_MILITARY,
    WATCHLIST_PREFIX,
    WATCHLIST_SQUAWK,
    WATCHLIST_TYPE,
)
from .passage_log import PassageLog
from .photo import AircraftPhoto, build_photo_lookup, photo_attributes
from .reference import (
    EMPTY as EMPTY_REFERENCE,
    ReferenceTables,
    designator_of,
    kind_of,
    normalise,
    watch_value,
)
from .route import (
    FlightPosition,
    FlightRoute,
    build_route_lookup,
    on_leg,
    route_attributes,
)
from .sightings import Sightings
from .trails import SkyTrails
from .units import Units, converted, unit_attributes, units_of

_LOGGER = logging.getLogger(__name__)


class ResettableRecord(Protocol):
    """A record sensor, as far as the reset button needs to know."""

    def reset(self) -> None:
        """Forget the record it holds."""


type AdsbStationConfigEntry = ConfigEntry[AdsbStationDataUpdateCoordinator]

# stats.json windows, shortest first. The longer ones cover the first seconds
# after a restart, before the one-minute window has a signal.
STATS_PERIODS = ("last1min", "last5min", "total")


@dataclass(frozen=True, kw_only=True)
class AircraftSummary:
    """One aircraft out of a single poll, as we expose it.

    The distance is None for aircraft without a position; they still count
    for the highest and fastest.
    """

    hex: str
    flight: str | None
    distance: float | None
    altitude: float | None
    speed: float | None
    track: float | None
    vertical_rate: float | None
    rssi: float | None
    seen: float | None
    # Its altitude is None too, so this tells it from an unknown altitude.
    on_ground: bool = False
    registration: str | None
    aircraft_type: str | None
    description: str | None
    military: bool
    # The other dbFlags. Passed on, not acted on: what to hide is up to the
    # dashboard.
    interesting: bool = False
    pia: bool = False
    ladd: bool = False
    # ISO code of the country of registration, from the address block.
    country: str | None = None
    # Emitter category, A0 to D7: tells a helicopter apart without a database.
    category: str | None = None
    # ADS-B, mlat or Mode S, which explains a missing position.
    heard_as: str | None = None
    # From the callsign and the shipped table, with or without routes.
    airline: str | None = None
    # The callsign's designator, even without a name; dashboards key logos on it.
    airline_code: str | None = None
    # Lets routeset tell this flight from the same number elsewhere.
    position: tuple[float, float] | None = None
    # Where to look from the antenna, in degrees: compass and above the horizon.
    bearing: float | None = None
    elevation: float | None = None
    # Only for nearby aircraft, when routes are on.
    route: FlightRoute | None = None
    # For nearby and watched aircraft, when photos are on.
    photo: AircraftPhoto | None = None
    # Straight-line prediction; False when receding or too far ahead to trust.
    # The distance is across the ground, in metres.
    approaching: bool = False
    closest_passing_distance: float | None = None
    seconds_to_closest: float | None = None
    # What the aircraft says of its flight, for the card only: airspeed, Mach,
    # roll, and the wind and temperature readsb works out from them.
    details: dict[str, float] = field(default_factory=dict)


@dataclass(kw_only=True)
class Passage:
    """One aircraft crossing the radius, start to finish.

    It keeps the closest approach, which is the moment worth reporting.
    """

    hex: str
    started_at: datetime
    last_seen: datetime
    # The aircraft at its closest approach, how close that was in metres, and
    # on which poll.
    closest: AircraftSummary
    closest_distance: float
    closest_at: datetime
    # As on the last poll that saw it.
    current: AircraftSummary
    current_distance: float
    # Strongest over the passage, not necessarily at the closest approach.
    peak_rssi: float | None = None


@dataclass(frozen=True, kw_only=True)
class WatchlistEntry:
    """One line of the watchlist, and what it turned out to be."""

    # As written, for automations to read back.
    line: str
    kind: str
    # As compared: capitals, no dashes.
    value: str


@dataclass(frozen=True, kw_only=True)
class WatchlistMatch:
    """One aircraft on the watchlist, in range of the antenna."""

    entry: WatchlistEntry
    # A name can match the registration or the callsign.
    matched_on: str
    summary: AircraftSummary
    squawk: str | None


@dataclass(frozen=True, kw_only=True)
class EmergencyAircraft:
    """An aircraft squawking one of the emergency codes."""

    hex: str
    flight: str | None
    squawk: str | None
    reason: str
    # How far, how high and what it is, for the event and the attributes.
    summary: AircraftSummary


@dataclass(frozen=True, kw_only=True)
class AircraftStats:
    """Figures derived from a single aircraft.json poll."""

    total: int
    with_position: int
    messages: int | None
    message_rate: float | None
    updated: datetime | None
    closest: AircraftSummary | None
    # Also the range figure, through its distance.
    furthest: AircraftSummary | None = None
    highest: AircraftSummary | None = None
    fastest: AircraftSummary | None = None
    # Everything inside the configured radius, nearest first.
    nearby: tuple[AircraftSummary, ...] = ()
    # Everything the decoder holds, near or not, for questions about one
    # aircraft. No entity shows it.
    heard: tuple[AircraftSummary, ...] = ()
    # Furthest per sector this poll; the all-time records live on the entities.
    by_sector: dict[str, AircraftSummary] = field(default_factory=dict)
    emergencies: tuple[EmergencyAircraft, ...] = ()
    # In watchlist order.
    watched: tuple[WatchlistMatch, ...] = ()
    # Percent of aircraft over GPS_WINDOW with poor GPS; None with none heard.
    gps_interference: float | None = None


@dataclass(frozen=True, kw_only=True)
class ReceiverStats:
    """Figures derived from a single stats.json poll."""

    period: str
    signal: float | None
    noise: float | None
    signal_to_noise: float | None
    peak_signal: float | None
    strong_signals: int | None
    samples_dropped: int | None
    accepted: int | None
    tracks: int | None
    single_message_tracks: int | None
    demodulator_load: float | None
    gain: float | None
    # Share of Mode S messages the decoder had to throw away, in percent.
    error_rate: float | None = None
    # How the decoder came to know about the aircraft it is tracking.
    aircraft_by_type: dict[str, int] = field(default_factory=dict)
    # Frequency offset of the dongle, in parts per million.
    frequency_error: float | None = None
    positions_decoded: int | None = None
    positions_rejected: int | None = None
    # When the decoder started: its "total" window runs from then.
    started: datetime | None = None


@dataclass(frozen=True, kw_only=True)
class AdsbStationData:
    """The data of one poll cycle."""

    # None for a station that only runs a decoder.
    feeder: dict[str, Any] | None = field(default=None)
    aircraft: AircraftStats | None
    stats: ReceiverStats | None = field(default=None)


def _started(total: Any) -> datetime | None:
    """Return when the decoder started, from the start of its total window."""
    if not isinstance(total, dict) or (start := _as_float(total.get("start"))) is None:
        return None
    return dt_util.utc_from_timestamp(start)


def _as_float(value: Any) -> float | None:
    """Parse a value that should be a number."""
    if value is None or isinstance(value, bool):
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _as_int(value: Any) -> int | None:
    """Parse a value that should be a whole number."""
    number = _as_float(value)
    return None if number is None else int(number)


def _as_text(value: Any) -> str | None:
    """Return a non-empty, trimmed string, or None."""
    if value is None:
        return None
    text = str(value).strip()
    return text or None


def _as_code(value: Any) -> str | None:
    """Return a code in capitals, so `a7` from a decoder still matches `A7`."""
    text = _as_text(value)
    return None if text is None else text.upper()


def _position(entry: dict[str, Any]) -> tuple[float, float] | None:
    """Return the position of an aircraft, if it reported one."""
    latitude = _as_float(entry.get("lat"))
    longitude = _as_float(entry.get("lon"))
    if latitude is None or longitude is None:
        return None
    return latitude, longitude


ALTITUDE_KEYS = ("alt_baro", "altitude")


def _altitude(entry: dict[str, Any]) -> float | None:
    """Return the barometric altitude in feet ('altitude' in fr24feed's fork)."""
    for key in ALTITUDE_KEYS:
        if key in entry:
            return _as_float(entry[key])
    return None


def _on_ground(entry: dict[str, Any]) -> bool:
    """Return True if the altitude field says 'ground' rather than a number."""
    for key in ALTITUDE_KEYS:
        if key in entry:
            return str(entry[key]).strip().lower() == GROUND_ALTITUDE
    return False


def gps_poor(entry: dict[str, Any]) -> bool | None:
    """Return whether an airborne aircraft's GPS is poor, None if it says nothing."""
    if _on_ground(entry) or (_ground_speed(entry) or 0) <= GPS_MIN_SPEED:
        return None
    # readsb's own verdict, after 17 poor messages in a row.
    if "gpsOkBefore" in entry:
        return True
    # ADS-B version 0 sends no accuracy; a decoder's guess from the message
    # type would make an old transponder look jammed for good.
    if _as_int(entry.get("version")) == 0:
        return None
    nac_p = _as_int(entry.get("nac_p"))
    return None if nac_p is None else nac_p <= GPS_POOR_NAC_P


def gps_level(share: float | None) -> str | None:
    """Return GPSJAM's word for a share: none, possible or likely."""
    if share is None:
        return None
    if share > GPS_LIKELY:
        return "likely"
    return "possible" if share >= GPS_POSSIBLE else "none"


def _ground_speed(entry: dict[str, Any]) -> float | None:
    """Return the ground speed in knots, under either of its two names."""
    for key in ("gs", "speed"):
        if key in entry:
            return _as_float(entry[key])
    return None


def _vertical_rate(entry: dict[str, Any]) -> float | None:
    """Return the rate of climb or descent in feet per minute.

    Barometric first, as every map shows; fr24feed's fork calls it 'vert_rate'.
    """
    for key in ("baro_rate", "geom_rate", "vert_rate"):
        if (rate := _as_float(entry.get(key))) is not None:
            return rate
    return None


def slant_distance(summary: AircraftSummary) -> float | None:
    """Return the distance through the air in metres, height included.

    Reported beside the passage, not used to decide it. Without an altitude
    it falls back to the ground distance.
    """
    if summary.distance is None:
        return None
    if summary.altitude is None:
        return summary.distance
    return hypot(summary.distance, summary.altitude * FEET_TO_METRES)


def kilometres(metres: float | None) -> float | None:
    """Return metres as kilometres, None as None; rounded on the way out."""
    return None if metres is None else metres / 1000


def approach_of(
    origin: tuple[float, float], summary: AircraftSummary
) -> tuple[float, float] | None:
    """Return how close an aircraft will pass across the ground, and when.

    A straight line at constant speed, so only for an airborne aircraft with
    position, track and speed that is still closing. Height is left out; the
    overhead ceiling decides whether it matters.
    """
    if summary.position is None or summary.track is None or summary.speed is None:
        return None
    if summary.on_ground or summary.speed <= 0:
        return None

    origin_latitude, origin_longitude = origin
    latitude, longitude = summary.position
    # Flat earth is close enough over a receiver's range.
    north = (latitude - origin_latitude) * DEGREE_METRES
    # Folded into -180..180, for a station near the date line.
    degrees_east = (longitude - origin_longitude + 180) % 360 - 180
    east = degrees_east * DEGREE_METRES * cos(radians(origin_latitude))

    speed = summary.speed * KNOTS_TO_METRES_PER_SECOND
    east_per_second = speed * sin(radians(summary.track))
    north_per_second = speed * cos(radians(summary.track))

    # Where the distance stops shrinking: the point on the aircraft's line
    # nearest the antenna. A positive figure here means it is already past it.
    closing = east * east_per_second + north * north_per_second
    if closing >= 0:
        return None
    seconds = -closing / (speed * speed)
    metres = hypot(east + east_per_second * seconds, north + north_per_second * seconds)
    return metres, seconds


def _is_believable(metres: float, altitude: float | None) -> bool:
    """Return whether an aircraft can really be that far away.

    A mis-decoded position lands beyond line of sight, and would otherwise
    set a sector record that stands until reset.
    """
    if metres > MAX_PLAUSIBLE_RANGE:
        return False
    if altitude is None:
        return True
    # Below sea level is real; clamp before the square root.
    horizon = RADIO_HORIZON_METRES_PER_ROOT_FOOT * sqrt(max(altitude, 0.0))
    return metres <= horizon + RADIO_HORIZON_ALLOWANCE


def _under(summary: AircraftSummary, ceiling: float | None) -> bool:
    """Return whether an aircraft is low enough to count as nearby.

    On the ground is always under. Any other aircraft without an altitude
    cannot be judged and does not count.
    """
    if ceiling is None:
        return True
    if summary.on_ground:
        return True
    return summary.altitude is not None and summary.altitude <= ceiling


def _db_flag(entry: dict[str, Any], flag: int) -> bool:
    """Return whether a dbFlags bit is set; False without a database too."""
    flags = _as_int(entry.get("dbFlags"))
    return flags is not None and bool(flags & flag)


def _military_flag(entry: dict[str, Any]) -> bool | None:
    """Return the military bit of dbFlags, or None without a database.

    None lets the address block decide instead; a database answer wins either
    way.
    """
    flags = _as_int(entry.get("dbFlags"))
    return None if flags is None else bool(flags & DB_FLAG_MILITARY)


def _bearing(
    latitude: float, longitude: float, other_latitude: float, other_longitude: float
) -> float:
    """Return the initial great circle bearing between two points, in degrees."""
    phi1, phi2 = radians(latitude), radians(other_latitude)
    delta = radians(other_longitude - longitude)
    y = sin(delta) * cos(phi2)
    x = cos(phi1) * sin(phi2) - sin(phi1) * cos(phi2) * cos(delta)
    return (degrees(atan2(y, x)) + 360) % 360


def sector_of(bearing: float) -> str:
    """Return the compass sector a bearing falls in, sectors centred on it."""
    return SECTORS[int(((bearing + 22.5) % 360) // 45)]


def sector_from(
    origin: tuple[float, float], position: tuple[float, float] | None
) -> str | None:
    """Return which way an aircraft lies, seen from the antenna."""
    return None if position is None else sector_of(_bearing(*origin, *position))


def _elevation(metres: float | None, altitude: float | None) -> float | None:
    """Return the angle above the horizon from sea level, the curve included."""
    if metres is None or altitude is None:
        return None
    angle = metres / EARTH_RADIUS_METRES
    above = EARTH_RADIUS_METRES + altitude * FEET_TO_METRES
    return degrees(atan2(above * cos(angle) - EARTH_RADIUS_METRES, above * sin(angle)))


# aircraft.json's key, and the card's name for it.
FLIGHT_DETAILS: Final = {
    "ias": "ias",
    "mach": "mach",
    "roll": "roll",
    "ws": "wind_speed",
    "wd": "wind_direction",
    "oat": "temperature",
}


def _summarise(
    entry: dict[str, Any],
    metres: float | None,
    position: tuple[float, float] | None = None,
    reference: ReferenceTables = EMPTY_REFERENCE,
    bearing: float | None = None,
) -> AircraftSummary:
    """Turn one aircraft.json entry into the shape we expose."""
    flight = _as_text(entry.get("flight"))
    altitude = _altitude(entry)
    aircraft_type = _as_text(entry.get("t"))
    hex_code = str(entry.get("hex", ""))
    military = _military_flag(entry)
    return AircraftSummary(
        hex=hex_code,
        flight=flight,
        distance=metres,
        position=position,
        bearing=bearing,
        elevation=_elevation(metres, altitude),
        altitude=altitude,
        speed=_ground_speed(entry),
        track=_as_float(entry.get("track")),
        vertical_rate=_vertical_rate(entry),
        rssi=_as_float(entry.get("rssi")),
        seen=_as_float(entry.get("seen")),
        on_ground=_on_ground(entry),
        # Only a decoder with an aircraft database fills these in.
        registration=_as_text(entry.get("r")),
        aircraft_type=aircraft_type,
        # Databases often give a type code without a description.
        description=_as_text(entry.get("desc")) or reference.model_of(aircraft_type),
        military=reference.is_military(hex_code) if military is None else military,
        interesting=_db_flag(entry, DB_FLAG_INTERESTING),
        pia=_db_flag(entry, DB_FLAG_PIA),
        ladd=_db_flag(entry, DB_FLAG_LADD),
        country=reference.country_of(hex_code),
        category=_as_code(entry.get("category")),
        heard_as=_as_text(entry.get("type")),
        airline=reference.airline_of(flight),
        airline_code=designator_of(flight),
        details={
            name: value
            for key, name in FLIGHT_DETAILS.items()
            if (value := _as_float(entry.get(key))) is not None
        },
    )


def aircraft_attributes(
    summary: AircraftSummary, *, include_distance: bool = False
) -> dict[str, Any]:
    """Describe one aircraft for the attributes of an entity.

    The distance is left out where the entity state already is the distance.
    """
    attributes: dict[str, Any] = {
        "hex": summary.hex,
        "flight": summary.flight,
        "altitude": summary.altitude,
        "speed": summary.speed,
        "track": summary.track,
        # Feet per minute, positive climbing.
        "vertical_rate": summary.vertical_rate,
        "rssi": summary.rssi,
        "seen": summary.seen,
    }
    if include_distance:
        attributes["distance"] = kilometres(summary.distance)
    # Left out rather than empty when unknown.
    if summary.bearing is not None:
        attributes["bearing"] = round(summary.bearing)
    if summary.elevation is not None:
        attributes["elevation"] = round(summary.elevation, 1)
    if summary.registration is not None:
        attributes["registration"] = summary.registration
    if summary.aircraft_type is not None:
        attributes["aircraft_type"] = summary.aircraft_type
    if summary.description is not None:
        attributes["description"] = summary.description
    if summary.country is not None:
        attributes["country"] = summary.country
    if summary.category is not None:
        attributes["category"] = summary.category
    if summary.heard_as is not None:
        attributes["heard_as"] = summary.heard_as
    if summary.military:
        attributes["military"] = True
    if summary.interesting:
        attributes["interesting"] = True
    if summary.pia:
        attributes["pia"] = True
    if summary.ladd:
        attributes["ladd"] = True
    if summary.on_ground:
        attributes["on_ground"] = True
    if summary.approaching:
        attributes["approaching"] = True
        attributes["closest_passing_distance"] = kilometres(
            summary.closest_passing_distance
        )
        attributes["seconds_to_closest"] = (
            None
            if summary.seconds_to_closest is None
            else round(summary.seconds_to_closest)
        )
    if summary.airline_code is not None:
        attributes["airline_code"] = summary.airline_code
    if summary.airline is not None:
        attributes["airline"] = summary.airline
    attributes.update(route_attributes(summary.route))
    attributes.update(photo_attributes(summary.photo))
    return attributes


def passage_entry(passage: Passage) -> dict[str, Any]:
    """Describe one passage for the board and the log: at its closest approach."""
    entry: dict[str, Any] = {
        "at": passage.started_at.isoformat(),
        "hex": passage.hex,
        "flight": passage.closest.flight,
        "altitude": passage.closest.altitude,
        "distance": kilometres(passage.closest_distance),
        # Both grow until the aircraft has gone.
        "duration": round((passage.last_seen - passage.started_at).total_seconds()),
    }
    for key, value in (
        ("peak_rssi", passage.peak_rssi),
        ("airline", passage.closest.airline),
        ("registration", passage.closest.registration),
        ("aircraft_type", passage.closest.aircraft_type),
        ("description", passage.closest.description),
        (
            "route",
            None if passage.closest.route is None else passage.closest.route.label,
        ),
    ):
        if value is not None:
            entry[key] = value
    # Reused by others, so no photo can be trusted to show this one.
    if passage.closest.pia:
        entry["pia"] = True
    return entry


def traffic_kind(summary: AircraftSummary) -> str:
    """Return which of the four traffic counters an aircraft counts under.

    An airline flight is one whose callsign opens with a known designator:
    KLM123 is, PHBXA is not.
    """
    if summary.military:
        return TRAFFIC_MILITARY
    if summary.category == CATEGORY_ROTORCRAFT:
        return TRAFFIC_HELICOPTER
    if summary.airline is not None:
        return TRAFFIC_AIRLINE
    return TRAFFIC_OTHER


def count_of(stats: AircraftStats, kind: str) -> int:
    """Return how many of the aircraft heard this poll are of one kind."""
    return sum(1 for summary in stats.heard if traffic_kind(summary) == kind)


def connectors_signal(entry_id: str) -> str:
    """Return what is sent when readsb lists a connection not seen before."""
    return f"{DOMAIN}_connectors_{entry_id}"


# How many cards follow each entry; by entry, as a reload replaces the coordinator.
WATCHERS: HassKey[dict[str, int]] = HassKey(f"{DOMAIN}_watchers")


@callback
def async_watch(hass: HomeAssistant, entry_id: str) -> CALLBACK_TYPE:
    """Poll faster while a card follows the entry; return how to stop."""
    watchers = hass.data.setdefault(WATCHERS, {})
    watchers[entry_id] = watchers.get(entry_id, 0) + 1
    _apply_watchers(hass, entry_id)

    @callback
    def unwatch() -> None:
        watchers[entry_id] -= 1
        if not watchers[entry_id]:
            del watchers[entry_id]
        _apply_watchers(hass, entry_id)

    return unwatch


@callback
def _apply_watchers(hass: HomeAssistant, entry_id: str) -> None:
    entry = hass.config_entries.async_get_entry(entry_id)
    if entry is not None and entry.state is ConfigEntryState.LOADED:
        entry.runtime_data.async_set_watched(entry_id in hass.data[WATCHERS])


def sky_signal(entry_id: str) -> str:
    """Return what is sent after every poll, for the cards following an entry.

    By entry rather than by coordinator, so a card keeps following a station
    that is reloaded under it, as a change under Configure does.
    """
    return f"{DOMAIN}_{entry_id}_sky"


def watchlist_signal(entry_id: str) -> str:
    """Return what is sent when an entry's watchlist changes in place."""
    return f"{DOMAIN}_{entry_id}_watchlist"


def watchlist_of(entry: ConfigEntry, models: dict[str, str]) -> list[WatchlistEntry]:
    """Read the watchlist off an entry, skipping lines it cannot read.

    Those can come from an older type table or a restored backup.
    """
    text = entry.options.get(CONF_WATCHLIST) or ""
    watched = []
    for line in str(text).splitlines():
        if (kind := kind_of(line, models)) is not None:
            watched.append(
                WatchlistEntry(
                    line=line.strip(), kind=kind, value=watch_value(line, kind)
                )
            )
    return watched


def _matches(
    watched: WatchlistEntry, summary: AircraftSummary, squawk: str
) -> str | None:
    """Return which field of an aircraft a watchlist line matched on."""
    if watched.kind == WATCHLIST_HEX:
        return "hex" if normalise(summary.hex) == watched.value else None
    if watched.kind == WATCHLIST_SQUAWK:
        return "squawk" if normalise(squawk) == watched.value else None
    if watched.kind == WATCHLIST_TYPE:
        return (
            "aircraft_type"
            if normalise(summary.aircraft_type) == watched.value
            else None
        )
    if watched.kind == WATCHLIST_MILITARY:
        return "military" if summary.military else None
    if watched.kind == WATCHLIST_HELICOPTER:
        return "category" if summary.category == CATEGORY_ROTORCRAFT else None
    if watched.kind == WATCHLIST_COUNTRY:
        return "country" if summary.country == watched.value else None
    if watched.kind == WATCHLIST_PREFIX:
        if normalise(summary.registration).startswith(watched.value):
            return "registration"
        return "flight" if normalise(summary.flight).startswith(watched.value) else None
    # A name can be either, so it is compared against both.
    if normalise(summary.registration) == watched.value:
        return "registration"
    return "flight" if normalise(summary.flight) == watched.value else None


def receivers(
    hass: HomeAssistant,
) -> list[tuple[AdsbStationDataUpdateCoordinator, AircraftStats]]:
    """Return every entry that reads a receiver, sorted by title.

    Feeder-only entries are left out, or one decoder's aircraft would count
    twice. Sorting keeps the order independent of load order.
    """
    found = []
    for entry in hass.config_entries.async_loaded_entries(DOMAIN):
        coordinator: AdsbStationDataUpdateCoordinator = entry.runtime_data
        if (aircraft := coordinator.data.aircraft) is not None:
            found.append((entry.title, coordinator, aircraft))
    found.sort(key=lambda station: station[0])
    return [(coordinator, aircraft) for _, coordinator, aircraft in found]


def _emergency_reason(entry: dict[str, Any]) -> str | None:
    """Return why an aircraft counts as an emergency, or None.

    readsb and dump1090-fa state it outright; every decoder gives the squawk,
    which still counts when the status is one that is not distress.
    """
    reported = (_as_text(entry.get("emergency")) or "").lower()
    if (reason := EMERGENCY_STATUSES.get(reported)) is not None:
        return reason
    return EMERGENCY_SQUAWKS.get(str(entry.get("squawk", "")).strip())


class AdsbStationDataUpdateCoordinator(DataUpdateCoordinator[AdsbStationData]):
    """Polls monitor.json and, when configured, aircraft.json and stats.json."""

    config_entry: AdsbStationConfigEntry

    def __init__(
        self,
        hass: HomeAssistant,
        config_entry: AdsbStationConfigEntry,
        client: AdsbStationClient,
        reference: ReferenceTables = EMPTY_REFERENCE,
    ) -> None:
        """Initialize the coordinator."""
        scan_interval = timedelta(
            seconds=config_entry.options.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL)
        )
        self.statistics_interval = timedelta(
            seconds=config_entry.options.get(
                CONF_STATISTICS_INTERVAL, DEFAULT_STATISTICS_INTERVAL
            )
        )
        super().__init__(
            hass,
            _LOGGER,
            config_entry=config_entry,
            name=DOMAIN,
            # Without aircraft.json, faster polling would only repeat statistics.
            update_interval=(
                scan_interval if client.aircraft_url else self.statistics_interval
            ),
        )
        self.client = client
        self._scan_interval = self.update_interval
        if config_entry.entry_id in hass.data.get(WATCHERS, {}):
            self.async_set_watched(True)
        # None until the first poll, which always reads them.
        self._statistics_read_at: datetime | None = None
        # Empty if the tables could not be read; that costs only names.
        self.reference = reference
        self.receiver_version: str | None = None
        # Routes and photos are the only requests that leave the network, and
        # both are None unless switched on.
        self.route_lookup = build_route_lookup(
            async_get_clientsession(hass),
            config_entry.options.get(CONF_LOOK_UP_ROUTES, DEFAULT_LOOK_UP_ROUTES),
        )
        self.photo_lookup = build_photo_lookup(
            async_get_clientsession(hass),
            config_entry.options.get(CONF_LOOK_UP_PHOTOS, DEFAULT_LOOK_UP_PHOTOS),
        )
        self.database = (
            database_of(hass)
            if config_entry.options.get(CONF_AIRCRAFT_DATABASE)
            else None
        )
        # hex → when last heard with a GPS reading, and whether it was poor.
        self._gps: dict[str, tuple[datetime, bool]] = {}
        # Whether aircraft.json itself names aircraft; None until any are heard.
        self.decoder_has_database: bool | None = None
        # Registered by the sector and record sensors, for the reset button.
        self.sector_sensors: list[ResettableRecord] = []
        self.record_sensors: list[ResettableRecord] = []
        # Loaded from its file before the first poll.
        self.sightings = Sightings(hass, config_entry.entry_id)
        self.passage_log = PassageLog(
            hass,
            config_entry.entry_id,
            int(config_entry.options.get(CONF_KEEP_PASSAGES, DEFAULT_KEEP_PASSAGES)),
        )
        # Aircraft crossing the radius now, by hex, kept across polls.
        self.passages: dict[str, Passage] = {}
        # The nearest of those on the last poll, and when that poll was.
        self.overhead: Passage | None = None
        self.tracked_at: datetime | None = None
        self._previous_messages: tuple[int, float] | None = None
        # Seeded with the start, so a dongle gone from the first poll is noticed.
        self._sampled_at = dt_util.utcnow()
        self._sampled_until: float | None = None
        self.receiver_silent = False
        # Reads in a row each endpoint has missed; see MISSED_READS_TOLERATED.
        self._feeder_misses = 0
        self._aircraft_misses = 0
        # The feeder's own time on its status page, and when it last moved.
        self._status_time: float | None = None
        self._status_moved_at = dt_util.utcnow()
        # What receiver.json says the decoder is and can do, for diagnostics.
        self.receiver_info: dict[str, Any] = {}
        # Each connection readsb makes, by host:port, and whether it is up.
        self.connectors: dict[str, bool] = {}
        # Until stats.prom turns out not to be served.
        self._has_prometheus = True
        self._stats_misses = 0
        # Unavailable right now, for the log's warning and all-clear. Without a
        # last answer to keep, that is from the first miss.
        self._aircraft_out = False
        self._stats_out = False
        self._antenna: tuple[float, float] | None = None
        self._receiver_reads_left = RECEIVER_READ_ATTEMPTS
        # readsb's coverage shape, when receiver.json says it writes one.
        self._has_outline = False
        self._outline_at: datetime | None = None
        self.outline: list[tuple[float, float]] | None = None
        self.watchlist = watchlist_of(config_entry, reference.models)
        # To tell a watchlist-only change from one that needs a reload.
        self.started_with = dict(config_entry.options)
        # And a reconfigured station, which always does.
        self.started_with_data = dict(config_entry.data)
        # What was announced, kept over a restart so it is not said twice.
        self.announced = Announced(hass, config_entry.entry_id)
        # When each watched aircraft was first and last seen, and as what.
        self._announced = self.announced.watched
        # The same for aircraft in distress.
        self._distressed = self.announced.distressed
        # Polls in a row each aircraft has been approaching, and its last warning.
        self._approaching: dict[str, int] = {}
        self._warned = self.announced.warned
        self.trails = SkyTrails()

    @property
    def feeder_type(self) -> str | None:
        """Return which feeder this entry reads, if any."""
        return self.client.feeder_type

    @property
    def origin(self) -> tuple[float, float]:
        """Return the point that ranges are measured from."""
        if self._antenna is not None:
            return self._antenna
        return self.hass.config.latitude, self.hass.config.longitude

    @property
    def proximity_radius(self) -> float:
        """Return how close an aircraft counts as nearby, in metres."""
        kilometres = self.config_entry.options.get(
            CONF_PROXIMITY_RADIUS, DEFAULT_PROXIMITY_RADIUS
        )
        return float(kilometres) * 1000

    @property
    def units(self) -> Units:
        """Return the units figures leave the integration in."""
        return units_of(self.hass, self.config_entry.options.get(CONF_UNITS))

    def _fire(self, event_type: str, data: dict[str, Any]) -> None:
        """Fire an event, its figures in the chosen units and named."""
        units = self.units
        self.hass.bus.async_fire(
            event_type, {**converted(data, units), **unit_attributes(units)}
        )

    @property
    def proximity_ceiling(self) -> float | None:
        """Return the nearby ceiling in feet, or None when only the radius counts."""
        feet = self.config_entry.options.get(CONF_PROXIMITY_MAX_ALTITUDE)
        return None if feet in (None, "") else float(feet)

    @property
    def origin_source(self) -> str:
        """Return whether ranges are measured from the receiver or from home."""
        return "receiver" if self._antenna is not None else "home_location"

    async def async_set_watchlist(self) -> None:
        """Take over a changed watchlist without reloading the entry.

        A reload would forget announcements and passages under way, and
        announce and count them again.
        """
        self.watchlist = watchlist_of(self.config_entry, self.reference.models)
        self.started_with = dict(self.config_entry.options)
        async_dispatcher_send(self.hass, watchlist_signal(self.config_entry.entry_id))
        await self.async_request_refresh()

    @callback
    def async_update_listeners(self) -> None:
        """Follow the trails, then notify listeners; every good poll passes here."""
        if self.data is not None and self.data.aircraft is not None:
            self.trails.follow(self.data.aircraft.heard, dt_util.utcnow().timestamp())
        super().async_update_listeners()

    async def _async_update_data(self) -> AdsbStationData:
        """Fetch every endpoint; only the primary source is fatal.

        That is the feeder when there is one, otherwise the receiver.
        """
        if self.data is not None and not self._statistics_due():
            aircraft = await self._async_get_aircraft(
                required=not self.client.has_feeder
            )
            return replace(
                self.data, aircraft=self._count_messages(aircraft, sample=False)
            )

        feeder: dict[str, Any] | None = None
        if self.client.has_feeder:
            try:
                feeder = await self.client.async_get_feeder()
            except AdsbStationError as err:
                self._feeder_misses += 1
                if self.data is None or self._feeder_misses > MISSED_READS_TOLERATED:
                    raise UpdateFailed(err) from err
                _LOGGER.debug("Missed a read of the feeder, keeping the last: %s", err)
                feeder = self.data.feeder
            else:
                self._feeder_misses = 0
                self._follow_status_time(feeder)

        aircraft = await self._async_get_aircraft(required=not self.client.has_feeder)
        data = AdsbStationData(
            feeder=feeder,
            aircraft=self._count_messages(aircraft, sample=True),
            stats=await self._async_get_stats(),
        )
        await self._async_read_connectors()
        self._statistics_read_at = dt_util.utcnow()
        return data

    async def _async_read_connectors(self) -> None:
        """Read readsb's connections to the networks it feeds, from stats.prom.

        Only readsb serves it; a decoder that does not is not asked again
        until a reload. One that cannot be read keeps the last answer.
        """
        if not self.client.stats_url or not self._has_prometheus:
            return
        try:
            connectors = await self.client.async_get_connectors()
        except AdsbStationError as err:
            _LOGGER.debug("Could not read stats.prom, keeping the last: %s", err)
            return
        if connectors is None:
            self._has_prometheus = False
            return
        new = connectors.keys() - self.connectors.keys()
        self.connectors = connectors
        if new:
            async_dispatcher_send(
                self.hass, connectors_signal(self.config_entry.entry_id)
            )

    def status_time_of(self, payload: dict[str, Any]) -> float | None:
        """Return the time the feeder wrote on its status page, in seconds."""
        field, per_second = STATUS_TIME_FIELDS.get(self.feeder_type or "", ("", 1))
        written = _as_float(payload.get(field)) if field else None
        return None if written is None else written / per_second

    def _follow_status_time(self, payload: dict[str, Any]) -> None:
        """Note when the feeder's own time last moved on.

        Moving rather than recent, so a clock that differs from ours raises
        nothing.
        """
        written = self.status_time_of(payload)
        if written is not None and written != self._status_time:
            self._status_time = written
            self._status_moved_at = dt_util.utcnow()

    @property
    def status_stale(self) -> bool:
        """Return True when the feeder answers but its status no longer moves."""
        if self._status_time is None:
            return False
        limit = max(STATUS_STALE_AFTER, 3 * self.statistics_interval)
        return dt_util.utcnow() - self._status_moved_at > limit

    def _count_messages(
        self, aircraft: AircraftStats | None, *, sample: bool
    ) -> AircraftStats | None:
        """Give this poll's aircraft the message figures they should show.

        Those move at the statistics interval; in between, the last ones stand.
        """
        if aircraft is None:
            return None
        previous = self.data.aircraft if self.data is not None else None
        if aircraft is previous:
            # A missed read, keeping the last answer.
            return aircraft
        if not sample and previous is not None:
            return replace(
                aircraft,
                messages=previous.messages,
                message_rate=previous.message_rate,
            )
        now = None if aircraft.updated is None else aircraft.updated.timestamp()
        return replace(
            aircraft, message_rate=self._take_message_rate(aircraft.messages, now)
        )

    def _check_samples(self, data: dict[str, Any] | None) -> None:
        """Note whether the dongle is delivering, and say so when it stops.

        A dead dongle can look like an empty sky. Samples flow whether anything
        flies or not, so the last minute's sample count tells them apart; a
        minute that did not move on means a hung decoder. A decoder that counts
        no samples is trusted. None is an unreadable stats.json.
        """
        now = dt_util.utcnow()
        window = data.get("last1min") if data is not None else None
        if isinstance(window, dict):
            local = window.get("local")
            samples = (
                _as_int(local.get("samples_processed"))
                if isinstance(local, dict)
                else None
            )
            until = _as_float(window.get("end"))
            moved_on = until is None or until != self._sampled_until
            self._sampled_until = until
            if samples is None or (samples > 0 and moved_on):
                self._sampled_at = now
        elif data is not None:
            self._sampled_at = now

        silent = now - self._sampled_at >= RECEIVER_SILENT_AFTER
        if silent == self.receiver_silent:
            return
        self.receiver_silent = silent

        entry = self.config_entry
        issue_id = f"receiver_silent_{entry.entry_id}"
        if not silent:
            _LOGGER.info(
                "The dongle behind %s is delivering again", self.client.stats_url
            )
            ir.async_delete_issue(self.hass, DOMAIN, issue_id)
            return
        _LOGGER.warning(
            "The dongle behind %s has delivered no samples since %s. It may be "
            "gone or wedged; plugging it back in or restarting the decoder "
            "usually helps",
            self.client.stats_url,
            self._sampled_at.isoformat(timespec="seconds"),
        )
        ir.async_create_issue(
            self.hass,
            DOMAIN,
            issue_id,
            is_fixable=False,
            severity=ir.IssueSeverity.WARNING,
            translation_key="receiver_silent",
            translation_placeholders={
                "station": entry.title,
                "minutes": str(int(RECEIVER_SILENT_AFTER.total_seconds() // 60)),
            },
        )

    def _statistics_due(self) -> bool:
        """Return whether the feeder and stats.json should be read this poll.

        Half a poll of slack, so jitter does not push a read to the next poll.
        """
        if self._statistics_read_at is None:
            return True
        slack = (self.update_interval or timedelta()) / 2
        elapsed = dt_util.utcnow() - self._statistics_read_at
        return elapsed + slack >= self.statistics_interval

    async def _async_get_aircraft(self, *, required: bool) -> AircraftStats | None:
        """Fetch aircraft.json; an unreachable receiver is fatal only if required."""
        if not self.client.aircraft_url:
            return None
        try:
            data = await self.client.async_get_aircraft()
        except AdsbStationError as err:
            self._aircraft_misses += 1
            previous = self.data.aircraft if self.data is not None else None
            if previous is not None and self._aircraft_misses <= MISSED_READS_TOLERATED:
                # The last answer, unchanged, so nothing is announced twice.
                _LOGGER.debug(
                    "Missed a read of %s, keeping the last: %s",
                    self.client.aircraft_url,
                    err,
                )
                return previous
            if required:
                # No stats.json this poll either, so no samples.
                if self.client.stats_url:
                    self._check_samples(None)
                raise UpdateFailed(err) from err
            # The feeder entities keep working; log the outage once.
            if not self._aircraft_out:
                self._aircraft_out = True
                _LOGGER.warning(
                    "Could not read %s: %s. The aircraft entities become "
                    "unavailable until the receiver answers again",
                    self.client.aircraft_url,
                    err,
                )
            return None

        if self._aircraft_out:
            self._aircraft_out = False
            _LOGGER.info("%s can be read again", self.client.aircraft_url)
        self._aircraft_misses = 0

        await self._async_read_receiver()
        await self._async_read_outline()
        data = await self._async_fill_from_database(data)
        stats = replace(
            self._build_aircraft_stats(data),
            gps_interference=self._gps_interference(data["aircraft"]),
        )
        stats = await self._async_add_routes_and_photos(stats)
        # After routes and photos, so the events carry them.
        self._track_passages(stats)
        self._announce_watched(stats)
        self._announce_approaching(stats)
        self._announce_emergencies(stats)
        self.announced.note()
        self._announce_new(stats)
        return stats

    def _announce_new(self, stats: AircraftStats) -> None:
        """Fire an event for each aircraft the station has never heard before."""
        by_hex = {summary.hex: summary for summary in stats.heard}
        for sighting in self.sightings.note(stats.heard, dt_util.now().date()):
            self._fire(
                EVENT_NEW_AIRCRAFT,
                {
                    **self._event_base(),
                    **aircraft_attributes(by_hex[sighting.hex], include_distance=True),
                    "first_of_type": sighting.first_of_type,
                    "first_of_airline": sighting.first_of_airline,
                },
            )

    def _gps_interference(self, aircraft: list[Any]) -> float | None:
        """Return the share of aircraft over the window whose GPS was poor."""
        now = dt_util.utcnow()
        for entry in aircraft:
            if not isinstance(entry, dict) or (poor := gps_poor(entry)) is None:
                continue
            hex_code = str(entry.get("hex", ""))
            # Poor once in the window is poor, as GPSJAM counts it.
            _, was_poor = self._gps.get(hex_code, (now, False))
            self._gps[hex_code] = (now, poor or was_poor)
        for hex_code in [
            hex_code
            for hex_code, (seen, _) in self._gps.items()
            if now - seen > GPS_WINDOW
        ]:
            del self._gps[hex_code]
        if not self._gps:
            return None
        poor_count = sum(1 for _, was_poor in self._gps.values() if was_poor)
        return round(100 * max(poor_count - 1, 0) / len(self._gps), 1)

    async def _async_fill_from_database(self, data: dict[str, Any]) -> dict[str, Any]:
        """Name the aircraft the decoder does not, from the downloaded table."""
        aircraft = [entry for entry in data["aircraft"] if isinstance(entry, dict)]
        if any("r" in entry or "t" in entry for entry in aircraft):
            self.decoder_has_database = True
        elif aircraft and self.decoder_has_database is None:
            self.decoder_has_database = False
        if self.database is None:
            return data
        self.database.async_refresh_if_due()
        # A ~ marks an address that is not an aircraft's own.
        unnamed = [
            str(entry["hex"]).lower()
            for entry in aircraft
            if "r" not in entry and "t" not in entry and entry.get("hex")
            if not str(entry["hex"]).startswith("~")
        ]
        if not unnamed:
            return data
        try:
            found = await self.hass.async_add_executor_job(
                self.database.lookup, unnamed
            )
        except (OSError, sqlite3.Error) as err:
            _LOGGER.debug("Could not read the aircraft database: %s", err)
            return data
        return {
            **data,
            "aircraft": [
                {**found.get(str(entry.get("hex", "")).lower(), {}), **entry}
                for entry in aircraft
            ],
        }

    def _track_passages(self, stats: AircraftStats) -> None:
        """Follow the aircraft crossing the radius, and announce new ones.

        From the nearby list, the circle on the map under the ceiling, the
        same one Aircraft overhead turns on for. Measured across the ground:
        through the air an airliner at cruise is never within the radius,
        not even straight overhead. On the ground is no passage, so taxiing
        traffic at a nearby field is left out.
        """
        now = dt_util.utcnow()
        radius = self.proximity_radius
        in_view: list[Passage] = []

        for summary in stats.nearby:
            if summary.on_ground:
                continue
            metres = summary.distance
            if metres is None or metres > radius:
                continue

            passage = self.passages.get(summary.hex)
            # The gap plus a poll: at the slowest interval polls are as far
            # apart as the gap, and every one would start a new passage.
            if passage is None or now - passage.last_seen > self.remembered():
                passage = Passage(
                    hex=summary.hex,
                    started_at=now,
                    last_seen=now,
                    closest=summary,
                    closest_distance=metres,
                    closest_at=now,
                    current=summary,
                    current_distance=metres,
                    peak_rssi=summary.rssi,
                )
                self.passages[summary.hex] = passage
                in_view.append(passage)
                self._announce(passage)
                continue

            in_view.append(passage)
            passage.last_seen = now
            passage.current = summary
            passage.current_distance = metres
            # Level across the ground, as when circling or descending over one
            # spot, the lower is the closer.
            if (metres, slant_distance(summary) or 0) < (
                passage.closest_distance,
                slant_distance(passage.closest) or 0,
            ):
                passage.closest = summary
                passage.closest_distance = metres
                passage.closest_at = now
            if summary.rssi is not None and (
                passage.peak_rssi is None or summary.rssi > passage.peak_rssi
            ):
                passage.peak_rssi = summary.rssi

        # The nearest seen this poll; one not seen now is not overhead.
        self.overhead = (
            min(in_view, key=lambda passage: passage.current_distance)
            if in_view
            else None
        )
        self.tracked_at = now

        # Forget passages gone longer than the gap.
        for hex_code in [
            hex_code
            for hex_code, passage in self.passages.items()
            if now - passage.last_seen > self.remembered()
        ]:
            del self.passages[hex_code]
        self.passage_log.note(passage_entry(passage) for passage in in_view)

    @callback
    def async_set_watched(self, watched: bool) -> None:
        """Poll at the watched pace while a card follows, and back after.

        From the next poll on: one asked for now would cross the sky the card
        is about to get.
        """
        if not self.client.aircraft_url or self._scan_interval is None:
            return
        interval = (
            min(self._scan_interval, WATCHED_SCAN_INTERVAL)
            if watched
            else self._scan_interval
        )
        if interval == self.update_interval:
            return
        self.update_interval = interval

    def remembered(self) -> timedelta:
        """Return how long a passage stays in memory after it was last seen.

        The gap, and the poll after it that forgets it: with a slow interval
        an aircraft is only known to be gone one poll after it went.
        """
        return PASSAGE_GAP + (self.update_interval or timedelta())

    def in_view(self, now: datetime) -> bool:
        """Return True while the last poll that followed the aircraft is recent.

        With the decoder gone that poll stays the last one, and what it saw
        is no longer up there.
        """
        return self.tracked_at is not None and now - self.tracked_at <= (
            self.remembered()
        )

    def last_passed(self, now: datetime) -> tuple[Passage, datetime] | None:
        """Return the aircraft that most recently came past, and when.

        Past means gone, or seen further away than it once was. When is its
        closest approach; for one that stayed longer than the gap after that
        and then left, the moment it was last seen. Measured against the
        clock rather than the last poll, so a memory polls no longer refresh
        still ages.
        """
        in_view = self.in_view(now)
        found: list[tuple[datetime, Passage]] = []
        for passage in self.passages.values():
            when = passage.closest_at
            if in_view and passage.last_seen == self.tracked_at:
                # Still in view: past once it is further off than it was, and
                # overhead rather than past when that was long ago.
                if passage.current_distance <= passage.closest_distance:
                    continue
                if now - when > PASSAGE_GAP:
                    continue
            elif now - passage.last_seen > self.remembered():
                # What the next poll will forget, or would have.
                continue
            elif passage.last_seen - when > PASSAGE_GAP:
                # It stayed; what is recent is that it left.
                when = passage.last_seen
            found.append((when, passage))

        if not found:
            return None
        # The latest, and of two on the same poll the one that came closer.
        when, passage = max(
            found, key=lambda item: (item[0], -item[1].closest_distance)
        )
        return passage, when

    def _coming(self, summary: AircraftSummary) -> bool:
        """Return True for one about to pass inside the radius and under the ceiling."""
        return (
            summary.approaching
            and summary.closest_passing_distance is not None
            and summary.closest_passing_distance <= self.proximity_radius
            and _under(summary, self.proximity_ceiling)
        )

    def _announce_approaching(self, stats: AircraftStats) -> None:
        """Fire an event for an aircraft that is about to come over.

        Only within the passage radius and ceiling, only after APPROACH_POLLS
        polls agree, and once per PASSAGE_GAP.
        """
        now = dt_util.utcnow()
        coming: set[str] = set()

        for summary in stats.heard:
            if not self._coming(summary):
                continue

            coming.add(summary.hex)
            if self._approaching.get(summary.hex, 0) + 1 < APPROACH_POLLS:
                self._approaching[summary.hex] = (
                    self._approaching.get(summary.hex, 0) + 1
                )
                continue
            self._approaching[summary.hex] = APPROACH_POLLS

            warned = self._warned.get(summary.hex)
            if warned is not None and now - warned <= PASSAGE_GAP:
                continue
            self._warned[summary.hex] = now
            self._fire(
                EVENT_AIRCRAFT_APPROACHING,
                {
                    **self._event_base(),
                    **aircraft_attributes(summary, include_distance=True),
                },
            )

        # One that stopped approaching starts counting again.
        for hex_code in set(self._approaching) - coming:
            del self._approaching[hex_code]
        for hex_code in [
            hex_code
            for hex_code, warned in self._warned.items()
            if now - warned > PASSAGE_GAP
        ]:
            del self._warned[hex_code]

    def _event_base(self) -> dict[str, Any]:
        """Name the station an event came from, its device for the activity log.

        The first poll runs before the entities register the device.
        """
        entry = self.config_entry
        device = dr.async_get(self.hass).async_get_or_create(
            config_entry_id=entry.entry_id,
            identifiers={(DOMAIN, entry.unique_id or entry.entry_id)},
        )
        return {
            "entry_id": entry.entry_id,
            "station": entry.title,
            "device_id": device.id,
        }

    def _announce_watched(self, stats: AircraftStats) -> None:
        """Fire an event as each watched aircraft comes into range and leaves it.

        Last seen rather than last announced, so one that stays in range for
        an hour is one flight. The gap plus a poll, or at the slowest interval
        every poll would look like a return.
        """
        now = dt_util.utcnow()
        for hex_code, (first, last, data) in list(self._announced.items()):
            if now - last <= self.remembered():
                continue
            del self._announced[hex_code]
            self._fire(
                EVENT_WATCHLIST_LOST,
                {**data, "duration": round((last - first).total_seconds())},
            )

        for match in stats.watched:
            known = self._announced.get(match.summary.hex)
            first = now if known is None else known[0]
            data = self._watch_data(match)
            self._announced[match.summary.hex] = (first, now, data)
            if known is None:
                self._fire(EVENT_WATCHLIST_MATCH, data)

    def _watch_data(self, match: WatchlistMatch) -> dict[str, Any]:
        """Describe a watched aircraft, as last seen, for an event."""
        return {
            **self._event_base(),
            "watching": match.entry.line,
            "matched_on": match.matched_on,
            "squawk": match.squawk,
            **aircraft_attributes(match.summary, include_distance=True),
        }

    def _announce_emergencies(self, stats: AircraftStats) -> None:
        """Fire an event for each aircraft in distress, at any distance or height.

        Once per flight, as the watchlist does. Only its start: an aircraft
        that leaves range cannot be told from one whose emergency is over.
        """
        now = dt_util.utcnow()
        for emergency in stats.emergencies:
            seen = self._distressed.get(emergency.hex)
            self._distressed[emergency.hex] = now
            if seen is not None and now - seen <= self.remembered():
                continue
            self._fire(
                EVENT_AIRCRAFT_EMERGENCY,
                {
                    **self._event_base(),
                    "reason": emergency.reason,
                    "squawk": emergency.squawk,
                    **aircraft_attributes(emergency.summary, include_distance=True),
                },
            )

        for hex_code in [
            hex_code
            for hex_code, seen in self._distressed.items()
            if now - seen > self.remembered()
        ]:
            del self._distressed[hex_code]

    def announce_record(
        self, record: str, holder: dict[str, Any], previous: dict[str, Any]
    ) -> None:
        """Fire the event for an aircraft that has set a record."""
        self._fire(
            EVENT_RECORD_BROKEN,
            {**self._event_base(), "record": record, **holder, "previous": previous},
        )

    def _announce(self, passage: Passage) -> None:
        """Fire the event for a passage that has just begun.

        Per aircraft, so a second arrival while one is overhead is not missed.
        """
        self._fire(
            EVENT_AIRCRAFT_PASSAGE,
            {
                **self._event_base(),
                **aircraft_attributes(passage.closest, include_distance=True),
                # Through the air; "distance" is across the ground.
                "slant_distance": kilometres(slant_distance(passage.closest)),
            },
        )

    async def _async_add_routes_and_photos(self, stats: AircraftStats) -> AircraftStats:
        """Ask for routes and photos at once: a poll waits for the slower only.

        For the aircraft an event or the card tells about: the nearby ones, the
        ones about to come over, and the watched ones, wherever they are.
        """
        wanted = self._worth_looking_up(stats)
        if not wanted:
            return stats
        if self.route_lookup is None or self.photo_lookup is None:
            routes, photos = await self._async_routes(wanted), {}
            if self.photo_lookup is not None:
                photos = await self._async_photos(wanted)
        else:
            routes, photos = await asyncio.gather(
                self._async_routes(wanted), self._async_photos(wanted)
            )
        if not routes and not photos:
            return stats

        def filled(summary: AircraftSummary) -> AircraftSummary:
            if (route := routes.get(summary.flight or "")) is not None:
                route = on_leg(route, summary.position, summary.track)
                summary = replace(summary, route=route)
            # Not under a PIA address: it is reused, so the photo could be of
            # another airframe.
            if not summary.pia and (photo := photos.get(summary.hex.lower())):
                summary = replace(summary, photo=photo)
            return summary

        return replace(
            stats,
            heard=tuple(filled(summary) for summary in stats.heard),
            nearby=tuple(filled(summary) for summary in stats.nearby),
            watched=tuple(
                replace(match, summary=filled(match.summary)) for match in stats.watched
            ),
        )

    def _worth_looking_up(self, stats: AircraftStats) -> list[AircraftSummary]:
        """Return the aircraft to look up, nearest concern first, each once."""
        found: dict[str, AircraftSummary] = {}
        for summary in (
            *stats.nearby,
            *(summary for summary in stats.heard if self._coming(summary)),
            *(match.summary for match in stats.watched),
        ):
            found.setdefault(summary.hex, summary)
        return list(found.values())

    async def _async_routes(
        self, wanted: list[AircraftSummary]
    ) -> dict[str, FlightRoute]:
        """Look up the routes of these aircraft; routeset caps how many at once."""
        if self.route_lookup is None:
            return {}
        flights = [
            FlightPosition(
                callsign=summary.flight,
                latitude=None if summary.position is None else summary.position[0],
                longitude=None if summary.position is None else summary.position[1],
            )
            for summary in wanted
            if summary.flight is not None
        ]
        if not flights:
            return {}
        return await self.route_lookup.async_resolve(flights)

    async def _async_photos(
        self, wanted: list[AircraftSummary]
    ) -> dict[str, AircraftPhoto]:
        """Look up photos of these aircraft."""
        if self.photo_lookup is None:
            return {}
        asked = [summary for summary in wanted if not summary.pia]
        if not asked:
            return {}
        return await self.photo_lookup.async_resolve(
            [summary.hex for summary in asked],
            {summary.hex: summary.registration for summary in asked},
        )

    async def _async_get_stats(self) -> ReceiverStats | None:
        """Fetch stats.json, tolerating a receiver that is not reachable."""
        if not self.client.stats_url:
            return None
        try:
            data = await self.client.async_get_stats()
        except AdsbStationError as err:
            # A missed read counts as no samples towards going silent.
            self._check_samples(None)
            self._stats_misses += 1
            previous = self.data.stats if self.data is not None else None
            if previous is not None and self._stats_misses <= MISSED_READS_TOLERATED:
                _LOGGER.debug(
                    "Missed a read of %s, keeping the last: %s",
                    self.client.stats_url,
                    err,
                )
                return previous
            if not self._stats_out:
                self._stats_out = True
                _LOGGER.warning(
                    "Could not read %s: %s. The reception statistics become "
                    "unavailable until the receiver answers again",
                    self.client.stats_url,
                    err,
                )
            return None

        if self._stats_out:
            self._stats_out = False
            _LOGGER.info("%s can be read again", self.client.stats_url)
        self._stats_misses = 0

        self._check_samples(data)
        self._check_tuner(data)
        self._note_new_features(data)
        return self._build_receiver_stats(data)

    def _note_new_features(self, data: dict[str, Any]) -> None:
        """Take on what an upgraded decoder reports now, without a reconfigure.

        Only adding: a field missing from one quiet minute is no reason to drop
        its sensor. Not while setting up, before the reload listener is there.
        """
        entry = self.config_entry
        if entry.state is not ConfigEntryState.LOADED:
            return
        known = set(entry.data.get(CONF_RECEIVER_FEATURES) or ())
        if not (new := set(stats_features(data)) - known):
            return
        _LOGGER.info(
            "%s reports %s now; adding the sensors for it",
            self.client.stats_url,
            ", ".join(sorted(new)),
        )
        # The update listener reloads the entry, which creates the sensors.
        self.hass.config_entries.async_update_entry(
            entry, data={**entry.data, CONF_RECEIVER_FEATURES: sorted(known | new)}
        )

    def _check_tuner(self, data: dict[str, Any]) -> None:
        """Raise a repair while readsb says the dongle's tuner is a bad one.

        It knows the FC0012, FC0013 and FC2580 receive 1090 MHz badly. The
        flag goes with the dongle.
        """
        entry = self.config_entry
        issue_id = f"{ISSUE_BAD_TUNER}_{entry.entry_id}"
        if data.get("bad_tuner") is not True:
            ir.async_delete_issue(self.hass, DOMAIN, issue_id)
            return
        ir.async_create_issue(
            self.hass,
            DOMAIN,
            issue_id,
            is_fixable=False,
            severity=ir.IssueSeverity.WARNING,
            translation_key=ISSUE_BAD_TUNER,
            translation_placeholders={"station": entry.title},
        )

    async def _async_read_receiver(self) -> None:
        """Read receiver.json once: the antenna position and the decoder version.

        Neither changes while the decoder runs. A failed request gets a few
        more tries before falling back to the home location until a reload.
        """
        if self._receiver_reads_left <= 0:
            return
        self._receiver_reads_left -= 1
        try:
            data = await self.client.async_get_receiver()
        except AdsbStationError as err:
            if self._receiver_reads_left > 0:
                _LOGGER.debug("Could not read receiver.json: %s. Trying again", err)
            else:
                _LOGGER.warning(
                    "Could not read receiver.json in %s attempts: %s. Range is "
                    "measured from the Home Assistant home location instead of "
                    "from the antenna, and will be until this entry is reloaded",
                    RECEIVER_READ_ATTEMPTS,
                    err,
                )
            return

        self._receiver_reads_left = 0
        self._has_outline = data.get("outlineJson") is True
        # Where the antenna is stays out: diagnostics get pasted in public.
        self.receiver_info = {
            key: value
            for key, value in data.items()
            if key not in ("lat", "lon", "alt_m_amsl")
            and isinstance(value, bool | int | float | str)
        }

        # Without a feeder, this names the decoder on the device page.
        version = _as_text(data.get("version"))
        if version is not None and version != UNSET_RECEIVER_VERSION:
            self.receiver_version = version

        position = _position({"lat": data.get("lat"), "lon": data.get("lon")})
        # No coordinates (fr24feed's fork) or 0,0 (unconfigured): use home.
        if position is None or position == (0.0, 0.0):
            _LOGGER.debug(
                "receiver.json has no usable position; measuring range from the "
                "Home Assistant home location instead"
            )
            return

        self._antenna = position
        _LOGGER.debug("Measuring range from the receiver position in receiver.json")

    async def _async_read_outline(self) -> None:
        """Read the last day's coverage shape, now and then, keeping the last."""
        now = dt_util.utcnow()
        if not self._has_outline or (
            self._outline_at is not None and now - self._outline_at < OUTLINE_INTERVAL
        ):
            return
        self._outline_at = now
        try:
            data = await self.client.async_get_outline()
        except AdsbStationError as err:
            _LOGGER.debug("Could not read outline.json: %s", err)
            return
        day = (data.get("actualRange") or {}).get("last24h") or {}
        points = [
            position
            for point in day.get("points") or []
            if isinstance(point, list)
            and len(point) >= 2
            and (position := _position({"lat": point[0], "lon": point[1]}))
        ]
        self.outline = points or None

    def _build_aircraft_stats(self, data: dict[str, Any]) -> AircraftStats:
        """Turn a raw aircraft.json document into the figures we expose.

        Aircraft not heard for a moment still count: their range was really
        reached, and the count then matches the decoder's own map.
        """
        aircraft: list[dict[str, Any]] = [
            entry for entry in data["aircraft"] if isinstance(entry, dict)
        ]
        origin_latitude, origin_longitude = self.origin
        radius = self.proximity_radius
        ceiling = self.proximity_ceiling

        with_position = 0
        # Each record keeps the plain number it won on, so comparisons stay typed.
        closest: AircraftSummary | None = None
        closest_metres: float | None = None
        furthest: AircraftSummary | None = None
        furthest_metres: float | None = None
        highest: AircraftSummary | None = None
        highest_feet: float | None = None
        fastest: AircraftSummary | None = None
        fastest_knots: float | None = None
        nearby: list[AircraftSummary] = []
        heard: list[AircraftSummary] = []
        watched: list[WatchlistMatch] = []
        by_sector: dict[str, AircraftSummary] = {}
        sector_metres: dict[str, float] = {}
        emergencies: list[EmergencyAircraft] = []

        for entry in aircraft:
            metres: float | None = None
            if (position := _position(entry)) is not None:
                metres = distance(origin_latitude, origin_longitude, *position)
                # An unbelievable position is dropped; the aircraft still counts.
                if metres is not None and not _is_believable(
                    metres, altitude := _altitude(entry)
                ):
                    _LOGGER.debug(
                        "Ignoring the position of %s: %.0f km is further than "
                        "line of sight allows at %s feet",
                        entry.get("hex"),
                        metres / 1000,
                        altitude,
                    )
                    metres = None
                if metres is None:
                    position = None
                else:
                    with_position += 1

            bearing = (
                None
                if position is None
                else _bearing(origin_latitude, origin_longitude, *position)
            )
            summary = _summarise(entry, metres, position, self.reference, bearing)
            if (approach := approach_of(self.origin, summary)) is not None:
                passing, seconds = approach
                if seconds <= APPROACH_HORIZON.total_seconds():
                    summary = replace(
                        summary,
                        approaching=True,
                        closest_passing_distance=passing,
                        seconds_to_closest=seconds,
                    )
            heard.append(summary)

            if (reason := _emergency_reason(entry)) is not None:
                emergencies.append(
                    EmergencyAircraft(
                        hex=str(entry.get("hex", "")),
                        flight=_as_text(entry.get("flight")),
                        squawk=_as_text(entry.get("squawk")),
                        reason=reason,
                        summary=summary,
                    )
                )

            # First matching line wins, so one aircraft is one match.
            squawk = _as_text(entry.get("squawk")) or ""
            for line in self.watchlist:
                if (field := _matches(line, summary, squawk)) is not None:
                    watched.append(
                        WatchlistMatch(
                            entry=line,
                            matched_on=field,
                            summary=summary,
                            squawk=squawk or None,
                        )
                    )
                    break

            # These two include aircraft without a position.
            if summary.altitude is not None and (
                highest_feet is None or summary.altitude > highest_feet
            ):
                highest, highest_feet = summary, summary.altitude
            if summary.speed is not None and (
                fastest_knots is None or summary.speed > fastest_knots
            ):
                fastest, fastest_knots = summary, summary.speed

            if metres is None or position is None or bearing is None:
                continue
            if furthest_metres is None or metres > furthest_metres:
                furthest, furthest_metres = summary, metres
            if closest_metres is None or metres < closest_metres:
                closest, closest_metres = summary, metres
            # The ceiling applies to nearby only, not to reception figures or
            # emergencies; do not move it up.
            if metres <= radius and _under(summary, ceiling):
                nearby.append(summary)

            sector = sector_of(bearing)
            if sector not in sector_metres or metres > sector_metres[sector]:
                by_sector[sector], sector_metres[sector] = summary, metres

        nearby.sort(key=lambda item: item.distance or 0.0)
        now = _as_float(data.get("now"))

        return AircraftStats(
            total=len(aircraft),
            with_position=with_position,
            messages=_as_int(data.get("messages")),
            # Filled in by _count_messages.
            message_rate=None,
            updated=None if now is None else dt_util.utc_from_timestamp(now),
            closest=closest,
            furthest=furthest,
            highest=highest,
            fastest=fastest,
            nearby=tuple(nearby),
            heard=tuple(heard),
            by_sector=by_sector,
            emergencies=tuple(emergencies),
            watched=tuple(watched),
        )

    def _take_message_rate(
        self, messages: int | None, now: float | None
    ) -> float | None:
        """Return the messages per second since the previous poll.

        Consumes the held sample, so call it once per poll.
        """
        if messages is None or now is None:
            return None

        previous = self._previous_messages
        self._previous_messages = (messages, now)
        if previous is None:
            return None

        previous_messages, previous_now = previous
        elapsed = now - previous_now
        # Time or count going backwards means the receiver restarted.
        if elapsed <= 0 or messages < previous_messages:
            return None
        return (messages - previous_messages) / elapsed

    def _build_receiver_stats(self, data: dict[str, Any]) -> ReceiverStats:
        """Turn a raw stats.json document into the figures we expose."""
        period, window = self._pick_period(data)
        local = window.get("local")
        local = local if isinstance(local, dict) else {}

        signal = _as_float(local.get("signal"))
        noise = _as_float(local.get("noise"))
        tracks = window.get("tracks")
        tracks = tracks if isinstance(tracks, dict) else {}

        return ReceiverStats(
            period=period,
            signal=signal,
            noise=noise,
            signal_to_noise=None if signal is None or noise is None else signal - noise,
            peak_signal=_as_float(local.get("peak_signal")),
            strong_signals=_as_int(local.get("strong_signals")),
            samples_dropped=_as_int(local.get("samples_dropped")),
            accepted=_accepted(local.get("accepted")),
            tracks=_as_int(tracks.get("all")),
            single_message_tracks=_as_int(tracks.get("single_message")),
            demodulator_load=_demodulator_load(window),
            # readsb reports the gain once for the document, not per window.
            gain=read_gain(window, data),
            error_rate=_error_rate(local),
            aircraft_by_type=_aircraft_by_type(data),
            frequency_error=_as_float(data.get("estimated_ppm")),
            positions_decoded=_positions(window, ("global_ok", "local_ok")),
            positions_rejected=_positions(
                window, ("global_bad", "global_range", "global_speed")
            ),
            started=_started(data.get("total")),
        )

    @staticmethod
    def _pick_period(data: dict[str, Any]) -> tuple[str, dict[str, Any]]:
        """Return the shortest window that actually measured a signal."""
        fallback: tuple[str, dict[str, Any]] = ("last1min", {})
        for name in STATS_PERIODS:
            window = data.get(name)
            if not isinstance(window, dict):
                continue
            if not fallback[1]:
                fallback = (name, window)
            local = window.get("local")
            if isinstance(local, dict) and local.get("signal") is not None:
                return name, window
        return fallback


def _accepted(value: Any) -> int | None:
    """Return the accepted message count, summed over error-correction levels."""
    if isinstance(value, list):
        counts = [_as_int(item) for item in value]
        return sum(count for count in counts if count is not None)
    return _as_int(value)


def _error_rate(local: dict[str, Any]) -> float | None:
    """Return the share of Mode S messages that failed to decode, in percent.

    None for a minute without messages, rather than a misleading zero.
    """
    total = _as_int(local.get("modes"))
    bad = _as_int(local.get("bad"))
    if total is None or bad is None or total <= 0:
        return None
    return bad / total * 100


def _aircraft_by_type(data: dict[str, Any]) -> dict[str, int]:
    """Return how the decoder came to know about the aircraft it tracks."""
    counts = data.get("aircraft_count_by_type")
    if not isinstance(counts, dict):
        return {}
    grouped: dict[str, int] = {}
    for group, keys in AIRCRAFT_TYPE_GROUPS.items():
        values = [_as_int(counts.get(key)) for key in keys]
        grouped[group] = sum(value for value in values if value is not None)
    return grouped


def _positions(window: dict[str, Any], keys: tuple[str, ...]) -> int | None:
    """Return a sum of position counters out of a window's cpr block."""
    cpr = window.get("cpr")
    if not isinstance(cpr, dict):
        return None
    values = [_as_int(cpr.get(key)) for key in keys]
    present = [value for value in values if value is not None]
    return sum(present) if present else None


def _demodulator_load(window: dict[str, Any]) -> float | None:
    """Return how much of the window dump1090 spent on the CPU, in percent."""
    cpu = window.get("cpu")
    if not isinstance(cpu, dict):
        return None
    start = _as_float(window.get("start"))
    end = _as_float(window.get("end"))
    if start is None or end is None or end <= start:
        return None

    # The counters are milliseconds of CPU time inside a window of seconds.
    spent = [_as_float(cpu.get(key)) for key in ("demod", "reader", "background")]
    used = sum(value for value in spent if value is not None)
    return used / ((end - start) * 1000) * 100
