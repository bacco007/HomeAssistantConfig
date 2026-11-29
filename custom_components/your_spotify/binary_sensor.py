"""Account-side Spotify health."""

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
)
from homeassistant.const import EntityCategory

from .entity import AccountEntity


async def async_setup_entry(hass, entry, async_add_entities):
    coordinator = entry.runtime_data
    if "diagnostics" not in coordinator.poller.settings.groups:
        return
    async_add_entities(
        [
            AccountProblem(
                coordinator,
                "spotify_reauth_required",
                "Spotify reauthentication required",
            ),
            AccountProblem(coordinator, "spotify_blocked", "Spotify block reported"),
            UpdateIndicator(coordinator, "api_connected", "API connected"),
            UpdateIndicator(coordinator, "using_cached_data", "Using cached data"),
        ]
    )


class UpdateIndicator(AccountEntity, BinarySensorEntity):
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, coordinator, key, name):
        super().__init__(coordinator, key, name)
        self.key = key
        if key == "using_cached_data":
            self._attr_icon = "mdi:database-clock-outline"
        if key == "api_connected":
            self._attr_device_class = BinarySensorDeviceClass.CONNECTIVITY

    @property
    def is_on(self):
        poller = self.coordinator.poller
        if self.key == "api_connected":
            return "account" not in poller.errors if poller.last_refresh else None
        return bool(
            poller.rows
            and (
                not poller.last_refresh
                or "account" in poller.errors
                or set(poller.rows) & poller.errors.keys()
            )
        )


class AccountProblem(AccountEntity, BinarySensorEntity):
    _attr_device_class = BinarySensorDeviceClass.PROBLEM
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, coordinator, key, name):
        super().__init__(coordinator, key, name)
        self.key = key

    @property
    def available(self):
        return self.is_on is not None

    @property
    def is_on(self):
        return self.coordinator.poller.account.get(self.key)
