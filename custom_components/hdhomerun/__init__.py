"""The HDHomerun integration."""

# region #-- imports --#
from __future__ import annotations

import logging
from datetime import timedelta
from typing import Any

import homeassistant.helpers.device_registry as dr
import homeassistant.helpers.entity_registry as er
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_SCAN_INTERVAL, MAJOR_VERSION, MINOR_VERSION
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.entity import EntityDescription
from homeassistant.helpers.update_coordinator import (
    CoordinatorEntity,
    DataUpdateCoordinator,
    UpdateFailed,
)
from homeassistant.util import slugify

from .const import (
    CONF_DATA_COORDINATOR_GENERAL,
    CONF_DATA_COORDINATOR_TUNER_STATUS,
    CONF_DISCOVERY_MODE,
    CONF_HOST,
    CONF_SCAN_INTERVAL_TUNER_STATUS,
    DEF_DISCOVERY_MODE,
    DEF_SCAN_INTERVAL_SECS,
    DEF_SCAN_INTERVAL_TUNER_STATUS_SECS,
    DOMAIN,
    PLATFORMS,
)
from .logger import Logger
from .pyhdhr.const import DiscoverMode
from .pyhdhr.discover import DEF_BROADCAST_ADDRESS, Discover, HDHomeRunDevice

# endregion

_LOGGER = logging.getLogger(__name__)

# `DeviceInfo["via_device"]` is deprecated from HA Core 2026.8 (removed in 2027.8) in
# favour of `via_device_id`; older versions reject the new key, so pick per version.
_VIA_DEVICE_ID_SUPPORTED: bool = MAJOR_VERSION > 2026 or (
    MAJOR_VERSION == 2026 and MINOR_VERSION >= 8
)


async def _async_reload(hass: HomeAssistant, config_entry: ConfigEntry) -> None:
    """Reload the config entry."""
    await hass.config_entries.async_reload(config_entry.entry_id)


def _require_config_entry_unique_id(config_entry: ConfigEntry) -> str:
    """Return the config entry's unique ID or raise if it is missing."""
    unique_id = config_entry.unique_id
    if unique_id is None:
        raise ValueError(f"Config entry {config_entry.entry_id} is missing a unique ID")
    return unique_id


async def async_setup_entry(hass: HomeAssistant, config_entry: ConfigEntry) -> bool:
    """Create a config entry."""
    unique_id = _require_config_entry_unique_id(config_entry)
    log_formatter = Logger(unique_id=unique_id)
    _LOGGER.debug(log_formatter.format("entered"))

    hass.data.setdefault(DOMAIN, {})
    hass.data[DOMAIN].setdefault(config_entry.entry_id, {})

    # listen for options updates
    config_entry.async_on_unload(config_entry.add_update_listener(_async_reload))

    # region #-- set up the coordinators --#
    async def _async_data_coordinator_update() -> HDHomeRunDevice | None:
        """Update routine for the general details DataUpdateCoordinator."""
        try:
            device: HDHomeRunDevice | None = hass.data[DOMAIN][config_entry.entry_id][
                CONF_DATA_COORDINATOR_GENERAL
            ].data

            if device is None:
                devices: list[HDHomeRunDevice] = await Discover(
                    broadcast_address=config_entry.data.get(CONF_HOST, ""),
                    mode=DiscoverMode(
                        config_entry.options.get(
                            CONF_DISCOVERY_MODE, DEF_DISCOVERY_MODE.value
                        )
                    ),
                    session=async_get_clientsession(hass=hass),
                ).async_discover()
                if devices:
                    device = devices[0]

            if device is None:
                return

            await device.async_gather_details()
            device_registry: dr.DeviceRegistry = dr.async_get(hass)
            device_entry: list[dr.DeviceEntry] = [
                device_details
                for device_details in dr.async_entries_for_config_entry(
                    device_registry, config_entry.entry_id
                )
                if (DOMAIN, unique_id) in device_details.identifiers
            ]
            if device_entry and device.installed_version != device_entry[0].sw_version:
                _LOGGER.debug(
                    log_formatter.format(
                        "Firmware version changed from %s to %s, updating device"
                    ),
                    device_entry[0].sw_version,
                    device.installed_version,
                )

                device_registry.async_update_device(
                    device_id=device_entry[0].id,
                    sw_version=device.installed_version,
                )
        except Exception as exc:
            _LOGGER.warning(log_formatter.format("%s"), exc)
            raise UpdateFailed(str(exc)) from exc

        return device

    async def _async_data_coordinator_tuner_status_update() -> HDHomeRunDevice | None:
        """Update routine for the tuner status DataUpdateCoordinator."""
        device: HDHomeRunDevice | None = hass.data[DOMAIN][config_entry.entry_id][
            CONF_DATA_COORDINATOR_TUNER_STATUS
        ].data
        try:
            if device is None:
                devices: list[HDHomeRunDevice] = await Discover(
                    broadcast_address=config_entry.data.get(
                        CONF_HOST, DEF_BROADCAST_ADDRESS
                    ),
                    mode=DiscoverMode(
                        config_entry.options.get(
                            CONF_DISCOVERY_MODE, DEF_DISCOVERY_MODE.value
                        )
                    ),
                    session=async_get_clientsession(hass=hass),
                ).async_discover()
                if devices:
                    device = devices[0]

            if device is None:
                return

            await device.async_gather_details()
            await device.async_refresh_tuner_status()
        except Exception as exc:
            _LOGGER.warning(log_formatter.format("%s"), exc)
            raise UpdateFailed(str(exc)) from exc

        return device

    coordinator_general: DataUpdateCoordinator[HDHomeRunDevice | None] = (
        DataUpdateCoordinator(
            hass,
            _LOGGER,
            name=f"{DOMAIN}_{unique_id}",
            update_method=_async_data_coordinator_update,
            update_interval=timedelta(
                seconds=config_entry.options.get(
                    CONF_SCAN_INTERVAL, DEF_SCAN_INTERVAL_SECS
                )
            ),
        )
    )
    hass.data[DOMAIN][config_entry.entry_id][
        CONF_DATA_COORDINATOR_GENERAL
    ] = coordinator_general
    await coordinator_general.async_config_entry_first_refresh()
    if coordinator_general.data is not None:
        await coordinator_general.data.async_get_lineup_http()
        await coordinator_general.data.async_get_scanning_status()
        # Register the main device before the platforms load so that the tuner
        # devices can always find it to link to (see HDHomerunTunerEntity.device_info).
        dr.async_get(hass).async_get_or_create(
            config_entry_id=config_entry.entry_id,
            **_main_device_info_kwargs(config_entry, coordinator_general.data),
        )

    coordinator_tuner_status: DataUpdateCoordinator[HDHomeRunDevice | None] = (
        DataUpdateCoordinator(
            hass,
            _LOGGER,
            name=f"{DOMAIN}_tuner_status_{unique_id}",
            update_method=_async_data_coordinator_tuner_status_update,
            update_interval=timedelta(
                seconds=config_entry.options.get(
                    CONF_SCAN_INTERVAL_TUNER_STATUS, DEF_SCAN_INTERVAL_TUNER_STATUS_SECS
                )
            ),
        )
    )
    hass.data[DOMAIN][config_entry.entry_id][
        CONF_DATA_COORDINATOR_TUNER_STATUS
    ] = coordinator_tuner_status
    await coordinator_tuner_status.async_config_entry_first_refresh()
    # endregion

    # region #-- setup the platforms --#
    setup_platforms: list[str] = list(filter(None, PLATFORMS))
    _LOGGER.debug(log_formatter.format("setting up platforms: %s"), setup_platforms)
    await hass.config_entries.async_forward_entry_setups(config_entry, setup_platforms)
    # endregion

    _LOGGER.debug(log_formatter.format("exited"))
    return True


async def async_unload_entry(hass: HomeAssistant, config_entry: ConfigEntry) -> bool:
    """Cleanup when unloading a config entry."""
    # region #-- clean up the platforms --#
    setup_platforms: list[str] = list(filter(None, PLATFORMS))
    ret = await hass.config_entries.async_unload_platforms(
        config_entry, setup_platforms
    )
    if ret:
        hass.data[DOMAIN].pop(config_entry.entry_id)
        ret = True
    else:
        ret = False
    # endregion

    return ret


def _main_device_info_kwargs(
    config_entry: ConfigEntry, device: HDHomeRunDevice | None
) -> dict[str, Any]:
    """Return keyword arguments for the main HDHomeRun device information."""

    if device is None:
        return {}

    return {
        "configuration_url": device.base_url,
        "entry_type": DeviceEntryType.SERVICE,
        "identifiers": {(DOMAIN, _require_config_entry_unique_id(config_entry))},
        "manufacturer": f"SiliconDust ({device.discovery_method.name})",
        "model": device.model,
        "name": config_entry.title,
        "sw_version": device.installed_version,
    }


# region #-- base entity --#
class HDHomerunEntity(CoordinatorEntity[DataUpdateCoordinator[HDHomeRunDevice | None]]):
    """Representation of an HDHomerun entity."""

    def __init__(
        self,
        config_entry: ConfigEntry,
        coordinator: DataUpdateCoordinator[HDHomeRunDevice | None],
        description: EntityDescription,
    ) -> None:
        """Initialize the entity."""
        super().__init__(coordinator)

        self._config: ConfigEntry = config_entry

        self.entity_description = description
        unique_id = _require_config_entry_unique_id(config_entry)

        if not getattr(self, "entity_domain", None):
            self.entity_domain: str = ""

        self._attr_has_entity_name = True
        self._attr_unique_id = (
            f"{unique_id}::"
            f"{self.entity_domain.lower()}::"
            f"{slugify(self.entity_description.name)}"
        )

    @property
    def device_info(self) -> DeviceInfo:
        """Return the device information of the entity."""
        return DeviceInfo(
            **_main_device_info_kwargs(self._config, self.coordinator.data)
        )


class HDHomerunTunerEntity(
    CoordinatorEntity[DataUpdateCoordinator[HDHomeRunDevice | None]]
):
    """Representation of an HDHomerun Tuner entity."""

    _device_name: str

    def __init__(
        self,
        config_entry: ConfigEntry,
        coordinator: DataUpdateCoordinator[HDHomeRunDevice | None],
        description: EntityDescription,
    ) -> None:
        """Initialize the entity."""
        super().__init__(coordinator)

        self._config: ConfigEntry = config_entry

        self.entity_description = description
        unique_id = _require_config_entry_unique_id(config_entry)

        if not getattr(self, "entity_domain", None):
            self.entity_domain: str = ""

        self._attr_has_entity_name = False
        self._attr_unique_id = (
            f"{unique_id}::"
            f"{self.entity_domain.lower()}::"
            f"{slugify(self.entity_description.name)}"
        )

    @property
    def device_info(self) -> DeviceInfo:
        """Return the device information of the entity."""
        unique_id = _require_config_entry_unique_id(self._config)
        device = self.coordinator.data
        device_info_kwargs: dict[str, Any] = {
            "identifiers": {(DOMAIN, f"{unique_id}_{self._device_name}")},
            "manufacturer": (
                f"SiliconDust ({device.discovery_method.name})"
                if device is not None
                else "SiliconDust (discovery method unavailable)"
            ),
            "model": device.model if device is not None else "",
            "name": self._device_name,
        }

        # Link the tuner to the main HDHomeRun device.
        parent_identifier: tuple[str, str] = (DOMAIN, unique_id)
        if not _VIA_DEVICE_ID_SUPPORTED:
            device_info_kwargs["via_device"] = parent_identifier
        elif (
            parent_device := dr.async_get(self.hass).async_get_device_by_identifier(
                parent_identifier, self._config.entry_id
            )
        ) is not None:
            device_info_kwargs["via_device_id"] = parent_device.id
        else:
            _LOGGER.debug(
                "Main device %s not registered yet; not linking tuner %s to it",
                unique_id,
                self._device_name,
            )

        return DeviceInfo(**device_info_kwargs)


# endregion


# region #-- cleanup entities --#
def entity_cleanup(
    config_entry: ConfigEntry, entities: list[HDHomerunEntity], hass: HomeAssistant
) -> None:
    """Remove entities from the registry if they are no longer needed."""

    if len(entities) == 0:
        return

    unique_id = _require_config_entry_unique_id(config_entry)
    log_formatter = Logger(
        unique_id=unique_id,
        prefix=f"{entities[0].__class__.__name__} --> ",
    )
    _LOGGER.debug(log_formatter.format("entered"))

    entity_registry: er.EntityRegistry = er.async_get(hass)
    er_entries: list[er.RegistryEntry] = er.async_entries_for_config_entry(
        registry=entity_registry, config_entry_id=config_entry.entry_id
    )

    cleanup_unique_ids = [e.unique_id for e in entities]
    for entity in er_entries:
        if entity.unique_id not in cleanup_unique_ids:
            continue

        # remove the entity
        _LOGGER.debug(log_formatter.format("removing %s"), entity.entity_id)
        entity_registry.async_remove(entity_id=entity.entity_id)

    _LOGGER.debug(log_formatter.format("exited"))


# endregion
