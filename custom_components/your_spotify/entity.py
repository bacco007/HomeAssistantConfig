"""Shared device identity and entity naming."""

from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from homeassistant.util import slugify

from .const import DOMAIN
from .periods import PERIOD_LABELS


def account_device_info(entry):
    return DeviceInfo(
        identifiers={(DOMAIN, entry.entry_id)},
        name=entry.title,
        manufacturer="Your Spotify",
        model="Listening analytics",
        configuration_url=entry.data["url"],
    )


class AccountEntity(CoordinatorEntity):
    _attr_has_entity_name = True

    def __init__(self, coordinator, key, name):
        super().__init__(coordinator)
        entry = coordinator.config_entry
        self._attr_unique_id = f"{entry.entry_id}_{key}"
        self._attr_name = name
        self._attr_device_info = account_device_info(entry)

    def group_by_period(self, period, original_name):
        entry = self.coordinator.config_entry
        label = PERIOD_LABELS[period]
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, f"{entry.entry_id}:{period}")},
            name=f"{entry.title} {label}",
            manufacturer="Your Spotify",
            model="Reporting period",
            via_device=(DOMAIN, entry.entry_id),
        )
        # Keep the same suggested entity ID as the account-only layout, even
        # for series whose names did not include the period.
        self.entity_id = f"sensor.{slugify(f'{entry.title} {original_name}')}"
        if original_name.startswith(f"{label} "):
            self._attr_name = original_name[len(label) + 1 :].capitalize()
