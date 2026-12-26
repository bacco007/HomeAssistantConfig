"""Helpers for PyBoM.

Besides the rain-event helpers used by the sensors, this module holds the pure
functions that translate the bom.gov.au website API's responses into the
internal shapes the rest of the integration consumes (the ``{"metadata": ...,
"data": ...}`` envelopes the old geohash API produced). Keeping them here, free
of Home Assistant and aiohttp, makes them testable against captured responses.
"""
from __future__ import annotations

import math
import re
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Any
from zoneinfo import ZoneInfo

from .const import (
    FIRE_DANGER_COLOURS,
    MAP_MDI_ICON,
    apply_day_night,
    icon_descriptor,
    uv_category,
)

# BOM's rain forecast resolves to 3-hour blocks, aligned to UTC.
RAIN_CHUNK_HOURS = 3

# Wind speeds come as metres per second; the integration exposes km/h and knots.
_MPS_TO_KMH = 3.6
_MPS_TO_KNOTS = 1.9438445


@dataclass(frozen=True)
class RainChunk:
    """One 3-hourly block of BOM's rain forecast.

    ``at_least`` and ``up_to`` are BOM's rain amount range in mm: the amounts
    with a 50% and a 25% chance of being exceeded.
    """

    start: datetime
    end: datetime
    chance: int | float | None
    at_least: int | float | None
    up_to: int | float | None
    condition: str | None


def _number(value: Any) -> int | float | None:
    """Return the value if it is a number, otherwise None."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    return value


def _station_id(value: Any) -> str | None:
    """Return the station number as a string, or None."""
    return None if value is None else str(value)


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Great-circle distance in kilometres between two coordinates."""
    radius = 6371.0088
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * radius * math.asin(math.sqrt(a))


def _chunk_end(hour: dict[str, Any]) -> datetime | None:
    """Return when the 3-hourly block an hourly entry belongs to ends.

    ``next_three_hourly_forecast_period`` carries it. Older responses put a word
    such as "tonight" there instead, so when it is not a timestamp the block is
    worked out from the entry's own time, blocks being aligned to UTC.
    """
    try:
        return parse_iso_datetime(hour.get("next_three_hourly_forecast_period"))
    except ValueError:
        pass
    try:
        time = parse_iso_datetime(hour.get("time")).astimezone(timezone.utc)
    except ValueError:
        return None
    start = time.replace(
        hour=time.hour - time.hour % RAIN_CHUNK_HOURS, minute=0, second=0, microsecond=0
    )
    return start + timedelta(hours=RAIN_CHUNK_HOURS)


def rain_chunks(hours: Any, now: datetime) -> list[RainChunk]:
    """Group the hourly forecast into the 3-hourly blocks its rain belongs to.

    BOM repeats one rain chance and amount across the three hours of a block, so
    the block is the finest resolution its rain forecast has. A block's start is
    taken as three hours before its end rather than from the first entry present,
    because BOM drops hours as they pass and the current block's first hour is
    usually gone. Blocks that have already ended are dropped: the collector keeps
    serving its last good response while BOM is unreachable, and that ages.
    """
    chunks: list[RainChunk] = []
    if not isinstance(hours, list):
        return chunks
    for hour in hours:
        if not isinstance(hour, dict):
            continue
        end = _chunk_end(hour)
        if end is None or end <= now:
            continue
        if chunks and chunks[-1].end == end:
            # Another hour of a block already read; it repeats the same figures.
            continue
        at_least = _number(hour.get("rain_amount_min"))
        up_to = _number(hour.get("rain_amount_max"))
        chunks.append(
            RainChunk(
                start=end - timedelta(hours=RAIN_CHUNK_HOURS),
                end=end,
                chance=_number(hour.get("rain_chance")),
                at_least=at_least,
                # BOM leaves the upper figure null when the range is one value.
                up_to=up_to if up_to is not None else at_least,
                condition=hour.get("icon_descriptor"),
            )
        )
    return chunks


def rain_event(chunks: list[RainChunk], threshold: int | float) -> list[RainChunk]:
    """Return the next run of consecutive wet blocks.

    A block is wet at a chance of ``threshold`` or more, unless BOM forecasts no
    rain amount for it. Its upper figure is the amount with a 25% chance of
    being exceeded, so below a 25% chance it is always 0: those are the edges of
    a system, where a shower is possible but no measurable rain is expected, and
    counting them reports rain arriving with nothing to say how much. A missing
    amount is unknown rather than none, so it does not rule a block out.

    The run starts at the first wet block, which may be the one under way, and
    stops at the first block that is not wet or at a gap in the forecast.
    Empty when no block is wet.
    """
    event: list[RainChunk] = []
    for chunk in chunks:
        wet = (
            chunk.chance is not None
            and chunk.chance >= threshold
            and chunk.up_to != 0
        )
        if event and (not wet or chunk.start != event[-1].end):
            break
        if wet:
            event.append(chunk)
    return event


def parse_iso_datetime(value: Any) -> datetime:
    """Parse an ISO 8601 timestamp, defaulting to UTC when no offset is given.

    Raises ValueError if the value is not a valid timestamp, including when it
    is not a string at all. BOM omits timestamp fields routinely, so callers
    guarding with `except ValueError` need a null to land there too rather than
    escaping as the TypeError datetime.fromisoformat would raise.
    """
    if not isinstance(value, str):
        raise ValueError(f"not a timestamp string: {value!r}")
    parsed = datetime.fromisoformat(value)
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed


def _parse_or_none(value: Any) -> datetime | None:
    """Parse a timestamp, returning None instead of raising."""
    try:
        return parse_iso_datetime(value)
    except ValueError:
        return None


def _metadata(
    response_timestamp: str,
    issue_time: str | None = None,
    next_issue_time: str | None = None,
    observation_time: str | None = None,
) -> dict[str, Any]:
    """Build the metadata envelope the sensors read timestamps from."""
    meta: dict[str, Any] = {"response_timestamp": response_timestamp}
    if issue_time:
        meta["issue_time"] = issue_time
    if next_issue_time:
        meta["next_issue_time"] = next_issue_time
    if observation_time:
        meta["observation_time"] = observation_time
    return meta


def _rain_range(amount_min: Any, amount_max: Any, joiner: str) -> tuple[Any, Any, Any]:
    """Return (min, max, range) the way the old daily/hourly formatters did.

    When BOM gives only one figure the max mirrors the min and the range is that
    single number; otherwise the range is "min<joiner>max".
    """
    if amount_max is None:
        return amount_min, amount_min, amount_min
    return amount_min, amount_max, f"{amount_min}{joiner}{amount_max}"


def build_observations(
    payload: dict[str, Any] | None, response_timestamp: str
) -> dict[str, Any] | None:
    """Reshape ``/observations/latest`` into the internal observations envelope."""
    if not isinstance(payload, dict):
        return None

    stn = payload.get("stn") or {}
    identity = stn.get("identity") or {}
    location = stn.get("location") or {}
    obs = payload.get("obs") or {}
    temp_block = obs.get("temp") or {}
    wind_block = obs.get("wind") or {}
    precip_block = obs.get("precip") or {}
    pres_block = obs.get("pres") or {}
    cloud_block = obs.get("cloud") or {}
    visibility_block = obs.get("visibility") or {}

    temp = _number(temp_block.get("dry_bulb_1min_cel"))
    humidity = _number(temp_block.get("rel_hum_percent"))

    # BOM now supplies the dew point directly; keep the Magnus-Tetens fallback
    # for stations that omit it but report temperature and humidity.
    dew_point = _number(temp_block.get("dew_pnt_1min_cel"))
    if dew_point is None and temp is not None and humidity is not None:
        try:
            a, b = 17.27, 237.7
            gamma = (a * temp / (b + temp)) + math.log(humidity / 100.0)
            dew_point = round((b * gamma) / (a - gamma), 1)
        except (TypeError, ValueError, ZeroDivisionError):
            dew_point = None

    delta_t = round(temp - dew_point, 1) if temp is not None and dew_point is not None else None

    # Visibility is reported in metres; the sensor exposes kilometres.
    horiz_m = _number(visibility_block.get("horiz_m"))
    visibility = round(horiz_m / 1000, 1) if horiz_m is not None else None

    data: dict[str, Any] = {
        "temp": temp,
        "temp_feels_like": _number(temp_block.get("apparent_1min_cel")),
        "dew_point": dew_point,
        "delta_t": delta_t,
        "humidity": humidity,
        # Mean-sea-level pressure is the standard barometric reading; QNH is the
        # aviation altimeter setting. Station-level pressure is commonly null.
        "pressure": _number(pres_block.get("msl_hpa")),
        "pressure_qnh": _number(pres_block.get("qnh_hpa")),
        # Lowest cloud base, from the ceilometer. The website API's cloud-cover
        # amount/okta fields are null across every station tested, so cover is
        # not exposed; the base height is the only populated cloud element, and
        # only at stations that have a ceilometer.
        "cloud_base": _number(cloud_block.get("base_ht_s1_m")),
        "visibility": visibility,
        "rain_since_9am": _number(precip_block.get("since_0900lct_total_mm")),
        "rain_since_midnight": _number(precip_block.get("since_0000lct_total_mm")),
        "rain_last_hour": _number(precip_block.get("1h_total_mm")),
        "rain_last_10min": _number(precip_block.get("10min_total_mm")),
        "max_temp": {
            "value": _number(temp_block.get("dry_bulb_max_cel")),
            "time": temp_block.get("dry_bulb_max_time_utc"),
        },
        "min_temp": {
            "value": _number(temp_block.get("dry_bulb_min_cel")),
            "time": temp_block.get("dry_bulb_min_time_utc"),
        },
        "station": {
            "name": identity.get("bom_stn_name"),
            # A string so the frontend does not group it as "66,037".
            "bom_id": _station_id(identity.get("bom_stn_num")),
            "latitude": _number(location.get("lat_dec_deg")),
            "longitude": _number(location.get("long_dec_deg")),
        },
    }

    speed_mps = _number(wind_block.get("speed_10m_mps"))
    if speed_mps is not None:
        data["wind_speed_kilometre"] = round(speed_mps * _MPS_TO_KMH, 1)
        data["wind_speed_knot"] = round(speed_mps * _MPS_TO_KNOTS, 1)
        data["wind_direction"] = wind_block.get("dirn_10m_ord")
    else:
        # These feed numeric sensors with a unit and device class, which reject a
        # placeholder string; only the direction, a plain string sensor, gets one.
        data["wind_speed_kilometre"] = None
        data["wind_speed_knot"] = None
        data["wind_direction"] = "unavailable"

    gust_mps = _number(wind_block.get("gust_speed_10m_mps"))
    if gust_mps is not None:
        data["gust_speed_kilometre"] = round(gust_mps * _MPS_TO_KMH, 1)
        data["gust_speed_knot"] = round(gust_mps * _MPS_TO_KNOTS, 1)
    else:
        data["gust_speed_kilometre"] = None
        data["gust_speed_knot"] = None

    return {
        "data": data,
        "metadata": _metadata(
            response_timestamp, observation_time=obs.get("datetime_utc")
        ),
    }


def _by_date(payload: dict[str, Any] | None) -> dict[str, dict[str, Any]]:
    """Index a forecast payload's ``fcst.daily`` entries by ``date_utc``."""
    if not isinstance(payload, dict):
        return {}
    daily = ((payload.get("fcst") or {}).get("daily")) or []
    return {
        entry.get("date_utc"): entry
        for entry in daily
        if isinstance(entry, dict) and entry.get("date_utc")
    }


def _peak_daytime_wind(
    hourly_data: list[dict[str, Any]] | None, tz: ZoneInfo | None
) -> dict[str, dict[str, float | None]]:
    """Map local ISO date to its peak daytime wind: 10 m speed, gust and bearing.

    Speed and gust (km/h) are each the day's daylight maximum; bearing is the
    direction at the peak-speed hour. Daytime reuses the hourly ``is_night``
    flag; a day with no daylight hour (beyond the astro horizon) gets no entry.
    """
    if not hourly_data or tz is None:
        return {}

    peaks: dict[str, dict[str, float | None]] = {}
    for entry in hourly_data:
        if entry.get("is_night") is not False:
            continue
        moment = _parse_or_none(entry.get("time"))
        if moment is None:
            continue
        key = moment.astimezone(tz).date().isoformat()
        day = peaks.setdefault(
            key,
            {
                "wind_speed_kilometre": None,
                "wind_gust_speed_kilometre": None,
                "wind_direction": None,
            },
        )
        speed = _number(entry.get("wind_speed_kilometre"))
        if speed is not None and (
            day["wind_speed_kilometre"] is None or speed > day["wind_speed_kilometre"]
        ):
            day["wind_speed_kilometre"] = speed
            direction = _number(entry.get("wind_direction"))
            day["wind_direction"] = round(direction) if direction is not None else None
        gust = _number(entry.get("wind_gust_speed_kilometre"))
        if gust is not None and (
            day["wind_gust_speed_kilometre"] is None
            or gust > day["wind_gust_speed_kilometre"]
        ):
            day["wind_gust_speed_kilometre"] = gust
    return peaks


def build_daily(
    daily_payload: dict[str, Any] | None,
    texts_payload: dict[str, Any] | None,
    astro_payload: dict[str, Any] | None,
    response_timestamp: str,
    hourly_data: list[dict[str, Any]] | None = None,
    tzname: str | None = None,
) -> dict[str, Any] | None:
    """Merge the grid daily forecast, worded texts and sun times by date.

    ``/forecasts/daily`` carries temperatures, rain and the icon code but no
    worded text and no sun times; ``/forecasts/texts`` carries the precis and
    extended text plus the fire-danger rating (one fewer day); ``/forecasts/astro``
    carries sunrise and sunset. They are joined on ``date_utc`` rather than by
    position because the day counts differ.

    With ``hourly_data`` and ``tzname``, each day also gets the peak daytime
    wind derived from the hourly forecast, which the daily grid forecast lacks.
    """
    if not isinstance(daily_payload, dict):
        return None
    daily = ((daily_payload.get("fcst") or {}).get("daily")) or []
    texts = _by_date(texts_payload)
    astro = _by_date(astro_payload)

    tz: ZoneInfo | None = None
    if tzname:
        try:
            tz = ZoneInfo(tzname)
        except (KeyError, ValueError):
            tz = None
    wind_by_date = _peak_daytime_wind(hourly_data, tz)

    days: list[dict[str, Any]] = []
    for entry in daily:
        if not isinstance(entry, dict):
            continue
        date = entry.get("date_utc")
        surf_air = ((entry.get("atm") or {}).get("surf_air")) or {}
        precip = surf_air.get("precip") or {}
        radiation = surf_air.get("radiation") or {}

        descriptor = icon_descriptor((surf_air.get("weather") or {}).get("icon_code"))

        amount_min, amount_max, amount_range = _rain_range(
            _number(precip.get("exceeding_50percentchance_total_mm")),
            _number(precip.get("exceeding_25percentchance_total_mm")),
            "–",
        )

        uv_index = _number(radiation.get("uv_clear_sky_max_code"))
        uv_index = round(uv_index) if uv_index is not None else None

        day: dict[str, Any] = {
            "date": date,
            "temp_max": _number(surf_air.get("temp_max_cel")),
            "temp_min": _number(surf_air.get("temp_min_cel")),
            "icon_descriptor": descriptor,
            "mdi_icon": MAP_MDI_ICON.get(descriptor),
            "rain_amount_min": amount_min,
            "rain_amount_max": amount_max,
            "rain_amount_range": amount_range,
            "rain_chance": _number(precip.get("any_probability_percent")),
            "uv_max_index": uv_index,
            "uv_category": uv_category(uv_index),
            "uv_start_time": radiation.get("uv_period_start"),
            "uv_end_time": radiation.get("uv_period_end"),
            "wind_speed_kilometre": None,
            "wind_gust_speed_kilometre": None,
            "wind_direction": None,
            "short_text": None,
            "extended_text": None,
            "fire_danger": None,
            "fire_danger_category": None,
            "astronomical_sunrise_time": None,
            "astronomical_sunset_time": None,
        }

        text_entry = texts.get(date)
        if text_entry:
            weather = (
                ((text_entry.get("atm") or {}).get("surf_air") or {}).get("weather")
            ) or {}
            day["short_text"] = weather.get("precis_text")
            # The per-locality wording; BOM leaves it null at many (chiefly
            # rural) localities, where the detailed forecast is carried by the
            # district text instead. That is the same wording the website's
            # location page shows, and it is present for the near days only.
            day["extended_text"] = weather.get("locality_text") or weather.get(
                "public_district_text"
            )
            rating = (
                (
                    ((text_entry.get("terr") or {}).get("surf_land") or {}).get(
                        "fire_danger"
                    )
                    or {}
                ).get("rating")
            ) or {}
            word = rating.get("fire_district_code")
            if word:
                day["fire_danger"] = word
                day["fire_danger_category"] = {
                    "text": word,
                    "default_colour": FIRE_DANGER_COLOURS.get(word),
                }

        astro_entry = astro.get(date)
        if astro_entry:
            sun = astro_entry.get("astro") or {}
            day["astronomical_sunrise_time"] = sun.get("sunrise_utc")
            day["astronomical_sunset_time"] = sun.get("sunset_utc")

        if tz is not None:
            local = _parse_or_none(date)
            if local is not None:
                wind = wind_by_date.get(local.astimezone(tz).date().isoformat())
                if wind:
                    day["wind_speed_kilometre"] = wind["wind_speed_kilometre"]
                    day["wind_gust_speed_kilometre"] = wind["wind_gust_speed_kilometre"]
                    day["wind_direction"] = wind["wind_direction"]

        days.append(day)

    meta = daily_payload.get("meta") or {}
    return {
        "data": days,
        "metadata": _metadata(
            response_timestamp,
            issue_time=meta.get("issue_time_utc"),
            next_issue_time=meta.get("issue_time_next_utc"),
        ),
    }


def _sun_intervals(astro_payload: dict[str, Any] | None) -> list[tuple[datetime, datetime]]:
    """Return parsed (sunrise, sunset) UTC intervals from an astro payload."""
    intervals: list[tuple[datetime, datetime]] = []
    for entry in _by_date(astro_payload).values():
        sun = entry.get("astro") or {}
        rise = _parse_or_none(sun.get("sunrise_utc"))
        set_ = _parse_or_none(sun.get("sunset_utc"))
        if rise is not None and set_ is not None:
            intervals.append((rise, set_))
    return intervals


def _is_night(moment: datetime, intervals: list[tuple[datetime, datetime]]) -> bool:
    """True unless the moment falls inside a daylight interval."""
    return not any(rise <= moment < set_ for rise, set_ in intervals)


def _three_hourly_blocks(payload: dict[str, Any] | None) -> list[dict[str, Any]]:
    """Flatten ``/forecasts/3hourly`` into a list of blocks with parsed bounds."""
    blocks: list[dict[str, Any]] = []
    if not isinstance(payload, dict):
        return blocks
    for day in (payload.get("fcst") or []):
        if not isinstance(day, dict):
            continue
        for block in day.get("3hourly") or []:
            if not isinstance(block, dict):
                continue
            start = _parse_or_none(block.get("start_time_utc"))
            end = _parse_or_none(block.get("end_time_utc"))
            if start is None or end is None:
                continue
            blocks.append({"start": start, "end": end, "block": block})
    return blocks


def build_hourly(
    hourly_payload: dict[str, Any] | None,
    three_hourly_payload: dict[str, Any] | None,
    astro_payload: dict[str, Any] | None,
    response_timestamp: str,
) -> dict[str, Any] | None:
    """Join the 1-hourly and 3-hourly forecasts into one hourly record.

    ``/forecasts/1hourly`` carries temperature, wind and humidity but no rain or
    icon; ``/forecasts/3hourly`` carries rain and the condition icon but no
    temperature or wind. Each hourly entry is matched to the 3-hourly block that
    contains it, reproducing the single hourly record the old API returned.
    """
    if not isinstance(hourly_payload, dict):
        return None

    blocks = _three_hourly_blocks(three_hourly_payload)
    intervals = _sun_intervals(astro_payload)

    def block_for(moment: datetime) -> dict[str, Any]:
        for candidate in blocks:
            if candidate["start"] <= moment < candidate["end"]:
                return candidate["block"]
        return {}

    entries: list[dict[str, Any]] = []
    for day in (hourly_payload.get("fcst") or []):
        if not isinstance(day, dict):
            continue
        for entry in day.get("1hourly") or []:
            if not isinstance(entry, dict):
                continue
            moment = _parse_or_none(entry.get("time_utc"))
            if moment is None:
                continue

            surf_air = ((entry.get("atm") or {}).get("surf_air")) or {}
            wind = surf_air.get("wind") or {}

            block = block_for(moment)
            block_sa = ((block.get("atm") or {}).get("surf_air")) or {}
            block_precip = block_sa.get("precip") or {}
            descriptor = icon_descriptor((block_sa.get("weather") or {}).get("icon_code"))
            descriptor = apply_day_night(descriptor, _is_night(moment, intervals))

            amount_min, amount_max, amount_range = _rain_range(
                _number(block_precip.get("exceeding_50percentchance_total_mm")),
                _number(block_precip.get("exceeding_25percentchance_total_mm")),
                " to ",
            )

            speed_mps = _number(wind.get("speed_10m_avg_mps"))
            gust_mps = _number(wind.get("gust_speed_10m_max_mps"))

            entries.append(
                {
                    "time": entry.get("time_utc"),
                    "temp": _number(surf_air.get("temp_cel")),
                    "temp_feels_like": _number(surf_air.get("temp_apparent_cel")),
                    "dew_point": _number(surf_air.get("temp_dew_pt_cel")),
                    "relative_humidity": _number(surf_air.get("hum_relative_percent")),
                    "wind_direction": _number(wind.get("dirn_10m_deg_t")),
                    "wind_speed_kilometre": round(speed_mps * _MPS_TO_KMH, 1)
                    if speed_mps is not None
                    else None,
                    "wind_gust_speed_kilometre": round(gust_mps * _MPS_TO_KMH, 1)
                    if gust_mps is not None
                    else None,
                    "uv": _number((surf_air.get("radiation") or {}).get("uv_clear_sky_code")),
                    "icon_descriptor": descriptor,
                    "mdi_icon": MAP_MDI_ICON.get(descriptor),
                    "is_night": _is_night(moment, intervals),
                    "rain_amount_min": amount_min,
                    "rain_amount_max": amount_max,
                    "rain_amount_range": amount_range,
                    "rain_chance": _number(block_precip.get("precip_any_probability_percent")),
                    # Cloud cover shares the 3-hourly block with rain; it is the
                    # only populated cloud figure the API has (the observation
                    # cloud fields are null at every station).
                    "cloud_cover": _number(block_sa.get("cloud_amt_avg_percent")),
                    # rain_chunks() groups the hourly entries into these blocks.
                    "next_three_hourly_forecast_period": block.get("end_time_utc"),
                }
            )

    meta = hourly_payload.get("meta") or {}
    return {
        "data": entries,
        "metadata": _metadata(
            response_timestamp,
            issue_time=meta.get("issue_time_utc"),
            next_issue_time=meta.get("issue_time_next_utc"),
        ),
    }


def _slug(text: str | None) -> str:
    """Slugify a warning title into the integration's snake_case type keys.

    "Fire Weather Warning" -> "fire_weather_warning", which is how the binary
    sensors match a warning to a monitored type.
    """
    return re.sub(r"[^a-z0-9]+", "_", (text or "").lower()).strip("_")


# BOM's warning "type" short codes (Spatial Data User Guide, Table 6,
# <sub-service>) mapped to the integration's snake_case sensor keys. Every W*
# warning code in Table 6 has a dedicated sensor; the title-slug fallback in
# _warning_type remains only for a future or unknown code.
WARNING_TYPE_CODES: dict[str, str] = {
    "WFT": "flood_watch",
    "WFL": "flood_warning",
    "WST": "severe_thunderstorm_warning",
    "WSW": "severe_weather_warning",
    "WMS": "marine_wind_warning",
    "WHS": "hazardous_surf_warning",
    "WHW": "heatwave_warning",
    "WFR": "frost_warning",
    "WBU": "bushwalkers_alert",
    "WFW": "fire_weather_warning",
    "WTC": "tropical_cyclone_warning",
    "WRW": "road_weather_alert",
    "WSG": "sheep_graziers_warning",
    "WCH": "coastal_hazard_warning",
    "WCW": "coastal_waters_warning",
    "WOW": "ocean_wind_warning",
    "WSI": "storm_tide_advice",
    "WSM": "significant_meteorological_hazard",
    "WTW": "tsunami_warning",
    "WAE": "aerodrome_warning",
}


def _warning_type(code: str | None, title: str | None) -> str:
    """Resolve a warning to the integration's snake_case sensor key.

    Prefers BOM's stable short ``type`` code; falls back to slugifying the title
    when the code is unknown (a new or unmapped warning type), so a warning still
    lights its sensor whenever its title follows the usual "<Thing> Warning"
    wording.
    """
    mapped = WARNING_TYPE_CODES.get((code or "").upper())
    return mapped if mapped else _slug(title)


# BOM's <hazard> severities (Spatial Data User Guide, Table 13), collapsed into
# the old API's major/minor warning_group_type.
_MAJOR_SEVERITIES = frozenset(
    {"EXT", "SEV", "MAJ", "CAT", "CAPEXT", "CAPSEV", "MINMAJ", "MODMAJ",
     "HURR", "STO", "VH", "HIGH"}
)
_MINOR_SEVERITIES = frozenset(
    {"STD", "MIN", "MOD", "MINMOD", "MARG", "LOW", "MED", "BLWMIN",
     "CAPMIN", "CAPMOD", "GALE", "STR", "SMCRFT"}
)


def _warning_group_type(severity_code: Any) -> str | None:
    """Collapse a warning's severity codes into "major" or "minor"."""
    codes = {
        str(c).upper()
        for c in (severity_code if isinstance(severity_code, list) else [])
    }
    if codes & _MAJOR_SEVERITIES:
        return "major"
    if codes & _MINOR_SEVERITIES:
        return "minor"
    return None


def _warning_phase(issue_type: str | None, severity_code: Any) -> str:
    """Map the website API's issue type to the old API's phase vocabulary.

    The binary sensors treat only ``cancelled`` as inactive, so the important
    distinction is catching a cancellation; the rest are mapped for display.
    """
    severity = severity_code if isinstance(severity_code, list) else []
    kind = (issue_type or "").lower()
    if "CAN" in severity or kind.startswith("cancel"):
        return "cancelled"
    return {
        "alert": "new",
        "warning": "new",
        "update": "update",
        "renewal": "renewal",
        "final": "final",
    }.get(kind, kind or "new")


def build_warnings(
    payload: dict[str, Any] | None, response_timestamp: str
) -> dict[str, Any] | None:
    """Reshape ``/warnings/list`` into the internal warnings envelope."""
    if not isinstance(payload, dict):
        return None

    warnings: list[dict[str, Any]] = []
    for warning in payload.get("warnings") or []:
        if not isinstance(warning, dict):
            continue
        title = warning.get("title")
        severity_code = warning.get("severity_code")
        warnings.append(
            {
                "id": warning.get("id"),
                "title": title,
                # "type" is a short product code (e.g. "WSG"); map it to the
                # sensor key, falling back to the title for unmapped codes.
                "type": _warning_type(warning.get("type"), title),
                "type_code": warning.get("type"),
                "warning_group_type": _warning_group_type(severity_code),
                "severity": severity_code if isinstance(severity_code, list) else None,
                "phase": _warning_phase(warning.get("issue_type"), severity_code),
                "issue_time": warning.get("issue_datetime_utc"),
                "expiry_time": warning.get("expires_datetime_utc"),
                "sub_title": warning.get("sub_title"),
                "state": warning.get("area_state_code"),
            }
        )

    return {"data": warnings, "metadata": _metadata(response_timestamp)}
