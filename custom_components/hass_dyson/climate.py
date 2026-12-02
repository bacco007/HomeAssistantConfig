"""Climate platform for Dyson integration."""

from __future__ import annotations

import logging
from typing import Any

from homeassistant.components.climate import ClimateEntity
from homeassistant.components.climate.const import (
    FAN_DIFFUSE,
    FAN_FOCUS,
    ClimateEntityFeature,
    HVACAction,
    HVACMode,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import ATTR_TEMPERATURE
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import (
    DOMAIN,
    HEATER_TEMPERATURE_SETTINGS,
    decikelvin_to_target_units,
    decikelvin_to_units,
    units_to_decikelvin,
)
from .coordinator import DysonDataUpdateCoordinator
from .device_utils import humidifier_target_humidity
from .entity import DysonEntity
from .repairs import async_watch_temperature_unit

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Dyson climate platform."""
    coordinator: DysonDataUpdateCoordinator = hass.data[DOMAIN][config_entry.entry_id]

    entities = []

    # Add climate entity for devices with heating or humidifier capability
    device_capabilities = coordinator.device_capabilities
    if "Heating" in device_capabilities or "Humidifier" in device_capabilities:
        entities.append(DysonClimateEntity(coordinator))

    async_add_entities(entities, True)
    if entities:
        async_watch_temperature_unit(hass, config_entry)


class DysonClimateEntity(DysonEntity, ClimateEntity):  # type: ignore[misc]
    """Climate entity for Dyson heating devices."""

    coordinator: DysonDataUpdateCoordinator

    _attr_native_current_temperature: float | None = None
    _attr_native_target_temperature: float | None = None

    @property
    def native_temperature_unit(self) -> str:
        """Return the unit the device values are in."""
        return self._attr_native_temperature_unit

    @property
    def native_current_temperature(self) -> float | None:
        """Return the current temperature in the native unit."""
        return self._attr_native_current_temperature

    @property
    def native_target_temperature(self) -> float | None:
        """Return the target temperature in the native unit."""
        return self._attr_native_target_temperature

    # TODO: Remove once the minimum Home Assistant version is 2026.11.0.
    # Older versions only read these names. A class providing both the old and
    # the native_ member does not trigger the deprecation warning of 2026.11.
    @property  # type: ignore[misc]
    def temperature_unit(self) -> str:
        """Return the unit of measurement."""
        return self.native_temperature_unit

    @property  # type: ignore[misc]
    def current_temperature(self) -> float | None:
        """Return the current temperature."""
        return self.native_current_temperature

    @property  # type: ignore[misc]
    def target_temperature(self) -> float | None:
        """Return the temperature we try to reach."""
        return self.native_target_temperature

    def __init__(self, coordinator: DysonDataUpdateCoordinator) -> None:
        """Initialize the climate entity."""
        super().__init__(coordinator)
        self._attr_unique_id = f"{coordinator.serial_number}_climate"
        self._attr_name = None  # Use device name from device_info
        self._attr_icon = "mdi:thermostat"
        self._attr_translation_key = "dyson_climate"

        # Check device capabilities for feature support
        device_capabilities = coordinator.device_capabilities
        has_heating = "Heating" in device_capabilities
        has_humidifier = "Humidifier" in device_capabilities
        has_focus_mode = "FocusMode" in device_capabilities

        # Climate features
        supported_features = (
            ClimateEntityFeature.TURN_ON | ClimateEntityFeature.TURN_OFF
        )

        if has_heating:
            supported_features |= ClimateEntityFeature.TARGET_TEMPERATURE

        if has_humidifier:
            supported_features |= ClimateEntityFeature.TARGET_HUMIDITY

        if has_focus_mode:
            supported_features |= ClimateEntityFeature.FAN_MODE
            self._attr_fan_modes = [FAN_FOCUS, FAN_DIFFUSE]
            self._attr_fan_mode = (
                FAN_FOCUS  # default; updated in _handle_coordinator_update
            )

        self._attr_supported_features = supported_features

        # Temperature settings
        self._attr_native_temperature_unit = (
            coordinator.hass.config.units.temperature_unit
        )
        self._attr_target_temperature_step = 1
        (
            self._attr_min_temp,
            self._attr_max_temp,
            self._default_target_temperature,
        ) = HEATER_TEMPERATURE_SETTINGS[self._attr_native_temperature_unit]

        # Humidity settings
        self._attr_min_humidity = 30
        self._attr_max_humidity = 50  # Based on humt range 0030-0050
        self._attr_target_humidity_step = 1

        # HVAC modes based on device capabilities
        hvac_modes = [HVACMode.OFF, HVACMode.FAN_ONLY]

        if has_heating:
            hvac_modes.append(HVACMode.HEAT)

        # Note: humidification is controlled via the separate humidifier entity.
        # DRY mode is intentionally excluded — it means dehumidification in HA,
        # which is the opposite of what this device does.

        self._attr_hvac_modes = hvac_modes

        # Initialize HVAC mode to OFF (will be updated in _handle_coordinator_update)
        self._attr_hvac_mode = HVACMode.OFF
        self._attr_hvac_action = HVACAction.OFF

    def _handle_coordinator_update(self) -> None:
        """Handle updated data from the coordinator."""
        if not self.coordinator.device:
            return

        device_data = self.coordinator.data.get("product-state", {})

        self._update_temperatures(device_data)
        self._update_humidity(device_data)
        self._update_hvac_mode(device_data)
        self._update_hvac_action(device_data)
        self._update_fan_mode(device_data)

        super()._handle_coordinator_update()

    def _update_temperatures(self, device_data: dict[str, Any]) -> None:
        """Update current and target temperatures from device data."""
        if not self.coordinator.device:
            return

        # Current temperature from environmental data (same source as temperature sensor)
        environmental_data = self.coordinator.data.get("environmental-data", {})
        current_temp = environmental_data.get("tact")

        if current_temp is not None and current_temp != "OFF":
            try:
                # Dyson reports temperature in Kelvin * 10 (e.g., "2977" = 297.7K)
                if float(current_temp) > 0:
                    self._attr_native_current_temperature = round(
                        decikelvin_to_units(
                            float(current_temp), self._attr_native_temperature_unit
                        ),
                        1,
                    )
                else:
                    self._attr_native_current_temperature = None
            except ValueError, TypeError:
                self._attr_native_current_temperature = None
        else:
            self._attr_native_current_temperature = None

        # Target temperature
        target_temp = self.coordinator.device.get_state_value(
            device_data, "hmax", "0000"
        )
        try:
            if int(target_temp) > 0:
                # Convert straight from Dyson's wire format to the entity's unit,
                # then snap to the advertised one-degree step.
                self._attr_native_target_temperature = decikelvin_to_target_units(
                    int(target_temp), self._attr_native_temperature_unit
                )
            else:
                self._attr_native_target_temperature = self._default_target_temperature
        except ValueError, TypeError:
            self._attr_native_target_temperature = self._default_target_temperature

    def _update_humidity(self, device_data: dict[str, Any]) -> None:
        """Update current and target humidity from humidifier entity (compatibility layer)."""
        if (
            not self.coordinator.device
            or "Humidifier" not in self.coordinator.device_capabilities
        ):
            return

        # Get humidity values from humidifier entity through coordinator
        # This provides a compatibility layer for automations expecting climate humidity
        humidifier_entity_id = f"humidifier.{self.coordinator.serial_number.lower().replace('-', '_')}_humidifier"

        try:
            # Try to get state from humidifier entity if it exists
            if self.hass and hasattr(self.hass, "states"):
                humidifier_state = self.hass.states.get(humidifier_entity_id)
                if humidifier_state:
                    # Get current humidity from humidifier entity
                    current_humidity = humidifier_state.attributes.get(
                        "current_humidity"
                    )
                    if current_humidity is not None:
                        self._attr_current_humidity = int(current_humidity)
                    else:
                        self._attr_current_humidity = None

                    # Get target humidity from humidifier entity
                    target_humidity = humidifier_state.attributes.get("humidity")
                    if target_humidity is not None:
                        self._attr_target_humidity = int(target_humidity)
                    else:
                        self._attr_target_humidity = 40  # Default to 40%
                    return
        except (ValueError, TypeError, AttributeError) as err:
            _LOGGER.debug(
                "Could not get humidity from humidifier entity %s: %s",
                humidifier_entity_id,
                err,
            )

        # Fallback to direct device data if humidifier entity not available yet
        current_humidity = self.coordinator.device.get_state_value(
            device_data, "humi", "0000"
        )
        try:
            humidity_percent = int(current_humidity)
            if current_humidity != "0000" and humidity_percent > 0:
                self._attr_current_humidity = humidity_percent
            else:
                self._attr_current_humidity = None
        except ValueError, TypeError:
            self._attr_current_humidity = None

        # Same target as the humidifier entity: rect in auto mode, humt otherwise
        target_humidity = humidifier_target_humidity(device_data)
        self._attr_target_humidity = 40 if target_humidity is None else target_humidity

    def _update_fan_mode(self, device_data: dict[str, Any]) -> None:
        """Update focus/diffuse fan mode from device data (FocusMode-capable devices only)."""
        if (
            not self.coordinator.device
            or "FocusMode" not in self.coordinator.device_capabilities
        ):
            return

        ffoc = self.coordinator.device.get_state_value(device_data, "ffoc", "ON")
        self._attr_fan_mode = FAN_FOCUS if ffoc == "ON" else FAN_DIFFUSE

    def _update_hvac_mode(self, device_data: dict[str, Any]) -> None:
        """Update HVAC mode from device data."""
        if not self.coordinator.device:
            return

        device_capabilities = self.coordinator.device_capabilities
        # Use device fan_power property which handles fpwr/fnst fallback properly
        fan_power_state = self.coordinator.device.fan_power
        fan_power = "ON" if fan_power_state else "OFF"

        # Check heating mode if device supports heating
        heating_mode = "OFF"
        if "Heating" in device_capabilities:
            heating_mode = self.coordinator.device.get_state_value(
                device_data, "hmod", "OFF"
            )

        # Check humidifier modes if device supports humidification
        humidity_enabled = "OFF"
        humidity_auto = "OFF"
        if "Humidifier" in device_capabilities:
            humidity_enabled = self.coordinator.device.get_state_value(
                device_data, "hume", "OFF"
            )
            humidity_auto = self.coordinator.device.get_state_value(
                device_data, "haut", "OFF"
            )

        # Only set to OFF if we're certain the fan power is actually OFF
        if fan_power == "OFF":
            self._attr_hvac_mode = HVACMode.OFF
        elif heating_mode == "HEAT":
            self._attr_hvac_mode = HVACMode.HEAT
        elif humidity_enabled == "HUMD" or humidity_auto == "ON":
            # Humidification is active: the fan is running for air circulation.
            # Report FAN_ONLY — DRY would mean dehumidification, which is the opposite.
            # Humidification state is accurately represented by the humidifier entity.
            self._attr_hvac_mode = HVACMode.FAN_ONLY
        elif fan_power == "ON":
            # Fan is on - determine the specific mode based on heating state
            if heating_mode == "OFF":
                self._attr_hvac_mode = HVACMode.FAN_ONLY
            else:
                # Fan is on but heating mode is unclear - default to FAN_ONLY to avoid OFF
                _LOGGER.debug(
                    "Climate %s: Fan power ON but heating mode unclear (%s), defaulting to FAN_ONLY",
                    self.coordinator.serial_number,
                    heating_mode,
                )
                self._attr_hvac_mode = HVACMode.FAN_ONLY
        else:
            # State is unclear - preserve current mode to avoid flickering
            _LOGGER.debug(
                "Climate %s: Device state unclear (fpwr=%s, hmod=%s), preserving current HVAC mode (%s)",
                self.coordinator.serial_number,
                fan_power,
                heating_mode,
                self._attr_hvac_mode,
            )
            # Don't change self._attr_hvac_mode - keep existing state

    def _update_hvac_action(self, device_data: dict[str, Any]) -> None:
        """Update HVAC action based on current heating/cooling/humidifying status."""
        if not self.coordinator.device:
            return

        device_capabilities = self.coordinator.device_capabilities

        # Check device status
        heating_status = self.coordinator.device.get_state_value(
            device_data, "hsta", "OFF"
        )
        # Use device fan_power property which handles fpwr/fnst fallback properly
        fan_power_state = self.coordinator.device.fan_power
        fan_power = "ON" if fan_power_state else "OFF"
        hvac_mode = getattr(self, "_attr_hvac_mode", HVACMode.OFF)

        # Check humidifier status if supported
        humidity_enabled = "OFF"
        humidity_auto = "OFF"
        if "Humidifier" in device_capabilities:
            humidity_enabled = self.coordinator.device.get_state_value(
                device_data, "hume", "OFF"
            )
            humidity_auto = self.coordinator.device.get_state_value(
                device_data, "haut", "OFF"
            )

        if hvac_mode == HVACMode.OFF:
            self._attr_hvac_action = HVACAction.OFF
        elif heating_status == "HEAT":
            self._attr_hvac_action = HVACAction.HEATING
        elif fan_power == "ON" and (
            humidity_enabled == "HUMD" or humidity_auto == "ON"
        ):
            # Humidification is active: the fan is running. Report FAN, not DRYING.
            # DRYING means dehumidification in HA — the opposite of what is happening.
            self._attr_hvac_action = HVACAction.FAN
        elif hvac_mode == HVACMode.FAN_ONLY and fan_power == "ON":
            # Device is in fan-only mode with fan running
            self._attr_hvac_action = HVACAction.FAN
        else:
            # Device is on but not actively heating, cooling, or humidifying
            self._attr_hvac_action = HVACAction.IDLE

    async def async_set_hvac_mode(self, hvac_mode: HVACMode) -> None:
        """Set new target hvac mode - Heat, Fan Only, Dry (humidifier), or Off."""
        if not self.coordinator.device:
            return

        device_capabilities = self.coordinator.device_capabilities

        try:
            if hvac_mode == HVACMode.OFF:
                # Turn off fan power and all modes
                await self.coordinator.device.set_fan_power(False)
                if "Heating" in device_capabilities:
                    await self.coordinator.device.set_heating_mode("OFF")
                if "Humidifier" in device_capabilities:
                    # Control humidifier entity through Home Assistant service
                    humidifier_entity_id = f"humidifier.{self.coordinator.serial_number.lower().replace('-', '_')}_humidifier"
                    try:
                        await self.hass.services.async_call(
                            "humidifier",
                            "turn_off",
                            {"entity_id": humidifier_entity_id},
                            blocking=True,
                        )
                        _LOGGER.debug(
                            "Turned off humidifier entity %s via climate control",
                            humidifier_entity_id,
                        )
                    except Exception as err:
                        _LOGGER.warning(
                            "Could not control humidifier entity %s, falling back to direct device control: %s",
                            humidifier_entity_id,
                            err,
                        )
                        # Fallback to direct device control if humidifier entity not available
                        await self.coordinator.device.set_humidifier_mode(False)

            elif hvac_mode == HVACMode.HEAT and "Heating" in device_capabilities:
                # Enable heating mode using device methods
                await self.coordinator.device.set_fan_power(True)
                await self.coordinator.device.set_heating_mode("HEAT")
                if "Humidifier" in device_capabilities:
                    await self.coordinator.device.set_humidifier_mode(False)

            elif hvac_mode == HVACMode.FAN_ONLY:
                # Enable fan only
                await self.coordinator.device.set_fan_power(True)
                if "Heating" in device_capabilities:
                    await self.coordinator.device.set_heating_mode("OFF")
                if "Humidifier" in device_capabilities:
                    # Control humidifier entity through Home Assistant service
                    humidifier_entity_id = f"humidifier.{self.coordinator.serial_number.lower().replace('-', '_')}_humidifier"
                    try:
                        await self.hass.services.async_call(
                            "humidifier",
                            "turn_off",
                            {"entity_id": humidifier_entity_id},
                            blocking=True,
                        )
                        _LOGGER.debug(
                            "Turned off humidifier entity %s via climate control",
                            humidifier_entity_id,
                        )
                    except Exception as err:
                        _LOGGER.warning(
                            "Could not control humidifier entity %s, falling back to direct device control: %s",
                            humidifier_entity_id,
                            err,
                        )
                        # Fallback to direct device control if humidifier entity not available
                        await self.coordinator.device.set_humidifier_mode(False)

            else:
                supported_modes = [mode.value for mode in self._attr_hvac_modes]
                _LOGGER.warning(
                    "Unsupported HVAC mode '%s' for %s. Supported modes: %s.",
                    hvac_mode,
                    self.coordinator.serial_number,
                    supported_modes,
                )
                return

            # Update local state immediately for responsive UI
            self._attr_hvac_mode = hvac_mode
            self.async_write_ha_state()

            _LOGGER.debug(
                "Set HVAC mode to %s for %s", hvac_mode, self.coordinator.serial_number
            )
        except (ConnectionError, TimeoutError) as err:
            _LOGGER.error(
                "Communication error setting HVAC mode '%s' for %s: %s",
                hvac_mode,
                self.coordinator.serial_number,
                err,
            )
        except (ValueError, KeyError) as err:
            _LOGGER.error(
                "Invalid HVAC mode '%s' for %s: %s",
                hvac_mode,
                self.coordinator.serial_number,
                err,
            )
        except Exception as err:
            _LOGGER.error(
                "Unexpected error setting HVAC mode '%s' for %s: %s",
                hvac_mode,
                self.coordinator.serial_number,
                err,
            )

    async def async_set_temperature(self, **kwargs: Any) -> None:
        """Set new target temperature."""
        if not self.coordinator.device:
            return

        temperature = kwargs.get(ATTR_TEMPERATURE)
        if temperature is None:
            return

        try:
            # Call the device method directly
            await self.coordinator.device.set_target_temperature(
                temperature, self._attr_native_temperature_unit
            )

            # Update local state immediately for responsive UI
            self._attr_native_target_temperature = temperature
            self.async_write_ha_state()

            _LOGGER.debug(
                "Set target temperature to %s%s for %s",
                temperature,
                self._attr_native_temperature_unit,
                self.coordinator.serial_number,
            )
        except (ConnectionError, TimeoutError) as err:
            _LOGGER.error(
                "Communication error setting temperature to %s%s for %s: %s",
                temperature,
                self._attr_native_temperature_unit,
                self.coordinator.serial_number,
                err,
            )
        except ValueError as err:
            _LOGGER.error(
                "Invalid temperature value %s%s for %s: %s",
                temperature,
                self._attr_native_temperature_unit,
                self.coordinator.serial_number,
                err,
            )
        except Exception as err:
            _LOGGER.error(
                "Unexpected error setting temperature to %s%s for %s: %s",
                temperature,
                self._attr_native_temperature_unit,
                self.coordinator.serial_number,
                err,
            )

    async def async_set_humidity(self, humidity: int) -> None:
        """Set new target humidity through humidifier entity (compatibility layer)."""
        if (
            not self.coordinator.device
            or "Humidifier" not in self.coordinator.device_capabilities
        ):
            return

        try:
            # Control humidifier entity through Home Assistant service
            humidifier_entity_id = f"humidifier.{self.coordinator.serial_number.lower().replace('-', '_')}_humidifier"
            try:
                await self.hass.services.async_call(
                    "humidifier",
                    "set_humidity",
                    {"entity_id": humidifier_entity_id, "humidity": humidity},
                    blocking=True,
                )
                _LOGGER.debug(
                    "Set humidity to %s%% via humidifier entity %s",
                    humidity,
                    humidifier_entity_id,
                )
            except Exception as err:
                _LOGGER.warning(
                    "Could not control humidifier entity %s, falling back to direct device control: %s",
                    humidifier_entity_id,
                    err,
                )
                # Fallback to direct device control if humidifier entity not available
                await self.coordinator.device.set_target_humidity(humidity)

            # Update local state immediately for responsive UI
            self._attr_target_humidity = int(humidity)
            self.async_write_ha_state()

            _LOGGER.debug(
                "Set target humidity to %s%% for %s",
                humidity,
                self.coordinator.serial_number,
            )
        except (ConnectionError, TimeoutError) as err:
            _LOGGER.error(
                "Communication error setting humidity to %s%% for %s: %s",
                humidity,
                self.coordinator.serial_number,
                err,
            )
        except ValueError as err:
            _LOGGER.error(
                "Invalid humidity value %s%% for %s: %s",
                humidity,
                self.coordinator.serial_number,
                err,
            )
        except Exception as err:
            _LOGGER.error(
                "Unexpected error setting humidity to %s%% for %s: %s",
                humidity,
                self.coordinator.serial_number,
                err,
            )

    async def async_set_fan_mode(self, fan_mode: str) -> None:
        """Set focus or diffuse airflow mode (FocusMode-capable devices only)."""
        if (
            not self.coordinator.device
            or "FocusMode" not in self.coordinator.device_capabilities
        ):
            return

        try:
            enabled = fan_mode == FAN_FOCUS
            await self.coordinator.device.set_focus_mode(enabled)

            self._attr_fan_mode = fan_mode
            self.async_write_ha_state()

            _LOGGER.debug(
                "Set fan mode to %s for %s",
                fan_mode,
                self.coordinator.serial_number,
            )
        except (ConnectionError, TimeoutError) as err:
            _LOGGER.error(
                "Communication error setting fan mode '%s' for %s: %s",
                fan_mode,
                self.coordinator.serial_number,
                err,
            )
        except Exception as err:
            _LOGGER.error(
                "Unexpected error setting fan mode '%s' for %s: %s",
                fan_mode,
                self.coordinator.serial_number,
                err,
            )

    async def async_turn_on(self) -> None:
        device_capabilities = self.coordinator.device_capabilities

        if "Heating" in device_capabilities:
            await self.async_set_hvac_mode(HVACMode.HEAT)
        else:
            _LOGGER.warning(
                "No supported climate modes available for %s",
                self.coordinator.serial_number,
            )

    async def async_turn_off(self) -> None:
        """Turn the entity off."""
        await self.async_set_hvac_mode(HVACMode.OFF)

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        """Return climate-specific state attributes for scene support."""
        if not self.coordinator.device:
            return None

        attributes = {}
        product_state = self.coordinator.data.get("product-state", {})

        # Core climate properties for scene support
        target_temp: float | None = self._attr_native_target_temperature
        hvac_mode: HVACMode | None = self._attr_hvac_mode

        attributes["temperature_unit"] = self._attr_native_temperature_unit
        attributes["target_temperature"] = target_temp  # type: ignore[assignment]
        attributes["hvac_mode"] = hvac_mode  # type: ignore[assignment]

        # Device state properties for climate control
        fan_power = self.coordinator.device.get_state_value(
            product_state, "fpwr", "OFF"
        )

        device_capabilities = self.coordinator.device_capabilities

        # Heating attributes (if supported)
        if "Heating" in device_capabilities:
            heating_mode = self.coordinator.device.get_state_value(
                product_state, "hmod", "OFF"
            )
            heating_status = self.coordinator.device.get_state_value(
                product_state, "hsta", "OFF"
            )
            attributes["heating_mode"] = heating_mode  # type: ignore[assignment]
            attributes["heating_status"] = heating_status  # type: ignore[assignment]

        # Humidity attributes (if supported)
        if "Humidifier" in device_capabilities:
            humidity_enabled = self.coordinator.device.get_state_value(
                product_state, "hume", "OFF"
            )
            humidity_auto = self.coordinator.device.get_state_value(
                product_state, "haut", "OFF"
            )
            current_humidity = self.coordinator.device.get_state_value(
                product_state, "humi", "0000"
            )

            attributes["humidity_enabled"] = humidity_enabled  # type: ignore[assignment]
            attributes["humidity_auto"] = humidity_auto  # type: ignore[assignment]
            attributes["current_humidity_raw"] = current_humidity  # type: ignore[assignment]

        attributes["fan_power"] = fan_power  # type: ignore[assignment]

        # Target temperature in Kelvin for device commands
        if target_temp is not None:
            temp_kelvin: int = units_to_decikelvin(
                target_temp, self._attr_native_temperature_unit
            )
            kelvin_str: str = f"{temp_kelvin:04d}"
            attributes["target_temperature_kelvin"] = kelvin_str  # type: ignore[assignment]

        # Target humidity for device commands
        target_humidity = self._attr_target_humidity
        if target_humidity is not None and "Humidifier" in device_capabilities:
            humidity_int = int(target_humidity)
            humidity_str: str = f"{humidity_int:04d}"
            attributes["target_humidity"] = humidity_int  # type: ignore[assignment]
            attributes["target_humidity_formatted"] = humidity_str  # type: ignore[assignment]

        return attributes
