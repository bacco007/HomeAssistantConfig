"""BOM data collector for the bom.gov.au website API.

The collector fetches the website API's endpoints and reshapes each response,
through the pure transforms in :mod:`helpers`, into the ``{"metadata": ...,
"data": ...}`` envelopes the rest of the integration consumes. It resolves a
location to BOM's four identifiers (place id, forecast grid cell, observation
station number and area codes) once, in the config flow, and polls the data
endpoints with them thereafter.
"""
from __future__ import annotations

import asyncio
import copy
import logging
import time
from datetime import datetime, timezone
from typing import Any

import aiohttp

from .const import (
    STATION_FILTER,
    STATION_FILTER_TEMPERATURE,
    STATION_FILTER_TEMPERATURE_CAPABILITY,
    URL_ASTRO,
    URL_AUTOCOMPLETE,
    URL_BASE,
    URL_DAILY,
    URL_HOURLY,
    URL_OBSERVATIONS,
    URL_PLACE_DETAILS,
    URL_PLACE_SEARCH,
    URL_TEXTS,
    URL_THREE_HOURLY,
    URL_WARNINGS,
    USER_AGENT,
)
from .helpers import (
    build_daily,
    build_hourly,
    build_observations,
    build_warnings,
)

_LOGGER = logging.getLogger(__name__)

MAX_RETRIES = 3
RETRY_DELAY_BASE = 2  # seconds
MAX_CACHE_AGE = 86400  # 24 hours in seconds

HEADERS = {"User-Agent": USER_AGENT, "Accept": "application/json"}


def _now_iso() -> str:
    """Return the current UTC time as an ISO 8601 string with a Z suffix."""
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _looks_like_block(status: int, body: str) -> bool:
    """True when a non-200 body is Akamai's HTML block page rather than JSON.

    api.bom.gov.au answers an unrecognised User-Agent with an HTML "no scraping"
    page and a 4xx/404 status (NEW_API.md §1). That is a bot block, not a data
    error, and is worth logging distinctly.
    """
    if status == 200:
        return False
    head = body.lstrip()[:200].lower()
    return head.startswith("<!doctype html") or head.startswith("<html") or "<head" in head


def _place_identifiers(
    place: dict[str, Any],
    grid: dict[str, Any],
    latitude: Any,
    longitude: Any,
) -> dict[str, Any]:
    """Assemble the collector's identifiers from a ``place`` object and grid cell."""
    hierarchy = place.get("location_hierarchy") or {}

    def aac(key: str) -> str | None:
        value = hierarchy.get(key)
        if isinstance(value, list):
            value = value[0] if value else None
        if isinstance(value, dict):
            return value.get("aac") or None
        return None

    # Text/fire-danger area codes, de-duplicated, order preserved. The town code
    # carries the precis and extended text; the fire-district code carries the
    # fire-danger rating; the public-district code is a fallback for both.
    aacs: list[str] = []
    for key in ("precis_fcst", "locality_fcst", "public_district", "fire_district"):
        code = aac(key)
        if code and code not in aacs:
            aacs.append(code)

    nearest = hierarchy.get("nearest") or {}
    is_station = nearest.get("type") == "bom_stn"
    station = nearest.get("id") if is_station else None

    # Candidate stations for the picker: nearest first (the API omits it from
    # nearby[]), deduped by id. Transient; never persisted.
    nearby: list[dict[str, Any]] = []
    seen: set[str] = set()
    for candidate in ([nearest] if is_station else []) + (hierarchy.get("nearby") or []):
        if not isinstance(candidate, dict) or candidate.get("type") != "bom_stn":
            continue
        cid = candidate.get("id")
        if cid is None:
            continue
        cid = str(cid)
        if cid in seen:
            continue
        seen.add(cid)
        nearby.append(
            {"id": cid, "name": candidate.get("name"), "distance": candidate.get("distance")}
        )

    return {
        "place_id": place.get("id"),
        "name": place.get("name"),
        "latitude": latitude,
        "longitude": longitude,
        "timezone": place.get("timezone"),
        "grid_x": grid.get("x"),
        "grid_y": grid.get("y"),
        "station": str(station) if station is not None else None,
        "station_name": nearest.get("name") if is_station else None,
        "aacs": aacs,
        "nearby": nearby,
    }


def identifiers_from_details(details: dict[str, Any]) -> dict[str, Any]:
    """Extract the identifiers the collector needs from a place-details response.

    Returns the forecast grid cell, nearest observation station number, the area
    codes used for worded text and fire danger, plus coordinate, timezone and
    name. See NEW_API.md §3.2.
    """
    place = (details or {}).get("place") or {}
    grid = (place.get("gridcells") or {}).get("forecast") or {}
    coordinate = place.get("coordinate") or {}
    return _place_identifiers(
        place, grid, coordinate.get("latitude"), coordinate.get("longitude")
    )


def identifiers_from_search(
    search: dict[str, Any], latitude: float, longitude: float
) -> dict[str, Any]:
    """Extract identifiers from a ``places/search`` by-coordinate response.

    The grid cell comes from ``coordinate_information`` (the exact point's cell,
    not the matched place's) and the user's own coordinate is kept. NEW_API.md §3.3.
    """
    place = (search or {}).get("place") or {}
    coord_info = (search or {}).get("coordinate_information") or {}
    grid = (coord_info.get("gridcells") or {}).get("forecast") or (
        place.get("gridcells") or {}
    ).get("forecast") or {}
    identifiers = _place_identifiers(place, grid, latitude, longitude)
    if not identifiers.get("timezone"):
        identifiers["timezone"] = coord_info.get("timezone")
    return identifiers


async def _get_json(session: aiohttp.ClientSession, url: str, params: Any = None) -> Any:
    """GET a URL and return parsed JSON, or None on any non-200 or parse error."""
    try:
        async with session.get(url, params=params, headers=HEADERS) as response:
            body = await response.text()
            if response.status != 200:
                if _looks_like_block(response.status, body):
                    _LOGGER.warning(
                        "BOM API request to %s was blocked (status %s, HTML body)",
                        url,
                        response.status,
                    )
                else:
                    _LOGGER.warning(
                        "Error requesting BOM API data from %s: %s", url, response.status
                    )
                return None
            try:
                return await response.json(content_type=None)
            except (aiohttp.ContentTypeError, ValueError) as err:
                _LOGGER.warning("Unparsable JSON from %s: %s", url, err)
                return None
    except (aiohttp.ClientError, asyncio.TimeoutError) as err:
        raise err


async def search_locations(
    session: aiohttp.ClientSession, query: str, limit: int = 5
) -> list[dict[str, Any]]:
    """Return autocomplete candidates for a town, suburb or postcode."""
    params = {
        "name": query,
        "limit": str(limit),
        "website-sort": "true",
        "include-states": "false",
        "include-districts": "false",
    }
    data = await _get_json(session, URL_BASE + URL_AUTOCOMPLETE, params)
    if not isinstance(data, dict):
        return []
    # Only places can be resolved to the full identifier set; drop stations and
    # districts that autocomplete may return.
    return [
        candidate
        for candidate in data.get("candidates") or []
        if isinstance(candidate, dict) and candidate.get("type") == "place"
    ]


async def _fetch_details(
    session: aiohttp.ClientSession,
    place_type: str,
    place_id: str,
    *,
    station_filter: str = STATION_FILTER,
) -> dict[str, Any] | None:
    """GET place details, restricting the nearby stations to ``station_filter``.

    The filter is honoured only on this endpoint.
    """
    url = URL_BASE + URL_PLACE_DETAILS.format(place_type=place_type, place_id=place_id)
    params = {
        "filter": station_filter,
        "radius": "100000",
        "nearby_limit": "10",
    }
    details = await _get_json(session, url, params)
    return details if isinstance(details, dict) and "place" in details else None


async def resolve_place(
    session: aiohttp.ClientSession, place_id: str
) -> dict[str, Any] | None:
    """Fetch a place's details and extract the collector's identifiers.

    Prefers the nearest temperature-capable station, falling back to the nearest
    of any kind when none is in range so wind, rain and humidity still populate.
    """
    details = await _fetch_details(
        session, "place", place_id, station_filter=STATION_FILTER_TEMPERATURE
    )
    if details is None:
        return None
    identifiers = identifiers_from_details(details)
    if identifiers.get("station") is None:
        fallback = await _fetch_details(session, "place", place_id)
        if fallback is not None:
            identifiers = identifiers_from_details(fallback)
    return identifiers


async def resolve_stations(
    session: aiohttp.ClientSession, place_id: str
) -> dict[str, Any] | None:
    """Return nearby stations flagged by temperature capability, for the picker.

    Fetches three lists concurrently: every station type, temperature-capable at any
    elevation, and temperature-capable within the elevation band. Each candidate
    carries a ``temperature`` bool from the capability list, so the asterisk means
    "reports air temperature" regardless of elevation. ``auto_station`` comes from
    the banded list - the default the integration picks on its own.
    """
    plain, capability, banded = await asyncio.gather(
        _fetch_details(session, "place", place_id),
        _fetch_details(
            session, "place", place_id,
            station_filter=STATION_FILTER_TEMPERATURE_CAPABILITY,
        ),
        _fetch_details(
            session, "place", place_id, station_filter=STATION_FILTER_TEMPERATURE
        ),
    )
    if plain is None and capability is None and banded is None:
        return None

    capability_src = identifiers_from_details(capability) if capability else {}
    banded_src = identifiers_from_details(banded) if banded else {}
    # Every station in either temperature query reports air temperature.
    temperature_ids = {
        c["id"]
        for src in (capability_src, banded_src)
        for c in (src.get("nearby") or [])
    }

    candidates: list[dict[str, Any]] = []
    seen: set[str] = set()
    # Plain list first (closest of any type), then temperature-capable stations
    # beyond the plain cut-off so the auto default stays selectable.
    for source in (
        identifiers_from_details(plain) if plain else {},
        capability_src,
        banded_src,
    ):
        for candidate in source.get("nearby") or []:
            if candidate["id"] in seen:
                continue
            seen.add(candidate["id"])
            candidates.append({**candidate, "temperature": candidate["id"] in temperature_ids})

    candidates.sort(key=lambda c: c.get("distance") or 0)
    return {"candidates": candidates, "auto_station": banded_src.get("station")}


async def resolve_coordinate(
    session: aiohttp.ClientSession, latitude: float, longitude: float
) -> dict[str, Any] | None:
    """Resolve a coordinate to the collector's identifiers.

    The ``coordinate`` value is ``longitude,latitude`` in literal double quotes,
    sent at full precision. NEW_API.md §3.3. The search endpoint rejects the
    capability filter, so the grid cell, area codes and place id come from the
    search response and a details follow-up upgrades the station to the nearest
    temperature-capable one.
    """
    url = URL_BASE + URL_PLACE_SEARCH
    params = {
        "coordinate": f'"{longitude},{latitude}"',
        "filter": STATION_FILTER,
        "radius": "100000",
        "nearby_limit": "10",
        "website-sort": "true",
    }
    search = await _get_json(session, url, params)
    if not isinstance(search, dict) or "place" not in search:
        return None
    identifiers = identifiers_from_search(search, latitude, longitude)

    place = search.get("place") or {}
    place_id = place.get("id")
    place_type = place.get("type") or "place"
    if place_id:
        details = await _fetch_details(
            session, place_type, place_id, station_filter=STATION_FILTER_TEMPERATURE
        )
        if details is not None:
            upgraded = identifiers_from_details(details)
            # Keep the search station when no temperature-capable one is in range.
            if upgraded.get("station") is not None:
                identifiers["station"] = upgraded["station"]
                identifiers["station_name"] = upgraded.get("station_name")
    return identifiers


class Collector:
    """Fetches and reshapes the bom.gov.au website API for one location."""

    def __init__(
        self,
        session: aiohttp.ClientSession,
        *,
        latitude: float,
        longitude: float,
        name: str | None = None,
        timezone: str | None = None,
        place_id: str | None = None,
        grid_x: int | None = None,
        grid_y: int | None = None,
        station: str | None = None,
        aacs: list[str] | None = None,
    ) -> None:
        """Init collector.

        Args:
            session: Shared aiohttp session, owned by the caller. The collector
                never closes it.
            latitude/longitude: The location's coordinate.
            name/timezone: Display name and IANA timezone, from place resolution.
                A missing timezone is backfilled from the forecast response.
            place_id: BOM place id, for reference.
            grid_x/grid_y: BOM forecast grid cell. Forecasts are skipped when
                absent (an entry whose coordinate has not yet been resolved).
            station: BOM observation station number. Observations are skipped
                when absent (forecast-only setups).
            aacs: Area codes for the worded forecast and fire-danger texts.
        """
        self._session = session
        self.latitude = latitude
        self.longitude = longitude
        self.name = name
        self.timezone = timezone
        self.place_id = place_id
        self.grid_x = grid_x
        self.grid_y = grid_y
        self.station = station
        self.aacs = aacs or []

        # A stable key for the HA Store and the device, independent of the old
        # geohash. Prefer the place id; fall back to the coordinate.
        self.location_key = place_id or f"{latitude}_{longitude}"

        self.locations_data: dict[str, Any] | None = None
        self.observations_data: dict[str, Any] | None = None
        self.daily_forecasts_data: dict[str, Any] | None = None
        self.hourly_forecasts_data: dict[str, Any] | None = None
        self.warnings_data: dict[str, Any] | None = None

        self._last_issue_time: dict[str, datetime] = {}
        self._cache: dict[str, dict[str, Any]] = {
            key: {"data": None, "timestamp": 0}
            for key in ("observations", "daily", "hourly", "three_hourly", "texts", "astro", "warnings")
        }

    # -- Fetching -----------------------------------------------------------

    @staticmethod
    def _issue_time(cache_key: str, data: Any) -> datetime | None:
        """Return a raw response's issue time for the stale-response guard."""
        if not isinstance(data, dict):
            return None
        if cache_key == "observations":
            raw = (data.get("obs") or {}).get("datetime_utc")
        else:
            raw = (data.get("meta") or {}).get("issue_time_utc")
        if not raw:
            return None
        try:
            return datetime.fromisoformat(raw.replace("Z", "+00:00"))
        except (AttributeError, ValueError):
            return None

    async def _fetch(self, url: str, cache_key: str, params: Any = None) -> Any:
        """Fetch a data endpoint with retries, a stale guard and a cache fallback.

        A successful response is cached (a pristine deep copy) and returned.
        When the CDN serves a variant older than one already processed it is
        discarded in favour of the cache. When BOM is unreachable the last good
        response is replayed, up to 24 hours old, so entities degrade rather
        than blank out.
        """
        for attempt in range(MAX_RETRIES):
            try:
                data = await _get_json(self._session, url, params)
            except (aiohttp.ClientError, asyncio.TimeoutError) as err:
                wait = RETRY_DELAY_BASE ** attempt
                _LOGGER.warning(
                    "Attempt %s/%s for %s failed: %s", attempt + 1, MAX_RETRIES, cache_key, err
                )
                if attempt < MAX_RETRIES - 1:
                    await asyncio.sleep(wait)
                continue

            if data is None:
                # A non-200 or unparsable body; retrying rarely helps for a
                # block, but a transient gateway error may clear.
                continue

            issued = self._issue_time(cache_key, data)
            previous = self._last_issue_time.get(cache_key)
            if issued is not None and previous is not None and issued < previous:
                _LOGGER.debug(
                    "Discarding stale %s response issued %s (already have %s)",
                    cache_key,
                    issued,
                    previous,
                )
                cached = self._cache[cache_key]["data"]
                return copy.deepcopy(cached) if cached is not None else None
            if issued is not None:
                self._last_issue_time[cache_key] = issued

            self._cache[cache_key]["data"] = copy.deepcopy(data)
            self._cache[cache_key]["timestamp"] = time.time()
            return data

        cached = self._cache[cache_key]["data"]
        if cached is not None:
            age = time.time() - self._cache[cache_key]["timestamp"]
            if age <= MAX_CACHE_AGE:
                _LOGGER.info(
                    "Returning cached %s data from %s minutes ago", cache_key, int(age / 60)
                )
                return copy.deepcopy(cached)
            _LOGGER.warning("Cached %s data is older than 24 hours; discarding", cache_key)
        else:
            _LOGGER.error("No cached %s data available", cache_key)
        return None

    # -- Public API ---------------------------------------------------------

    async def get_locations_data(self) -> None:
        """Populate locations_data from the resolved place.

        Kept for the config flow's validity check. There is no per-cycle
        locations fetch any more: the identifiers are resolved once, up front.
        """
        self.locations_data = {
            "data": {"name": self.name, "timezone": self.timezone},
            "metadata": {"response_timestamp": _now_iso()},
        }

    def _set_timezone(self, tz: str | None) -> None:
        """Adopt a timezone discovered in a forecast response when none is known."""
        if tz and not self.timezone:
            self.timezone = tz
            if self.locations_data and "data" in self.locations_data:
                self.locations_data["data"]["timezone"] = tz

    async def async_raw_observations(self) -> Any:
        """Return the station's raw, uncached ``/observations/latest``."""
        if not self.station:
            return None
        return await _get_json(
            self._session,
            URL_BASE + URL_OBSERVATIONS.format(station=self.station),
            {"include_qc_results": "false"},
        )

    async def async_update(self) -> None:
        """Refresh every dataset on the collector."""
        try:
            if self.locations_data is None:
                await self.get_locations_data()

            response_timestamp = _now_iso()

            # Observations, when a station was resolved.
            if self.station:
                raw = await self._fetch(
                    URL_BASE + URL_OBSERVATIONS.format(station=self.station),
                    "observations",
                    {"include_qc_results": "false"},
                )
                if raw is not None:
                    self.observations_data = build_observations(raw, response_timestamp)

            tz_param = self.timezone or "Australia/Sydney"
            has_grid = self.grid_x is not None and self.grid_y is not None

            # Daily forecast, merged with worded texts and sun times. The grid
            # cell is absent only for an entry whose coordinate has not yet been
            # resolved; it resolves on the next reload.
            daily_raw = None
            if has_grid:
                daily_raw = await self._fetch(
                    URL_BASE + URL_DAILY.format(x=self.grid_x, y=self.grid_y),
                    "daily",
                    {"timezone": tz_param},
                )
                if isinstance(daily_raw, dict):
                    self._set_timezone((daily_raw.get("meta") or {}).get("local_timezone"))
                    tz_param = self.timezone or tz_param

            texts_raw = None
            if self.aacs:
                texts_raw = await self._fetch(
                    URL_BASE + URL_TEXTS,
                    "texts",
                    [("aac", aac) for aac in self.aacs] + [("timezone", tz_param)],
                )

            astro_raw = await self._fetch(
                URL_BASE + URL_ASTRO.format(longitude=self.longitude, latitude=self.latitude),
                "astro",
            )

            # Hourly forecast: 1-hourly joined with 3-hourly. Built before the
            # daily forecast, which derives its peak daytime wind from it.
            hourly_raw = None
            three_hourly_raw = None
            if has_grid:
                hourly_raw = await self._fetch(
                    URL_BASE + URL_HOURLY.format(x=self.grid_x, y=self.grid_y),
                    "hourly",
                    {"timezone": tz_param},
                )
                three_hourly_raw = await self._fetch(
                    URL_BASE + URL_THREE_HOURLY.format(x=self.grid_x, y=self.grid_y),
                    "three_hourly",
                    {"timezone": tz_param},
                )
            if hourly_raw is not None:
                self.hourly_forecasts_data = build_hourly(
                    hourly_raw, three_hourly_raw, astro_raw, response_timestamp
                )

            if daily_raw is not None:
                hourly_entries = (
                    self.hourly_forecasts_data.get("data")
                    if self.hourly_forecasts_data
                    else None
                )
                self.daily_forecasts_data = build_daily(
                    daily_raw,
                    texts_raw,
                    astro_raw,
                    response_timestamp,
                    hourly_entries,
                    tz_param,
                )

            # Warnings for the coordinate. The endpoint rejects more than two
            # decimal places on either ordinate (longitude,latitude).
            warnings_raw = await self._fetch(
                URL_BASE + URL_WARNINGS,
                "warnings",
                {
                    "area_type": "coordinate",
                    "area_code": f"{round(self.longitude, 2)},{round(self.latitude, 2)}",
                },
            )
            if warnings_raw is not None:
                self.warnings_data = build_warnings(warnings_raw, response_timestamp)

        except Exception as err:  # noqa: BLE001 - keep cached data on any error
            _LOGGER.error("Unexpected error during async_update: %s", err)
