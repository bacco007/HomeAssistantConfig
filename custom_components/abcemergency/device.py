"""Device identity of one config entry."""

from __future__ import annotations

from typing import TYPE_CHECKING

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


def device_info_for_entry(config_entry: ConfigEntry) -> DeviceInfo:
    """Return the device shared by every entity of one config entry."""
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

    return DeviceInfo(
        identifiers={(DOMAIN, config_entry.entry_id)},
        name=device_name,
        manufacturer="Australian Broadcasting Corporation",
        model="Emergency Data Feed",
        entry_type=DeviceEntryType.SERVICE,
        configuration_url="https://www.abc.net.au/emergency",
    )
