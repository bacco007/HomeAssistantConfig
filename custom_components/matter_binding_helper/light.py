"""Light platform: one light entity per Matter light group (issue #397)."""

from __future__ import annotations

from homeassistant.components.light import ColorMode, LightEntity, LightEntityFeature
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import CLUSTER_LEVEL_CONTROL
from .group_entity import MatterGroupEntity, async_setup_group_platform
from .matter.group_entities import LIGHT_DOMAIN
from .matter.group_store import GroupRecord


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Matter group lights."""
    await async_setup_group_platform(
        hass, entry, async_add_entities, LIGHT_DOMAIN, MatterGroupLight
    )


class MatterGroupLight(MatterGroupEntity, LightEntity):
    """A Matter group exposed as a light; commands fan out to its members."""

    _group_domain = LIGHT_DOMAIN
    _attr_supported_features = LightEntityFeature.TRANSITION

    def __init__(self, record: GroupRecord) -> None:
        super().__init__(record)
        self._has_level_cluster = CLUSTER_LEVEL_CONTROL in record.clusters

    @property
    def _supports_brightness(self) -> bool:
        return self._has_level_cluster or self._aggregate.supports_brightness

    @property
    def color_mode(self) -> ColorMode:
        """Brightness if the group dims, plain on/off otherwise."""
        return ColorMode.BRIGHTNESS if self._supports_brightness else ColorMode.ONOFF

    @property
    def supported_color_modes(self) -> set[ColorMode]:
        """A single mode, matching color_mode."""
        return {self.color_mode}

    @property
    def brightness(self) -> int | None:
        """Mean brightness of the members that are on."""
        return self._aggregate.brightness if self._supports_brightness else None
