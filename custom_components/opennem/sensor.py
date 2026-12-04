"""OpenNEM generation and measurement sensors."""
from homeassistant.components.sensor import SensorDeviceClass, SensorEntity, SensorStateClass
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import ATTR_ATTRIBUTION, UnitOfPower, UnitOfTemperature
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceEntryType
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from . import OpenNEMDataUpdateCoordinator
from .const import (
    ATTRIBUTION, DEFAULT_FORCE_UPDATE, DEFAULT_ICON, DEFAULT_NAME, DOMAIN,
    ENRICHMENT_REGIONS,
)
from .parser import POWER

POWER_LABELS = {
    "aggregator_vpp": "Aggregator (VPP)",
    "aggregator_dr": "Aggregator (DR)",
    "solar_thermal": "Solar (Thermal)",
    "wind_offshore": "Offshore wind",
    "fossilfuel": "Fossil generation",
    "renewables": "Renewable generation",
    "genvsdemand": "Generation minus demand",
    "curtailment_solar_utility": "Utility solar curtailment",
    "curtailment_wind": "Wind curtailment",
    "solar_utility": "Utility solar",
    "solar_rooftop": "Rooftop solar",
}
API_LABELS = {
    "api_battery_net_power": "API net battery power",
    "api_demand": "API demand",
    "api_flow_imports": "API regional imports",
    "api_flow_exports": "API regional exports",
    "api_net_export": "API regional net export",
    "api_price": "API wholesale price",
    "api_price_min_24h": "API wholesale price minimum (24 hours)",
    "api_price_max_24h": "API wholesale price maximum (24 hours)",
}


MEASUREMENT_ICONS = {
    "mdi:battery-charging": ("battery_charging",),
    "mdi:battery-minus": ("battery_discharging",),
    "mdi:battery": ("battery", "api_battery_net_power"),
    "mdi:leaf": ("bioenergy_biogas", "bioenergy_biomass", "renewables"),
    "mdi:factory": ("coal_black", "coal_brown", "fossilfuel"),
    "mdi:oil": ("distillate",),
    "mdi:fire": ("gas_ccgt", "gas_ocgt", "gas_recip", "gas_steam", "gas_wcmg"),
    "mdi:water": ("hydro",),
    "mdi:pump": ("pumps",),
    "mdi:solar-panel": ("solar_rooftop", "solar_thermal", "solar_utility", "curtailment_solar_utility"),
    "mdi:wind-turbine": ("wind", "wind_offshore", "curtailment_wind"),
    "mdi:atom": ("nuclear",),
    "mdi:power-plug": ("aggregator_vpp", "aggregator_dr"),
    "mdi:arrow-down-bold": ("imports", "api_flow_imports"),
    "mdi:arrow-up-bold": ("exports", "api_flow_exports"),
    "mdi:swap-horizontal": ("interconnector", "genvsdemand", "api_net_export"),
    "mdi:flash": ("demand", "api_demand"),
    "mdi:cash": ("price", "api_price", "api_price_min_24h", "api_price_max_24h"),
    "mdi:thermometer": ("temperature",),
}
ICON_BY_MEASUREMENT = {
    key: icon for icon, keys in MEASUREMENT_ICONS.items() for key in keys
}


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    """Register sensors once so late-arriving metrics can become available."""
    coordinator = entry.runtime_data
    region = coordinator.region_name
    labels = {key: key.replace("_", " ").capitalize() for key in sorted(POWER)}
    labels.update(POWER_LABELS)
    if region != "au":
        labels.update(demand="Demand", price="Wholesale price")
    if region in {"au", "wa"}:
        labels.pop("genvsdemand")
        labels.pop("curtailment_solar_utility")
        labels.pop("curtailment_wind")
    else:
        labels["temperature"] = "Temperature"
    if region in ENRICHMENT_REGIONS:
        labels.update(API_LABELS)

    generation = OpenNEMSensor(coordinator, entry)
    async_add_entities([
        generation,
        *(
            OpenNEMMeasurementSensor(coordinator, entry, generation.device_info, key, name)
            for key, name in labels.items()
        ),
    ])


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
        sample_time = self.coordinator.data.get("sample_times", {}).get(self._key)
        return {"sample_time": sample_time} if sample_time else {}
