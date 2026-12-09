"""Constants for PyBoM, the client for the bom.gov.au website API.

The old geohash API at ``api.weather.bom.gov.au/v1`` was taken offline in
December 2026 (it now answers 403). This client targets the current website API
at ``api.bom.gov.au``; see ``api doc/NEW_API.md`` for the full reverse-engineered
contract this module relies on.
"""
from __future__ import annotations


# Base URL of the current bom.gov.au website API. The "apikey" path segment is a
# red herring: no key is required today, and requests with no key header return
# 200 (NEW_API.md §1).
URL_BASE = "https://api.bom.gov.au/apikey/v1"

# api.bom.gov.au sits behind Akamai Bot Manager, which answers the default
# curl/python User-Agent with a 404 HTML "no scraping" page rather than JSON.
# A plain identifying token is served normally, but a URL in the User-Agent
# (the "+https://..." crawler convention) is itself blocked, so this one carries
# none. The collector treats an HTML body on a non-200 as a block, distinct from
# a JSON API error.
USER_AGENT = "ha_bom_australia/2.0 (Home Assistant)"

# Endpoint path templates. ``{}`` placeholders are filled by the collector.
URL_AUTOCOMPLETE = "/locations/places/autocomplete"
URL_PLACE_DETAILS = "/locations/places/details/place/{place_id}"
URL_DAILY = "/forecasts/daily/{x}/{y}"
URL_HOURLY = "/forecasts/1hourly/{x}/{y}"
URL_THREE_HOURLY = "/forecasts/3hourly/{x}/{y}"
URL_ASTRO = "/forecasts/astro/{longitude}/{latitude}"
URL_TEXTS = "/forecasts/texts"
URL_OBSERVATIONS = "/observations/latest/{station}/atm/surf_air"
URL_WARNINGS = "/warnings/list"


def grid_cell(latitude: float, longitude: float) -> tuple[int, int]:
    """Return the ``(x, y)`` forecast grid cell for a coordinate.

    BOM's reverse-geocode endpoint does not work (NEW_API.md §3.3), but the
    forecast grid cell is a plain affine function of the coordinate. These
    constants were fitted against the ten capitals and large towns and reproduce
    BOM's own ``gridcells.forecast`` exactly for all of them. Being one cell out
    is roughly a 6 km error, so this is a fallback for coordinate-only setups;
    the config flow stores BOM's own grid cell whenever a place is resolved.
    """
    x = round((longitude - 111.9967) / 0.0595964)
    y = round((latitude - (-44.9902)) / 0.0499699)
    return x, y


def apply_day_night(descriptor: str | None, is_night: bool | None) -> str | None:
    """Swap the sunny/clear icon descriptor to match the current day or night state.

    BOM reports ``sunny``/``mostly_sunny`` during the day and ``clear`` at night for the
    same clear-sky state, so the descriptor must follow whichever is currently true.
    """
    if is_night and descriptor in {"sunny", "mostly_sunny"}:
        return "clear"
    if not is_night and descriptor == "clear":
        return "sunny"
    return descriptor


# The website API reports conditions as a numeric ``icon_code`` (NEW_API.md §7)
# rather than the string descriptor the old geohash API used. This maps each
# daytime code to a descriptor key shared with MAP_MDI_ICON and MAP_CONDITION in
# the integration's const.py; apply_day_night() handles the night variants.
# Codes 5 and 7 are unused placeholders in BOM's front-end.
MAP_ICON_CODE: dict[int, str | None] = {
    1: "sunny",
    2: "sunny",
    3: "mostly_sunny",
    4: "cloudy",
    5: None,
    6: "haze",
    7: None,
    8: "light_rain",
    9: "wind",
    10: "fog",
    11: "showers",
    12: "rain",
    13: "dust",
    14: "frost",
    15: "snow",
    16: "storms",
    17: "light_showers",
    18: "heavy_showers",
    19: "cyclone",
}


def icon_descriptor(icon_code: int | float | None) -> str | None:
    """Return the descriptor key for a BOM numeric icon code, or None."""
    if icon_code is None:
        return None
    try:
        return MAP_ICON_CODE.get(int(icon_code))
    except (TypeError, ValueError):
        return None


# Material Design Icons keyed by descriptor, shared with the forecast "MDI Icon"
# sensor and the weather entity's icon. apply_day_night() picks "clear" at night.
MAP_MDI_ICON = {
    "clear": "mdi:weather-night",
    "cloudy": "mdi:weather-cloudy",
    "cyclone": "mdi:weather-hurricane",
    "dust": "mdi:weather-hazy",
    "dusty": "mdi:weather-hazy",
    "fog": "mdi:weather-fog",
    "frost": "mdi:snowflake-melt",
    "haze": "mdi:weather-hazy",
    "hazy": "mdi:weather-hazy",
    "heavy_shower": "mdi:weather-pouring",
    "heavy_showers": "mdi:weather-pouring",
    "light_rain": "mdi:weather-partly-rainy",
    "light_shower": "mdi:weather-partly-rainy",
    "light_showers": "mdi:weather-partly-rainy",
    "mostly_sunny": "mdi:weather-sunny",
    "partly_cloudy": "mdi:weather-partly-cloudy",
    "rain": "mdi:weather-pouring",
    "shower": "mdi:weather-rainy",
    "showers": "mdi:weather-rainy",
    "snow": "mdi:weather-snowy",
    "storm": "mdi:weather-lightning-rainy",
    "storms": "mdi:weather-lightning-rainy",
    "sunny": "mdi:weather-sunny",
    "tropical_cyclone": "mdi:weather-hurricane",
    "wind": "mdi:weather-windy",
    "windy": "mdi:weather-windy",
    None: None,
}


MAP_UV = {
    "extreme": "Extreme",
    "veryhigh": "Very High",
    "high": "High",
    "moderate": "Moderate",
    "low": "Low",
    None: None,
}


def uv_category(index: int | float | None) -> str | None:
    """Bucket a UV index into its category, per the global solar UV index scale.

    The website API no longer carries a UV category field, only the numeric
    ``uv_clear_sky_max_code`` (NEW_API.md §9), so it is bucketed here. The tokens
    match the old API's values; the forecast sensor renders "veryhigh" as
    "Very High".
    """
    if index is None:
        return None
    if index < 3:
        return "low"
    if index < 6:
        return "moderate"
    if index < 8:
        return "high"
    if index < 11:
        return "veryhigh"
    return "extreme"


# Accent colours for the Australian Fire Danger Rating System ratings. The old
# API supplied a colour per rating; the website API supplies only the rating
# word (NEW_API.md §4.5), so the AFDRS palette is reproduced here. Used only for
# a card accent (ForecastSensor's color_fill/color_text attributes).
FIRE_DANGER_COLOURS = {
    "Moderate": "#2aa72a",
    "High": "#ffeb3b",
    "Extreme": "#ff6d00",
    "Catastrophic": "#d50000",
}
