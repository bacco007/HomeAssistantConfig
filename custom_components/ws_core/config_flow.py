"""Config flow for Weather Station Core.

Setup wizard walks the user through:
  Step 1 (user)            - Station name & entity prefix
  Step 2 (required_sources)- Map the 7 required sensors
  Step 3 (optional_sources)- Map optional sensors (lux, UV, dew point, battery)
  Step 4 (location)        - Hemisphere, climate region, elevation (auto-detected)
  Step 5 (display)         - Units / temperature display preference
  Step 6 (forecast)        - Open-Meteo forecast options
  Step 7 (alerts)          - Alert thresholds & advanced options

The Options flow (Configure button) exposes all settings for post-install changes.
"""

from __future__ import annotations

import logging
import math
from typing import Any

import aiohttp
import voluptuous as vol
from homeassistant import config_entries
from homeassistant.core import HomeAssistant
from homeassistant.helpers import selector
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .const import (
    ALTITUDE_UNIT_OPTIONS,
    AQI_SCALE_OPTIONS,
    CLIMATE_REGION_OPTIONS,
    CONF_ALTITUDE_UNIT,
    CONF_AQI_INTERVAL_MIN,
    CONF_AQI_SCALE,
    CONF_CAL_HUMIDITY,
    CONF_CAL_PRESSURE_HPA,
    CONF_CAL_TEMP_C,
    CONF_CAL_WIND_MS,
    CONF_CLIMATE_REGION,
    CONF_CUSTOM_MAX_CLOUD_COVER_PCT,
    CONF_CUSTOM_MAX_HUMIDITY_PCT,
    CONF_CUSTOM_MAX_RAIN_MM,
    CONF_CUSTOM_MAX_RAIN_PROB_PCT,
    CONF_CUSTOM_MAX_TEMP_C,
    CONF_CUSTOM_MAX_WIND_GUST_KMH,
    CONF_CUSTOM_MAX_WIND_KMH,
    CONF_CUSTOM_MIN_DURATION_H,
    CONF_CUSTOM_MIN_HUMIDITY_PCT,
    CONF_CUSTOM_MIN_TEMP_C,
    CONF_CUSTOM_MIN_WIND_KMH,
    CONF_CUSTOM_REQUIRE_DAYLIGHT,
    CONF_CUSTOM_WINDOW_NAME,
    CONF_DISTANCE_UNIT,
    CONF_ELEVATION_M,
    CONF_ENABLE_ADVANCED_SENSORS,
    # v0.7.0
    CONF_ENABLE_AIR_QUALITY,
    CONF_ENABLE_AUTO_CALIBRATION,
    CONF_ENABLE_AWEKAS,
    CONF_ENABLE_CLIMATE_NORMALS,
    CONF_ENABLE_COMFORT_INDICES,
    CONF_ENABLE_CWOP,
    CONF_ENABLE_DEGREE_DAYS,
    CONF_ENABLE_DIAGNOSTICS,
    CONF_ENABLE_DISPLAY_SENSORS,
    CONF_ENABLE_FIRE_RISK,
    CONF_ENABLE_FOG,
    CONF_ENABLE_FWI_COMPONENTS,
    CONF_ENABLE_INDOOR,
    CONF_ENABLE_LIGHTNING,
    CONF_ENABLE_MOON,
    CONF_ENABLE_MQTT,
    CONF_ENABLE_NEIGHBOR_QC,
    CONF_ENABLE_NOWCAST,
    CONF_ENABLE_OWM_STATIONS,
    CONF_ENABLE_PATTERN_FORECAST,
    CONF_ENABLE_POLLEN,
    CONF_ENABLE_PWSWEATHER,
    CONF_ENABLE_SEA_TEMP,
    CONF_ENABLE_SNOW,
    CONF_ENABLE_SOIL,
    CONF_ENABLE_SOLAR_FORECAST,
    CONF_ENABLE_THUNDERSTORM,
    CONF_ENABLE_VIGICRUES,
    CONF_ENABLE_VIGILANCE_METEO,
    CONF_ENABLE_WEATHER_WINDOWS,
    CONF_ENABLE_WEATHERCLOUD,
    CONF_ENABLE_WINDY,
    CONF_ENABLE_WOW,
    CONF_ENABLE_WUNDERGROUND,
    CONF_ENABLE_ZAMBRETTI,
    CONF_ET0_ILLUMINANCE_FALLBACK,
    CONF_FORECAST_API_KEY,
    CONF_FORECAST_ENABLED,
    CONF_FORECAST_ENTITY,
    CONF_FORECAST_INTERVAL_MIN,
    CONF_FORECAST_LAT,
    CONF_FORECAST_LON,
    CONF_FORECAST_PROVIDER,
    CONF_HEMISPHERE,
    CONF_NAME,
    CONF_PATTERN_STORM_INTERNET_LIGHTNING,
    CONF_PREFIX,
    CONF_PRESSURE_TREND_WINDOW_H,
    CONF_PRESSURE_UNIT,
    CONF_RAIN_FILTER_ALPHA,
    CONF_RAIN_PENALTY_HEAVY_MMPH,
    CONF_RAIN_PENALTY_LIGHT_MMPH,
    CONF_RAIN_UNIT,
    CONF_SEA_TEMP_LAT,
    CONF_SEA_TEMP_LON,
    CONF_SOIL_MOISTURE_UNIT,
    CONF_SOLAR_INTERVAL_MIN,
    CONF_SOLAR_PANEL_AZIMUTH,
    CONF_SOLAR_PANEL_TILT,
    CONF_SOLAR_PEAK_KW,
    CONF_SOLAR_PV_ENERGY_ENTITIES,
    CONF_SOURCES,
    CONF_STALENESS_S,
    CONF_TEMP_UNIT,
    CONF_THRESH_FREEZE_C,
    CONF_THRESH_RAIN_RATE_MMPH,
    CONF_THRESH_WIND_GUST_MS,
    CONF_UNITS_MODE,
    CONF_VIGICRUES_STATION_CODE,
    CONF_VIGICRUES_STATIONS,
    CONF_WEATHER_WINDOW_PROFILES,
    CONF_WIND_UNIT,
    CONF_WU_API_KEY,
    CONF_WU_INTERVAL_MIN,
    CONF_WU_STATION_ID,
    CONFIG_VERSION,
    DEFAULT_ALTITUDE_UNIT,
    DEFAULT_AQI_INTERVAL_MIN,
    DEFAULT_AQI_SCALE,
    DEFAULT_CAL_HUMIDITY,
    DEFAULT_CAL_PRESSURE_HPA,
    DEFAULT_CAL_TEMP_C,
    DEFAULT_CAL_WIND_MS,
    DEFAULT_CLIMATE_REGION,
    DEFAULT_DISTANCE_UNIT,
    DEFAULT_ELEVATION_M,
    DEFAULT_ENABLE_ADVANCED_SENSORS,
    DEFAULT_ENABLE_AIR_QUALITY,
    DEFAULT_ENABLE_AUTO_CALIBRATION,
    DEFAULT_ENABLE_AWEKAS,
    DEFAULT_ENABLE_CLIMATE_NORMALS,
    DEFAULT_ENABLE_COMFORT_INDICES,
    DEFAULT_ENABLE_CWOP,
    DEFAULT_ENABLE_DEGREE_DAYS,
    DEFAULT_ENABLE_DIAGNOSTICS,
    DEFAULT_ENABLE_DISPLAY_SENSORS,
    DEFAULT_ENABLE_FIRE_RISK,
    DEFAULT_ENABLE_FOG,
    DEFAULT_ENABLE_FWI_COMPONENTS,
    DEFAULT_ENABLE_INDOOR,
    DEFAULT_ENABLE_LIGHTNING,
    DEFAULT_ENABLE_MOON,
    DEFAULT_ENABLE_MQTT,
    DEFAULT_ENABLE_NEIGHBOR_QC,
    DEFAULT_ENABLE_NOWCAST,
    DEFAULT_ENABLE_OWM_STATIONS,
    DEFAULT_ENABLE_PATTERN_FORECAST,
    DEFAULT_ENABLE_POLLEN,
    DEFAULT_ENABLE_PWSWEATHER,
    DEFAULT_ENABLE_SEA_TEMP,
    DEFAULT_ENABLE_SNOW,
    DEFAULT_ENABLE_SOIL,
    DEFAULT_ENABLE_SOLAR_FORECAST,
    DEFAULT_ENABLE_THUNDERSTORM,
    DEFAULT_ENABLE_VIGICRUES,
    DEFAULT_ENABLE_VIGILANCE_METEO,
    DEFAULT_ENABLE_WEATHER_WINDOWS,
    DEFAULT_ENABLE_WEATHERCLOUD,
    DEFAULT_ENABLE_WINDY,
    DEFAULT_ENABLE_WOW,
    DEFAULT_ENABLE_WUNDERGROUND,
    DEFAULT_ET0_ILLUMINANCE_FALLBACK,
    DEFAULT_FORECAST_ENABLED,
    DEFAULT_FORECAST_INTERVAL_MIN,
    DEFAULT_FORECAST_PROVIDER,
    DEFAULT_HEMISPHERE,
    DEFAULT_NAME,
    DEFAULT_PATTERN_STORM_INTERNET_LIGHTNING,
    DEFAULT_PREFIX,
    DEFAULT_PRESSURE_TREND_WINDOW_H,
    DEFAULT_PRESSURE_UNIT,
    DEFAULT_RAIN_FILTER_ALPHA,
    DEFAULT_RAIN_PENALTY_HEAVY_MMPH,
    DEFAULT_RAIN_PENALTY_LIGHT_MMPH,
    DEFAULT_RAIN_UNIT,
    DEFAULT_SOIL_MOISTURE_UNIT,
    DEFAULT_SOLAR_INTERVAL_MIN,
    DEFAULT_SOLAR_PANEL_AZIMUTH,
    DEFAULT_SOLAR_PANEL_TILT,
    DEFAULT_SOLAR_PEAK_KW,
    DEFAULT_STALENESS_S,
    DEFAULT_TEMP_UNIT,
    DEFAULT_THRESH_FREEZE_C,
    DEFAULT_THRESH_RAIN_RATE_MMPH,
    DEFAULT_THRESH_WIND_GUST_MS,
    DEFAULT_UNITS_MODE,
    DEFAULT_WEATHER_WINDOW_PROFILES,
    DEFAULT_WIND_UNIT,
    DEFAULT_WU_INTERVAL_MIN,
    DISTANCE_UNIT_OPTIONS,
    DOMAIN,
    FORECAST_PROVIDER_HA_ENTITY,
    FORECAST_PROVIDER_MET_NO,
    FORECAST_PROVIDER_METEO_FRANCE,
    FORECAST_PROVIDER_NWS,
    FORECAST_PROVIDER_OPEN_METEO,
    FORECAST_PROVIDER_OWM,
    FORECAST_PROVIDER_PIRATE,
    HEMISPHERE_OPTIONS,
    OPTIONAL_SOURCES,
    PRESSURE_UNIT_OPTIONS,
    PROFILE_CUSTOM,
    PROFILE_GARDEN_WORK,
    PROFILE_OUTDOOR_DRYING,
    PROVIDERS_REQUIRING_API_KEY,
    PROVIDERS_REQUIRING_ENTITY,
    RAIN_UNIT_OPTIONS,
    REQUIRED_SOURCES,
    SOIL_MOISTURE_UNIT_OPTIONS,
    SRC_BATTERY,
    SRC_DEW_POINT,
    SRC_GUST,
    SRC_HUM,
    SRC_LIGHTNING_AZIMUTH,
    SRC_LIGHTNING_COUNT,
    SRC_LIGHTNING_DISTANCE,
    SRC_LUX,
    SRC_PRESS,
    SRC_RAIN_TOTAL,
    SRC_RAIN_YEAR,
    SRC_SOIL_MOISTURE,
    SRC_TEMP,
    SRC_UV,
    SRC_WIND,
    SRC_WIND_DIR,
    UNITS_MODE_OPTIONS,
    VALID_ELEVATION_MAX_M,
    VALID_ELEVATION_MIN_M,
    VALID_TEMP_MAX_C,
    VALID_TEMP_MIN_C,
    VALID_WIND_GUST_MAX_MS,
    WIND_UNIT_OPTIONS,
)
from .flow_steps import SharedFlowSteps
from .pattern_sources import internet_choice_needed

_LOGGER = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


async def _validate_wu_credentials(hass: HomeAssistant, station_id: str, api_key: str) -> tuple[bool, str]:
    """Validate Weather Underground station ID + station key using the upload endpoint.

    The field stored as ``wu_api_key`` is the station key (PASSWORD) used by the PWS
    upload endpoint, NOT the 32-character read API key used by api.weather.com.
    Validating against the upload endpoint matches the credential actually stored and
    used by ``_async_upload_wunderground`` in the coordinator, and avoids two failure
    modes of the old read-API check that prevented credentials from ever being saved
    (issue from PR #72):

      * a correct station key returned HTTP 401 from the read API -> "invalid_api_key"
      * a read API key for a station that never uploaded returned HTTP 204 -> "cannot_connect"

    Returns ``(valid, error_key)``.
    """
    try:
        url = "https://weatherstation.wunderground.com/weatherstation/updateweatherstation.php"
        params = {
            "ID": station_id,
            "PASSWORD": api_key,
            "action": "updateraw",
            "dateutc": "now",
        }
        session = async_get_clientsession(hass)
        async with session.get(url, params=params, timeout=aiohttp.ClientTimeout(total=10)) as resp:
            body = (await resp.text()).lower().strip()
            if resp.status == 200 and "success" in body:
                return True, ""
            # 401 = bad PASSWORD (station key); 403 = station exists but rejected
            if resp.status in (401, 403):
                return False, "invalid_api_key"
            # station ID not recognised
            if resp.status == 404:
                return False, "station_not_found"
            return False, "cannot_connect"
    except Exception:
        return False, "cannot_connect"


def _sanitize_prefix(prefix: str) -> str:
    p = (prefix or "").strip().lower()
    p = "".join(ch if (ch.isalnum() or ch == "_") else "_" for ch in p)
    p = p.strip("_")
    return p or DEFAULT_PREFIX


_VIGICRUES_AUTO_OPTION = {
    "value": "",
    "label": "Auto (nearest station)",
    "_name": "",
    "_river": "",
}


async def _fetch_vigicrues_station_options(hass: HomeAssistant, lat: float, lon: float) -> list[dict]:
    """Return a list of nearby Vigicrues stations as SelectSelector option dicts."""
    options = [_VIGICRUES_AUTO_OPTION]
    try:
        url = (
            "https://hubeau.eaufrance.fr/api/v2/hydrometrie/referentiel/stations"
            f"?format=json&longitude={lon:.4f}&latitude={lat:.4f}&distance=50"
            "&en_service=true&size=20"
            "&fields=code_station,libelle_station,libelle_cours_eau"
        )
        session = async_get_clientsession(hass)
        async with session.get(url, timeout=aiohttp.ClientTimeout(total=10)) as resp:
            # Hub'Eau's referentiel/stations endpoint returns HTTP 206
            # (Partial Content) whenever the result set doesn't include
            # every matching station -- routine, not an error. Treat it
            # the same as 200 (see issue #133).
            if resp.status not in (200, 206):
                return options
            data = await resp.json()
    except (aiohttp.ClientError, TimeoutError, ValueError):
        return options

    for st in data.get("data", []):
        code = st.get("code_station", "").strip()
        name = (st.get("libelle_station") or code).strip()
        river = (st.get("libelle_cours_eau") or "").strip()
        if not code:
            continue
        label = f"{name} ({river})" if river else name
        options.append({"value": code, "label": label, "_name": name, "_river": river})

    return options


def _ensure_selected_stations_present(options: list[dict], existing: list[dict]) -> list[dict]:
    """Make sure previously-selected stations are always selectable.

    `_fetch_vigicrues_station_options` only returns stations within a fixed
    50 km radius (top 20 results) of the *current* lat/lon. If the forecast
    location changes, or the API/network is briefly unavailable, a
    previously-saved station can fall outside that result set. When that
    happens the SelectSelector silently can't show it as selected, even
    though `current_codes` still contains its code - it just looks empty
    in the UI. Re-inject any missing saved stations using their stored
    name/river so they always remain a valid, selected option.
    """
    known_codes = {o["value"] for o in options}
    for station in existing:
        code = (station.get("code") or "").strip()
        if not code or code in known_codes:
            continue
        name = station.get("name") or code
        river = station.get("river") or ""
        label = f"{name} ({river})" if river else name
        options.append({"value": code, "label": f"{label} (saved)", "_name": name, "_river": river})
        known_codes.add(code)
    return options


def _guess_defaults(hass: HomeAssistant) -> dict[str, str]:
    """Best-effort auto-detection of sensor entity IDs by name pattern."""
    guess: dict[str, str] = {}
    # Never offer this integration's own derived sensors as sources.
    ws_prefixes = {DEFAULT_PREFIX}
    for entry in hass.config_entries.async_entries(DOMAIN):
        prefix = entry.options.get(CONF_PREFIX) or entry.data.get(CONF_PREFIX)
        if prefix:
            ws_prefixes.add(prefix)
    candidates = [
        s.entity_id
        for s in hass.states.async_all()
        if s.entity_id.startswith("sensor.")
        and not any(s.entity_id.startswith(f"sensor.{pfx}_") for pfx in ws_prefixes)
    ]

    def pick(subs: list[str]) -> str | None:
        # First priority: Match exact weather station integration suffixes
        for sub in subs:
            for eid in candidates:
                if eid.endswith(sub) and (
                    "outdoor" in eid
                    or "absolute" in eid
                    or "wind" in eid
                    or "rain" in eid
                    or "precipitation" in eid
                    or "station" in eid
                    or "air" in eid
                ):
                    return eid
        # Second priority: Any matching suffix
        for sub in subs:
            for eid in candidates:
                if eid.endswith(sub):
                    return eid
        # Fallback: substring match
        for sub in subs:
            for eid in candidates:
                if sub in eid:
                    return eid
        return None

    mapping = {
        SRC_TEMP: [
            "_outdoor_temperature",
            "_air_temperature",
            "_temp_out",
            "ws_01_temperature",
            "ws90_temperature",
            "temperature",
        ],
        SRC_HUM: [
            "_outdoor_humidity",
            "_relative_humidity",
            "_humidity_out",
            "ws_01_humidity",
            "ws90_humidity",
            "humidity",
        ],
        SRC_PRESS: ["_absolute_pressure", "_station_pressure", "ws_01_pressure", "ws90_pressure", "pressure"],
        SRC_WIND: ["_wind_speed", "ws_01_speed_1", "speed_1"],
        SRC_GUST: ["_wind_gust", "ws_01_speed_2", "speed_2", "gust"],
        SRC_WIND_DIR: ["_wind_direction", "_wind_dir", "ws_01_direction", "direction"],
        SRC_RAIN_TOTAL: ["_rain_total", "_precipitation", "_yearly_rain", "ws_01_precipitation", "rainfall"],
        SRC_RAIN_YEAR: ["_yearly_rain", "_yearly_piezo_rain"],
        SRC_LUX: ["_illuminance", "ws_01_illuminance", "lux"],
        SRC_UV: ["_uv_index", "ws_01_uv_index", "uv"],
        SRC_DEW_POINT: ["_dew_point", "ws_01_dew_point"],
        SRC_BATTERY: ["_battery", "ws_01_battery", "ws90_battery", "wh90_battery"],
    }

    for k, subs in mapping.items():
        eid = pick(subs)
        if eid:
            guess[k] = eid
    return guess


def _auto_detect_elevation(hass: HomeAssistant) -> float:
    """Try to read elevation from multiple sources in priority order.

    Priority:
      1. HA system configuration (hass.config.elevation)
      2. Weather station entity attribute 'elevation' or 'altitude'
      3. Fall back to 0.0
    """
    # 1. HA system config
    try:
        elev = float(hass.config.elevation)
        if VALID_ELEVATION_MIN_M <= elev <= VALID_ELEVATION_MAX_M:
            _LOGGER.debug("Elevation auto-detected from HA config: %.1f m", elev)
            return round(elev, 1)
    except (TypeError, ValueError):
        pass

    # 2. Scan entity states for elevation/altitude attributes
    for state in hass.states.async_all():
        attrs = state.attributes
        for attr_key in ("elevation", "altitude", "elevation_m", "alt_m"):
            raw = attrs.get(attr_key)
            if raw is not None:
                try:
                    elev = float(raw)
                    if VALID_ELEVATION_MIN_M <= elev <= VALID_ELEVATION_MAX_M:
                        _LOGGER.debug(
                            "Elevation auto-detected from entity %s attr '%s': %.1f m",
                            state.entity_id,
                            attr_key,
                            elev,
                        )
                        return round(elev, 1)
                except (TypeError, ValueError):
                    continue

    return DEFAULT_ELEVATION_M


def _guess_hemisphere(hass: HomeAssistant) -> str:
    """Infer hemisphere from HA system latitude."""
    try:
        lat = float(hass.config.latitude)
        return "southern" if lat < 0 else "northern"
    except (TypeError, ValueError):
        return DEFAULT_HEMISPHERE


def _guess_climate_region(hass: HomeAssistant) -> str:
    """Best-effort climate region guess from HA lat/lon."""
    try:
        lat = float(hass.config.latitude)
        lon = float(hass.config.longitude)
    except (TypeError, ValueError):
        return DEFAULT_CLIMATE_REGION

    # Southern hemisphere
    if lat < 0:
        # South America east coast (Argentina, Uruguay, southern Brazil)
        if -75 <= lon <= -34:
            return "south_america_east"
        return "australia"
    # Scandinavia
    if lat > 55 and 5 <= lon <= 32:
        return "scandinavia"
    # Mediterranean
    if 30 <= lat <= 47 and -5 <= lon <= 40:
        return "mediterranean"
    # North America
    if -170 <= lon <= -50:
        return "north_america_east" if lon > -100 else "north_america_west"
    # Continental Europe (Central & Eastern Europe: east of 9°E north of the Alps,
    # or anywhere east of 15°E)
    if lon > 15 or (47 <= lat <= 55 and lon > 9):
        return "continental_europe"
    # Default Atlantic Europe
    return "atlantic_europe"


def _is_imperial(units_mode: str, hass: HomeAssistant) -> bool:
    m = (units_mode or "auto").lower()
    if m == "imperial":
        return True
    if m == "metric":
        return False
    try:
        temp_unit = hass.config.units.temperature_unit
        return isinstance(temp_unit, str) and temp_unit != "°C"
    except Exception:
        return False


_GUST_UNIT_FACTORS: dict[str, float] = {"m/s": 1.0, "km/h": 3.6, "mph": 2.23694, "kn": 1.94384}
_WIND_KMH_DISPLAY_FACTORS: dict[str, float] = {"km/h": 1.0, "m/s": 1.0 / 3.6, "mph": 0.62137119, "kn": 0.5399568}


def _convert_gust_to_display(ms: float, wind_unit: str) -> float:
    return ms * _GUST_UNIT_FACTORS.get(wind_unit, 1.0)


def _convert_gust_to_ms(val: float, wind_unit: str) -> float:
    return val / _GUST_UNIT_FACTORS.get(wind_unit, 1.0)


def _convert_wind_kmh_to_display(kmh: float, wind_unit: str) -> float:
    return kmh * _WIND_KMH_DISPLAY_FACTORS.get(wind_unit, 1.0)


def _convert_wind_display_to_kmh(val: float, wind_unit: str) -> float:
    return val / _WIND_KMH_DISPLAY_FACTORS.get(wind_unit, 1.0)


def _convert_rain_to_display(mmph: float, rain_unit: str) -> float:
    return mmph / 25.4 if rain_unit == "in" else mmph


def _convert_rain_to_mmph(val: float, rain_unit: str) -> float:
    return val * 25.4 if rain_unit == "in" else val


def _convert_temp_to_display(c: float, imperial: bool) -> float:
    return (c * 9.0 / 5.0) + 32.0 if imperial else c


def _convert_temp_to_c(val: float, imperial: bool) -> float:
    return (val - 32.0) * 5.0 / 9.0 if imperial else val


def _effective_temp_unit(temp_unit_conf: str, imperial: bool) -> str:
    """Resolve the effective display/input temperature unit symbol."""
    if temp_unit_conf == "F":
        return "°F"
    if temp_unit_conf == "C":
        return "°C"
    return "°F" if imperial else "°C"


def _build_optional_sources_fields(defaults: dict[str, str], soil_unit: str) -> dict[Any, Any]:
    """Build schema fields for optional source mapping steps."""
    fields: dict[Any, Any] = {}
    for k in OPTIONAL_SOURCES:
        key = vol.Optional(k, description={"suggested_value": defaults[k]}) if k in defaults else vol.Optional(k)
        fields[key] = _ENTITY_SELECTOR
        if k == SRC_SOIL_MOISTURE:
            fields[vol.Optional(CONF_SOIL_MOISTURE_UNIT, default=soil_unit)] = selector.SelectSelector(
                selector.SelectSelectorConfig(
                    options=list(SOIL_MOISTURE_UNIT_OPTIONS),
                    mode="dropdown",
                    translation_key="soil_moisture_unit",
                )
            )
    return fields


# Plain sensor selector — no device_class filter (fixes issue #41: sensors mis-routed into wrong slots)
_ENTITY_SELECTOR = selector.EntitySelector(selector.EntitySelectorConfig(domain="sensor"))
# v3.0.0 - PV energy meters for the local PV forecast (the Energy dashboard's solar meters)
_PV_METER_SELECTOR = selector.EntitySelector(
    selector.EntitySelectorConfig(domain="sensor", device_class="energy", multiple=True)
)


def _pv_meter_list(value: Any) -> list[str]:
    """Selected PV meters as a sorted list without blanks or duplicates."""
    if isinstance(value, str):
        value = [value]
    if not isinstance(value, (list, tuple)):
        return []
    return sorted({str(v).strip() for v in value if isinstance(v, str) and v.strip()})


# ---------------------------------------------------------------------------
# Shared validation helpers
# ---------------------------------------------------------------------------


def _validate_numeric_sensor(hass: HomeAssistant, eid: str, allow_unknown: bool = True) -> str | None:
    """Validate that a sensor entity exists and has a numeric state.

    Returns an error key string on failure, or ``None`` when acceptable.
    Device-class filtering has been removed (issue #41) - any numeric sensor
    is accepted regardless of its declared device_class.

    Shared by both the config flow and the options flow so source-sensor
    validation behaves identically in either (issue #70).

    Entities registered in Home Assistant that have not yet published a state
    (e.g. after a reboot or pending webhook updates from integrations like
    Ecowitt) or sit at 'unknown'/'unavailable' are accepted (issues #88, #149).
    """
    if not eid or not isinstance(eid, str):
        return "entity_not_found"
    eid = eid.strip()

    st = hass.states.get(eid)
    if st is None:
        # Check entity registry in case the entity exists in Home Assistant but
        # has not published a state to the state machine yet (e.g. after a reboot,
        # during integration startup, or for webhook/push-based stations like Ecowitt).
        try:
            from unittest.mock import MagicMock, Mock

            from homeassistant.helpers import entity_registry as er

            if (isinstance(getattr(hass, "data", None), dict) and er.DATA_REGISTRY in hass.data) or isinstance(
                er.async_get, (Mock, MagicMock)
            ):
                reg = er.async_get(hass)
                if reg is not None and reg.async_get(eid) is not None:
                    return None
        except Exception:
            pass

        _LOGGER.warning("Source sensor validation: %r not found in Home Assistant states or entity registry", eid)
        return "entity_not_found"

    if st.state in ("unknown", "unavailable"):
        return None

    try:
        float(st.state)
    except (ValueError, TypeError):
        _LOGGER.warning("Source sensor validation: %r state %r is not numeric", eid, st.state)
        return "not_numeric"
    return None


# Optional sources allowed to be unknown during setup: lightning sensors can
# be idle outside an event, and annual rain may await a station update.
# Kept for backwards compatibility with callers referencing this set (issue #88).
_ALLOW_UNKNOWN_SOURCE_KEYS = {SRC_LIGHTNING_DISTANCE, SRC_LIGHTNING_AZIMUTH, SRC_LIGHTNING_COUNT, SRC_RAIN_YEAR}


def _merge_submitted_sources(defaults: dict[str, str], user_input: dict[str, Any], keys: list[str]) -> dict[str, str]:
    """Overlay a form submission onto the pre-fill defaults.

    The required/optional source-mapping steps recompute ``defaults`` from
    the guessed values or the stored config entry on every render. If one
    field on the page fails validation, the whole form is re-shown.

    Every field in ``keys`` is a field on the active form:
    - If present with a non-empty entity_id, it updates the default.
    - If cleared by the user (omitted from the submission payload by Home
      Assistant's frontend, or submitted as None / empty string), it is removed
      from defaults so it does not reappear pre-filled on re-render (issue #149).
    """
    merged = dict(defaults)
    for k in keys:
        val = user_input.get(k)
        if val:
            merged[k] = str(val).strip()
        else:
            merged.pop(k, None)
    return merged


# ---------------------------------------------------------------------------
# Config Flow
# ---------------------------------------------------------------------------


class WSStationConfigFlow(SharedFlowSteps, config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = CONFIG_VERSION

    @classmethod
    def async_get_options_flow(cls, config_entry: config_entries.ConfigEntry):
        return WSStationOptionsFlowHandler()

    def __init__(self):
        self._data: dict[str, Any] = {}
        self._step_history: list[str] = []

    def _show_step(
        self,
        step_id: str,
        data_schema: vol.Schema,
        errors: dict | None = None,
        last_step: bool = False,
        description_placeholders: dict | None = None,
    ):
        """Wrapper around async_show_form that adds back-button and tracks history."""
        # Avoid duplicating the same step when re-rendering due to validation errors
        if not self._step_history or self._step_history[-1] != step_id:
            self._step_history.append(step_id)
        # Add go-back toggle to every step except the first one
        if step_id != "user" and len(self._step_history) > 1:
            try:
                extended = {**data_schema.schema, vol.Optional("_go_back", default=False): bool}
                data_schema = vol.Schema(extended)
            except Exception:  # noqa: BLE001
                pass
        return self.async_show_form(
            step_id=step_id,
            data_schema=data_schema,
            errors=errors or {},
            last_step=last_step,
            description_placeholders=description_placeholders,
        )

    async def _handle_back(self, user_input: dict[str, Any]) -> dict | None:
        """If user toggled _go_back, navigate to previous step. Returns None if not going back."""
        if not user_input.pop("_go_back", False):
            return None
        if len(self._step_history) >= 2:
            self._step_history.pop()  # remove current step
            prev = self._step_history.pop()  # pop previous (it will re-push itself via _show_step)
            handler = getattr(self, f"async_step_{prev}", None)
            if handler:
                return await handler()
        return None

    def _validate_numeric_sensor(self, eid: str, source_key: str | None = None) -> str | None:
        """Validate a source sensor (delegates to the shared module-level helper).

        When ``source_key`` identifies a sensor that is normally idle/"unknown"
        outside of an active event (lightning distance/azimuth/count), the
        "unknown"/"unavailable" state is tolerated (issue #88).
        """
        allow_unknown = source_key in _ALLOW_UNKNOWN_SOURCE_KEYS
        return _validate_numeric_sensor(self.hass, eid, allow_unknown=allow_unknown)

    # ------------------------------------------------------------------
    # Step 1: Name & prefix
    # ------------------------------------------------------------------
    async def async_step_user(self, user_input: dict[str, Any] | None = None):
        if user_input is not None:
            self._data[CONF_NAME] = str(user_input.get(CONF_NAME) or DEFAULT_NAME)
            self._data[CONF_PREFIX] = _sanitize_prefix(str(user_input.get(CONF_PREFIX) or DEFAULT_PREFIX))
            await self.async_set_unique_id(self._data[CONF_PREFIX])
            self._abort_if_unique_id_configured()
            return await self.async_step_required_sources()

        return self._show_step(
            step_id="user",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_NAME, default=DEFAULT_NAME): str,
                    vol.Required(CONF_PREFIX, default=DEFAULT_PREFIX): str,
                }
            ),
            last_step=False,
        )

    # ------------------------------------------------------------------
    # Step 2: Required sensor mapping
    # ------------------------------------------------------------------
    async def async_step_required_sources(self, user_input: dict[str, Any] | None = None):
        defaults = _guess_defaults(self.hass)
        errors: dict[str, str] = {}

        if user_input is not None:
            back = await self._handle_back(user_input)
            if back:
                return back
            for k in REQUIRED_SOURCES:
                eid = user_input.get(k)
                if not eid:
                    errors[k] = "required"
                else:
                    err = self._validate_numeric_sensor(eid, source_key=k)
                    if err:
                        errors[k] = err
            if not errors:
                sources = {k: user_input[k].strip() for k in REQUIRED_SOURCES}
                self._data[CONF_SOURCES] = sources
                return await self.async_step_optional_sources()
            defaults = _merge_submitted_sources(defaults, user_input, REQUIRED_SOURCES)

        fields = {vol.Required(k, default=defaults.get(k)): _ENTITY_SELECTOR for k in REQUIRED_SOURCES}
        return self._show_step(
            step_id="required_sources",
            data_schema=vol.Schema(fields),
            errors=errors,
            last_step=False,
        )

    # ------------------------------------------------------------------
    # Step 3: Optional sensor mapping
    # ------------------------------------------------------------------
    async def async_step_optional_sources(self, user_input: dict[str, Any] | None = None):
        defaults = _guess_defaults(self.hass)
        errors: dict[str, str] = {}
        soil_unit = str(
            self._data.get(CONF_SOIL_MOISTURE_UNIT, DEFAULT_SOIL_MOISTURE_UNIT) or DEFAULT_SOIL_MOISTURE_UNIT
        )

        if user_input is not None:
            back = await self._handle_back(user_input)
            if back:
                return back
            soil_unit = str(user_input.get(CONF_SOIL_MOISTURE_UNIT, soil_unit) or DEFAULT_SOIL_MOISTURE_UNIT)
            sources = dict(self._data.get(CONF_SOURCES, {}))
            for k in OPTIONAL_SOURCES:
                eid = user_input.get(k)
                if not eid:
                    continue
                err = self._validate_numeric_sensor(eid, source_key=k)
                if err:
                    errors[k] = err
                else:
                    sources[k] = eid.strip()
            if not errors:
                self._data[CONF_SOURCES] = sources
                self._data[CONF_SOIL_MOISTURE_UNIT] = soil_unit
                return await self.async_step_location()
            defaults = _merge_submitted_sources(defaults, user_input, OPTIONAL_SOURCES)

        # fmt: off
        # Use description={"suggested_value": ...} rather than default=... for
        # entity selectors so guessed/existing entities remain genuinely clearable
        # (issue #135).
        fields = _build_optional_sources_fields(defaults, soil_unit)
        # fmt: on
        return self._show_step(
            step_id="optional_sources",
            data_schema=vol.Schema(fields),
            errors=errors,
            last_step=False,
        )

    # ------------------------------------------------------------------
    # Step 4: Location - hemisphere, climate region, elevation
    # ------------------------------------------------------------------
    async def async_step_location(self, user_input: dict[str, Any] | None = None):
        errors: dict[str, str] = {}

        auto_elev = _auto_detect_elevation(self.hass)
        auto_hemi = _guess_hemisphere(self.hass)
        auto_region = _guess_climate_region(self.hass)

        if user_input is not None:
            back = await self._handle_back(user_input)
            if back:
                return back
            elev = float(user_input.get(CONF_ELEVATION_M, auto_elev))
            if not (VALID_ELEVATION_MIN_M <= elev <= VALID_ELEVATION_MAX_M):
                errors[CONF_ELEVATION_M] = "elevation_out_of_range"

            if not errors:
                self._data[CONF_HEMISPHERE] = user_input[CONF_HEMISPHERE]
                self._data[CONF_CLIMATE_REGION] = user_input[CONF_CLIMATE_REGION]
                self._data[CONF_ELEVATION_M] = elev
                return await self.async_step_display()

        return self._show_step(
            step_id="location",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_HEMISPHERE, default=auto_hemi): selector.SelectSelector(
                        selector.SelectSelectorConfig(
                            options=HEMISPHERE_OPTIONS,
                            mode="list",
                            translation_key="hemisphere",
                        )
                    ),
                    vol.Required(CONF_CLIMATE_REGION, default=auto_region): selector.SelectSelector(
                        selector.SelectSelectorConfig(
                            options=CLIMATE_REGION_OPTIONS,
                            mode="dropdown",
                            translation_key="climate_region",
                        )
                    ),
                    vol.Optional(CONF_ELEVATION_M, default=auto_elev): selector.NumberSelector(
                        selector.NumberSelectorConfig(
                            min=VALID_ELEVATION_MIN_M,
                            max=VALID_ELEVATION_MAX_M,
                            step=1,
                            mode="box",
                            unit_of_measurement="m",
                        )
                    ),
                }
            ),
            errors=errors,
            last_step=False,
        )

    # ------------------------------------------------------------------
    # Step 5: Display units
    # ------------------------------------------------------------------
    async def async_step_display(self, user_input: dict[str, Any] | None = None):
        if user_input is not None:
            back = await self._handle_back(user_input)
            if back:
                return back
            self._data[CONF_UNITS_MODE] = user_input[CONF_UNITS_MODE]
            self._data[CONF_TEMP_UNIT] = user_input[CONF_TEMP_UNIT]
            self._data[CONF_WIND_UNIT] = user_input[CONF_WIND_UNIT]
            self._data[CONF_PRESSURE_UNIT] = user_input[CONF_PRESSURE_UNIT]
            self._data[CONF_RAIN_UNIT] = user_input[CONF_RAIN_UNIT]
            self._data[CONF_DISTANCE_UNIT] = user_input[CONF_DISTANCE_UNIT]
            self._data[CONF_ALTITUDE_UNIT] = user_input[CONF_ALTITUDE_UNIT]
            return await self.async_step_forecast()

        # Guess sensible defaults from HA unit system
        try:
            is_metric = self.hass.config.units.temperature_unit == "°C"
            default_units = "metric" if is_metric else "imperial"
            default_temp = "C" if is_metric else "F"
        except Exception:
            default_units = DEFAULT_UNITS_MODE
            default_temp = DEFAULT_TEMP_UNIT

        return self._show_step(
            step_id="display",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_UNITS_MODE, default=default_units): selector.SelectSelector(
                        selector.SelectSelectorConfig(
                            options=["auto", "metric", "imperial"],
                            mode="list",
                            translation_key="units_mode",
                        )
                    ),
                    vol.Required(CONF_TEMP_UNIT, default=default_temp): selector.SelectSelector(
                        selector.SelectSelectorConfig(
                            options=[
                                {"value": "auto", "label": "Auto"},
                                {"value": "C", "label": "Celsius (°C)"},
                                {"value": "F", "label": "Fahrenheit (°F)"},
                            ],
                            mode="list",
                        )
                    ),
                    vol.Required(CONF_WIND_UNIT, default=DEFAULT_WIND_UNIT): selector.SelectSelector(
                        selector.SelectSelectorConfig(
                            options=[{"value": o, "label": o} for o in WIND_UNIT_OPTIONS], mode="list"
                        )
                    ),
                    vol.Required(CONF_PRESSURE_UNIT, default=DEFAULT_PRESSURE_UNIT): selector.SelectSelector(
                        selector.SelectSelectorConfig(
                            options=[{"value": o, "label": o} for o in PRESSURE_UNIT_OPTIONS], mode="list"
                        )
                    ),
                    vol.Required(CONF_RAIN_UNIT, default=DEFAULT_RAIN_UNIT): selector.SelectSelector(
                        selector.SelectSelectorConfig(
                            options=[{"value": o, "label": o} for o in RAIN_UNIT_OPTIONS], mode="list"
                        )
                    ),
                    vol.Required(CONF_DISTANCE_UNIT, default=DEFAULT_DISTANCE_UNIT): selector.SelectSelector(
                        selector.SelectSelectorConfig(
                            options=[{"value": o, "label": o} for o in DISTANCE_UNIT_OPTIONS], mode="list"
                        )
                    ),
                    vol.Required(CONF_ALTITUDE_UNIT, default=DEFAULT_ALTITUDE_UNIT): selector.SelectSelector(
                        selector.SelectSelectorConfig(
                            options=[{"value": o, "label": o} for o in ALTITUDE_UNIT_OPTIONS], mode="list"
                        )
                    ),
                }
            ),
            last_step=False,
        )

    # ------------------------------------------------------------------
    # Step 6: Forecast
    # ------------------------------------------------------------------
    async def async_step_forecast(self, user_input: dict[str, Any] | None = None):
        if user_input is not None:
            back = await self._handle_back(user_input)
            if back:
                return back
            self._data.update(user_input)
            if user_input.get(CONF_FORECAST_PROVIDER) in PROVIDERS_REQUIRING_API_KEY:
                return await self.async_step_forecast_api_key()
            if user_input.get(CONF_FORECAST_PROVIDER) in PROVIDERS_REQUIRING_ENTITY:
                return await self.async_step_forecast_entity()
            return await self.async_step_features()

        default_lat = getattr(self.hass.config, "latitude", 0.0) or 0.0
        default_lon = getattr(self.hass.config, "longitude", 0.0) or 0.0

        return self._show_step(
            step_id="forecast",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_FORECAST_ENABLED, default=DEFAULT_FORECAST_ENABLED): selector.BooleanSelector(),
                    vol.Optional(
                        CONF_FORECAST_INTERVAL_MIN, default=DEFAULT_FORECAST_INTERVAL_MIN
                    ): selector.NumberSelector(
                        selector.NumberSelectorConfig(min=10, max=180, step=5, mode="box", unit_of_measurement="min")
                    ),
                    vol.Optional(CONF_FORECAST_LAT, default=round(default_lat, 4)): selector.NumberSelector(
                        selector.NumberSelectorConfig(min=-90, max=90, step=0.001, mode="box")
                    ),
                    vol.Optional(CONF_FORECAST_LON, default=round(default_lon, 4)): selector.NumberSelector(
                        selector.NumberSelectorConfig(min=-180, max=180, step=0.001, mode="box")
                    ),
                    vol.Optional(CONF_FORECAST_PROVIDER, default=DEFAULT_FORECAST_PROVIDER): selector.SelectSelector(
                        selector.SelectSelectorConfig(
                            options=[
                                FORECAST_PROVIDER_OPEN_METEO,
                                FORECAST_PROVIDER_MET_NO,
                                FORECAST_PROVIDER_NWS,
                                FORECAST_PROVIDER_OWM,
                                FORECAST_PROVIDER_PIRATE,
                                FORECAST_PROVIDER_METEO_FRANCE,
                                FORECAST_PROVIDER_HA_ENTITY,
                            ],
                            mode=selector.SelectSelectorMode.LIST,
                            translation_key="forecast_provider",
                        )
                    ),
                }
            ),
            last_step=False,
        )

    # ------------------------------------------------------------------
    # Step 6b: HA weather entity selector (ha_weather_entity provider)
    # ------------------------------------------------------------------
    async def async_step_forecast_entity(self, user_input: dict[str, Any] | None = None):
        """Step: select the HA weather.* entity to use as forecast provider."""
        if user_input is not None:
            back = await self._handle_back(user_input)
            if back:
                return back
            self._data[CONF_FORECAST_ENTITY] = user_input.get(CONF_FORECAST_ENTITY, "")
            return await self.async_step_features()

        return self._show_step(
            step_id="forecast_entity",
            data_schema=vol.Schema(
                {
                    vol.Required(
                        CONF_FORECAST_ENTITY,
                        default=self._data.get(CONF_FORECAST_ENTITY, ""),
                    ): selector.EntitySelector(selector.EntitySelectorConfig(domain="weather")),
                    vol.Optional("_go_back", default=False): selector.BooleanSelector(),
                }
            ),
            last_step=False,
        )

    # ------------------------------------------------------------------
    # Step 6c: API key for providers that require one
    # ------------------------------------------------------------------
    async def async_step_forecast_api_key(self, user_input: dict[str, Any] | None = None):
        """Step: API key for forecast providers that require one."""
        if user_input is not None:
            back = await self._handle_back(user_input)
            if back:
                return back
            self._data.update(user_input)
            return await self.async_step_features()

        provider = self._data.get(CONF_FORECAST_PROVIDER, "")
        provider_labels = {
            FORECAST_PROVIDER_OWM: "OpenWeatherMap",
            FORECAST_PROVIDER_PIRATE: "Pirate Weather",
            FORECAST_PROVIDER_METEO_FRANCE: "Météo France",
        }
        provider_api_urls = {
            FORECAST_PROVIDER_OWM: "https://openweathermap.org/api",
            FORECAST_PROVIDER_PIRATE: "https://pirateweather.net/en/latest/",
            FORECAST_PROVIDER_METEO_FRANCE: "https://portail-api.meteofrance.fr/",
        }
        provider_name = provider_labels.get(provider, provider)
        api_url = provider_api_urls.get(provider, "")

        return self._show_step(
            step_id="forecast_api_key",
            data_schema=vol.Schema(
                {
                    vol.Required(
                        CONF_FORECAST_API_KEY,
                        default=self._data.get(CONF_FORECAST_API_KEY, ""),
                    ): selector.TextSelector(selector.TextSelectorConfig(type=selector.TextSelectorType.PASSWORD)),
                    vol.Optional("_go_back", default=False): selector.BooleanSelector(),
                }
            ),
            description_placeholders={"provider_name": provider_name, "api_url": api_url},
            last_step=False,
        )

    # ------------------------------------------------------------------
    # Step 7: Features (toggle advanced sensor groups)
    # ------------------------------------------------------------------
    async def async_step_features(self, user_input: dict[str, Any] | None = None):
        if user_input is not None:
            back = await self._handle_back(user_input)
            if back:
                return back
            self._data[CONF_ENABLE_ZAMBRETTI] = True  # always enabled (non-disableable)
            self._data[CONF_ENABLE_DISPLAY_SENSORS] = bool(user_input.get(CONF_ENABLE_DISPLAY_SENSORS, True))
            # v0.3.0: removed laundry/stargazing/running/degree_days/metar/cwop/export toggles
            self._data[CONF_ENABLE_FIRE_RISK] = bool(user_input.get(CONF_ENABLE_FIRE_RISK, False))
            self._data[CONF_ENABLE_FOG] = bool(user_input.get(CONF_ENABLE_FOG, False))
            self._data[CONF_ENABLE_THUNDERSTORM] = bool(user_input.get(CONF_ENABLE_THUNDERSTORM, False))
            self._data[CONF_ENABLE_SEA_TEMP] = bool(user_input.get(CONF_ENABLE_SEA_TEMP, False))
            self._data[CONF_ENABLE_WUNDERGROUND] = bool(user_input.get(CONF_ENABLE_WUNDERGROUND, False))
            self._data[CONF_ENABLE_AIR_QUALITY] = bool(user_input.get(CONF_ENABLE_AIR_QUALITY, False))
            self._data[CONF_ENABLE_POLLEN] = bool(user_input.get(CONF_ENABLE_POLLEN, False))
            self._data[CONF_ENABLE_MOON] = bool(user_input.get(CONF_ENABLE_MOON, False))
            self._data[CONF_ENABLE_SOLAR_FORECAST] = bool(user_input.get(CONF_ENABLE_SOLAR_FORECAST, False))
            self._data[CONF_ENABLE_COMFORT_INDICES] = bool(
                user_input.get(CONF_ENABLE_COMFORT_INDICES, DEFAULT_ENABLE_COMFORT_INDICES)
            )
            self._data[CONF_ENABLE_VIGILANCE_METEO] = bool(user_input.get(CONF_ENABLE_VIGILANCE_METEO, False))
            self._data[CONF_ENABLE_VIGICRUES] = bool(user_input.get(CONF_ENABLE_VIGICRUES, False))
            self._data[CONF_ENABLE_DIAGNOSTICS] = bool(user_input.get(CONF_ENABLE_DIAGNOSTICS, False))
            self._data[CONF_ENABLE_FWI_COMPONENTS] = bool(user_input.get(CONF_ENABLE_FWI_COMPONENTS, False))
            self._data[CONF_ENABLE_ADVANCED_SENSORS] = bool(user_input.get(CONF_ENABLE_ADVANCED_SENSORS, False))
            self._data[CONF_ENABLE_NOWCAST] = bool(user_input.get(CONF_ENABLE_NOWCAST, False))
            self._data[CONF_ENABLE_NEIGHBOR_QC] = bool(
                user_input.get(CONF_ENABLE_NEIGHBOR_QC, DEFAULT_ENABLE_NEIGHBOR_QC)
            )
            # v2.0 feature toggles
            self._data[CONF_ENABLE_DEGREE_DAYS] = bool(
                user_input.get(CONF_ENABLE_DEGREE_DAYS, DEFAULT_ENABLE_DEGREE_DAYS)
            )
            self._data[CONF_ENABLE_LIGHTNING] = bool(user_input.get(CONF_ENABLE_LIGHTNING, DEFAULT_ENABLE_LIGHTNING))
            self._data[CONF_ENABLE_INDOOR] = bool(user_input.get(CONF_ENABLE_INDOOR, DEFAULT_ENABLE_INDOOR))
            self._data[CONF_ENABLE_SOIL] = bool(user_input.get(CONF_ENABLE_SOIL, DEFAULT_ENABLE_SOIL))
            self._data[CONF_ENABLE_SNOW] = bool(user_input.get(CONF_ENABLE_SNOW, DEFAULT_ENABLE_SNOW))
            self._data[CONF_ENABLE_WEATHERCLOUD] = bool(
                user_input.get(CONF_ENABLE_WEATHERCLOUD, DEFAULT_ENABLE_WEATHERCLOUD)
            )
            self._data[CONF_ENABLE_PWSWEATHER] = bool(user_input.get(CONF_ENABLE_PWSWEATHER, DEFAULT_ENABLE_PWSWEATHER))
            self._data[CONF_ENABLE_WOW] = bool(user_input.get(CONF_ENABLE_WOW, DEFAULT_ENABLE_WOW))
            self._data[CONF_ENABLE_AWEKAS] = bool(user_input.get(CONF_ENABLE_AWEKAS, DEFAULT_ENABLE_AWEKAS))
            self._data[CONF_ENABLE_MQTT] = bool(user_input.get(CONF_ENABLE_MQTT, DEFAULT_ENABLE_MQTT))
            self._data[CONF_ENABLE_OWM_STATIONS] = bool(
                user_input.get(CONF_ENABLE_OWM_STATIONS, DEFAULT_ENABLE_OWM_STATIONS)
            )
            self._data[CONF_ENABLE_WINDY] = bool(user_input.get(CONF_ENABLE_WINDY, DEFAULT_ENABLE_WINDY))
            self._data[CONF_ENABLE_CWOP] = bool(user_input.get(CONF_ENABLE_CWOP, DEFAULT_ENABLE_CWOP))
            self._data[CONF_ENABLE_AUTO_CALIBRATION] = bool(
                user_input.get(CONF_ENABLE_AUTO_CALIBRATION, DEFAULT_ENABLE_AUTO_CALIBRATION)
            )
            self._data[CONF_ENABLE_CLIMATE_NORMALS] = bool(
                user_input.get(CONF_ENABLE_CLIMATE_NORMALS, DEFAULT_ENABLE_CLIMATE_NORMALS)
            )
            self._data[CONF_ENABLE_PATTERN_FORECAST] = bool(
                user_input.get(CONF_ENABLE_PATTERN_FORECAST, DEFAULT_ENABLE_PATTERN_FORECAST)
            )
            # v2.11: the internet-lightning question only appears when it can matter
            if internet_choice_needed(self.hass, self._data):
                return await self.async_step_pattern_forecast()
            return await self._features_chain()

        return self._show_step(
            step_id="features",
            data_schema=self._features_schema(),
            last_step=False,
        )

    async def async_step_pattern_forecast(self, user_input: dict[str, Any] | None = None):
        """Pattern Forecast storm data source (only when no lightning detector is mapped
        but the Blitzortung integration is present)."""
        if user_input is not None:
            back = await self._handle_back(user_input)
            if back:
                return back
            self._data[CONF_PATTERN_STORM_INTERNET_LIGHTNING] = bool(
                user_input.get(CONF_PATTERN_STORM_INTERNET_LIGHTNING, DEFAULT_PATTERN_STORM_INTERNET_LIGHTNING)
            )
            return await self._features_chain()

        return self._show_step(
            step_id="pattern_forecast",
            data_schema=vol.Schema(
                {
                    vol.Optional(
                        CONF_PATTERN_STORM_INTERNET_LIGHTNING,
                        default=self._data.get(
                            CONF_PATTERN_STORM_INTERNET_LIGHTNING, DEFAULT_PATTERN_STORM_INTERNET_LIGHTNING
                        ),
                    ): selector.BooleanSelector(),
                }
            ),
            last_step=False,
        )

    async def _features_chain(self):
        """Route on to the first enabled feature sub-step (or the alerts step)."""
        # Navigation chain
        if self._data[CONF_ENABLE_SEA_TEMP]:
            return await self.async_step_sea_temp()
        if self._data[CONF_ENABLE_WUNDERGROUND]:
            return await self.async_step_wunderground()
        if self._data[CONF_ENABLE_AIR_QUALITY]:
            return await self.async_step_air_quality()
        if self._data[CONF_ENABLE_POLLEN]:
            return await self.async_step_pollen()
        if self._data[CONF_ENABLE_SOLAR_FORECAST]:
            return await self.async_step_solar_forecast()
        if self._data[CONF_ENABLE_VIGICRUES]:
            return await self.async_step_vigicrues_station()
        if self._data[CONF_ENABLE_INDOOR]:
            return await self.async_step_indoor_rooms()
        if self._data[CONF_ENABLE_WEATHERCLOUD]:
            return await self.async_step_weathercloud()
        if self._data[CONF_ENABLE_PWSWEATHER]:
            return await self.async_step_pwsweather()
        if self._data[CONF_ENABLE_WOW]:
            return await self.async_step_wow()
        if self._data[CONF_ENABLE_AWEKAS]:
            return await self.async_step_awekas()
        if self._data[CONF_ENABLE_OWM_STATIONS]:
            return await self.async_step_owm_stations()
        if self._data[CONF_ENABLE_WINDY]:
            return await self.async_step_windy()
        if self._data[CONF_ENABLE_CWOP]:
            return await self.async_step_cwop()
        if self._data[CONF_ENABLE_MQTT]:
            return await self.async_step_mqtt_config()
        return await self.async_step_alerts()

    def _features_schema(self) -> vol.Schema:
        return vol.Schema(
            {
                vol.Optional(
                    CONF_ENABLE_DISPLAY_SENSORS, default=DEFAULT_ENABLE_DISPLAY_SENSORS
                ): selector.BooleanSelector(),
                vol.Optional(CONF_ENABLE_FIRE_RISK, default=DEFAULT_ENABLE_FIRE_RISK): selector.BooleanSelector(),
                vol.Optional(CONF_ENABLE_FOG, default=DEFAULT_ENABLE_FOG): selector.BooleanSelector(),
                vol.Optional(CONF_ENABLE_THUNDERSTORM, default=DEFAULT_ENABLE_THUNDERSTORM): selector.BooleanSelector(),
                vol.Optional(CONF_ENABLE_SEA_TEMP, default=DEFAULT_ENABLE_SEA_TEMP): selector.BooleanSelector(),
                vol.Optional(CONF_ENABLE_WUNDERGROUND, default=DEFAULT_ENABLE_WUNDERGROUND): selector.BooleanSelector(),
                vol.Optional(CONF_ENABLE_AIR_QUALITY, default=DEFAULT_ENABLE_AIR_QUALITY): selector.BooleanSelector(),
                vol.Optional(CONF_ENABLE_POLLEN, default=DEFAULT_ENABLE_POLLEN): selector.BooleanSelector(),
                vol.Optional(CONF_ENABLE_MOON, default=DEFAULT_ENABLE_MOON): selector.BooleanSelector(),
                vol.Optional(
                    CONF_ENABLE_SOLAR_FORECAST, default=DEFAULT_ENABLE_SOLAR_FORECAST
                ): selector.BooleanSelector(),
                vol.Optional(
                    CONF_ENABLE_COMFORT_INDICES, default=DEFAULT_ENABLE_COMFORT_INDICES
                ): selector.BooleanSelector(),
                vol.Optional(
                    CONF_ENABLE_VIGILANCE_METEO, default=DEFAULT_ENABLE_VIGILANCE_METEO
                ): selector.BooleanSelector(),
                vol.Optional(CONF_ENABLE_VIGICRUES, default=DEFAULT_ENABLE_VIGICRUES): selector.BooleanSelector(),
                vol.Optional(CONF_ENABLE_DIAGNOSTICS, default=DEFAULT_ENABLE_DIAGNOSTICS): selector.BooleanSelector(),
                vol.Optional(
                    CONF_ENABLE_FWI_COMPONENTS, default=DEFAULT_ENABLE_FWI_COMPONENTS
                ): selector.BooleanSelector(),
                vol.Optional(
                    CONF_ENABLE_ADVANCED_SENSORS, default=DEFAULT_ENABLE_ADVANCED_SENSORS
                ): selector.BooleanSelector(),
                vol.Optional(CONF_ENABLE_NOWCAST, default=DEFAULT_ENABLE_NOWCAST): selector.BooleanSelector(),
                vol.Optional(CONF_ENABLE_NEIGHBOR_QC, default=DEFAULT_ENABLE_NEIGHBOR_QC): selector.BooleanSelector(),
                # v2.0 feature toggles
                vol.Optional(CONF_ENABLE_DEGREE_DAYS, default=DEFAULT_ENABLE_DEGREE_DAYS): selector.BooleanSelector(),
                vol.Optional(CONF_ENABLE_LIGHTNING, default=DEFAULT_ENABLE_LIGHTNING): selector.BooleanSelector(),
                vol.Optional(CONF_ENABLE_INDOOR, default=DEFAULT_ENABLE_INDOOR): selector.BooleanSelector(),
                vol.Optional(CONF_ENABLE_SOIL, default=DEFAULT_ENABLE_SOIL): selector.BooleanSelector(),
                vol.Optional(CONF_ENABLE_SNOW, default=DEFAULT_ENABLE_SNOW): selector.BooleanSelector(),
                vol.Optional(CONF_ENABLE_WEATHERCLOUD, default=DEFAULT_ENABLE_WEATHERCLOUD): selector.BooleanSelector(),
                vol.Optional(CONF_ENABLE_PWSWEATHER, default=DEFAULT_ENABLE_PWSWEATHER): selector.BooleanSelector(),
                vol.Optional(CONF_ENABLE_WOW, default=DEFAULT_ENABLE_WOW): selector.BooleanSelector(),
                vol.Optional(CONF_ENABLE_AWEKAS, default=DEFAULT_ENABLE_AWEKAS): selector.BooleanSelector(),
                vol.Optional(CONF_ENABLE_OWM_STATIONS, default=DEFAULT_ENABLE_OWM_STATIONS): selector.BooleanSelector(),
                vol.Optional(CONF_ENABLE_WINDY, default=DEFAULT_ENABLE_WINDY): selector.BooleanSelector(),
                vol.Optional(CONF_ENABLE_CWOP, default=DEFAULT_ENABLE_CWOP): selector.BooleanSelector(),
                vol.Optional(CONF_ENABLE_MQTT, default=DEFAULT_ENABLE_MQTT): selector.BooleanSelector(),
                vol.Optional(
                    CONF_ENABLE_AUTO_CALIBRATION, default=DEFAULT_ENABLE_AUTO_CALIBRATION
                ): selector.BooleanSelector(),
                vol.Optional(
                    CONF_ENABLE_CLIMATE_NORMALS, default=DEFAULT_ENABLE_CLIMATE_NORMALS
                ): selector.BooleanSelector(),
                vol.Optional(
                    CONF_ENABLE_PATTERN_FORECAST, default=DEFAULT_ENABLE_PATTERN_FORECAST
                ): selector.BooleanSelector(),
            }
        )

    # ------------------------------------------------------------------
    # Step 7b: Sea temperature location (only shown if sea temp enabled)
    # ------------------------------------------------------------------
    async def async_step_sea_temp(self, user_input: dict[str, Any] | None = None):
        if user_input is not None:
            back = await self._handle_back(user_input)
            if back:
                return back
            self._data[CONF_SEA_TEMP_LAT] = user_input.get(CONF_SEA_TEMP_LAT)
            self._data[CONF_SEA_TEMP_LON] = user_input.get(CONF_SEA_TEMP_LON)
            if self._data.get(CONF_ENABLE_WUNDERGROUND):
                return await self.async_step_wunderground()
            if self._data.get(CONF_ENABLE_AIR_QUALITY):
                return await self.async_step_air_quality()
            if self._data.get(CONF_ENABLE_POLLEN):
                return await self.async_step_pollen()
            if self._data.get(CONF_ENABLE_SOLAR_FORECAST):
                return await self.async_step_solar_forecast()
            if self._data.get(CONF_ENABLE_VIGICRUES):
                return await self.async_step_vigicrues_station()
            if self._data.get(CONF_ENABLE_INDOOR):
                return await self.async_step_indoor_rooms()
            return await self._next_v2_step()

        default_lat = getattr(self.hass.config, "latitude", 0.0) or 0.0
        default_lon = getattr(self.hass.config, "longitude", 0.0) or 0.0

        return self._show_step(
            step_id="sea_temp",
            data_schema=vol.Schema(
                {
                    vol.Optional(CONF_SEA_TEMP_LAT, default=round(default_lat, 4)): selector.NumberSelector(
                        selector.NumberSelectorConfig(min=-90, max=90, step=0.001, mode="box")
                    ),
                    vol.Optional(CONF_SEA_TEMP_LON, default=round(default_lon, 4)): selector.NumberSelector(
                        selector.NumberSelectorConfig(min=-180, max=180, step=0.001, mode="box")
                    ),
                }
            ),
            last_step=False,
        )

    # ------------------------------------------------------------------
    # Step 7c: Degree days configuration  (v0.5.0)
    # ------------------------------------------------------------------
    # ------------------------------------------------------------------
    # Step 7d: METAR station configuration  (v0.5.0)
    # ------------------------------------------------------------------
    # ------------------------------------------------------------------
    # Step 7e: CWOP upload configuration  (v0.6.0)
    # ------------------------------------------------------------------
    # ------------------------------------------------------------------
    # Step 7f: Weather Underground configuration  (v0.6.0)
    # ------------------------------------------------------------------
    async def async_step_wunderground(self, user_input: dict[str, Any] | None = None):
        errors: dict[str, str] = {}
        if user_input is not None:
            back = await self._handle_back(user_input)
            if back:
                return back
            station_id = str(user_input.get(CONF_WU_STATION_ID, "")).strip()
            api_key = str(user_input.get(CONF_WU_API_KEY, "")).strip()
            if not station_id or not api_key:
                # Missing credentials - silently disable WU and skip
                self._data[CONF_ENABLE_WUNDERGROUND] = False
                self._data[CONF_WU_STATION_ID] = ""
                self._data[CONF_WU_API_KEY] = ""
            else:
                # Validate credentials
                valid, err = await _validate_wu_credentials(self.hass, station_id, api_key)
                if not valid:
                    errors[CONF_WU_API_KEY] = err or "invalid_api_key"
                else:
                    self._data[CONF_WU_STATION_ID] = station_id
                    self._data[CONF_WU_API_KEY] = api_key
                    self._data[CONF_WU_INTERVAL_MIN] = int(
                        user_input.get(CONF_WU_INTERVAL_MIN, DEFAULT_WU_INTERVAL_MIN)
                    )
            if not errors:
                if self._data.get(CONF_ENABLE_AIR_QUALITY):
                    return await self.async_step_air_quality()
                if self._data.get(CONF_ENABLE_POLLEN):
                    return await self.async_step_pollen()
                if self._data.get(CONF_ENABLE_SOLAR_FORECAST):
                    return await self.async_step_solar_forecast()
                if self._data.get(CONF_ENABLE_VIGICRUES):
                    return await self.async_step_vigicrues_station()
                if self._data.get(CONF_ENABLE_INDOOR):
                    return await self.async_step_indoor_rooms()
                return await self._next_v2_step()

        existing_station = self._data.get(CONF_WU_STATION_ID, "")
        return self._show_step(
            step_id="wunderground",
            data_schema=vol.Schema(
                {
                    vol.Optional(CONF_WU_STATION_ID, default=existing_station): selector.TextSelector(
                        selector.TextSelectorConfig(type="text")
                    ),
                    vol.Optional(CONF_WU_API_KEY, default=""): selector.TextSelector(
                        selector.TextSelectorConfig(type="password")
                    ),
                    vol.Optional(CONF_WU_INTERVAL_MIN, default=DEFAULT_WU_INTERVAL_MIN): selector.NumberSelector(
                        selector.NumberSelectorConfig(min=1, max=30, step=1, mode="box", unit_of_measurement="min")
                    ),
                }
            ),
            errors=errors,
            description_placeholders={
                "info": "Weather Underground PWS. Leave blank to skip. Credentials will be validated."
            },
            last_step=False,
        )

    # ------------------------------------------------------------------
    # v0.7.0 - Air Quality (Open-Meteo, free, no API key)
    # ------------------------------------------------------------------
    async def async_step_air_quality(self, user_input: dict[str, Any] | None = None):
        if user_input is not None:
            back = await self._handle_back(user_input)
            if back:
                return back
            self._data[CONF_AQI_INTERVAL_MIN] = int(user_input.get(CONF_AQI_INTERVAL_MIN, DEFAULT_AQI_INTERVAL_MIN))
            self._data[CONF_AQI_SCALE] = str(user_input.get(CONF_AQI_SCALE, DEFAULT_AQI_SCALE))
            if self._data.get(CONF_ENABLE_POLLEN):
                return await self.async_step_pollen()
            if self._data.get(CONF_ENABLE_SOLAR_FORECAST):
                return await self.async_step_solar_forecast()
            if self._data.get(CONF_ENABLE_VIGICRUES):
                return await self.async_step_vigicrues_station()
            if self._data.get(CONF_ENABLE_INDOOR):
                return await self.async_step_indoor_rooms()
            return await self._next_v2_step()

        return self._show_step(
            step_id="air_quality",
            data_schema=vol.Schema(
                {
                    vol.Optional(CONF_AQI_SCALE, default=DEFAULT_AQI_SCALE): selector.SelectSelector(
                        selector.SelectSelectorConfig(
                            options=AQI_SCALE_OPTIONS,
                            mode="dropdown",
                            translation_key="aqi_scale",
                        )
                    ),
                    vol.Optional(CONF_AQI_INTERVAL_MIN, default=DEFAULT_AQI_INTERVAL_MIN): selector.NumberSelector(
                        selector.NumberSelectorConfig(min=15, max=360, step=15, mode="box", unit_of_measurement="min")
                    ),
                }
            ),
            last_step=False,
        )

    # ------------------------------------------------------------------
    # v0.7.0 - Pollen (Open-Meteo, free, no API key)
    # ------------------------------------------------------------------
    async def async_step_pollen(self, user_input: dict[str, Any] | None = None):
        """Pollen confirmation step.

        v0.3.0: pollen now comes from Open-Meteo Air Quality API (free, no key).
        It piggybacks on the AQI fetch - no separate API call needed.
        """
        if user_input is not None:
            back = await self._handle_back(user_input)
            if back:
                return back
            if self._data.get(CONF_ENABLE_SOLAR_FORECAST):
                return await self.async_step_solar_forecast()
            if self._data.get(CONF_ENABLE_VIGICRUES):
                return await self.async_step_vigicrues_station()
            if self._data.get(CONF_ENABLE_INDOOR):
                return await self.async_step_indoor_rooms()
            return await self._next_v2_step()

        return self._show_step(
            step_id="pollen",
            data_schema=vol.Schema({}),
            last_step=False,
        )

    # ------------------------------------------------------------------
    # v0.9.0 - Solar forecast (forecast.solar, free, no key)
    # ------------------------------------------------------------------
    async def async_step_solar_forecast(self, user_input: dict[str, Any] | None = None):
        if user_input is not None:
            back = await self._handle_back(user_input)
            if back:
                return back
            self._data[CONF_SOLAR_PEAK_KW] = float(user_input.get(CONF_SOLAR_PEAK_KW, DEFAULT_SOLAR_PEAK_KW))
            self._data[CONF_SOLAR_PANEL_AZIMUTH] = int(
                user_input.get(CONF_SOLAR_PANEL_AZIMUTH, DEFAULT_SOLAR_PANEL_AZIMUTH)
            )
            self._data[CONF_SOLAR_PANEL_TILT] = int(user_input.get(CONF_SOLAR_PANEL_TILT, DEFAULT_SOLAR_PANEL_TILT))
            self._data[CONF_SOLAR_INTERVAL_MIN] = int(
                user_input.get(CONF_SOLAR_INTERVAL_MIN, DEFAULT_SOLAR_INTERVAL_MIN)
            )
            self._data[CONF_SOLAR_PV_ENERGY_ENTITIES] = _pv_meter_list(user_input.get(CONF_SOLAR_PV_ENERGY_ENTITIES))
            self._data[CONF_ET0_ILLUMINANCE_FALLBACK] = bool(
                user_input.get(CONF_ET0_ILLUMINANCE_FALLBACK, DEFAULT_ET0_ILLUMINANCE_FALLBACK)
            )
            if self._data.get(CONF_ENABLE_VIGICRUES):
                return await self.async_step_vigicrues_station()
            if self._data.get(CONF_ENABLE_INDOOR):
                return await self.async_step_indoor_rooms()
            return await self._next_v2_step()

        return self._show_step(
            step_id="solar_forecast",
            data_schema=vol.Schema(
                {
                    vol.Optional(CONF_SOLAR_PEAK_KW, default=DEFAULT_SOLAR_PEAK_KW): selector.NumberSelector(
                        selector.NumberSelectorConfig(
                            min=0.1,
                            max=100.0,
                            step=0.1,
                            mode="box",
                            unit_of_measurement="kWp",
                        )
                    ),
                    vol.Optional(
                        CONF_SOLAR_PANEL_AZIMUTH, default=DEFAULT_SOLAR_PANEL_AZIMUTH
                    ): selector.NumberSelector(
                        selector.NumberSelectorConfig(min=0, max=359, step=1, mode="box", unit_of_measurement="°")
                    ),
                    vol.Optional(CONF_SOLAR_PANEL_TILT, default=DEFAULT_SOLAR_PANEL_TILT): selector.NumberSelector(
                        selector.NumberSelectorConfig(min=0, max=90, step=1, mode="box", unit_of_measurement="°")
                    ),
                    vol.Optional(CONF_SOLAR_INTERVAL_MIN, default=DEFAULT_SOLAR_INTERVAL_MIN): selector.NumberSelector(
                        selector.NumberSelectorConfig(min=30, max=360, step=30, mode="box", unit_of_measurement="min")
                    ),
                    # No default: a default makes the picker impossible to clear (issue #135).
                    vol.Optional(CONF_SOLAR_PV_ENERGY_ENTITIES): _PV_METER_SELECTOR,
                    vol.Optional(
                        CONF_ET0_ILLUMINANCE_FALLBACK, default=DEFAULT_ET0_ILLUMINANCE_FALLBACK
                    ): selector.BooleanSelector(),
                }
            ),
            description_placeholders={
                "info": "Free solar PV generation forecast from forecast.solar. Uses forecast lat/lon. Azimuth: 0=N, 90=E, 180=S, 270=W. "
                "Optionally pick the PV energy meters (kWh) that count your solar production: ws_core then also "
                "learns a local PV forecast from Open-Meteo irradiance and your real yield. "
                "The illuminance fallback derives an approximate solar radiation from a lux sensor for the ET₀ "
                "Penman-Monteith sensor when no solar_radiation source is mapped - lower confidence than a real "
                "pyranometer reading, and only used if an illuminance sensor is also mapped in Sources."
            },
            last_step=False,
        )

    # ------------------------------------------------------------------
    # Step 7h: Vigicrues station picker (v1.8.0)
    # ------------------------------------------------------------------
    async def async_step_vigicrues_station(self, user_input: dict[str, Any] | None = None):
        """Let the user pick one or more hydrometric stations (or keep auto-detect)."""
        if user_input is not None:
            back = await self._handle_back(user_input)
            if back:
                return back
            selected_codes: list[str] = user_input.get(CONF_VIGICRUES_STATIONS) or []
            stations: list[dict[str, str]] = []
            for code in selected_codes:
                code = code.strip()
                if not code:
                    continue
                for opt in getattr(self, "_vigicrues_station_options", []):
                    if opt["value"] == code:
                        stations.append({"code": code, "name": opt.get("_name", code), "river": opt.get("_river", "")})
                        break
            # Empty list means auto-detect nearest station
            self._data[CONF_VIGICRUES_STATIONS] = stations
            if self._data.get(CONF_ENABLE_INDOOR):
                return await self.async_step_indoor_rooms()
            return await self._next_v2_step()

        lat = self._data.get(CONF_FORECAST_LAT) or getattr(self.hass.config, "latitude", 0.0) or 0.0
        lon = self._data.get(CONF_FORECAST_LON) or getattr(self.hass.config, "longitude", 0.0) or 0.0
        options = await _fetch_vigicrues_station_options(self.hass, lat, lon)

        # Pre-select previously chosen stations (migrate legacy single-code if needed)
        existing: list[dict] = self._data.get(CONF_VIGICRUES_STATIONS) or []
        if not existing:
            legacy_code = (self._data.get(CONF_VIGICRUES_STATION_CODE) or "").strip()
            if legacy_code:
                existing = [{"code": legacy_code}]
        options = _ensure_selected_stations_present(options, existing)
        self._vigicrues_station_options = options
        current_codes = [s["code"] for s in existing if s.get("code")]

        return self._show_step(
            step_id="vigicrues_station",
            data_schema=vol.Schema(
                {
                    vol.Optional(CONF_VIGICRUES_STATIONS, default=current_codes): selector.SelectSelector(
                        selector.SelectSelectorConfig(
                            options=[{"value": o["value"], "label": o["label"]} for o in options],
                            mode="dropdown",
                            multiple=True,
                        )
                    ),
                }
            ),
            last_step=False,
        )

    async def async_step_indoor_rooms(self, user_input: dict[str, Any] | None = None):
        """Hub menu for managing named indoor rooms."""
        return await self._rooms_menu()

    async def _next_v2_step(self):
        """Go to the next enabled upload-credential step, or on to alerts."""
        return await self._next_upload_step()

    # -- SharedFlowSteps hooks ------------------------------------------

    def _flow_store(self) -> dict[str, Any]:
        return self._data

    def _flow_default(self, key: str, default: Any) -> Any:
        return self._data.get(key, default)

    async def _flow_back(self, user_input: dict[str, Any]):
        return await self._handle_back(user_input)

    def _flow_show(self, step_id: str, schema: vol.Schema, placeholders: dict[str, str]):
        return self._show_step(step_id=step_id, data_schema=schema, description_placeholders=placeholders)

    async def _uploads_done(self):
        return await self.async_step_alerts()

    async def _rooms_done(self):
        return await self._next_upload_step()

    # ------------------------------------------------------------------
    async def async_step_alerts(self, user_input: dict[str, Any] | None = None):
        units_mode = str(self._data.get(CONF_UNITS_MODE, DEFAULT_UNITS_MODE))
        imperial = _is_imperial(units_mode, self.hass)
        wind_unit_conf = str(self._data.get(CONF_WIND_UNIT, DEFAULT_WIND_UNIT))
        rain_unit_conf = str(self._data.get(CONF_RAIN_UNIT, DEFAULT_RAIN_UNIT))
        temp_unit_conf = str(self._data.get(CONF_TEMP_UNIT, DEFAULT_TEMP_UNIT))
        gust_u = wind_unit_conf if wind_unit_conf != "auto" else ("mph" if imperial else "m/s")
        rain_meas = rain_unit_conf if rain_unit_conf != "auto" else ("in" if imperial else "mm")
        rain_u = "in/h" if rain_meas == "in" else "mm/h"
        temp_u = _effective_temp_unit(temp_unit_conf, imperial)

        if user_input is not None:
            back = await self._handle_back(user_input)
            if back:
                return back
            errors = self._validate_alert_inputs(user_input, gust_u, temp_u)
            if not errors:
                self._data[CONF_THRESH_WIND_GUST_MS] = _convert_gust_to_ms(
                    float(user_input[CONF_THRESH_WIND_GUST_MS]), gust_u
                )
                self._data[CONF_THRESH_RAIN_RATE_MMPH] = _convert_rain_to_mmph(
                    float(user_input[CONF_THRESH_RAIN_RATE_MMPH]), rain_meas
                )
                self._data[CONF_THRESH_FREEZE_C] = _convert_temp_to_c(
                    float(user_input[CONF_THRESH_FREEZE_C]), temp_u == "°F"
                )
                self._data[CONF_RAIN_FILTER_ALPHA] = float(user_input[CONF_RAIN_FILTER_ALPHA])
                self._data[CONF_PRESSURE_TREND_WINDOW_H] = int(user_input[CONF_PRESSURE_TREND_WINDOW_H])
                self._data[CONF_STALENESS_S] = int(user_input[CONF_STALENESS_S])

                title = self._data.get(CONF_NAME, DEFAULT_NAME)
                return self.async_create_entry(title=title, data=self._data)

        gust_max = round(_convert_gust_to_display(VALID_WIND_GUST_MAX_MS, gust_u), 1)

        return self._show_step(
            step_id="alerts",
            data_schema=vol.Schema(
                {
                    vol.Optional(
                        CONF_THRESH_WIND_GUST_MS,
                        default=round(_convert_gust_to_display(DEFAULT_THRESH_WIND_GUST_MS, gust_u), 1),
                    ): selector.NumberSelector(
                        selector.NumberSelectorConfig(
                            min=0,
                            max=gust_max,
                            step=0.1,
                            mode="box",
                            unit_of_measurement=gust_u,
                        )
                    ),
                    vol.Optional(
                        CONF_THRESH_RAIN_RATE_MMPH,
                        default=round(_convert_rain_to_display(DEFAULT_THRESH_RAIN_RATE_MMPH, rain_meas), 2),
                    ): selector.NumberSelector(
                        selector.NumberSelectorConfig(min=0, max=200, step=0.5, mode="box", unit_of_measurement=rain_u)
                    ),
                    vol.Optional(
                        CONF_THRESH_FREEZE_C,
                        default=round(_convert_temp_to_display(DEFAULT_THRESH_FREEZE_C, temp_u == "°F"), 1),
                    ): selector.NumberSelector(
                        selector.NumberSelectorConfig(
                            min=round(_convert_temp_to_display(-30.0, temp_u == "°F"), 1),
                            max=round(_convert_temp_to_display(10.0, temp_u == "°F"), 1),
                            step=0.5,
                            mode="box",
                            unit_of_measurement=temp_u,
                        )
                    ),
                    vol.Optional(CONF_STALENESS_S, default=DEFAULT_STALENESS_S): selector.NumberSelector(
                        selector.NumberSelectorConfig(min=60, max=86400, step=60, mode="box", unit_of_measurement="s")
                    ),
                    vol.Optional(CONF_RAIN_FILTER_ALPHA, default=DEFAULT_RAIN_FILTER_ALPHA): selector.NumberSelector(
                        selector.NumberSelectorConfig(min=0.05, max=1.0, step=0.05, mode="slider")
                    ),
                    vol.Optional(
                        CONF_PRESSURE_TREND_WINDOW_H, default=DEFAULT_PRESSURE_TREND_WINDOW_H
                    ): selector.NumberSelector(
                        selector.NumberSelectorConfig(min=1, max=12, step=1, mode="box", unit_of_measurement="h")
                    ),
                }
            ),
            last_step=True,
        )

    @staticmethod
    def _validate_alert_inputs(user_input: dict, gust_u: str, temp_u: str) -> dict[str, str]:
        errors: dict[str, str] = {}
        gust_ms = _convert_gust_to_ms(float(user_input.get(CONF_THRESH_WIND_GUST_MS, 0)), gust_u)
        if gust_ms > VALID_WIND_GUST_MAX_MS:
            errors[CONF_THRESH_WIND_GUST_MS] = "wind_gust_too_high"
        freeze_c = _convert_temp_to_c(float(user_input.get(CONF_THRESH_FREEZE_C, 0)), temp_u == "°F")
        if not (VALID_TEMP_MIN_C <= freeze_c <= VALID_TEMP_MAX_C):
            errors[CONF_THRESH_FREEZE_C] = "temp_out_of_range"
        return errors


# ---------------------------------------------------------------------------
# Options Flow (Configure button post-install)
# ---------------------------------------------------------------------------


class WSStationOptionsFlowHandler(SharedFlowSteps, config_entries.OptionsFlow):
    """Multi-step options flow - mirrors the config flow so every setting is accessible post-install."""

    _step_suffix = "_opt"
    _rooms_hub_step = "indoor_rooms_opt"

    def _get(self, key: str, default: Any) -> Any:
        return self.config_entry.options.get(key, self.config_entry.data.get(key, default))

    def _ensure_opt(self) -> dict[str, Any]:
        if not hasattr(self, "_opt") or self._opt is None:
            if hasattr(self, "config_entry") and self.config_entry is not None:
                self._opt = dict(getattr(self.config_entry, "options", {}))
            else:
                self._opt = {}
        return self._opt

    # ------------------------------------------------------------------
    # Main Menu Hub (v3.0.0 Scope D)
    # ------------------------------------------------------------------
    async def async_step_init(self, user_input: dict[str, Any] | None = None):
        """Main options hub menu."""
        self._ensure_opt()
        if user_input is not None and not isinstance(user_input, str):
            # Backward-compat: if called with core schema dict directly (legacy callers/tests)
            return await self.async_step_thresholds(user_input)

        self._in_menu_sources = False
        self._in_menu_uploads = False
        self._in_menu_diagnostics = False
        self._in_menu_rooms = False
        menu_options = [
            "sources",
            "forecast",
            "decision_profiles",
            "rooms",
            "thresholds",
            "uploads",
            "diagnostics",
        ]
        return self.async_show_menu(step_id="init", menu_options=menu_options)

    async def async_step_sources(self, user_input: dict[str, Any] | None = None):
        """Navigate to required sources, then optional sources."""
        self._ensure_opt()
        self._in_menu_sources = True
        return await self.async_step_required_sources_opt(user_input)

    async def async_step_forecast(self, user_input: dict[str, Any] | None = None):
        """Configure forecast provider and coordinates."""
        self._ensure_opt()
        errors: dict[str, str] = {}
        if user_input is not None:
            provider = user_input.get(
                CONF_FORECAST_PROVIDER, self._get(CONF_FORECAST_PROVIDER, DEFAULT_FORECAST_PROVIDER)
            )
            enabled = user_input.get(CONF_FORECAST_ENABLED, self._get(CONF_FORECAST_ENABLED, DEFAULT_FORECAST_ENABLED))
            forecast_entity = str(user_input.get(CONF_FORECAST_ENTITY) or "").strip()
            if enabled and provider == FORECAST_PROVIDER_HA_ENTITY and not forecast_entity:
                errors[CONF_FORECAST_ENTITY] = "required"
            else:
                self._opt.update(user_input)
                # Persist explicit "" when EntitySelector is cleared so entry.data does not bleed through
                self._opt[CONF_FORECAST_ENTITY] = forecast_entity
                if self._opt.get(CONF_FORECAST_PROVIDER) in PROVIDERS_REQUIRING_API_KEY:
                    return await self.async_step_forecast_api_key_opt()
                return self.async_create_entry(title="", data=self._opt)

        return self.async_show_form(
            step_id="forecast",
            data_schema=self._build_forecast_schema(),
            errors=errors,
        )

    def _build_forecast_schema(self) -> vol.Schema:
        """Schema for external forecast provider settings."""
        g = self._get
        default_lat = getattr(self.hass.config, "latitude", 0.0) or 0.0
        default_lon = getattr(self.hass.config, "longitude", 0.0) or 0.0
        return vol.Schema(
            {
                vol.Optional(
                    CONF_FORECAST_ENABLED, default=g(CONF_FORECAST_ENABLED, DEFAULT_FORECAST_ENABLED)
                ): selector.BooleanSelector(),
                vol.Optional(
                    CONF_FORECAST_INTERVAL_MIN, default=g(CONF_FORECAST_INTERVAL_MIN, DEFAULT_FORECAST_INTERVAL_MIN)
                ): selector.NumberSelector(
                    selector.NumberSelectorConfig(min=10, max=180, step=5, mode="box", unit_of_measurement="min")
                ),
                vol.Optional(
                    CONF_FORECAST_LAT, default=g(CONF_FORECAST_LAT, round(default_lat, 4))
                ): selector.NumberSelector(selector.NumberSelectorConfig(min=-90, max=90, step=0.001, mode="box")),
                vol.Optional(
                    CONF_FORECAST_LON, default=g(CONF_FORECAST_LON, round(default_lon, 4))
                ): selector.NumberSelector(selector.NumberSelectorConfig(min=-180, max=180, step=0.001, mode="box")),
                vol.Optional(
                    CONF_FORECAST_PROVIDER, default=g(CONF_FORECAST_PROVIDER, DEFAULT_FORECAST_PROVIDER)
                ): selector.SelectSelector(
                    selector.SelectSelectorConfig(
                        options=[
                            FORECAST_PROVIDER_OPEN_METEO,
                            FORECAST_PROVIDER_MET_NO,
                            FORECAST_PROVIDER_NWS,
                            FORECAST_PROVIDER_OWM,
                            FORECAST_PROVIDER_PIRATE,
                            FORECAST_PROVIDER_METEO_FRANCE,
                            FORECAST_PROVIDER_HA_ENTITY,
                        ],
                        mode=selector.SelectSelectorMode.LIST,
                        translation_key="forecast_provider",
                    )
                ),
                vol.Optional(
                    CONF_FORECAST_ENTITY,
                    description={"suggested_value": g(CONF_FORECAST_ENTITY, "") or None},
                ): selector.EntitySelector(selector.EntitySelectorConfig(domain="weather")),
            }
        )

    def _decision_provider_warning(self, g: Any) -> str:
        """Build a concise, localized provider capability notice for the decision profiles form."""
        from . import localize
        from .providers.capabilities import get_provider_capabilities

        lang = getattr(getattr(self.hass, "config", None), "language", None)
        if not bool(g(CONF_FORECAST_ENABLED, DEFAULT_FORECAST_ENABLED)):
            return "\n\n" + localize.window_text(lang, "pn_forecast_disabled")
        provider_id = str(g(CONF_FORECAST_PROVIDER, DEFAULT_FORECAST_PROVIDER))
        caps = get_provider_capabilities(provider_id)
        if provider_id == FORECAST_PROVIDER_HA_ENTITY:
            return "\n\n" + localize.window_text(lang, "pn_ha_entity", provider=caps.display_name)
        missing: list[str] = []
        if not caps.has_wind_gust:
            missing.append("max_wind_gust_kmh")
        if not caps.has_cloud_cover:
            missing.append("max_cloud_cover_pct")
        if not caps.has_humidity:
            missing.extend(("min_humidity_pct", "max_humidity_pct"))
        if not caps.has_wind_speed:
            missing.extend(("min_wind_kmh", "max_wind_kmh"))
        rain_note = ""
        if not caps.has_precip_probability and caps.has_precip_amount:
            rain_note = localize.window_text(lang, "pn_rain_mm")
        elif not caps.has_precip_amount and caps.has_precip_probability:
            rain_note = localize.window_text(lang, "pn_rain_prob")
        elif not caps.has_precip_probability and not caps.has_precip_amount:
            missing.extend(("max_rain_prob_pct", "max_rain_mm"))
        if not missing and not rain_note:
            return ""
        parts = [localize.window_text(lang, "pn_prefix", provider=caps.display_name)]
        if missing:
            parts.append(localize.window_text(lang, "pn_missing", fields=localize.window_field_labels(lang, missing)))
        if rain_note:
            parts.append(rain_note)
        return "\n\n" + " ".join(parts)

    async def async_step_decision_profiles(self, user_input: dict[str, Any] | None = None):
        """Configure Decision Profiles, active Weather Windows, and Custom Profile limits."""
        from .weather_windows import DEFAULT_PROFILES, MAX_MIN_DURATION_H, resolve_profiles
        from .weather_windows import PROFILE_CUSTOM as _PROFILE_CUSTOM

        self._ensure_opt()
        g = self._get
        units_mode = str(g(CONF_UNITS_MODE, DEFAULT_UNITS_MODE))
        imperial = _is_imperial(units_mode, self.hass)
        wind_unit_conf = str(g(CONF_WIND_UNIT, DEFAULT_WIND_UNIT))
        rain_unit_conf = str(g(CONF_RAIN_UNIT, DEFAULT_RAIN_UNIT))
        temp_unit_conf = str(g(CONF_TEMP_UNIT, DEFAULT_TEMP_UNIT))
        temp_u = _effective_temp_unit(temp_unit_conf, imperial)
        rain_u = rain_unit_conf if rain_unit_conf != "auto" else ("in" if imperial else "mm")
        wind_u = wind_unit_conf if wind_unit_conf != "auto" else ("mph" if imperial else "km/h")

        def _to_disp(val: float, kind: str) -> float:
            if kind == "temp":
                return _convert_temp_to_display(val, temp_u == "°F")
            if kind == "rain":
                return _convert_rain_to_display(val, rain_u)
            if kind == "wind":
                return _convert_wind_kmh_to_display(val, wind_u)
            return val

        def _to_canonical(val: float, kind: str) -> float:
            if kind == "temp":
                return _convert_temp_to_c(val, temp_u == "°F")
            if kind == "rain":
                return _convert_rain_to_mmph(val, rain_u)
            if kind == "wind":
                return _convert_wind_display_to_kmh(val, wind_u)
            return val

        # (conf_key, profile_attr, kind, c_lo, c_hi, c_step, precision)
        raw_specs: tuple[tuple[str, str, str, float, float, float, int], ...] = (
            (CONF_CUSTOM_MAX_RAIN_PROB_PCT, "max_rain_prob_pct", "pct", 0.0, 100.0, 1.0, 1),
            (CONF_CUSTOM_MAX_RAIN_MM, "max_rain_mm", "rain", 0.0, 200.0, 0.1, 2 if rain_u == "in" else 1),
            (CONF_CUSTOM_MIN_TEMP_C, "min_temp_c", "temp", -40.0, 50.0, 0.5, 1),
            (CONF_CUSTOM_MAX_TEMP_C, "max_temp_c", "temp", -40.0, 60.0, 0.5, 1),
            (CONF_CUSTOM_MIN_HUMIDITY_PCT, "min_humidity_pct", "pct", 0.0, 100.0, 1.0, 1),
            (CONF_CUSTOM_MAX_HUMIDITY_PCT, "max_humidity_pct", "pct", 0.0, 100.0, 1.0, 1),
            (CONF_CUSTOM_MIN_WIND_KMH, "min_wind_kmh", "wind", 0.0, 150.0, 1.0, 1),
            (CONF_CUSTOM_MAX_WIND_KMH, "max_wind_kmh", "wind", 0.0, 150.0, 1.0, 1),
            (CONF_CUSTOM_MAX_WIND_GUST_KMH, "max_wind_gust_kmh", "wind", 0.0, 250.0, 1.0, 1),
            (CONF_CUSTOM_MAX_CLOUD_COVER_PCT, "max_cloud_cover_pct", "pct", 0.0, 100.0, 1.0, 1),
        )
        limit_specs: list[tuple[str, str, str, float, float, float, str, int]] = []
        for conf_key, attr_name, kind, c_lo, c_hi, c_step, prec in raw_specs:
            unit = {"pct": "%", "rain": rain_u, "temp": temp_u, "wind": wind_u}[kind]
            lo = round(_to_disp(c_lo, kind), prec) if kind != "pct" else c_lo
            hi = round(_to_disp(c_hi, kind), prec) if kind != "pct" else c_hi
            step = (
                (0.01 if rain_u == "in" else c_step)
                if kind == "rain"
                else ((0.5 if wind_u == "m/s" else c_step) if kind == "wind" else c_step)
            )
            limit_specs.append((conf_key, attr_name, kind, lo, hi, step, unit, prec))

        errors: dict[str, str] = {}
        sentinel = object()
        cfg: dict[str, Any] = {}
        try:
            entry = self.config_entry
            if entry is not None:
                cfg.update(getattr(entry, "data", {}) or {})
                cfg.update(getattr(entry, "options", {}) or {})
        except (ValueError, AttributeError):
            pass
        for key in (
            CONF_WEATHER_WINDOW_PROFILES,
            CONF_CUSTOM_WINDOW_NAME,
            CONF_CUSTOM_MIN_DURATION_H,
            CONF_CUSTOM_REQUIRE_DAYLIGHT,
            *(spec[0] for spec in limit_specs),
        ):
            val = self._flow_default(key, sentinel)
            if val is not sentinel:
                cfg[key] = val

        custom_prof = resolve_profiles(cfg)[_PROFILE_CUSTOM]

        if user_input is not None:
            raw_profiles = user_input.get(CONF_WEATHER_WINDOW_PROFILES)
            if raw_profiles is not None and (
                isinstance(raw_profiles, str)
                or not isinstance(raw_profiles, (list, tuple, set))
                or any(p not in DEFAULT_PROFILES for p in raw_profiles)
            ):
                errors[CONF_WEATHER_WINDOW_PROFILES] = "invalid_profiles"

            raw_dur = user_input.get(CONF_CUSTOM_MIN_DURATION_H)
            validated_dur: int | None = None
            if raw_dur is not None:
                if isinstance(raw_dur, bool):
                    errors[CONF_CUSTOM_MIN_DURATION_H] = "invalid_duration"
                else:
                    try:
                        dur_f = float(raw_dur)
                        if not math.isfinite(dur_f) or not dur_f.is_integer():
                            errors[CONF_CUSTOM_MIN_DURATION_H] = "invalid_duration"
                        else:
                            dur_val = int(dur_f)
                            if dur_val < 1 or dur_val > MAX_MIN_DURATION_H:
                                errors[CONF_CUSTOM_MIN_DURATION_H] = "invalid_duration"
                            else:
                                validated_dur = dur_val
                    except (TypeError, ValueError):
                        errors[CONF_CUSTOM_MIN_DURATION_H] = "invalid_duration"

            validated_limits: dict[str, float] = {}
            spec_by_key = {spec[0]: spec for spec in limit_specs}
            for conf_key, attr_name, kind, lo, hi, _step, _unit, prec in limit_specs:
                raw_val = user_input.get(conf_key)
                if raw_val is None:
                    continue
                if isinstance(raw_val, bool):
                    errors[conf_key] = "out_of_range"
                    continue
                try:
                    fval = float(raw_val)
                except (TypeError, ValueError):
                    errors[conf_key] = "out_of_range"
                    continue
                if not math.isfinite(fval) or fval < lo or fval > hi:
                    errors[conf_key] = "out_of_range"
                    continue
                existing_canonical = getattr(custom_prof, attr_name)
                if (
                    existing_canonical is not None
                    and kind != "pct"
                    and abs(fval - round(_to_disp(float(existing_canonical), kind), prec)) <= 1e-6
                ):
                    validated_limits[conf_key] = float(existing_canonical)
                else:
                    is_identity = (
                        kind == "pct"
                        or (kind == "temp" and temp_u == "°C")
                        or (kind == "rain" and rain_u == "mm")
                        or (kind == "wind" and wind_u == "km/h")
                    )
                    validated_limits[conf_key] = fval if is_identity else round(_to_canonical(fval, kind), 4)

            is_full_form = any(
                k in user_input
                for k in (CONF_CUSTOM_MIN_DURATION_H, CONF_CUSTOM_WINDOW_NAME, CONF_CUSTOM_REQUIRE_DAYLIGHT)
            )

            def _effective_limit(conf_k: str) -> float | None:
                if conf_k in errors:
                    return None
                if conf_k in user_input:
                    return validated_limits.get(conf_k)
                if is_full_form:
                    return None
                val = getattr(custom_prof, spec_by_key[conf_k][1], None)
                return float(val) if isinstance(val, (int, float)) and not isinstance(val, bool) else None

            for min_k, max_k in (
                (CONF_CUSTOM_MIN_TEMP_C, CONF_CUSTOM_MAX_TEMP_C),
                (CONF_CUSTOM_MIN_HUMIDITY_PCT, CONF_CUSTOM_MAX_HUMIDITY_PCT),
                (CONF_CUSTOM_MIN_WIND_KMH, CONF_CUSTOM_MAX_WIND_KMH),
                (CONF_CUSTOM_MIN_WIND_KMH, CONF_CUSTOM_MAX_WIND_GUST_KMH),
            ):
                if min_k not in user_input and max_k not in user_input:
                    continue
                eff_min = _effective_limit(min_k)
                eff_max = _effective_limit(max_k)
                if eff_min is not None and eff_max is not None and eff_min > eff_max:
                    err_key = min_k if min_k not in errors else max_k
                    errors[err_key] = "min_exceeds_max"

            if not errors:
                self._opt.update(user_input)
                if validated_dur is not None:
                    self._opt[CONF_CUSTOM_MIN_DURATION_H] = validated_dur
                if CONF_WEATHER_WINDOW_PROFILES in self._opt and self._opt[CONF_WEATHER_WINDOW_PROFILES] is not None:
                    self._opt[CONF_WEATHER_WINDOW_PROFILES] = list(
                        dict.fromkeys(self._opt[CONF_WEATHER_WINDOW_PROFILES])
                    )
                if CONF_CUSTOM_WINDOW_NAME in user_input:
                    name_val = str(user_input.get(CONF_CUSTOM_WINDOW_NAME) or "").strip()
                    self._opt[CONF_CUSTOM_WINDOW_NAME] = name_val or DEFAULT_PROFILES[_PROFILE_CUSTOM].name
                for conf_key, fval in validated_limits.items():
                    self._opt[conf_key] = fval
                if is_full_form:
                    for conf_key, *_rest in limit_specs:
                        if user_input.get(conf_key) is None:
                            self._opt[conf_key] = None
                return self.async_create_entry(title="", data=self._opt)

        current_profiles = g(CONF_WEATHER_WINDOW_PROFILES, DEFAULT_WEATHER_WINDOW_PROFILES)
        if isinstance(current_profiles, str):
            current_profiles = [current_profiles]

        # After a validation error, re-show what the user submitted rather than the stored values,
        # so fixing one field does not silently discard their other edits (issue #149 class).
        submitted: dict[str, Any] = dict(user_input) if (user_input is not None and errors) else {}
        submitted_full = bool(submitted) and any(
            k in submitted for k in (CONF_CUSTOM_MIN_DURATION_H, CONF_CUSTOM_WINDOW_NAME, CONF_CUSTOM_REQUIRE_DAYLIGHT)
        )
        if submitted.get(CONF_WEATHER_WINDOW_PROFILES) is not None and CONF_WEATHER_WINDOW_PROFILES not in errors:
            current_profiles = list(submitted[CONF_WEATHER_WINDOW_PROFILES])

        fields: dict[Any, Any] = {
            vol.Optional(
                CONF_ENABLE_WEATHER_WINDOWS,
                default=bool(
                    submitted.get(
                        CONF_ENABLE_WEATHER_WINDOWS, g(CONF_ENABLE_WEATHER_WINDOWS, DEFAULT_ENABLE_WEATHER_WINDOWS)
                    )
                ),
            ): selector.BooleanSelector(),
            vol.Optional(
                CONF_WEATHER_WINDOW_PROFILES,
                default=list(current_profiles),
            ): selector.SelectSelector(
                selector.SelectSelectorConfig(
                    options=[PROFILE_OUTDOOR_DRYING, PROFILE_GARDEN_WORK, PROFILE_CUSTOM],
                    multiple=True,
                    mode=selector.SelectSelectorMode.LIST,
                    translation_key="weather_window_profiles",
                )
            ),
            vol.Optional(
                CONF_CUSTOM_WINDOW_NAME, default=str(submitted.get(CONF_CUSTOM_WINDOW_NAME, custom_prof.name))
            ): selector.TextSelector(),
            vol.Optional(
                CONF_CUSTOM_MIN_DURATION_H,
                default=submitted.get(CONF_CUSTOM_MIN_DURATION_H, custom_prof.min_duration_h),
            ): selector.NumberSelector(
                selector.NumberSelectorConfig(
                    min=1, max=MAX_MIN_DURATION_H, step=1, mode="box", unit_of_measurement="h"
                )
            ),
        }
        for conf_key, attr_name, kind, lo, hi, step, unit, prec in limit_specs:
            if submitted_full:
                # Already in display units; a field the user cleared stays cleared.
                suggested = submitted.get(conf_key)
            else:
                stored_val = getattr(custom_prof, attr_name)
                suggested = (
                    (round(_to_disp(float(stored_val), kind), prec) if kind != "pct" else float(stored_val))
                    if stored_val is not None
                    else None
                )
            fields[vol.Optional(conf_key, description={"suggested_value": suggested})] = selector.NumberSelector(
                selector.NumberSelectorConfig(min=lo, max=hi, step=step, mode="box", unit_of_measurement=unit)
            )
        fields[
            vol.Optional(
                CONF_CUSTOM_REQUIRE_DAYLIGHT,
                default=bool(submitted.get(CONF_CUSTOM_REQUIRE_DAYLIGHT, custom_prof.require_daylight)),
            )
        ] = selector.BooleanSelector()
        return self.async_show_form(
            step_id="decision_profiles",
            data_schema=vol.Schema(fields),
            errors=errors,
            description_placeholders={"provider_warning": self._decision_provider_warning(g)},
        )

    async def async_step_rooms(self, user_input: dict[str, Any] | None = None):
        """Hub menu for managing named indoor rooms."""
        self._ensure_opt()
        self._in_menu_rooms = True
        return await self._rooms_menu()

    async def async_step_thresholds(self, user_input: dict[str, Any] | None = None):
        """Configure Station identity, units, alerts, and calibration thresholds."""
        self._ensure_opt()
        units_mode = str(self._get(CONF_UNITS_MODE, DEFAULT_UNITS_MODE))
        imperial = _is_imperial(units_mode, self.hass)
        wind_unit_conf = str(self._get(CONF_WIND_UNIT, DEFAULT_WIND_UNIT))
        rain_unit_conf = str(self._get(CONF_RAIN_UNIT, DEFAULT_RAIN_UNIT))
        temp_unit_conf = str(self._get(CONF_TEMP_UNIT, DEFAULT_TEMP_UNIT))
        gust_u = wind_unit_conf if wind_unit_conf != "auto" else ("mph" if imperial else "m/s")
        rain_meas = rain_unit_conf if rain_unit_conf != "auto" else ("in" if imperial else "mm")
        rain_u = "in/h" if rain_meas == "in" else "mm/h"
        temp_u = _effective_temp_unit(temp_unit_conf, imperial)

        if user_input is not None:
            out = dict(user_input)
            if CONF_PREFIX in out:
                out[CONF_PREFIX] = _sanitize_prefix(str(out[CONF_PREFIX]))
            try:
                elev = float(out.get(CONF_ELEVATION_M, 0))
                if not (VALID_ELEVATION_MIN_M <= elev <= VALID_ELEVATION_MAX_M):
                    return self.async_show_form(
                        step_id="thresholds",
                        data_schema=self._build_thresholds_schema(imperial, gust_u, rain_u, temp_u, rain_meas),
                        errors={CONF_ELEVATION_M: "elevation_out_of_range"},
                    )
            except (TypeError, ValueError):
                pass
            alert_errors = WSStationConfigFlow._validate_alert_inputs(out, gust_u, temp_u)
            if alert_errors:
                return self.async_show_form(
                    step_id="thresholds",
                    data_schema=self._build_thresholds_schema(imperial, gust_u, rain_u, temp_u, rain_meas),
                    errors=alert_errors,
                )
            out[CONF_THRESH_WIND_GUST_MS] = _convert_gust_to_ms(
                float(out.get(CONF_THRESH_WIND_GUST_MS, DEFAULT_THRESH_WIND_GUST_MS)), gust_u
            )
            out[CONF_THRESH_RAIN_RATE_MMPH] = _convert_rain_to_mmph(
                float(out.get(CONF_THRESH_RAIN_RATE_MMPH, DEFAULT_THRESH_RAIN_RATE_MMPH)), rain_meas
            )
            out[CONF_THRESH_FREEZE_C] = _convert_temp_to_c(
                float(out.get(CONF_THRESH_FREEZE_C, DEFAULT_THRESH_FREEZE_C)), temp_u == "°F"
            )
            if CONF_RAIN_PENALTY_LIGHT_MMPH in out:
                out[CONF_RAIN_PENALTY_LIGHT_MMPH] = _convert_rain_to_mmph(
                    float(out.get(CONF_RAIN_PENALTY_LIGHT_MMPH, DEFAULT_RAIN_PENALTY_LIGHT_MMPH)), rain_meas
                )
            if CONF_RAIN_PENALTY_HEAVY_MMPH in out:
                out[CONF_RAIN_PENALTY_HEAVY_MMPH] = _convert_rain_to_mmph(
                    float(out.get(CONF_RAIN_PENALTY_HEAVY_MMPH, DEFAULT_RAIN_PENALTY_HEAVY_MMPH)), rain_meas
                )
            self._opt.update(out)
            return self.async_create_entry(title="", data=self._opt)

        return self.async_show_form(
            step_id="thresholds",
            data_schema=self._build_thresholds_schema(imperial, gust_u, rain_u, temp_u, rain_meas),
        )

    def _build_thresholds_schema(
        self, imperial: bool, gust_u: str, rain_u: str, temp_u: str, rain_meas: str = "mm"
    ) -> vol.Schema:
        g = self._get
        cur_gust_ms = float(g(CONF_THRESH_WIND_GUST_MS, DEFAULT_THRESH_WIND_GUST_MS))
        cur_rain_mmph = float(g(CONF_THRESH_RAIN_RATE_MMPH, DEFAULT_THRESH_RAIN_RATE_MMPH))
        cur_freeze_c = float(g(CONF_THRESH_FREEZE_C, DEFAULT_THRESH_FREEZE_C))
        return vol.Schema(
            {
                vol.Optional(CONF_PREFIX, default=g(CONF_PREFIX, DEFAULT_PREFIX)): str,
                vol.Optional(CONF_HEMISPHERE, default=g(CONF_HEMISPHERE, DEFAULT_HEMISPHERE)): selector.SelectSelector(
                    selector.SelectSelectorConfig(options=HEMISPHERE_OPTIONS, mode="list", translation_key="hemisphere")
                ),
                vol.Optional(
                    CONF_CLIMATE_REGION, default=g(CONF_CLIMATE_REGION, DEFAULT_CLIMATE_REGION)
                ): selector.SelectSelector(
                    selector.SelectSelectorConfig(
                        options=CLIMATE_REGION_OPTIONS, mode="dropdown", translation_key="climate_region"
                    )
                ),
                vol.Optional(
                    CONF_ELEVATION_M, default=g(CONF_ELEVATION_M, DEFAULT_ELEVATION_M)
                ): selector.NumberSelector(
                    selector.NumberSelectorConfig(
                        min=VALID_ELEVATION_MIN_M,
                        max=VALID_ELEVATION_MAX_M,
                        step=1,
                        mode="box",
                        unit_of_measurement="m",
                    )
                ),
                vol.Optional(CONF_UNITS_MODE, default=g(CONF_UNITS_MODE, DEFAULT_UNITS_MODE)): selector.SelectSelector(
                    selector.SelectSelectorConfig(
                        options=UNITS_MODE_OPTIONS, mode="dropdown", translation_key="units_mode"
                    )
                ),
                vol.Optional(CONF_TEMP_UNIT, default=g(CONF_TEMP_UNIT, DEFAULT_TEMP_UNIT)): selector.SelectSelector(
                    selector.SelectSelectorConfig(
                        options=[
                            {"value": "auto", "label": "Auto"},
                            {"value": "C", "label": "Celsius (°C)"},
                            {"value": "F", "label": "Fahrenheit (°F)"},
                        ],
                        mode="list",
                    )
                ),
                vol.Optional(CONF_WIND_UNIT, default=g(CONF_WIND_UNIT, DEFAULT_WIND_UNIT)): selector.SelectSelector(
                    selector.SelectSelectorConfig(
                        options=[{"value": o, "label": o} for o in WIND_UNIT_OPTIONS], mode="list"
                    )
                ),
                vol.Optional(
                    CONF_PRESSURE_UNIT, default=g(CONF_PRESSURE_UNIT, DEFAULT_PRESSURE_UNIT)
                ): selector.SelectSelector(
                    selector.SelectSelectorConfig(
                        options=[{"value": o, "label": o} for o in PRESSURE_UNIT_OPTIONS], mode="list"
                    )
                ),
                vol.Optional(CONF_RAIN_UNIT, default=g(CONF_RAIN_UNIT, DEFAULT_RAIN_UNIT)): selector.SelectSelector(
                    selector.SelectSelectorConfig(
                        options=[{"value": o, "label": o} for o in RAIN_UNIT_OPTIONS], mode="list"
                    )
                ),
                vol.Optional(
                    CONF_DISTANCE_UNIT, default=g(CONF_DISTANCE_UNIT, DEFAULT_DISTANCE_UNIT)
                ): selector.SelectSelector(
                    selector.SelectSelectorConfig(
                        options=[{"value": o, "label": o} for o in DISTANCE_UNIT_OPTIONS], mode="list"
                    )
                ),
                vol.Optional(
                    CONF_ALTITUDE_UNIT, default=g(CONF_ALTITUDE_UNIT, DEFAULT_ALTITUDE_UNIT)
                ): selector.SelectSelector(
                    selector.SelectSelectorConfig(
                        options=[{"value": o, "label": o} for o in ALTITUDE_UNIT_OPTIONS], mode="list"
                    )
                ),
                vol.Optional(
                    CONF_THRESH_WIND_GUST_MS, default=round(_convert_gust_to_display(cur_gust_ms, gust_u), 1)
                ): selector.NumberSelector(
                    selector.NumberSelectorConfig(min=0, max=120, step=0.1, mode="box", unit_of_measurement=gust_u)
                ),
                vol.Optional(
                    CONF_THRESH_RAIN_RATE_MMPH, default=round(_convert_rain_to_display(cur_rain_mmph, rain_meas), 2)
                ): selector.NumberSelector(
                    selector.NumberSelectorConfig(min=0, max=200, step=0.5, mode="box", unit_of_measurement=rain_u)
                ),
                vol.Optional(
                    CONF_THRESH_FREEZE_C, default=round(_convert_temp_to_display(cur_freeze_c, temp_u == "°F"), 1)
                ): selector.NumberSelector(
                    selector.NumberSelectorConfig(
                        min=round(_convert_temp_to_display(-30.0, temp_u == "°F"), 1),
                        max=round(_convert_temp_to_display(10.0, temp_u == "°F"), 1),
                        step=0.5,
                        mode="box",
                        unit_of_measurement=temp_u,
                    )
                ),
                vol.Optional(
                    CONF_STALENESS_S, default=g(CONF_STALENESS_S, DEFAULT_STALENESS_S)
                ): selector.NumberSelector(
                    selector.NumberSelectorConfig(min=60, max=86400, step=60, mode="box", unit_of_measurement="s")
                ),
                vol.Optional(
                    CONF_RAIN_FILTER_ALPHA, default=g(CONF_RAIN_FILTER_ALPHA, DEFAULT_RAIN_FILTER_ALPHA)
                ): selector.NumberSelector(selector.NumberSelectorConfig(min=0.05, max=1.0, step=0.05, mode="slider")),
                vol.Optional(
                    CONF_PRESSURE_TREND_WINDOW_H,
                    default=g(CONF_PRESSURE_TREND_WINDOW_H, DEFAULT_PRESSURE_TREND_WINDOW_H),
                ): selector.NumberSelector(
                    selector.NumberSelectorConfig(min=1, max=12, step=1, mode="box", unit_of_measurement="h")
                ),
                vol.Optional(CONF_CAL_TEMP_C, default=g(CONF_CAL_TEMP_C, DEFAULT_CAL_TEMP_C)): selector.NumberSelector(
                    selector.NumberSelectorConfig(min=-10, max=10, step=0.1, mode="box", unit_of_measurement="°C")
                ),
                vol.Optional(
                    CONF_CAL_HUMIDITY, default=g(CONF_CAL_HUMIDITY, DEFAULT_CAL_HUMIDITY)
                ): selector.NumberSelector(
                    selector.NumberSelectorConfig(min=-20, max=20, step=0.5, mode="box", unit_of_measurement="%")
                ),
                vol.Optional(
                    CONF_CAL_PRESSURE_HPA, default=g(CONF_CAL_PRESSURE_HPA, DEFAULT_CAL_PRESSURE_HPA)
                ): selector.NumberSelector(
                    selector.NumberSelectorConfig(min=-10, max=10, step=0.1, mode="box", unit_of_measurement="hPa")
                ),
                vol.Optional(
                    CONF_CAL_WIND_MS, default=g(CONF_CAL_WIND_MS, DEFAULT_CAL_WIND_MS)
                ): selector.NumberSelector(
                    selector.NumberSelectorConfig(min=-5, max=5, step=0.1, mode="box", unit_of_measurement="m/s")
                ),
            }
        )

    async def async_step_uploads(self, user_input: dict[str, Any] | None = None):
        """Configure upload services."""
        self._ensure_opt()
        self._in_menu_uploads = True
        return await self.async_step_upload_services_opt(user_input)

    async def async_step_diagnostics(self, user_input: dict[str, Any] | None = None):
        """Configure feature toggles & diagnostics."""
        self._ensure_opt()
        self._in_menu_diagnostics = True
        return await self.async_step_features_opt(user_input)

    def _current_sources_for_options(self) -> dict[str, str]:
        current: dict[str, str] = {}
        try:
            entry = self.config_entry
            if entry is not None:
                if CONF_SOURCES in entry.options:
                    current = dict(entry.options[CONF_SOURCES] or {})
                else:
                    current = dict(entry.data.get(CONF_SOURCES, {}))
        except (ValueError, AttributeError):
            pass
        if not current and hasattr(self, "_opt") and self._opt:
            current = dict(self._opt.get(CONF_SOURCES, {}))

        guessed = _guess_defaults(self.hass)
        defaults: dict[str, str] = {}
        for k in REQUIRED_SOURCES:
            val = current.get(k) or guessed.get(k)
            if val:
                defaults[k] = val

        # For optional sources, only use what is currently configured.
        # Do not auto-guess unconfigured or cleared optional sources in the Options flow (issue #149).
        for k in OPTIONAL_SOURCES:
            val = current.get(k)
            if val:
                defaults[k] = val

        return defaults

    async def async_step_required_sources_opt(self, user_input: dict[str, Any] | None = None):
        defaults = self._current_sources_for_options()
        errors: dict[str, str] = {}

        if user_input is not None:
            sources = dict(self._get(CONF_SOURCES, {}))
            for k in REQUIRED_SOURCES:
                eid = user_input.get(k)
                if not eid:
                    errors[k] = "required"
                else:
                    err = _validate_numeric_sensor(self.hass, eid, allow_unknown=k in _ALLOW_UNKNOWN_SOURCE_KEYS)
                    if err:
                        errors[k] = err
                    else:
                        sources[k] = eid
            if not errors:
                self._opt[CONF_SOURCES] = {k: v.strip() for k, v in sources.items()}
                return await self.async_step_optional_sources_opt()
            defaults = _merge_submitted_sources(defaults, user_input, REQUIRED_SOURCES)

        fields = {vol.Required(k, default=defaults.get(k)): _ENTITY_SELECTOR for k in REQUIRED_SOURCES}
        return self.async_show_form(
            step_id="required_sources_opt",
            data_schema=vol.Schema(fields),
            errors=errors,
            last_step=False,
        )

    async def async_step_optional_sources_opt(self, user_input: dict[str, Any] | None = None):
        defaults = self._current_sources_for_options()
        errors: dict[str, str] = {}
        soil_unit = str(
            self._opt.get(CONF_SOIL_MOISTURE_UNIT, self._get(CONF_SOIL_MOISTURE_UNIT, DEFAULT_SOIL_MOISTURE_UNIT))
            or DEFAULT_SOIL_MOISTURE_UNIT
        )

        if user_input is not None:
            soil_unit = str(user_input.get(CONF_SOIL_MOISTURE_UNIT, soil_unit) or DEFAULT_SOIL_MOISTURE_UNIT)
            sources = dict(self._opt.get(CONF_SOURCES) or self._get(CONF_SOURCES, {}))
            for k in OPTIONAL_SOURCES:
                sources.pop(k, None)
                eid = user_input.get(k)
                if not eid:
                    continue
                err = _validate_numeric_sensor(self.hass, eid, allow_unknown=k in _ALLOW_UNKNOWN_SOURCE_KEYS)
                if err:
                    errors[k] = err
                else:
                    sources[k] = eid.strip()
            if not errors:
                self._opt[CONF_SOURCES] = sources
                self._opt[CONF_SOIL_MOISTURE_UNIT] = soil_unit
                if getattr(self, "_in_menu_sources", False):
                    return self.async_create_entry(title="", data=self._opt)
                if self._opt.get(CONF_FORECAST_PROVIDER) in PROVIDERS_REQUIRING_API_KEY:
                    return await self.async_step_forecast_api_key_opt()
                return await self.async_step_features_opt()
            defaults = _merge_submitted_sources(defaults, user_input, OPTIONAL_SOURCES)

        # See async_step_optional_sources for why suggested_value is used
        # instead of default (issue #135: unclearable, unsaveable fields).
        fields = _build_optional_sources_fields(defaults, soil_unit)
        return self.async_show_form(
            step_id="optional_sources_opt",
            data_schema=vol.Schema(fields),
            errors=errors,
            last_step=False,
        )

    # ------------------------------------------------------------------
    # Step 2: Features - all feature toggles
    # ------------------------------------------------------------------
    async def async_step_features_opt(self, user_input: dict[str, Any] | None = None):
        g = self._get
        if user_input is not None:
            self._opt.update(user_input)
            # v2.11: the internet-lightning question only appears when it can matter
            merged = {**self.config_entry.data, **self.config_entry.options, **self._opt}
            if internet_choice_needed(self.hass, merged):
                return await self.async_step_pattern_forecast_opt()
            return await self._features_opt_route(user_input)

        return self.async_show_form(
            step_id="features_opt",
            data_schema=vol.Schema(
                {
                    vol.Optional(
                        CONF_ENABLE_DISPLAY_SENSORS,
                        default=g(CONF_ENABLE_DISPLAY_SENSORS, DEFAULT_ENABLE_DISPLAY_SENSORS),
                    ): selector.BooleanSelector(),
                    vol.Optional(
                        CONF_ENABLE_FIRE_RISK,
                        default=g(CONF_ENABLE_FIRE_RISK, DEFAULT_ENABLE_FIRE_RISK),
                    ): selector.BooleanSelector(),
                    vol.Optional(
                        CONF_ENABLE_FOG, default=g(CONF_ENABLE_FOG, DEFAULT_ENABLE_FOG)
                    ): selector.BooleanSelector(),
                    vol.Optional(
                        CONF_ENABLE_THUNDERSTORM,
                        default=g(CONF_ENABLE_THUNDERSTORM, DEFAULT_ENABLE_THUNDERSTORM),
                    ): selector.BooleanSelector(),
                    vol.Optional(
                        CONF_ENABLE_SEA_TEMP, default=g(CONF_ENABLE_SEA_TEMP, DEFAULT_ENABLE_SEA_TEMP)
                    ): selector.BooleanSelector(),
                    vol.Optional(
                        CONF_ENABLE_AIR_QUALITY, default=g(CONF_ENABLE_AIR_QUALITY, DEFAULT_ENABLE_AIR_QUALITY)
                    ): selector.BooleanSelector(),
                    vol.Optional(
                        CONF_ENABLE_POLLEN, default=g(CONF_ENABLE_POLLEN, DEFAULT_ENABLE_POLLEN)
                    ): selector.BooleanSelector(),
                    vol.Optional(
                        CONF_ENABLE_MOON, default=g(CONF_ENABLE_MOON, DEFAULT_ENABLE_MOON)
                    ): selector.BooleanSelector(),
                    vol.Optional(
                        CONF_ENABLE_SOLAR_FORECAST,
                        default=g(CONF_ENABLE_SOLAR_FORECAST, DEFAULT_ENABLE_SOLAR_FORECAST),
                    ): selector.BooleanSelector(),
                    vol.Optional(
                        CONF_ENABLE_COMFORT_INDICES,
                        default=g(CONF_ENABLE_COMFORT_INDICES, DEFAULT_ENABLE_COMFORT_INDICES),
                    ): selector.BooleanSelector(),
                    vol.Optional(
                        CONF_ENABLE_VIGILANCE_METEO,
                        default=g(CONF_ENABLE_VIGILANCE_METEO, DEFAULT_ENABLE_VIGILANCE_METEO),
                    ): selector.BooleanSelector(),
                    vol.Optional(
                        CONF_ENABLE_VIGICRUES,
                        default=g(CONF_ENABLE_VIGICRUES, DEFAULT_ENABLE_VIGICRUES),
                    ): selector.BooleanSelector(),
                    vol.Optional(
                        CONF_ENABLE_DIAGNOSTICS,
                        default=g(CONF_ENABLE_DIAGNOSTICS, DEFAULT_ENABLE_DIAGNOSTICS),
                    ): selector.BooleanSelector(),
                    vol.Optional(
                        CONF_ENABLE_FWI_COMPONENTS,
                        default=g(CONF_ENABLE_FWI_COMPONENTS, DEFAULT_ENABLE_FWI_COMPONENTS),
                    ): selector.BooleanSelector(),
                    vol.Optional(
                        CONF_ENABLE_ADVANCED_SENSORS,
                        default=g(CONF_ENABLE_ADVANCED_SENSORS, DEFAULT_ENABLE_ADVANCED_SENSORS),
                    ): selector.BooleanSelector(),
                    vol.Optional(
                        CONF_ENABLE_NOWCAST,
                        default=g(CONF_ENABLE_NOWCAST, DEFAULT_ENABLE_NOWCAST),
                    ): selector.BooleanSelector(),
                    vol.Optional(
                        CONF_ENABLE_NEIGHBOR_QC,
                        default=g(CONF_ENABLE_NEIGHBOR_QC, DEFAULT_ENABLE_NEIGHBOR_QC),
                    ): selector.BooleanSelector(),
                    vol.Optional(
                        CONF_ENABLE_PATTERN_FORECAST,
                        default=g(CONF_ENABLE_PATTERN_FORECAST, DEFAULT_ENABLE_PATTERN_FORECAST),
                    ): selector.BooleanSelector(),
                    vol.Optional(
                        CONF_ENABLE_DEGREE_DAYS, default=g(CONF_ENABLE_DEGREE_DAYS, DEFAULT_ENABLE_DEGREE_DAYS)
                    ): selector.BooleanSelector(),
                    vol.Optional(
                        CONF_ENABLE_LIGHTNING, default=g(CONF_ENABLE_LIGHTNING, DEFAULT_ENABLE_LIGHTNING)
                    ): selector.BooleanSelector(),
                    vol.Optional(
                        CONF_ENABLE_INDOOR, default=g(CONF_ENABLE_INDOOR, DEFAULT_ENABLE_INDOOR)
                    ): selector.BooleanSelector(),
                    vol.Optional(
                        CONF_ENABLE_SOIL, default=g(CONF_ENABLE_SOIL, DEFAULT_ENABLE_SOIL)
                    ): selector.BooleanSelector(),
                    vol.Optional(
                        CONF_ENABLE_SNOW, default=g(CONF_ENABLE_SNOW, DEFAULT_ENABLE_SNOW)
                    ): selector.BooleanSelector(),
                    vol.Optional(
                        CONF_ENABLE_AUTO_CALIBRATION,
                        default=g(CONF_ENABLE_AUTO_CALIBRATION, DEFAULT_ENABLE_AUTO_CALIBRATION),
                    ): selector.BooleanSelector(),
                    vol.Optional(
                        CONF_ENABLE_CLIMATE_NORMALS,
                        default=g(CONF_ENABLE_CLIMATE_NORMALS, DEFAULT_ENABLE_CLIMATE_NORMALS),
                    ): selector.BooleanSelector(),
                }
            ),
            last_step=False,
        )

    async def _features_opt_route(self, user_input: dict[str, Any]):
        """Route through sub-steps for enabled data-source features."""
        if user_input.get(CONF_ENABLE_SEA_TEMP):
            return await self.async_step_sea_temp_opt()
        if user_input.get(CONF_ENABLE_AIR_QUALITY):
            return await self.async_step_air_quality_opt()
        if user_input.get(CONF_ENABLE_POLLEN):
            return await self.async_step_pollen_opt()
        if user_input.get(CONF_ENABLE_SOLAR_FORECAST):
            return await self.async_step_solar_forecast_opt()
        if user_input.get(CONF_ENABLE_VIGICRUES):
            return await self.async_step_vigicrues_station_opt()
        if user_input.get(CONF_ENABLE_INDOOR):
            return await self.async_step_indoor_rooms_opt()
        if getattr(self, "_in_menu_diagnostics", False):
            return self.async_create_entry(title="", data=self._opt)
        return await self.async_step_upload_services_opt()

    async def async_step_pattern_forecast_opt(self, user_input: dict[str, Any] | None = None):
        """Pattern Forecast storm data source (no detector mapped, Blitzortung present)."""
        if user_input is not None:
            self._opt.update(user_input)
            return await self._features_opt_route(self._opt)
        return self.async_show_form(
            step_id="pattern_forecast_opt",
            data_schema=vol.Schema(
                {
                    vol.Optional(
                        CONF_PATTERN_STORM_INTERNET_LIGHTNING,
                        default=self._opt.get(
                            CONF_PATTERN_STORM_INTERNET_LIGHTNING,
                            self._get(CONF_PATTERN_STORM_INTERNET_LIGHTNING, DEFAULT_PATTERN_STORM_INTERNET_LIGHTNING),
                        ),
                    ): selector.BooleanSelector(),
                }
            ),
            last_step=False,
        )

    async def async_step_indoor_rooms_opt(self, user_input: dict[str, Any] | None = None):
        """Hub menu for managing named indoor rooms."""
        return await self._rooms_menu()

    async def async_step_upload_services_opt(self, user_input: dict[str, Any] | None = None):
        g = self._get
        if user_input is not None:
            self._opt.update(user_input)
            if user_input.get(CONF_ENABLE_WUNDERGROUND):
                return await self.async_step_wunderground_opt()
            return await self._next_v2_opt_step()

        return self.async_show_form(
            step_id="upload_services_opt",
            data_schema=vol.Schema(
                {
                    vol.Optional(
                        CONF_ENABLE_WUNDERGROUND, default=g(CONF_ENABLE_WUNDERGROUND, DEFAULT_ENABLE_WUNDERGROUND)
                    ): selector.BooleanSelector(),
                    vol.Optional(
                        CONF_ENABLE_WEATHERCLOUD, default=g(CONF_ENABLE_WEATHERCLOUD, DEFAULT_ENABLE_WEATHERCLOUD)
                    ): selector.BooleanSelector(),
                    vol.Optional(
                        CONF_ENABLE_PWSWEATHER, default=g(CONF_ENABLE_PWSWEATHER, DEFAULT_ENABLE_PWSWEATHER)
                    ): selector.BooleanSelector(),
                    vol.Optional(
                        CONF_ENABLE_WOW, default=g(CONF_ENABLE_WOW, DEFAULT_ENABLE_WOW)
                    ): selector.BooleanSelector(),
                    vol.Optional(
                        CONF_ENABLE_AWEKAS, default=g(CONF_ENABLE_AWEKAS, DEFAULT_ENABLE_AWEKAS)
                    ): selector.BooleanSelector(),
                    vol.Optional(
                        CONF_ENABLE_CWOP, default=g(CONF_ENABLE_CWOP, DEFAULT_ENABLE_CWOP)
                    ): selector.BooleanSelector(),
                    vol.Optional(
                        CONF_ENABLE_OWM_STATIONS, default=g(CONF_ENABLE_OWM_STATIONS, DEFAULT_ENABLE_OWM_STATIONS)
                    ): selector.BooleanSelector(),
                    vol.Optional(
                        CONF_ENABLE_WINDY, default=g(CONF_ENABLE_WINDY, DEFAULT_ENABLE_WINDY)
                    ): selector.BooleanSelector(),
                    vol.Optional(
                        CONF_ENABLE_MQTT, default=g(CONF_ENABLE_MQTT, DEFAULT_ENABLE_MQTT)
                    ): selector.BooleanSelector(),
                }
            ),
            last_step=False,
        )

    # ------------------------------------------------------------------
    # Upload credentials + MQTT (shared with the config flow)
    # ------------------------------------------------------------------
    async def _next_v2_opt_step(self):
        return await self._next_upload_step()

    async def async_step_weathercloud_opt(self, user_input: dict[str, Any] | None = None):
        return await self._upload_step("weathercloud", user_input)

    async def async_step_pwsweather_opt(self, user_input: dict[str, Any] | None = None):
        return await self._upload_step("pwsweather", user_input)

    async def async_step_wow_opt(self, user_input: dict[str, Any] | None = None):
        return await self._upload_step("wow", user_input)

    async def async_step_awekas_opt(self, user_input: dict[str, Any] | None = None):
        return await self._upload_step("awekas", user_input)

    async def async_step_owm_stations_opt(self, user_input: dict[str, Any] | None = None):
        return await self._upload_step("owm_stations", user_input)

    async def async_step_windy_opt(self, user_input: dict[str, Any] | None = None):
        return await self._upload_step("windy", user_input)

    async def async_step_cwop_opt(self, user_input: dict[str, Any] | None = None):
        return await self._upload_step("cwop", user_input)

    async def async_step_mqtt_config_opt(self, user_input: dict[str, Any] | None = None):
        return await self._upload_step("mqtt_config", user_input)

    # -- SharedFlowSteps hooks ------------------------------------------

    def _flow_store(self) -> dict[str, Any]:
        return self._opt

    def _flow_default(self, key: str, default: Any) -> Any:
        return self._opt.get(key, self._get(key, default))

    async def _flow_back(self, user_input: dict[str, Any]):
        return None

    def _flow_show(self, step_id: str, schema: vol.Schema, placeholders: dict[str, str]):
        return self.async_show_form(
            step_id=step_id, data_schema=schema, description_placeholders=placeholders, last_step=False
        )

    async def _uploads_done(self):
        return self.async_create_entry(title="", data=self._opt)

    async def _rooms_done(self):
        if getattr(self, "_in_menu_rooms", False):
            return self.async_create_entry(title="", data=self._opt)
        return await self._finish_or_next("indoor_rooms_opt")

    async def async_step_forecast_api_key_opt(self, user_input: dict[str, Any] | None = None):
        """Options step: API key for providers that require one."""
        if user_input is not None:
            self._opt.update(user_input)
            if not getattr(self, "_in_legacy_flow", False):
                return self.async_create_entry(title="", data=self._opt)
            return await self.async_step_features_opt()

        provider = self._opt.get(CONF_FORECAST_PROVIDER, "")
        provider_labels = {
            FORECAST_PROVIDER_OWM: "OpenWeatherMap",
            FORECAST_PROVIDER_PIRATE: "Pirate Weather",
            FORECAST_PROVIDER_METEO_FRANCE: "Météo France",
        }
        provider_api_urls = {
            FORECAST_PROVIDER_OWM: "https://openweathermap.org/api",
            FORECAST_PROVIDER_PIRATE: "https://pirateweather.net/en/latest/",
            FORECAST_PROVIDER_METEO_FRANCE: "https://portail-api.meteofrance.fr/",
        }
        provider_name = provider_labels.get(provider, provider)
        api_url = provider_api_urls.get(provider, "")
        current_key = self._opt.get(CONF_FORECAST_API_KEY, self._get(CONF_FORECAST_API_KEY, ""))

        return self.async_show_form(
            step_id="forecast_api_key_opt",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_FORECAST_API_KEY, default=current_key): selector.TextSelector(
                        selector.TextSelectorConfig(type=selector.TextSelectorType.PASSWORD)
                    ),
                }
            ),
            description_placeholders={"provider_name": provider_name, "api_url": api_url},
        )

    # ------------------------------------------------------------------
    # Sub-steps for each configurable feature
    # ------------------------------------------------------------------
    def _opt_next_after(self, after: str):
        """Route to the next enabled feature sub-step."""
        order = [
            (CONF_ENABLE_SEA_TEMP, "sea_temp_opt"),
            (CONF_ENABLE_AIR_QUALITY, "air_quality_opt"),
            (CONF_ENABLE_POLLEN, "pollen_opt"),
            (CONF_ENABLE_SOLAR_FORECAST, "solar_forecast_opt"),
            (CONF_ENABLE_VIGICRUES, "vigicrues_station_opt"),
            (CONF_ENABLE_INDOOR, "indoor_rooms_opt"),
        ]
        past = False
        for conf_key, step_name in order:
            if step_name == after:
                past = True
                continue
            if past and self._opt.get(conf_key):
                return getattr(self, f"async_step_{step_name}")()
        return None  # signals: proceed to upload_services_opt

    async def _finish_or_next(self, after: str):
        nxt = self._opt_next_after(after)
        if nxt is not None:
            return await nxt
        if getattr(self, "_in_menu_diagnostics", False):
            return self.async_create_entry(title="", data=self._opt)
        return await self.async_step_upload_services_opt()

    async def async_step_sea_temp_opt(self, user_input: dict[str, Any] | None = None):
        g = self._get
        default_lat = getattr(self.hass.config, "latitude", 0.0) or 0.0
        default_lon = getattr(self.hass.config, "longitude", 0.0) or 0.0
        if user_input is not None:
            self._opt.update(user_input)
            return await self._finish_or_next("sea_temp_opt")
        return self.async_show_form(
            step_id="sea_temp_opt",
            data_schema=vol.Schema(
                {
                    vol.Optional(
                        CONF_SEA_TEMP_LAT, default=g(CONF_SEA_TEMP_LAT, round(default_lat, 4))
                    ): selector.NumberSelector(selector.NumberSelectorConfig(min=-90, max=90, step=0.001, mode="box")),
                    vol.Optional(
                        CONF_SEA_TEMP_LON, default=g(CONF_SEA_TEMP_LON, round(default_lon, 4))
                    ): selector.NumberSelector(
                        selector.NumberSelectorConfig(min=-180, max=180, step=0.001, mode="box")
                    ),
                }
            ),
            last_step=False,
        )

    async def async_step_wunderground_opt(self, user_input: dict[str, Any] | None = None):
        g = self._get
        errors: dict[str, str] = {}
        if user_input is not None:
            station_id = str(user_input.get(CONF_WU_STATION_ID, "")).strip()
            api_key = str(user_input.get(CONF_WU_API_KEY, "")).strip()
            if not api_key:
                api_key = g(CONF_WU_API_KEY, "")  # keep existing key if not re-entered
            if station_id and api_key:
                valid, err = await _validate_wu_credentials(self.hass, station_id, api_key)
                if not valid:
                    errors[CONF_WU_API_KEY] = err or "invalid_api_key"
                else:
                    self._opt[CONF_WU_STATION_ID] = station_id
                    self._opt[CONF_WU_API_KEY] = api_key
                    self._opt[CONF_WU_INTERVAL_MIN] = int(user_input.get(CONF_WU_INTERVAL_MIN, DEFAULT_WU_INTERVAL_MIN))
            else:
                self._opt[CONF_WU_STATION_ID] = station_id
                self._opt[CONF_WU_API_KEY] = api_key
                self._opt[CONF_WU_INTERVAL_MIN] = int(user_input.get(CONF_WU_INTERVAL_MIN, DEFAULT_WU_INTERVAL_MIN))
            if not errors:
                return await self._next_v2_opt_step()
        return self.async_show_form(
            step_id="wunderground_opt",
            data_schema=vol.Schema(
                {
                    vol.Optional(CONF_WU_STATION_ID, default=g(CONF_WU_STATION_ID, "")): selector.TextSelector(
                        selector.TextSelectorConfig(type="text")
                    ),
                    vol.Optional(CONF_WU_API_KEY, default=""): selector.TextSelector(
                        selector.TextSelectorConfig(type="password")
                    ),
                    vol.Optional(
                        CONF_WU_INTERVAL_MIN, default=g(CONF_WU_INTERVAL_MIN, DEFAULT_WU_INTERVAL_MIN)
                    ): selector.NumberSelector(
                        selector.NumberSelectorConfig(min=1, max=30, step=1, mode="box", unit_of_measurement="min")
                    ),
                }
            ),
            errors=errors,
            description_placeholders={"info": "Leave API key blank to keep existing key. Will validate."},
            last_step=False,
        )

    async def async_step_air_quality_opt(self, user_input: dict[str, Any] | None = None):
        g = self._get
        if user_input is not None:
            self._opt[CONF_AQI_SCALE] = str(user_input.get(CONF_AQI_SCALE, DEFAULT_AQI_SCALE))
            self._opt[CONF_AQI_INTERVAL_MIN] = int(user_input.get(CONF_AQI_INTERVAL_MIN, DEFAULT_AQI_INTERVAL_MIN))
            return await self._finish_or_next("air_quality_opt")
        return self.async_show_form(
            step_id="air_quality_opt",
            data_schema=vol.Schema(
                {
                    vol.Optional(CONF_AQI_SCALE, default=g(CONF_AQI_SCALE, DEFAULT_AQI_SCALE)): selector.SelectSelector(
                        selector.SelectSelectorConfig(
                            options=AQI_SCALE_OPTIONS,
                            mode="dropdown",
                            translation_key="aqi_scale",
                        )
                    ),
                    vol.Optional(
                        CONF_AQI_INTERVAL_MIN, default=g(CONF_AQI_INTERVAL_MIN, DEFAULT_AQI_INTERVAL_MIN)
                    ): selector.NumberSelector(
                        selector.NumberSelectorConfig(min=15, max=360, step=15, mode="box", unit_of_measurement="min")
                    ),
                }
            ),
            last_step=False,
        )

    async def async_step_pollen_opt(self, user_input: dict[str, Any] | None = None):
        """Pollen options confirmation. v0.3.0: data via Open-Meteo, no API key needed."""
        if user_input is not None:
            return await self._finish_or_next("pollen_opt")
        return self.async_show_form(
            step_id="pollen_opt",
            data_schema=vol.Schema({}),
            last_step=False,
        )

    async def async_step_solar_forecast_opt(self, user_input: dict[str, Any] | None = None):
        g = self._get
        if user_input is not None:
            self._opt[CONF_SOLAR_PEAK_KW] = float(user_input.get(CONF_SOLAR_PEAK_KW, DEFAULT_SOLAR_PEAK_KW))
            self._opt[CONF_SOLAR_PANEL_AZIMUTH] = int(
                user_input.get(CONF_SOLAR_PANEL_AZIMUTH, DEFAULT_SOLAR_PANEL_AZIMUTH)
            )
            self._opt[CONF_SOLAR_PANEL_TILT] = int(user_input.get(CONF_SOLAR_PANEL_TILT, DEFAULT_SOLAR_PANEL_TILT))
            self._opt[CONF_SOLAR_INTERVAL_MIN] = int(
                user_input.get(CONF_SOLAR_INTERVAL_MIN, DEFAULT_SOLAR_INTERVAL_MIN)
            )
            self._opt[CONF_SOLAR_PV_ENERGY_ENTITIES] = _pv_meter_list(user_input.get(CONF_SOLAR_PV_ENERGY_ENTITIES))
            self._opt[CONF_ET0_ILLUMINANCE_FALLBACK] = bool(
                user_input.get(CONF_ET0_ILLUMINANCE_FALLBACK, DEFAULT_ET0_ILLUMINANCE_FALLBACK)
            )
            return await self._finish_or_next("solar_forecast_opt")
        return self.async_show_form(
            step_id="solar_forecast_opt",
            data_schema=vol.Schema(
                {
                    vol.Optional(
                        CONF_SOLAR_PEAK_KW, default=g(CONF_SOLAR_PEAK_KW, DEFAULT_SOLAR_PEAK_KW)
                    ): selector.NumberSelector(
                        selector.NumberSelectorConfig(
                            min=0.1,
                            max=100.0,
                            step=0.1,
                            mode="box",
                            unit_of_measurement="kWp",
                        )
                    ),
                    vol.Optional(
                        CONF_SOLAR_PANEL_AZIMUTH, default=g(CONF_SOLAR_PANEL_AZIMUTH, DEFAULT_SOLAR_PANEL_AZIMUTH)
                    ): selector.NumberSelector(
                        selector.NumberSelectorConfig(min=0, max=359, step=1, mode="box", unit_of_measurement="°")
                    ),
                    vol.Optional(
                        CONF_SOLAR_PANEL_TILT, default=g(CONF_SOLAR_PANEL_TILT, DEFAULT_SOLAR_PANEL_TILT)
                    ): selector.NumberSelector(
                        selector.NumberSelectorConfig(min=0, max=90, step=1, mode="box", unit_of_measurement="°")
                    ),
                    vol.Optional(
                        CONF_SOLAR_INTERVAL_MIN, default=g(CONF_SOLAR_INTERVAL_MIN, DEFAULT_SOLAR_INTERVAL_MIN)
                    ): selector.NumberSelector(
                        selector.NumberSelectorConfig(min=30, max=360, step=30, mode="box", unit_of_measurement="min")
                    ),
                    # suggested_value, not default: the meters must stay clearable (issue #135).
                    vol.Optional(
                        CONF_SOLAR_PV_ENERGY_ENTITIES,
                        description={"suggested_value": _pv_meter_list(g(CONF_SOLAR_PV_ENERGY_ENTITIES, [])) or None},
                    ): _PV_METER_SELECTOR,
                    vol.Optional(
                        CONF_ET0_ILLUMINANCE_FALLBACK,
                        default=g(CONF_ET0_ILLUMINANCE_FALLBACK, DEFAULT_ET0_ILLUMINANCE_FALLBACK),
                    ): selector.BooleanSelector(),
                }
            ),
            description_placeholders={
                "info": "Azimuth: 0=N, 90=E, 180=S, 270=W. Tilt: degrees from horizontal. "
                "PV energy meters (optional): the kWh meters that count your solar production, as in the Energy "
                "dashboard. With them, ws_core learns a local PV forecast from Open-Meteo irradiance and your real yield. "
                "The illuminance fallback derives an approximate solar radiation from a lux sensor for the ET₀ "
                "Penman-Monteith sensor when no solar_radiation source is mapped - lower confidence than a real "
                "pyranometer reading, and only used if an illuminance sensor is also mapped in Sources."
            },
            last_step=False,
        )

    async def async_step_vigicrues_station_opt(self, user_input: dict[str, Any] | None = None):
        """Options flow: pick one or more Vigicrues hydrometric stations or keep auto-detect."""
        g = self._get
        if user_input is not None:
            selected_codes: list[str] = user_input.get(CONF_VIGICRUES_STATIONS) or []
            stations: list[dict[str, str]] = []
            for code in selected_codes:
                code = code.strip()
                if not code:
                    continue
                for opt in getattr(self, "_vigicrues_station_options_opt", []):
                    if opt["value"] == code:
                        stations.append({"code": code, "name": opt.get("_name", code), "river": opt.get("_river", "")})
                        break
            # Empty list means auto-detect nearest station
            self._opt[CONF_VIGICRUES_STATIONS] = stations
            return await self._finish_or_next("vigicrues_station_opt")

        lat = (
            self._opt.get(CONF_FORECAST_LAT)
            or g(CONF_FORECAST_LAT, None)
            or getattr(self.hass.config, "latitude", 0.0)
            or 0.0
        )
        lon = (
            self._opt.get(CONF_FORECAST_LON)
            or g(CONF_FORECAST_LON, None)
            or getattr(self.hass.config, "longitude", 0.0)
            or 0.0
        )
        options = await _fetch_vigicrues_station_options(self.hass, lat, lon)

        # Pre-select previously chosen stations (migrate legacy single-code if needed)
        existing: list[dict] = self._opt.get(CONF_VIGICRUES_STATIONS) or g(CONF_VIGICRUES_STATIONS, []) or []
        if not existing:
            legacy_code = (
                self._opt.get(CONF_VIGICRUES_STATION_CODE) or g(CONF_VIGICRUES_STATION_CODE, "") or ""
            ).strip()
            if legacy_code:
                existing = [{"code": legacy_code}]
        options = _ensure_selected_stations_present(options, existing)
        self._vigicrues_station_options_opt = options
        current_codes = [s["code"] for s in existing if s.get("code")]

        return self.async_show_form(
            step_id="vigicrues_station_opt",
            data_schema=vol.Schema(
                {
                    vol.Optional(CONF_VIGICRUES_STATIONS, default=current_codes): selector.SelectSelector(
                        selector.SelectSelectorConfig(
                            options=[{"value": o["value"], "label": o["label"]} for o in options],
                            mode="dropdown",
                            multiple=True,
                        )
                    ),
                }
            ),
            last_step=False,
        )
