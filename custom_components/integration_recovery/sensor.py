from __future__ import annotations

from datetime import datetime

from homeassistant.components.sensor import (
    SensorEntity,
    SensorDeviceClass,
    SensorStateClass,
)

from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.dispatcher import (
    async_dispatcher_connect,
)

from .const import DOMAIN, NAME, SIGNAL_UPDATE


SENSORS = [
    ("issues", "Issues", "mdi:alert-circle-outline"),
    ("eligible", "Eligible", "mdi:autorenew"),
    ("pending", "Pending", "mdi:clock-alert-outline"),
    ("cooldown", "Cooldown", "mdi:timer-sand"),
    ("exhausted", "Exhausted", "mdi:alert-octagon"),
    ("attempts", "Attempts", "mdi:restart"),
    ("successes", "Successes", "mdi:check-circle"),
    ("failures", "Failures", "mdi:close-circle"),
    ("success_rate", "Success Rate", "mdi:percent"),
    ("last_reload", "Last Reload", "mdi:history"),
    ("last_success", "Last Success", "mdi:check-decagram"),
    ("last_scan", "Last Scan", "mdi:radar"),
    ("status", "Status", "mdi:heart-pulse"),
    ("history", "History", "mdi:clipboard-text-clock"),
]


async def async_setup_entry(
    hass,
    entry,
    async_add_entities,
):

    manager = hass.data[DOMAIN][entry.entry_id]

    async_add_entities([
        RecoverySensor(manager, key, name, icon)
        for key, name, icon in SENSORS
    ])


class RecoverySensor(SensorEntity):

    _attr_should_poll = False
    _attr_has_entity_name = True

    def __init__(
        self,
        manager,
        key,
        name,
        icon,
    ):

        self.manager = manager
        self.key = key

        self._attr_name = name
        self._attr_icon = icon

        self._attr_unique_id = (
            f"{DOMAIN}_{key}"
        )

        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, DOMAIN)},
            name=NAME,
            manufacturer="Custom Integration",
            model="Integration Recovery",
            sw_version="1.0.0",
        )

        if key in (
            "last_reload",
            "last_success",
            "last_scan",
        ):

            self._attr_device_class = (
                SensorDeviceClass.TIMESTAMP
            )

        elif key in (
            "attempts",
            "successes",
            "failures",
        ):

            self._attr_state_class = (
                SensorStateClass.TOTAL_INCREASING
            )

        elif key == "success_rate":

            self._attr_native_unit_of_measurement = "%"

            self._attr_state_class = (
                SensorStateClass.MEASUREMENT
            )

        elif key not in ("status", "history"):

            self._attr_state_class = (
                SensorStateClass.MEASUREMENT
            )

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
    def native_value(self):

        manager = self.manager
        key = self.key

        details = manager.get_details()

        if key == "issues":

            return len({
                issue["integration"]
                for issue in details
            })

        if key == "eligible":

            return sum(
                issue["eligible"]
                for issue in details
            )

        if key in (
            "pending",
            "cooldown",
            "exhausted",
        ):

            return sum(
                issue["status"] == key
                for issue in details
            )

        if key == "attempts":
            return manager.total_attempts

        if key == "successes":
            return manager.total_successes

        if key == "failures":
            return manager.total_failures

        if key == "success_rate":

            completed = (
                manager.total_successes
                + manager.total_failures
            )

            if not completed:
                return None

            return round(
                manager.total_successes
                / completed * 100,
                1,
            )

        if key in (
            "last_reload",
            "last_success",
            "last_scan",
        ):

            value = getattr(manager, key)

            return (
                datetime.fromisoformat(value)
                if value
                else None
            )

        if key == "status":

            if manager.error:
                return "error"

            if manager._active_entry:
                return "recovering"

            if not manager.enabled:
                return "monitoring"

            if any(
                issue["status"] == "exhausted"
                for issue in details
            ):
                return "attention_required"

            return "active"

        if key == "history":
            return len(manager.history)

        return None

    @property
    def extra_state_attributes(self):

        manager = self.manager
        details = manager.get_details()

        if self.key == "issues":

            items = sorted({
                issue["integration"]
                for issue in details
            })

            return {
                "count": len(items),
                "items": items,
                "error": manager.error,
                "entry_count": len(details),
                "affected_entity_count": sum(
                    issue["entity_count"]
                    for issue in details
                ),
                "config_entries": details,
                "last_scan": manager.last_scan,
            }

        if self.key == "eligible":

            return {
                "items": [
                    issue
                    for issue in details
                    if issue["eligible"]
                ],
            }

        if self.key in (
            "pending",
            "cooldown",
            "exhausted",
        ):

            return {
                "items": [
                    issue
                    for issue in details
                    if issue["status"] == self.key
                ],
            }

        if self.key == "history":

            return {
                "items": manager.history,
            }

        if self.key == "status":

            return {
                "enabled": manager.enabled,
                "error": manager.error,
                "active_entry": manager._active_entry,
                "settings": manager.options,
            }

        return None