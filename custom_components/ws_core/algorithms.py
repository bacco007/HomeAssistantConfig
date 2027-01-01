"""Meteorological algorithms for Weather Station Core.

All algorithms are documented with source references, input ranges,
and typical error bounds. Ported from the original ws_station YAML
package (v1.0.3) by Konstantinos, with corrections and additions.

References:
  - Alduchov & Eskridge 1996: Magnus-form dew point constants
  - Buck 1981: Frost point (saturation over ice)
  - Stull 2011: Wet-bulb temperature approximation
  - Steadman 1994 / BOM: Apparent temperature
  - Steadman 1979 / Davis Instruments 2001: THW and THSW indices
  - Negretti & Zambra / Zambretti: Barometric forecaster
  - WMO No. 8, No. 306: Pressure tendency, Beaufort scale
  - Van Wagner 1987: Fire weather index structure (simplified)
"""

from __future__ import annotations

import math
from bisect import bisect_right
from datetime import UTC, datetime, timedelta
from typing import Any

# ---------------------------------------------------------------------------
# Moon phase UI helpers
# ---------------------------------------------------------------------------

# MOON_ILLUMINATION: approximate percentage illumination by phase.
# Used by coordinator to populate KEY_MOON_ILLUMINATION_PCT.
MOON_ILLUMINATION = {
    "new_moon": 0,
    "waxing_crescent": 25,
    "first_quarter": 50,
    "waxing_gibbous": 75,
    "full_moon": 100,
    "waning_gibbous": 75,
    "last_quarter": 50,
    "waning_crescent": 25,
}


# ---------------------------------------------------------------------------
# Dew point, frost point, wet-bulb
# ---------------------------------------------------------------------------


def calculate_dew_point(temp_c: float, humidity: float) -> float:
    """Magnus-formula dew point over liquid water (Alduchov & Eskridge 1996).

    Uses saturation-over-water constants at all temperatures:
      a=17.625, b=243.04

    Valid range: -45 C to +60 C, 1%-100% RH.
    Max error < 0.1 C across valid range.
    """
    a, b = 17.625, 243.04
    rh_clamped = max(1.0, min(100.0, humidity))
    gamma = (a * temp_c) / (b + temp_c) + math.log(rh_clamped / 100.0)
    return round((b * gamma) / (a - gamma), 2)


def calculate_frost_point(temp_c: float, humidity: float) -> float:
    """Frost point: temperature at which the air saturates with respect to ice.

    Relative humidity is reported with respect to liquid water, so the actual
    vapour pressure is taken from the water Magnus curve (Alduchov & Eskridge
    1996) and then inverted on the ice Magnus curve (Buck 1981:
    a=22.587, b=273.86). Using ice constants on both sides, as earlier
    versions did, is off by roughly 1 °C at -10 °C.

    Frost point is only meaningful below 0 °C; when the dew point is at or
    above freezing the dew point is returned. Below freezing the frost point
    is always slightly warmer than the dew point.
    """
    rh_clamped = max(1.0, min(100.0, humidity))
    gamma_w = (17.625 * temp_c) / (243.04 + temp_c) + math.log(rh_clamped / 100.0)
    dew_c = (243.04 * gamma_w) / (17.625 - gamma_w)
    if dew_c >= 0.0:
        return round(dew_c, 2)
    # ln(e / 6.1115 hPa) with e = 6.1094 * exp(gamma_w)
    gamma_i = gamma_w + math.log(6.1094 / 6.1115)
    a, b = 22.587, 273.86
    return round((b * gamma_i) / (a - gamma_i), 2)


def calculate_wet_bulb(temp_c: float, humidity: float) -> float:
    """Wet-bulb temperature approximation (Stull 2011).

    Formula: Tw = T * atan(0.151977 * (RH + 8.313659)^0.5)
             + atan(T + RH) - atan(RH - 1.676331)
             + 0.00391838 * RH^1.5 * atan(0.023101 * RH)
             - 4.686035

    Source: Stull, R. (2011). "Wet-Bulb Temperature from Relative
    Humidity and Air Temperature." J. Appl. Meteor. Climatol., 50,
    2267-2269.

    Valid range: RH 5%-99%, T -20 C to +50 C.
    Mean absolute error < 0.3 C at standard sea-level pressure in Stull's valid range.
    """
    if humidity >= 100.0:
        return round(temp_c, 2)
    rh = max(5.0, min(99.0, humidity))
    tw = (
        temp_c * math.atan(0.151977 * (rh + 8.313659) ** 0.5)
        + math.atan(temp_c + rh)
        - math.atan(rh - 1.676331)
        + 0.00391838 * rh**1.5 * math.atan(0.023101 * rh)
        - 4.686035
    )
    return round(min(temp_c, tw), 2)


# ---------------------------------------------------------------------------
# Heat / cold / humidity comfort indices
# ---------------------------------------------------------------------------


def calculate_heat_index(tc: float, rh: float) -> float | None:
    """NWS Heat Index (Rothfusz regression).

    Returns apparent temperature in °C, or None when outside valid range.
    Valid range: T >= 27 °C and RH >= 40 %.
    Reference: NWS Technical Attachment SR 90-23 (Rothfusz 1990).
    """
    if tc < 27.0 or rh < 40.0:
        return None
    tf = tc * 9 / 5 + 32
    hi_f = (
        -42.379
        + 2.04901523 * tf
        + 10.14333127 * rh
        - 0.22475541 * tf * rh
        - 0.00683783 * tf**2
        - 0.05481717 * rh**2
        + 0.00122874 * tf**2 * rh
        + 0.00085282 * tf * rh**2
        - 0.00000199 * tf**2 * rh**2
    )
    return round((hi_f - 32) * 5 / 9, 1)


def calculate_wind_chill(tc: float, wind_ms: float) -> float | None:
    """WMO / NWS Wind Chill Index (2001 formula).

    Returns apparent temperature in °C, or None when outside valid range.
    Valid range: T <= 10 °C and wind speed > 1.34 m/s (4.8 km/h).
    Reference: Environment Canada / NWS Joint Wind Chill Index (2001).
    """
    if tc > 10.0 or wind_ms <= 1.34:
        return None
    wind_kmh = wind_ms * 3.6
    wc = 13.12 + 0.6215 * tc - 11.37 * wind_kmh**0.16 + 0.3965 * tc * wind_kmh**0.16
    return round(wc, 1)


def calculate_humidex(tc: float, dew_c: float) -> float | None:
    """Canadian Humidex (Environment Canada).

    Returns the humidex value (°C) or None when humidex <= ambient temperature
    (i.e., no perceived increase in discomfort).
    Reference: Masterson & Richardson 1979.
    """
    e = 6.1078 * math.exp(5417.7530 * (1.0 / 273.16 - 1.0 / (273.16 + dew_c)))
    humidex = tc + 0.5555 * (e - 10.0)
    return round(humidex, 1) if humidex > tc else None


def calculate_vpd(tc: float, rh: float) -> float:
    """Vapour Pressure Deficit (kPa).

    VPD = saturation vapour pressure minus actual vapour pressure.
    Used extensively in plant physiology, greenhouse control, and irrigation.
    Reference: Tetens formula (Allen et al. 1998, FAO-56).
    """
    es = 0.6108 * math.exp(17.27 * tc / (tc + 237.3))
    ea = es * rh / 100.0
    return round(max(0.0, es - ea), 3)


def calculate_absolute_humidity(tc: float, rh: float) -> float:
    """Absolute humidity (g/m³).

    Mass of water vapour per unit volume of moist air.
    Uses the Tetens approximation for saturation vapour pressure.
    """
    es_pa = 611.2 * math.exp(17.67 * tc / (tc + 243.5))
    ah = (es_pa * rh / 100.0) / (461.5 * (tc + 273.15)) * 1000.0
    return round(ah, 2)


def calculate_delta_t(tc: float, tw_c: float) -> float:
    """Delta-T index (dry-bulb minus wet-bulb temperature, °C).

    Used as a spray application suitability index in agriculture:
    Delta-T < 2 °C  -> unsuitable (rapid evaporation, drift risk)
    Delta-T 2-8 °C  -> ideal spray window
    Delta-T > 8 °C  -> unsuitable (rapid evaporation, poor coverage)
    Reference: Australian Pesticides and Veterinary Medicines Authority.
    """
    return round(tc - tw_c, 1)


# ---------------------------------------------------------------------------
# Davis THW / THSW indices
# ---------------------------------------------------------------------------


# Wind increment (°F) added to the heat index, by air temperature (°F) and wind speed (mph).
# Wind cools below skin temperature (about 93 °F) and warms above it.
_DAVIS_WIND_TEMPS_F = tuple(range(50, 131, 5))
_DAVIS_WIND_MPH = tuple(range(0, 41, 5))
_DAVIS_WIND_INCREMENT_F = (
    (0, -2, -4, -5, -6, -7, -8, -9, -9),  # 50 °F
    (0, -1, -3, -5, -6, -7, -8, -9, -9),
    (0, -1, -3, -5, -6, -7, -8, -9, -9),  # 60 °F
    (0, 0, -3, -5, -6, -7, -8, -9, -9),
    (0, 0, -2, -4, -5, -6, -7, -8, -9),  # 70 °F
    (0, 0, -2, -3, -4, -5, -6, -7, -7),
    (0, 0, -1, -2, -3, -5, -5, -6, -6),  # 80 °F
    (0, 0, -1, -2, -3, -3, -4, -4, -4),
    (0, 0, 0, -1, -2, -2, -2, -2, -2),  # 90 °F
    (0, 0, 0, 0, 0, 0, 1, 1, 1),
    (0, 0, 0, 0, 1, 2, 3, 3, 3),  # 100 °F
    (0, 0, 0, 1, 2, 3, 4, 5, 5),
    (0, 0, 0, 2, 3, 4, 5, 5, 6),  # 110 °F
    (0, 0, 0, 1, 2, 3, 4, 6, 6),
    (0, 0, 0, 1, 1, 2, 3, 4, 4),  # 120 °F
    (0, 0, 0, 0, 0, 1, 1, 1, 1),
    (0, 0, 0, 0, 0, 0, 0, 0, 0),  # 130 °F
)


def _davis_humidity_base_f(tf: float, rh: float) -> float:
    """Humidity term of the THW/THSW indices (°F), defined at every temperature.

    Davis reads this from its own extension of Steadman's 1979 table. The two published
    NWS heat index formulas (the simple one, and Rothfusz with its adjustments) approximate
    it to about 2 °F RMS for 57-125 °F air while it reads up to 125 °F, and read lower beyond.
    The NWS switches between them near 80 °F, which can jump by 6 °F in saturated air, so
    this blends them from 75 to 80 °F. As in Davis's method, the result never falls below
    57.2 °F or, when it is colder than that, below the air temperature.
    """
    simple = (0.5 * (tf + 61.0 + (tf - 68.0) * 1.2 + rh * 0.094) + tf) / 2.0
    weight = max(0.0, min(1.0, (tf - 75.0) / 5.0))
    hi = simple
    if weight > 0.0:
        full = (
            -42.379
            + 2.04901523 * tf
            + 10.14333127 * rh
            - 0.22475541 * tf * rh
            - 0.00683783 * tf**2
            - 0.05481717 * rh**2
            + 0.00122874 * tf**2 * rh
            + 0.00085282 * tf * rh**2
            - 0.00000199 * tf**2 * rh**2
        )
        if rh < 13.0 and tf <= 112.0:
            full -= ((13.0 - rh) / 4.0) * math.sqrt(max(0.0, 17.0 - abs(tf - 95.0)) / 17.0)
        elif rh > 85.0 and tf <= 87.0:
            full += ((rh - 85.0) / 10.0) * ((87.0 - tf) / 5.0)
        hi = (1.0 - weight) * simple + weight * full
    return max(hi, min(tf, 57.2))


def _davis_wind_term_f(tf: float, wind_mph: float) -> float:
    """Wind term of the THW/THSW indices (°F): negative cools, positive warms."""
    if wind_mph <= 0.0 or tf >= _DAVIS_WIND_TEMPS_F[-1]:
        return 0.0
    if tf < _DAVIS_WIND_TEMPS_F[0]:
        # Cold air: the NWS wind chill depression. The formula exceeds the air temperature
        # in light wind, where there is no chill.
        v16 = wind_mph**0.16
        return min(0.0, 35.74 + 0.6215 * tf - 35.75 * v16 + 0.4275 * tf * v16 - tf)
    row = (tf - _DAVIS_WIND_TEMPS_F[0]) / 5.0
    col = min(wind_mph, float(_DAVIS_WIND_MPH[-1])) / 5.0
    r = min(int(row), len(_DAVIS_WIND_TEMPS_F) - 2)
    k = min(int(col), len(_DAVIS_WIND_MPH) - 2)
    fr, fk = row - r, col - k
    low, high = _DAVIS_WIND_INCREMENT_F[r], _DAVIS_WIND_INCREMENT_F[r + 1]
    return (1.0 - fr) * (low[k] + fk * (low[k + 1] - low[k])) + fr * (high[k] + fk * (high[k + 1] - high[k]))


def _davis_thw_f(tc: float, rh: float, wind_ms: float) -> float:
    tf = tc * 9.0 / 5.0 + 32.0
    return _davis_humidity_base_f(tf, rh) + _davis_wind_term_f(tf, wind_ms * 2.23694)


def calculate_thw_index(tc: float, rh: float, wind_ms: float) -> float:
    """Davis THW (Temperature-Humidity-Wind) Index, °C: the apparent temperature in the shade.

    A humidity term (heat index) plus a wind increment. Below 50 °F the increment is the
    wind chill depression, above it comes from Steadman's wind table as used by Davis: wind
    cools in mild weather and warms once the air is hotter than skin. Table wind speeds are
    capped at 40 mph. Defined at every temperature.
    References: Davis Instruments, Vantage Pro Technical Reference (2001) and
    Application Note 28; Steadman (1979), The Assessment of Sultriness, Parts I and II.
    """
    return round((_davis_thw_f(tc, rh, wind_ms) - 32.0) * 5.0 / 9.0, 1)


def davis_cloud_fraction(
    solar_rad_wm2: float, sun_elev_deg: float, elevation_m: float = 0.0, day_of_year: int | None = None
) -> float | None:
    """Cloud cover fraction (0-1) from measured against clear-sky radiation.

    Returns None below 10° sun elevation, where the ratio is unreliable and Davis reuses
    the last daytime value. Clear-sky radiation is FAO-56 eq. 37 with the Earth-Sun
    distance factor of eq. 23; the cloud relation inverts Kasten & Czeplak (1980),
    G/G0 = 1 - 0.75 c^3.4.
    """
    if sun_elev_deg < 10.0:
        return None
    distance = 1.0 if day_of_year is None else 1.0 + 0.033 * math.cos(2.0 * math.pi * day_of_year / 365.0)
    clear = (0.75 + 2e-5 * elevation_m) * 1367.0 * distance * math.sin(math.radians(sun_elev_deg))
    ratio = max(0.0, min(1.0, solar_rad_wm2 / clear))
    return min(1.0, (1.333 * (1.0 - ratio)) ** 0.294)


def _davis_extra_radiation(
    tc: float, rh: float, solar_rad_wm2: float, sun_elev_deg: float, cloud: float, lat_deg: float, elevation_m: float
) -> float:
    """Net extra radiation absorbed by a person (W/m²), limited to Davis's -20 to +130."""
    q = max(0.0, solar_rad_wm2)
    c2 = max(0.0, min(1.0, cloud)) ** 2
    zenith = max(0.0, min(90.0, 90.0 - sun_elev_deg))

    # Radiation on a surface facing the sun; a mostly cloudy sky is treated as diffuse.
    q_normal = q
    if cloud <= 0.6:
        q_normal *= 5e-6 * zenith**3 - 0.0002 * zenith**2 + 0.0029 * zenith + 1.0

    if zenith < 2.0:
        body_area = 0.110
    elif zenith > 70.0:
        body_area = 0.325
    else:
        body_area = 0.386 - 0.0032 * (90.0 - zenith)

    direct = 0.56 * body_area * 0.9 * (1.0 - c2) * q_normal
    diffuse = 0.224 * 0.1 * (1.0 - c2) * q_normal
    ground = 0.028 * q
    vapour_kpa = rh * 0.01 * 0.6112 * math.exp(17.62 * tc / (tc + 243.12))
    sky_loss = (
        150.0
        * (1.0 - c2 * (0.50 - 0.0043 * abs(lat_deg)))
        * (1.0 - 0.62 * math.exp(-0.108 * elevation_m / 1000.0) - 0.16 * math.sqrt(max(0.0, vapour_kpa)))
    )
    return max(-20.0, min(130.0, direct + diffuse + ground - sky_loss))


def calculate_thsw_index(
    tc: float,
    rh: float,
    wind_ms: float,
    solar_rad_wm2: float,
    sun_elev_deg: float,
    cloud_fraction: float = 0.0,
    lat_deg: float = 0.0,
    elevation_m: float = 0.0,
) -> float:
    """Davis THSW (Temperature-Humidity-Sun-Wind) Index, °C: the apparent temperature in the sun.

    THW plus a sun term from direct, diffuse and ground-reflected radiation minus the
    heat lost to the sky, which weakens as wind rises. The loss can make THSW slightly
    lower than THW at night and under heavy overcast. Same references as ``calculate_thw_index``.
    """
    extra = _davis_extra_radiation(tc, rh, solar_rad_wm2, sun_elev_deg, cloud_fraction, lat_deg, elevation_m)
    wind_mph = wind_ms * 2.23694
    sun_f = 0.101 * extra if wind_mph < 7.0 else 1.10 * extra / (8.0 + 0.45 * wind_mph)
    return round((_davis_thw_f(tc, rh, wind_ms) + sun_f - 32.0) * 5.0 / 9.0, 1)


# ---------------------------------------------------------------------------
# Solar / cloud indices
# ---------------------------------------------------------------------------


def calculate_clearness_index(solar_rad_wm2: float, sun_elev_deg: float) -> float | None:
    """Clearness index Kt = observed solar / theoretical clear-sky solar radiation.

    Returns a dimensionless ratio in [0, 1] (values near 1 -> clear sky,
    values near 0 -> overcast).  Returns None when sun elevation < 5° to
    avoid noise near the horizon.
    Reference: Duffie & Beckman (2006), Solar Engineering of Thermal Processes.
    """
    if sun_elev_deg < 5.0:
        return None
    sun_elev_rad = math.radians(sun_elev_deg)
    rs_max = 1361.0 * math.sin(sun_elev_rad) * 0.75  # clear-sky fraction ~0.75
    if rs_max <= 0:
        return None
    return round(min(1.0, solar_rad_wm2 / rs_max), 3)


def solar_elevation_deg(lat_deg: float, lon_deg: float, when_utc: Any) -> float:
    """Sun elevation above the horizon in degrees (no refraction), pure local math.

    Low-precision NOAA solar position (declination and equation of time from
    the fractional year); good to well under a degree, which is plenty for
    "is the sun up" questions. ``when_utc`` is a timezone-aware datetime.
    """
    utc = when_utc.astimezone(UTC) if when_utc.tzinfo is not None else when_utc.replace(tzinfo=UTC)
    doy = utc.timetuple().tm_yday
    hour = utc.hour + utc.minute / 60.0 + utc.second / 3600.0
    g = 2.0 * math.pi / 365.0 * (doy - 1 + (hour - 12.0) / 24.0)
    eqtime = 229.18 * (
        0.000075
        + 0.001868 * math.cos(g)
        - 0.032077 * math.sin(g)
        - 0.014615 * math.cos(2 * g)
        - 0.040849 * math.sin(2 * g)
    )
    decl = (
        0.006918
        - 0.399912 * math.cos(g)
        + 0.070257 * math.sin(g)
        - 0.006758 * math.cos(2 * g)
        + 0.000907 * math.sin(2 * g)
        - 0.002697 * math.cos(3 * g)
        + 0.00148 * math.sin(3 * g)
    )
    true_solar_min = (hour * 60.0 + eqtime + 4.0 * lon_deg) % 1440.0
    hour_angle = math.radians(true_solar_min / 4.0 - 180.0)
    lat = math.radians(lat_deg)
    cos_zenith = math.sin(lat) * math.sin(decl) + math.cos(lat) * math.cos(decl) * math.cos(hour_angle)
    return 90.0 - math.degrees(math.acos(max(-1.0, min(1.0, cos_zenith))))


def night_fraction_ahead(
    lat_deg: float, lon_deg: float, now_utc: Any, hours: float = 12.0, step_min: int = 30
) -> float:
    """Fraction of the next ``hours`` with the sun below the horizon (0.0 - 1.0)."""
    n = max(1, int(hours * 60 / step_min))
    dark = 0
    for k in range(n):
        t = now_utc + timedelta(minutes=(k + 0.5) * step_min)
        if solar_elevation_deg(lat_deg, lon_deg, t) < -0.833:
            dark += 1
    return dark / n


def clearness_to_cloud_cover(kt: float) -> int:
    """Convert clearness index to approximate cloud cover percentage (0-100).

    Linear inversion: cloud_cover = (1 - Kt) * 100, clamped to [0, 100].
    """
    return max(0, min(100, round((1.0 - kt) * 100)))


# ---------------------------------------------------------------------------
# Sea-level pressure
# ---------------------------------------------------------------------------


def calculate_sea_level_pressure(
    station_pressure_hpa: float,
    elevation_m: float,
    temp_c: float,
    mean_temp_c: float | None = None,
) -> float:
    """Reduce station pressure to mean sea level (MSLP).

    Method: Temperature-corrected hypsometric reduction (WMO No. 8, S3.1.3).
    Formula: MSLP = P_stn * exp(elevation / (T_K * 29.263))

    Accuracy: +/-0.3 hPa below 500 m, +/-1 hPa at 2000 m.

    WMO recommends the 12-hour mean temperature for the reduction, because
    using the instantaneous temperature injects a spurious diurnal wave into
    MSLP (and therefore into the pressure trend and Zambretti forecast that
    consume it). Pass ``mean_temp_c`` with the 12h mean when available; the
    function falls back to ``temp_c`` when it is not.
    """
    t_reduction = mean_temp_c if mean_temp_c is not None else temp_c
    temp_k = t_reduction + 273.15
    if temp_k < 1.0:
        temp_k = 1.0  # guard against division by zero
    exponent = elevation_m / (temp_k * 29.263)
    return round(station_pressure_hpa * math.exp(exponent), 1)


# ---------------------------------------------------------------------------
# Apparent / feels-like temperature
# ---------------------------------------------------------------------------


def calculate_apparent_temperature(temp_c: float, humidity: float, wind_speed_ms: float) -> float:
    """Australian Bureau of Meteorology Apparent Temperature.

    Formula: AT = Ta + 0.33*e - 0.70*ws - 4.0
    where e = vapour pressure (hPa), ws = wind speed (m/s).

    Source: Steadman 1994 / BOM operational formula.
    Valid for any temperature range (unlike NWS wind chill/heat index
    which have validity bounds).
    """
    vp = (humidity / 100.0) * 6.105 * math.exp((17.27 * temp_c) / (237.7 + temp_c))
    at = temp_c + (0.33 * vp) - (0.70 * wind_speed_ms) - 4.0
    return round(at, 1)


def feels_like_comfort_level(feels_like_c: float) -> str:
    """Comfort category from apparent temperature."""
    if feels_like_c < -10:
        return "Dangerous Cold"
    if feels_like_c < 0:
        return "Freezing"
    if feels_like_c < 10:
        return "Very Cold"
    if feels_like_c < 15:
        return "Cold"
    if feels_like_c < 20:
        return "Cool"
    if feels_like_c < 25:
        return "Comfortable"
    if feels_like_c < 30:
        return "Warm"
    if feels_like_c < 35:
        return "Hot"
    if feels_like_c < 40:
        return "Very Hot"
    return "Dangerous Heat"


# ---------------------------------------------------------------------------
# Beaufort scale
# ---------------------------------------------------------------------------


def wind_speed_to_beaufort(wind_speed_ms: float) -> int:
    """Convert wind speed (m/s) to Beaufort number (WMO No. 8)."""
    boundaries = [0.3, 1.6, 3.4, 5.5, 8.0, 10.8, 13.9, 17.2, 20.8, 24.5, 28.5, 32.7]
    for i, b in enumerate(boundaries):
        if wind_speed_ms < b:
            return i
    return 12


BEAUFORT_KEYS: tuple[str, ...] = (
    "calm",
    "light_air",
    "light_breeze",
    "gentle_breeze",
    "moderate_breeze",
    "fresh_breeze",
    "strong_breeze",
    "near_gale",
    "gale",
    "strong_gale",
    "storm",
    "violent_storm",
    "hurricane",
)


def beaufort_key(beaufort: int) -> str:
    """WMO Beaufort scale enum key for localized Home Assistant sensors."""
    return BEAUFORT_KEYS[max(0, min(int(beaufort), 12))]


def beaufort_description(beaufort: int) -> str:
    """WMO Beaufort scale description."""
    descriptions = [
        "Calm",
        "Light Air",
        "Light Breeze",
        "Gentle Breeze",
        "Moderate Breeze",
        "Fresh Breeze",
        "Strong Breeze",
        "Near Gale",
        "Gale",
        "Strong Gale",
        "Storm",
        "Violent Storm",
        "Hurricane",
    ]
    return descriptions[max(0, min(int(beaufort), 12))]


# ---------------------------------------------------------------------------
# Wind direction
# ---------------------------------------------------------------------------


def direction_to_cardinal_16(degrees: float) -> str:
    """Convert degrees to 16-point compass direction."""
    dirs = ["N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE", "S", "SSW", "SW", "WSW", "W", "WNW", "NW", "NNW"]
    return dirs[int((degrees + 11.25) / 22.5) % 16]


def direction_to_quadrant(degrees: float) -> str:
    """Convert degrees to 4-point quadrant (N/E/S/W)."""
    d = degrees % 360
    if d >= 315 or d < 45:
        return "N"
    if d < 135:
        return "E"
    if d < 225:
        return "S"
    return "W"


def smooth_wind_direction(current_deg: float, previous_deg: float, alpha: float = 0.3) -> float:
    """Circular exponential smoothing for wind direction."""
    diff = current_deg - previous_deg
    if diff > 180:
        diff -= 360
    elif diff < -180:
        diff += 360
    result = previous_deg + alpha * diff
    if result < 0:
        result += 360
    elif result >= 360:
        result -= 360
    return round(result, 1)


# ---------------------------------------------------------------------------
# Pressure trend
# ---------------------------------------------------------------------------


def least_squares_pressure_trend(pressure_readings: list, interval_minutes: int = 15) -> float:
    """Least-squares linear trend over pressure history, extrapolated to 3h."""
    n = len(pressure_readings)
    if n < 2:
        return 0.0
    sum_x = n * (n - 1) / 2
    sum_x2 = n * (n - 1) * (2 * n - 1) / 6
    sum_y = sum(pressure_readings)
    sum_xy = sum(i * pressure_readings[i] for i in range(n))
    denom = (n * sum_x2) - (sum_x * sum_x)
    if denom == 0:
        return 0.0
    slope = ((n * sum_xy) - (sum_x * sum_y)) / denom
    intervals_per_3h = 180 / interval_minutes
    return round(slope * intervals_per_3h, 2)


def pressure_trend_display(trend_3h: float) -> str:
    """Classify the fitted three-hour pressure change using station display thresholds."""
    if trend_3h >= 1.6:
        return "rising_rapidly"
    if trend_3h >= 0.8:
        return "rising"
    if trend_3h > -0.8:
        return "steady"
    if trend_3h > -1.6:
        return "falling"
    return "falling_rapidly"


def pressure_trend_arrow(trend_3h: float) -> str:
    """Arrow symbol for pressure tendency."""
    if trend_3h >= 1.6:
        return "\u2191\u2191"
    if trend_3h >= 0.8:
        return "\u2191"
    if trend_3h > -0.8:
        return "\u2192"
    if trend_3h > -1.6:
        return "\u2193"
    return "\u2193\u2193"


# ---------------------------------------------------------------------------
# Zambretti Forecaster (real Negretti & Zambra lookup table)
# ---------------------------------------------------------------------------

# Implied rain-likelihood (%) per Z-number (1-26, index 0-25).
# Derived from the qualitative text descriptions - used to compare the
# Zambretti local-sensor outlook against the Open-Meteo precip_prob.
ZAMBRETTI_RAIN_PCT: list[int] = [
    5,  # Z=1  Settled fine
    10,  # Z=2  Fine weather
    15,  # Z=3  Becoming fine
    20,  # Z=4  Fine, becoming less settled
    30,  # Z=5  Fine, possible showers
    15,  # Z=6  Fairly fine, improving
    35,  # Z=7  Fairly fine, possible showers early
    40,  # Z=8  Fairly fine, showery later
    35,  # Z=9  Showery early, improving
    40,  # Z=10 Changeable, mending
    35,  # Z=11 Fairly fine, possible showers
    45,  # Z=12 Rather unsettled clearing later
    50,  # Z=13 Unsettled, probably improving
    55,  # Z=14 Showery, bright intervals
    60,  # Z=15 Showery, becoming rather unsettled
    60,  # Z=16 Changeable, some rain
    65,  # Z=17 Unsettled, short fine intervals
    65,  # Z=18 Unsettled, rain later
    70,  # Z=19 Unsettled, some rain
    75,  # Z=20 Mostly very unsettled
    75,  # Z=21 Occasional rain, worsening
    80,  # Z=22 Rain at times, very unsettled
    85,  # Z=23 Rain at frequent intervals
    90,  # Z=24 Rain, very unsettled
    85,  # Z=25 Stormy, may improve
    95,  # Z=26 Stormy, much rain
]

# The 26 Zambretti forecast texts (Z-number 1-26, indices 0-25).
# Original Negretti & Zambra patent, public domain.
ZAMBRETTI_TEXTS = [
    "settled_fine",  # Z=1
    "fine_weather",  # Z=2
    "becoming_fine",  # Z=3
    "fine_becoming_less_settled",  # Z=4
    "fine_possible_showers",  # Z=5
    "fairly_fine_improving",  # Z=6
    "fairly_fine_possible_showers_early",  # Z=7
    "fairly_fine_showery_later",  # Z=8
    "showery_early_improving",  # Z=9
    "changeable_mending",  # Z=10
    "fairly_fine_possible_showers",  # Z=11
    "rather_unsettled_clearing_later",  # Z=12
    "unsettled_probably_improving",  # Z=13
    "showery_bright_intervals",  # Z=14
    "showery_becoming_rather_unsettled",  # Z=15
    "changeable_some_rain",  # Z=16
    "unsettled_short_fine_intervals",  # Z=17
    "unsettled_rain_later",  # Z=18
    "unsettled_some_rain",  # Z=19
    "mostly_very_unsettled",  # Z=20
    "occasional_rain_worsening",  # Z=21
    "rain_at_times_very_unsettled",  # Z=22
    "rain_at_frequent_intervals",  # Z=23
    "rain_very_unsettled",  # Z=24
    "stormy_may_improve",  # Z=25
    "stormy_much_rain",  # Z=26
]


def zambretti_forecast(
    mslp: float,
    pressure_trend_3h: float,
    wind_quadrant: str,
    humidity: float,
    month: int,
    hemisphere: str = "northern",
    climate: str = "mediterranean",
    wind_speed_ms: float | None = None,
    rain_24h_mm: float | None = None,
) -> tuple[str, int]:
    """Zambretti barometric forecaster using the real N&Z lookup method.

    The algorithm maps MSLP to a Z-number (1-26), then applies corrections
    for pressure trend, wind direction, and season.

    v0.3.0 fixes:
      - Recalibrated MSLP→Z scale to match the original Zambretti dial bands.
        Previously a linear 950-1050 hPa map flattened the "fair" zone too
        aggressively, so 1015 hPa MSLP returned Z=10 ("Changeable") instead
        of the expected Z=6-8 ("Fairly fine"). The new piecewise map matches
        the dial's published bands.
      - Wind direction influence is suppressed when wind_speed_ms < 1.0,
        because at very low wind speeds the direction is meteorological
        noise rather than a prevailing-wind signal.
      - Sanity guard: if pressure is high (>1015 hPa) AND humidity is
        moderate (<60%) AND there has been no rain in 24h, do not return
        a "showery/rainy/unsettled" output. The base scale was reading
        these conditions correctly as Z=8-12, but the texts in that range
        still mention rain ("Showery early, improving") when the input
        is clearly stable fair weather. We clamp Z to a fair-weather text
        when these guard conditions hold.

    Returns: (forecast_text, z_number)

    Source: Negretti & Zambra (1915), as documented in:
      - "Weather Forecasting Using a Barometer" by R.N. Denham
      - Various open-source implementations (pywws, Cumulus)

    Accuracy: ~65-75% for 6-12h forecasts in maritime/Mediterranean
    climates. Less reliable in continental interiors and tropics.
    """
    # ----------------------------------------------------------------
    # Base Z-number: piecewise map from MSLP (matches Zambretti dial bands)
    # ----------------------------------------------------------------
    p = max(950.0, min(1060.0, mslp))
    if p >= 1050.0:
        z_base = 1.0 + (1060.0 - p) / 10.0 * 2.0
    elif p >= 1030.0:
        z_base = 3.0 + (1050.0 - p) / 20.0 * 4.0
    elif p >= 1015.0:
        z_base = 7.0 + (1030.0 - p) / 15.0 * 4.0
    elif p >= 1000.0:
        z_base = 11.0 + (1015.0 - p) / 15.0 * 6.0
    elif p >= 985.0:
        z_base = 17.0 + (1000.0 - p) / 15.0 * 5.0
    else:
        z_base = 22.0 + (985.0 - p) / 35.0 * 4.0

    # Seasonal adjustment
    is_winter = (month <= 3 or month >= 10) if hemisphere == "northern" else (4 <= month <= 9)
    season_adj = 1.0 if is_winter else -1.0

    # Pressure trend adjustment
    if pressure_trend_3h > 1.6:
        trend_adj = -4.0
    elif pressure_trend_3h > 0.8:
        trend_adj = -2.0
    elif pressure_trend_3h > 0.1:
        trend_adj = -1.0
    elif pressure_trend_3h < -1.6:
        trend_adj = 4.0
    elif pressure_trend_3h < -0.8:
        trend_adj = 2.0
    elif pressure_trend_3h < -0.1:
        trend_adj = 1.0
    else:
        trend_adj = 0.0

    # Wind direction adjustment (climate-region-aware, suppressed at low wind)
    wind_patterns = {
        "atlantic_europe": {"good": ["E", "N"], "bad": ["W", "S"]},
        "mediterranean": {"good": ["N", "E"], "bad": ["S", "W"]},
        "continental_europe": {"good": ["E", "N"], "bad": ["W", "S"]},
        "scandinavia": {"good": ["E", "N"], "bad": ["S", "W"]},
        "north_america_east": {"good": ["N", "W"], "bad": ["S", "E"]},
        "north_america_west": {"good": ["E", "N"], "bad": ["W", "S"]},
        "south_america_east": {"good": ["S", "W"], "bad": ["N", "E"]},
        "australia": {"good": ["S", "E"], "bad": ["N", "W"]},
        "custom": {"good": ["N", "E"], "bad": ["S", "W"]},
    }
    pattern = wind_patterns.get(climate, wind_patterns["mediterranean"])
    if wind_speed_ms is not None and wind_speed_ms < 1.0:
        wind_adj = 0.0
    elif wind_quadrant in pattern["good"]:
        wind_adj = -1.0
    elif wind_quadrant in pattern["bad"]:
        wind_adj = 1.0
    else:
        wind_adj = 0.0

    # Humidity adjustment
    if humidity > 85:
        hum_adj = 1.0
    elif humidity < 40:
        hum_adj = -0.5
    else:
        hum_adj = 0.0

    # Combine
    z_final = z_base + trend_adj + wind_adj + season_adj + hum_adj
    z_number = max(1, min(26, round(z_final)))

    # Sanity guard: clamp away from rain narratives when inputs are stable fair.
    if (
        mslp > 1015.0
        and humidity < 60.0
        and (rain_24h_mm is None or rain_24h_mm < 0.2)
        and pressure_trend_3h > -1.0
        and 8 <= z_number <= 14
    ):
        z_number = 6

    forecast_text = ZAMBRETTI_TEXTS[z_number - 1]
    return forecast_text, z_number


# ---------------------------------------------------------------------------
# Rain probability (climate-region-aware)
# ---------------------------------------------------------------------------

# Regional pressure thresholds for rain likelihood
_RAIN_PRESSURE_PROFILES = {
    "atlantic_europe": {"low": 1005, "med": 1012, "high": 1020},
    "mediterranean": {"low": 1008, "med": 1015, "high": 1022},
    "continental_europe": {"low": 1005, "med": 1013, "high": 1020},
    "scandinavia": {"low": 1000, "med": 1010, "high": 1018},
    "north_america_east": {"low": 1005, "med": 1013, "high": 1020},
    "north_america_west": {"low": 1008, "med": 1015, "high": 1022},
    "south_america_east": {"low": 1005, "med": 1013, "high": 1020},
    "australia": {"low": 1005, "med": 1013, "high": 1020},
    "custom": {"low": 1005, "med": 1013, "high": 1020},
}

_RAIN_WIND_BIAS = {
    "atlantic_europe": {"wet": ["W", "S"], "dry": ["E", "N"]},
    "mediterranean": {"wet": ["S", "W"], "dry": ["N", "E"]},
    "continental_europe": {"wet": ["W", "S"], "dry": ["E", "N"]},
    "scandinavia": {"wet": ["S", "W"], "dry": ["N", "E"]},
    "north_america_east": {"wet": ["S", "E"], "dry": ["N", "W"]},
    "north_america_west": {"wet": ["W", "S"], "dry": ["E", "N"]},
    "south_america_east": {"wet": ["N", "E"], "dry": ["S", "W"]},
    "australia": {"wet": ["N", "W"], "dry": ["S", "E"]},
    "custom": {"wet": ["S", "W"], "dry": ["N", "E"]},
}


def calculate_rain_probability(
    mslp: float,
    pressure_trend: float,
    humidity: float,
    wind_quadrant: str,
    climate_region: str = "mediterranean",
) -> int:
    """Heuristic rain probability estimate from local sensor data.

    Uses climate-region-specific pressure thresholds and wind direction
    biases. This is NOT a calibrated probability; treat as an index
    (0-100) indicating relative likelihood of precipitation.

    Disclaimer: Accuracy depends on sensor quality, local topography,
    and climate patterns. Not suitable as a sole forecast source.
    """
    profile = _RAIN_PRESSURE_PROFILES.get(climate_region, _RAIN_PRESSURE_PROFILES["custom"])
    wind_bias = _RAIN_WIND_BIAS.get(climate_region, _RAIN_WIND_BIAS["custom"])

    prob = 0

    # Pressure contribution
    if mslp < profile["low"]:
        prob += 35
    elif mslp < profile["med"]:
        prob += 20
    elif mslp < profile["high"]:
        prob += 10

    # Pressure trend contribution
    if pressure_trend < -3:
        prob += 40
    elif pressure_trend < -1.6:
        prob += 25
    elif pressure_trend < -0.8:
        prob += 15
    elif pressure_trend > 1.6:
        prob -= 15

    # Humidity contribution
    if humidity > 85:
        prob += 25
    elif humidity > 75:
        prob += 15
    elif humidity > 65:
        prob += 5
    elif humidity < 50:
        prob -= 10

    # Wind direction (region-specific)
    if wind_quadrant in wind_bias["wet"]:
        prob += 10
    elif wind_quadrant in wind_bias["dry"]:
        prob -= 10

    return max(0, min(100, prob))


def combine_rain_probability(
    local_prob: float,
    api_prob,
    current_hour: int,
    learned_local_w: float | None = None,
    learned_api_w: float | None = None,
) -> int:
    """Blend local sensor-based probability with API forecast probability.

    When Brier-score-derived learned weights are available (≥10 verified
    outcomes in the rolling 90-day window), those weights are used in place
    of the fixed hour-of-day heuristic.  The learned weights are adaptive:
    whichever source has made better-calibrated predictions recently gets a
    higher weight.

    Fallback (no learned data yet):
    - Hours 6-18 (daytime, convective): local weight 0.5
    - Hours 0-6, 18-24 (stable, frontal): local weight 0.3
    This reflects that local sensors catch convective buildup well
    but frontal systems are better captured by NWP models.
    """
    if api_prob is None:
        return round(local_prob)

    # Use Brier-derived adaptive weights when available; fall back to
    # fixed hour-of-day heuristic otherwise.
    if learned_local_w is not None and learned_api_w is not None:
        local_weight = learned_local_w
    else:
        local_weight = 0.5 if 6 <= current_hour <= 18 else 0.3

    return round(local_prob * local_weight + float(api_prob) * (1.0 - local_weight))


def format_rain_display(rain_rate_mmph: float) -> str:
    """Return a snake_case intensity key for state translation."""
    if rain_rate_mmph > 10:
        return "heavy"
    if rain_rate_mmph > 2:
        return "moderate"
    if rain_rate_mmph > 0.5:
        return "light"
    if rain_rate_mmph > 0:
        return "drizzle"
    return "dry"


# ---------------------------------------------------------------------------
# Kalman filter for rain rate smoothing
# ---------------------------------------------------------------------------


class KalmanFilter:
    """Simple 1D Kalman filter for rain rate de-noising."""

    def __init__(self, process_noise=0.01, measurement_noise=0.5, initial_estimate=0.0, initial_error_variance=0.5):
        self.process_noise = process_noise
        self.measurement_noise = measurement_noise
        self.estimate = initial_estimate
        self.error_variance = initial_error_variance

    def update(self, measurement: float) -> float:
        predicted_error_var = self.error_variance + self.process_noise
        kalman_gain = predicted_error_var / (predicted_error_var + self.measurement_noise)
        self.estimate = self.estimate + kalman_gain * (measurement - self.estimate)
        self.error_variance = (1 - kalman_gain) * predicted_error_var
        return max(0.0, round(self.estimate, 1))

    def filter_quality(self) -> str:
        if self.error_variance < 0.1:
            return "excellent"
        if self.error_variance < 0.3:
            return "good"
        if self.error_variance < 0.6:
            return "fair"
        return "uncertain"


# ---------------------------------------------------------------------------
# Current condition classifier
# ---------------------------------------------------------------------------


def determine_current_condition(
    temp_c,
    humidity,
    wind_speed_ms,
    wind_gust_ms,
    rain_rate_mmph,
    dew_point_c,
    illuminance_lx,
    uv_index,
    zambretti,
    pressure_trend,
    is_day,
    pm10=0.0,
    is_wet=False,
    current_hour=None,
    rained_recently=False,
    illuminance_known=True,
    solar_condition: str | None = None,
) -> str:
    """Classify current weather using station readings and solar event timing.

    Priority order: severe > precipitation > temperature extremes >
    visibility > wind > astronomical > cloud cover.

    Limitation: Uses raw illuminance as cloud proxy without solar-angle
    normalization. Cloud cover estimates are approximate -- accuracy
    improves with higher sun elevation angles.

    ``current_hour`` is the local hour (0-23) in the Home Assistant timezone,
    used only to distinguish a misty morning from generic fog. Callers should
    pass ``dt_util.now().hour``; when omitted it falls back to the host clock.

    ``rained_recently`` must be True for "clearing-after-rain": humid, bright
    weather alone is not evidence that rain just ended. ``illuminance_known``
    is False when no light reading exists (callers then substitute a default
    lux value), so brightness cannot support that label either.

    ``solar_condition`` is "sunrise" or "sunset" during the daylight window
    for that event, and None at other times.
    """
    # Zambretti is a 6-12 h barometric outlook ("stormy" just means low and
    # falling pressure), not an observation, so it never decides a severe
    # state on its own; measured wind and rain do.
    stormy_outlook = "stormy" in str(zambretti)

    # Severe weather (highest priority)
    if wind_gust_ms > 32:
        return "hurricane"
    if wind_gust_ms > 25 and pressure_trend < -3:
        return "severe-storm"
    if stormy_outlook and rain_rate_mmph > 10:
        return "thunderstorm"
    if rain_rate_mmph > 5 and wind_gust_ms > 15:
        return "severe-storm"

    # Frozen precipitation
    if temp_c < 0 and (rain_rate_mmph > 0 or is_wet):
        if wind_speed_ms > 8 and rain_rate_mmph > 2:
            return "snow-accumulation"
        return "snowy"
    if 0 <= temp_c < 2 and (rain_rate_mmph > 0 or is_wet) and humidity > 85:
        return "sleet"

    # Liquid precipitation
    if rain_rate_mmph > 10:
        return "heavy-rain"
    if rain_rate_mmph > 2 or (is_wet and rain_rate_mmph > 0.5):
        return "rainy"
    if rain_rate_mmph > 0 or is_wet:
        return "drizzle"

    # Temperature extremes & ice
    if temp_c < -5 and wind_speed_ms > 10:
        return "icy-conditions"

    # Visibility
    if humidity > 95 and dew_point_c is not None and temp_c - dew_point_c < 1 and wind_speed_ms < 1.5:
        now_h = current_hour if current_hour is not None else datetime.now().hour
        return "misty-morning" if (solar_condition == "sunrise" or 5 <= now_h < 9) else "fog"

    # Air quality
    if pm10 > 150 and illuminance_lx < 50000:
        return "sandstorm"
    if pm10 > 80:
        return "african-dust"

    # Wind
    if wind_gust_ms > 17.2:
        return "windy" if is_day else "windy-night"

    # Temperature extremes
    if temp_c >= 38:
        return "hot"
    if temp_c < -10 and not is_day:
        return "cold"

    # Astronomical
    if solar_condition is not None:
        return solar_condition

    # Post-rain: only after rain actually fell recently, with a real light reading
    if (
        rained_recently
        and illuminance_known
        and not is_wet
        and rain_rate_mmph == 0
        and humidity > 80
        and illuminance_lx > 30000
    ):
        return "clearing-after-rain"

    # Night
    if not is_day:
        return "clear-night" if humidity < 50 and illuminance_lx < 100 else "overcast-night"

    # Cloud cover from illuminance (approximate, no solar-angle correction).
    # Thresholds tuned to match human perception rather than radiometric truth:
    # at low-to-moderate sun angles, partly-cloudy skies often register only
    # 5-15 kLx, so an aggressive "cloudy" band makes the sensor disagree with
    # what you see outside. These bounds favour partly-cloudy over cloudy.
    if illuminance_lx < 1500:
        return "overcast"
    if illuminance_lx < 6000:
        return "cloudy"
    if illuminance_lx < 35000:
        return "partly-cloudy"
    return "sunny"


CONDITION_DESCRIPTIONS = {
    "hurricane": "Hurricane conditions - seek shelter",
    "severe-storm": "Severe storm - dangerous winds",
    "thunderstorm": "Thunderstorm in progress",
    "pre-storm": "Storm approaching",
    "heavy-rain": "Heavy rainfall",
    "rainy": "Rain",
    "drizzle": "Light drizzle",
    "sleet": "Sleet/freezing rain",
    "snow-accumulation": "Heavy snowfall",
    "snowy": "Snow",
    "icy-conditions": "Icy conditions - use caution",
    "misty-morning": "Misty morning",
    "fog": "Foggy",
    "sandstorm": "Sandstorm",
    "african-dust": "Saharan dust event",
    "windy": "Windy",
    "windy-night": "Windy night",
    "smoke": "Smoky conditions",
    "hazy-sun": "Hazy sunshine",
    "hot": "Extreme heat",
    "cold": "Cold",
    "clearing-after-rain": "Clearing after rain",
    "clear-night": "Clear night",
    "overcast-night": "Overcast night",
    "sunrise": "Sunrise",
    "sunset": "Sunset",
    "golden-hour": "Golden hour",
    "overcast": "Overcast",
    "cloudy": "Cloudy",
    "partly-cloudy": "Partly cloudy",
    "sunny": "Sunny",
}

CONDITION_ICONS = {
    "hurricane": "mdi:weather-hurricane",
    "severe-storm": "mdi:weather-lightning",
    "thunderstorm": "mdi:weather-lightning-rainy",
    "pre-storm": "mdi:weather-cloudy-alert",
    "heavy-rain": "mdi:weather-pouring",
    "rainy": "mdi:weather-rainy",
    "drizzle": "mdi:weather-drizzle",
    "sleet": "mdi:weather-snowy-rainy",
    "snow-accumulation": "mdi:weather-snowy-heavy",
    "snowy": "mdi:weather-snowy",
    "icy-conditions": "mdi:snowflake-alert",
    "misty-morning": "mdi:weather-fog",
    "fog": "mdi:weather-fog",
    "sandstorm": "mdi:weather-dust",
    "african-dust": "mdi:weather-dust",
    "windy": "mdi:weather-windy",
    "windy-night": "mdi:weather-windy",
    "hot": "mdi:thermometer-high",
    "cold": "mdi:thermometer-low",
    "clearing-after-rain": "mdi:weather-partly-rainy",
    "clear-night": "mdi:weather-night",
    "overcast-night": "mdi:weather-night-partly-cloudy",
    "sunrise": "mdi:weather-sunset-up",
    "sunset": "mdi:weather-sunset-down",
    "golden-hour": "mdi:weather-sunset",
    "overcast": "mdi:weather-cloudy",
    "cloudy": "mdi:weather-cloudy",
    "partly-cloudy": "mdi:weather-partly-cloudy",
    "sunny": "mdi:weather-sunny",
}

CONDITION_COLORS = {
    "hurricane": "#DC2626",
    "severe-storm": "#991B1B",
    "thunderstorm": "#F87171",
    "pre-storm": "#FB923C",
    "heavy-rain": "#3B82F6",
    "rainy": "#60A5FA",
    "drizzle": "#93C5FD",
    "sleet": "#A5B4FC",
    "snow-accumulation": "#E0E7FF",
    "snowy": "#F1F5F9",
    "icy-conditions": "#BFDBFE",
    "misty-morning": "#D1D5DB",
    "fog": "#9CA3AF",
    "windy": "#A7F3D0",
    "hot": "#F97316",
    "cold": "#7DD3FC",
    "clearing-after-rain": "#86EFAC",
    "clear-night": "#FEF3C7",
    "overcast-night": "#374151",
    "sunrise": "#FDBA74",
    "sunset": "#FB923C",
    "golden-hour": "#FCD34D",
    "overcast": "#94A3B8",
    "cloudy": "#CBD5E1",
    "partly-cloudy": "#E2E8F0",
    "sunny": "#FBBF24",
}


def get_condition_severity(condition: str) -> str:
    """Return severity level for a weather condition."""
    if condition in ("hurricane", "severe-storm"):
        return "critical"
    if condition in ("thunderstorm", "heavy-rain", "icy-conditions"):
        return "warning"
    if condition in ("pre-storm", "sleet", "snow-accumulation", "hot"):
        return "advisory"
    return "normal"


# How long a new condition must hold before the reported one changes.
CONDITION_DWELL_S = 300.0


class ConditionHold:
    """Keep the reported condition until a different one holds for a while.

    The classifier works on instantaneous readings, so values sitting on a
    threshold (humidity near 95 %, a lux band edge, a gust near a limit) made
    the condition flip every few seconds. A new condition is reported only
    once it has been the classifier's answer on every update for
    ``dwell_s`` seconds. Critical conditions and replacements for expired
    conditions are reported at once.
    """

    def __init__(self, dwell_s: float = CONDITION_DWELL_S) -> None:
        self.dwell_s = dwell_s
        self.current: str | None = None
        self._pending: str | None = None
        self._pending_since: float = 0.0

    def update(self, candidate: str, now_s: float, *, current_expired: bool = False) -> str:
        """Feed the classifier's answer at time ``now_s`` (seconds); return the condition to report."""
        if (
            self.current is None
            or current_expired
            or candidate == self.current
            or get_condition_severity(candidate) == "critical"
        ):
            self.current = candidate
            self._pending = None
            return candidate
        if candidate != self._pending:
            self._pending = candidate
            self._pending_since = now_s
        elif now_s - self._pending_since >= self.dwell_s:
            self.current = candidate
            self._pending = None
        return self.current


# ---------------------------------------------------------------------------
# Humidity / UV helpers
# ---------------------------------------------------------------------------


def humidity_level(humidity: float) -> str:
    if humidity > 80:
        return "very_humid"
    if humidity > 70:
        return "humid"
    if humidity > 60:
        return "slightly_humid"
    if humidity > 40:
        return "comfortable"
    if humidity > 30:
        return "slightly_dry"
    if humidity > 20:
        return "dry"
    return "very_dry"


def uv_level(uv_index: float) -> str:
    """WMO UV index categories. UV=0 is none (no UV present, e.g. nighttime)."""
    if uv_index <= 0:
        return "none"
    if uv_index >= 11:
        return "extreme"
    if uv_index >= 8:
        return "very_high"
    if uv_index >= 6:
        return "high"
    if uv_index >= 3:
        return "moderate"
    return "low"


def uv_recommendation(uv_index: float) -> str:
    if uv_index <= 0:
        return "No protection needed"
    if uv_index >= 8:
        return "Avoid sun exposure"
    if uv_index >= 6:
        return "Seek shade, wear sunscreen"
    if uv_index >= 3:
        return "Sunscreen recommended"
    return "No protection needed"


def uv_burn_time_minutes(uv_index: float, skin_type: int = 2) -> int:
    if uv_index <= 0:
        return 200
    sensitivity = {1: 67, 2: 100, 3: 133, 4: 167, 5: 200, 6: 240}
    factor = sensitivity.get(skin_type, 100)
    return min(round(factor / (uv_index * 3)), 200)


# ---------------------------------------------------------------------------
# Activity scores
# ---------------------------------------------------------------------------


def compute_fwi(
    ffmc_prev: float,
    dmc_prev: float,
    dc_prev: float,
    temp_c: float,
    rh_pct: float,
    wind_kmh: float,
    rain_24h_mm: float,
    month: int,
    hemisphere: str = "northern",
) -> dict:
    """Canadian Forest Fire Weather Index (FWI) system - Van Wagner 1987.

    Computes all seven FWI components from yesterday's moisture codes and
    today's noon weather observations.

    Standard initial values (start-of-season): FFMC=85, DMC=6, DC=15.

    Reference:
      Van Wagner, C.E. (1987). Development and structure of the Canadian
      Forest Fire Weather Index System. Forestry Technical Report 35.
      Canadian Forestry Service, Ottawa.

    Args:
        ffmc_prev: Previous day's FFMC (Fine Fuel Moisture Code).
        dmc_prev:  Previous day's DMC (Duff Moisture Code).
        dc_prev:   Previous day's DC (Drought Code).
        temp_c:    Noon temperature (°C).
        rh_pct:    Noon relative humidity (%).
        wind_kmh:  Noon wind speed (km/h).
        rain_24h_mm: 24-hour cumulative rainfall (mm).
        month:     Calendar month (1=January … 12=December).
        hemisphere: "northern" or "southern". The DMC/DC day-length tables are
            defined for the Northern Hemisphere; for "southern" the month index
            is shifted by six months so seasonal drying matches the local
            season (e.g. a January in the Southern Hemisphere uses July's
            day-length factors).

    Returns:
        dict with keys: ffmc, dmc, dc, isi, bui, fwi, dsr  (all float, rounded to 1 d.p.)
    """
    T = float(temp_c)
    H = max(0.0, min(100.0, float(rh_pct)))
    W = max(0.0, float(wind_kmh))
    ro = max(0.0, float(rain_24h_mm))
    F0 = float(ffmc_prev)
    P0 = float(dmc_prev)
    D0 = float(dc_prev)
    month_i = max(1, min(12, int(month)))
    # Day-length tables (Le, Lf below) are Northern-Hemisphere. In the Southern
    # Hemisphere the seasons are offset by six months, so index them with a
    # shifted month. day_len_idx is 0-based into the 12-element tables.
    day_len_idx = (month_i - 1 + 6) % 12 if str(hemisphere).lower() == "southern" else month_i - 1

    # -----------------------------------------------------------------------
    # FFMC - Fine Fuel Moisture Code
    # -----------------------------------------------------------------------
    mo = 147.2 * (101.0 - F0) / (59.5 + F0)

    if ro > 0.5:
        rf = ro - 0.5
        if mo <= 150.0:
            mr = mo + 42.5 * rf * math.exp(-100.0 / (251.0 - mo)) * (1.0 - math.exp(-6.93 / rf))
        else:
            mr = (
                mo
                + 42.5 * rf * math.exp(-100.0 / (251.0 - mo)) * (1.0 - math.exp(-6.93 / rf))
                + 0.0015 * (mo - 150.0) ** 2 * rf**0.5
            )
        mo = min(mr, 250.0)

    Ed = 0.942 * H**0.679 + 11.0 * math.exp((H - 100.0) / 10.0) + 0.18 * (21.1 - T) * (1.0 - math.exp(-0.115 * H))
    Ew = 0.618 * H**0.753 + 10.0 * math.exp((H - 100.0) / 10.0) + 0.18 * (21.1 - T) * (1.0 - math.exp(-0.115 * H))

    if mo > Ed:
        kd = (
            (0.424 * (1.0 - (H / 100.0) ** 1.7) + 0.0694 * W**0.5 * (1.0 - (H / 100.0) ** 8))
            * 0.581
            * math.exp(0.0365 * T)
        )
        m = Ed + (mo - Ed) * 10.0 ** (-kd)
    elif mo < Ew:
        kw = (
            (0.424 * (1.0 - ((100.0 - H) / 100.0) ** 1.7) + 0.0694 * W**0.5 * (1.0 - ((100.0 - H) / 100.0) ** 8))
            * 0.581
            * math.exp(0.0365 * T)
        )
        m = Ew - (Ew - mo) * 10.0 ** (-kw)
    else:
        m = mo

    ffmc = 59.5 * (250.0 - m) / (147.2 + m)
    ffmc = max(0.0, min(101.0, ffmc))

    # -----------------------------------------------------------------------
    # DMC - Duff Moisture Code
    # -----------------------------------------------------------------------
    # Day-length adjustment factors by month (Northern Hemisphere)
    Le = [6.5, 7.5, 9.0, 12.8, 13.9, 13.9, 12.4, 10.9, 9.4, 8.0, 7.0, 6.0]

    if ro > 1.5:
        re = 0.92 * ro - 1.27
        mo_dmc = 20.0 + math.exp(5.6348 - P0 / 43.43)
        if P0 <= 33.0:
            b = 100.0 / (0.5 + 0.3 * P0)
        elif P0 <= 65.0:
            b = 14.0 - 1.3 * math.log(P0)
        else:
            b = 6.2 * math.log(P0) - 17.2
        mr_dmc = mo_dmc + 1000.0 * re / (48.77 + b * re)
        pr = 244.72 - 43.43 * math.log(mr_dmc - 20.0)
        P0 = max(pr, 0.0)

    if T > -1.1:
        K = 1.894 * (T + 1.1) * (100.0 - H) * Le[day_len_idx] * 1e-6
        dmc = P0 + 100.0 * K
    else:
        dmc = P0
    dmc = max(0.0, dmc)

    # -----------------------------------------------------------------------
    # DC - Drought Code
    # -----------------------------------------------------------------------
    # Day-length drying factors by month (Northern Hemisphere)
    Lf = [-1.6, -1.6, -1.6, 0.9, 3.8, 5.8, 6.4, 5.0, 2.4, 0.4, -1.6, -1.6]

    if ro > 2.8:
        rd = 0.83 * ro - 1.27
        Qo = 800.0 * math.exp(-D0 / 400.0)
        Qr = Qo + 3.937 * rd
        Dr = 400.0 * math.log(800.0 / Qr)
        D0 = max(Dr, 0.0)

    V = max(0.0, 0.36 * (T + 2.8) + Lf[day_len_idx]) if T > -2.8 else max(0.0, Lf[day_len_idx])
    dc = D0 + 0.5 * V
    dc = max(0.0, dc)

    return {
        "ffmc": round(ffmc, 1),
        "dmc": round(dmc, 1),
        "dc": round(dc, 1),
        **fwi_indices(ffmc, dmc, dc, W),
    }


def fwi_indices(ffmc: float, dmc: float, dc: float, wind_kmh: float) -> dict:
    """ISI, BUI, FWI and DSR from the three moisture codes (Van Wagner 1987).

    Pure function of the codes and wind: it never advances the moisture
    codes, so it can be re-evaluated through the day with the current wind
    without applying extra drying.
    """
    W = max(0.0, float(wind_kmh))

    # ISI - Initial Spread Index
    fm = 147.2 * (101.0 - ffmc) / (59.5 + ffmc)
    ff = 91.9 * math.exp(-0.1386 * fm) * (1.0 + fm**5.31 / 49300000.0)
    isi = 0.208 * ff * math.exp(0.05039 * W)

    # BUI - Buildup Index
    if dmc <= 0.4 * dc:
        bui = 0.8 * dmc * dc / (dmc + 0.4 * dc) if (dmc + 0.4 * dc) > 0 else 0.0
    else:
        bui = dmc - (1.0 - 0.8 * dc / (dmc + 0.4 * dc)) * (0.92 + (0.0114 * dmc) ** 1.7)
    bui = max(0.0, bui)

    # FWI - Fire Weather Index
    fD = 0.626 * bui**0.809 + 2.0 if bui <= 80.0 else 1000.0 / (25.0 + 108.64 * math.exp(-0.023 * bui))
    B = 0.1 * isi * fD
    fwi = math.exp(2.72 * (0.434 * math.log(B)) ** 0.647) if B > 1.0 else B

    # DSR - Daily Severity Rating
    dsr = 0.0272 * fwi**1.77

    return {
        "isi": round(isi, 1),
        "bui": round(bui, 1),
        "fwi": round(fwi, 1),
        "dsr": round(dsr, 2),
    }


def fire_risk_score(temp_c: float, humidity: float, wind_speed_ms: float, rain_24h_mm: float) -> float:
    """Simplified fire risk heuristic (0-50 scale).

    IMPORTANT: This is a simplified heuristic inspired by the structure
    of the Canadian FWI (Van Wagner 1987) but does NOT implement the
    full FWI system, which requires daily-accumulated moisture codes
    (FFMC, DMC, DC). Not suitable for operational fire weather decisions.
    Consult official fire services for fire danger ratings.

    Inputs: current temperature, humidity, wind speed, 24h rainfall.
    Higher values = higher fire risk.
    """
    wind_kmh = wind_speed_ms * 3.6
    ffmc_approx = 85 + (temp_c - 20) * 2 - (humidity - 50) / 2
    ffmc_approx = max(40, min(100, round(ffmc_approx)))
    isi_wind = 0.208 * wind_kmh if wind_kmh < 40 else (12 - (60 / wind_kmh))
    isi = 0.208 * isi_wind * ((ffmc_approx - 40) / 20)
    rain_factor = max(rain_24h_mm + 1, 1)
    drought_factor = 1 + (7 / rain_factor)
    return max(0, min(50, round(isi * drought_factor, 1)))


def fire_danger_level(score: float) -> str:
    if score < 5:
        return "Low"
    if score < 12:
        return "Moderate"
    if score < 24:
        return "High"
    if score < 38:
        return "Very High"
    return "Extreme"


# ---------------------------------------------------------------------------
# Stargazing
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# Moon phase
# ---------------------------------------------------------------------------


def _julian_day_gregorian(year: int, month: int, day: int) -> float:
    """Julian Day for a Gregorian calendar date at 0h UT."""
    y, m = year, month
    if m <= 2:
        y -= 1
        m += 12
    a = y // 100
    b = 2 - a + (a // 4)
    return int(365.25 * (y + 4716)) + int(30.6001 * (m + 1)) + day + b - 1524.5


def calculate_moon_phase(year: int, month: int, day: int) -> str:
    """Return moon phase label for a given date (UTC). Lightweight approximation."""
    jd = _julian_day_gregorian(year, month, day)
    age = (jd - 2451550.1) % 29.53058867

    if age < 1.85:
        return "new_moon"
    if age < 5.53:
        return "waxing_crescent"
    if age < 9.22:
        return "first_quarter"
    if age < 12.91:
        return "waxing_gibbous"
    if age < 16.61:
        return "full_moon"
    if age < 20.30:
        return "waning_gibbous"
    if age < 23.99:
        return "last_quarter"
    if age < 27.68:
        return "waning_crescent"
    return "new_moon"


# =============================================================================
# DEGREE DAYS  (v0.5.0)
# =============================================================================


# =============================================================================
# EXTRATERRESTRIAL RADIATION & ET₀  (v0.6.0 Hargreaves-Samani)
# =============================================================================


def extraterrestrial_radiation_mj(lat_deg: float, day_of_year: int) -> float:
    """Return extraterrestrial radiation Ra in MJ m⁻² day⁻¹.

    Uses FAO-56 equations 21-24.
    """
    phi = math.radians(lat_deg)
    dr = 1 + 0.033 * math.cos(2 * math.pi * day_of_year / 365)
    delta = 0.409 * math.sin(2 * math.pi * day_of_year / 365 - 1.39)
    ws = math.acos(max(-1.0, min(1.0, -math.tan(phi) * math.tan(delta))))
    Gsc = 0.0820  # solar constant MJ m⁻² min⁻¹
    Ra = (
        (24 * 60 / math.pi)
        * Gsc
        * dr
        * (ws * math.sin(phi) * math.sin(delta) + math.cos(phi) * math.cos(delta) * math.sin(ws))
    )
    return max(0.0, Ra)


def et0_hargreaves(
    t_max_c: float,
    t_min_c: float,
    t_mean_c: float,
    lat_deg: float,
    day_of_year: int,
) -> float:
    """Calculate reference evapotranspiration ET₀ (mm/day) using Hargreaves-Samani.

    Hargreaves & Samani 1985, validated against Penman-Monteith in FAO-56.
    Accuracy: ±15-20% vs full P-M when solar radiation is unavailable.

    Args:
        t_max_c: Daily max temperature °C
        t_min_c: Daily min temperature °C
        t_mean_c: Daily mean temperature °C (or use (max+min)/2)
        lat_deg: Latitude in decimal degrees
        day_of_year: Day of year (1-365)
    Returns:
        ET₀ in mm/day, or 0.0 if inputs are invalid.
    """
    try:
        if None in (t_max_c, t_min_c, t_mean_c):
            return 0.0
        t_range = max(0.0, t_max_c - t_min_c)
        Ra = extraterrestrial_radiation_mj(lat_deg, day_of_year)
        # Hargreaves-Samani: ET₀ = 0.0023 × Ra × (T_mean + 17.8) × √ΔT
        # Convert Ra from MJ to mm/day equivalent: Ra_mm = Ra / 2.45
        Ra_mm = Ra / 2.45
        et0 = 0.0023 * Ra_mm * (t_mean_c + 17.8) * (t_range**0.5)
        return max(0.0, round(et0, 2))
    except Exception:
        return 0.0


def et0_hourly_estimate(et0_daily_mm: float, solar_hour: float) -> float:
    """Distribute daily ET₀ over daylight with a sine curve peaking at solar noon.

    ``solar_hour`` is local solar time (0-24). The curve spans 06:00-18:00
    solar time and is normalised so the hourly values sum to the daily total.
    Returns mm for the hour starting at ``solar_hour``.
    """
    if et0_daily_mm <= 0:
        return 0.0
    h = float(solar_hour) % 24.0
    start = max(h, 6.0)
    end = min(h + 1.0, 18.0)
    if end <= start:
        return 0.0
    # Integrate the normalized daylight curve over the actual hour.
    phase = math.pi / 12.0
    weight = (math.cos(phase * (start - 6.0)) - math.cos(phase * (end - 6.0))) / 2.0
    return round(et0_daily_mm * weight, 3)


# =============================================================================
# METAR PARSING  (v0.5.0)
# =============================================================================


# ===========================================================================
# v0.7.0 - Air Quality helpers
# ===========================================================================

# US EPA AQI breakpoints: (C_low, C_high, AQI_low, AQI_high)
# PM2.5 breakpoints per the EPA's 2024 revision (89 FR 16202, effective
# May 2024): "Good" tightened to 0-9.0 µg/m³ and the upper bands rescaled.
_PM25_BREAKPOINTS = [
    (0.0, 9.0, 0, 50),
    (9.1, 35.4, 51, 100),
    (35.5, 55.4, 101, 150),
    (55.5, 125.4, 151, 200),
    (125.5, 225.4, 201, 300),
    (225.5, 325.4, 301, 500),
]

_PM10_BREAKPOINTS = [
    (0, 54, 0, 50),
    (55, 154, 51, 100),
    (155, 254, 101, 150),
    (255, 354, 151, 200),
    (355, 424, 201, 300),
    (425, 604, 301, 500),
]


def _aqi_from_breakpoints(c: float, breakpoints: list) -> int | None:
    """Linear interpolation of US EPA AQI from a concentration value."""
    for c_lo, c_hi, aqi_lo, aqi_hi in breakpoints:
        if c_lo <= c <= c_hi:
            return round(((aqi_hi - aqi_lo) / (c_hi - c_lo)) * (c - c_lo) + aqi_lo)
    return 500 if c > breakpoints[-1][1] else None


def calculate_us_aqi(pm2_5: float | None, pm10: float | None) -> int | None:
    """US EPA AQI - highest of PM2.5 and PM10 sub-indices.

    Returns None when both inputs are None. Concentrations are truncated as
    the EPA specifies (PM2.5 to 0.1 µg/m³, PM10 to 1 µg/m³) so values never
    fall into the gaps between breakpoint bands.
    Reference: EPA AQI Technical Assistance Document (2024 PM2.5 revision).
    """
    sub = []
    if pm2_5 is not None:
        v = _aqi_from_breakpoints(math.floor(float(pm2_5) * 10) / 10, _PM25_BREAKPOINTS)
        if v is not None:
            sub.append(v)
    if pm10 is not None:
        v = _aqi_from_breakpoints(float(math.floor(float(pm10))), _PM10_BREAKPOINTS)
        if v is not None:
            sub.append(v)
    return max(sub) if sub else None


def aqi_level(aqi: int) -> str:
    """US EPA AQI category label (i18n key)."""
    if aqi <= 50:
        return "good"
    if aqi <= 100:
        return "moderate"
    if aqi <= 150:
        return "unhealthy_sensitive"
    if aqi <= 200:
        return "unhealthy"
    if aqi <= 300:
        return "very_unhealthy"
    return "hazardous"


def aqi_color(aqi: int) -> str:
    """US EPA AQI colour hex."""
    if aqi <= 50:
        return "#00E400"
    if aqi <= 100:
        return "#FFFF00"
    if aqi <= 150:
        return "#FF7E00"
    if aqi <= 200:
        return "#FF0000"
    if aqi <= 300:
        return "#8F3F97"
    return "#7E0023"


# EEA's revised hourly concentration thresholds (ETC HE Report 2024/17).
# Open-Meteo maps these thresholds to index values 0, 20, 40, 60, 80 and 100.
_EAQI_PM25_BREAKPOINTS = (0, 5, 15, 50, 90, 140)
_EAQI_PM10_BREAKPOINTS = (0, 15, 45, 120, 195, 270)
_EAQI_NO2_BREAKPOINTS = (0, 10, 25, 60, 100, 150)
_EAQI_OZONE_BREAKPOINTS = (0, 60, 100, 120, 160, 180)
_EAQI_SO2_BREAKPOINTS = (0, 20, 40, 125, 190, 275)

_EUROPEAN_CLIMATE_REGIONS = frozenset(("atlantic_europe", "continental_europe", "mediterranean", "scandinavia"))


def is_european_location(lat: float | None, lon: float | None, climate_region: str | None = None) -> bool:
    """Return True when coordinates (or climate region fallback) fall in Europe."""
    if lat is not None and lon is not None:
        try:
            lat_f = float(lat)
            lon_f = float(lon)
        except (TypeError, ValueError):
            pass
        else:
            return 34.0 <= lat_f <= 72.0 and -25.0 <= lon_f <= 45.0
    return climate_region in _EUROPEAN_CLIMATE_REGIONS


def resolve_aqi_scale(
    configured: str | None,
    lat: float | None,
    lon: float | None,
    climate_region: str | None = None,
) -> str:
    """Resolve effective AQI scale ('european' or 'us') from configuration and location."""
    choice = (configured or "auto").strip().lower()
    if choice in ("european", "us"):
        return choice
    return "european" if is_european_location(lat, lon, climate_region) else "us"


def _eaqi_subindex(value: float, breakpoints: tuple[int, ...]) -> int:
    # Use the last band's slope to extrapolate above 100, as Open-Meteo does.
    upper = min(bisect_right(breakpoints, value), len(breakpoints) - 1)
    low, high = breakpoints[upper - 1], breakpoints[upper]
    return math.floor(20 * (upper - 1 + (value - low) / (high - low)) + 0.5)


def calculate_european_aqi(
    pm2_5: float | None,
    pm10: float | None,
    no2: float | None = None,
    ozone: float | None = None,
    so2: float | None = None,
) -> int | None:
    """European AQI (0-100+) from the highest available pollutant sub-index.

    Uses EEA hourly concentration bands for PM2.5, PM10, NO₂, O₃ and SO₂,
    mapped linearly to Open-Meteo's continuous ``european_aqi`` scale.
    """
    sub: list[int] = []
    for raw, bps in (
        (pm2_5, _EAQI_PM25_BREAKPOINTS),
        (pm10, _EAQI_PM10_BREAKPOINTS),
        (no2, _EAQI_NO2_BREAKPOINTS),
        (ozone, _EAQI_OZONE_BREAKPOINTS),
        (so2, _EAQI_SO2_BREAKPOINTS),
    ):
        if raw is not None and math.isfinite(raw) and raw >= 0:
            sub.append(_eaqi_subindex(raw, bps))
    return max(sub) if sub else None


def european_aqi_level(eaqi: int) -> str:
    """European EAQI category label (i18n key)."""
    if eaqi <= 20:
        return "good"
    if eaqi <= 40:
        return "fair"
    if eaqi <= 60:
        return "moderate"
    if eaqi <= 80:
        return "poor"
    if eaqi <= 100:
        return "very_poor"
    return "extremely_poor"


def european_aqi_color(eaqi: int) -> str:
    """European EAQI colour hex (EEA palette)."""
    if eaqi <= 20:
        return "#50F0E6"
    if eaqi <= 40:
        return "#50CCAA"
    if eaqi <= 60:
        return "#F0E641"
    if eaqi <= 80:
        return "#FF5050"
    if eaqi <= 100:
        return "#960032"
    return "#7D2181"


def pollen_level(index: int | None) -> str:
    """Tomorrow.io pollen index (0-5) to level label."""
    if index is None:
        return "unknown"
    labels = ["none", "very_low", "low", "medium", "high", "very_high"]
    return labels[min(int(index), 5)]


def pollen_overall(grass: int | None, tree: int | None, weed: int | None) -> str:
    """Highest single pollen level across all types."""
    vals = [v for v in (grass, tree, weed) if v is not None]
    if not vals:
        return "unknown"
    return pollen_level(max(vals))


# ===========================================================================
# v0.8.0 - Precise moon illumination
# ===========================================================================


def calculate_moon_illumination(year: int, month: int, day: int) -> float:
    """Moon disk illumination fraction (0.0-1.0).

    Uses Jean Meeus "Astronomical Algorithms" Chapter 48 (simplified).
    Accuracy: ~1% for illumination percentage.
    """
    jd = _julian_day_gregorian(year, month, day) + 0.5  # noon

    # Time in Julian centuries from J2000.0
    T = (jd - 2451545.0) / 36525.0

    # Sun's mean longitude (degrees)
    L0 = 280.46646 + 36000.76983 * T
    # Sun's mean anomaly (degrees)
    M_sun = math.radians(357.52911 + 35999.05029 * T - 0.0001537 * T * T)
    # Sun's equation of centre
    C_sun = (1.914602 - 0.004817 * T - 0.000014 * T * T) * math.sin(M_sun)
    C_sun += (0.019993 - 0.000101 * T) * math.sin(2 * M_sun)
    C_sun += 0.000289 * math.sin(3 * M_sun)
    # Sun's true longitude
    sun_lon = L0 + C_sun

    # Moon's mean longitude
    moon_L = 218.3165 + 481267.8813 * T
    # Moon's mean anomaly
    M_moon = math.radians(134.9634 + 477198.8676 * T)
    # Moon's argument of latitude
    F_moon = math.radians(93.2721 + 483202.0175 * T)

    # Moon's longitude (simplified)
    moon_lon = (
        moon_L
        + 6.2886 * math.sin(M_moon)
        + 1.2740 * math.sin(2 * math.radians(moon_L) - M_moon)
        + 0.6583 * math.sin(2 * math.radians(moon_L))
        + 0.2136 * math.sin(2 * M_moon)
        - 0.1851 * math.sin(M_sun)
        - 0.1143 * math.sin(2 * F_moon)
    )

    # Elongation angle between moon and sun
    elong = (moon_lon - sun_lon) % 360.0
    # Illumination fraction
    illumination = (1 - math.cos(math.radians(elong))) / 2
    return round(max(0.0, min(1.0, illumination)), 3)


def moon_phase_days(year: int, month: int, day: int) -> float:
    """Days since last new moon (synodic age 0-29.53)."""
    jd = _julian_day_gregorian(year, month, day) + 0.5
    # Reference new moon: 2000-01-06 18:14 UTC = JD 2451550.259
    synodic = 29.53058867
    age = (jd - 2451550.259) % synodic
    return round(age, 2)


def moon_next_phase_days(year: int, month: int, day: int, target_age: float) -> float:
    """Days until next occurrence of a moon phase (by synodic age target).

    target_age: 0 = new, 7.38 = first quarter, 14.77 = full, 22.15 = last quarter
    """
    current_age = moon_phase_days(year, month, day)
    synodic = 29.53058867
    diff = (target_age - current_age) % synodic
    return round(diff, 1)


def moon_phase_from_age(age_days: float) -> str:
    """Determine phase name from synodic age (0-29.53 days)."""
    synodic = 29.53058867
    pct = age_days / synodic
    if pct < 0.035 or pct >= 0.965:
        return "new_moon"
    if pct < 0.215:
        return "waxing_crescent"
    if pct < 0.285:
        return "first_quarter"
    if pct < 0.465:
        return "waxing_gibbous"
    if pct < 0.535:
        return "full_moon"
    if pct < 0.715:
        return "waning_gibbous"
    if pct < 0.785:
        return "last_quarter"
    return "waning_crescent"


MOON_PHASE_NAMES = {
    "new_moon": "New Moon",
    "waxing_crescent": "Waxing Crescent",
    "first_quarter": "First Quarter",
    "waxing_gibbous": "Waxing Gibbous",
    "full_moon": "Full Moon",
    "waning_gibbous": "Waning Gibbous",
    "last_quarter": "Last Quarter",
    "waning_crescent": "Waning Crescent",
}

MOON_PHASE_EMOJIS = {
    "new_moon": "🌑",
    "waxing_crescent": "🌒",
    "first_quarter": "🌓",
    "waxing_gibbous": "🌔",
    "full_moon": "🌕",
    "waning_gibbous": "🌖",
    "last_quarter": "🌗",
    "waning_crescent": "🌘",
}


def moon_display_string(phase_key: str, illumination_pct: float) -> str:
    """Human-readable moon display: emoji + name + illumination."""
    emoji = MOON_PHASE_EMOJIS.get(phase_key, "🌙")
    name = MOON_PHASE_NAMES.get(phase_key, phase_key.replace("_", " ").title())
    return f"{emoji} {name} ({illumination_pct:.0f}%)"


# ===========================================================================
# v0.9.0 - Penman-Monteith FAO-56 ET₀
# ===========================================================================


def et0_penman_monteith(
    temp_mean_c: float,
    temp_max_c: float,
    temp_min_c: float,
    humidity: float,
    wind_speed_ms: float,
    solar_radiation_wm2: float,
    elevation_m: float = 0.0,
    day_of_year: int = 180,
    latitude_deg: float = 0.0,
) -> float:
    """Reference evapotranspiration via FAO-56 Penman-Monteith method.

    Parameters
    ----------
    temp_mean_c : float
        Mean daily air temperature (°C).
    temp_max_c : float
        Daily maximum temperature (°C). Pass mean if only mean available.
    temp_min_c : float
        Daily minimum temperature (°C). Pass mean if only mean available.
    humidity : float
        Relative humidity (%).
    wind_speed_ms : float
        Wind speed at sensor height, converted to 2 m internally (m/s).
    solar_radiation_wm2 : float
        Incoming solar (shortwave) radiation (W/m²), daily mean.
    elevation_m : float
        Station elevation above sea-level (m).
    day_of_year : int
        Julian day of year (1-365), used for net longwave correction.
    latitude_deg : float
        Station latitude in decimal degrees, used for the extraterrestrial
        radiation term. Pass the real site latitude; defaults to 0 (equator)
        only when latitude is unknown.

    Returns
    -------
    float
        ET₀ in mm/day.  Accuracy: ~5-10% vs lysimeter measurements.

    References
    ----------
    Allen et al. 1998: "Crop Evapotranspiration - Guidelines for Computing
    Crop Water Requirements", FAO Irrigation and Drainage Paper 56.
    """
    if any(v is None for v in (temp_mean_c, humidity, wind_speed_ms, solar_radiation_wm2)):
        return 0.0

    T = float(temp_mean_c)
    T_max = float(temp_max_c)
    T_min = float(temp_min_c)
    RH = float(humidity)
    u_z = float(wind_speed_ms)
    Rs_wm2 = float(solar_radiation_wm2)
    z = float(elevation_m)
    doy = int(day_of_year)

    # Convert Rs from W/m² (mean daily) to MJ/m²/d
    Rs = Rs_wm2 * 86400 / 1e6

    # Psychrometric constant γ (kPa/°C)  FAO56 Eq 8
    P = 101.3 * ((293.0 - 0.0065 * z) / 293.0) ** 5.26
    gamma = 0.000665 * P

    # Slope of saturation vapor pressure curve Δ (kPa/°C)  FAO56 Eq 13
    delta = 4098 * (0.6108 * math.exp((17.27 * T) / (T + 237.3))) / ((T + 237.3) ** 2)

    # Saturation vapor pressure (kPa)  FAO56 Eq 11-12
    es_max = 0.6108 * math.exp((17.27 * T_max) / (T_max + 237.3))
    es_min = 0.6108 * math.exp((17.27 * T_min) / (T_min + 237.3))
    es = (es_max + es_min) / 2.0

    # Actual vapor pressure (kPa)  FAO56 Eq 17
    ea = es * (RH / 100.0)

    # Net shortwave radiation Rns  FAO56 Eq 38 (α=0.23 for reference grass)
    Rns = (1 - 0.23) * Rs

    # Extraterrestrial radiation Ra for net longwave estimate  FAO56 Eq 21.
    # Uses the station's true latitude; callers should pass latitude_deg. A
    # value of 0 degrees (the equator, and the default) keeps the function
    # usable when latitude is genuinely unknown.
    lat = max(-90.0, min(90.0, float(latitude_deg)))
    Ra = extraterrestrial_radiation_mj(lat, doy)

    # Clear-sky solar radiation Rso  FAO56 Eq 37
    Rso = (0.75 + 2e-5 * z) * Ra

    # Net longwave radiation Rnl  FAO56 Eq 39
    sigma = 4.903e-9  # Stefan-Boltzmann in MJ K⁻⁴ m⁻² d⁻¹
    T_max_K = T_max + 273.16
    T_min_K = T_min + 273.16
    Rs_Rso = min(Rs / Rso, 1.0) if Rso > 0 else 1.0
    Rnl = sigma * ((T_max_K**4 + T_min_K**4) / 2) * (0.34 - 0.14 * math.sqrt(max(ea, 0.001))) * (1.35 * Rs_Rso - 0.35)

    # Net radiation Rn  FAO56 Eq 40
    Rn = Rns - Rnl

    # Wind speed at 2 m height  FAO56 Eq 47 (assuming 10 m sensor)
    u2 = u_z * (4.87 / math.log(67.8 * 10 - 5.42))

    # FAO56 Eq 6 - Penman-Monteith
    numerator = 0.408 * delta * Rn + gamma * (900 / (T + 273)) * u2 * (es - ea)
    denominator = delta + gamma * (1 + 0.34 * u2)
    et0 = numerator / denominator if denominator > 0 else 0.0
    return round(max(0.0, et0), 3)


# =============================================================================
# v1.2.0 - New meteorological algorithms
# =============================================================================


def fog_probability(
    temp_c: float,
    dew_c: float,
    wind_ms: float,
    rain_rate_mmph: float,
    is_night: bool,
) -> tuple[float, str]:
    """Estimate fog formation probability (0-100 %) and risk level.

    Based on dew-point depression, wind speed, time of day, and rain.
    Returns (probability_pct, risk_label).
    """
    depression = temp_c - dew_c  # °C; approaches 0 as RH→100%

    # Base probability from dew-point depression
    if depression > 4.0:
        base = 0.0
    elif depression <= 0.0:
        base = 80.0
    else:
        base = 80.0 * (1.0 - depression / 4.0)

    # Wind penalty: fog disperses in wind above 2 m/s
    wind_penalty = max(0.0, (wind_ms - 2.0) * 15.0)

    # Night / dawn bonus (radiative cooling)
    night_bonus = 10.0 if is_night else 0.0

    # Rain penalty (precipitation clears fog droplets)
    rain_penalty = 40.0 if rain_rate_mmph > 0.2 else 0.0

    prob = max(0.0, min(100.0, base - wind_penalty + night_bonus - rain_penalty))

    if prob >= 75.0:
        label = "probable"
    elif prob >= 50.0:
        label = "likely"
    elif prob >= 20.0:
        label = "possible"
    else:
        label = "unlikely"

    return round(prob, 1), label


def thunderstorm_risk_index(
    temp_c: float,
    dew_c: float,
    pressure_trend_3h: float,
    wind_ms: float,
    wind_ms_1h_ago: float | None,
    lux_current: float | None,
    lux_1h_ago: float | None,
    is_day: bool,
) -> tuple[int, str, list[str]]:
    """Surface-proxy thunderstorm risk index (0-100) and level.

    Returns (index, level, contributing_factors_list).
    NOTE: This is a surface heuristic only, not a true stability index.
          It has no knowledge of upper-level lapse rates or wind shear.
    """
    score = 0.0
    factors: list[str] = []

    # 1. Temperature-dew point gap (smaller gap → more instability/moisture)
    td_gap = temp_c - dew_c
    if td_gap < 3.0 and temp_c > 18.0:
        score += 25.0
        factors.append("High surface moisture (T-Td < 3°C)")
    elif td_gap < 6.0 and temp_c > 20.0:
        score += 12.0
        factors.append("Moderate surface moisture")

    # 2. Surface temperature (convective potential requires heat)
    if temp_c > 30.0:
        score += 20.0
        factors.append("High surface temperature (>30°C)")
    elif temp_c > 25.0:
        score += 10.0
        factors.append("Warm surface temperature (>25°C)")

    # 3. Rapid pressure fall (synoptic forcing / cold front approach)
    if pressure_trend_3h < -1.6:
        score += 25.0
        factors.append("Rapid pressure fall (>1.6 hPa in 3 hours)")
    elif pressure_trend_3h < -0.8:
        score += 12.0
        factors.append("Pressure falling (>0.8 hPa in 3 hours)")

    # 4. Wind speed increase (surface convergence)
    if wind_ms_1h_ago is not None and wind_ms > wind_ms_1h_ago + 3.0:
        score += 15.0
        factors.append("Wind speed increasing rapidly")

    # 5. Sudden illuminance drop (anvil shadow / cumulonimbus approach)
    if is_day and lux_current is not None and lux_1h_ago is not None and lux_1h_ago > 5000:
        lux_drop_pct = (lux_1h_ago - lux_current) / lux_1h_ago * 100.0
        if lux_drop_pct > 60.0:
            score += 15.0
            factors.append(f"Illuminance drop {lux_drop_pct:.0f}% in 1h (possible anvil shadow)")

    index = max(0, min(100, round(score)))

    if index >= 70:
        level = "high"
    elif index >= 45:
        level = "elevated"
    elif index >= 25:
        level = "moderate"
    elif index >= 10:
        level = "low"
    else:
        level = "negligible"

    return index, level, factors


# ---------------------------------------------------------------------------
# Drift detection (C1) - simple linear regression slope
# ---------------------------------------------------------------------------


def linear_regression_slope(values: list[float], times_h: list[float]) -> tuple[float, float]:
    """Return (slope_per_hour, r_squared) via least-squares.

    Args:
        values: observed values (e.g. temperature readings)
        times_h: corresponding elapsed hours from first observation
    Returns:
        (slope, r_squared) - slope in units/hour
    """
    n = len(values)
    if n < 3:
        return 0.0, 0.0
    sx = sum(times_h)
    sy = sum(values)
    sxy = sum(x * y for x, y in zip(times_h, values, strict=False))
    sxx = sum(x * x for x in times_h)
    denom = n * sxx - sx * sx
    if abs(denom) < 1e-9:
        return 0.0, 0.0
    slope = (n * sxy - sx * sy) / denom
    intercept = (sy - slope * sx) / n
    # R² = 1 - SS_res / SS_tot
    y_mean = sy / n
    ss_tot = sum((y - y_mean) ** 2 for y in values)
    ss_res = sum((y - (slope * x + intercept)) ** 2 for x, y in zip(times_h, values, strict=False))
    r_sq = 1.0 - ss_res / ss_tot if ss_tot > 1e-9 else 0.0
    return round(slope, 6), round(max(0.0, r_sq), 4)


# ---------------------------------------------------------------------------
# Cross-sensor consistency checks (C2) - stateless
# ---------------------------------------------------------------------------


def cross_sensor_consistency_flags(
    uv: float | None,
    lux: float | None,
    wind_ms: float | None,
    gust_ms: float | None,
    temp_c: float | None,
    dew_c: float | None,
    pressure_history_stable: bool,
    rain_rate: float,
    rain_total_increasing: bool,
) -> list[dict]:
    """Return list of consistency violation dicts (empty list = all clear)."""
    flags = []

    # UV > 6 but illuminance < 20,000 lx (midday sun → expect high lux)
    if uv is not None and lux is not None and float(uv) > 6.0 and float(lux) < 20000:
        flags.append(
            {
                "check": "uv_lux_mismatch",
                "sensors": ["uv_index", "illuminance"],
                "detail": f"UV={uv:.1f} but lux={lux:.0f} (expected >20000 lx at UV>6)",
            }
        )

    # Wind gust below wind speed (physically impossible)
    if wind_ms is not None and gust_ms is not None and float(gust_ms) < float(wind_ms) * 0.9:
        flags.append(
            {
                "check": "gust_below_wind",
                "sensors": ["wind_speed", "wind_gust"],
                "detail": f"Gust {gust_ms:.1f} < wind {wind_ms:.1f} m/s",
            }
        )

    # Dew point > temperature (thermodynamically impossible)
    if temp_c is not None and dew_c is not None and float(dew_c) > float(temp_c) + 0.5:
        flags.append(
            {
                "check": "dewpoint_exceeds_temperature",
                "sensors": ["temperature", "dew_point"],
                "detail": f"Dew point {dew_c:.1f}°C > temperature {temp_c:.1f}°C",
            }
        )

    # Pressure stuck but wind is active (barometer malfunction)
    if pressure_history_stable:
        flags.append(
            {
                "check": "pressure_stuck",
                "sensors": ["pressure"],
                "detail": "Pressure unchanged (±0.1 hPa) for >8h with wind present",
            }
        )

    # Rain rate > 0 but total not incrementing
    if rain_rate > 0.1 and not rain_total_increasing:
        flags.append(
            {
                "check": "rain_rate_total_mismatch",
                "sensors": ["rain_rate", "rain_total"],
                "detail": "Rain rate non-zero but cumulative total not incrementing",
            }
        )

    return flags


# ===========================================================================
# v2.0 - Cloud base, freezing level, atmospheric density, specific humidity,
#         wind gust factor, WBGT
# ===========================================================================


def calculate_cloud_base_m(temp_c: float, dew_c: float) -> float:
    """Lifted Condensation Level (LCL) / estimated cloud base height (m AGL).

    Uses the Espy approximation: h ≈ 125 × (T − Td).
    Returns 0 when air is saturated (fog / ground-level stratus).
    Reference: Lawrence (2005), BAMS 86:225-229.
    """
    return round(max(0.0, 125.0 * (temp_c - dew_c)))


def calculate_freezing_level_m(temp_c: float, elevation_m: float = 0.0) -> float:
    """Freezing level altitude estimate (m above sea level).

    Uses ISA lapse rate of 6.5°C per 1000 m.
    Returns station elevation when temp ≤ 0°C (freeze already at surface).
    """
    if temp_c <= 0.0:
        return round(elevation_m)
    return round(elevation_m + temp_c * 1000.0 / 6.5)


def calculate_air_density(temp_c: float, pressure_hpa: float) -> float:
    """Dry air density (kg/m³).

    ρ = P / (Rd × Tk), where Rd = 287.058 J kg⁻¹ K⁻¹ (ICAO Doc 7488).
    Moisture correction is negligible (<0.5%) for surface conditions.
    """
    return round(pressure_hpa * 100.0 / (287.058 * (temp_c + 273.15)), 4)


def calculate_specific_humidity(temp_c: float, humidity: float, pressure_hpa: float) -> float:
    """Specific humidity (g/kg).

    q = 622 × e / (P − 0.378 × e) where e is actual vapour pressure (hPa).
    Reference: WMO No. 8 (CIMO Guide), Annex 4.B.
    """
    es = 6.108 * math.exp(17.27 * temp_c / (temp_c + 237.3))
    e = es * max(0.0, min(100.0, humidity)) / 100.0
    denom = max(pressure_hpa - 0.378 * e, 1.0)
    return round(0.622 * e / denom * 1000.0, 2)


def gust_is_plausible(gust_ms: float, wind_ms: float | None, factor: float, margin_ms: float) -> bool:
    """Whether a gust is consistent with the mean wind measured alongside it.

    A gust above ``factor`` x wind + ``margin_ms`` is a sensor glitch, not
    weather. Without a wind reading the gust gets the benefit of the doubt.
    """
    if wind_ms is None:
        return True
    return float(gust_ms) <= factor * max(0.0, float(wind_ms)) + margin_ms


def calculate_wind_gust_factor(gust_ms: float, wind_ms: float) -> float | None:
    """Wind gust factor (dimensionless ratio: gust / mean wind speed).

    Returns None when wind speed is below 0.5 m/s (ratio becomes meaningless).
    Typical values: 1.2–1.5 (open terrain), 1.5–2.5+ (gusty or turbulent).
    """
    if wind_ms < 0.5:
        return None
    return round(gust_ms / wind_ms, 2)


def calculate_wbgt_simplified(temp_c: float, wet_bulb_c: float) -> float:
    """Simplified WBGT (Wet Bulb Globe Temperature) without solar load (°C).

    WBGT_indoor = 0.7 × Twb + 0.3 × Ta
    Valid for shaded / indoor / overcast conditions. Underestimates heat stress
    under direct solar radiation — use calculate_wbgt_outdoor when solar data
    is available.
    Reference: ISO 7933:2004; Lemke & Kjellstrom (2012), Glob Health Action.
    """
    return round(0.7 * wet_bulb_c + 0.3 * temp_c, 1)


def calculate_wbgt_outdoor(temp_c: float, wet_bulb_c: float, solar_w_m2: float) -> float:
    """WBGT with solar correction for outdoor / direct-sun conditions (°C).

    Globe temperature (Tg) is estimated from solar irradiance:
    Tg ≈ Ta + 0.393 × SR^0.4 − 4.0  (Liljegren simplified)
    WBGT = 0.7 × Twb + 0.2 × Tg + 0.1 × Ta

    Reference: Liljegren et al. (2008), J Appl Meteor Climatol 47:2983-2995.
    """
    tg = temp_c + 0.393 * max(0.0, solar_w_m2) ** 0.4 - 4.0
    return round(0.7 * wet_bulb_c + 0.2 * tg + 0.1 * temp_c, 1)


# ===========================================================================
# v1.7.0 - Precipitation nowcast (from Open-Meteo 15-minute buckets)
# ===========================================================================

# Rain-rate intensity bands (mm/h), standard meteorological classification.
NOWCAST_LIGHT_MMH = 2.5
NOWCAST_HEAVY_MMH = 7.6
# A 15-minute bucket counts as "wet" at or above this many mm.
NOWCAST_BUCKET_THRESHOLD_MM = 0.1


def derive_nowcast(
    times: list[str],
    precip: list[float | None],
    now: datetime,
    threshold_mm: float = NOWCAST_BUCKET_THRESHOLD_MM,
) -> dict:
    """Derive a precipitation nowcast from 15-minute buckets.

    Parameters
    ----------
    times : list[str]
        ISO timestamps (local, naive) at the START of each 15-minute bucket,
        as returned by Open-Meteo ``minutely_15`` with ``timezone=auto``.
    precip : list[float | None]
        Precipitation total (mm) for each corresponding bucket.
    now : datetime
        Reference time (naive local). Tz-aware values are coerced to naive.
    threshold_mm : float
        Minimum mm in a 15-minute bucket to count as rain.

    Returns
    -------
    dict with keys:
        raining_now (bool), minutes_until_rain (int | None),
        minutes_until_dry (int | None), next_60min_mm (float),
        peak_rate_mmph (float), intensity (str: none/light/moderate/heavy).

    A None ``minutes_until_*`` means "not within the available window".
    """
    if now.tzinfo is not None:
        now = now.replace(tzinfo=None)

    # Parse buckets into (start_dt, mm) pairs, skipping malformed/missing.
    buckets: list[tuple[datetime, float]] = []
    for i, t in enumerate(times or []):
        if i >= len(precip or []):
            break
        p = precip[i]
        if p is None:
            p = 0.0
        try:
            start = datetime.fromisoformat(str(t))
        except (ValueError, TypeError):
            continue
        if start.tzinfo is not None:
            start = start.replace(tzinfo=None)
        buckets.append((start, float(p)))

    result = {
        "raining_now": False,
        "minutes_until_rain": None,
        "minutes_until_dry": None,
        "next_60min_mm": 0.0,
        "peak_rate_mmph": 0.0,
        "intensity": "none",
    }
    if not buckets:
        return result

    BUCKET_MIN = 15

    def _minutes_from_now(dt_: datetime) -> int:
        return int(round((dt_ - now).total_seconds() / 60.0))

    # Current bucket = the one whose [start, start+15min) window contains now.
    raining_now = False
    for start, mm in buckets:
        if start <= now < start + timedelta(minutes=BUCKET_MIN):
            raining_now = mm >= threshold_mm
            break
    result["raining_now"] = raining_now

    # Future buckets (start at or after now), in chronological order.
    future = [(s, mm) for (s, mm) in buckets if s >= now - timedelta(minutes=BUCKET_MIN)]

    # next 60 minutes: buckets starting within [now, now+60min)
    next_hour = [(s, mm) for (s, mm) in buckets if now <= s < now + timedelta(minutes=60)]
    next_60 = round(sum(mm for _, mm in next_hour), 2)
    # Only buckets that clear the rain threshold drive intensity, so a trace
    # (e.g. 0.05 mm) does not register as "light".
    peak_bucket = max((mm for _, mm in next_hour if mm >= threshold_mm), default=0.0)
    peak_rate = round(peak_bucket * (60.0 / BUCKET_MIN), 2)  # 15-min mm -> mm/h
    result["next_60min_mm"] = next_60
    result["peak_rate_mmph"] = peak_rate
    if peak_rate <= 0.0:
        result["intensity"] = "none"
    elif peak_rate < NOWCAST_LIGHT_MMH:
        result["intensity"] = "light"
    elif peak_rate < NOWCAST_HEAVY_MMH:
        result["intensity"] = "moderate"
    else:
        result["intensity"] = "heavy"

    if raining_now:
        result["minutes_until_rain"] = 0
        # First future bucket that is dry => when it stops.
        for start, mm in future:
            if start >= now and mm < threshold_mm:
                result["minutes_until_dry"] = max(0, _minutes_from_now(start))
                break
    else:
        # First future bucket that is wet => when it starts.
        for start, mm in future:
            if start >= now and mm >= threshold_mm:
                result["minutes_until_rain"] = max(0, _minutes_from_now(start))
                break

    return result


# ===========================================================================
# v2.0 - Degree days (HDD / CDD / GDD) and leaf wetness
# ===========================================================================


def calculate_hdd_contribution(temp_c: float, base_c: float = 18.0) -> float:
    """Heating Degree Day contribution for one observation interval.

    Returns the positive difference between the base temperature and air
    temperature; zero when temperature is at or above the base.
    Callers accumulate the daily total and divide by the number of samples
    to get degree-days.
    Reference: WMO TD-No. 1500 (2009).
    """
    return max(0.0, base_c - temp_c)


def calculate_cdd_contribution(temp_c: float, base_c: float = 18.0) -> float:
    """Cooling Degree Day contribution for one observation interval.

    Returns the positive difference between air temperature and the base;
    zero when temperature is at or below the base.
    Reference: WMO TD-No. 1500 (2009).
    """
    return max(0.0, temp_c - base_c)


def calculate_gdd_contribution(tmax_c: float, tmin_c: float, base_c: float = 10.0, cap_c: float = 30.0) -> float:
    """Growing Degree Day (GDD) contribution for one day.

    Uses the modified mean method:
      mean = (clamp(tmax, base, cap) + clamp(tmin, base, cap)) / 2
      GDD = max(0, mean - base)

    Parameters
    ----------
    tmax_c : float
        Daily maximum temperature (°C).
    tmin_c : float
        Daily minimum temperature (°C).
    base_c : float
        Base temperature below which growth is negligible (default 10°C).
    cap_c : float
        Upper threshold; temperatures above this do not accelerate growth
        (default 30°C, common for many crops).
    Reference: McMaster & Wilhelm (1997), Agric Forest Meteorol 87:291-300.
    """
    if tmin_c > tmax_c or cap_c <= base_c:
        return 0.0
    effective_max = max(base_c, min(tmax_c, cap_c))
    effective_min = max(base_c, min(tmin_c, cap_c))
    mean = (effective_max + effective_min) / 2.0
    return max(0.0, mean - base_c)


def calculate_leaf_wetness(temp_c: float, dew_c: float, rh: float) -> bool:
    """Leaf wetness indicator (boolean).

    Leaf wetness occurs when:
      • Dew-point depression (T − Td) < 2°C AND relative humidity ≥ 90%, OR
      • Rain is falling (handled by the caller via rain_rate > 0).

    Returns True when leaf surfaces are likely wet (favourable for fungal
    disease; relevant for spray timing decisions).
    Reference: Gleason et al. (1994), Plant Disease 78:1099-1103.
    """
    depression = temp_c - dew_c
    return bool(depression < 2.0 and rh >= 90.0)


# ===========================================================================
# v2.0 - Solar energy accumulation, max theoretical solar radiation,
#         irrigation water deficit, dominant wind direction
# ===========================================================================


def calculate_max_solar_radiation(lat_deg: float, day_of_year: int, elevation_m: float = 0.0) -> float:
    """Maximum possible (clear-sky) solar radiation at the surface (W/m²).

    Uses the Bras (1990) clear-sky model:
      Ra = extra-terrestrial radiation * (a + b × n/N)
    Simplified to use the FAO-56 top-of-atmosphere radiation (Ra) and the
    empirical Ångström transmittance: Rso ≈ (0.75 + 2×10⁻⁵ × elevation) × Ra.

    Reference: Allen et al. (1998), FAO Irrigation and Drainage Paper 56, §3.
    """
    Ra = extraterrestrial_radiation_mj(lat_deg, day_of_year)
    # Clear-sky surface radiation (FAO-56 Eq. 37)
    Rso = (0.75 + 2e-5 * max(0.0, elevation_m)) * Ra
    # Convert MJ m⁻² day⁻¹ → W m⁻² (divide by 86400 s/day × 10⁻⁶ MJ/J)
    return round(max(0.0, Rso * 1e6 / 86400.0), 1)


def calculate_net_radiation(
    solar_wm2: float,
    temp_c: float,
    humidity: float,
    max_solar_wm2: float | None = None,
    albedo: float = 0.23,
) -> float:
    """Instantaneous net radiation at the surface (W/m²), FAO-56 method.

    Rn = Rns − Rnl
      Rns = (1 − albedo) × Rs               (net shortwave)
      Rnl = σ·T⁴·(0.34 − 0.14·√ea)·(1.35·Rs/Rso − 0.35)   (net longwave)

    Albedo defaults to 0.23 (FAO reference grass). When clear-sky radiation
    (Rso = max_solar_wm2) is unavailable or zero (night), the longwave
    cloudiness term falls back to a clear-sky assumption.

    Reference: Allen et al. (1998), FAO-56, Eqs. 38-40.
    """
    rns = (1.0 - albedo) * max(0.0, solar_wm2)

    # Actual vapour pressure (kPa)
    es = 0.6108 * math.exp(17.27 * temp_c / (temp_c + 237.3))
    ea = es * max(0.0, min(100.0, humidity)) / 100.0

    # Stefan-Boltzmann constant (W m⁻² K⁻⁴)
    sigma = 5.670374419e-8
    t_k = temp_c + 273.15

    # Cloudiness factor from Rs/Rso ratio
    if max_solar_wm2 and max_solar_wm2 > 1.0 and solar_wm2 > 1.0:
        ratio = min(1.0, solar_wm2 / max_solar_wm2)
        cloud_term = 1.35 * ratio - 0.35
    else:
        cloud_term = 1.0  # daytime clear-sky fallback / night

    rnl = sigma * (t_k**4) * (0.34 - 0.14 * math.sqrt(max(0.0, ea))) * cloud_term
    return round(rns - rnl, 1)


def calculate_irrigation_deficit(et0_daily_mm: float, rain_today_mm: float) -> float:
    """Irrigation water deficit (mm): crop water need minus rainfall today.

    Positive values indicate irrigation is needed; zero or negative means
    rainfall alone covers the reference evapotranspiration demand.
    The deficit accumulates over the day and resets with each new day's rain.
    """
    return round(max(0.0, et0_daily_mm - rain_today_mm), 2)


def calculate_dominant_wind_direction(directions: list[float]) -> float | None:
    """Dominant wind direction (°) from a sample of directions.

    Uses circular mean of the sample rather than a simple histogram mode,
    which avoids the boundary artefact at 0°/360°.
    Returns None if the sample is empty.
    Reference: Mardia & Jupp (2000), Directional Statistics.
    """
    if not directions:
        return None
    rads = [math.radians(d) for d in directions]
    sin_mean = sum(math.sin(r) for r in rads) / len(rads)
    cos_mean = sum(math.cos(r) for r in rads) / len(rads)
    if math.hypot(sin_mean, cos_mean) < 1e-12:
        return None
    return round(math.degrees(math.atan2(sin_mean, cos_mean)), 1) % 360.0


def calculate_wind_direction_variability(directions: list[float]) -> float | None:
    """Circular standard deviation of wind directions (°).

    Uses the circular standard deviation formula: σ = √(−2 × ln(R̄))
    where R̄ is the mean resultant length.  A value of 0° means perfectly
    steady direction; high values (>60°) indicate highly variable/gusty flow.
    Returns None if fewer than 2 samples are available.
    Reference: Mardia & Jupp (2000), Directional Statistics.
    """
    if len(directions) < 2:
        return None
    rads = [math.radians(d) for d in directions]
    sin_mean = sum(math.sin(r) for r in rads) / len(rads)
    cos_mean = sum(math.cos(r) for r in rads) / len(rads)
    r_bar = math.sqrt(sin_mean**2 + cos_mean**2)
    if r_bar < 1e-12:
        return None  # The circular standard deviation is unbounded.
    r_bar = min(r_bar, 1.0)
    # max() keeps a perfectly steady direction at 0.0 rather than -0.0.
    csd = math.degrees(math.sqrt(max(0.0, -2.0 * math.log(r_bar))))
    return round(csd, 1)


# ===========================================================================
# v2.0 - McArthur FFDI, Fosberg FFWI, UTCI
# ===========================================================================


def calculate_ffdi(
    temp_c: float,
    humidity: float,
    wind_kmh: float,
    drought_factor: float = 10.0,
) -> float:
    """McArthur Forest Fire Danger Index (FFDI).

    The McArthur index estimates fire danger for forest fuels under the
    specified drought factor and weather conditions.

    Formula: FFDI = 2 × exp(−0.45 + 0.987×ln(DF) − 0.0345×RH + 0.0338×T + 0.0234×V)
    Where:
        DF  = Drought Factor (0–10, default 10 = maximum drought)
        RH  = relative humidity (%)
        T   = air temperature (°C)
        V   = wind speed at 10 m (km/h)

    Rating scale: 0–11 Low, 12–24 Moderate, 25–49 High, 50–74 Very High,
                  75–99 Severe, ≥100 Extreme/Catastrophic.

    Reference: Noble et al. (1980), Aust For 43:131-138.
    """
    df = max(0.1, min(10.0, drought_factor))
    rh = max(1.0, min(100.0, humidity))
    v = max(0.0, wind_kmh)
    ffdi = 2.0 * math.exp(-0.45 + 0.987 * math.log(df) - 0.0345 * rh + 0.0338 * temp_c + 0.0234 * v)
    return round(max(0.0, ffdi), 1)


def ffdi_danger_level(ffdi: float) -> str:
    """Return FFDI danger level string from numeric FFDI value."""
    if ffdi >= 100:
        return "catastrophic"
    if ffdi >= 75:
        return "extreme"
    if ffdi >= 50:
        return "severe"
    if ffdi >= 25:
        return "very_high"
    if ffdi >= 12:
        return "high"
    return "low_moderate"


def calculate_ffwi(temp_c: float, humidity: float, wind_ms: float) -> float:
    """Fosberg Fire Weather Index (FFWI).

    Combines temperature, humidity, and wind speed into a single fire danger
    index used extensively in the US Southwest and internationally.

    Formula uses an equilibrium moisture content (EMC) from temp/humidity,
    then:
        η = moisture damping factor = 1 − 2×(m/30) + 1.5×(m/30)² − 0.5×(m/30)³
        FFWI = η × √(1 + V²) / 0.3002
    Where m is EMC (%) and V is wind speed in mph.

    Reference: Fosberg (1978), USDA Forest Service General Technical Report WO-10.
    """
    # EMC from Fosberg's formula (°F input required)
    tf = temp_c * 9.0 / 5.0 + 32.0
    rh = max(1.0, min(99.0, humidity))
    if rh < 10.0:
        emc = 0.03229 + 0.281073 * rh - 0.000578 * tf * rh
    elif rh < 50.0:
        emc = 2.22749 + 0.160107 * rh - 0.014784 * tf
    else:
        emc = 21.0606 + 0.005565 * rh**2 - 0.00035 * tf * rh - 0.483199 * rh

    emc = max(0.0, min(30.0, emc))
    eta = 1.0 - 2.0 * (emc / 30.0) + 1.5 * (emc / 30.0) ** 2 - 0.5 * (emc / 30.0) ** 3
    wind_mph = wind_ms * 2.23694
    ffwi = eta * math.sqrt(1.0 + wind_mph**2) / 0.3002
    return round(max(0.0, ffwi), 1)


def calculate_utci(ta: float, tr: float, va: float, rh: float) -> float | None:
    """Universal Thermal Climate Index (UTCI) equivalent temperature (°C).

    Uses the Fiala/Bröde 2012 sixth-order polynomial regression (210 terms).

    Parameters
    ----------
    ta : float
        Air temperature (°C). Valid range: −50 to +50°C.
    tr : float
        Mean radiant temperature (°C). Use ta for shade/overcast conditions.
    va : float
        Wind speed at 10 m (m/s). Clamped to [0.5, 17] m/s.
    rh : float
        Relative humidity (%). Used to compute vapour pressure.

    Reference: Bröde et al. (2012), Int J Biometeorol 56:481-494.
    Official UTCI software: www.utci.org (fiala2012utci.f90).
    """
    # Validity range guard
    if not (-50.0 <= ta <= 50.0):
        return None

    va = max(0.5, min(17.0, float(va)))
    d_tmrt = float(tr) - float(ta)

    # Vapour pressure (hPa) from Magnus formula
    ehpa = 6.105 * math.exp(17.27 * float(ta) / (float(ta) + 237.3)) * float(rh) / 100.0
    pa = ehpa / 10.0  # hPa → kPa

    # Bröde 2012 polynomial (all 210 coefficients)
    # Computed as UTCI_offset = f(ta, D_Tmrt, va, Pa); UTCI = ta + offset.
    utci_approx = (
        6.07562052e-01
        + (-2.27712343e-02) * ta
        + (8.06470249e-04) * ta**2
        + (-1.54271372e-04) * ta**3
        + (-3.24651995e-06) * ta**4
        + (7.32602852e-08) * ta**5
        + (1.35959073e-09) * ta**6
        + (-2.25836520e00) * va
        + (8.80326035e-02) * ta * va
        + (2.16844454e-03) * ta**2 * va
        + (-1.53347087e-05) * ta**3 * va
        + (-5.72983704e-07) * ta**4 * va
        + (-2.55090145e-09) * ta**5 * va
        + (-7.51269505e-01) * va**2
        + (-4.08350271e-03) * ta * va**2
        + (-5.21670675e-05) * ta**2 * va**2
        + (1.94544667e-06) * ta**3 * va**2
        + (1.14099823e-08) * ta**4 * va**2
        + (1.58137256e-01) * va**3
        + (-6.57263143e-04) * ta * va**3
        + (2.22697524e-05) * ta**2 * va**3
        + (-4.16117031e-08) * ta**3 * va**3
        + (-1.27762753e-02) * va**4
        + (9.66891875e-06) * ta * va**4
        + (2.52785852e-09) * ta**2 * va**4
        + (4.56306672e-04) * va**5
        + (-1.74202546e-07) * ta * va**5
        + (-5.91491269e-06) * va**6
        + (3.98374273e-01) * d_tmrt
        + (1.83945314e-04) * ta * d_tmrt
        + (-1.73754510e-04) * ta**2 * d_tmrt
        + (-7.60781159e-07) * ta**3 * d_tmrt
        + (3.77830287e-08) * ta**4 * d_tmrt
        + (5.43079673e-10) * ta**5 * d_tmrt
        + (-2.00518269e-02) * va * d_tmrt
        + (8.92859837e-04) * ta * va * d_tmrt
        + (3.45433048e-06) * ta**2 * va * d_tmrt
        + (-3.77925774e-07) * ta**3 * va * d_tmrt
        + (-1.69699377e-09) * ta**4 * va * d_tmrt
        + (1.69992415e-04) * va**2 * d_tmrt
        + (-4.99204314e-05) * ta * va**2 * d_tmrt
        + (2.47417178e-07) * ta**2 * va**2 * d_tmrt
        + (1.07596466e-08) * ta**3 * va**2 * d_tmrt
        + (8.49242932e-05) * va**3 * d_tmrt
        + (1.35191328e-06) * ta * va**3 * d_tmrt
        + (-6.21531254e-09) * ta**2 * va**3 * d_tmrt
        + (-4.99410301e-06) * va**4 * d_tmrt
        + (-1.89489258e-08) * ta * va**4 * d_tmrt
        + (8.15300114e-08) * va**5 * d_tmrt
        + (7.55043090e-04) * d_tmrt**2
        + (-5.65095215e-05) * ta * d_tmrt**2
        + (-4.52166564e-07) * ta**2 * d_tmrt**2
        + (2.46688878e-08) * ta**3 * d_tmrt**2
        + (2.42674348e-10) * ta**4 * d_tmrt**2
        + (1.54547250e-04) * va * d_tmrt**2
        + (5.24110970e-06) * ta * va * d_tmrt**2
        + (-8.75874982e-08) * ta**2 * va * d_tmrt**2
        + (-1.50743064e-09) * ta**3 * va * d_tmrt**2
        + (-1.56236307e-05) * va**2 * d_tmrt**2
        + (-1.33895614e-07) * ta * va**2 * d_tmrt**2
        + (2.49709824e-09) * ta**2 * va**2 * d_tmrt**2
        + (6.51711721e-07) * va**3 * d_tmrt**2
        + (1.94960053e-09) * ta * va**3 * d_tmrt**2
        + (-1.00361113e-08) * va**4 * d_tmrt**2
        + (-1.21206673e-05) * d_tmrt**3
        + (-2.18203660e-07) * ta * d_tmrt**3
        + (7.51269482e-09) * ta**2 * d_tmrt**3
        + (9.79063848e-11) * ta**3 * d_tmrt**3
        + (1.25301186e-06) * va * d_tmrt**3
        + (-1.81951053e-08) * ta * va * d_tmrt**3
        + (-4.35302336e-10) * ta**2 * va * d_tmrt**3
        + (3.31449696e-08) * va**2 * d_tmrt**3
        + (1.35394293e-09) * ta * va**2 * d_tmrt**3
        + (-7.93939155e-10) * va**3 * d_tmrt**3
        + (-6.71223343e-08) * d_tmrt**4
        + (-4.73602469e-10) * ta * d_tmrt**4
        + (3.68098486e-09) * va * d_tmrt**4
        + (7.98047217e-11) * ta * va * d_tmrt**4
        + (-1.43483285e-10) * va**2 * d_tmrt**4
        + (2.24795622e-10) * d_tmrt**5
        + (-3.44226936e-02) * pa
        + (-3.81295484e-04) * ta * pa
        + (-1.65438895e-04) * ta**2 * pa
        + (2.80726302e-06) * ta**3 * pa
        + (5.06651184e-08) * ta**4 * pa
        + (-1.00531455e-07) * ta**5 * pa
        + (-6.21029965e-03) * va * pa
        + (-4.22874742e-04) * ta * va * pa
        + (-2.02798146e-05) * ta**2 * va * pa
        + (-6.31578975e-07) * ta**3 * va * pa
        + (-6.42467551e-09) * ta**4 * va * pa
        + (-3.25409535e-04) * va**2 * pa
        + (2.19444520e-06) * ta * va**2 * pa
        + (-1.64769095e-07) * ta**2 * va**2 * pa
        + (-1.83735115e-09) * ta**3 * va**2 * pa
        + (5.96485453e-06) * va**3 * pa
        + (-2.09779476e-07) * ta * va**3 * pa
        + (2.18810945e-09) * ta**2 * va**3 * pa
        + (-2.37952267e-07) * va**4 * pa
        + (5.75797233e-10) * ta * va**4 * pa
        + (1.52502768e-09) * va**5 * pa
        + (-2.40912633e-04) * d_tmrt * pa
        + (-3.44359522e-05) * ta * d_tmrt * pa
        + (-7.38561421e-07) * ta**2 * d_tmrt * pa
        + (2.29007177e-08) * ta**3 * d_tmrt * pa
        + (4.94428380e-10) * ta**4 * d_tmrt * pa
        + (1.48138664e-05) * va * d_tmrt * pa
        + (-4.33564272e-07) * ta * va * d_tmrt * pa
        + (-2.48540975e-09) * ta**2 * va * d_tmrt * pa
        + (-5.11609742e-09) * ta**3 * va * d_tmrt * pa
        + (7.07229206e-08) * va**2 * d_tmrt * pa
        + (-1.10541017e-09) * ta * va**2 * d_tmrt * pa
        + (-1.80817349e-10) * ta**2 * va**2 * d_tmrt * pa
        + (-4.50546339e-07) * va**3 * d_tmrt * pa
        + (-4.99590290e-09) * ta * va**3 * d_tmrt * pa
        + (8.66420624e-09) * va**4 * d_tmrt * pa
        + (-2.81205339e-06) * d_tmrt**2 * pa
        + (-5.67782133e-08) * ta * d_tmrt**2 * pa
        + (1.46538692e-09) * ta**2 * d_tmrt**2 * pa
        + (-1.87587520e-09) * ta**3 * d_tmrt**2 * pa
        + (-2.47780588e-08) * va * d_tmrt**2 * pa
        + (-1.01660970e-08) * ta * va * d_tmrt**2 * pa
        + (7.47550718e-10) * ta**2 * va * d_tmrt**2 * pa
        + (1.04714069e-09) * va**2 * d_tmrt**2 * pa
        + (6.93503441e-11) * ta * va**2 * d_tmrt**2 * pa
        + (-2.67804012e-10) * va**3 * d_tmrt**2 * pa
        + (2.64099611e-09) * d_tmrt**3 * pa
        + (-1.01509945e-10) * ta * d_tmrt**3 * pa
        + (-1.12475753e-10) * ta**2 * d_tmrt**3 * pa
        + (2.49698087e-11) * va * d_tmrt**3 * pa
        + (-4.33017278e-11) * ta * va * d_tmrt**3 * pa
        + (-4.82061898e-12) * va**2 * d_tmrt**3 * pa
        + (-1.28782478e-10) * d_tmrt**4 * pa
        + (-8.31672664e-12) * ta * d_tmrt**4 * pa
        + (5.50101843e-12) * va * d_tmrt**4 * pa
        + (7.55715048e-12) * d_tmrt**5 * pa
        + (1.28606834e-01) * pa**2
        + (-8.24576803e-04) * ta * pa**2
        + (-1.24205861e-05) * ta**2 * pa**2
        + (-7.55547883e-08) * ta**3 * pa**2
        + (1.28025651e-08) * ta**4 * pa**2
        + (-6.79543340e-09) * ta**5 * pa**2
        + (-3.15285585e-04) * va * pa**2
        + (5.59960698e-05) * ta * va * pa**2
        + (-1.88522587e-06) * ta**2 * va * pa**2
        + (-7.15445745e-08) * ta**3 * va * pa**2
        + (-3.20517050e-06) * va**2 * pa**2
        + (-1.46764541e-07) * ta * va**2 * pa**2
        + (8.95823839e-09) * ta**2 * va**2 * pa**2
        + (3.65583295e-09) * va**3 * pa**2
        + (-7.22741127e-09) * ta * va**3 * pa**2
        + (-4.62259162e-10) * va**4 * pa**2
        + (-4.35416904e-07) * d_tmrt * pa**2
        + (1.77229481e-09) * ta * d_tmrt * pa**2
        + (7.81867055e-10) * ta**2 * d_tmrt * pa**2
        + (-4.70649093e-09) * ta**3 * d_tmrt * pa**2
        + (-7.61295073e-09) * va * d_tmrt * pa**2
        + (-4.14879414e-10) * ta * va * d_tmrt * pa**2
        + (8.77890765e-11) * ta**2 * va * d_tmrt * pa**2
        + (5.87289947e-10) * va**2 * d_tmrt * pa**2
        + (5.87285698e-12) * ta * va**2 * d_tmrt * pa**2
        + (-9.24782948e-12) * va**3 * d_tmrt * pa**2
        + (-7.54254983e-10) * d_tmrt**2 * pa**2
        + (8.64513688e-11) * ta * d_tmrt**2 * pa**2
        + (-6.16729775e-12) * ta**2 * d_tmrt**2 * pa**2
        + (-1.09000297e-11) * va * d_tmrt**2 * pa**2
        + (-3.04059975e-12) * ta * va * d_tmrt**2 * pa**2
        + (-6.44218994e-13) * va**2 * d_tmrt**2 * pa**2
        + (-1.93023152e-11) * d_tmrt**3 * pa**2
        + (-1.63366413e-12) * ta * d_tmrt**3 * pa**2
        + (-2.14958139e-12) * va * d_tmrt**3 * pa**2
        + (2.16564764e-12) * d_tmrt**4 * pa**2
        + (2.14558060e-02) * pa**3
        + (-1.00915723e-03) * ta * pa**3
        + (-1.50840938e-06) * ta**2 * pa**3
        + (2.44047940e-07) * ta**3 * pa**3
        + (-9.23509440e-09) * ta**4 * pa**3
        + (2.89988849e-05) * va * pa**3
        + (-1.19975011e-05) * ta * va * pa**3
        + (3.74285561e-07) * ta**2 * va * pa**3
        + (-1.08218558e-08) * ta**3 * va * pa**3
        + (-2.93791414e-07) * va**2 * pa**3
        + (2.29419613e-08) * ta * va**2 * pa**3
        + (-4.48636823e-10) * ta**2 * va**2 * pa**3
        + (4.01651735e-09) * va**3 * pa**3
        + (-8.68573095e-10) * ta * va**3 * pa**3
        + (-3.54861788e-10) * va**4 * pa**3
        + (-1.18148000e-06) * d_tmrt * pa**3
        + (-2.25085300e-07) * ta * d_tmrt * pa**3
        + (-1.28715620e-09) * ta**2 * d_tmrt * pa**3
        + (6.43929847e-11) * ta**3 * d_tmrt * pa**3
        + (-8.59676620e-09) * va * d_tmrt * pa**3
        + (-4.99720085e-10) * ta * va * d_tmrt * pa**3
        + (2.06640006e-11) * ta**2 * va * d_tmrt * pa**3
        + (1.02988432e-09) * va**2 * d_tmrt * pa**3
        + (-4.00690706e-11) * ta * va**2 * d_tmrt * pa**3
        + (-1.64519340e-10) * va**3 * d_tmrt * pa**3
        + (-2.03428432e-09) * d_tmrt**2 * pa**3
        + (-2.71396538e-10) * ta * d_tmrt**2 * pa**3
        + (3.52047680e-12) * ta**2 * d_tmrt**2 * pa**3
        + (-2.29082760e-10) * va * d_tmrt**2 * pa**3
        + (8.45519695e-12) * ta * va * d_tmrt**2 * pa**3
        + (-1.43949011e-10) * va**2 * d_tmrt**2 * pa**3
        + (-6.52805617e-11) * d_tmrt**3 * pa**3
        + (2.19047551e-05) * pa**4
        + (-2.16344592e-06) * ta * pa**4
        + (-6.22404429e-08) * ta**2 * pa**4
        + (5.17220688e-06) * va * pa**4
        + (-7.69770473e-07) * ta * va * pa**4
        + (-7.83698278e-09) * ta**2 * va * pa**4
        + (-1.61395477e-08) * va**2 * pa**4
        + (1.27165126e-08) * ta * va**2 * pa**4
        + (-1.19862512e-09) * va**3 * pa**4
        + (-3.02744888e-08) * d_tmrt * pa**4
        + (-5.53801984e-09) * ta * d_tmrt * pa**4
        + (-7.04997999e-10) * ta**2 * d_tmrt * pa**4
        + (-3.36992841e-10) * va * d_tmrt * pa**4
        + (-1.02488699e-10) * ta * va * d_tmrt * pa**4
        + (1.04714000e-10) * va**2 * d_tmrt * pa**4
        + (-4.64800022e-10) * d_tmrt**2 * pa**4
        + (-3.37967070e-12) * ta * d_tmrt**2 * pa**4
        + (-6.55670930e-10) * va * d_tmrt**2 * pa**4
        + (7.15820367e-06) * pa**5
        + (3.93046098e-07) * ta * pa**5
        + (-1.11914300e-07) * ta**2 * pa**5
        + (-4.73551100e-07) * va * pa**5
        + (-7.01820440e-08) * ta * va * pa**5
        + (3.90053440e-08) * va**2 * pa**5
        + (-1.30478748e-08) * d_tmrt * pa**5
        + (-4.21541819e-09) * ta * d_tmrt * pa**5
        + (-2.46399011e-09) * va * d_tmrt * pa**5
        + (-5.68378441e-10) * d_tmrt**2 * pa**5
        + (-2.22496428e-07) * pa**6
        + (2.50012265e-08) * ta * pa**6
        + (3.61938229e-08) * va * pa**6
        + (-2.21485498e-09) * d_tmrt * pa**6
        + (-2.81296309e-09) * pa**7
    )

    return round(float(ta) + utci_approx, 1)


def indoor_comfort_score(
    temp_c: float | None,
    humidity_pct: float | None,
    co2_ppm: float | None,
) -> int | None:
    """Composite indoor comfort score (0-100) from temperature, RH and CO2.

    Starts at 100 and applies penalties for values outside comfortable bands:
      - CO2 (ppm):  >1000 -10, >1500 -25, >2000 -40
      - Temp (C):   outside 18-26 -10, outside 16-28 -20
      - RH (%):     outside 40-60 -10, outside 30-70 -20

    Returns ``None`` when no inputs are available so callers can skip the
    sensor entirely rather than report a misleading perfect score.
    """
    if temp_c is None and humidity_pct is None and co2_ppm is None:
        return None

    score = 100
    if co2_ppm is not None:
        co2 = float(co2_ppm)
        if co2 > 2000:
            score -= 40
        elif co2 > 1500:
            score -= 25
        elif co2 > 1000:
            score -= 10
    if temp_c is not None:
        t = float(temp_c)
        if t < 16 or t > 28:
            score -= 20
        elif t < 18 or t > 26:
            score -= 10
    if humidity_pct is not None:
        rh = float(humidity_pct)
        if rh < 30 or rh > 70:
            score -= 20
        elif rh < 40 or rh > 60:
            score -= 10
    return max(0, min(100, score))


# ---------------------------------------------------------------------------
# v2.7 - Precipitation phase (rain / snow / sleet) and snow accumulation
# ---------------------------------------------------------------------------
# No station-agnostic snow gauge exists (most PWS have none), so - like the
# fog/thunderstorm risk sensors elsewhere in this file - these are heuristic
# estimates from temperature, humidity and the existing liquid-equivalent
# rain rate, not a measurement. Treat as indicative, not authoritative.

# Wet-bulb thresholds for phase classification, per the general shape of
# operational precipitation-type guidance (e.g. Bourgouin, P. (2000). "A
# Method to Determine Precipitation Types." Wea. Forecasting, 15, 583-592) -
# simplified to a single-level (surface wet-bulb only) heuristic rather than
# a full sounding-based method, since a PWS has no upper-air data.
WET_BULB_SNOW_C = -0.5  # Tw at/below this: snow
WET_BULB_RAIN_C = 1.5  # Tw at/above this: rain; between the two: sleet/mixed


def classify_precip_phase(wet_bulb_c: float) -> str:
    """Classify precipitation phase from surface wet-bulb temperature.

    Returns "snow", "sleet", or "rain". A heuristic, not a measurement -
    actual phase also depends on the vertical temperature profile, which a
    single ground-level station cannot see. Most reliable well away from the
    threshold; near freezing, treat "sleet" as genuinely uncertain.
    """
    if wet_bulb_c <= WET_BULB_SNOW_C:
        return "snow"
    if wet_bulb_c >= WET_BULB_RAIN_C:
        return "rain"
    return "sleet"


# Approximate snow-to-liquid ratio (SLR) as a function of temperature - colder
# air generally produces fluffier, less dense snow (a higher ratio). Loosely
# follows the general shape of climatological SLR curves (e.g. Roebber, P.J.
# et al. (2003). "Improving Snowfall Forecasting by Diagnosing Snow Density."
# Wea. Forecasting, 18, 264-287) via simple piecewise-linear interpolation
# between reference points - not a regionally-calibrated model. Actual SLR at
# a given temperature varies widely with humidity, wind, and crystal habit.
_SLR_POINTS: tuple[tuple[float, float], ...] = (
    (2.0, 8.0),  # wet, dense snow near the melting point
    (-1.0, 10.0),  # the traditional "ten to one" rule of thumb
    (-9.0, 15.0),
    (-18.0, 20.0),  # cold, dry "powder" snow
)


def snow_liquid_ratio(temp_c: float) -> float:
    """Approximate snow-to-liquid ratio (SLR) for the given temperature.

    E.g. 10.0 means 1mm of liquid-equivalent precipitation is estimated to
    produce 10mm (1cm) of snow depth. Clamped to the coldest/warmest
    reference points outside their range.
    """
    if temp_c >= _SLR_POINTS[0][0]:
        return _SLR_POINTS[0][1]
    if temp_c <= _SLR_POINTS[-1][0]:
        return _SLR_POINTS[-1][1]
    for (t_hi, r_hi), (t_lo, r_lo) in zip(_SLR_POINTS, _SLR_POINTS[1:], strict=False):
        if t_lo <= temp_c <= t_hi:
            frac = (temp_c - t_hi) / (t_lo - t_hi)  # 0 at t_hi, 1 at t_lo
            return round(r_hi + frac * (r_lo - r_hi), 2)
    return _SLR_POINTS[-1][1]  # unreachable given the bounds checks above


def estimate_snowfall_cm(liquid_mm: float, temp_c: float) -> float:
    """Estimate snow depth (cm) from liquid-equivalent precipitation (mm).

    `liquid_mm` should already be phase-gated by the caller (only pass the
    liquid-equivalent amount that fell as snow, not all precipitation).
    """
    if liquid_mm <= 0:
        return 0.0
    return liquid_mm * snow_liquid_ratio(temp_c) / 10.0
