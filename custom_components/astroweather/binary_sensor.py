"""Support for the AstroWeather binary sensors."""

import logging

from homeassistant.components.binary_sensor import BinarySensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo

from .const import CONF_LOCATION_NAME, DEFAULT_LOCATION_NAME, DOMAIN, MANUFACTURER, VERSION
from .entity import AstroWeatherEntity

SENSOR_NAME = 0
SENSOR_UNIT = 1
SENSOR_ICON = 2
SENSOR_DEVICE_CLASS = 3

_LOGGER = logging.getLogger(__name__)

# Sensor types are defined like: Name, Unit Type, icon, device class
SENSOR_TYPES = {
    "deep_sky_view": ["Deep Sky View", None, "mdi:weather-night", None],
    "deep_sky_darkness_moon_rises": [
        "Moon rises during darkness",
        None,
        "mdi:arrow-up-circle-outline",
        None,
    ],
    "deep_sky_darkness_moon_sets": [
        "Moon sets during darkness",
        None,
        "mdi:arrow-down-circle-outline",
        None,
    ],
    "deep_sky_darkness_moon_always_up": [
        "Moon always up during darkness",
        None,
        "mdi:arrow-up-bold-circle-outline",
        None,
    ],
    "deep_sky_darkness_moon_always_down": [
        "Moon always down during darkness",
        None,
        "mdi:arrow-down-bold-circle-outline",
        None,
    ],
    "imaging_window_active": [
        "Imaging Window Active",
        None,
        "mdi:telescope",
        None,
    ],
    "dew_risk": [
        "Dew Risk",
        None,
        "mdi:water-alert",
        None,
    ],
    "gfs_supplementary_data": [
        "GFS Supplementary Data",
        None,
        "mdi:satellite-uplink",
        None,
    ],
}

# Binary sensors with translated states in strings.json (entity.binary_sensor.<key>)
TRANSLATED_SENSORS = ("gfs_supplementary_data",)


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities) -> None:
    """Set up the AstroWeather binary sensor platform."""
    _LOGGER.info("Set up AstroWeather binary sensor platform")

    fcst_coordinator = hass.data[DOMAIN][entry.entry_id]["fcst_coordinator"]
    if not fcst_coordinator.data:
        return False

    coordinator = hass.data[DOMAIN][entry.entry_id]["coordinator"]
    if not coordinator.data:
        return False

    astroweather = hass.data[DOMAIN][entry.entry_id]["aw"]
    if not astroweather:
        return False

    sensors = []
    for sensor in SENSOR_TYPES:
        sensors.append(AstroWeatherBinarySensor(coordinator, entry.data, sensor, fcst_coordinator, entry))

    async_add_entities(sensors, True)
    return True


class AstroWeatherBinarySensor(AstroWeatherEntity, BinarySensorEntity):
    """Implementation of a AstroWeather Weatherflow Binary Sensor."""

    def __init__(self, coordinator, entries, sensor, fcst_coordinator, entry) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator, entries, sensor, fcst_coordinator, entry.entry_id)
        self._sensor = sensor
        self._device_class = SENSOR_TYPES[self._sensor][SENSOR_DEVICE_CLASS]

        self._location_name = entries.get(CONF_LOCATION_NAME, DEFAULT_LOCATION_NAME)
        self._sensor_name = SENSOR_TYPES[self._sensor][SENSOR_NAME]
        self._attr_unique_id = f"{entry.entry_id}_{DOMAIN.lower()}_{self._sensor_name.lower().replace(' ', '_')}"
        self._unique_id = f"{entry.entry_id}_{DOMAIN.lower()}"
        self._name = f"{DOMAIN.capitalize()} {self._location_name} {self._sensor_name}"

        if self._sensor in TRANSLATED_SENSORS:
            self._attr_translation_key = self._sensor

    @property
    def name(self):
        """Return the name of the sensor."""
        return self._name

    @property
    def is_on(self):
        """Return the state of the sensor."""
        return getattr(self.coordinator.data[0], self._sensor) is True

    @property
    def icon(self):
        """Icon to use in the frontend."""
        return SENSOR_TYPES[self._sensor][SENSOR_ICON]

    @property
    def device_info(self) -> DeviceInfo:
        """Return the device info."""
        return DeviceInfo(
            identifiers={(DOMAIN, self._unique_id)},
            name=f"{MANUFACTURER} {self._location_name}",
            manufacturer=MANUFACTURER,
            sw_version=VERSION,
        )
