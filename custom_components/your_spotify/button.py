"""Manual refresh button."""

from homeassistant.components.button import ButtonEntity
from homeassistant.const import EntityCategory

from .entity import AccountEntity


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([RefreshButton(entry.runtime_data)])


class RefreshButton(AccountEntity, ButtonEntity):
    _attr_icon = "mdi:refresh"
    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, coordinator):
        super().__init__(coordinator, "refresh", "Refresh listening stats")

    @property
    def available(self):
        return True

    async def async_press(self):
        await self.coordinator.async_force_refresh()
