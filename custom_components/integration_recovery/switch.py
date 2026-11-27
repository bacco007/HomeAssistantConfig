from __future__ import annotations

from homeassistant.components.switch import SwitchEntity

from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.dispatcher import (
    async_dispatcher_connect,
)

from .const import DOMAIN, NAME, SIGNAL_UPDATE


async def async_setup_entry(
    hass,
    entry,
    async_add_entities,
):

    manager = hass.data[DOMAIN][entry.entry_id]

    async_add_entities([
        RecoverySwitch(manager)
    ])


class RecoverySwitch(SwitchEntity):

    _attr_should_poll = False
    _attr_has_entity_name = True

    _attr_name = "Enabled"
    _attr_icon = "mdi:autorenew"

    _attr_unique_id = (
        f"{DOMAIN}_enabled"
    )

    _attr_device_info = DeviceInfo(
        identifiers={(DOMAIN, DOMAIN)},
        name=NAME,
        manufacturer="Custom Integration",
        model="Integration Recovery",
        sw_version="1.0.0",
    )

    def __init__(self, manager):

        self.manager = manager

    async def async_added_to_hass(self):

        await super().async_added_to_hass()

        self.async_on_remove(
            async_dispatcher_connect(
                self.hass,
                SIGNAL_UPDATE,
                self.async_write_ha_state,
            )
        )

    @property
    def is_on(self):

        return self.manager.enabled

    async def async_turn_on(self, **kwargs):

        await self.manager.async_set_enabled(True)

    async def async_turn_off(self, **kwargs):

        await self.manager.async_set_enabled(False)