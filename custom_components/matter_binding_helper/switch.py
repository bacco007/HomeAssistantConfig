"""Switch platform: one switch entity per Matter On/Off (plug) group (#397)."""

from __future__ import annotations

from homeassistant.components.switch import SwitchEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .group_entity import MatterGroupEntity, async_setup_group_platform
from .matter.group_entities import SWITCH_DOMAIN


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Matter group switches."""
    await async_setup_group_platform(
        hass, entry, async_add_entities, SWITCH_DOMAIN, MatterGroupSwitch
    )


class MatterGroupSwitch(MatterGroupEntity, SwitchEntity):
    """A Matter On/Off group exposed as a switch; commands fan out to members."""

    _group_domain = SWITCH_DOMAIN
