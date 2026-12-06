"""Weather platform for Weather Station Core (weather.* entity)."""

from __future__ import annotations

import contextlib
import math
from datetime import UTC, datetime, timedelta, tzinfo
from typing import Any

from homeassistant.components.weather import WeatherEntity

try:
    from homeassistant.components.weather import WeatherEntityFeature
except Exception:  # pragma: no cover
    WeatherEntityFeature = None  # type: ignore
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import (
    ATTR_ATTRIBUTION,
    UnitOfLength,
    UnitOfPrecipitationDepth,
    UnitOfPressure,
    UnitOfSpeed,
    UnitOfTemperature,
)
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from homeassistant.util import dt as dt_util
from homeassistant.util.unit_conversion import DistanceConverter

from .algorithms import calculate_apparent_temperature
from .const import (
    CONF_PREFIX,
    DEFAULT_PREFIX,
    DOMAIN,
    KEY_CURRENT_CONDITION,
    KEY_DEW_POINT_C,
    KEY_FEELS_LIKE_C,
    KEY_FORECAST,
    KEY_NORM_HUMIDITY,
    KEY_NORM_PRESSURE_HPA,
    KEY_NORM_TEMP_C,
    KEY_NORM_WIND_DIR_DEG,
    KEY_NORM_WIND_GUST_MS,
    KEY_NORM_WIND_SPEED_MS,
    KEY_PACKAGE_OK,
    KEY_RAIN_RATE_FILT,
    KEY_SEA_LEVEL_PRESSURE_HPA,
    KEY_UV,
)

# Nowcast taper: local sensor weight for hours 0, 1, 2 of the hourly forecast.
# By hour 3 the NWP model is fully trusted (weight 0.0).
_NOWCAST_LOCAL_WEIGHTS = [0.7, 0.4, 0.2]

# Weather-entity registry option per unit kind from coordinator.explicit_units().
_WEATHER_UNIT_OPTIONS = {
    "temperature": "temperature_unit",
    "pressure": "pressure_unit",
    "wind": "wind_speed_unit",
    "rain": "precipitation_unit",
    "distance": "visibility_unit",
}


def _nowcast_blend(local_val: float | None, api_val: float | None, local_w: float) -> float | None:
    """Weighted blend of a local reading and an API value."""
    if local_val is None:
        return api_val
    if api_val is None:
        return local_val
    result = local_val * local_w + api_val * (1.0 - local_w)
    return round(result, 1)


def _local_iso(value: str) -> str:
    """ISO datetime with HA's UTC offset for a local "YYYY-MM-DD[THH:MM[:SS]]" string.

    The frontend reads a datetime without an offset in the browser's timezone,
    so the offset is always attached. Strings that already carry one are
    passed through unchanged.
    """
    try:
        dt = datetime.fromisoformat(value)
    except ValueError:
        return value
    if dt.tzinfo is not None:
        return value
    return dt_util.as_local(dt).isoformat()  # a naive value is taken as local


def _current_now_context() -> tuple[datetime, datetime, tzinfo | None]:
    """Return (actual_now_local, actual_now_utc, local_tz) without truncating minutes."""
    now_raw = dt_util.now()
    local_tz = now_raw.tzinfo or dt_util.get_default_time_zone()
    now_local = now_raw.replace(tzinfo=local_tz) if now_raw.tzinfo is None else now_raw
    return now_local, now_local.astimezone(UTC), local_tz


def _hourly_slot_utc(item: dict[str, Any], local_tz: tzinfo | None) -> datetime | None:
    """Parse an hourly forecast slot timestamp into UTC."""
    dt_s = item.get("datetime")
    utc_s = item.get("utc_datetime")
    if not dt_s and not utc_s:
        return None
    slot_dt = dt_util.parse_datetime(str(utc_s)) if utc_s else None
    if slot_dt is None and dt_s:
        slot_dt = dt_util.parse_datetime(_local_iso(str(dt_s)))
    if slot_dt is None:
        return None
    if slot_dt.tzinfo is None:
        slot_dt = slot_dt.replace(tzinfo=local_tz)
    return slot_dt.astimezone(UTC)


def _hourly_lead_hours(slot_utc: datetime, actual_now_utc: datetime) -> int | None:
    """Return lead hours for interval [slot_utc, slot_utc + 1h), or None when past."""
    if slot_utc + timedelta(hours=1) <= actual_now_utc:
        return None
    if slot_utc <= actual_now_utc:
        return 0
    delta_s = (slot_utc - actual_now_utc).total_seconds()
    return max(1, math.ceil((delta_s - 1e-6) / 3600.0))


def _weathercode_to_condition(code: int | None) -> str | None:
    if code is None:
        return None
    c = int(code)
    if c == 0:
        return "sunny"
    if c in (1, 2, 3):
        return "partlycloudy" if c != 3 else "cloudy"
    if c in (45, 48):
        return "fog"
    if c in (51, 53, 55, 56, 57):
        return "rainy"
    if c in (61, 63, 66, 67, 80, 81):
        return "rainy"
    if c in (71, 73, 75, 77, 85, 86):
        return "snowy"
    if c in (65, 82):
        return "pouring"
    if c in (68, 69, 83, 84):
        return "snowy-rainy"
    if c in (89, 90):
        return "hail"
    if c in (95, 96, 99):
        return "lightning-rainy"
    return None


def _resolve_forecast_condition(item: dict[str, Any]) -> str | None:
    """Prefer a provider's HA condition string when present; fall back to WMO code."""
    cond = item.get("condition")
    if isinstance(cond, str) and cond.strip():
        return cond.strip()
    return _weathercode_to_condition(item.get("weathercode"))


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities) -> None:
    coordinator = entry.runtime_data
    prefix = (entry.options.get(CONF_PREFIX) or entry.data.get(CONF_PREFIX) or DEFAULT_PREFIX).strip().lower()
    async_add_entities([WSStationWeather(coordinator, entry, prefix)])


class WSStationWeather(CoordinatorEntity, WeatherEntity):
    """Weather entity derived from the coordinator."""

    _attr_native_temperature_unit = UnitOfTemperature.CELSIUS
    _attr_native_pressure_unit = UnitOfPressure.HPA
    _attr_native_wind_speed_unit = UnitOfSpeed.METERS_PER_SECOND
    _attr_native_precipitation_unit = UnitOfPrecipitationDepth.MILLIMETERS
    _attr_suggested_display_precision = 1

    def __init__(self, coordinator, entry: ConfigEntry, prefix: str) -> None:
        super().__init__(coordinator)
        self._entry = entry
        self._prefix = prefix
        self._attr_unique_id = f"{entry.entry_id}_weather"
        self.entity_id = f"weather.{prefix}"
        self._attr_name = "Weather Station Core"
        if WeatherEntityFeature is not None:
            self._attr_supported_features = WeatherEntityFeature.FORECAST_DAILY | WeatherEntityFeature.FORECAST_HOURLY

    @property
    def device_info(self):
        return {"identifiers": {(DOMAIN, self._entry.entry_id)}}

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        self._async_sync_registry_units()

    @callback
    def _async_sync_registry_units(self) -> None:
        """Show the weather entity in the units chosen in ws_core.

        A weather entity displays the HA unit system's units unless its registry
        options name others, and those options are also where HA's entity
        settings save the user's own choice. ws_core remembers what it wrote
        under its own key and only ever replaces those values.
        """
        entry = self.registry_entry
        if entry is None:
            return
        want = {_WEATHER_UNIT_OPTIONS[k]: u for k, u in self.coordinator.explicit_units().items()}
        current = dict(entry.options.get("weather", {}))
        ours = dict(entry.options.get(DOMAIN, {}))
        applied = dict(ours.get("weather_units", {}))
        new = dict(current)
        for key in set(want) | set(applied):
            if key in current and current[key] != applied.get(key):
                continue  # chosen by the user in HA
            if key in want:
                new[key] = want[key]
            else:
                new.pop(key, None)
        new_applied = {k: v for k, v in want.items() if new.get(k) == v}
        if new == current and new_applied == applied:
            return
        registry = er.async_get(self.hass)
        registry.async_update_entity_options(self.entity_id, "weather", new)
        ours["weather_units"] = new_applied
        self.registry_entry = registry.async_update_entity_options(self.entity_id, DOMAIN, ours)
        self.async_registry_entry_updated()

    @callback
    def _handle_coordinator_update(self) -> None:
        """Write state and push fresh forecasts to subscribed frontend cards.

        Forecast subscriptions are not refreshed by a state write alone;
        without this, open forecast cards kept stale data until resubscribed.
        """
        super()._handle_coordinator_update()
        self._entry.async_create_task(self.hass, self.async_update_listeners(None))

    @property
    def available(self) -> bool:
        d = self.coordinator.data or {}
        return bool(d.get(KEY_PACKAGE_OK))

    @property
    def native_temperature(self) -> float | None:
        return (self.coordinator.data or {}).get(KEY_NORM_TEMP_C)

    @property
    def humidity(self) -> float | None:
        return (self.coordinator.data or {}).get(KEY_NORM_HUMIDITY)

    @property
    def native_pressure(self) -> float | None:
        d = self.coordinator.data or {}
        return d.get(KEY_SEA_LEVEL_PRESSURE_HPA) or d.get(KEY_NORM_PRESSURE_HPA)

    @property
    def native_wind_speed(self) -> float | None:
        return (self.coordinator.data or {}).get(KEY_NORM_WIND_SPEED_MS)

    @property
    def wind_bearing(self) -> float | None:
        return (self.coordinator.data or {}).get(KEY_NORM_WIND_DIR_DEG)

    @property
    def native_apparent_temperature(self) -> float | None:
        return (self.coordinator.data or {}).get(KEY_FEELS_LIKE_C)

    @property
    def native_dew_point(self) -> float | None:
        return (self.coordinator.data or {}).get(KEY_DEW_POINT_C)

    @property
    def native_wind_gust_speed(self) -> float | None:
        return (self.coordinator.data or {}).get(KEY_NORM_WIND_GUST_MS)

    @property
    def uv_index(self) -> float | None:
        return (self.coordinator.data or {}).get(KEY_UV)

    _PROVIDER_ATTRIBUTION = {
        "open_meteo": "Open-Meteo",
        "open-meteo": "Open-Meteo",
        "met_no": "MET Norway",
        "nws_noaa": "NOAA / National Weather Service",
        "openweathermap": "OpenWeatherMap",
        "pirate_weather": "Pirate Weather",
        "meteo_france": "Météo-France",
        "ha_weather_entity": "Home Assistant weather entity",
    }

    @property
    def attribution(self) -> str:
        fc = (self.coordinator.data or {}).get(KEY_FORECAST) or {}
        src_attr = fc.get("source_attribution")
        if isinstance(src_attr, str) and src_attr.strip():
            return f"Local station data processed by Weather Station Core – {src_attr.strip()}"
        src_name = fc.get("source_name")
        if isinstance(src_name, str) and src_name.strip():
            return f"Local station data processed by Weather Station Core – forecast by {src_name.strip()}"
        prov = str(fc.get("provider") or "").strip()
        credit = self._PROVIDER_ATTRIBUTION.get(prov)
        if credit:
            return f"Local station data processed by Weather Station Core – forecast by {credit}"
        return "Local station data processed by Weather Station Core"

    _LOCAL_CONDITION_MAP = {
        "sunny": "sunny",
        "partly-cloudy": "partlycloudy",
        "cloudy": "cloudy",
        "overcast": "cloudy",
        "overcast-night": "cloudy",
        "clear-night": "clear-night",
        "rainy": "rainy",
        "drizzle": "rainy",
        "heavy-rain": "pouring",
        "thunderstorm": "lightning-rainy",
        "pre-storm": "cloudy",
        "severe-storm": "exceptional",
        "hurricane": "exceptional",
        "snowy": "snowy",
        "snow-accumulation": "snowy",
        "sleet": "snowy-rainy",
        "fog": "fog",
        "misty-morning": "fog",
        "windy": "windy",
        "windy-night": "windy",
        "hot": "sunny",
        "cold": "clear-night",
        "sunrise": "sunny",
        "sunset": "sunny",
        "golden-hour": "sunny",
        "clearing-after-rain": "partlycloudy",
        "icy-conditions": "snowy",
        "sandstorm": "exceptional",
        "african-dust": "exceptional",
        "smoke": "fog",
        "hazy-sun": "sunny",
    }

    @property
    def condition(self) -> str | None:
        """Determine the current weather condition.

        v0.3.0 fix: prefer the local-sensor-driven KEY_CURRENT_CONDITION
        (which integrates illuminance, rain rate, wind, etc. in real time)
        over Open-Meteo's daily weathercode summary. Open-Meteo's *hourly*
        weathercode is used as a fallback when local data is unavailable.
        Previously, the daily weathercode for *the whole day* was returned
        as the current condition, causing "cloudy" when the sun was clearly
        out.
        """
        d = self.coordinator.data or {}

        # 1. Local condition (computed by determine_current_condition).
        # This integrates real-time illuminance, rain rate, wind gust, etc.
        local = d.get(KEY_CURRENT_CONDITION)
        if local:
            return self._LOCAL_CONDITION_MAP.get(local, "partlycloudy")

        # 2. Open-Meteo hourly weathercode for the current hour.
        fc = d.get(KEY_FORECAST) or {}
        hourly = fc.get("hourly") or []
        if hourly:
            now_local, now_utc, local_tz = _current_now_context()
            now_iso = now_local.strftime("%Y-%m-%dT%H")
            for item in hourly:
                slot_utc = _hourly_slot_utc(item, local_tz)
                matched = (
                    _hourly_lead_hours(slot_utc, now_utc) == 0
                    if slot_utc is not None
                    else str(item.get("datetime", "")).startswith(now_iso)
                )
                if matched:
                    h_cond = _resolve_forecast_condition(item)
                    if h_cond:
                        return h_cond
                    break

        # 3. Fallback: Open-Meteo daily summary (least-preferred).
        daily = fc.get("daily") or []
        if daily:
            api_cond = _resolve_forecast_condition(daily[0])
            if api_cond:
                return api_cond
        return None

    def _add_optional_forecast_fields(
        self, entry: dict[str, Any], item: dict[str, Any], *, include_daily: bool
    ) -> None:
        if include_daily:
            if item.get("cloud_cover") is not None:
                entry["cloud_coverage"] = item["cloud_cover"]
            if item.get("humidity") is not None:
                entry["humidity"] = item["humidity"]
        if item.get("pressure_hpa") is not None:
            entry["native_pressure"] = item["pressure_hpa"]
        if item.get("visibility_km") is not None:
            # Home Assistant converts forecast pressure, but passes visibility through.
            entry["visibility"] = round(
                DistanceConverter.convert(item["visibility_km"], UnitOfLength.KILOMETERS, self._visibility_unit),
                2,
            )
        if item.get("uv_index") is not None:
            entry["uv_index"] = item["uv_index"]
        if item.get("wind_bearing") is not None:
            entry["wind_bearing"] = item["wind_bearing"]

    def _build_daily_forecast(self) -> list[dict[str, Any]] | None:
        d = self.coordinator.data or {}
        fc = d.get(KEY_FORECAST) or {}
        daily = fc.get("daily") or []
        if not daily:
            return None
        out: list[dict[str, Any]] = []
        for item in daily:
            date_s = item.get("date")
            if not date_s:
                continue
            dt = _local_iso(f"{str(date_s)[:10]}T12:00:00")
            wind_kmh = item.get("wind_kmh")
            wind_ms = (float(wind_kmh) / 3.6) if wind_kmh is not None else None
            gust_kmh = item.get("gust_kmh")
            gust_ms = (float(gust_kmh) / 3.6) if gust_kmh is not None else None
            entry: dict[str, Any] = {
                "datetime": dt,
                "native_temperature": item.get("tmax_c"),
                "native_templow": item.get("tmin_c"),
                "native_precipitation": item.get("precip_mm"),
                "precipitation_probability": item.get("precip_prob"),
                "native_wind_speed": wind_ms,
                "native_wind_gust_speed": gust_ms,
                "condition": _resolve_forecast_condition(item),
                ATTR_ATTRIBUTION: self.attribution,
            }
            self._add_optional_forecast_fields(entry, item, include_daily=True)
            out.append(entry)
        return out

    def _build_hourly_forecast(self) -> list[dict[str, Any]] | None:
        d = self.coordinator.data or {}
        fc = d.get(KEY_FORECAST) or {}
        hourly = fc.get("hourly") or []
        if not hourly:
            return None

        # Nowcast: gather current local sensor readings for 0-2h blending
        local_temp = d.get(KEY_NORM_TEMP_C)
        local_humidity = d.get(KEY_NORM_HUMIDITY)
        local_dew = d.get(KEY_DEW_POINT_C)
        local_apparent = d.get(KEY_FEELS_LIKE_C)
        local_wind_ms = d.get(KEY_NORM_WIND_SPEED_MS)
        local_gust_ms = d.get(KEY_NORM_WIND_GUST_MS)
        local_condition = d.get(KEY_CURRENT_CONDITION)
        local_rain_rate = d.get(KEY_RAIN_RATE_FILT)  # mm/h  → approx mm in 1h
        now_local, now_utc, local_tz = _current_now_context()
        now_hour_iso = now_local.strftime("%Y-%m-%dT%H")

        out: list[dict[str, Any]] = []
        for item in hourly:
            dt_s = item.get("datetime")
            utc_s = item.get("utc_datetime")
            if not dt_s and not utc_s:
                continue
            slot_utc = _hourly_slot_utc(item, local_tz)
            lead_h: int | None = None
            if slot_utc is not None:
                lead_h = _hourly_lead_hours(slot_utc, now_utc)
                if lead_h is None:
                    continue
                dt = dt_util.as_local(slot_utc).isoformat()
            else:
                raw_s = str(dt_s or utc_s)
                if raw_s[:13] < now_hour_iso:
                    continue
                dt = _local_iso(raw_s)
            wind_kmh = item.get("wind_kmh")
            wind_ms = (float(wind_kmh) / 3.6) if wind_kmh is not None else None
            gust_kmh = item.get("gust_kmh")
            gust_ms = (float(gust_kmh) / 3.6) if gust_kmh is not None else None

            if lead_h is not None and 0 <= lead_h < len(_NOWCAST_LOCAL_WEIGHTS):
                lw = _NOWCAST_LOCAL_WEIGHTS[lead_h]
                temperature = _nowcast_blend(local_temp, item.get("temp_c"), lw)
                apparent = _nowcast_blend(local_apparent, item.get("apparent_temp_c"), lw)
                dew = _nowcast_blend(local_dew, item.get("dewpoint_c"), lw)
                humidity = _nowcast_blend(local_humidity, item.get("humidity"), lw)
                # Wind: local sensors are more accurate than NWP for immediate hours
                wind_ms = _nowcast_blend(local_wind_ms, wind_ms, lw)
                gust_ms = _nowcast_blend(local_gust_ms, gust_ms, lw)
                # For hour 0 use local condition; beyond that use API
                if lead_h == 0 and local_condition:
                    condition = self._LOCAL_CONDITION_MAP.get(local_condition, "partlycloudy")
                else:
                    condition = _resolve_forecast_condition(item)
                # Precipitation: use rain rate as a 1h proxy for slot 0
                if lead_h == 0 and local_rain_rate is not None:
                    precip = _nowcast_blend(local_rain_rate, item.get("precip_mm"), lw)
                else:
                    precip = item.get("precip_mm")
            else:
                temperature = item.get("temp_c")
                apparent = item.get("apparent_temp_c")
                dew = item.get("dewpoint_c")
                humidity = item.get("humidity")
                condition = _resolve_forecast_condition(item)
                precip = item.get("precip_mm")

            if apparent is None and temperature is not None and humidity is not None and wind_ms is not None:
                with contextlib.suppress(TypeError, ValueError):
                    apparent = calculate_apparent_temperature(float(temperature), float(humidity), float(wind_ms))

            entry = {
                "datetime": dt,
                "native_temperature": temperature,
                "native_apparent_temperature": apparent,
                "native_dew_point": dew,
                "precipitation_probability": item.get("precip_prob"),
                "native_precipitation": precip,
                "native_wind_speed": wind_ms,
                "native_wind_gust_speed": gust_ms,
                "humidity": humidity,
                "cloud_coverage": item.get("cloud_cover"),
                "condition": condition,
                ATTR_ATTRIBUTION: self.attribution,
            }
            self._add_optional_forecast_fields(entry, item, include_daily=False)
            out.append(entry)
        return out

    @property
    def forecast(self) -> list[dict[str, Any]] | None:
        return self._build_daily_forecast()

    async def async_forecast_daily(self) -> list[dict[str, Any]] | None:
        return self._build_daily_forecast()

    async def async_forecast_hourly(self) -> list[dict[str, Any]] | None:
        return self._build_hourly_forecast()
