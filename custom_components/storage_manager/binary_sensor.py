"""Binary sensors for Storage Manager."""

from __future__ import annotations

from typing import Any

from homeassistant.components.binary_sensor import BinarySensorEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import StorageConfigEntry
from .compat import BinarySensorDeviceClass
from .coordinator import StorageCoordinator
from .entity import StorageEntity

# the coordinator reads for all of them
PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant,
    entry: StorageConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the problem sensor."""
    async_add_entities([StorageProblem(entry.runtime_data)])


class StorageProblem(StorageEntity, BinarySensorEntity):
    """On while something needs a look: for automations that notify.

    The reasons (attribute ``problems``): low_space, backups,
    database_damaged, small_backups, influxdb, influxdb_archive,
    influxdb_refused. Storage Manager never deletes from an automation; the sensor
    only says that the panel or a repair issue has something to do.
    """

    _attr_device_class = BinarySensorDeviceClass.PROBLEM

    def __init__(self, coordinator: StorageCoordinator) -> None:
        """Initialize."""
        super().__init__(coordinator, "problem")

    @property
    def is_on(self) -> bool:
        """Something needs a look."""
        return bool(self.coordinator.data["problems"])

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Which problems."""
        return {"problems": list(self.coordinator.data["problems"])}
