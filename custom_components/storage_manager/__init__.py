"""Storage Manager: understand and reclaim Home Assistant disk space."""

from __future__ import annotations

from datetime import datetime
import logging
from pathlib import Path
from typing import Any

from homeassistant.components import persistent_notification
from homeassistant.config_entries import (
    SIGNAL_CONFIG_ENTRY_CHANGED,
    ConfigEntry,
    ConfigEntryChange,
)
from homeassistant.const import EVENT_HOMEASSISTANT_STOP, EVENT_STATE_CHANGED, Platform
from homeassistant.core import Event, EventStateChangedData, HomeAssistant, callback
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers import translation
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.event import async_track_time_change
from homeassistant.helpers.start import async_at_started
from homeassistant.helpers.typing import ConfigType
from homeassistant.util import dt as dt_util

from . import (
    backups as backup_mod,
)
from . import (
    folder_explorer,
    influx_filter,
    panel,
    recorder_config,
    repairs,
    rescue,
    services,
    settings_copy,
    websocket_api,
)
from .const import (
    CONF_ANALYSIS_HOUR,
    CONF_BACKUP_ROTATION,
    CONF_NIGHTLY_RUN,
    CONF_NIGHTLY_THINNING,
    DOMAIN,
)
from .coordinator import StorageCoordinator
from .errors import stopped_by_unload
from .influx_client import INFLUX_DOMAIN
from .store import ManagerStore
from .undo_service import REVERTS_KEY as UNDO_REVERTS

_LOGGER = logging.getLogger(__name__)

PLATFORMS: list[Platform] = [Platform.SENSOR, Platform.BINARY_SENSOR, Platform.BUTTON]
CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)

type StorageConfigEntry = ConfigEntry[StorageCoordinator]


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Set up actions and the websocket API once."""
    services.async_setup_services(hass)
    websocket_api.async_setup(hass)
    return True


async def async_migrate_entry(hass: HomeAssistant, entry: StorageConfigEntry) -> bool:
    """From 1.x: a rotation that ran only in a cleanup does not start deleting every night.

    1.x thinned out local backups only when a cleanup ran. 2.0 also does it
    every night; with the rotation already on, that waits until the person
    agrees in the repair issue (or switches the rotation off and on again).
    """
    if entry.version == 1 and entry.minor_version < 2:
        options = dict(entry.options)
        if options.get(CONF_BACKUP_ROTATION):
            options[CONF_NIGHTLY_THINNING] = False
        hass.config_entries.async_update_entry(entry, options=options, minor_version=2)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: StorageConfigEntry) -> bool:
    """Set up Storage Manager from a config entry."""
    store = ManagerStore(hass)
    await store.async_load()
    try:
        return await _async_setup_entry(hass, entry, store)
    except BaseException:
        # no unload follows a failed setup: a pending write of this store
        # would land over what the next attempt saves
        try:
            await store.async_close()
        except Exception:  # noqa: BLE001 - logged; the setup's own error is raised
            _LOGGER.warning("Saving Storage Manager's data failed", exc_info=True)
        raise


async def _async_setup_entry(
    hass: HomeAssistant, entry: StorageConfigEntry, store: ManagerStore
) -> bool:
    coordinator = StorageCoordinator(hass, entry, store)
    await coordinator.async_prepare()
    # what a restart left behind while a damaged copy was read
    await hass.async_add_executor_job(rescue.clear_work, hass.config.config_dir)
    # the note of a change a stop cut short stays until its settings are back:
    # a setup that fails before keeps it for the next start
    running = store.data.running if isinstance(store.data.running, dict) else None
    details: Any = running.get("details") if running else None
    reverts: Any = details.get(UNDO_REVERTS) if isinstance(details, dict) else None
    settings_back = 0
    undoing = running is not None and running.get("action") == "undo" and isinstance(reverts, dict)
    if undoing:
        # before any sweep or purge runs: they would delete the rows put back
        settings_back = await coordinator.undo.async_settings_after_cut(reverts)
    else:
        # a change outside the lock that ended after the last instance closed
        # wrote its settings but not the file
        try:
            await coordinator.async_sync_package(automatic=True)
        except OSError:
            # a full disk must not keep the panel away; it shows the file as
            # not written, and the next change writes it again
            _LOGGER.warning("Writing the recorder package file failed", exc_info=True)
    # the activity says how many settings the start put back
    extra = {"settings_back": settings_back} if settings_back else None
    if (running := store.log_interrupted(extra)) is not None:
        _LOGGER.warning(
            "Storage Manager was interrupted during %s (started %s)",
            running.get("action"),
            running.get("started"),
        )
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    # before any run: what was renamed while this was not loaded keeps its rules
    try:
        await coordinator.renames.async_catch_up()
    except Exception:  # noqa: BLE001 - logged; the next start tries again
        _LOGGER.warning("Renames made meanwhile were not followed", exc_info=True)

    # the last states of the settings, noted with every update from here on
    await coordinator.settings_copy.async_start()
    entry.async_on_unload(coordinator.async_add_listener(coordinator.settings_copy.note))

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    await panel.async_register(hass)

    @callback
    def _update_issues() -> None:
        repairs.async_update_issues(hass, coordinator)

    _update_issues()
    entry.async_on_unload(coordinator.async_add_listener(_update_issues))

    async def _notify_problems() -> None:
        try:
            await coordinator.notifier.async_check()
        except Exception:  # noqa: BLE001 - a notification never stops the integration
            _LOGGER.warning("Notifications could not be sent", exc_info=True)

    @callback
    def _schedule_notify() -> None:
        entry.async_create_background_task(hass, _notify_problems(), f"{DOMAIN}_notify_problems")

    _schedule_notify()
    entry.async_on_unload(coordinator.async_add_listener(_schedule_notify))
    # every update reaches the panels that subscribed (websocket_api._subscribe)
    entry.async_on_unload(coordinator.async_add_listener(coordinator.notify))

    @callback
    def _is_backup(event_data: EventStateChangedData) -> bool:
        found = er.async_get(hass).async_get(event_data["entity_id"])
        return found is not None and found.platform == "backup"

    last_step: list[tuple[Any, ...]] = []

    @callback
    def _backup_changed(event: Any) -> None:
        # a backup started, finished or failed: the backup list, its checks
        # and the problem sensor are read again instead of waiting for the cache.
        # The manager also reports the progress of an upload about once a
        # second: only a new step counts, not the same step again.
        if not isinstance(event, Event):
            step = tuple(
                str(getattr(event, name, "")) for name in ("manager_state", "stage", "state")
            )
            step = (type(event).__name__, *step)
            if last_step and last_step[0] == step:
                return
            last_step[:] = [step]
        coordinator.invalidate("backups", "backup_info", "health")
        entry.async_create_background_task(
            hass, coordinator.async_request_refresh(), "storage_manager_backup_changed"
        )

    # the backup manager's own events, and its entities as a fallback (the
    # manager may load after Storage Manager)
    manager = backup_mod.backup_manager(hass)
    if manager is not None and hasattr(manager, "async_subscribe_events"):
        entry.async_on_unload(manager.async_subscribe_events(_backup_changed))
    entry.async_on_unload(
        hass.bus.async_listen(EVENT_STATE_CHANGED, _backup_changed, event_filter=_is_backup)
    )

    @callback
    def _is_rename(event_data: er.EventEntityRegistryUpdatedData) -> bool:
        return event_data["action"] == "update" and "old_entity_id" in event_data

    async def _renamed(event: Event[er.EventEntityRegistryUpdatedData]) -> None:
        data = event.data
        if data["action"] == "update" and "old_entity_id" in data:
            await coordinator.async_follow_rename(data["old_entity_id"], data["entity_id"])

    # rules follow an entity that is renamed (renames.py)
    entry.async_on_unload(
        hass.bus.async_listen(er.EVENT_ENTITY_REGISTRY_UPDATED, _renamed, event_filter=_is_rename)
    )

    @callback
    def _is_device_removal(event_data: dr.EventDeviceRegistryUpdatedData) -> bool:
        return event_data["action"] == "remove"

    async def _sync_after_device() -> None:
        try:
            await coordinator.async_sync_package(automatic=True)
        except Exception:  # noqa: BLE001 - the next start or nightly run writes it
            _LOGGER.warning("Package file not rewritten after a device was removed", exc_info=True)

    @callback
    def _device_removed(event: Event[dr.EventDeviceRegistryUpdatedData]) -> None:
        # a removed device takes its rule along; a re-paired one is a new device
        if coordinator.forget_device_rule(event.data["device_id"]):
            coordinator.async_update_listeners()
            if coordinator.store.data.rule_excluded:
                # a "don't record" rule went with it: its entities are recorded again
                hass.async_create_task(_sync_after_device(), "storage_manager_package_after_device")

    entry.async_on_unload(
        hass.bus.async_listen(
            dr.EVENT_DEVICE_REGISTRY_UPDATED, _device_removed, event_filter=_is_device_removal
        )
    )

    async def _hourly(_now: datetime) -> None:
        if not coordinator.database_ready:
            return  # nothing to purge in a database that is not there
        try:
            await coordinator.async_run_retention(include_drop=True, include_daily=False)
        except Exception as err:  # noqa: BLE001 - logged once an hour, the next hour tries again
            if not stopped_by_unload(err):  # a reload stopped it: no failure
                _LOGGER.warning("Hourly retention run failed", exc_info=True)

    async def _daily(_now: datetime) -> None:
        # one failing step must not keep the others (the nightly run) from running
        for step in (
            coordinator.async_sweep_statistics_off,
            coordinator.async_prune_undo,
            # Home Assistant's own job while its number is raised: also without the nightly run
            coordinator.async_keep_standard,
        ):
            try:
                await step()
            except Exception as err:  # noqa: BLE001 - logged, the next step still runs
                if not stopped_by_unload(err):  # a reload stopped it: no failure
                    _LOGGER.warning("Daily step %s failed", step.__name__, exc_info=True)
        # every day: a new device under the id of a rule is known at the next start
        coordinator.renames.remember()
        # a reload meanwhile closed this instance: the new one runs tomorrow
        if coordinator.options[CONF_NIGHTLY_RUN] and not coordinator.lock.closed:
            await coordinator.async_nightly("schedule")
        elif not coordinator.lock.closed:
            # what the standard left of archived entities (it runs without the others)
            try:
                await coordinator.influx.archive.async_run()
            except Exception as err:  # noqa: BLE001 - logged, tomorrow tries again
                if not stopped_by_unload(err):  # a reload stopped it: no failure
                    _LOGGER.warning("Archive run failed", exc_info=True)

    async def _database() -> None:
        await coordinator.async_start_database()
        if not coordinator.database_ready:
            return  # no connection: the daily step sweeps once there is one
        # statistics switched off before the restart: clear what was compiled since
        try:
            await coordinator.async_sweep_statistics_off()
        except Exception as err:  # noqa: BLE001 - logged; the daily step tries again
            if not stopped_by_unload(err):  # a reload stopped it: no failure
                _LOGGER.warning("Clearing switched-off statistics failed", exc_info=True)

        await _influx(dt_util.now())

    async def _influx(now: datetime) -> None:
        try:
            await coordinator.async_influx_tick(now)
        except Exception:  # noqa: BLE001 - logged; the next hour tries again
            _LOGGER.warning("The hourly run for InfluxDB failed", exc_info=True)

    async def _influx_watch(_now: datetime) -> None:
        try:
            await coordinator.async_influx_watch()
        except Exception:  # noqa: BLE001 - logged; tried again soon
            _LOGGER.warning("Looking after InfluxDB failed", exc_info=True)

    @callback
    def _influx_entry(change: ConfigEntryChange, changed: ConfigEntry) -> None:
        # connected or removed: the filter file goes with the connection
        if changed.domain == INFLUX_DOMAIN and change is not ConfigEntryChange.UPDATED:
            coordinator.influx.follow_soon()

    entry.async_on_unload(
        async_dispatcher_connect(hass, SIGNAL_CONFIG_ENTRY_CHANGED, _influx_entry)
    )

    async def _started(_hass: HomeAssistant) -> None:
        coordinator.mark_started()
        # not during setup: Home Assistant cancels a setup that waits on a
        # busy recorder; in the background it does not hold up the start
        entry.async_create_background_task(hass, _database(), f"{DOMAIN}_database_start")

    entry.async_on_unload(async_at_started(hass, _started))

    async def _analysis(_now: datetime) -> None:
        coordinator.schedule_daily_analysis()

    async def _small_backup(now: datetime) -> None:
        try:
            made = await coordinator.async_small_backup_tick(now)
        except Exception:  # noqa: BLE001 - logged once an hour, the next hour tries again
            _LOGGER.warning("Small backup failed", exc_info=True)
        else:
            if made:
                await coordinator.async_request_refresh()

    # between Home Assistant's nightly purge, its own backup and the runs below
    entry.async_on_unload(async_track_time_change(hass, _small_backup, minute=52, second=0))
    # Hourly for "keep nothing", daily after HA's own nightly purge (04:12)
    entry.async_on_unload(async_track_time_change(hass, _hourly, minute=17, second=0))
    # Home Assistant works out the last hour's statistics just after the hour
    entry.async_on_unload(async_track_time_change(hass, _influx, minute=7, second=0))
    entry.async_on_unload(async_track_time_change(hass, _influx_watch, second="/15"))
    entry.async_on_unload(async_track_time_change(hass, _daily, hour=4, minute=37, second=0))
    entry.async_on_unload(
        async_track_time_change(
            hass,
            _analysis,
            hour=int(coordinator.options[CONF_ANALYSIS_HOUR]),
            minute=5,
            second=0,
        )
    )

    @callback
    def _stopping(_event: Event) -> None:
        # the entry is not unloaded when Home Assistant stops: a running
        # analysis would keep reading in the recorder's thread until it closes
        coordinator.stop_analysis()
        # a folder scan (of /media, say) would keep a thread busy in the shutdown
        coordinator.cancel_folder_scan()
        # reading a damaged copy too; hours being written end after a statistic
        coordinator.rescue.stop()
        # written with the time of the stop: notices wait until the next start
        coordinator.store.schedule_save()

    entry.async_on_unload(hass.bus.async_listen_once(EVENT_HOMEASSISTANT_STOP, _stopping))
    entry.async_on_unload(entry.add_update_listener(_async_reload))
    return True


async def _async_reload(hass: HomeAssistant, entry: StorageConfigEntry) -> None:
    coordinator = entry.runtime_data
    if coordinator.options_in_place(entry.options):
        # thresholds, keep counts, switches: read where they are used, so no
        # reload (which would wait for a running change and say "not loaded"
        # meanwhile); only the hour of the analysis needs its timer anew
        await coordinator.async_refresh()
        return
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: StorageConfigEntry) -> bool:
    """Unload a config entry."""
    await entry.runtime_data.async_finish_changes()
    try:
        unloaded = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    except BaseException:
        # this instance stays: it may change the database again
        entry.runtime_data.reopen_changes()
        raise
    if unloaded:
        # written now, and no later write of this instance overwrites what
        # the instance after a reload saves
        await entry.runtime_data.settings_copy.async_close()
        await entry.runtime_data.store.async_close()
        panel.async_unregister(hass)
    else:
        entry.runtime_data.reopen_changes()
    return unloaded


async def async_remove_entry(hass: HomeAssistant, entry: StorageConfigEntry) -> None:
    """Remove the managed package file, stored data and repairs."""
    repairs.async_clear_issues(hass)
    info = await hass.async_add_executor_job(
        recorder_config.detect_packages, hass.config.config_dir
    )
    if info.file is not None and not await hass.async_add_executor_job(
        recorder_config.package_readable, info
    ):
        # edited by hand and not readable: what it keeps is unknown, so it stays
        _LOGGER.warning("%s is not valid YAML and was left as it is", info.file)
        await _async_tell_settings_kept(hass, info, None)
    elif info.file is not None:
        block = await hass.async_add_executor_job(recorder_config.read_package, info)
        # how long history is kept stays: without it the recorder falls back to
        # its default, and the next nightly purge deletes what was meant to stay
        kept = {k: block[k] for k in recorder_config.SETTING_KEYS if k in block}
        # something of the user's own in it stays beside it
        written: dict[str, Any] = {}
        try:
            written = (await ManagerStore(hass).async_load()).package_written
        except Exception:  # noqa: BLE001 - not readable: a copy too many does no harm
            _LOGGER.warning("The stored settings could not be read", exc_info=True)
        await hass.async_add_executor_job(recorder_config.keep_edited, info, written)
        await hass.async_add_executor_job(recorder_config.write_package, info, kept)
        if kept:
            await _async_tell_settings_kept(hass, info, kept)
    if await hass.async_add_executor_job(influx_filter.write, info, None) is not None:
        for influx in hass.config_entries.async_loaded_entries(INFLUX_DOMAIN):
            hass.config_entries.async_schedule_reload(influx.entry_id)
    # all files: the settings and history, the analysis, and the earlier states
    await ManagerStore(hass).async_remove()
    await settings_copy.async_remove_store(hass)
    await folder_explorer.async_remove_store(hass)


async def _async_tell_settings_kept(
    hass: HomeAssistant, info: recorder_config.PackagesInfo, kept: dict[str, Any] | None
) -> None:
    """A notification: the package file with the recorder settings stays.

    ``kept`` None: the file could not be read and stays whole.
    """
    texts = await translation.async_get_translations(
        hass, hass.config.language, "exceptions", {DOMAIN}
    )
    key = "removed_package_unreadable" if kept is None else "removed_settings_kept"
    message = texts.get(f"component.{DOMAIN}.exceptions.{key}.message") or (
        "Storage Manager was removed. Its recorder settings ({settings}) stay in {file}."
    )
    kept = kept or {}
    try:
        where = str(Path(str(info.file)).relative_to(hass.config.config_dir))
    except ValueError:
        where = str(info.file)
    settings = ", ".join(f"{k}: {v}" for k, v in kept.items())
    persistent_notification.async_create(
        hass,
        message.format(settings=settings, file=where),
        title="Storage Manager",
        notification_id=f"{DOMAIN}_removed",
    )
