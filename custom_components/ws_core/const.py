"""Constants for Weather Station Core."""

from typing import Any

DOMAIN = "ws_core"
_INTEGRATION_VERSION = "3.1.3"

PLATFORMS = ["sensor", "binary_sensor", "weather", "select", "switch", "number", "event"]

# ---------------------------------------------------------------------------
# Configuration keys
# ---------------------------------------------------------------------------
CONF_NAME = "name"
CONF_PREFIX = "prefix"
CONF_SOURCES = "sources"
CONF_UNITS_MODE = "units_mode"  # auto | metric | imperial
CONF_TEMP_UNIT = "temp_unit"  # auto | C | F
CONF_WIND_UNIT = "wind_unit"  # auto | m/s | km/h | mph | kn
CONF_PRESSURE_UNIT = "pressure_unit"  # auto | hPa | inHg | mmHg
CONF_RAIN_UNIT = "rain_unit"  # auto | mm | in
CONF_DISTANCE_UNIT = "distance_unit"  # auto | km | mi
CONF_ALTITUDE_UNIT = "altitude_unit"  # auto | m | ft
CONF_ELEVATION_M = "elevation_m"
CONF_HEMISPHERE = "hemisphere"  # Northern | Southern
CONF_CLIMATE_REGION = "climate_region"  # for Zambretti wind pattern
CONF_STALENESS_S = "staleness_s"
CONF_FORECAST_ENABLED = "forecast_enabled"
CONF_FORECAST_LAT = "forecast_lat"
CONF_FORECAST_LON = "forecast_lon"
CONF_FORECAST_INTERVAL_MIN = "forecast_interval_min"
CONF_FORECAST_PROVIDER = "forecast_provider"
CONF_FORECAST_API_KEY = "forecast_api_key"
FORECAST_PROVIDER_OPEN_METEO = "open_meteo"
FORECAST_PROVIDER_MET_NO = "met_no"
FORECAST_PROVIDER_NWS = "nws_noaa"
FORECAST_PROVIDER_OWM = "openweathermap"
FORECAST_PROVIDER_PIRATE = "pirate_weather"
FORECAST_PROVIDER_METEO_FRANCE = "meteo_france"
FORECAST_PROVIDER_HA_ENTITY = "ha_weather_entity"
PROVIDERS_REQUIRING_API_KEY: set[str] = {"openweathermap", "pirate_weather", "meteo_france"}
PROVIDERS_REQUIRING_ENTITY: set[str] = {"ha_weather_entity"}
DEFAULT_FORECAST_PROVIDER = FORECAST_PROVIDER_OPEN_METEO
CONF_FORECAST_ENTITY = "forecast_entity"  # entity_id of the HA weather.* entity used as provider

# Alert & heuristic options (stored in canonical metric units internally)
CONF_THRESH_WIND_GUST_MS = "thresh_wind_gust_ms"
CONF_THRESH_RAIN_RATE_MMPH = "thresh_rain_rate_mmph"
CONF_THRESH_FREEZE_C = "thresh_freeze_c"
CONF_RAIN_FILTER_ALPHA = "rain_filter_alpha"
CONF_PRESSURE_TREND_WINDOW_H = "pressure_trend_window_h"

# Feature toggles
CONF_ENABLE_ZAMBRETTI = "enable_zambretti"
CONF_ENABLE_DISPLAY_SENSORS = "enable_display_sensors"
CONF_ENABLE_FIRE_RISK = "enable_fire_risk_score"
CONF_ENABLE_SEA_TEMP = "enable_sea_temp"
CONF_SEA_TEMP_LAT = "sea_temp_lat"
CONF_SEA_TEMP_LON = "sea_temp_lon"
CONF_RAIN_PENALTY_LIGHT_MMPH = "rain_penalty_light_mmph"
CONF_RAIN_PENALTY_HEAVY_MMPH = "rain_penalty_heavy_mmph"

# Weather Underground upload
CONF_ENABLE_WUNDERGROUND = "enable_wunderground"
CONF_WU_STATION_ID = "wu_station_id"
CONF_WU_API_KEY = "wu_api_key"
CONF_WU_INTERVAL_MIN = "wu_interval_min"

# Calibration offsets (applied after unit conversion, in canonical metric units)
CONF_CAL_TEMP_C = "cal_temp_c"
CONF_CAL_HUMIDITY = "cal_humidity"
CONF_CAL_PRESSURE_HPA = "cal_pressure_hpa"
CONF_CAL_WIND_MS = "cal_wind_ms"

# ---------------------------------------------------------------------------
# Defaults
# ---------------------------------------------------------------------------
DEFAULT_NAME = "Weather Station"
DEFAULT_PREFIX = "ws"
DEFAULT_UNITS_MODE = "auto"
DEFAULT_TEMP_UNIT = "auto"
DEFAULT_WIND_UNIT = "auto"
DEFAULT_PRESSURE_UNIT = "auto"
DEFAULT_RAIN_UNIT = "auto"
DEFAULT_DISTANCE_UNIT = "auto"
DEFAULT_ALTITUDE_UNIT = "auto"
DEFAULT_ELEVATION_M = 0.0
DEFAULT_HEMISPHERE = "northern"
DEFAULT_CLIMATE_REGION = "atlantic_europe"
DEFAULT_STALENESS_S = 7200  # 2 hours - many sensors (humidity, pressure) update slowly
DEFAULT_FORECAST_ENABLED = True
DEFAULT_FORECAST_INTERVAL_MIN = 30

DEFAULT_THRESH_WIND_GUST_MS = 17.0
DEFAULT_THRESH_RAIN_RATE_MMPH = 10.0
DEFAULT_THRESH_FREEZE_C = 0.0
DEFAULT_RAIN_FILTER_ALPHA = 0.7
DEFAULT_PRESSURE_TREND_WINDOW_H = 3
DEFAULT_ENABLE_ZAMBRETTI = True
DEFAULT_ENABLE_DISPLAY_SENSORS = True
DEFAULT_ENABLE_FIRE_RISK = False
DEFAULT_ENABLE_SEA_TEMP = False
DEFAULT_RAIN_PENALTY_LIGHT_MMPH = 0.2
DEFAULT_RAIN_PENALTY_HEAVY_MMPH = 5.0

DEFAULT_ENABLE_WUNDERGROUND = False
DEFAULT_WU_INTERVAL_MIN = 5

DEFAULT_CAL_TEMP_C = 0.0
DEFAULT_CAL_HUMIDITY = 0.0
DEFAULT_CAL_PRESSURE_HPA = 0.0
DEFAULT_CAL_WIND_MS = 0.0

# ---------------------------------------------------------------------------
# Selectable option lists
# ---------------------------------------------------------------------------
HEMISPHERE_OPTIONS = ["northern", "southern"]

CLIMATE_REGION_OPTIONS = [
    "atlantic_europe",
    "mediterranean",
    "continental_europe",
    "scandinavia",
    "north_america_east",
    "north_america_west",
    "south_america_east",
    "australia",
    "custom",
]

UNITS_MODE_OPTIONS = ["auto", "metric", "imperial"]
TEMP_UNIT_OPTIONS = ["auto", "C", "F"]
WIND_UNIT_OPTIONS = ["auto", "m/s", "km/h", "mph", "kn"]
PRESSURE_UNIT_OPTIONS = ["auto", "hPa", "inHg", "mmHg"]
RAIN_UNIT_OPTIONS = ["auto", "mm", "in"]
DISTANCE_UNIT_OPTIONS = ["auto", "km", "mi"]
ALTITUDE_UNIT_OPTIONS = ["auto", "m", "ft"]

# ---------------------------------------------------------------------------
# Physical validation limits (WMO / ICAO records)
# ---------------------------------------------------------------------------
VALID_TEMP_MIN_C = -60.0
VALID_TEMP_MAX_C = 60.0
VALID_TEMP_WARN_MIN_C = -40.0
VALID_TEMP_WARN_MAX_C = 50.0

VALID_PRESSURE_MIN_HPA = 870.0
VALID_PRESSURE_MAX_HPA = 1085.0
VALID_PRESSURE_WARN_MIN_HPA = 940.0
VALID_PRESSURE_WARN_MAX_HPA = 1060.0

VALID_ELEVATION_MIN_M = -500.0
VALID_ELEVATION_MAX_M = 9000.0

VALID_HUMIDITY_MIN = 0.0
VALID_HUMIDITY_MAX = 100.0

VALID_WIND_GUST_MAX_MS = 113.0
VALID_RAIN_RATE_MAX_MMPH = 500.0

# ---------------------------------------------------------------------------
# Canonical internal units
# ---------------------------------------------------------------------------
UNIT_TEMP_C = "\u00b0C"
UNIT_WIND_MS = "m/s"
UNIT_PRESSURE_HPA = "hPa"
UNIT_RAIN_MM = "mm"

# ---------------------------------------------------------------------------
# Coordinator data keys - BASIC SENSORS
# ---------------------------------------------------------------------------
KEY_NORM_TEMP_C = "norm_temperature_c"
KEY_NORM_HUMIDITY = "norm_humidity"
KEY_NORM_PRESSURE_HPA = "norm_pressure_hpa"
KEY_SEA_LEVEL_PRESSURE_HPA = "sea_level_pressure_hpa"
KEY_PRESSURE_CHANGE_WINDOW_HPA = "pressure_change_window_hpa"
KEY_NORM_WIND_SPEED_MS = "norm_wind_speed_ms"
KEY_NORM_WIND_GUST_MS = "norm_wind_gust_ms"
KEY_NORM_WIND_DIR_DEG = "norm_wind_dir_deg"
KEY_NORM_RAIN_TOTAL_MM = "norm_rain_total_mm"
KEY_DEW_POINT_C = "dew_point_c"
KEY_LUX = "illuminance_lx"
KEY_UV = "uv_index"
KEY_BATTERY_PCT = "battery_pct"
KEY_RAIN_RATE_RAW = "rain_rate_mmph_raw"
KEY_RAIN_RATE_FILT = "rain_rate_mmph_filtered"
KEY_ALERT_STATE = "alert_state"
KEY_ALERT_MESSAGE = "alert_message"
KEY_DATA_QUALITY = "data_quality"
KEY_PACKAGE_STATUS = "package_status"
KEY_PACKAGE_OK = "package_ok"
KEY_FORECAST = "forecast"
KEY_FORECAST_PROVIDER = "forecast_provider"

# Keys for ADVANCED METEOROLOGICAL SENSORS
KEY_FEELS_LIKE_C = "feels_like_c"
KEY_WET_BULB_C = "wet_bulb_c"
KEY_FROST_POINT_C = "frost_point_c"
KEY_FROST_RISK = "frost_risk"
KEY_ZAMBRETTI_FORECAST = "zambretti_forecast"
KEY_ZAMBRETTI_NUMBER = "zambretti_number"
KEY_WIND_BEAUFORT = "wind_beaufort"
KEY_WIND_BEAUFORT_DESC = "wind_beaufort_desc"
KEY_WIND_BEAUFORT_KEY = "wind_beaufort_key"
KEY_WIND_QUADRANT = "wind_quadrant"
KEY_WIND_DIR_SMOOTH_DEG = "wind_dir_smooth_deg"
KEY_CURRENT_CONDITION = "current_condition"
KEY_RAIN_PROBABILITY = "rain_probability"
KEY_RAIN_PROBABILITY_COMBINED = "rain_probability_combined"
KEY_FORECAST_AGREEMENT = "forecast_agreement"
KEY_RAIN_DISPLAY = "rain_display"
KEY_RAIN_ACCUM_1H = "rain_accum_1h_mm"
KEY_RAIN_ACCUM_24H = "rain_accum_24h_mm"
KEY_RAIN_TODAY_MM = "rain_today_mm"
KEY_TIME_SINCE_RAIN = "time_since_rain"
KEY_PRESSURE_TREND_DISPLAY = "pressure_trend_display"
KEY_HEALTH_DISPLAY = "health_display"
KEY_FORECAST_TILES = "forecast_tiles"

# Keys for 24H STATISTICS
KEY_TEMP_HIGH_24H = "temp_high_24h"
KEY_TEMP_LOW_24H = "temp_low_24h"
KEY_TEMP_AVG_24H = "temp_avg_24h"
KEY_WIND_GUST_MAX_24H = "wind_gust_max_24h"

# Keys for YEARLY / ALL-TIME TEMPERATURE EXTREMES (issue #124)
# Yearly resets automatically on Jan 1st (detected via KEY_TEMP_YEAR_REF, the
# "YYYY" the running min/max was last computed for). All-time never resets
# automatically; a manual reset service is a possible future addition.
KEY_TEMP_HIGH_YEAR = "temp_high_year"
KEY_TEMP_LOW_YEAR = "temp_low_year"
KEY_TEMP_YEAR_REF = "temp_year_ref"
KEY_TEMP_HIGH_ALL_TIME = "temp_high_all_time"
KEY_TEMP_LOW_ALL_TIME = "temp_low_all_time"

# Keys for WEEKLY / MONTHLY TEMPERATURE EXTREMES (issue #127)
# Weekly resets on the ISO week boundary (Mon), monthly on the 1st.
KEY_TEMP_HIGH_WEEK = "temp_high_week"
KEY_TEMP_LOW_WEEK = "temp_low_week"
KEY_TEMP_WEEK_REF = "temp_week_ref"
KEY_TEMP_HIGH_MONTH = "temp_high_month"
KEY_TEMP_LOW_MONTH = "temp_low_month"
KEY_TEMP_MONTH_REF = "temp_month_ref"

# Keys for MONTHLY / YEARLY / ALL-TIME WIND GUST MAX (issue #127)
KEY_WIND_GUST_MAX_MONTH = "wind_gust_max_month"
KEY_WIND_GUST_MONTH_REF = "wind_gust_month_ref"
KEY_WIND_GUST_MAX_YEAR = "wind_gust_max_year"
KEY_WIND_GUST_YEAR_REF = "wind_gust_year_ref"
KEY_WIND_GUST_MAX_ALL_TIME = "wind_gust_max_all_time"

# Keys for DISPLAY/FORMAT SENSORS
KEY_UV_LEVEL_DISPLAY = "uv_level_display"
KEY_HUMIDITY_LEVEL_DISPLAY = "humidity_level_display"
KEY_TEMP_DISPLAY = "temp_display"
KEY_BATTERY_DISPLAY = "battery_display"

# Activity / derived heuristics (optional, disabled by default)
KEY_LAUNDRY_SCORE = "laundry_drying_score"
KEY_STARGAZE_SCORE = "stargazing_quality"
KEY_FIRE_RISK_SCORE = "fire_risk_score"
KEY_RUNNING_SCORE = "running_score"
KEY_PRESSURE_TREND_HPAH = "pressure_trend_hpah"
KEY_PRESSURE_TREND_3H = "pressure_trend_3h_hpa"

# Sea surface temperature (Open-Meteo Marine API)
KEY_SEA_SURFACE_TEMP = "sea_surface_temperature"

# Current conditions text summary (voice / Lovelace)
KEY_CONDITIONS_SUMMARY = "conditions_summary"

# Sensor quality / validation flags
KEY_SENSOR_QUALITY_FLAGS = "sensor_quality_flags"

# Degree days (v0.5.0)
KEY_HDD_TODAY = "hdd_today"
KEY_CDD_TODAY = "cdd_today"
KEY_HDD_RATE = "hdd_rate"
KEY_CDD_RATE = "cdd_rate"

# METAR cross-validation (v0.5.0)
KEY_METAR_TEMP_C = "metar_temp_c"
KEY_METAR_PRESSURE_HPA = "metar_pressure_hpa"
KEY_METAR_WIND_MS = "metar_wind_ms"
KEY_METAR_WIND_DIR = "metar_wind_dir_deg"
KEY_METAR_CONDITION = "metar_condition"
KEY_METAR_DELTA_TEMP = "metar_delta_temp_c"
KEY_METAR_DELTA_PRESSURE = "metar_delta_pressure_hpa"
KEY_METAR_VALIDATION = "metar_validation"
KEY_METAR_STATION = "metar_station_id"
KEY_METAR_AGE_MIN = "metar_age_min"

# ET₀ irrigation (v0.6.0)
KEY_ET0_DAILY_MM = "et0_daily_mm"
KEY_ET0_HOURLY_MM = "et0_hourly_mm"

# Upload status (v0.6.0)
KEY_CWOP_STATUS = "cwop_upload_status"
KEY_WU_STATUS = "wu_upload_status"
KEY_LAST_EXPORT_TIME = "last_export_time"

# ---------------------------------------------------------------------------
# Source mapping keys
# ---------------------------------------------------------------------------
SRC_TEMP = "temperature"
SRC_HUM = "humidity"
SRC_PRESS = "pressure"
SRC_WIND = "wind_speed"
SRC_GUST = "wind_gust"
SRC_WIND_DIR = "wind_direction"
SRC_RAIN_TOTAL = "rain_total"
SRC_RAIN_YEAR = "rain_year"  # station's year-to-date total, optional
SRC_LUX = "illuminance"
SRC_UV = "uv_index"
SRC_DEW_POINT = "dew_point"
SRC_BATTERY = "battery"
SRC_SOLAR_RADIATION = "solar_radiation"  # W/m², optional
# v2.0 optional source inputs (defined here so OPTIONAL_SOURCES can reference
# them; the v2.0 feature sections below reuse these same names).
SRC_LIGHTNING_COUNT = "lightning_count"  # cumulative strike count
SRC_LIGHTNING_DISTANCE = "lightning_dist"  # nearest strike distance (km)
SRC_LIGHTNING_AZIMUTH = "lightning_azimuth"  # strike azimuth (degrees)
SRC_INDOOR_TEMP = "indoor_temp"
SRC_INDOOR_HUMIDITY = "indoor_humidity"
SRC_INDOOR_CO2 = "indoor_co2"
SRC_SOIL_MOISTURE = "soil_moisture"  # volumetric moisture (%, 0-100 or 0-1)
SRC_SOIL_TEMP = "soil_temperature"  # soil temperature (°C or unit-detected)

REQUIRED_SOURCES = [SRC_TEMP, SRC_HUM, SRC_PRESS, SRC_WIND, SRC_GUST, SRC_WIND_DIR, SRC_RAIN_TOTAL]
OPTIONAL_SOURCES = [
    SRC_RAIN_YEAR,
    SRC_LUX,
    SRC_UV,
    SRC_DEW_POINT,
    SRC_BATTERY,
    SRC_SOLAR_RADIATION,
    SRC_LIGHTNING_COUNT,
    SRC_LIGHTNING_DISTANCE,
    SRC_LIGHTNING_AZIMUTH,
    SRC_INDOOR_TEMP,
    SRC_INDOOR_HUMIDITY,
    SRC_INDOOR_CO2,
    SRC_SOIL_MOISTURE,
    SRC_SOIL_TEMP,
]

# Only these sources trigger staleness warnings. Excluded: rain_total (static
# when dry), lux/uv (zero at night), dew_point, battery (slow-reporting).
STALENESS_CHECK_SOURCES = {SRC_TEMP, SRC_PRESS, SRC_WIND, SRC_WIND_DIR}  # SRC_HUM removed: humidity is stable

# ---------------------------------------------------------------------------
# Named physical / algorithm constants
# ---------------------------------------------------------------------------
SLP_GAS_CONSTANT_RATIO: float = 29.263

MAGNUS_A: float = 17.625
MAGNUS_B: float = 243.04

MAGNUS_A_ICE: float = 22.587
MAGNUS_B_ICE: float = 273.86

BEAUFORT_BOUNDARIES = [0.3, 1.6, 3.4, 5.5, 8.0, 10.8, 13.9, 17.2, 20.8, 24.5, 28.5, 32.7]

PRESSURE_HISTORY_SAMPLES = 12
PRESSURE_HISTORY_INTERVAL_MIN = 15

PRESSURE_TREND_RISING_RAPID: float = 1.6
PRESSURE_TREND_RISING: float = 0.8
PRESSURE_TREND_FALLING: float = -0.8
PRESSURE_TREND_FALLING_RAPID: float = -1.6

RAIN_RATE_PHYSICAL_CAP_MMPH: float = 500.0
# Sliding window used to compute rain rate from cumulative rain-total deltas
# (issue #132). A single poll-cycle delta spikes and decays in a sawtooth
# whenever the underlying sensor only updates in discrete bucket-tip
# increments; averaging over a short window instead smooths that out while
# still reacting quickly to real changes in intensity.
RAIN_RATE_WINDOW_H: float = 10.0 / 60.0
# "Clearing after rain" needs measured rain this recently (issue #207); the
# minimum amount ignores counter noise below one typical bucket tip.
CLEARING_AFTER_RAIN_WINDOW_H: float = 3.0
CLEARING_AFTER_RAIN_MIN_MM: float = 0.1
WIND_SMOOTH_ALPHA: float = 0.3

ZAMBRETTI_UPPER_PRESSURE: float = 1050.0
ZAMBRETTI_LOWER_PRESSURE: float = 950.0

FORECAST_MIN_RETRY_S: int = 300
FORECAST_MAX_RETRY_S: int = 3600
FORECAST_CACHE_MAX_AGE_S: int = 12 * 3600

# Forecast agreement thresholds (percentage points)
FORECAST_AGREEMENT_ALIGNED_PP: int = 20  # delta < 20 pp  -> aligned
FORECAST_AGREEMENT_CONFLICT_PP: int = 40  # delta >= 40 pp -> conflict

# Sensor drift detection - slope thresholds (per hour) and R² floor
DRIFT_SLOPE_TEMP_C_H: float = 0.1  # °C/h monotonic drift flag
DRIFT_SLOPE_HUMIDITY_PCT_H: float = 0.5  # %/h
DRIFT_SLOPE_PRESSURE_HPA_H: float = 1.5  # hPa/h
DRIFT_R_SQ_THRESH: float = 0.85  # minimum R² to flag as drift

# Stuck rain-bucket detection (samples at ~1 min intervals)
DRIFT_STUCK_BUCKET_SAMPLES: int = 240  # 4-hour rolling window
# Drift buffers take one sample per 60 s tick: 72 h window, and no slope is
# judged on less than 24 h so the diurnal cycle can't pass for drift.
DRIFT_WINDOW_SAMPLES: int = 72 * 60
DRIFT_MIN_SAMPLES: int = 24 * 60
DRIFT_STUCK_BUCKET_MIN_RATE: float = 0.1  # mm/h minimum to count as non-zero
DRIFT_STUCK_RATE_RANGE_MAX: float = 0.1  # mm/h max spread to flag as stuck

CONFIG_VERSION = 4

# Alert hysteresis: ticks above/below threshold before state changes
ALERT_DEBOUNCE_ON_TICKS: int = 2  # consecutive ticks above threshold → fire
ALERT_DEBOUNCE_OFF_TICKS: int = 3  # consecutive ticks below threshold → clear
ALERT_HYSTERESIS_FREEZE_C: float = 0.5
ALERT_HYSTERESIS_WIND_MS: float = 1.5
ALERT_HYSTERESIS_RAIN_MMPH: float = 1.0

# Source entities can register a few minutes after startup (Ecowitt creates them on
# the first packet), so the missing-sources repair waits this long before it is raised
MISSING_SOURCE_GRACE_S: int = 300

# ---------------------------------------------------------------------------
# v0.7.0 - Air Quality (Open-Meteo AQI, free/no key)
# ---------------------------------------------------------------------------
CONF_ENABLE_AIR_QUALITY = "enable_air_quality"
CONF_AQI_INTERVAL_MIN = "aqi_interval_min"
CONF_AQI_SCALE = "aqi_scale"
AQI_SCALE_AUTO = "auto"
AQI_SCALE_EUROPEAN = "european"
AQI_SCALE_US = "us"
AQI_SCALE_OPTIONS = [AQI_SCALE_AUTO, AQI_SCALE_EUROPEAN, AQI_SCALE_US]
DEFAULT_ENABLE_AIR_QUALITY = False
DEFAULT_AQI_INTERVAL_MIN = 60
DEFAULT_AQI_SCALE = AQI_SCALE_AUTO

# v0.7.0 - Pollen (Tomorrow.io, free API key required)
CONF_ENABLE_POLLEN = "enable_pollen"
CONF_TOMORROW_IO_KEY = "tomorrow_io_key"
CONF_POLLEN_INTERVAL_MIN = "pollen_interval_min"
DEFAULT_ENABLE_POLLEN = False
DEFAULT_POLLEN_INTERVAL_MIN = 360  # 6 h; Tomorrow.io free tier: 500 calls/day

# ---------------------------------------------------------------------------
# v0.8.0 - Astronomical (Moon)
# ---------------------------------------------------------------------------
CONF_ENABLE_MOON = "enable_moon"
DEFAULT_ENABLE_MOON = False

# ---------------------------------------------------------------------------
# v0.9.0 - Solar forecast (forecast.solar, free/no key) + Penman-Monteith ET₀
# ---------------------------------------------------------------------------
CONF_ENABLE_SOLAR_FORECAST = "enable_solar_forecast"
CONF_SOLAR_PEAK_KW = "solar_peak_kw"
CONF_SOLAR_PANEL_AZIMUTH = "solar_panel_azimuth"
CONF_SOLAR_PANEL_TILT = "solar_panel_tilt"
CONF_SOLAR_INTERVAL_MIN = "solar_interval_min"
# v3.0.0 - Local PV forecast: PV energy meters whose statistics train the site factor
CONF_SOLAR_PV_ENERGY_ENTITIES = "solar_pv_energy_entities"
DEFAULT_ENABLE_SOLAR_FORECAST = False
DEFAULT_SOLAR_PEAK_KW = 5.0
DEFAULT_SOLAR_PANEL_AZIMUTH = 180  # south-facing
DEFAULT_SOLAR_PANEL_TILT = 30  # degrees from horizontal
DEFAULT_SOLAR_INTERVAL_MIN = 60

# Penman-Monteith ET₀ - optional lux-derived solar radiation fallback.
# Used when no solar_radiation source is mapped but an illuminance sensor is.
# 0.0079 W/m² per lux is a widely-cited rule-of-thumb luminous efficacy for
# daylight (~126 lm/W); actual efficacy varies roughly +/-25% with sky
# conditions (clear vs overcast) and spectrum (sun elevation), so ET₀ derived
# this way is an estimate, not a pyranometer-grade measurement.
CONF_ET0_ILLUMINANCE_FALLBACK = "et0_illuminance_fallback"
DEFAULT_ET0_ILLUMINANCE_FALLBACK = False
LUX_TO_WM2_FACTOR = 0.0079
ET0_RADIATION_SOURCE_SENSOR = "sensor"
ET0_RADIATION_SOURCE_ILLUMINANCE_ESTIMATE = "illuminance_estimate"

# ---------------------------------------------------------------------------
# Data keys - v0.7.0 Air Quality
# ---------------------------------------------------------------------------
KEY_AQI = "air_quality_index"
KEY_AQI_LEVEL = "air_quality_level"
KEY_AQI_SCALE = "aqi_scale"
KEY_PM2_5 = "pm2_5_ug_m3"
KEY_PM10 = "pm10_ug_m3"
KEY_NO2 = "no2_ug_m3"
KEY_OZONE = "ozone_ug_m3"
KEY_CO = "co_ug_m3"

# Data keys - v0.7.0 Pollen
KEY_POLLEN_GRASS = "pollen_grass_index"
KEY_POLLEN_TREE = "pollen_tree_index"
KEY_POLLEN_WEED = "pollen_weed_index"
KEY_POLLEN_OVERALL = "pollen_overall_level"

# Data keys - v0.8.0 Moon
KEY_MOON_PHASE = "moon_phase"
KEY_MOON_ILLUMINATION_PCT = "moon_illumination_pct"
KEY_MOON_DISPLAY = "moon_display"
KEY_MOON_AGE_DAYS = "moon_age_days"
KEY_MOON_NEXT_FULL = "moon_next_full_days"
KEY_MOON_NEXT_NEW = "moon_next_new_days"

# Data keys - v0.9.0 Solar forecast
KEY_SOLAR_FORECAST_TODAY_KWH = "solar_forecast_today_kwh"
KEY_SOLAR_FORECAST_TOMORROW_KWH = "solar_forecast_tomorrow_kwh"
KEY_SOLAR_FORECAST_STATUS = "solar_forecast_status"
# Data keys - v3.0.0 Local PV forecast (Open-Meteo GTI scaled by measured PV energy)
KEY_SOLAR_LOCAL_TODAY_KWH = "solar_local_forecast_today_kwh"
KEY_SOLAR_LOCAL_TOMORROW_KWH = "solar_local_forecast_tomorrow_kwh"
KEY_SOLAR_LOCAL_REMAINING_KWH = "solar_local_forecast_remaining_kwh"
KEY_SOLAR_LOCAL_INFO = "solar_local_forecast_info"
KEY_ET0_PM_DAILY_MM = "et0_pm_daily_mm"  # Penman-Monteith (when solar available)
KEY_ET0_PM_RADIATION_SOURCE = "et0_pm_radiation_source"  # "sensor" or "illuminance_estimate"
KEY_ET0_PM_PERIOD = "et0_pm_period"  # completed local calendar date
KEY_ET0_PM_REASON = "et0_pm_reason"  # precise reason while unavailable
KEY_ET0_PM_COVERAGE = "et0_pm_coverage"  # fraction of completed day observed

# ---------------------------------------------------------------------------
# v1.2.0 - Self-learning, new met sensors, station intelligence, climatology
# ---------------------------------------------------------------------------

# Config keys - GDD growing season reset
CONF_GDD_RESET_MONTH = "gdd_reset_month"
CONF_GDD_RESET_DAY = "gdd_reset_day"
CONF_GDD_CAP_C = "gdd_cap_c"
CONF_THRESH_HEAT_DAY_C = "thresh_heat_day_c"

# Config keys - optional new sensor groups
CONF_ENABLE_FOG = "enable_fog"
CONF_ENABLE_THUNDERSTORM = "enable_thunderstorm_risk"

# Defaults
DEFAULT_GDD_RESET_MONTH = 1
DEFAULT_GDD_RESET_DAY = 1
DEFAULT_GDD_CAP_C = 30.0
DEFAULT_THRESH_HEAT_DAY_C = 30.0
DEFAULT_ENABLE_FOG = False
DEFAULT_ENABLE_THUNDERSTORM = False

# Learning algorithm constants
LEARNING_EMA_ALPHA = 0.05  # ~20 observation halflife
LEARNING_MIN_SAMPLES_MEDIUM = 48  # ~2 days of hourly METAR
LEARNING_MIN_SAMPLES_HIGH = 168  # 7 days
LEARNING_SOLAR_BETA = 0.02  # slow solar factor adaptation
LEARNING_SOLAR_DEFAULT = 126.0  # standard photopic lux→W/m²
LEARNING_SOLAR_MIN = 80.0
LEARNING_SOLAR_MAX = 200.0
LEARNING_SAVE_INTERVAL_S = 3600  # persist to storage once per hour

# Data keys - v1.2.0 Learning sensors (METAR-gated)
KEY_LEARNED_TEMP_BIAS = "learned_temp_bias"
KEY_CAL_SUGGESTION_TEMP = "cal_suggestion_temp"
KEY_LEARNED_PRESSURE_BIAS = "learned_pressure_bias"
KEY_CAL_SUGGESTION_PRESSURE = "cal_suggestion_pressure"
KEY_FORECAST_SKILL = "forecast_skill"
KEY_SOLAR_LUX_FACTOR = "solar_lux_factor"

# Data keys - individual forecast Brier scores and blend weight (v2.0)
KEY_FORECAST_BRIER_LOCAL = "forecast_brier_local"
KEY_FORECAST_BRIER_API = "forecast_brier_api"
KEY_FORECAST_BLEND_WEIGHT_LOCAL = "forecast_blend_weight_local"

# Data keys - v1.2.0 New meteorological sensors
KEY_FOG_PROBABILITY = "fog_probability"
KEY_THUNDERSTORM_RISK = "thunderstorm_risk"
KEY_PRECIP_TYPE = "precipitation_type"
KEY_GDD_TODAY = "gdd_today"
KEY_GDD_SEASON = "gdd_season"
KEY_DRY_STREAK = "dry_streak_days"
KEY_HEAT_STREAK = "heat_streak_days"
KEY_FROST_STREAK = "frost_streak_days"
# All-time longest streak ever recorded (issue #127); never resets.
KEY_DRY_STREAK_RECORD = "dry_streak_record"
KEY_HEAT_STREAK_RECORD = "heat_streak_record"
KEY_FROST_STREAK_RECORD = "frost_streak_record"

# Data keys - v1.2.0 Station intelligence
KEY_SENSOR_DRIFT_FLAGS = "sensor_drift_flags"
KEY_CONSISTENCY_FLAGS = "consistency_flags"

# Data keys - v1.2.0 Rolling climatology
KEY_CLIMATOLOGY_30D = "climatology_30d"
KEY_TEMP_ANOMALY_30D = "temp_anomaly_30d"
KEY_RAIN_ANOMALY_30D = "rain_anomaly_30d"

# Data keys - 90-day seasonal climatology
KEY_CLIMATOLOGY_90D = "climatology_90d"
KEY_TEMP_ANOMALY_90D = "temp_anomaly_90d"
KEY_RAIN_ANOMALY_90D = "rain_anomaly_90d"

# ---------------------------------------------------------------------------
# v2.7 - Historical climate normals (day-of-year, distinct from the
# self-referential 30d/90d anomaly above: this compares today against the
# long-term historical average for *this specific day of the year* at this
# location - the "X degrees above/below normal" a TV weather report gives -
# rather than against the station's own recent rolling average).
# ---------------------------------------------------------------------------
CONF_ENABLE_CLIMATE_NORMALS = "enable_climate_normals"
DEFAULT_ENABLE_CLIMATE_NORMALS = False

CLIMATE_NORMALS_LOOKBACK_YEARS = 10  # years of Open-Meteo archive (ERA5) history to average
CLIMATE_NORMALS_WINDOW_DAYS = 5  # +/- circular calendar days smoothed into each day-of-year bucket
CLIMATE_NORMALS_REFRESH_DAYS = 30  # re-fetch cadence; normals don't meaningfully change day to day

KEY_TEMP_HIGH_NORMAL = "temp_high_normal"
KEY_TEMP_LOW_NORMAL = "temp_low_normal"
KEY_RAIN_NORMAL_MM = "rain_normal_mm"
KEY_TEMP_ANOMALY_NORMAL = "temp_anomaly_normal"
KEY_RAIN_ANOMALY_NORMAL = "rain_anomaly_normal"
KEY_CLIMATE_NORMALS_YEARS = "climate_normals_sample_years"
KEY_CLIMATE_NORMALS_FETCHED = "climate_normals_fetched_at"

# ---------------------------------------------------------------------------
# v1.3.0 - Canadian FWI (Fire Weather Index) system
# ---------------------------------------------------------------------------
KEY_FWI_FFMC = "fwi_ffmc"
KEY_FWI_DMC = "fwi_dmc"
KEY_FWI_DC = "fwi_dc"
KEY_FWI_ISI = "fwi_isi"
KEY_FWI_BUI = "fwi_bui"
KEY_FWI = "fwi"
KEY_FWI_DSR = "fwi_dsr"

# ---------------------------------------------------------------------------
# v1.5.0 - Extended comfort / agrometeorological sensors
# ---------------------------------------------------------------------------

# Config keys
CONF_ENABLE_COMFORT_INDICES = "enable_comfort_indices"
CONF_CHILL_HOUR_BASE_C = "chill_hour_base_c"
CONF_CHILL_SEASON_RESET_MONTH = "chill_season_reset_month"
CONF_CHILL_SEASON_RESET_DAY = "chill_season_reset_day"

# Defaults
DEFAULT_ENABLE_COMFORT_INDICES = False
DEFAULT_CHILL_HOUR_BASE_C = 7.2  # standard base for apple/pear chill models
DEFAULT_CHILL_SEASON_RESET_MONTH = 7  # July 1 for Northern Hemisphere
DEFAULT_CHILL_SEASON_RESET_DAY = 1

# Data keys - heat / cold stress indices
KEY_HEAT_INDEX = "heat_index_c"
KEY_WIND_CHILL = "wind_chill_c"
KEY_HUMIDEX = "humidex"
# v3.0: feels-like formulas that ran but are outside their range (sensors show air temp)
KEY_FEELS_LIKE_AIR_TEMP = "_feels_like_air_temp"
# v3.0: Data Status sensor and the lasting source problems it reports
KEY_DATA_STATUS = "data_status"
KEY_SOURCE_PROBLEMS = "_source_problems"

# Data keys - humidity / vapour
KEY_VPD = "vpd_kpa"
KEY_ABSOLUTE_HUMIDITY = "absolute_humidity_gm3"

# Data keys - agrometeorological
KEY_DELTA_T = "delta_t_c"
KEY_WIND_RUN_KM = "wind_run_km"
KEY_CHILL_HOURS_TODAY = "chill_hours_today"
KEY_CHILL_HOURS_SEASON = "chill_hours_season"

# Data keys - Davis comfort indices
KEY_THW_INDEX = "thw_index_c"
KEY_THSW_INDEX = "thsw_index_c"

# Data keys - solar / cloud
KEY_CLEARNESS_INDEX = "clearness_index_kt"
KEY_CLOUD_COVER_PCT = "cloud_cover_pct"

# ---------------------------------------------------------------------------
# v1.6.0 - French regional data sources (no API key required)
# ---------------------------------------------------------------------------

# Feature toggles
CONF_ENABLE_VIGILANCE_METEO = "enable_vigilance_meteo"
CONF_ENABLE_VIGICRUES = "enable_vigicrues"

# ---------------------------------------------------------------------------
# v1.8.0 - Vigicrues station picker (issue #13)
# v1.9.0 - Multi-station support (issue #27)
# ---------------------------------------------------------------------------
CONF_VIGICRUES_STATION_CODE = "vigicrues_station_code"  # legacy single-station (kept for migration)
CONF_VIGICRUES_STATION_NAME = "vigicrues_station_name"  # legacy (kept for migration)
CONF_VIGICRUES_RIVER_NAME = "vigicrues_river_name"  # legacy (kept for migration)

# v1.9.0: replaces the three legacy keys above.  Stored as a list of dicts:
#   [{"code": "V123456", "name": "Station libellé", "river": "La Seine"}, ...]
# An empty list means auto-detect the nearest station.
CONF_VIGICRUES_STATIONS = "vigicrues_stations"

# Defaults
DEFAULT_ENABLE_VIGILANCE_METEO = False
DEFAULT_ENABLE_VIGICRUES = False

# Data keys - Météo-France Vigilance (department-level weather alerts)
KEY_VIGILANCE_MAX_LEVEL = "vigilance_max_level"  # overall worst: vert/jaune/orange/rouge

# v1.8.0 - Fire danger from Vigilance phenomena (issue #13)
KEY_FIRE_DANGER_VIGILANCE = "fire_danger_vigilance"

# Data keys - Vigicrues (real-time river level via Hub'Eau v2)
# v1.9.0: per-station key pattern is f"river_level_m_{code}" where code is the
# Hub'Eau station code (e.g. "V123456").  KEY_RIVER_LEVEL_M kept for compat.
KEY_RIVER_LEVEL_M = "river_level_m"

# ---------------------------------------------------------------------------
# v1.6.2 - Opt-in toggles for previously disabled-by-default sensor groups
# ---------------------------------------------------------------------------
# Replaces the old _DISABLED_BY_DEFAULT mechanism (which created dead entities
# that had to be manually enabled). These toggles gate entity creation instead:
# off = not created (no clutter, no recorder cost); on = created and working.
CONF_ENABLE_DIAGNOSTICS = (
    "enable_diagnostics"  # drift/consistency/quality, forecast skill/agreement, solar lux factor, climatology 30d
)
CONF_ENABLE_FWI_COMPONENTS = "enable_fwi_components"  # FWI intermediate codes (FFMC/DMC/DC/ISI/BUI); needs fire risk
CONF_ENABLE_ADVANCED_SENSORS = "enable_advanced_sensors"  # Zambretti number, ET0 hourly, wind direction smoothed
DEFAULT_ENABLE_DIAGNOSTICS = False
DEFAULT_ENABLE_FWI_COMPONENTS = False
DEFAULT_ENABLE_ADVANCED_SENSORS = False

# ---------------------------------------------------------------------------
# v1.7.0 - Precipitation nowcast (Open-Meteo minutely_15, free/no key)
# ---------------------------------------------------------------------------
# Independent of the chosen forecast provider: always hits Open-Meteo for
# 15-minute precipitation buckets to derive "rain starts/stops in N minutes".
CONF_ENABLE_NOWCAST = "enable_nowcast"
CONF_NOWCAST_INTERVAL_MIN = "nowcast_interval_min"
DEFAULT_ENABLE_NOWCAST = False
DEFAULT_NOWCAST_INTERVAL_MIN = 15

# The Open-Meteo minutely_15 nowcast is considered stale (and the rain-expected
# entity falls back to the local Zambretti forecast, or unavailable) once its
# cache is older than this many fetch intervals.
NOWCAST_STALE_MULTIPLIER = 2

# ---------------------------------------------------------------------------
# v2.11 - Pattern Forecast (local learning forecaster; see docs/specs/pattern_forecast_v1.md)
# ---------------------------------------------------------------------------
# Algorithm constants used by the pure engine in pattern_forecast.py. The
# CONF_/DEFAULT_/KEY_ names for the integration wiring sit further down, next
# to the other feature toggles.
PATTERN_SCHEMA_VERSION = 1  # store layout version (payload shape)
PATTERN_STORE_VERSION = 1  # HA Store version for ws_core_{entry_id}_pattern_forecast
PATTERN_POOL_ID = "pool-v1"  # feature pool definition; a change resets every model
PATTERN_ISSUE_INTERVAL_MIN = 15  # forecasts are issued on the :00/:15/:30/:45 marks
PATTERN_RAIN_THRESHOLD_MM = 0.2  # "measurable rain" floor for the rain label
PATTERN_STORM_MIN_STRIKES = 2  # strikes within proximity for the storm label
PATTERN_COVERAGE_MIN = 0.90  # valid readings needed over a window to label it
PATTERN_TICK_CAP_S = 180.0  # a gap longer than this between ticks is downtime
PATTERN_DOWNTIME_S = 900.0  # no tick for this long: open windows are discarded (HA was down)
PATTERN_RAIN_JUMP_CAP_MM = 60.0  # per-tick rain jump that invalidates a window
PATTERN_STRIKE_JUMP_CAP = 2000.0  # per-tick lightning jump that invalidates a window
PATTERN_PENDING_MAX = 48  # pending-buffer cap
PATTERN_BIN_COUNT = 13  # 15-min history bins kept (3 h plus the current one)
# Pressure history for the 24 h change is kept by time, not by count: every restart
# adds one off-grid point, and a 97-point cap pushed the reading from 24 h ago out early.
PATTERN_PRESSURE_WINDOW_S = 86400.0 + 1800.0  # 24.5 h of pressure points
PATTERN_PRESSURE_SLOTS = 400  # safety cap only: 24.5 h of 15-min points plus restart points
PATTERN_DRY_HOURS_CAP = 48.0

# Online logistic regression
PATTERN_LEARNING_RATE = 0.15  # AdaGrad base step
PATTERN_LEARNING_RATE_FLOOR = 0.003  # AdaGrad never goes slower than this, so it keeps adapting to seasons
PATTERN_L2 = 0.0005  # weight decay (bias excluded)
PATTERN_GRAD_CLIP = 4.0
PATTERN_WEIGHT_NORM_MAX = 25.0
PATTERN_Z_CLIP = 5.0
PATTERN_P_MIN = 0.001
PATTERN_P_MAX = 0.999
PATTERN_CHECKPOINT_INTERVAL_S = 86400.0
PATTERN_STD_FLOOR = 0.01
PATTERN_STD_MIN_N = 20  # below this many values a feature standardizes to 0
PATTERN_STD_WELFORD_N = 672  # ~7 days of 15-min samples, then switch to the slow EMA
PATTERN_STD_HALF_LIFE_SAMPLES = 2880.0  # ~30 days of 15-min samples

# Scoring and maturity
PATTERN_BASE_RATE_HALF_LIFE_DAYS = 30.0
PATTERN_SCORING_WEEKS = 52
PATTERN_RELIABILITY_BINS = 10
PATTERN_MIN_DAYS_COLLECTING = 7.0
PATTERN_MIN_EVENTS_COLLECTING = 5
PATTERN_SKILLED_MIN_EVENTS = {"rain": 15, "frost": 10, "heat": 10, "gust": 10, "storm": 10}
PATTERN_SKILLED_BSS_MIN = 0.02
PATTERN_DEGRADED_WEEKS = 5
PATTERN_DEGRADED_MIN_EVENTS = 3
# Episode separation: a new event starts after this many hours without activity
PATTERN_EVENT_GAP_H = {"rain": 6.0, "gust": 6.0, "storm": 3.0}
# Starting probability (the station's "usual rate" before any data)
PATTERN_PRIOR_RATE = {"rain": 0.10, "frost": 0.05, "heat": 0.05, "gust": 0.03, "storm": 0.02}

# Learning from recorder long-term statistics
PATTERN_HISTORY_DAYS = 365  # how far back the replay reads hourly statistics
PATTERN_HISTORY_RETRY_S = 7 * 86400.0  # a target that could not replay is retried at most this often
# Bumped when the replay learns to read statistics it could not before; a target
# that failed under an older method retries at the next replay instead of waiting
# out PATTERN_HISTORY_RETRY_S. v2 (2.11.1): cumulative counters recorded as
# measurement statistics (hourly mean/min/max only) are read from the hourly max.
# v3 (2.13.17): the unit of each statistic is read, not taken for metric.
# v4 (3.0.0): dp_3h scale aligned to 3h change; cloud_deficit and solar features masked in replay.
PATTERN_HISTORY_METHOD = 4
# Replays older than this took every statistic for metric: a station whose
# statistics are not metric has to learn again.
PATTERN_HISTORY_UNITS_METHOD = 3
# Replays older than this used unmasked solar features and 1h dp_3h: affected
# features are reset and re-replayed under method 4.
PATTERN_HISTORY_FEATURES_METHOD = 4
PATTERN_CORRUPTED_FEATURES: tuple[str, ...] = (
    "cloud_deficit",
    "solar_ok",
    "last_day_clearness",
    "last_day_clearness_ok",
    "dp_3h",
)
PATTERN_HISTORY_STD_WEIGHT = 4.0  # an hourly replay sample weighs like four 15-min samples in the EMA
PATTERN_HISTORY_DELAY_S = 120.0  # wait after startup before reading the recorder

# Feature toggle (off by default: upgrades gain no entities, storage or recorder query)
CONF_ENABLE_PATTERN_FORECAST = "enable_pattern_forecast"
DEFAULT_ENABLE_PATTERN_FORECAST = False
# The one network-fed input: Blitzortung lightning for the storm target only,
# used only when no hardware detector is mapped. Labelled everywhere it shows.
CONF_PATTERN_STORM_INTERNET_LIGHTNING = "pattern_storm_internet_lightning"
DEFAULT_PATTERN_STORM_INTERNET_LIGHTNING = False

# Data keys - probability sensors (percent 0-100, None while collecting or paused)
KEY_PATTERN_RAIN_1H = "pattern_rain_1h"
KEY_PATTERN_RAIN_3H = "pattern_rain_3h"
KEY_PATTERN_RAIN_6H = "pattern_rain_6h"
KEY_PATTERN_FROST_12H = "pattern_frost_12h"
KEY_PATTERN_HEAT_24H = "pattern_heat_24h"
KEY_PATTERN_GUST_3H = "pattern_gust_3h"
KEY_PATTERN_STORM_3H = "pattern_storm_3h"
KEY_PATTERN_FORECAST_STATUS = "pattern_forecast_status"  # collecting | waiting | learning | active
KEY_PATTERN_FORECAST_SKILL = "pattern_forecast_skill"  # number of skilled targets
# target id (pattern_forecast.TARGETS) -> data key
PATTERN_TARGET_KEYS = {
    "rain_1h": KEY_PATTERN_RAIN_1H,
    "rain_3h": KEY_PATTERN_RAIN_3H,
    "rain_6h": KEY_PATTERN_RAIN_6H,
    "frost_12h": KEY_PATTERN_FROST_12H,
    "heat_24h": KEY_PATTERN_HEAT_24H,
    "gust_3h": KEY_PATTERN_GUST_3H,
    "storm_3h": KEY_PATTERN_STORM_3H,
}
# Hidden payloads the sensors read their attributes from
KEY_PATTERN_OUTPUTS = "_pattern_outputs"  # target id -> attribute dict
KEY_PATTERN_STATUS_ATTRS = "_pattern_status_attrs"
KEY_PATTERN_SKILL_ATTRS = "_pattern_skill_attrs"
# Storm data source values
PATTERN_SOURCE_LOCAL = "local"
PATTERN_SOURCE_INTERNET = "internet"

# Suppress HA Repairs notifications (issue #20)
CONF_SUPPRESS_NOTIFICATIONS = "suppress_notifications"
DEFAULT_SUPPRESS_NOTIFICATIONS = False

# Data keys - nowcast
KEY_RAIN_NEXT_60MIN = "rain_next_60min_mm"
KEY_MINUTES_UNTIL_RAIN = "minutes_until_rain"
KEY_MINUTES_UNTIL_DRY = "minutes_until_dry"
KEY_NOWCAST_INTENSITY = "nowcast_intensity"
KEY_NOWCAST_CONFIDENCE = "nowcast_confidence"  # "high", "medium", "low"
KEY_RAIN_EXPECTED_1H = "rain_expected_1h"
KEY_NOWCAST_FETCHED_AT = "_nowcast_fetched_at"
KEY_NOWCAST_STALE = "nowcast_stale"
KEY_RAIN_EXPECTED_SOURCE = "rain_expected_source"  # "nowcast" or "local_rain"
RAIN_EXPECTED_SOURCE_NOWCAST = "nowcast"
RAIN_EXPECTED_SOURCE_LOCAL_RAIN = "local_rain"
RAIN_EXPECTED_SOURCE_LOCAL_FALLBACK = "local_fallback"
# Z-number implied rain probability (%) at/above which the Zambretti-derived
# local fallback reports rain expected. Coarser than the 15-min NWP nowcast.
ZAMBRETTI_FALLBACK_RAIN_THRESHOLD_PCT = 50

# ---------------------------------------------------------------------------
# v2.0 - Degree days + leaf wetness (new agrometeorological group)
# ---------------------------------------------------------------------------

CONF_ENABLE_DEGREE_DAYS = "enable_degree_days"
CONF_HDD_BASE_C = "hdd_base_c"
CONF_CDD_BASE_C = "cdd_base_c"
CONF_GDD_BASE_C = "gdd_base_c"
CONF_GDD_CAP_C_V2 = "gdd_cap_c_v2"  # renamed to avoid clash with legacy CONF_GDD_CAP_C

DEFAULT_ENABLE_DEGREE_DAYS = False
DEFAULT_HDD_BASE_C = 18.0  # standard WMO base for heating/cooling degree days
DEFAULT_CDD_BASE_C = 18.0
DEFAULT_GDD_BASE_C = 10.0  # standard base for most crops; user can tune
DEFAULT_GDD_CAP_C_V2 = 30.0

# Data keys - degree days (daily accumulators)
KEY_HDD_TODAY_MM = "hdd_today_degc"  # Heating Degree Day (today)
KEY_HDD_SEASON = "hdd_season_degc"  # Heating Degree Day (seasonal total)
KEY_CDD_TODAY_MM = "cdd_today_degc"  # Cooling Degree Day (today)
KEY_CDD_SEASON = "cdd_season_degc"  # Cooling Degree Day (seasonal total)
KEY_GDD_TODAY_V2 = "gdd_today_v2_degc"  # Growing Degree Day (today)
KEY_GDD_SEASON_V2 = "gdd_season_v2_degc"  # Growing Degree Day (seasonal total)
KEY_LEAF_WETNESS = "leaf_wetness"  # Leaf wetness indicator (bool→text)

# ---------------------------------------------------------------------------
# v2.0 - New derived sensors (always-on or comfort-group opt-in)
# ---------------------------------------------------------------------------

# Always-on advanced met
KEY_CLOUD_BASE_M = "cloud_base_m"
KEY_FREEZING_LEVEL_M = "freezing_level_m"
KEY_WIND_GUST_FACTOR = "wind_gust_factor"

# Solar / agro extensions (comfort indices or solar group)
KEY_SOLAR_ENERGY_TODAY_WHM2 = "solar_energy_today_whm2"  # Wh/m² — daily accumulation
KEY_MAX_SOLAR_RADIATION = "max_solar_radiation_wm2"  # Clear-sky theoretical max
KEY_PEAK_SUN_HOURS = "peak_sun_hours"  # Wh/m² / 1000
KEY_IRRIGATION_DEFICIT = "irrigation_deficit_mm"  # ET₀ - rain today

# Wind statistics (always-on wind group)
KEY_DOMINANT_WIND_DIR = "dominant_wind_direction_deg"
KEY_WIND_DIR_VARIABILITY = "wind_direction_variability_deg"
KEY_WIND_RUN_MONTH_KM = "wind_run_month_km"  # monthly wind run accumulator

# Fire danger (fire risk group)
KEY_FFDI = "ffdi"
KEY_FFWI = "ffwi"

# Human comfort (comfort indices group)
KEY_UTCI = "utci_c"

# Net radiation (exposed; previously internal to Penman-Monteith ET₀)
KEY_NET_RADIATION = "net_radiation_wm2"

# ---------------------------------------------------------------------------
# v2.0 - Lightning sensor integration (new opt-in group)
# ---------------------------------------------------------------------------

CONF_ENABLE_LIGHTNING = "enable_lightning"
# SRC_LIGHTNING_COUNT / SRC_LIGHTNING_DISTANCE defined near OPTIONAL_SOURCES above.

DEFAULT_ENABLE_LIGHTNING = False
DEFAULT_LIGHTNING_PROXIMITY_KM = 15.0  # threshold for proximity alert

CONF_LIGHTNING_PROXIMITY_KM = "lightning_proximity_km"

# ---------------------------------------------------------------------------
# v2.0 - Additional upload targets
# ---------------------------------------------------------------------------

# Weathercloud
CONF_ENABLE_WEATHERCLOUD = "enable_weathercloud"
CONF_WC_STATION_ID = "wc_station_id"
CONF_WC_API_KEY = "wc_api_key"
CONF_WC_INTERVAL_MIN = "wc_interval_min"
DEFAULT_ENABLE_WEATHERCLOUD = False
DEFAULT_WC_INTERVAL_MIN = 10

# PWSWeather
CONF_ENABLE_PWSWEATHER = "enable_pwsweather"
CONF_PWS_STATION_ID = "pws_station_id"
CONF_PWS_API_KEY = "pws_api_key"
CONF_PWS_INTERVAL_MIN = "pws_interval_min"
DEFAULT_ENABLE_PWSWEATHER = False
DEFAULT_PWS_INTERVAL_MIN = 10

# WOW (UK Met Office Weather Observations Website)
CONF_ENABLE_WOW = "enable_wow"
CONF_WOW_SITE_ID = "wow_site_id"
CONF_WOW_AUTH_KEY = "wow_auth_key"
CONF_WOW_INTERVAL_MIN = "wow_interval_min"
DEFAULT_ENABLE_WOW = False
DEFAULT_WOW_INTERVAL_MIN = 10

# AWEKAS
CONF_ENABLE_AWEKAS = "enable_awekas"
CONF_AWEKAS_USERNAME = "awekas_username"
CONF_AWEKAS_PASSWORD = "awekas_password"
CONF_AWEKAS_INTERVAL_MIN = "awekas_interval_min"
DEFAULT_ENABLE_AWEKAS = False
DEFAULT_AWEKAS_INTERVAL_MIN = 15

# OpenWeatherMap Stations API (measurement contribution endpoint)
CONF_ENABLE_OWM_STATIONS = "enable_owm_stations"
CONF_OWM_STATIONS_API_KEY = "owm_stations_api_key"
CONF_OWM_STATIONS_STATION_ID = "owm_stations_station_id"  # OWM internal station id
CONF_OWM_STATIONS_INTERVAL_MIN = "owm_stations_interval_min"
DEFAULT_ENABLE_OWM_STATIONS = False
DEFAULT_OWM_STATIONS_INTERVAL_MIN = 10

# Windy.com (Windguru-compatible community upload via stations.windy.com)
CONF_ENABLE_WINDY = "enable_windy"
CONF_WINDY_API_KEY = "windy_api_key"
CONF_WINDY_STATION_ID = "windy_station_id"  # alphanumeric v2 station id or legacy integer index
CONF_WINDY_INTERVAL_MIN = "windy_interval_min"
DEFAULT_ENABLE_WINDY = False
DEFAULT_WINDY_INTERVAL_MIN = 10

# Upload status data keys
KEY_WC_STATUS = "wc_upload_status"
KEY_PWS_STATUS = "pws_upload_status"
KEY_WOW_STATUS = "wow_upload_status"
KEY_AWEKAS_STATUS = "awekas_upload_status"
KEY_OWM_STATIONS_STATUS = "owm_stations_upload_status"
KEY_WINDY_STATUS = "windy_upload_status"

# ---------------------------------------------------------------------------
# v2.0 - Indoor sensor group
# ---------------------------------------------------------------------------

CONF_ENABLE_INDOOR = "enable_indoor"
# SRC_INDOOR_TEMP / SRC_INDOOR_HUMIDITY / SRC_INDOOR_CO2 defined near OPTIONAL_SOURCES above.
DEFAULT_ENABLE_INDOOR = False

KEY_INDOOR_TEMP_C = "indoor_temp_c"
KEY_INDOOR_HUMIDITY = "indoor_humidity_pct"
KEY_INDOOR_CO2_PPM = "indoor_co2_ppm"
KEY_INDOOR_TEMP_DELTA = "indoor_temp_delta_c"
KEY_INDOOR_HUMIDITY_DELTA = "indoor_humidity_delta_pct"
KEY_INDOOR_COMFORT = "indoor_comfort"  # composite score

# Multiple indoor rooms (v2.6.0). Each entry is a room dict:
#   {"id": str, "name": str, "temp": eid|None, "humidity": eid|None, "co2": eid|None}
# The stable "id" backs the per-room sensor unique_ids so renaming a room does
# not churn entities. Legacy installs stored a bare list of temp-sensor
# entity_ids; async_migrate_entry (v3 -> v4) upconverts them to this shape.
CONF_INDOOR_ROOMS = "indoor_rooms"
# Per-room data keyed by room id:
#   {room_id: {"name", "temp_c", "delta_c", "humidity_pct", "humidity_delta_pct",
#              "co2_ppm", "comfort"}}
KEY_INDOOR_ROOMS_DATA = "indoor_rooms_data"


def _room_slug(text: str) -> str:
    """Lowercase, ASCII-ish slug for room ids derived from names/entity_ids."""
    out = []
    for ch in (text or "").strip().lower():
        if ch.isalnum():
            out.append(ch)
        elif ch in (" ", "-", ".", "_"):
            out.append("_")
    slug = "".join(out).strip("_")
    while "__" in slug:
        slug = slug.replace("__", "_")
    return slug or "room"


def normalize_indoor_rooms(raw: Any) -> list[dict]:
    """Coerce the stored CONF_INDOOR_ROOMS value into the v2.6.0 room-dict shape.

    Accepts either the legacy ``list[str]`` of temperature-sensor entity_ids or
    the current ``list[dict]``. Always returns a list of dicts with at least
    ``id`` and ``name`` populated; missing sensor slots are ``None``. Room ids
    are de-duplicated so per-room entity unique_ids stay distinct.
    """
    rooms: list[dict] = []
    seen_ids: set[str] = set()
    for item in raw or []:
        if isinstance(item, str):
            # Legacy: a bare temperature-sensor entity_id.
            eid = item
            base = eid.split(".", 1)[-1] if "." in eid else eid
            room = {
                "id": _room_slug(base),
                "name": base.replace("_", " ").title(),
                "temp": eid,
                "humidity": None,
                "co2": None,
            }
        elif isinstance(item, dict):
            name = item.get("name") or ""
            rid = item.get("id") or _room_slug(name) or _room_slug(item.get("temp") or "")
            room = {
                "id": rid,
                "name": name or (rid.replace("_", " ").title() if rid else "Room"),
                "temp": item.get("temp") or None,
                "humidity": item.get("humidity") or None,
                "co2": item.get("co2") or None,
            }
        else:
            continue
        rid = room["id"] or "room"
        if rid in seen_ids:
            suffix = 2
            while f"{rid}_{suffix}" in seen_ids:
                suffix += 1
            rid = f"{rid}_{suffix}"
            room["id"] = rid
        seen_ids.add(rid)
        rooms.append(room)
    return rooms


# ---------------------------------------------------------------------------
# v2.1 - Soil sensor group (opt-in)
# ---------------------------------------------------------------------------
CONF_ENABLE_SOIL = "enable_soil"
# SRC_SOIL_MOISTURE / SRC_SOIL_TEMP defined near OPTIONAL_SOURCES above.
DEFAULT_ENABLE_SOIL = False
CONF_SOIL_MOISTURE_UNIT = "soil_moisture_unit"
SOIL_MOISTURE_UNIT_AUTO = "auto"
SOIL_MOISTURE_UNIT_PERCENT = "percent"
SOIL_MOISTURE_UNIT_FRACTION = "fraction"
SOIL_MOISTURE_UNIT_OPTIONS = (
    SOIL_MOISTURE_UNIT_AUTO,
    SOIL_MOISTURE_UNIT_PERCENT,
    SOIL_MOISTURE_UNIT_FRACTION,
)
DEFAULT_SOIL_MOISTURE_UNIT = SOIL_MOISTURE_UNIT_AUTO

# Data keys - v2.1 Soil sensors
KEY_SOIL_MOISTURE = "soil_moisture_pct"  # normalized to 0-100%
KEY_SOIL_TEMP_C = "soil_temp_c"  # °C
KEY_SOIL_MOISTURE_DEFICIT = "soil_moisture_deficit_pct"  # field capacity(40%) - current
KEY_IRRIGATION_NEED = "irrigation_need"  # text: "None"/"Low"/"Moderate"/"High"/"Critical"
KEY_IRRIGATION_NEED_SCORE = "irrigation_need_score"  # 0-100 numeric

# ---------------------------------------------------------------------------
# v2.7 - Snow (opt-in): precipitation phase + estimated accumulation
# ---------------------------------------------------------------------------
# No station-agnostic snow gauge exists, so this is a heuristic estimate from
# temperature, humidity, and the existing liquid-equivalent rain rate - not a
# measurement. See algorithms.py's classify_precip_phase / estimate_snowfall_cm.
# Unheated gauges read dry in snow, so Open-Meteo snowfall backs them up (#232).
CONF_ENABLE_SNOW = "enable_snow"
DEFAULT_ENABLE_SNOW = False
SNOW_MODEL_BUCKET_S = 900  # Open-Meteo minutely_15 step

KEY_SNOW_PHASE = "snow_precip_phase"  # "snow" / "sleet" / "rain" / "none"
KEY_SNOW_FALLING = "snow_falling"  # bool
KEY_SNOW_RATE_CM_H = "snow_rate_cm_h"  # estimated current snowfall rate
KEY_SNOW_TODAY_CM = "snow_today_cm"  # resets at local midnight
KEY_SNOW_THIS_MONTH_CM = "snow_this_month_cm"
KEY_SNOW_THIS_YEAR_CM = "snow_this_year_cm"
KEY_SNOW_RECORD_DAY_CM = "snow_record_day_cm"  # snowiest single day ever (issue #144); never resets

# ---------------------------------------------------------------------------
# v2.0 - Data quality expansion
# ---------------------------------------------------------------------------

KEY_SENSOR_STUCK = "sensor_stuck_flags"  # list of stuck sensor names
KEY_DATA_QUALITY_SCORE = "data_quality_score"  # 0-100 composite
KEY_NEIGHBOR_QC = "neighbor_qc_flags"  # list of neighbor-comparison flags
# Off switch for the hourly neighbor-QC fetch (Open-Meteo current conditions at
# the configured coordinates). On by default to keep existing behaviour. Opt-in
# adaptive calibration reuses the same fetch, so the fetch keeps running while
# that feature is on even with this switch off; only the QC flags stop.
CONF_ENABLE_NEIGHBOR_QC = "enable_neighbor_qc"
DEFAULT_ENABLE_NEIGHBOR_QC = True
KEY_SENSOR_SPIKE = "sensor_spike_flags"  # list of σ-based step-change flags

# Spike detection thresholds (sigma multiplier + minimum samples)
# FWI moisture codes are defined on local-noon observations (Van Wagner 1987)
FWI_OBSERVATION_HOUR = 12

SPIKE_SIGMA_THRESHOLD = 3.0  # flag a reading > 3σ from rolling mean
SPIKE_MIN_SAMPLES = 12  # need at least this many samples to compute σ
SPIKE_MIN_STEP = {"temp": 1.0, "humidity": 5.0, "pressure": 2.0}  # minimum abrupt change in native units

# Stuck-value detection: a reading is "stuck" when it has not moved by more
# than the tolerance for the whole duration. Time-based rather than
# sample-based because compute cycles run on every source update, and a
# healthy 0.1-resolution sensor can legitimately hold one value for a while.
STUCK_TOLERANCE = {"temp": 0.05, "humidity": 0.5, "pressure": 0.05}
STUCK_DURATION_S = {"temp": 4 * 3600, "humidity": 6 * 3600, "pressure": 6 * 3600}
# Saturated / bone-dry humidity can legitimately sit at the rail for hours
# (fog, desert afternoons), so it is excluded from stuck detection.
STUCK_HUMIDITY_RAIL_PCT = 2.0

# A gust only counts toward the month / year / all-time records when the wind
# speed of the same reading makes it plausible, so a stuck or glitching gust
# channel (a WS90 read 40 m/s for hours in a 3 m/s breeze) cannot set a record.
# The margin covers the high gust factors of light, turbulent wind.
GUST_PLAUSIBLE_FACTOR = 3.0
GUST_PLAUSIBLE_MARGIN_MS = 10.0
# Startup backfill of rain totals from recorder statistics. Stored gust records
# are preserved because they do not include their source or observation time.
HISTORY_BACKFILL_DELAY_S = 120.0  # wait after startup before reading the recorder
HISTORY_RAIN_JUMP_CAP_MM_PER_H = 60.0  # a counter rise faster than this is a glitch, not rain

# ---------------------------------------------------------------------------
# v2.7 - Adaptive (auto-apply) sensor calibration
# ---------------------------------------------------------------------------
# Opt-in. Reuses the hourly neighbor-QC fetch (Open-Meteo NWP grid point,
# already used to flag large deviations above) as a slow-moving reference:
# each hourly sample nudges an EMA of (local - reference) residual bias for
# temperature/humidity/pressure. Once enough samples have accumulated and the
# learned bias persistently exceeds a noise deadband, a small bounded step is
# written into the existing cal_temp_c/cal_humidity/cal_pressure_hpa options
# (the same options the `apply_calibration` service and the Calibration
# number entities already read/write) at most once per day. Never overshoots
# the learned bias, never jumps in one step, and is fully reversible by
# turning the toggle off or by editing the calibration numbers manually.
CONF_ENABLE_AUTO_CALIBRATION = "enable_auto_calibration"
DEFAULT_ENABLE_AUTO_CALIBRATION = False

AUTO_CAL_BIAS_ALPHA = 0.01  # slow EMA (~100 hourly samples ≈ 4 days to mostly converge)
AUTO_CAL_MIN_SAMPLES = 240  # ≈10 days of hourly neighbor-QC fetches before trusting the bias
AUTO_CAL_DEADBAND = {
    # Below this, treat the learned bias as noise - never nudge.
    "cal_temp_c": 0.3,
    "cal_humidity": 2.0,
    "cal_pressure_hpa": 1.0,
}
AUTO_CAL_STEP = {
    # Maximum single-day nudge per field (never overshoots the bias itself).
    "cal_temp_c": 0.1,
    "cal_humidity": 0.5,
    "cal_pressure_hpa": 0.2,
}

KEY_AUTO_CAL_BIAS_TEMP_C = "auto_cal_bias_temp_c"
KEY_AUTO_CAL_BIAS_HUMIDITY = "auto_cal_bias_humidity"
KEY_AUTO_CAL_BIAS_PRESSURE_HPA = "auto_cal_bias_pressure_hpa"
KEY_AUTO_CAL_N_SAMPLES = "auto_cal_n_samples"
KEY_AUTO_CAL_STATUS = "auto_cal_status"  # "learning" / "stable" / "adjusted"
KEY_AUTO_CAL_LAST_APPLIED = "auto_cal_last_applied"  # ISO date of last nudge, or None

# ---------------------------------------------------------------------------
# v2.0 - CWOP (Citizen Weather Observer Program) upload
# ---------------------------------------------------------------------------

CONF_ENABLE_CWOP = "enable_cwop"
CONF_CWOP_CALLSIGN = "cwop_callsign"
CONF_CWOP_PASSCODE = "cwop_passcode"  # -1 for receive-only; set by CWOP on registration
CONF_CWOP_SERVER = "cwop_server"  # default: cwop.aprs.net
CONF_CWOP_PORT = "cwop_port"  # default: 14580
CONF_CWOP_INTERVAL_MIN = "cwop_interval_min"

DEFAULT_ENABLE_CWOP = False
DEFAULT_CWOP_SERVER = "cwop.aprs.net"
DEFAULT_CWOP_PORT = 14580
DEFAULT_CWOP_INTERVAL_MIN = 15  # CWOP requests no faster than 5 min; 15 is polite

KEY_CWOP_STATUS_V2 = "cwop_upload_status_v2"

# ---------------------------------------------------------------------------
# v2.0 - MQTT Discovery republishing
# ---------------------------------------------------------------------------

CONF_ENABLE_MQTT = "enable_mqtt"
CONF_MQTT_DISCOVERY_PREFIX = "mqtt_discovery_prefix"
CONF_MQTT_STATE_PREFIX = "mqtt_state_prefix"
CONF_MQTT_INTERVAL_MIN = "mqtt_interval_min"

DEFAULT_ENABLE_MQTT = False
DEFAULT_MQTT_DISCOVERY_PREFIX = "homeassistant"
DEFAULT_MQTT_STATE_PREFIX = "ws_core"
DEFAULT_MQTT_INTERVAL_MIN = 1

# Data keys
KEY_LIGHTNING_COUNT_1H = "lightning_count_1h"
KEY_LIGHTNING_DISTANCE_KM = "lightning_distance_km"
KEY_LIGHTNING_AZIMUTH = "lightning_azimuth"
KEY_LIGHTNING_RATE_1H = "lightning_rate_1h"  # strikes per minute (avg)
KEY_LIGHTNING_CLEARANCE_MIN = "lightning_clearance_min"  # minutes since last strike
KEY_LIGHTNING_PROXIMITY = "lightning_proximity"  # binary "near" / "clear"

# Comfort indices group (opt-in via CONF_ENABLE_COMFORT_INDICES)
KEY_AIR_DENSITY = "air_density_kg_m3"
KEY_SPECIFIC_HUMIDITY = "specific_humidity_g_kg"
KEY_WBGT = "wbgt_c"

# Rain accumulators (always-on)
KEY_RAIN_THIS_WEEK_MM = "rain_this_week_mm"
KEY_RAIN_THIS_MONTH_MM = "rain_this_month_mm"
KEY_RAIN_THIS_YEAR_MM = "rain_this_year_mm"
KEY_RAIN_RATE_MAX_24H = "rain_rate_max_24h_mmph"

# ---------------------------------------------------------------------------
# Migration - v0.3.0 deprecated entity keys and config keys
# ---------------------------------------------------------------------------
DEPRECATED_KEYS_V030 = (
    "metar_validation",
    "metar_delta_temp_c",
    "metar_delta_pressure_hpa",
    "learned_temp_bias",
    "cal_suggestion_temp",
    "learned_pressure_bias",
    "cal_suggestion_pressure",
    "last_export_time",
    "cwop_upload_status",
    "running_score",
    "laundry_drying_score",
    "stargazing_quality",
    "gdd_today",
    "gdd_season",
    "hdd_today",
    "cdd_today",
    "moon_phase",
    "air_quality_level",
    "pressure_trend_hpah_raw",
    "rain_rate_mmph_raw",
    "precipitation_type",
    "time_since_rain",
)

# ---------------------------------------------------------------------------
# Orphaned entities left behind by the v2.0 AI/local-forecaster work that was
# stripped from the public release before it shipped (see v1.8.0 changelog).
# Some instances that briefly ran a pre-release build still carry these in
# their entity registry as restored/unavailable. Removed on every setup.
# ---------------------------------------------------------------------------
DEPRECATED_KEYS_FORECASTER = (
    "enable_local_forecaster",
    "forecaster_learning_rate",
)

DEPRECATED_CONF_KEYS_V030 = (
    "enable_laundry_score",
    "enable_stargazing_score",
    "enable_running_score",
    "enable_degree_days",
    "degree_day_base_c",
    "enable_metar",
    "metar_icao",
    "metar_interval_min",
    "enable_cwop",
    "cwop_callsign",
    "cwop_passcode",
    "cwop_interval_min",
    "enable_export",
    "export_path",
    "export_format",
    "export_interval_min",
    "enable_activity_scores",
    "enable_extended_sensors",
    "rain_penalty_light_mmph",
    "rain_penalty_heavy_mmph",
)


# Repairs issues raised per config entry. The issue ID carries the entry ID so
# two stations never overwrite or clear each other's issues; the
# translation_key is the bare name.
ENTRY_REPAIR_ISSUES = (
    "missing_source_entities",
    "stale_sensors",
    "forecast_api_failures",
    "stuck_sensors",
    "sensor_drift_detected",
    "large_calibration_offset",
    "et0_pm_unavailable",
    "ambiguous_soil_moisture_unit",
)


def issue_id_for_entry(name: str, entry_id: str) -> str:
    """Repairs issue ID for ``name`` scoped to one config entry."""
    return f"{name}_{entry_id}"


# ---------------------------------------------------------------------------
# v3.0.0 Architecture & Weather Decision Engine
# ---------------------------------------------------------------------------

# Update coalescing (Scope D)
COALESCE_BURST_DELAY_S = 0.15  # 150 ms debounce to collapse multi-sensor packet bursts

# Weather Windows Decision Engine (Scope C)
CONF_ENABLE_WEATHER_WINDOWS = "enable_weather_windows"
DEFAULT_ENABLE_WEATHER_WINDOWS = False
CONF_WEATHER_WINDOW_PROFILES = "weather_window_profiles"

KEY_WEATHER_WINDOWS = "weather_windows"

SERVICE_GET_WEATHER_WINDOWS = "get_weather_windows"
SERVICE_GET_STATION_SUMMARY = "get_station_summary"

PROFILE_OUTDOOR_DRYING = "outdoor_drying"
PROFILE_GARDEN_WORK = "garden_work"
PROFILE_CUSTOM = "custom"

DEFAULT_WEATHER_WINDOW_PROFILES = [PROFILE_OUTDOOR_DRYING, PROFILE_GARDEN_WORK]

# Automated Custom Weather Window profile options
CONF_CUSTOM_WINDOW_NAME = "custom_window_name"
CONF_CUSTOM_MIN_DURATION_H = "custom_min_duration_h"
CONF_CUSTOM_MAX_RAIN_PROB_PCT = "custom_max_rain_prob_pct"
CONF_CUSTOM_MAX_RAIN_MM = "custom_max_rain_mm"
CONF_CUSTOM_MIN_TEMP_C = "custom_min_temp_c"
CONF_CUSTOM_MAX_TEMP_C = "custom_max_temp_c"
CONF_CUSTOM_MIN_HUMIDITY_PCT = "custom_min_humidity_pct"
CONF_CUSTOM_MAX_HUMIDITY_PCT = "custom_max_humidity_pct"
CONF_CUSTOM_MIN_WIND_KMH = "custom_min_wind_kmh"
CONF_CUSTOM_MAX_WIND_KMH = "custom_max_wind_kmh"
CONF_CUSTOM_MAX_WIND_GUST_KMH = "custom_max_wind_gust_kmh"
CONF_CUSTOM_MAX_CLOUD_COVER_PCT = "custom_max_cloud_cover_pct"
CONF_CUSTOM_REQUIRE_DAYLIGHT = "custom_require_daylight"

# Conversion factors from canonical internal (m/s) wind speed to configured unit
WIND_FACTORS: dict[str, float] = {"m/s": 1.0, "km/h": 3.6, "mph": 2.23694, "kn": 1.94384}
