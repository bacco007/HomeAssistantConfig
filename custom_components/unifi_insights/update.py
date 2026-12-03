# Copyright 2026 UniFi Insights contributors
"""Support for UniFi Insights firmware updates."""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING, Any

from homeassistant.components.update import (
    UpdateDeviceClass,
    UpdateEntity,
    UpdateEntityFeature,
)
from homeassistant.core import callback
from homeassistant.helpers.device_registry import CONNECTION_NETWORK_MAC, DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, MANUFACTURER
from .coordinators import UnifiInsightsFacadeCoordinator
from .data_transforms import network_device, owner_available, section_by_site
from .entity import get_field

if TYPE_CHECKING:
    from homeassistant.core import HomeAssistant
    from homeassistant.helpers.entity_platform import AddEntitiesCallback

    from . import UnifiInsightsConfigEntry

_LOGGER = logging.getLogger(__name__)

# Coordinator handles updates centrally
PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant,  # noqa: ARG001
    entry: UnifiInsightsConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up update entities for UniFi Insights integration."""
    coordinator = entry.runtime_data.coordinator
    known_device_keys: set[tuple[str, str]] = set()
    first_setup = True

    @callback
    def async_discover_updates() -> None:
        """Discover and add new update entities."""
        nonlocal first_setup
        devices_by_site = section_by_site(coordinator.data, "devices")
        if devices_by_site is None:
            return

        new_entities: list[UnifiNetworkDeviceUpdate] = []
        for site_id, devices in devices_by_site.items():
            for device_id in devices:
                key = (site_id, device_id)
                if key in known_device_keys:
                    continue
                known_device_keys.add(key)
                new_entities.append(
                    UnifiNetworkDeviceUpdate(
                        coordinator=coordinator,
                        site_id=site_id,
                        device_id=device_id,
                    )
                )

        if new_entities or first_setup:
            _LOGGER.info("Adding %d UniFi update entities", len(new_entities))
            async_add_entities(new_entities)
        first_setup = False

    async_discover_updates()
    entry.async_on_unload(coordinator.async_add_listener(async_discover_updates))


class UnifiNetworkDeviceUpdate(
    CoordinatorEntity[UnifiInsightsFacadeCoordinator], UpdateEntity
):
    """Update entity for UniFi network devices."""

    _attr_has_entity_name = True
    _attr_translation_key = "firmware"
    _attr_device_class = UpdateDeviceClass.FIRMWARE
    _attr_supported_features = UpdateEntityFeature(0)  # No install support for now

    def __init__(
        self,
        coordinator: UnifiInsightsFacadeCoordinator,
        site_id: str,
        device_id: str,
    ) -> None:
        """Initialize the update entity."""
        super().__init__(coordinator)
        self._site_id = site_id
        self._device_id = device_id

        # Get device data
        device_data = network_device(coordinator.data, site_id, device_id) or {}
        device_name = get_field(
            device_data, "name", default=f"UniFi Device {device_id}"
        )
        ip_address = get_field(device_data, "ipAddress", "ip_address", "ip", default="")

        # Set unique ID
        self._attr_unique_id = f"{site_id}_{device_id}_firmware_update"

        # Create device info
        device_info: dict[str, Any] = {
            "identifiers": {(DOMAIN, f"{site_id}_{device_id}")},
            "name": f"{device_name} ({ip_address})" if ip_address else device_name,
            "manufacturer": MANUFACTURER,
            "model": get_field(device_data, "model", default="Unknown Model"),
            "sw_version": get_field(
                device_data, "firmwareVersion", "firmware_version", "version"
            ),
        }

        # Add network connections (only if MAC is not None)
        mac = get_field(device_data, "macAddress", "mac_address", "mac")
        if mac:
            device_info["connections"] = {(CONNECTION_NETWORK_MAC, mac)}

        self._attr_device_info = DeviceInfo(**device_info)  # type: ignore[typeddict-item, unused-ignore]

    @property
    def available(self) -> bool:
        """Return True if entity is available."""
        return owner_available(self.coordinator.data, "device")

    @property
    def _device_data(self) -> dict[str, Any] | None:
        """Return device data."""
        result = network_device(self.coordinator.data, self._site_id, self._device_id)
        return result if isinstance(result, dict) else None

    @property
    def installed_version(self) -> str | None:
        """Return the current firmware version."""
        device_data = self._device_data
        if not device_data:
            return None
        return get_field(device_data, "firmwareVersion", "firmware_version", "version")  # type: ignore[no-any-return]

    @staticmethod
    def _is_firmware_updatable(device_data: dict[str, Any]) -> bool:
        """Return True if the controller flags a firmware update for the device."""
        return bool(
            get_field(
                device_data, "firmwareUpdatable", "firmware_updatable", default=False
            )
        )

    @property
    def latest_version(self) -> str | None:
        """
        Return the latest available firmware version.

        When the controller flags an update without providing a target version,
        returns a fallback marker (`<installed>+update` or `update-available`)
        that differs from `installed_version` so `has_update` decides the state.
        """
        device_data = self._device_data
        if not device_data:
            return None

        # Check if update is available
        if self._is_firmware_updatable(device_data):
            # Try to get the actual available firmware version
            new_version = get_field(
                device_data,
                "upgradeToFirmware",
                "upgrade_to_firmware",
                "availableFirmwareVersion",
                "available_firmware_version",
            )
            if new_version:
                return new_version  # type: ignore[no-any-return]
            # Fallback marker that differs from installed_version; has_update
            # decides the entity state when no target version is reported.
            current = self.installed_version
            if current:
                return f"{current}+update"
            return "update-available"

        # No update available - return current version
        return self.installed_version

    @property
    def has_update(self) -> bool:
        """Return True if an update is available according to the controller."""
        device_data = self._device_data
        if device_data and self._is_firmware_updatable(device_data):
            return True
        return super().has_update

    @property
    def in_progress(self) -> bool:
        """Return if an update is in progress."""
        device_data = self._device_data
        if not device_data:
            return False

        state = get_field(device_data, "state", "status", default="")
        return isinstance(state, str) and state.upper() == "UPGRADING"
