"""Constants for Solar Illuminance integration."""

from datetime import timedelta
from enum import StrEnum

DOMAIN = "solar_illuminance"
DEFAULT_NAME = "Solar"
MIN_SCAN_INTERVAL_MIN = 0.5
DEFAULT_SCAN_INTERVAL_MIN = 5
DEFAULT_FALLBACK = 10
# How long a weather data source can be unavailable before there's a repair.
ISSUE_AFTER = timedelta(hours=1)
# lx per W/m²
LUX_PER_WPSM = 120

CONF_FALLBACK = "fallback"
CONF_WEATHER_ADJUSTMENT = "weather_adjustment"


class WeatherAdjustment(StrEnum):
    """How to use a weather entity's data."""

    CONDITIONS_AND_CLOUD_COVERAGE = "conditions_and_cloud_coverage"
    CONDITIONS_ONLY = "conditions_only"


DEFAULT_WEATHER_ADJUSTMENT = WeatherAdjustment.CONDITIONS_AND_CLOUD_COVERAGE
