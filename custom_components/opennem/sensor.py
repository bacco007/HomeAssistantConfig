"""OpenNEM generation and measurement sensors."""
from homeassistant.components.sensor import SensorDeviceClass, SensorEntity, SensorStateClass
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import ATTR_ATTRIBUTION, UnitOfPower, UnitOfTemperature
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.device_registry import DeviceEntryType
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from . import OpenNEMDataUpdateCoordinator
from .const import (
    ATTRIBUTION, DEFAULT_FORCE_UPDATE, DEFAULT_ICON, DEFAULT_NAME, DOMAIN,
)

from .fueltech import FUELTECHS

MEASUREMENT_LABELS = {
    **{key: fuel.label for key, fuel in FUELTECHS.items()},
    "fossilfuel": "Fossil generation",
    "renewables": "Renewable generation",
    "genvsdemand": "Generation minus demand",
    "curtailment_solar_utility": "Utility solar curtailment",
    "curtailment_wind": "Wind curtailment",
    "demand": "Demand",
    "price": "Wholesale price",
    "temperature": "Temperature",
    "api_battery_net_power": "API net battery power",
    "api_demand": "API demand",
    "api_flow_imports": "API regional imports",
    "api_flow_exports": "API regional exports",
    "api_net_export": "API regional net export",
    "api_price": "API wholesale price",
    "api_price_min_24h": "API wholesale price minimum (24 hours)",
    "api_price_max_24h": "API wholesale price maximum (24 hours)",
}


ICON_BY_MEASUREMENT = {
    **{key: fuel.icon for key, fuel in FUELTECHS.items()},
    "api_battery_net_power": "mdi:battery",
    "renewables": "mdi:leaf",
    "fossilfuel": "mdi:factory",
    "curtailment_solar_utility": "mdi:solar-panel",
    "curtailment_wind": "mdi:wind-turbine",
    "api_flow_imports": "mdi:arrow-down-bold",
    "api_flow_exports": "mdi:arrow-up-bold",
    "genvsdemand": "mdi:swap-horizontal",
    "api_net_export": "mdi:swap-horizontal",
    "demand": "mdi:flash",
    "api_demand": "mdi:flash",
    "price": "mdi:cash",
    "api_price": "mdi:cash",
    "api_price_min_24h": "mdi:cash",
    "api_price_max_24h": "mdi:cash",
    "temperature": "mdi:thermometer",
}


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    """Register measurements when they first appear in a successful refresh."""
    coordinator = entry.runtime_data
    generation = OpenNEMSensor(coordinator, entry)
    async_add_entities([generation])
    pending = MEASUREMENT_LABELS.copy()

    @callback
    def async_add_new_measurements() -> None:
        if not coordinator.last_update_success:
            return
        present = [key for key in pending if coordinator.data.get(key) is not None]
        if present:
            async_add_entities([
                OpenNEMMeasurementSensor(
                    coordinator, entry, generation.device_info, key, pending.pop(key)
                )
                for key in present
            ])

    entry.async_on_unload(coordinator.async_add_listener(async_add_new_measurements))
    async_add_new_measurements()


class OpenNEMSensor(CoordinatorEntity[OpenNEMDataUpdateCoordinator], SensorEntity):
    """Expose instantaneous generation and its supporting measurements."""

    _attr_force_update = DEFAULT_FORCE_UPDATE
    _attr_icon = DEFAULT_ICON
    _attr_native_unit_of_measurement = UnitOfPower.MEGA_WATT
    _attr_device_class = SensorDeviceClass.POWER
    _attr_state_class = SensorStateClass.MEASUREMENT

    def __init__(self, coordinator: OpenNEMDataUpdateCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator)
        self._attr_name = f"{DEFAULT_NAME} {coordinator.region_name.upper()}"
        self._attr_unique_id = f"{entry.unique_id}_sensor"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name=self._attr_name,
            entry_type=DeviceEntryType.SERVICE,
            configuration_url="https://opennem.org.au/",
            manufacturer="OpenNEM",
            model=coordinator.region_name.upper(),
        )

    @property
    def native_value(self) -> float | None:
        return self.coordinator.data.get("generation")

    @property
    def extra_state_attributes(self) -> dict:
        return {
            ATTR_ATTRIBUTION: ATTRIBUTION,
            "region": self.coordinator.region_name,
            **self.coordinator.data,
        }


class OpenNEMMeasurementSensor(CoordinatorEntity[OpenNEMDataUpdateCoordinator], SensorEntity):
    """Expose a single feed measurement with independent availability."""

    _attr_has_entity_name = True
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_attribution = ATTRIBUTION

    def __init__(
        self, coordinator: OpenNEMDataUpdateCoordinator, entry: ConfigEntry,
        device_info: DeviceInfo, key: str, name: str,
    ) -> None:
        super().__init__(coordinator)
        self._key = key
        self._attr_device_info = device_info
        self._attr_name = name
        self._attr_unique_id = f"{entry.unique_id}_{key}"
        self._attr_icon = ICON_BY_MEASUREMENT[key]
        if key == "price" or key.startswith("api_price"):
            self._attr_native_unit_of_measurement = "AUD/MWh"
        elif key == "temperature":
            self._attr_device_class = SensorDeviceClass.TEMPERATURE
            self._attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS
        else:
            self._attr_device_class = SensorDeviceClass.POWER
            self._attr_native_unit_of_measurement = UnitOfPower.MEGA_WATT

    @property
    def native_value(self) -> float | None:
        return self.coordinator.data.get(self._key)

    @property
    def available(self) -> bool:
        return super().available and self.native_value is not None

    @property
    def extra_state_attributes(self) -> dict:
        snapshot = self.coordinator.data
        attributes = {}
        for field, attribute in (
            ("sample_times", "sample_time"),
            ("sample_ages_seconds", "sample_age_seconds"),
            ("sample_sources", "source"),
        ):
            value = snapshot.get(field, {}).get(self._key)
            if value is not None:
                attributes[attribute] = value
        if fuel := FUELTECHS.get(self._key):
            attributes.update(fueltech_group=fuel.group, renewable=fuel.renewable)
        return attributes
