"""Constants for the BOM integration."""

from typing import Final

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntityDescription,
    SensorStateClass,
)

from homeassistant.const import (
    PERCENTAGE,
    DEGREE,
    UnitOfPressure,
    UnitOfTemperature,
    UnitOfLength,
    UnitOfSpeed,
    UnitOfTime,
)

ATTRIBUTION: Final = "Data provided by the Australian Bureau of Meteorology"
SHORT_ATTRIBUTION: Final = "Australian Bureau of Meteorology"
# Base model, shown under each device's name. An entry has four devices, so each
# one appends what it holds ("Weather API - Forecast Sensors" and so on) rather
# than all four reading the same line.
MODEL_NAME: Final = "Weather API"
COLLECTOR: Final = "collector"
UPDATE_LISTENER: Final = "update_listener"

CONF_WEATHER_NAME: Final = "weather_name"
CONF_ENTITY_PREFIX: Final = "entity_prefix"

# Identifiers resolved from the bom.gov.au website API and cached on the config
# entry (entry version 3). The old API used a single geohash; the new one needs
# four: a place id, a forecast grid cell, an observation station number and a
# set of area codes for the worded forecast and fire danger. Timezone is cached
# too so the forecast endpoints (which require it) work before the first fetch.
CONF_PLACE_ID: Final = "place_id"
CONF_GRID_X: Final = "grid_x"
CONF_GRID_Y: Final = "grid_y"
CONF_STATION: Final = "station"
CONF_AACS: Final = "aacs"
CONF_TIMEZONE: Final = "timezone"
# True once the station was chosen with the temperature-capability filter.
CONF_CAPABILITY_RESOLVED: Final = "capability_resolved"
# Set when the user pins a station by hand; blocks the auto re-resolver.
CONF_STATION_MANUAL: Final = "station_manual"
CONF_FORECASTS_CREATE: Final = "forecasts_create"
CONF_FORECASTS_DAYS: Final = "forecasts_days"
CONF_FORECASTS_MONITORED: Final = "forecasts_monitored"
CONF_OBSERVATIONS_CREATE: Final = "observations_create"
CONF_OBSERVATIONS_MONITORED: Final = "observations_monitored"
CONF_WARNINGS_CREATE: Final = "warnings_create"
CONF_WARNINGS_MONITORED: Final = "warnings_monitored"

DEFAULT_FORECAST_DAYS: Final = [0, 1, 2, 3, 4]  # Default to 5 days (0-4)

# Chance of rain, in percent, at or above which a 3-hourly forecast block counts
# as wet for the Hours Until Rain and Next Rain Amount sensors, provided BOM also
# forecasts some rain amount for it (see PyBoM.helpers.rain_event). Dry blocks
# read 0-10%, so anything lower would leave them reading "rain soon" almost
# permanently. A constant rather than an option for now; promote it if it earns
# the config UI.
RAIN_EXPECTED_THRESHOLD_PERCENT: Final = 20

COORDINATOR: Final = "coordinator"
DOMAIN: Final = "ha_bom_australia"

MAP_CONDITION: Final = {
    "clear": "clear-night",
    "cloudy": "cloudy",
    "cyclone": "exceptional",
    "dust": "fog",
    "dusty": "fog",
    "fog": "fog",
    "frost": "snowy",
    "haze": "fog",
    "hazy": "fog",
    "heavy_shower": "rainy",
    "heavy_showers": "rainy",
    "light_rain": "rainy",
    "light_shower": "rainy",
    "light_showers": "rainy",
    "mostly_sunny": "sunny",
    "partly_cloudy": "partlycloudy",
    "rain": "rainy",
    "shower": "rainy",
    "showers": "rainy",
    "snow": "snowy",
    "storm": "lightning-rainy",
    "storms": "lightning-rainy",
    "sunny": "sunny",
    "tropical_cyclone": "exceptional",
    "wind": "windy",
    "windy": "windy",
    None: None,
}

# Human-friendly weather condition text mapping from HA weather condition codes
CONDITION_FRIENDLY: Final = {
    "clear-night": "Clear",
    "cloudy": "Cloudy",
    "exceptional": "Exceptional",
    "fog": "Foggy",
    "lightning": "Lightning",
    "lightning-rainy": "Stormy",
    "partlycloudy": "Partly cloudy",
    "pouring": "Pouring",
    "rainy": "Rainy",
    "snowy": "Snowy",
    "snowy-rainy": "Snowy rainy",
    "sunny": "Sunny",
    "windy": "Windy",
    "windy-variant": "Windy",
    "hail": "Hail",
    None: None,
}

ATTR_API_TEMP: Final = "temp"
ATTR_API_TEMP_FEELS_LIKE: Final = "temp_feels_like"
ATTR_API_MAX_TEMP: Final = "max_temp"
ATTR_API_MIN_TEMP: Final = "min_temp"
ATTR_API_RAIN_SINCE_9AM: Final = "rain_since_9am"
ATTR_API_RAIN_SINCE_MIDNIGHT: Final = "rain_since_midnight"
ATTR_API_RAIN_LAST_HOUR: Final = "rain_last_hour"
ATTR_API_RAIN_LAST_10MIN: Final = "rain_last_10min"
ATTR_API_HUMIDITY: Final = "humidity"
ATTR_API_PRESSURE: Final = "pressure"
ATTR_API_PRESSURE_QNH: Final = "pressure_qnh"
ATTR_API_CLOUD_BASE: Final = "cloud_base"
ATTR_API_VISIBILITY: Final = "visibility"
ATTR_API_WIND_SPEED_KILOMETRE: Final = "wind_speed_kilometre"
ATTR_API_WIND_SPEED_KNOT: Final = "wind_speed_knot"
ATTR_API_WIND_DIRECTION: Final = "wind_direction"
ATTR_API_GUST_SPEED_KILOMETRE: Final = "gust_speed_kilometre"
ATTR_API_GUST_SPEED_KNOT: Final = "gust_speed_knot"
# Forecast gust key: the daily/hourly builds name it differently from the
# observation gust above.
ATTR_API_WIND_GUST_SPEED_KILOMETRE: Final = "wind_gust_speed_kilometre"
ATTR_API_DELTA_T: Final = "delta_t"
ATTR_API_CONDITION: Final = "condition"
# Chosen among the observations, but derived from the hourly forecast's
# 3-hourly rain blocks (see PyBoM.helpers.rain_chunks).
ATTR_API_HOURS_UNTIL_RAIN: Final = "hours_until_rain"
ATTR_API_NEXT_RAIN_AMOUNT: Final = "next_rain_amount"

ATTR_API_TEMP_MAX: Final = "temp_max"
ATTR_API_TEMP_MIN: Final = "temp_min"
ATTR_API_EXTENDED_TEXT: Final = "extended_text"
ATTR_API_ICON_DESCRIPTOR: Final = "icon_descriptor"
ATTR_API_MDI_ICON: Final = "mdi_icon"
ATTR_API_SHORT_TEXT: Final = "short_text"
ATTR_API_UV_CATEGORY: Final = "uv_category"
ATTR_API_UV_MAX_INDEX: Final = "uv_max_index"
ATTR_API_UV_START_TIME: Final = "uv_start_time"
ATTR_API_UV_END_TIME: Final = "uv_end_time"
ATTR_API_UV_FORECAST: Final = "uv_forecast"
ATTR_API_RAIN_AMOUNT_MIN: Final = "rain_amount_min"
ATTR_API_RAIN_AMOUNT_MAX: Final = "rain_amount_max"
ATTR_API_RAIN_AMOUNT_RANGE: Final = "rain_amount_range"
ATTR_API_RAIN_CHANCE: Final = "rain_chance"
ATTR_API_FIRE_DANGER: Final = "fire_danger"
ATTR_API_ASTRONOMICAL_SUNRISE_TIME: Final = "astronomical_sunrise_time"
ATTR_API_ASTRONOMICAL_SUNSET_TIME: Final = "astronomical_sunset_time"
ATTR_API_WARNINGS: Final = "warnings"

# Forecast sensors that describe the whole forecast rather than one day of it.
# They would be created once, at day 0, with no day number in their ids.
#
# Empty since the move to the bom.gov.au website API: it dropped the daily
# "now"/"later" block (NEW_API.md §9), which was the only member. The name is
# kept because async_unload_entry and sensor.py still consult it, and because
# leaving it empty is what prunes the orphaned Now/Later entities on reload.
DAY_INDEPENDENT_FORECAST_SENSORS: Final = ()

# Forecast elements BOM only issues for the near days (0-3); it leaves them null
# from day 4 on, so a sensor created for a later day is permanently empty. The
# worded text and fire danger were already limited; UV (index, category, the
# protection times and the derived summary) behaves the same way. Both the
# sensor platform (what it creates) and async_unload_entry (what it keeps on a
# reload) consult this, so an existing later-day UV sensor is pruned on upgrade.
MAX_NEAR_DAYS: Final = 4  # exclusive: days 0, 1, 2, 3
NEAR_DAYS_ONLY_FORECASTS: Final = frozenset(
    {
        ATTR_API_EXTENDED_TEXT,
        ATTR_API_FIRE_DANGER,
        ATTR_API_UV_CATEGORY,
        ATTR_API_UV_MAX_INDEX,
        ATTR_API_UV_START_TIME,
        ATTR_API_UV_END_TIME,
        ATTR_API_UV_FORECAST,
    }
)

# Sensors every entry gets, whatever was selected in the options.
LAST_UPDATED_SENSOR: Final = "last_updated"
WARNINGS_SENSOR: Final = ATTR_API_WARNINGS


# Unique ids. The entities build theirs with these, and async_unload_entry
# builds the same ones to decide which registry entries survive a reload, so
# the two cannot drift apart. The weather entity's unique id is the bare prefix.
#
# Pruning goes by unique id because entity ids are no use for it: they are
# slugified from each entity's name, which carries the weather name rather than
# the prefix, and the user can rename them. Changing any of these orphans every
# existing entity built with it.
def entity_unique_id(entity_prefix: str, key: str) -> str:
    """Return the unique id of a sensor there is one of per entry."""
    return f"{entity_prefix}_{key}"


def forecast_unique_id(entity_prefix: str, day: int, key: str) -> str:
    """Return the unique id of one day's forecast sensor."""
    return f"{entity_prefix}_{day}_{key}"


def warning_unique_id(entity_prefix: str, warning_type: str) -> str:
    """Return the unique id of a warning binary sensor."""
    return f"{entity_prefix}_warning_{warning_type}"


OBSERVATION_SENSOR_TYPES: tuple[SensorEntityDescription, ...] = (
    SensorEntityDescription(
        key=ATTR_API_CONDITION,
        name="Condition",
        icon="mdi:weather-partly-cloudy",
    ),
    # Today's (day 0) forecast rating as a single entity, like the condition
    # sensor; the per-day fire_danger_0..3 forecast sensors are separate.
    SensorEntityDescription(
        key=ATTR_API_FIRE_DANGER,
        name="Fire Danger",
        icon="mdi:fire",
    ),
    SensorEntityDescription(
        key=ATTR_API_DELTA_T,
        name="Delta T",
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        device_class=SensorDeviceClass.TEMPERATURE,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SensorEntityDescription(
        key="dew_point",
        name="Dew Point",
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        device_class=SensorDeviceClass.TEMPERATURE,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SensorEntityDescription(
        key=ATTR_API_GUST_SPEED_KILOMETRE,
        name="Gust Speed km/h",
        native_unit_of_measurement=UnitOfSpeed.KILOMETERS_PER_HOUR,
        device_class=SensorDeviceClass.WIND_SPEED,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SensorEntityDescription(
        key=ATTR_API_GUST_SPEED_KNOT,
        name="Gust Speed kn",
        native_unit_of_measurement=UnitOfSpeed.KNOTS,
        device_class=SensorDeviceClass.WIND_SPEED,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SensorEntityDescription(
        key=ATTR_API_HUMIDITY,
        name="Humidity",
        native_unit_of_measurement=PERCENTAGE,
        device_class=SensorDeviceClass.HUMIDITY,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SensorEntityDescription(
        key=ATTR_API_PRESSURE,
        name="Pressure",
        native_unit_of_measurement=UnitOfPressure.HPA,
        device_class=SensorDeviceClass.ATMOSPHERIC_PRESSURE,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SensorEntityDescription(
        key=ATTR_API_PRESSURE_QNH,
        name="Pressure QNH",
        native_unit_of_measurement=UnitOfPressure.HPA,
        device_class=SensorDeviceClass.ATMOSPHERIC_PRESSURE,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SensorEntityDescription(
        key=ATTR_API_MAX_TEMP,
        name="Todays Observed Maximum Temperature",
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        device_class=SensorDeviceClass.TEMPERATURE,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SensorEntityDescription(
        key=ATTR_API_MIN_TEMP,
        name="Todays Observed Minimum Temperature",
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        device_class=SensorDeviceClass.TEMPERATURE,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SensorEntityDescription(
        key=ATTR_API_RAIN_SINCE_9AM,
        name="Rain Since 9am",
        native_unit_of_measurement=UnitOfLength.MILLIMETERS,
        device_class=SensorDeviceClass.PRECIPITATION,
        state_class=SensorStateClass.TOTAL_INCREASING,
        suggested_display_precision=1,
    ),
    SensorEntityDescription(
        key=ATTR_API_RAIN_SINCE_MIDNIGHT,
        name="Rain Since Midnight",
        native_unit_of_measurement=UnitOfLength.MILLIMETERS,
        device_class=SensorDeviceClass.PRECIPITATION,
        state_class=SensorStateClass.TOTAL_INCREASING,
        suggested_display_precision=1,
    ),
    # Rolling-window totals: they fall back to 0 when rain stops, so MEASUREMENT
    # (not TOTAL_INCREASING, which would read each reset as a meter rollover).
    SensorEntityDescription(
        key=ATTR_API_RAIN_LAST_HOUR,
        name="Rain Last Hour",
        native_unit_of_measurement=UnitOfLength.MILLIMETERS,
        device_class=SensorDeviceClass.PRECIPITATION,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
    ),
    SensorEntityDescription(
        key=ATTR_API_RAIN_LAST_10MIN,
        name="Rain Last 10 Minutes",
        native_unit_of_measurement=UnitOfLength.MILLIMETERS,
        device_class=SensorDeviceClass.PRECIPITATION,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
    ),
    SensorEntityDescription(
        key=ATTR_API_HOURS_UNTIL_RAIN,
        name="Hours Until Rain",
        native_unit_of_measurement=UnitOfTime.HOURS,
        device_class=SensorDeviceClass.DURATION,
        suggested_display_precision=1,
        icon="mdi:weather-cloudy-clock",
    ),
    SensorEntityDescription(
        key=ATTR_API_NEXT_RAIN_AMOUNT,
        name="Next Rain Amount",
        native_unit_of_measurement=UnitOfLength.MILLIMETERS,
        device_class=SensorDeviceClass.PRECIPITATION,
        suggested_display_precision=1,
        icon="mdi:weather-pouring",
    ),
    SensorEntityDescription(
        key=ATTR_API_TEMP,
        name="Current Temperature",
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        device_class=SensorDeviceClass.TEMPERATURE,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SensorEntityDescription(
        key=ATTR_API_TEMP_FEELS_LIKE,
        name="Current Feels Like Temperature",
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        device_class=SensorDeviceClass.TEMPERATURE,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SensorEntityDescription(
        key=ATTR_API_WIND_DIRECTION,
        name="Wind Direction",
        icon="mdi:compass",
    ),
    SensorEntityDescription(
        key=ATTR_API_WIND_SPEED_KILOMETRE,
        name="Wind Speed km/h",
        native_unit_of_measurement=UnitOfSpeed.KILOMETERS_PER_HOUR,
        device_class=SensorDeviceClass.WIND_SPEED,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SensorEntityDescription(
        key=ATTR_API_WIND_SPEED_KNOT,
        name="Wind Speed kn",
        native_unit_of_measurement=UnitOfSpeed.KNOTS,
        device_class=SensorDeviceClass.WIND_SPEED,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    # Instrument-gated (see OBSERVATION_DEFAULT_OFF_SENSORS): listed last, off by default.
    SensorEntityDescription(
        key=ATTR_API_CLOUD_BASE,
        name="Cloud Base",
        native_unit_of_measurement=UnitOfLength.METERS,
        device_class=SensorDeviceClass.DISTANCE,
        state_class=SensorStateClass.MEASUREMENT,
        icon="mdi:weather-cloudy",
    ),
    SensorEntityDescription(
        key=ATTR_API_VISIBILITY,
        name="Visibility",
        native_unit_of_measurement=UnitOfLength.KILOMETERS,
        device_class=SensorDeviceClass.DISTANCE,
        state_class=SensorStateClass.MEASUREMENT,
        icon="mdi:eye",
    ),
)

# Offered but unticked by default. Cloud base and visibility are instrument-gated
# (only a few, mostly airport, stations report them). Rain since 9am is superseded:
# BOM now leads with the since-midnight total, so new installs get that instead.
OBSERVATION_DEFAULT_OFF_SENSORS: Final = frozenset(
    {ATTR_API_CLOUD_BASE, ATTR_API_VISIBILITY, ATTR_API_RAIN_SINCE_9AM}
)

# Default-on forecast sensors: the fields the weather entity's daily forecast
# can't express, plus rain max kept with its min/range. The remainder is off.
FORECAST_DEFAULT_SENSORS: Final = frozenset(
    {
        ATTR_API_SHORT_TEXT,
        ATTR_API_EXTENDED_TEXT,
        ATTR_API_FIRE_DANGER,
        ATTR_API_RAIN_AMOUNT_MIN,
        ATTR_API_RAIN_AMOUNT_MAX,
        ATTR_API_RAIN_AMOUNT_RANGE,
        ATTR_API_UV_CATEGORY,
        ATTR_API_UV_FORECAST,
    }
)

FORECAST_SENSOR_TYPES: tuple[SensorEntityDescription, ...] = (
    # Created by default (see FORECAST_DEFAULT_SENSORS).
    SensorEntityDescription(
        key=ATTR_API_SHORT_TEXT,
        name="Short Summary Forecast",
    ),
    SensorEntityDescription(
        key=ATTR_API_EXTENDED_TEXT,
        name="Extended Forecast",
    ),
    SensorEntityDescription(
        key=ATTR_API_FIRE_DANGER,
        name="Fire Danger",
        icon="mdi:fire",
    ),
    SensorEntityDescription(
        key=ATTR_API_RAIN_AMOUNT_MIN,
        name="Rain Amount Minimum",
        native_unit_of_measurement=UnitOfLength.MILLIMETERS,
        device_class=SensorDeviceClass.PRECIPITATION,
        icon="mdi:weather-rainy",
    ),
    SensorEntityDescription(
        key=ATTR_API_RAIN_AMOUNT_MAX,
        name="Rain Amount Maximum",
        native_unit_of_measurement=UnitOfLength.MILLIMETERS,
        device_class=SensorDeviceClass.PRECIPITATION,
        icon="mdi:weather-rainy",
    ),
    SensorEntityDescription(
        key=ATTR_API_RAIN_AMOUNT_RANGE,
        name="Rain Amount Range",
        icon="mdi:weather-rainy",
    ),
    SensorEntityDescription(
        key=ATTR_API_UV_CATEGORY,
        name="UV Category",
        icon="mdi:weather-sunny-alert",
    ),
    SensorEntityDescription(
        key=ATTR_API_UV_FORECAST,
        name="UV Forecast Summary",
    ),
    # Offered but off by default: covered by the weather or sun entity, or niche.
    SensorEntityDescription(
        key=ATTR_API_UV_START_TIME,
        name="UV Protection Start Time",
        device_class=SensorDeviceClass.TIMESTAMP,
        icon="mdi:clock-start",
    ),
    SensorEntityDescription(
        key=ATTR_API_UV_END_TIME,
        name="UV Protection End Time",
        device_class=SensorDeviceClass.TIMESTAMP,
        icon="mdi:clock-end",
    ),
    SensorEntityDescription(
        key=ATTR_API_ASTRONOMICAL_SUNRISE_TIME,
        name="Sunrise Time",
        device_class=SensorDeviceClass.TIMESTAMP,
        icon="mdi:weather-sunset-up",
    ),
    SensorEntityDescription(
        key=ATTR_API_ASTRONOMICAL_SUNSET_TIME,
        name="Sunset Time",
        device_class=SensorDeviceClass.TIMESTAMP,
        icon="mdi:weather-sunset-down",
    ),
    SensorEntityDescription(
        key=ATTR_API_TEMP_MAX,
        name="Forecast Maximum Temperature",
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        device_class=SensorDeviceClass.TEMPERATURE,
        icon="mdi:thermometer-high",
    ),
    SensorEntityDescription(
        key=ATTR_API_TEMP_MIN,
        name="Forecast Minimum Temperature",
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        device_class=SensorDeviceClass.TEMPERATURE,
        icon="mdi:thermometer-low",
    ),
    SensorEntityDescription(
        key=ATTR_API_RAIN_CHANCE,
        name="Rain Probability",
        native_unit_of_measurement=PERCENTAGE,
        icon="mdi:water-percent",
    ),
    SensorEntityDescription(
        key=ATTR_API_WIND_SPEED_KILOMETRE,
        name="Forecast Wind Speed",
        native_unit_of_measurement=UnitOfSpeed.KILOMETERS_PER_HOUR,
        device_class=SensorDeviceClass.WIND_SPEED,
        state_class=SensorStateClass.MEASUREMENT,
        icon="mdi:weather-windy",
    ),
    SensorEntityDescription(
        key=ATTR_API_WIND_GUST_SPEED_KILOMETRE,
        name="Forecast Wind Gust",
        native_unit_of_measurement=UnitOfSpeed.KILOMETERS_PER_HOUR,
        device_class=SensorDeviceClass.WIND_SPEED,
        state_class=SensorStateClass.MEASUREMENT,
        icon="mdi:weather-windy",
    ),
    SensorEntityDescription(
        key=ATTR_API_WIND_DIRECTION,
        name="Forecast Wind Direction",
        native_unit_of_measurement=DEGREE,
        icon="mdi:compass",
    ),
    SensorEntityDescription(
        key=ATTR_API_UV_MAX_INDEX,
        name="UV Maximum Index",
        icon="mdi:weather-sunny",
    ),
    SensorEntityDescription(
        key=ATTR_API_ICON_DESCRIPTOR,
        name="Icon Descriptor",
    ),
    SensorEntityDescription(
        key=ATTR_API_MDI_ICON,
        name="MDI Icon",
    ),
)

WARNING_SENSOR_TYPES: tuple[SensorEntityDescription, ...] = (
    SensorEntityDescription(
        key=ATTR_API_WARNINGS,
        name="Warnings",
    ),
)

# Warning type mappings for BOM warnings (matching actual BOM API types)
WARNING_TYPES: Final = {
    "flood_watch": {"name": "Flood Watch", "icon": "mdi:home-flood"},
    "flood_warning": {"name": "Flood Warning", "icon": "mdi:home-flood"},
    "sheep_graziers_warning": {"name": "Sheep Graziers Warning", "icon": "mdi:sheep"},
    "severe_thunderstorm_warning": {"name": "Severe Thunderstorm Warning", "icon": "mdi:weather-lightning"},
    "severe_weather_warning": {"name": "Severe Weather Warning", "icon": "mdi:alert"},
    "marine_wind_warning": {"name": "Marine Wind Warning", "icon": "mdi:ferry"},
    "hazardous_surf_warning": {"name": "Hazardous Surf Warning", "icon": "mdi:waves"},
    "heatwave_warning": {"name": "Heatwave Warning", "icon": "mdi:thermometer-alert"},
    "frost_warning": {"name": "Frost Warning", "icon": "mdi:snowflake-alert"},
    "bushwalkers_alert": {"name": "Bushwalkers Alert", "icon": "mdi:hiking"},
    "fire_weather_warning": {"name": "Fire Weather Warning", "icon": "mdi:fire-alert"},
    "tropical_cyclone_warning": {"name": "Tropical Cyclone Warning", "icon": "mdi:weather-hurricane"},
    "road_weather_alert": {"name": "Road Weather Alert", "icon": "mdi:road-variant"},
    "coastal_hazard_warning": {"name": "Coastal Hazard Warning", "icon": "mdi:waves-arrow-up"},
    "coastal_waters_warning": {"name": "Coastal Waters Warning", "icon": "mdi:sail-boat", "default": False},
    "ocean_wind_warning": {"name": "Ocean Wind Warning", "icon": "mdi:weather-windy", "default": False},
    "storm_tide_advice": {"name": "Storm Tide Advice", "icon": "mdi:home-flood", "default": False},
    "significant_meteorological_hazard": {"name": "Significant Meteorological Hazard", "icon": "mdi:alert", "default": False},
    "tsunami_warning": {"name": "Tsunami Warning", "icon": "mdi:tsunami"},
    "aerodrome_warning": {"name": "Aerodrome Warning", "icon": "mdi:airplane-alert", "default": False},
}
