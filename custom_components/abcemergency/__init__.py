"""ABC Emergency integration for Home Assistant.

This integration provides real-time Australian emergency incident data
from ABC Emergency (abc.net.au/emergency), enabling location-based alerting
for bushfires, floods, storms, cyclones, and other emergencies.

The integration supports three instance types:
- State: Monitor all incidents in a selected state
- Zone: Monitor incidents near a fixed location
- Person: Monitor incidents near a person's dynamic location
"""

from __future__ import annotations

import asyncio
import logging
from functools import partial
from typing import TYPE_CHECKING, cast

from homeassistant.const import (
    CONF_LATITUDE,
    CONF_LONGITUDE,
    Platform,
)
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryNotReady
from homeassistant.helpers import issue_registry as ir
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.util import slugify

from ._attempt_lifecycle import async_withdraw_attempt_owner
from ._attempts import async_close_entry_journal, async_remove_entry_journal
from .activity_anchor import async_setup_warning_activity_anchor
from .api import ABCEmergencyClient
from .const import (
    CONF_ENTITY_SOURCE,
    CONF_INSTANCE_TYPE,
    CONF_PERSON_ENTITY_ID,
    CONF_RADIUS_BUSHFIRE,
    CONF_RADIUS_EARTHQUAKE,
    CONF_RADIUS_FIRE,
    CONF_RADIUS_FLOOD,
    CONF_RADIUS_HEAT,
    CONF_RADIUS_OTHER,
    CONF_RADIUS_STORM,
    CONF_STATE,
    CONF_ZONE_NAME,
    DOMAIN,
    INSTANCE_TYPE_PERSON,
    INSTANCE_TYPE_STATE,
    INSTANCE_TYPE_ZONE,
    SETUP_FAILURES,
)
from .coordinator import ABCEmergencyCoordinator
from .coverage_status import failure_reason
from .data_check import FAILED, EarlyDataCheck, first_check_failure
from .marker_retirement import async_stop_marker_retirement

if TYPE_CHECKING:
    from homeassistant.config_entries import ConfigEntry

_LOGGER = logging.getLogger(__name__)

# Per-incident-type radius keys carried over verbatim from a v2 entry to the
# migrated v3 instance (issue #134 finding 1). These keys and their meaning
# have been stable since the per-type radius feature (#19); copying them
# unconditionally preserves whatever coverage the user configured instead of
# silently falling back to the library defaults.
_V2_RADIUS_KEYS: tuple[str, ...] = (
    CONF_RADIUS_BUSHFIRE,
    CONF_RADIUS_EARTHQUAKE,
    CONF_RADIUS_STORM,
    CONF_RADIUS_FLOOD,
    CONF_RADIUS_FIRE,
    CONF_RADIUS_HEAT,
    CONF_RADIUS_OTHER,
)

PLATFORMS: list[Platform] = [
    Platform.SENSOR,
    Platform.BINARY_SENSOR,
    Platform.GEO_LOCATION,
]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up ABC Emergency from a config entry.

    Args:
        hass: Home Assistant instance.
        entry: Config entry being set up.

    Returns:
        True if setup was successful.
    """
    hass.data.setdefault(DOMAIN, {})
    # The code of an earlier attempt does not describe this one
    failures: dict[str, str] = hass.data.setdefault(SETUP_FAILURES, {})
    failures.pop(entry.entry_id, None)

    # Freeze the entity-identity source for an entry created before #143
    # added CONF_ENTITY_SOURCE, using its current title. This runs once per
    # entry (the field is then always present) and happens before any
    # Reconfigure can change the title, so existing entity unique_ids and
    # entity_ids (and automations that reference them) never shift under a
    # pre-existing entry that is later reconfigured.
    if CONF_ENTITY_SOURCE not in entry.data:
        hass.config_entries.async_update_entry(
            entry,
            data={**entry.data, CONF_ENTITY_SOURCE: entry.title or "ABC Emergency"},
        )

    session = async_get_clientsession(hass)
    client = ABCEmergencyClient(session)

    # Determine instance type (default to state for v1/v2 entries)
    instance_type = entry.data.get(CONF_INSTANCE_TYPE, INSTANCE_TYPE_STATE)

    # Before the first refresh, so a delayed setup cannot leave the anchor
    # "unavailable" at startup and later add an Activity row for it
    if instance_type in (INSTANCE_TYPE_ZONE, INSTANCE_TYPE_PERSON):
        async_setup_warning_activity_anchor(hass, entry)

    # Create coordinator based on instance type
    if instance_type == INSTANCE_TYPE_STATE:
        coordinator = ABCEmergencyCoordinator(
            hass,
            client,
            entry,
            instance_type=INSTANCE_TYPE_STATE,
            state=entry.data[CONF_STATE],
        )
    elif instance_type == INSTANCE_TYPE_ZONE:
        coordinator = ABCEmergencyCoordinator(
            hass,
            client,
            entry,
            instance_type=INSTANCE_TYPE_ZONE,
            latitude=entry.data[CONF_LATITUDE],
            longitude=entry.data[CONF_LONGITUDE],
        )
    elif instance_type == INSTANCE_TYPE_PERSON:
        coordinator = ABCEmergencyCoordinator(
            hass,
            client,
            entry,
            instance_type=INSTANCE_TYPE_PERSON,
            person_entity_id=entry.data[CONF_PERSON_ENTITY_ID],
        )
    else:
        _LOGGER.error("Unknown ABC Emergency instance type")
        return False

    # Entities exist only after a first good check. Show this one from the start.
    data_check = EarlyDataCheck(hass, entry)
    try:
        # Restore incident history before the first refresh so that incidents
        # already announced before a restart are not announced again.
        await coordinator.async_load_seen_incidents()
        await coordinator.async_config_entry_first_refresh()
    except ConfigEntryNotReady:
        # A failed first check leaves no coordinator, so keep its code for diagnostics
        failures[entry.entry_id] = failure_reason(coordinator)
        data_check.async_set(first_check_failure(coordinator))
        raise
    except BaseException:
        # Nothing runs any more, so the status must not say that a check does.
        data_check.async_set(FAILED)
        raise

    hass.data[DOMAIN][entry.entry_id] = coordinator

    # Markers first, so the first state of each referencing entity names them (#255)
    await hass.config_entries.async_forward_entry_setups(entry, [Platform.GEO_LOCATION])
    data_check.async_hand_over()
    await hass.config_entries.async_forward_entry_setups(
        entry, [Platform.SENSOR, Platform.BINARY_SENSOR]
    )

    # A refresh still running after unload must not write history or fire events
    entry.async_on_unload(coordinator.async_retire_history)

    coordinator.async_register_history_stop()
    entry.async_on_unload(partial(async_close_entry_journal, hass, entry))

    # Register update listener for options
    entry.async_on_unload(entry.add_update_listener(async_update_options))

    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry.

    Args:
        hass: Home Assistant instance.
        entry: Config entry being unloaded.

    Returns:
        True if unload was successful.
    """
    coordinator: ABCEmergencyCoordinator | None = hass.data.get(DOMAIN, {}).get(entry.entry_id)
    # First, before any await: no late caller may resolve a private grant (#304).
    await async_withdraw_attempt_owner(hass, entry)
    # No marker may be deleted while its platform unloads (#124).
    await async_stop_marker_retirement(hass, entry.entry_id)
    if unload_ok := await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        if coordinator is not None:
            coordinator.async_invalidate_geometry_cache()
        hass.data[DOMAIN].pop(entry.entry_id)

    return unload_ok


async def async_remove_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Clear the entry's private journal and history when permanently removed.

    Args:
        hass: Home Assistant instance.
        entry: Config entry being removed.
    """
    hass.data.get(SETUP_FAILURES, {}).pop(entry.entry_id, None)

    async def remove_storage() -> None:
        await async_remove_entry_journal(hass, entry)
        await ABCEmergencyCoordinator.async_remove_entry_storage(hass, entry.entry_id)

    # HA can cancel the removal caller after registry deletion. Keep both cleanups
    # together so cancellation while draining the journal cannot strand history.
    cleanup = hass.async_create_task(remove_storage())
    try:
        await asyncio.shield(cleanup)
    except asyncio.CancelledError:

        def report_failure(done: asyncio.Task[None]) -> None:
            if not done.cancelled() and done.exception() is not None:
                _LOGGER.error("Could not finish ABC Emergency storage removal")

        cleanup.add_done_callback(report_failure)
        raise


async def async_update_options(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Handle options update.

    Args:
        hass: Home Assistant instance.
        entry: Config entry with updated options.
    """
    await hass.config_entries.async_reload(entry.entry_id)


async def async_migrate_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Migrate old entry.

    Args:
        hass: Home Assistant instance.
        entry: Config entry to migrate.

    Returns:
        True if migration was successful.
    """
    _LOGGER.debug("Migrating from version %s", entry.version)

    if entry.version == 1:
        # V1 had single state, needs conversion to state instance type
        new_data = dict(entry.data)
        new_data[CONF_INSTANCE_TYPE] = INSTANCE_TYPE_STATE

        # Rename 'state' field if present (CONF_STATE == "state" so this is no-op)
        if CONF_STATE not in new_data and "state" in new_data:  # pragma: no cover
            new_data[CONF_STATE] = new_data.pop("state")

        hass.config_entries.async_update_entry(entry, data=new_data, version=3)
        _LOGGER.info("Migration from v1 to v3 successful")

    if entry.version == 2:
        # V2 had multi-state support with an optional zone. Keep the first state
        # when states exist, otherwise keep an enabled zone. Anything dropped is
        # recorded as a repair issue so the user can restore it (issue #134).
        old_data = dict(entry.data)
        states = cast(list[str], old_data.get("states", []))
        zone_enabled = (
            CONF_LATITUDE in old_data
            and CONF_LONGITUDE in old_data
            and bool(
                old_data.get("enable_zone_sensors", True) or old_data.get("enable_zone_geo", True)
            )
        )
        v2_data: dict[str, object] = {}
        dropped_states: list[str] = []
        restore_zone = False

        if states:
            v2_data[CONF_INSTANCE_TYPE] = INSTANCE_TYPE_STATE
            v2_data[CONF_STATE] = states[0]
            dropped_states = states[1:]
            restore_zone = zone_enabled
            unique_id = f"abc_emergency_state_{states[0]}"
        elif zone_enabled:
            zone_name = str(old_data.get(CONF_ZONE_NAME, "Zone"))
            v2_data[CONF_INSTANCE_TYPE] = INSTANCE_TYPE_ZONE
            v2_data[CONF_ZONE_NAME] = zone_name
            v2_data[CONF_LATITUDE] = old_data[CONF_LATITUDE]
            v2_data[CONF_LONGITUDE] = old_data[CONF_LONGITUDE]
            v2_data["enable_zone_sensors"] = old_data.get("enable_zone_sensors", True)
            v2_data["enable_zone_geo"] = old_data.get("enable_zone_geo", True)
            unique_id = f"abc_emergency_zone_{slugify(zone_name)}"
        else:
            _LOGGER.error("Cannot migrate v2 entry: no states or enabled zone configured")
            return False

        # Carry over every per-type radius the user configured (issue #134
        # finding 1). Only copy keys actually present on the v2 entry so an
        # entry that never set a given radius keeps falling back to the
        # library default instead of having one baked in.
        for radius_key in _V2_RADIUS_KEYS:
            if radius_key in old_data:
                v2_data[radius_key] = old_data[radius_key]

        # V2 allowed overlapping entries (different full state lists sharing
        # the same first state, or two zones that slugify to the same name)
        # to coexist. Recomputing the v3 unique id purely from the kept
        # state/zone can therefore collide with another entry already
        # migrated to the same target id. Detect that and make this entry's
        # id distinct instead of silently reindexing onto the other entry's
        # id, which would merge the two entries' identity without creating a
        # duplicate and without any record of the collision (issue #134
        # finding 2).
        # The suffix uses the full entry id, and the candidate is checked until
        # it is unused, so entries whose ids share a prefix cannot collide.
        base_unique_id = unique_id
        colliding_entry = hass.config_entries.async_entry_for_domain_unique_id(DOMAIN, unique_id)
        if colliding_entry is not None and colliding_entry.entry_id != entry.entry_id:
            unique_id = f"{base_unique_id}_{entry.entry_id.lower()}"
            while (
                other := hass.config_entries.async_entry_for_domain_unique_id(DOMAIN, unique_id)
            ) is not None and other.entry_id != entry.entry_id:  # pragma: no cover
                unique_id = f"{unique_id}_x"
            _LOGGER.warning(
                "Migrated v2 entry unique id collision; generated a distinct identifier",
            )

        hass.config_entries.async_update_entry(entry, data=v2_data, unique_id=unique_id, version=3)

        restore_parts: list[str] = []
        if dropped_states:
            restore_parts.append("states: " + ", ".join(dropped_states))
        if restore_zone:
            restore_parts.append(f"zone: {old_data.get(CONF_ZONE_NAME, 'Zone')}")
        if restore_parts:
            ir.async_create_issue(
                hass,
                DOMAIN,
                f"legacy_v2_restore_{entry.entry_id}",
                is_fixable=False,
                is_persistent=True,
                severity=ir.IssueSeverity.WARNING,
                translation_key="legacy_v2_restore",
                translation_placeholders={"restore": "; ".join(restore_parts)},
            )
            _LOGGER.warning("Migrated v2 entry; restore required for configured options")

        _LOGGER.info("Migration from v2 to v3 successful")

    return True
