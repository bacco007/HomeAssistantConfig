"""Device identity of one config entry."""

from __future__ import annotations

from typing import TYPE_CHECKING

from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo

from .const import (
    CONF_INSTANCE_TYPE,
    CONF_PERSON_NAME,
    CONF_STATE,
    CONF_ZONE_NAME,
    DOMAIN,
    INSTANCE_TYPE_PERSON,
    INSTANCE_TYPE_STATE,
    INSTANCE_TYPE_ZONE,
    STATE_NAMES,
)

if TYPE_CHECKING:
    from homeassistant.config_entries import ConfigEntry


_MANUFACTURER = "Australian Broadcasting Corporation"
_MODEL = "Emergency Data Feed"
_CONFIGURATION_URL = "https://www.abc.net.au/emergency"


def _device_name(config_entry: ConfigEntry) -> str:
    """Return the name of the device of one config entry."""
    instance_type = config_entry.data.get(CONF_INSTANCE_TYPE, INSTANCE_TYPE_STATE)

    if instance_type == INSTANCE_TYPE_STATE:
        state = config_entry.data.get(CONF_STATE, "")
        state_name = STATE_NAMES.get(state, state.upper())
        device_name = f"ABC Emergency ({state_name})"
    elif instance_type == INSTANCE_TYPE_ZONE:
        zone_name = config_entry.data.get(CONF_ZONE_NAME, "Zone")
        device_name = f"ABC Emergency ({zone_name})"
    elif instance_type == INSTANCE_TYPE_PERSON:
        person_name = config_entry.data.get(CONF_PERSON_NAME, "Person")
        device_name = f"ABC Emergency ({person_name})"
    else:
        device_name = "ABC Emergency"
    return device_name


def device_info_for_entry(config_entry: ConfigEntry) -> DeviceInfo:
    """Return the device shared by every entity of one config entry."""
    return DeviceInfo(
        identifiers={(DOMAIN, config_entry.entry_id)},
        name=_device_name(config_entry),
        manufacturer=_MANUFACTURER,
        model=_MODEL,
        entry_type=DeviceEntryType.SERVICE,
        configuration_url=_CONFIGURATION_URL,
    )


@callback
def async_get_or_create_entry_device(
    hass: HomeAssistant, config_entry: ConfigEntry
) -> dr.DeviceEntry:
    """Register the device of one config entry before its entities exist.

    The fields are passed one by one: Core 2026.12 deprecates unpacking a DeviceInfo.
    """
    return dr.async_get(hass).async_get_or_create(
        config_entry_id=config_entry.entry_id,
        identifiers={(DOMAIN, config_entry.entry_id)},
        name=_device_name(config_entry),
        manufacturer=_MANUFACTURER,
        model=_MODEL,
        entry_type=DeviceEntryType.SERVICE,
        configuration_url=_CONFIGURATION_URL,
    )
