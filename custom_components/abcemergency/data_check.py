"""One status per entry: did the last check read all the data, and if not, why.

It describes the check, never the risk (#253, #485). ``assess_coverage`` decides
what the check proved, the same rule that diagnostics use, so this status cannot
follow a rule of its own.

Entities exist only after a first successful check. Until then this module writes
the state itself, so that a first check that runs or fails can be seen. It must
then follow renames, disabling and removal, as the activity anchor does.
"""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import TYPE_CHECKING, Final, NamedTuple

from homeassistant.components.sensor import ATTR_OPTIONS, SensorDeviceClass, SensorEntity
from homeassistant.const import (
    ATTR_DEVICE_CLASS,
    ATTR_FRIENDLY_NAME,
    ATTR_ICON,
    ATTR_RESTORED,
    EntityCategory,
)
from homeassistant.core import Event, HomeAssistant, callback
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.event import async_track_time_interval
from homeassistant.util.hass_dict import HassKey

from .const import CONF_INSTANCE_TYPE, DOMAIN, INSTANCE_TYPE_PERSON, INSTANCE_TYPE_STATE
from .coverage_status import assess_coverage, failure_reason
from .device import async_get_or_create_entry_device
from .entity import ABCEmergencyEntity

if TYPE_CHECKING:
    from homeassistant.config_entries import ConfigEntry

    from .coordinator import ABCEmergencyCoordinator

KEY: Final = "data_check"
_NAME: Final = "Data Check"
_ICON: Final = "mdi:database-search"
_ATTR_REASON: Final = "reason"
_STATES: Final = ("starting", "complete", "incomplete", "failed", "stale")
_LOCATION_NOT_CHECKED: Final = "location_not_checked"
_LOOK_AGAIN: Final = timedelta(minutes=1)


class DataCheck(NamedTuple):
    """A fixed state and, for a location problem, a fixed reason."""

    state: str
    reason: str | None = None


STARTING: Final = DataCheck("starting")
FAILED: Final = DataCheck("failed")

# Entity IDs whose state this module writes, because no Entity exists yet.
_EARLY: HassKey[dict[str, DataCheck]] = HassKey(f"{DOMAIN}_early_data_checks")


def _options(entry: ConfigEntry) -> list[str]:
    """Return the possible states. Only a Person has a location that can be lost."""
    instance_type = entry.data.get(CONF_INSTANCE_TYPE, INSTANCE_TYPE_STATE)
    return [*_STATES, *([_LOCATION_NOT_CHECKED] if instance_type == INSTANCE_TYPE_PERSON else [])]


def _location_problem(coordinator: ABCEmergencyCoordinator) -> DataCheck:
    """Tell a missing position from one that changed while a check used it."""
    has_position, _ = coordinator.person_diagnostics_location()
    return DataCheck(_LOCATION_NOT_CHECKED, "location_changed" if has_position else "no_location")


def first_check_failure(coordinator: ABCEmergencyCoordinator) -> DataCheck:
    """Describe a first check that failed, before any entity exists."""
    if failure_reason(coordinator) == "location_source_missing":
        return _location_problem(coordinator)
    return FAILED


def current_data_check(coordinator: ABCEmergencyCoordinator) -> DataCheck:
    """Describe the last check of a loaded entry. The first match wins."""
    if coordinator.check_overdue:
        return DataCheck("stale")
    coverage = assess_coverage(coordinator)
    if coverage.status == "location_unavailable" or coverage.reason == "location_source_missing":
        return _location_problem(coordinator)
    if coverage.status == "outside_coverage":
        return DataCheck(_LOCATION_NOT_CHECKED, "outside_area")
    if coverage.status == "incomplete":
        return DataCheck("incomplete")
    if coverage.status != "completeness_unverified":
        return FAILED
    # Diagnostics alone cannot establish that all requested feeds were read.
    data = coordinator.data
    return DataCheck(
        "complete" if data is not None and data.state_responses_verified else "incomplete"
    )


class ABCEmergencyDataCheckSensor(ABCEmergencyEntity, SensorEntity):
    """Says if the last check read all the data. It stays available to say why not."""

    _unrecorded_attributes = frozenset({_ATTR_REASON})

    _attr_device_class = SensorDeviceClass.ENUM
    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _attr_icon = _ICON
    _attr_translation_key = KEY

    def __init__(self, coordinator: ABCEmergencyCoordinator, config_entry: ConfigEntry) -> None:
        """Initialize the status of one entry."""
        super().__init__(coordinator, config_entry)
        self._attr_unique_id = f"{config_entry.entry_id}_{KEY}"
        self._attr_options = _options(config_entry)

    async def async_added_to_hass(self) -> None:
        """Look again each minute, without a request to ABC.

        A missing check and a second failure in a row notify nobody.
        """
        await super().async_added_to_hass()
        self.async_on_remove(
            # A cancelled or failed unload can leave the entity in Core until shutdown.
            async_track_time_interval(
                self.hass, self._async_look_again, _LOOK_AGAIN, cancel_on_shutdown=True
            )
        )

    @callback
    def _async_look_again(self, _now: datetime) -> None:
        """Write only a new state, so that unchanged checks add no history."""
        written = self.hass.states.get(self.entity_id)
        if written is not None and written.state != self.native_value:
            self.async_write_ha_state()

    @property
    def available(self) -> bool:
        """Stay available: this entity explains why the others are not."""
        return True

    @property
    def native_value(self) -> str:
        """Return the state of the last check."""
        return current_data_check(self.coordinator).state

    @property
    def extra_state_attributes(self) -> dict[str, str]:
        """Return the live reason of a location problem."""
        reason = current_data_check(self.coordinator).reason
        return {} if reason is None else {_ATTR_REASON: reason}


class ABCEmergencyPersonDataCheckSensor(ABCEmergencyDataCheckSensor):
    """Keep the name of the person out of the history."""

    _unrecorded_attributes = ABCEmergencyDataCheckSensor._unrecorded_attributes | frozenset(
        {ATTR_FRIENDLY_NAME}
    )


def data_check_sensor(
    coordinator: ABCEmergencyCoordinator, entry: ConfigEntry
) -> ABCEmergencyDataCheckSensor:
    """Return the status entity for an entry of any kind."""
    if coordinator.instance_type == INSTANCE_TYPE_PERSON:
        return ABCEmergencyPersonDataCheckSensor(coordinator, entry)
    return ABCEmergencyDataCheckSensor(coordinator, entry)


@callback
def _async_write_early(
    hass: HomeAssistant, entity_id: str, status: DataCheck, *, hand_over: bool = False
) -> None:
    """Write the state as the entity would, or drop it if the entity is disabled."""
    item = er.async_get(hass).async_get(entity_id)
    entry = hass.config_entries.async_get_entry(item.config_entry_id or "") if item else None
    device = dr.async_get(hass).async_get(item.device_id or "") if item else None
    if item is None or entry is None or device is None or item.disabled or device.disabled:
        hass.states.async_remove(entity_id)
        return
    options = _options(entry)
    unrecorded = {ATTR_OPTIONS, _ATTR_REASON}
    if _LOCATION_NOT_CHECKED in options:
        unrecorded.add(ATTR_FRIENDLY_NAME)
    attributes: dict[str, object] = {
        ATTR_OPTIONS: options,
        ATTR_DEVICE_CLASS: SensorDeviceClass.ENUM.value,
        ATTR_ICON: item.icon or _ICON,
        ATTR_FRIENDLY_NAME: item.name or f"{device.name_by_user or device.name} {_NAME}",
    }
    if status.reason is not None:
        attributes[_ATTR_REASON] = status.reason
    if hand_over:
        # Core lets an entity take over only a state with this mark. Set it last:
        # a dashboard shows such a state as an entity that is no longer provided.
        attributes[ATTR_RESTORED] = True
    hass.states.async_set(
        entity_id,
        status.state,
        attributes,
        state_info={"unrecorded_attributes": frozenset(unrecorded)},
    )


@callback
def _async_early_checks(hass: HomeAssistant) -> dict[str, DataCheck]:
    """Return the early states, and follow the registry once per Home Assistant."""
    existing: dict[str, DataCheck] | None = hass.data.get(_EARLY)
    if existing is not None:
        return existing
    early: dict[str, DataCheck] = {}
    hass.data[_EARLY] = early

    @callback
    def registry_updated(event: Event[er.EventEntityRegistryUpdatedData]) -> None:
        entity_id = event.data["entity_id"]
        old_entity_id = str(event.data.get("old_entity_id", entity_id))
        status = early.pop(old_entity_id, None)
        if status is None:
            return
        if old_entity_id != entity_id:
            hass.states.async_remove(old_entity_id)
        item = er.async_get(hass).async_get(entity_id)
        if item and item.disabled_by is er.RegistryEntryDisabler.CONFIG_ENTRY:
            # The next setup is a new start, not a retry of the old failure.
            status = STARTING
        if event.data["action"] != "remove":
            early[entity_id] = status
        _async_write_early(hass, entity_id, status)

    hass.bus.async_listen(er.EVENT_ENTITY_REGISTRY_UPDATED, registry_updated)
    return early


class EarlyDataCheck:
    """The status of one entry from the start of setup until its entity exists."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        """Register the entity and show that the first check has started."""
        self._hass = hass
        self._unique_id = f"{entry.entry_id}_{KEY}"
        registry = er.async_get(hass)
        entity_id = registry.async_get_entity_id("sensor", DOMAIN, self._unique_id)
        if entity_id is None:
            device = async_get_or_create_entry_device(hass, entry)
            entity_id = registry.async_get_or_create(
                "sensor",
                DOMAIN,
                self._unique_id,
                config_entry=entry,
                device_id=device.id,
                entity_category=EntityCategory.DIAGNOSTIC,
                has_entity_name=True,
                original_device_class=SensorDeviceClass.ENUM,
                original_icon=_ICON,
                original_name=_NAME,
                suggested_object_id=f"{device.name_by_user or device.name} {_NAME}",
                translation_key=KEY,
            ).entity_id
        # A retry keeps the failure in view. It does not go back to "starting".
        self.async_set(_async_early_checks(hass).get(entity_id, STARTING))

    @callback
    def async_set(self, status: DataCheck) -> None:
        """Show a status under the current entity ID, unless it was removed."""
        if (entity_id := self._entity_id()) is not None:
            _async_early_checks(self._hass)[entity_id] = status
            _async_write_early(self._hass, entity_id, status)

    @callback
    def async_hand_over(self) -> None:
        """Let the sensor platform take over without a gap in the history."""
        if (entity_id := self._entity_id()) is not None:
            status = _async_early_checks(self._hass).pop(entity_id, STARTING)
            _async_write_early(self._hass, entity_id, status, hand_over=True)

    def _entity_id(self) -> str | None:
        return er.async_get(self._hass).async_get_entity_id("sensor", DOMAIN, self._unique_id)
