"""Sensors for Storage Manager."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import (
    PERCENTAGE,
    EntityCategory,
    UnitOfInformation,
    UnitOfTime,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import StorageConfigEntry
from .coordinator import StorageCoordinator
from .entity import StorageEntity


@dataclass(frozen=True, kw_only=True)
class StorageSensorDescription(SensorEntityDescription):
    """Sensor description with a value getter."""

    value_fn: Callable[[dict[str, Any]], Any]
    attrs_fn: Callable[[dict[str, Any]], dict[str, Any]] | None = None


def _bytes(**kwargs: Any) -> dict[str, Any]:
    return {
        "device_class": SensorDeviceClass.DATA_SIZE,
        "native_unit_of_measurement": UnitOfInformation.BYTES,
        "suggested_unit_of_measurement": UnitOfInformation.GIGABYTES,
        "suggested_display_precision": 2,
        **kwargs,
    }


SENSORS: tuple[StorageSensorDescription, ...] = (
    StorageSensorDescription(
        key="disk_free",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: d["disk"]["free"],
        attrs_fn=lambda d: {
            "total_bytes": d["disk"]["total"],
            "used_bytes": d["disk"]["used"],
        },
        **_bytes(),
    ),
    StorageSensorDescription(
        key="disk_used_percent",
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        value_fn=lambda d: d["disk"]["percent_used"],
    ),
    StorageSensorDescription(
        key="days_until_full",
        device_class=SensorDeviceClass.DURATION,
        native_unit_of_measurement=UnitOfTime.DAYS,
        suggested_display_precision=0,
        value_fn=lambda d: d["forecast"]["days_until_full"],
    ),
    StorageSensorDescription(
        key="growth_per_day",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: d["forecast"]["growth_per_day"],
        **_bytes(
            suggested_unit_of_measurement=UnitOfInformation.MEGABYTES,
            suggested_display_precision=0,
        ),
    ),
    StorageSensorDescription(
        key="database_size",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: d["database"]["size"],
        attrs_fn=lambda d: {
            "dialect": d["database"]["dialect"],
            "keep_days": d["database"]["keep_days"],
            "orphan_entities": d["database"]["orphan_entities"],
        },
        **_bytes(
            suggested_unit_of_measurement=UnitOfInformation.MEGABYTES,
            suggested_display_precision=0,
        ),
    ),
    StorageSensorDescription(
        key="local_backups_size",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: d["backups"]["local_total"] if d["backups"]["available"] else None,
        attrs_fn=lambda d: {
            "local_backups": d["backups"]["local_count"],
            "only_local": d["backups"]["only_local_count"],
        },
        **_bytes(),
    ),
    StorageSensorDescription(
        key="reclaimable",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: d["reclaimable"]["total"],
        # a part not known yet is None, not 0; "complete" says whether the
        # state holds every part
        attrs_fn=lambda d: {
            **{
                k: None if k in d["reclaimable"]["unknown"] else v
                for k, v in d["reclaimable"].items()
                if k not in ("total", "unknown")
            },
            "complete": not d["reclaimable"]["unknown"],
        },
        **_bytes(),
    ),
    StorageSensorDescription(
        key="open_recommendations",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: len(d["open_recommendations"]),
        attrs_fn=lambda d: {"recommendations": d["open_recommendations"]},
    ),
    StorageSensorDescription(
        key="freed_total",
        state_class=SensorStateClass.TOTAL_INCREASING,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda d: d["freed_total"],
        **_bytes(),
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: StorageConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up sensors."""
    coordinator = entry.runtime_data
    async_add_entities(StorageSensor(coordinator, description) for description in SENSORS)


class StorageSensor(StorageEntity, SensorEntity):
    """A Storage Manager sensor."""

    entity_description: StorageSensorDescription
    # keep our own footprint in the recorder small
    _unrecorded_attributes = frozenset(
        {
            "total_bytes",
            "used_bytes",
            "dialect",
            "keep_days",
            "orphan_entities",
            "local_backups",
            "only_local",
            "backups",
            "files",
            "orphans",
            "repack",
            "recommendations",
        }
    )

    def __init__(
        self, coordinator: StorageCoordinator, description: StorageSensorDescription
    ) -> None:
        """Initialize."""
        super().__init__(coordinator, description.key)
        self.entity_description = description

    @property
    def native_value(self) -> Any:
        """Current value."""
        return self.entity_description.value_fn(self.coordinator.data)

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        """JSON-serializable attributes."""
        if self.entity_description.attrs_fn is None:
            return None
        return self.entity_description.attrs_fn(self.coordinator.data)
