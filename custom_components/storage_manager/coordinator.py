"""Coordinator and actions for Storage Manager."""

from __future__ import annotations

import asyncio
from collections.abc import Awaitable, Callable, Mapping
from datetime import datetime, timedelta
from functools import partial
import logging
import time
from typing import Any, NotRequired, TypedDict

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import CoreState, HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import (
    entity_registry as er,
)
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.helpers.hassio import is_hassio
from homeassistant.helpers.recorder import get_instance
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from . import (
    addons,
    cleanup,
    database,
    db_storage_import,
    dead,
    disk,
    emergency,
    entity_list,
    estimate,
    event_retention,
    explorer,
    external_backups,
    files,
    folder_explorer,
    grafana,
    group_rules,
    health,
    influx_archive,
    influx_keep,
    influx_pick,
    influx_setup,
    influx_types,
    logs,
    network_search,
    recorder_config,
    recorder_usage,
    repack,
    rescue,
    retention,
    safety,
    settings_copy,
    small_backups,
    statistic_move,
    statistics_age,
    switched_off,
    thinning,
    undo,
    undo_service,
    unused_statistics,
    write_heatmap,
)
from . import backups as backup_mod
from . import usage as usage_mod
from .advice import Advice, EntityAdvice, Recommendation
from .advisor import EntityFacts, WhatIf
from .analysis_types import Analysis, EntityInfo, Progress
from .cleanup import CleanupService
from .const import (
    ADDONS_MAX_AGE,
    ANALYSIS_MAX_AGE,
    ANALYSIS_PAUSE_AFTER_FAILURE,
    ANALYSIS_PAUSE_AFTER_STOP,
    BACKUPS_MAX_AGE,
    BREAKDOWN_MAX_AGE,
    CONF_ANALYSIS_HOUR,
    CONF_BACKUP_ROTATION,
    CONF_LOW_SPACE_PERCENT,
    CONF_UPDATE_INTERVAL,
    DEFAULT_OPTIONS,
    DOMAIN,
    EVENT_NIGHTLY_RUN,
    FILES_MAX_AGE,
    HA_DEFAULT_KEEP_DAYS,
    PACKAGE_AT_START,
    PACKAGE_DAYS_OURS,
    PACKAGE_EXPECTED,
    RULES_START_GRACE,
    SAMPLE_INTERVAL_MIN,
    SCHEMA_MAX_AGE,
    SIGNAL_UPDATED,
)
from .dead import DeadEntities
from .emergency import Emergency, EventType
from .entity_list import EntityList
from .errors import ClosingLock, stopped_by_unload
from .event_retention import EventRetention
from .group_rules import GroupRules
from .influx import Influx
from .keep_longer import KeepLonger
from .lean_templates import LeanTemplates, Removed, SetUp
from .notifications import Notifier
from .outlook import InAYear, Outlook
from .overview_types import Overview
from .purge_watch import PurgeWatch
from .recorder_settings import (
    ExclusionOrphans,
    GuiRecorder,
    OrphansRemoved,
    RecorderSettings,
    RecorderStatus,
    SettingsApplied,
)
from .renames import Renames
from .retention import Retention
from .safety_service import Safety
from .small_backups import SmallBackups
from .statistics_age import StatisticsAge
from .store import ManagerStore, SmallState, is_damaged
from .switched_off import SwitchedOff
from .thinning import BackupThinning
from .undo_service import UndoService
from .unused_statistics import SwitchedOn, Unused, UnusedStatistics
from .watch import PostDisableWatch

_LOGGER = logging.getLogger(__name__)

# seconds an open repair is given before a needed number of days is written
REPAIR_OPEN = 600


class NightlyRun(TypedDict):
    """What a nightly run did, also the data of its event."""

    trigger: str
    # entities purged by their retention, and those archived
    entities: int
    archived: int
    statistics_rows: int
    event_rows: int
    backups_bytes: int
    seconds: float
    errors: list[str]
    # cut short by a reload
    interrupted: NotRequired[bool]


class StorageCoordinator(DataUpdateCoordinator[Overview]):
    """Collects disk/database/backup data and executes cleanups."""

    config_entry: ConfigEntry

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry, store: ManagerStore) -> None:
        """Initialize."""
        self.options = {**DEFAULT_OPTIONS, **entry.options}
        self.setup_at = time.time()
        self.undo = UndoService(self)
        self.dead = DeadEntities(self)
        self.statistics_age = StatisticsAge(self)
        self.recorder_settings = RecorderSettings(self)
        self.db_storage_import = db_storage_import.DbStorageImport(self)
        self.renames = Renames(self)
        self.thinning = BackupThinning(self)
        self.small_backups = SmallBackups(self)
        self.group_rules = GroupRules(self)
        self.notifier = Notifier(self)
        self.event_retention = EventRetention(self)
        self.keep_longer = KeepLonger(self)
        self.purge_watch = PurgeWatch(self)
        self.outlook = Outlook(self)
        self.statistic_move = statistic_move.StatisticMove(self)
        self.rescue = rescue.Rescue(self)
        self.influx = Influx(self)
        self.grafana = grafana.Grafana(self)
        self.lean_templates = LeanTemplates(self)
        self.folders = folder_explorer.FolderExplorer(self)
        self.emergency = Emergency(self)
        self.retention = Retention(self)
        self.safety = Safety(self)
        self.entity_list = EntityList(self)
        self.unused = UnusedStatistics(self)
        self.advice = Advice(self)
        self.cleanup = CleanupService(self)
        self.watch = PostDisableWatch(self)
        self.switched_off = SwitchedOff(self)
        self.settings_copy = settings_copy.SettingsCopy(self)
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=DOMAIN,
            update_interval=timedelta(minutes=int(self.options[CONF_UPDATE_INTERVAL])),
        )
        self.store = store
        self._lock = ClosingLock()
        self._cache: dict[str, Any] = {}
        self._cache_at: dict[str, float] = {}
        self._last_sample = 0.0
        self.packages = recorder_config.PackagesInfo(mode=None, directory=None, file=None)
        self.excluded_at_start: list[str] = []
        self.package_at_start: dict[str, Any] = {}
        self.package_expected: dict[str, Any] = {}
        # the package file as it is now
        self.package_found: dict[str, Any] = {}
        # the user's own line is gone, and the number is not in the package file yet
        self.days_to_write = False
        # when the repair last asked about it: it may still be open
        self._days_asked_at: float | None = None
        # whether Storage Manager wrote the number of days the recorder started with
        self.package_days_ours = True
        self.locked_settings: dict[str, Any] = {}
        self.core_entity_options = recorder_config.core_entity_options()
        self.yaml_filters: recorder_config.YamlFilters = {}
        # the recorder schema check (async_schema); None until it ran
        self.schema: database.Schema | None = None
        # The database is read only once Home Assistant has started and the
        # recorder is connected (async_start_database): at startup the
        # recorder can be busy for minutes (a migration, a slow or remote
        # database), and a setup that waits on it is cancelled by Home
        # Assistant's bootstrap after 300 seconds.
        self.database_ready = False
        # a failing background analysis is logged as a warning once
        self._analysis_warned = False
        self.analysis_running = False
        # the analysis runs as a task of its own; who asks meanwhile joins it
        self._analysis_task: asyncio.Task[Analysis] | None = None
        self._analysis_forced = False
        # no scheduled analysis before this time (after a stop or a failure)
        self._auto_analysis_after = 0.0
        # set by Stop alone: it holds for the measurement after a change too
        self._stopped_until = 0.0
        # when Home Assistant had started (0: before this instance; a reload)
        self._running_since: float | None = 0.0 if hass.state is CoreState.running else None
        self.busy: str | None = None
        self._analysis_control: database.AnalysisControl | None = None
        self._failing: set[str] = set()  # cached parts that could not be read last time
        self.analysis_progress: Progress | None = None
        self._progress_sent = 0.0

    # ------------------------------------------------------------------
    # setup
    # ------------------------------------------------------------------

    async def async_detect_packages(self) -> None:
        """(Re-)detect the packages directory."""
        self.packages = await self.hass.async_add_executor_job(
            recorder_config.detect_packages, self.hass.config.config_dir, self.packages
        )
        self.package_found = await self.hass.async_add_executor_job(
            recorder_config.read_package, self.packages
        )

    async def async_look_at_package(self) -> None:
        """The packages line and the file as they are now (a repair is open)."""
        await self.async_detect_packages()
        await self.async_refresh_locked(ask=True)
        await self.async_read_package()
        await self.recorder_settings.async_look_who_waits()

    async def async_read_package(self) -> None:
        """The file as it is now, not as the start found it (a write comes)."""
        self.package_found = await self.hass.async_add_executor_job(
            recorder_config.read_package, self.packages
        )
        await self._async_forget_missing_file()

    async def _async_forget_missing_file(self) -> None:
        # with a folder, but without the file (one that cannot be read stays as it is)
        gone = self.packages.available and not await self.hass.async_add_executor_job(
            recorder_config.package_exists, self.packages
        )
        if gone and self.store.data.package_written:
            # deleted, or not restored with a backup: what is stored as written is
            # not there, so the next write brings the file back
            _LOGGER.warning("The recorder package file is missing; it is written again")
            self.store.data.package_written = {}
            self.store.schedule_save()

    async def async_prepare(self) -> None:
        """One-time preparation before the first refresh."""
        await self.async_detect_packages()
        hass = self.hass
        current = self.package_found
        # what the recorder runs with: the file as it was when Home Assistant
        # started, not as a reload finds it (the restart is still due then)
        self.package_at_start = hass.data.setdefault(PACKAGE_AT_START, current)
        self.excluded_at_start = recorder_config.block_entities(self.package_at_start)
        self.locked_settings = await hass.async_add_executor_job(
            recorder_config.user_locked_settings, hass.config.config_dir
        )
        data = self.store.data
        if not data.package_written and data.excluded_written:
            # stored by 0.1.x: only entities were managed
            data.package_written = recorder_config.build_block(data.excluded_written, {}, {})
        adopted = not data.package_written and bool(current)
        if adopted:
            # package file exists but the store was lost: adopt the file
            data.excluded = recorder_config.block_entities(current)
            data.filters = recorder_config.block_filters(current)
            data.settings = recorder_config.block_settings(current)
            # statistics switched off (customize: state_class null) stay off
            data.stats_off = sorted(
                e for e in current.get(recorder_config.CUSTOMIZE_KEY) or [] if isinstance(e, str)
            )
            self.lean_templates.adopt(current)
            # templates of the user's own are not taken over: they stay in the file
            data.package_written = recorder_config.build_block(
                data.excluded,
                data.filters,
                data.settings,
                data.stats_off,
                self.recorder_settings.desired_block().get(recorder_config.TEMPLATE_KEY),
            )
        try:
            # types and ranges only: a setting locked in YAML since is no damage
            recorder_config.validate_settings(data.settings, set())
        except ValueError:
            # a value the recorder would refuse: it would not load at all
            if "settings" not in data.unreadable:
                data.unreadable.append("settings")
        written = current or data.package_written
        if data.unreadable and written:
            # a damaged store: the recorder keeps what the file says (above
            # all its retention) instead of losing it with the next write; the
            # file as found at the start, which also holds when the stored copy
            # of it is damaged too
            _LOGGER.warning(
                "Stored %s could not be read; taken from the recorder package file",
                ", ".join(data.unreadable),
            )
            if "excluded" in data.unreadable:
                rules = set(data.rule_excluded)
                data.excluded = [
                    e for e in recorder_config.block_entities(written) if e not in rules
                ]
            if "filters" in data.unreadable:
                data.filters = recorder_config.block_filters(written)
            if "settings" in data.unreadable:
                data.settings = recorder_config.block_settings(written)
            kept = recorder_config.block_settings(written).get("purge_keep_days")
            if "retention" in data.unreadable and kept:
                # who is kept longer is not known: the raised number stays for everyone
                data.settings["purge_keep_days"] = kept
            data.unreadable = []
            self.store.schedule_save()
        # a file taken over: only the number an entity kept longer needs is ours
        ours = self.keep_longer.needed() if adopted else None
        self.package_days_ours = hass.data.setdefault(
            PACKAGE_DAYS_OURS,
            current.get("purge_keep_days") == (ours or data.package_written.get("purge_keep_days")),
        )
        self.recorder_settings.forget_sweeps()
        # what should have been in force since the start, also when the file is gone
        self.package_expected = hass.data.setdefault(
            PACKAGE_EXPECTED, current or dict(data.package_written)
        )
        await self._async_forget_missing_file()
        data.excluded_written = recorder_config.block_entities(data.package_written)
        self.yaml_filters = recorder_config.summarize_filters(
            await recorder_config.async_yaml_recorder_config(self.hass)
        )

    async def async_start_database(self) -> None:
        """The database parts, once the recorder is connected (after the start)."""
        if not await get_instance(self.hass).async_db_ready:
            # the recorder gave up connecting: every database read would fail
            _LOGGER.warning(
                "The recorder has no database connection; Storage Manager's "
                "database functions stay off until Home Assistant restarts"
            )
            # the parts outside the database (the file scan waited for the start)
            await self.async_refresh()
            return
        self.database_ready = True
        self.keep_longer.settle()
        try:
            await self.async_sync_package(automatic=True)  # the standard it took over
        except OSError:
            # a full disk: the panel shows the file as not written
            _LOGGER.warning("Writing the recorder package file failed", exc_info=True)
        await self.async_schema()
        # directly, not through the debouncer: in its cool-down the refresh
        # (and the analysis it starts) would come seconds later, unawaited
        await self.async_refresh()

    # ------------------------------------------------------------------
    # data collection
    # ------------------------------------------------------------------

    def _stale(self, key: str, max_age: float) -> bool:
        return time.time() - self._cache_at.get(key, 0) > max_age

    async def cached(self, key: str, max_age: float, factory: Callable[[], Awaitable[Any]]) -> Any:
        if key not in self._cache or self._stale(key, max_age):
            try:
                self._cache[key] = await factory()
            except Exception as err:  # noqa: BLE001 - keep other data flowing
                # tried again with later updates: said once, and when it works again
                level = logging.DEBUG if key in self._failing else logging.WARNING
                _LOGGER.log(level, "Collecting %s failed: %s", key, err)
                self._failing.add(key)
                self._cache.setdefault(key, None)
            else:
                if key in self._failing:
                    self._failing.discard(key)
                    _LOGGER.info("Collecting %s works again", key)
            self._cache_at[key] = time.time()
        return self._cache[key]

    def cached_value(self, key: str) -> Any:
        """The last value a cached collector returned, without running it."""
        return self._cache.get(key)

    def invalidate(self, *keys: str) -> None:
        """Force re-collection of cached parts on the next refresh."""
        for key in keys or tuple(self._cache_at):
            self._cache_at.pop(key, None)

    async def _async_update_data(self) -> Overview:
        hass = self.hass
        try:
            usage = await hass.async_add_executor_job(disk.local_disk_usage, hass.config.config_dir)
        except OSError as err:
            raise UpdateFailed(f"Cannot read disk usage: {err}") from err

        if self.database_ready and self.schema is not None and not self.schema["ok"]:
            # a failed check (the recorder starting, a database restarting)
            # is repeated with every update until it passes
            await self.async_schema()

        if self.days_to_write and (
            self._days_asked_at is None or time.monotonic() - self._days_asked_at > REPAIR_OPEN
        ):
            # the repair was closed without a yes, or the disk was full
            await self.async_refresh_locked()

        now = time.time()
        if now - self._last_sample >= SAMPLE_INTERVAL_MIN * 60 - 30:
            self.store.add_sample(usage["used"], usage["total"])
            self._last_sample = now

        breakdown: disk.Node | None = await self.cached(
            "breakdown",
            BREAKDOWN_MAX_AGE,
            lambda: disk.async_supervisor_breakdown(hass),
        )
        installed: list[addons.Installed] | None = await self.cached(
            "addons", ADDONS_MAX_AGE, lambda: addons.async_installed(hass)
        )
        if self._running_since is None and "files" not in self._cache:
            # the walk through the config folder waits until Home Assistant has
            # started: it does not slow the start (the panel says "not known yet")
            files_scan: files.Scan | None = None
        else:
            files_scan = await self.cached(
                "files",
                FILES_MAX_AGE,
                lambda: hass.async_add_executor_job(files.scan, hass.config.config_dir),
            )
        if files_scan is not None:
            files_scan = files.with_kept(files_scan, self.store.data.kept_files)
        backup_list: backup_mod.Listing | None = await self.cached(
            "backups", BACKUPS_MAX_AGE, lambda: backup_mod.async_list(hass)
        )

        analysis = self.store.data.analysis
        db_size = await database.async_database_size(hass, analysis)
        if not self.analysis_paused() and (
            analysis is None or now - float(analysis.get("generated_at", 0)) > ANALYSIS_MAX_AGE
        ):
            self.async_schedule_analysis()

        listed = backup_list["backups"] if backup_list else []
        plan = self.backup_plan(backup_list)
        plan_deletable = sum(p["local_size"] for p in plan if p["action"] == "delete_local")
        backup_deletable = plan_deletable if self.options[CONF_BACKUP_ROTATION] else 0
        file_safe = files_scan["reclaimable_safe"] if files_scan is not None else 0
        orphans = self.orphans()
        # attribute rows no state uses: nothing of Home Assistant removes them
        totals = (analysis or {}).get("totals") or {}
        unused_attributes = int(totals.get("loose_attribute_bytes") or 0)
        freelist = int((analysis or {}).get("freelist_bytes") or 0)
        repack_plan = await repack.async_plan(hass, database.sqlite_path(hass), usage["free"])
        if repack_plan is not None:
            freelist = repack_plan["free_pages_bytes"]
        # parts of the reclaimable space not known yet: they count as 0 in the
        # total, and the panel, the sensor and the repair issue say so
        unknown = [
            part
            for part, known in (
                ("backups", backup_list is not None),
                ("files", files_scan is not None),
                ("orphans", analysis is not None),
                ("unused_attributes", analysis is not None),
                ("repack", repack_plan is not None or analysis is not None),
            )
            if not known
        ]

        # read from the database: only after the start (see database_ready)
        potential = unused = dead = switched_off = None
        if self.database_ready:
            potential = await self.advice.async_retention_potential()
            unused = await self.unused.async_summary()
            dead = await self.dead.async_summary()
            switched_off = await self.switched_off.async_summary()
        self.keep_longer.check()
        # neighbours of entities disabled lately: did one fail since?
        self.watch.check(now)
        backup_info: health.BackupInfo | None = await self.cached(
            "backup_info", BACKUPS_MAX_AGE, lambda: health.async_backup_info(hass)
        )

        fc = disk.forecast(self.store.data.samples, now)
        percent_used = round(usage["used"] / usage["total"] * 100, 1) if usage["total"] else 0
        problems = self.problems(percent_used, usage["free"], backup_info)

        result: Overview = {
            "updated_at": dt_util.utcnow().isoformat(),
            "is_hassio": is_hassio(hass),
            "disk": {**usage, "percent_used": percent_used},
            "breakdown": breakdown,
            "addon_names": addons.names(installed),
            "addons": addons.sizes(breakdown, installed),
            "lean_templates": self.lean_templates.summary(),
            "forecast": fc,
            "database": {
                "size": db_size,
                "dialect": (analysis or {}).get("dialect"),
                "engine": database.engine(hass),
                "schema": self.schema,
                "keep_days": self.standard_days(),
                "analysis_at": (analysis or {}).get("generated_at"),
                "analysis_running": self.analysis_running,
                "analysis_progress": self.analysis_progress,
                "freelist_bytes": freelist,
                "orphan_entities": len(orphans["entities"]) if analysis else None,
                "orphan_entity_bytes": orphans["entity_bytes"] if analysis else None,
                "orphan_statistics": len(orphans["statistics"]) if analysis else None,
                "orphan_statistic_bytes": orphans["statistic_bytes"] if analysis else None,
                "obsolete": (analysis or {}).get("obsolete"),
                "unused_attribute_rows": (
                    int(totals.get("loose_attribute_rows") or 0) if analysis else None
                ),
                "repack": repack_plan,
                "integrity": self.store.data.integrity,
            },
            "backups": {
                "available": backup_list is not None,
                "count": len(listed),
                "local_count": sum(1 for b in listed if b["local_agents"]),
                "local_total": backup_list["local_total"] if backup_list else 0,
                "small": backup_list["small"] if backup_list else {},
                "rotation_enabled": bool(self.options[CONF_BACKUP_ROTATION]),
                "thinning_paused": self.thinning.paused(),
                "deletable_bytes": plan_deletable,
                "deletable_count": sum(1 for p in plan if p["action"] == "delete_local"),
                "only_local_count": sum(1 for p in plan if not p.get("remote_agents")),
            },
            "files": files_scan,
            "reclaimable": {
                "backups": backup_deletable,
                "files": file_safe,
                "orphans": orphans["entity_bytes"],
                "unused_attributes": unused_attributes,
                "repack": freelist,
                "total": (
                    backup_deletable
                    + file_safe
                    + orphans["entity_bytes"]
                    + unused_attributes
                    + freelist
                ),
                "unknown": unknown,
            },
            "recorder": self.recorder_status(),
            "emergency": usage["free"] < safety.EMERGENCY_BELOW,
            "retention_potential": potential,
            "logging": {
                "debug": logs.debug_sources(hass),
                "log_bytes": await hass.async_add_executor_job(
                    logs.log_file_size, hass.config.config_dir
                ),
            },
            "heavy_writers": self.store.data.heavy_writers,
            "nightly_purge": self.purge_watch.status(),
            "unused_statistics": unused,
            "dead_entities": dead,
            "switched_off": switched_off,
            "post_disable": self.watch.summary(),
            "problems": problems,
            "problems_unknown": [] if backup_info is not None else ["backups"],
            "usage_unknown": self.entity_list.usage_unknown(),
            "usage_unseen": self.entity_list.usage_unseen(),
            "system_log": self.system_log_events(),
            "freed_total": self.store.data.freed_total,
            "busy": self.busy,
            "open_recommendations": [],
        }
        result["open_recommendations"] = [r["id"] for r in self.advice.recommendations(result)]
        return result

    def problems(
        self, percent_used: float, free: int, backup_info: health.BackupInfo | None
    ) -> list[str]:
        """What needs a look now, for automations (the problem sensor).

        - low_space: free space below the warning threshold of the options
        - backups: the backup protection is red (no backup with the
          database, or the last one failed)
        - database_damaged: the last integrity check found damage
        - small_backups: the small backups failed several times in a row
        - influxdb: InfluxDB has not answered for an hour, or the copy of the
          long-term statistics has not worked for a day
        - influxdb_archive: archived history could not be confirmed there for
          a day, or a value goes before it is
        - influxdb_refused: InfluxDB does not take the values of an entity
        """
        found = []
        if 100 - percent_used < float(self.options[CONF_LOW_SPACE_PERCENT]):
            found.append("low_space")
        if backup_info is not None:
            checks = health.backup_checks(
                backup_info,
                disk_free=free,
                attestations=self.store.data.attestations,
                now=dt_util.utcnow(),
                external=self.external_backups(),
            )
            if health.summary(checks) == health.ERROR:
                found.append("backups")
        if is_damaged(self.store.data.integrity):
            found.append("database_damaged")
        if self.small_backups.failing:
            found.append("small_backups")
        return found + self.influx.problems()

    # ------------------------------------------------------------------
    # analysis
    # ------------------------------------------------------------------

    @callback
    def async_schedule_analysis(self) -> None:
        """Run the database analysis in the background (joins a running one)."""
        self.config_entry.async_create_background_task(
            self.hass, self._async_analysis_quietly(), f"{DOMAIN}_analysis"
        )

    async def _async_analysis_quietly(self) -> None:
        """Background analysis: a stop or a shutting-down recorder is not an error."""
        try:
            await self.async_run_analysis()
        except database.AnalysisCancelled:
            _LOGGER.debug("Background analysis stopped")
        except Exception as err:  # noqa: BLE001 - e.g. recorder shutting down
            if self.hass.is_stopping or not self.database_ready:
                _LOGGER.debug("Background analysis failed: %s", err)
            elif not self._analysis_warned:
                # a real fault (a query, not an away database) shows once in the log;
                # the analysis tries again every hour, the panel keeps the last sizes
                self._analysis_warned = True
                _LOGGER.warning("Background analysis failed: %s", err, exc_info=True)
            else:
                _LOGGER.debug("Background analysis failed again: %s", err)

    def stop_analysis(self) -> bool:
        """Ask a running analysis to stop after the current chunk."""
        if self._analysis_control is None:
            return False
        self._analysis_control.stop.set()
        return True

    async def async_finish_changes(self) -> None:
        """Let a running change of the database finish and start no new one.

        Unloading (a reload after the options were saved) waits here: the next
        instance has a lock of its own and would start a second change beside
        this one, and this one would write its history over the next one's.
        Then the lock is closed: a change still waiting for it stops (see
        ClosingLock); this instance changes nothing any more.
        """
        self.stop_analysis()
        self.rescue.stop()
        await self.folders.async_close()
        if self._lock.closed:
            return  # closed already (an unload tried before)
        if self._lock.locked():
            _LOGGER.info("Waiting for the running change to finish before unloading")
        await self._lock.async_close()
        await self.rescue.async_close()

    def reopen_changes(self) -> None:
        """The unload failed: this instance stays and may change the database again."""
        self._lock.reopen()
        # the store is closed only after the platforms unloaded, so a failed
        # unload never closed it: nothing to reopen there
        self.folders.reopen()

    async def async_shutdown(self) -> None:
        """Stop a running analysis when the entry unloads."""
        self.stop_analysis()
        self.grafana.stop()
        await super().async_shutdown()

    def _on_progress(self, phase: str, share: float) -> None:
        """Progress from the executor thread."""
        self.hass.loop.call_soon_threadsafe(self._set_progress, phase, share)

    @callback
    def _set_progress(self, phase: str, share: float) -> None:
        if not self.analysis_running:
            return
        self.analysis_progress = {"phase": phase, "share": share}
        now = time.monotonic()
        if now - self._progress_sent >= 1 or share >= 1:
            self._progress_sent = now
            self.notify()

    async def async_schema(self, *, force: bool = False) -> database.Schema:
        """Whether the recorder schema has what Storage Manager's SQL needs.

        A recorder update can rename or drop a column. Then the functions with
        their own SQL (analysis, cleanups in the database, statistics by age,
        undo) are switched off with a repair issue instead of failing halfway.
        """
        cached = self.schema
        if (
            force
            or cached is None
            or not cached["ok"]
            or time.time() - float(cached.get("checked_at", 0)) > SCHEMA_MAX_AGE
        ):
            previous = self.schema
            try:
                cached = await database.async_check_schema(self.hass)
            except Exception as err:  # noqa: BLE001 - a check that fails must not break setup
                _LOGGER.debug("Could not read the recorder schema", exc_info=True)
                cached = {"ok": False, "missing": [], "error": str(err), "version": None}
            # a failed check is repeated with every update: said once, not each time
            same = previous is not None and all(
                previous.get(key) == cached.get(key) for key in ("ok", "missing", "error")
            )
            if not cached["ok"] and not same:
                _LOGGER.warning(
                    "The recorder schema lacks what Storage Manager needs (%s); "
                    "its database functions are off until an update",
                    ", ".join(cached["missing"]) or cached.get("error"),
                )
            self.schema = cached
        return cached

    async def async_require_schema(self) -> None:
        """Raise when the schema check failed (for actions started by a person)."""
        schema = await self.async_schema()
        if not schema["ok"]:
            raise HomeAssistantError("schema_unknown")

    async def async_run_analysis(self, *, force_sizes: bool = False) -> Analysis:
        """Analyze the recorder database now (stoppable, in chunks).

        Asked while an analysis runs, it waits for that one and returns its
        result: the analysis after a cleanup, the first after the start or
        the scheduled one often runs just when a person or an automation asks
        for one, which used to be refused as "already running". Asked to
        measure the table sizes again while a run without that is on, it
        waits for that run and then starts its own. The analysis is a task of
        its own: a caller that goes away (a closed panel) does not stop it;
        Stop does, for everyone waiting.
        """
        # a finished task is not running (the last one stays referenced)
        while (running := self._analysis_task) is not None and not running.done():
            if self._analysis_forced or not force_sizes:
                return await asyncio.shield(running)
            await asyncio.wait({running})
        task = self.config_entry.async_create_background_task(
            self.hass, self._async_analyze(force_sizes), f"{DOMAIN}_analysis_run"
        )
        self._analysis_task = task
        self._analysis_forced = force_sizes
        return await asyncio.shield(task)

    async def _async_analyze(self, force_sizes: bool) -> Analysis:
        """One analysis run (async_run_analysis starts it and lets others join)."""
        if self.hass.is_stopping:
            raise database.AnalysisCancelled("Analysis stopped")
        await self.async_require_schema()
        self.analysis_running = True
        self.analysis_progress = {"phase": "states", "share": 0.0}
        control = database.AnalysisControl(progress=self._on_progress)
        self._analysis_control = control
        self.notify()
        try:
            result = await database.async_analyze(
                self.hass, control, self.store.data.analysis, force_sizes=force_sizes
            )
            # bytes as Home Assistant measures them itself, where it offers its report
            self._set_progress("recorder", 0.0)
            try:
                if not control.stop.is_set():
                    await recorder_usage.async_adopt(self.hass, result)
            except Exception:  # noqa: BLE001 - an internal report: the own figures stay
                _LOGGER.debug("Recorder's usage report not taken over", exc_info=True)
            self.store.data.analysis = result
            self.store.analysis_changed()
            self.statistics_age.forget_gone()
            file_bytes = await database.async_database_size(self.hass, result)
            table_sizes = result.get("table_sizes") or {}
            freelist = result.get("freelist_bytes")
            if file_bytes and freelist is not None:
                # bytes in use: fresh from the page counts, unlike the cached
                # table sizes, and without the free pages a purge leaves behind
                self.store.add_db_sample(file_bytes, max(file_bytes - freelist, 0), live=True)
            else:
                self.store.add_db_sample(
                    file_bytes, int(sum(table_sizes.values())) if table_sizes else file_bytes
                )
            self.invalidate_usage()
            await self.purge_watch.async_update(result)
            self.advice.update_writers(result)  # also asks for new health checks
            self.store.schedule_save()
            # it ran through: a Stop or failure before is over
            self._auto_analysis_after = self._stopped_until = 0.0
        except database.AnalysisCancelled:
            # stopped (too heavy now?): the scheduled start waits a day instead
            # of running again with the next update
            self._auto_analysis_after = time.time() + ANALYSIS_PAUSE_AFTER_STOP
            self._stopped_until = self._auto_analysis_after
            raise
        except Exception:
            # failing again with every update would read the database each time
            self._auto_analysis_after = time.time() + ANALYSIS_PAUSE_AFTER_FAILURE
            raise
        finally:
            self.analysis_running = False
            self.analysis_progress = None
            self._analysis_control = None
            await self.async_refresh()
        try:
            await self.async_apply_kind_auto()
        except Exception:  # noqa: BLE001 - the analysis itself succeeded
            _LOGGER.warning("Could not apply the rules to new sensors", exc_info=True)
        return result

    # ------------------------------------------------------------------
    # recorder: retention tiers and exclusions
    # ------------------------------------------------------------------

    def schedule_reanalysis(self) -> None:
        """Measure the effect once the queued purges are done.

        With fresh table sizes: the ones kept for a day still hold what was
        deleted, and would be spread over the entities that are left.
        """
        self._forget_table_sizes()

        async def _run() -> None:
            await database.async_wait_idle(self.hass)
            # a run that started before the change measures the old sizes:
            # wait for it, then measure again (two changes share that run)
            if (running := self._analysis_task) is not None and not running.done():
                await asyncio.wait({running})
                self._forget_table_sizes()
            if self.analysis_paused(after_change=True):
                # stopped (or Home Assistant stopping): a Stop holds for this too
                return
            await self._async_analysis_quietly()

        self.config_entry.async_create_background_task(self.hass, _run(), f"{DOMAIN}_reanalysis")

    def _forget_table_sizes(self) -> None:
        """The next analysis measures the table sizes again, also after a restart."""
        analysis = self.store.data.analysis
        if analysis is not None and analysis.get("table_sizes_at"):
            analysis["table_sizes_at"] = 0
            self.store.analysis_changed()

    def analysis_paused(self, *, after_change: bool = False) -> bool:
        """No analysis on its own now: stopped or failed lately, the database
        not ready, or Home Assistant stopping. A person can start one any time.

        After a change only a Stop holds, not a failure: the sizes shown
        must follow what was deleted.
        """
        until = self._stopped_until if after_change else self._auto_analysis_after
        return time.time() < until or not self.database_ready or self.hass.is_stopping

    def options_in_place(self, new: Mapping[str, Any]) -> bool:
        """Take changed options without a reload when that is enough.

        False when the hour of the analysis changed: its timer is set at setup.
        """
        merged = {**DEFAULT_OPTIONS, **new}
        if merged.get(CONF_ANALYSIS_HOUR) != self.options.get(CONF_ANALYSIS_HOUR):
            return False
        self.options = merged
        self.update_interval = timedelta(minutes=int(merged[CONF_UPDATE_INTERVAL]))
        # every cached part may depend on an option (thresholds, rotation)
        self.invalidate()
        return True

    def mark_started(self) -> None:
        """Home Assistant has started (called once by setup)."""
        if self._running_since is None:
            self._running_since = time.time()

    def rules_ready(self) -> bool:
        """Whether rules per device and integration may cut history now.

        Not while Home Assistant starts, and not in the minutes after: YAML
        helpers that read history (statistics, history_stats, filter) may
        not be set up yet, and an entity they read would look unused.
        """
        return (
            self.hass.state is CoreState.running
            and self._running_since is not None
            and time.time() - self._running_since >= RULES_START_GRACE
        )

    def schedule_daily_analysis(self) -> None:
        """The analysis at the chosen hour, unless paused."""
        if not self.analysis_paused():
            self.async_schedule_analysis()

    async def async_nightly(self, trigger: str) -> NightlyRun:
        """Retention tiers, statistics limits and backup thinning, then the event for own automations."""
        started = time.time()
        errors: list[str] = []
        # a step stopped by a reload (not one that ran while the unload waited)
        cut_short = False
        entities = statistics_rows = 0
        # one failing step must not stop the other or the event
        try:
            entities = await self.async_run_retention(include_drop=False, include_daily=True)
        except Exception as err:  # noqa: BLE001 - reported in the event and the log
            if not stopped_by_unload(err):  # a reload stopped it: no failure
                _LOGGER.warning("Nightly retention run failed: %s", err)
                errors.append(f"retention: {err}")
            else:
                cut_short = True
        archived = 0
        try:
            archived = await self.influx.archive.async_run()
        except Exception as err:  # noqa: BLE001 - reported in the event and the log
            if not stopped_by_unload(err):  # a reload stopped it: no failure
                _LOGGER.warning("Nightly archive run failed: %s", err)
                errors.append(f"archive: {err}")
            else:
                cut_short = True
        try:
            statistics_rows = await self.async_run_statistics_age()
        except Exception as err:  # noqa: BLE001 - reported in the event and the log
            if not stopped_by_unload(err):  # a reload stopped it: no failure
                _LOGGER.warning("Nightly statistics run failed: %s", err)
                errors.append(f"statistics: {err}")
            else:
                cut_short = True
        event_rows = 0
        try:
            event_rows = await self.event_retention.async_run()
        except Exception as err:  # noqa: BLE001 - reported in the event and the log
            if not stopped_by_unload(err):  # a reload stopped it: no failure
                _LOGGER.warning("Nightly event retention failed: %s", err)
                errors.append(f"events: {err}")
            else:
                cut_short = True
        backups = 0
        try:
            backups = await self.thinning.async_run(errors)
        except Exception as err:  # noqa: BLE001 - reported in the event and the log
            if not stopped_by_unload(err):  # a reload stopped it: no failure
                _LOGGER.warning("Nightly backup thinning failed: %s", err)
                errors.append(f"backups: {err}")
            else:
                cut_short = True
        summary: NightlyRun = {
            "trigger": trigger,
            "entities": entities,
            "archived": archived,
            "statistics_rows": statistics_rows,
            "event_rows": event_rows,
            "backups_bytes": backups,
            "seconds": round(time.time() - started, 1),
            "errors": errors,
        }
        if cut_short:
            # cut short by a reload: the next instance runs tomorrow
            summary["interrupted"] = True
        self.hass.bus.async_fire(EVENT_NIGHTLY_RUN, summary)
        return summary

    # ------------------------------------------------------------------
    # statistics nobody needs
    # ------------------------------------------------------------------

    # ------------------------------------------------------------------
    # inspector and time window
    # ------------------------------------------------------------------

    # ------------------------------------------------------------------
    # folder explorer
    # ------------------------------------------------------------------

    async def async_folder_roots(self) -> folder_explorer.Roots:
        """Folders that may be scanned, with their last scan."""
        return await self.folders.async_roots()

    async def async_folder_scan(self, root: str) -> explorer.Folder:
        """Scan one of the allowed roots (read-only) and show its top level."""
        return await self.folders.async_scan(root)

    async def async_outlook(self) -> InAYear | None:
        """The size of the database in a year, as things are and with the recommendations."""
        return await self.outlook.async_get()

    async def async_refresh_locked(self, *, ask: bool = False) -> None:
        """Read again which recorder settings the user's own YAML sets.

        A line removed there frees the setting before the restart: entities kept
        longer then need the number in the package file, or the recorder would
        come back with its default. ``ask``: a repair is open and asks before it
        writes over an edited file; closed without a yes, the next call writes
        (the entities page, or an update once the repair had its time).
        """
        before, standard = "purge_keep_days" in self.locked_settings, self.standard_days()
        try:
            self.locked_settings = await self.hass.async_add_executor_job(
                partial(
                    recorder_config.user_locked_settings, self.hass.config.config_dir, strict=True
                )
            )
        except Exception:  # noqa: BLE001 - being edited: what was read before holds
            _LOGGER.debug("configuration.yaml not readable now", exc_info=True)
            return
        if "purge_keep_days" in self.locked_settings:
            self.days_to_write = False
            return
        if before:
            self.keep_longer.take_over(standard)
            self.days_to_write = True
        if not self.days_to_write:
            return
        if ask:
            self._days_asked_at = time.monotonic()
        # a number of the user's own in the file, or a purge switched off, waits for
        # the repair; without them the recorder would come back with its default.
        # A number that is no higher protects nothing, so it waits too
        needed = int(self.recorder_settings.desired_block().get("purge_keep_days") or 0)
        waits = (
            ask
            or needed <= HA_DEFAULT_KEEP_DAYS
            or self.locked_settings.get("auto_purge", True) is False
            or await self.hass.async_add_executor_job(recorder_config.settles_days, self.packages)
        )
        try:
            if waits:
                written = await self.async_sync_package(automatic=True)
            else:
                written = await self.recorder_settings.async_add_days(needed)
        except OSError:
            # a full disk: tried again with the next update or opening of the page
            _LOGGER.warning("Writing the recorder package file failed", exc_info=True)
            return
        # without the packages line nothing was written: it stays due
        self.days_to_write = not written or (ask and self.recorder_settings.file_edited())

    def standard_days(self) -> int:
        """Days of history kept by what has no setting of its own (keep_longer.py)."""
        return self.keep_longer.standard()

    async def async_keep_standard(self) -> int:
        """Delete what the standard no longer keeps while single entities are kept longer."""
        return await self.keep_longer.async_run()

    def thinning_preview(self, options: dict[str, Any]) -> thinning.Preview:
        """What the thinning would delete with these settings."""
        return self.thinning.preview(options)

    async def async_configure_thinning(self, on: bool, options: dict[str, Any]) -> thinning.Preview:
        """Switch the thinning of local backups on, change it or switch it off."""
        return await self.thinning.async_configure(on, options)

    async def async_small_backups_status(
        self, *, fresh: bool = False
    ) -> small_backups.CountedStatus:
        """Settings and last result of the small backups in between."""
        return await self.small_backups.async_status(fresh=fresh)

    def configure_small_backups(self, changes: SmallState) -> small_backups.Status:
        """Change the settings of the small backups."""
        return self.small_backups.configure(changes)

    async def async_configure_small_backups(
        self, changes: SmallState, *, accept_counted: bool = False
    ) -> small_backups.Status:
        """The same for a person: asks first when another app counts them."""
        return await self.small_backups.async_configure(changes, accept_counted=accept_counted)

    async def async_run_small_backup(self) -> small_backups.SmallMade:
        """Make a small backup now."""
        return await self.small_backups.async_run()

    async def async_small_backup_tick(self, now: datetime) -> bool:
        """Once an hour: make a small backup when one is due."""
        return await self.small_backups.async_tick(now)

    def is_backup_kept(self, backup_id: str) -> bool:
        """A person keeps this backup."""
        return self.thinning.is_kept(backup_id)

    async def async_keep_backup(self, backup_id: str, keep: bool) -> None:
        """Keep one backup out of every deletion here, or let it go again."""
        await self.thinning.async_keep(backup_id, keep)

    def thinning_paused(self) -> bool:
        """Nightly thinning waits for a yes (rotation on since 1.x)."""
        return self.thinning.paused()

    def cancel_folder_scan(self) -> folder_explorer.Cancelled:
        """Stop the running folder scan; it returns what it has seen so far."""
        return self.folders.cancel()

    async def async_lean_template_setup(
        self, entity_id: str, attributes: list[str], language: str | None = None
    ) -> SetUp:
        """Set up a lean copy of an entity without its costly attributes."""
        return await self.lean_templates.async_setup(entity_id, attributes, language)

    async def async_lean_template_remove(self, entity_id: str) -> Removed:
        """Take a lean copy out and record the original again."""
        return await self.lean_templates.async_remove(entity_id)

    async def async_folder_browse(self, root: str, path: str) -> explorer.Folder:
        """A folder of the last scan of ``root``; only folders the scan saw."""
        return await self.folders.async_browse(root, path)

    def known_entities(self) -> set[str]:
        known = set(self.hass.states.async_entity_ids())
        known.update(er.async_get(self.hass).entities)
        return known

    # ------------------------------------------------------------------
    # backups
    # ------------------------------------------------------------------

    # ------------------------------------------------------------------
    # entity table for the panel
    # ------------------------------------------------------------------

    # ------------------------------------------------------------------
    # recommendations
    # ------------------------------------------------------------------

    # ------------------------------------------------------------------
    # cleanup
    # ------------------------------------------------------------------

    # ------------------------------------------------------------------
    # health
    # ------------------------------------------------------------------

    def adjust_analysis(self, by_tier: dict[int, list[str]]) -> None:
        """Update cached sizes after a purge so the UI reflects it at once."""
        analysis = self.store.data.analysis
        if not analysis:
            return
        entities = analysis.get("entities") or {}
        for keep_days, entity_ids in by_tier.items():
            for entity_id in entity_ids:
                info = entities.get(entity_id)
                if not info or not info.get("rows"):
                    continue
                share = estimate.kept_share(info, keep_days)
                kept = info["rows"] * share
                state_bytes = estimate.state_bytes(info)
                stat_bytes = info.get("est_bytes", 0) - state_bytes
                info["rows"] = int(kept)
                info["rows_24h"] = min(info["rows_24h"], int(kept))
                info["est_state_bytes"] = int(state_bytes * share)
                info["est_bytes"] = info["est_state_bytes"] + stat_bytes
                # the next estimate counts from here; "oldest" stays as it was read:
                # after an Undo the older rows are back, and a rule must see them
                info["cut_from"] = max(info.get("cut_from", 0), time.time() - keep_days * 86400)
        self.store.analysis_changed()
        self.store.schedule_save()

    def drop_from_analysis(self, entity_ids: list[str]) -> None:
        analysis = self.store.data.analysis
        if not analysis:
            return
        for entity_id in entity_ids:
            analysis.get("entities", {}).pop(entity_id, None)
        self.store.analysis_changed()
        self.store.schedule_save()

    # ------------------------------------------------------------------
    # cleanup and undo: the services do the work, the API stays here
    # ------------------------------------------------------------------

    async def async_preview(self, targets: list[str], **kwargs: Any) -> cleanup.Preview:
        """What a cleanup would delete, and the safety chain before it."""
        return await self.cleanup.async_preview(targets, **kwargs)

    async def async_clean(self, targets: list[str], **kwargs: Any) -> cleanup.Cleaned:
        """Run cleanup targets."""
        return await self.cleanup.async_clean(targets, **kwargs)

    def cleanup_running(self) -> cleanup.Shown | None:
        """The cleanup that runs now: its targets and since when."""
        return self.cleanup.running

    async def async_keep_files(self, key: str, keep: bool) -> cleanup.KeptFiles:
        """Keep a file category out of every cleanup, or let it go again."""
        return await self.cleanup.async_keep_files(key, keep)

    async def async_undo_preview(self, undo_id: str) -> undo_service.Preview:
        """What Undo would bring back and set back."""
        return await self.undo.async_preview(undo_id)

    async def async_undo(self, undo_id: str) -> undo_service.Undone:
        """Bring the rows of a cleanup back."""
        return await self.undo.async_undo(undo_id)

    async def async_undo_available(self) -> list[str]:
        """Undo files that still exist."""
        return await self.undo.async_available()

    async def async_prune_undo(self) -> None:
        """Drop old undo files."""
        await self.undo.async_prune()

    # ---- dead entities (dead.py) -----------------------------------------

    async def async_dead_entities(self) -> dead.Listed:
        """Entities that have shown no real value for DEAD_DAYS."""
        return await self.dead.async_list()

    async def async_dead_selection(self, entity_ids: list[str] | None) -> list[dead.Dead]:
        """The given entities, as far as the check still lists them as selectable."""
        return await self.dead.async_selection(entity_ids)

    def disable_entities(self, entity_ids: list[str]) -> list[str]:
        """Disable entities in the registry and remember that we did."""
        return self.dead.disable(entity_ids)

    async def async_disable_dead(self, entity_ids: list[str]) -> dead.DisableResult:
        """Disable dead entities (only those the check still lists as selectable)."""
        return await self.dead.async_disable(entity_ids)

    async def async_enable_dead(self, entity_ids: list[str]) -> dead.EnableResult:
        """Enable entities again that Storage Manager disabled."""
        return await self.dead.async_enable(entity_ids)

    # ---- after disabling: the neighbours (watch.py) -----------------------

    def watch_start(self, entity_ids: list[str]) -> list[str]:
        """Before disabling: watch the working neighbours of these entities."""
        return self.watch.start(entity_ids)

    def watch_forget(self, entity_ids: list[str]) -> None:
        """Entities enabled again leave their watch."""
        self.watch.forget(entity_ids)

    async def async_watch_enable(self, watch_id: str) -> dead.EnableResult:
        """A neighbour failed: enable the watch's entities again."""
        return await self.watch.async_enable(watch_id)

    async def async_watch_dismiss(self, watch_id: str) -> bool:
        """The user says it is fine: end the watch."""
        done = self.watch.dismiss(watch_id)
        if done:
            await self.async_refresh()
        return done

    # ---- switched-off left-overs (switched_off.py) ------------------------

    def energy_left_over(self, entity_id: str) -> bool:
        """A sensor the Energy dashboard no longer makes (Switched off lists it)."""
        return self.switched_off.left_over(entity_id)

    async def async_switched_off(self) -> switched_off.Listed:
        """Switched-off helpers, automations, scripts and scenes nothing uses."""
        return await self.switched_off.async_list()

    # ---- long-term statistics by age (statistics_age.py) ------------------

    def statistics_retention(self) -> statistics_age.Status:
        """Limits for long-term statistics and whether the nightly run follows them."""
        return self.statistics_age.status()

    def set_statistics_retention(
        self, stats_months: int | None, energy_months: int | None
    ) -> statistics_age.Status:
        """Save the limits; nothing is deleted until they are applied once."""
        return self.statistics_age.set_limits(stats_months, energy_months)

    def set_statistic_forever(self, statistic_id: str, on: bool) -> statistics_age.Status:
        """Keep one statistic forever, whatever the limits say."""
        return self.statistics_age.set_forever(statistic_id, on)

    async def async_statistics_age_plan(
        self, stats_months: int | None, energy_months: int | None
    ) -> statistics_age.Plan:
        """Long-term rows the limits would delete, split into energy dashboard and other."""
        return await self.statistics_age.async_plan(stats_months, energy_months)

    async def async_statistics_age_current(self) -> statistics_age.Plan:
        """async_statistics_age_current"""
        return await self.statistics_age.async_current()

    async def async_delete_old_statistics(self, plan: statistics_age.Plan) -> int:
        """async_delete_old_statistics"""
        return await self.statistics_age.async_delete(plan)

    async def async_run_statistics_age(self) -> int:
        """Nightly: keep the applied limits (rows that aged past them since)."""
        return await self.statistics_age.async_run()

    # ---- recorder settings and exclusions (recorder_settings.py) ----------

    def desired_block(self) -> dict[str, Any]:
        """The recorder block the package file should contain."""
        return self.recorder_settings.desired_block()

    def recorder_status(self) -> RecorderStatus:
        """Status of tiers/exclusions/settings incl. pending restart."""
        return self.recorder_settings.status()

    async def async_sync_package(self, *, automatic: bool = False) -> bool:
        """Write the package file if it differs. False when packages are missing.

        The exclusions of "don't record" rules are brought up to date first.
        ``automatic``: nobody changed anything in the panel (a start, a rename,
        the nightly run); a file edited by hand then waits for its repair.
        """
        await self.group_rules.async_refresh_excluded()
        return await self.recorder_settings.async_sync_package(automatic=automatic)

    async def async_rewrite_package(self) -> bool:
        """Write the package file again although it was edited by hand (the repair asks first)."""
        await self.group_rules.async_refresh_excluded()
        written = await self.recorder_settings.async_sync_package(force=True)
        await self.async_refresh()
        return written

    async def async_apply_settings(
        self,
        *,
        filters: dict[str, list[str]] | None = None,
        settings: dict[str, Any] | None = None,
    ) -> SettingsApplied:
        """Change exclusion filters and/or global recorder settings."""
        return await self.recorder_settings.async_apply(filters=filters, settings=settings)

    # ---- states of the settings (settings_copy.py) ---------------------------

    def settings_states(self) -> settings_copy.States:
        """The earlier states of the settings, with what differs from now."""
        return self.settings_copy.states()

    def settings_export(self) -> settings_copy.Export:
        """The settings in force as a file."""
        return self.settings_copy.export()

    async def async_settings_preview(
        self, *, state_id: str | None = None, content: Any = None
    ) -> settings_copy.Preview:
        """What loading a state or a file changes, deletes and leaves out."""
        return await self.settings_copy.async_preview(state_id=state_id, content=content)

    async def async_settings_load(
        self, token: str, *, state_id: str | None = None, content: Any = None
    ) -> settings_copy.Loaded:
        """Load a state or a file, as its preview said."""
        return await self.settings_copy.async_load(token, state_id=state_id, content=content)

    def exclusion_orphans(self) -> ExclusionOrphans:
        """Our exclusions that match nothing that exists any more."""
        return self.recorder_settings.exclusion_orphans()

    async def async_remove_exclusion_orphans(self) -> OrphansRemoved:
        """Drop exclusions that match nothing."""
        return await self.recorder_settings.async_remove_exclusion_orphans()

    async def async_gui_recorder_preview(self) -> GuiRecorder:
        """GUI Recorder's exclusions, each judged before the import."""
        return await self.recorder_settings.async_gui_recorder_preview()

    async def async_import_gui_recorder(self, entity_ids: list[str]) -> retention.Imported:
        """Take the chosen ones of GUI Recorder's exclusions over."""
        return await self.recorder_settings.async_import_gui_recorder(entity_ids)

    async def async_db_storage_preview(self) -> db_storage_import.Preview:
        """DB Storage Manager's rules, each judged before the import."""
        return await self.db_storage_import.async_preview()

    async def async_import_db_storage(
        self, entity_ids: list[str], statistics: bool
    ) -> db_storage_import.Imported:
        """Take the chosen ones of DB Storage Manager's rules over."""
        return await self.db_storage_import.async_import(entity_ids, statistics)

    def mark_migration_seen(self, source: str) -> None:
        """A switch-over notice was read (it does not show again)."""
        self.recorder_settings.mark_migration_seen(source)

    # ---- what CleanupService and UndoService use ---------------------------

    @property
    def lock(self) -> ClosingLock:
        """The one lock every change of the database runs under."""
        return self._lock

    def set_busy(self, value: str | None) -> None:
        """Name what runs now (panel banner), or None when it is done."""
        self.busy = value
        self.notify()

    def notify(self) -> None:
        """Tell the panel to reload."""
        async_dispatcher_send(self.hass, SIGNAL_UPDATED)

    # ---- retention per event type (event_retention.py) ------------------

    async def async_send_test_notification(self) -> list[str]:
        """Send a test message to the notify services of the options (notifications.py)."""
        return await self.notifier.async_test()

    async def async_set_event_retention(
        self, event_type: str, days: int | None, *, dry_run: bool = False
    ) -> event_retention.EventRule:
        """Keep one event type shorter than the standard, or back to it (or preview it)."""
        return await self.event_retention.async_set(event_type, days, dry_run=dry_run)

    async def async_write_heatmap(self) -> write_heatmap.Heatmap:
        """New states per local hour over the last seven days (write_heatmap.py)."""
        return await write_heatmap.async_heatmap(self.hass)

    # ---- statistic to a successor (statistic_move.py) ------------------

    async def async_statistic_successors(self, statistic_id: str) -> statistic_move.Successors:
        """Sensors that could take over the statistic of a sensor that is gone."""
        return await self.statistic_move.async_successors(statistic_id)

    async def async_move_statistic(
        self,
        statistic_id: str,
        target: str,
        *,
        dry_run: bool = False,
        expect: dict[str, Any] | None = None,
    ) -> statistic_move.Preview:
        """Move a statistic to its successor, or preview it."""
        return await self.statistic_move.async_move(
            statistic_id, target, dry_run=dry_run, expect=expect
        )

    # ---- statistics out of a damaged copy (rescue.py) ------------------

    async def async_rescue_copies(self) -> rescue.Copies:
        """The damaged database copies there are."""
        return await self.rescue.async_copies()

    def rescue_status(self) -> dict[str, str | None]:
        """Which damaged copy is being read or was read."""
        return self.rescue.status()

    async def async_rescue_preview(self, name: str) -> rescue.Preview:
        """Read a damaged copy and say what it would bring back."""
        return await self.rescue.async_preview(name)

    async def async_rescue(self, scan_id: str) -> rescue.Brought:
        """Bring back the hours a preview showed."""
        return await self.rescue.async_bring(scan_id)

    # ---- InfluxDB (influx.py) ------------------------------------------

    async def async_influx_status(self) -> influx_types.Status:
        """Connection, choice of entities and the copy of the statistics."""
        return await self.influx.async_status()

    async def async_influx_probe(self, url: str, verify_ssl: bool) -> influx_setup.Probe:
        """Which InfluxDB answers at this address."""
        return await self.influx.async_probe(url, verify_ssl)

    async def async_influx_setup(self, **asked: Any) -> influx_types.Status:
        """Set up InfluxDB, and Grafana with it where that is asked for."""
        return await self.influx.async_setup(**asked)

    async def async_network_search(self, what: str) -> network_search.Search:
        """Look for InfluxDB or Grafana in the network around Home Assistant."""
        return await (self.grafana if what == "grafana" else self.influx).async_search()

    def start_influx_copy(self) -> None:
        """Copy or compare the long-term statistics now."""
        self.influx.start()

    async def async_influx_choose(
        self,
        mode: str,
        entities: list[str],
        areas: list[str],
        labels: list[str],
        *,
        dry_run: bool,
    ) -> influx_types.ChoiceCount | influx_types.Status:
        """Choose what goes to InfluxDB, or count what a choice means."""
        return await self.influx.async_choose(mode, entities, areas, labels, dry_run=dry_run)

    def set_influx_copy(self, on: bool) -> None:
        """Switch the copy of the long-term statistics on or off."""
        self.influx.set_copy(on)

    async def async_influx_sparse(self, on: bool) -> influx_types.Status:
        """Send less with every value, or everything again."""
        return await self.influx.async_sparse(on)

    async def async_influx_refused(
        self, attribute: str | None = None, *, out: bool = True
    ) -> influx_types.Status:
        """Look for refused values, or leave an attribute out that causes them."""
        if attribute is None:
            return await self.influx.async_look_refused()
        return await self.influx.async_ignore(attribute, out=out)

    async def async_influx_entities(self) -> influx_pick.Listed:
        """Every entity, and whether it goes to InfluxDB."""
        return await self.influx.pick.async_list()

    async def async_influx_switch(self, names: list[str], *, on: bool) -> influx_pick.Listed:
        """Send entities to InfluxDB, or send them no longer."""
        return await self.influx.async_switch(names, on=on)

    async def async_influx_along(self, areas: list[str], labels: list[str]) -> influx_pick.Listed:
        """Areas and labels that go to InfluxDB beside the user's own filter."""
        return await self.influx.pick.async_along(areas, labels)

    async def async_influx_keep(
        self, change: influx_keep.KeepChange, *, dry_run: bool, final: bool
    ) -> influx_keep.KeepPreview | influx_types.Status:
        """Change how long InfluxDB keeps values, or say what that deletes."""
        return await self.influx.async_keep(change, dry_run=dry_run, final=final)

    async def async_influx_archive(self, days: int | None = None) -> influx_archive.Listed:
        """The entities that can be archived in InfluxDB."""
        return await self.influx.archive.async_list(days)

    async def async_influx_archive_switch(
        self, names: list[str], *, on: bool, final: bool = False
    ) -> influx_archive.Status:
        """Archive entities, or archive them no longer."""
        return await self.influx.archive.async_switch(names, on=on, final=final)

    async def async_influx_archive_shorten(
        self, days: int, *, dry_run: bool, expect: dict[str, int]
    ) -> influx_archive.Preview | influx_archive.Status:
        """Keep fewer days of the archived entities in Home Assistant."""
        archive = self.influx.archive
        if dry_run:
            return await archive.async_preview(days)
        return await archive.async_shorten(days, expect)

    async def async_influx_watch(self) -> None:
        """Several times a minute: does InfluxDB answer, and what did it miss."""
        await self.influx.async_watch()

    async def async_influx_tick(self, now: datetime) -> None:
        """The hourly run of the copy."""
        await self.influx.async_tick(now)

    # ---- Grafana (grafana.py) ------------------------------------------

    async def async_grafana_status(self) -> grafana.Status:
        """The Grafana that is set up, or what was found."""
        return await self.grafana.async_status()

    async def async_grafana_probe(self, url: str, verify_ssl: bool) -> network_search.Near:
        """Which Grafana answers at this address."""
        return await self.grafana.async_probe(url, verify_ssl)

    async def async_grafana_setup(self, **asked: Any) -> grafana.Status:
        """Set up Grafana for the InfluxDB that is connected."""
        return await self.grafana.async_setup(**asked)

    async def async_grafana_remove(self) -> grafana.Status:
        """Take our dashboard out of Grafana again."""
        return await self.grafana.async_remove()

    # ---- rules per device and integration (group_rules.py) -------------

    def forget_device_rule(self, device_id: str) -> bool:
        """Drop the rule of a device that was removed."""
        return self.group_rules.forget_device(device_id)

    async def async_group_rule(
        self,
        key: str,
        tier: str | None,
        *,
        dry_run: bool = False,
        expect: list[str] | None = None,
    ) -> group_rules.RulePreview:
        """Preview or set the retention rule of a device or an integration.

        ``expect``: the entities the preview showed as deleted now; no other
        entity's history goes right away (a later one: the nightly run).
        """
        if dry_run:
            return await self.group_rules.async_preview(key, tier)
        return await self.group_rules.async_set(key, tier, expect=expect)

    async def async_keep_lapsed(self, entity_ids: list[str], *, keep: bool) -> None:
        """Answer for entities a rule no longer keeps longer: keep their history, or let it go."""
        await self.keep_longer.async_answer(entity_ids, keep=keep)

    async def async_follow_rename(self, old: str, new: str) -> list[str]:
        """Move the rules of a renamed entity to its new id (renames.py)."""
        return await self.renames.async_follow(old, new)

    def invalidate_usage(self) -> None:
        """Read where entities are used again on the next request."""
        self.entity_list._usage_at = 0.0

    # ---- Advice (advice.py)

    def entity_facts(self, entity_id: str, info: EntityInfo) -> EntityFacts:
        """What is known of an entity; ``info`` is its entry in the analysis."""
        return self.advice.facts(entity_id, info)

    async def async_advice(self) -> dict[str, EntityAdvice]:
        """Recommendation per analysed entity."""
        return await self.advice.async_advice()

    def recommendations(self) -> list[Recommendation]:
        """Ranked list of cleanup suggestions with a single action each."""
        return self.advice.recommendations()

    def retention_whatif(self, days: list[int]) -> list[WhatIf]:
        """Estimated change in state history for other global retention values."""
        return self.advice.retention_whatif(days)

    async def async_apply_kind_auto(self) -> list[str]:
        """Give new sensors their kind's rule where the user switched that on."""
        return await self.advice.async_apply_kind_auto()

    def set_kind_auto(self, auto: dict[str, bool]) -> dict[str, str]:
        """Switch automatic rules for new sensors per kind on or off."""
        return self.advice.set_kind_auto(auto)

    def set_kind_rules(self, rules: dict[str, str | None]) -> dict[str, str]:
        """Change the rules per kind of sensor; None goes back to the built-in rule."""
        return self.advice.set_kind_rules(rules)

    def dismiss(self, entity_ids: list[str], undo: bool = False) -> None:
        """Hide (or show again) recommendations."""
        return self.advice.dismiss(entity_ids, undo)

    def acknowledge_writers(self) -> int:
        """Accept the current rates of the flagged entities as their usual rate."""
        return self.advice.acknowledge_writers()

    # ---- UnusedStatistics (unused_statistics.py)

    async def async_unused_statistics(self) -> unused_statistics.Listed:
        """Long-term statistics that only cost space."""
        return await self.unused.async_unused_statistics()

    async def async_sweep_statistics_off(self) -> list[str]:
        """Clear what was compiled before the state_class removal took effect."""
        return await self.unused.async_sweep_statistics_off()

    async def async_statistics_on(self, entity_ids: list[str]) -> SwitchedOn:
        """Undo switching statistics off (takes effect after a restart)."""
        return await self.unused.async_statistics_on(entity_ids)

    async def async_unused_selection(self, statistic_ids: list[str] | None) -> list[Unused]:
        """Unused statistics, limited to the given ids when there are any."""
        return await self.unused.async_unused_selection(statistic_ids)

    # ---- EntityList (entity_list.py)

    async def async_raw_rows(
        self, entity_id: str, kind: str, before: float | None, limit: int
    ) -> entity_list.Page:
        """A page of stored rows, newest first, with the cursor for the next page."""
        return await self.entity_list.async_raw_rows(entity_id, kind, before, limit)

    async def async_writers(self, start: float, end: float) -> entity_list.Period:
        """Who wrote in a period, with the bytes estimated from the analysis."""
        return await self.entity_list.async_writers(start, end)

    async def async_entity_detail(self, entity_id: str) -> entity_list.Detail:
        """Detail sheet data for one entity."""
        return await self.entity_list.async_entity_detail(entity_id)

    async def async_attribute_template(
        self, entity_id: str, attributes: list[str], language: str | None = None
    ) -> entity_list.Template:
        """YAML for a template entity that records only what is needed."""
        return await self.entity_list.async_attribute_template(entity_id, attributes, language)

    async def async_entity_rows(self) -> entity_list.Listing:
        """All entities with recording info and advice, sorted by size."""
        return await self.entity_list.async_entity_rows()

    async def async_hide_unseen(self, names: list[str]) -> entity_list.Hidden:
        """Hide the notice about apps that cannot be looked into."""
        return await self.entity_list.async_hide_unseen(names)

    async def async_usage(self, entity_ids: set[str]) -> dict[str, usage_mod.EntityUsage]:
        """Usage of entities, cached for USAGE_MAX_AGE seconds."""
        return await self.entity_list.async_usage(entity_ids)

    # ---- Safety (safety_service.py)

    async def async_safety_plan(
        self, *, delete_bytes: int = 0, backup_needed: bool = True, undo: bool = False
    ) -> safety.ChainPlan:
        """Preview of the safety chain for the current state."""
        return await self.safety.async_safety_plan(
            delete_bytes=delete_bytes, backup_needed=backup_needed, undo=undo
        )

    async def async_safety(
        self,
        *,
        skip_backup: bool,
        delete_bytes: int = 0,
        backup_needed: bool = True,
        emergency: bool = False,
    ) -> safety.Chain:
        """Run the safety chain on fresh numbers; raises safety.SafetyError."""
        return await self.safety.async_safety(
            skip_backup=skip_backup,
            delete_bytes=delete_bytes,
            backup_needed=backup_needed,
            emergency=emergency,
        )

    async def async_check_integrity(self) -> safety.Checked:
        """Run the integrity check now (from the panel)."""
        return await self.safety.async_check_integrity()

    async def async_health(self, *, force: bool = False) -> health.Health:
        """Health checks for the database and the backups (cached)."""
        return await self.safety.async_health(force=force)

    def external_backups(self) -> list[external_backups.Tool]:
        """Tools that make backups past Home Assistant's schedule, newest first."""
        tools, changed = external_backups.current(self.hass, self.store.data)
        if changed:
            self.store.schedule_save()
        return tools

    async def async_hide_check(self, key: str, hidden: bool) -> health.Health:
        """Hide a backup warning, or show it again."""
        return await self.safety.async_hide_check(key, hidden)

    def attest(self, key: str, done: bool) -> None:
        """Record (or clear) a user confirmation such as a restore test."""
        return self.safety.attest(key, done)

    def safe_targets(self) -> list[str]:
        """Targets of the one-click safe cleanup (backups only with rotation on)."""
        return self.safety.safe_targets()

    def repack_possible(self) -> bool:
        """Whether a repack fits on the disk (SQLite: measured page layout)."""
        return self.safety.repack_possible()

    def live_bytes(self) -> int:
        """Data in the database file (without free pages) as far as known."""
        return self.safety.live_bytes()

    # ---- Retention (retention.py)

    def estimate_purge(self, by_tier: dict[int, list[str]]) -> int:
        """Rough bytes freed when purging entities down to keep_days (retention.py)."""
        return self.retention.estimate_purge(by_tier)

    def tier_of(self, entity_id: str) -> str:
        """An entity's own retention setting (retention.py)."""
        return self.retention.tier_of(entity_id)

    def set_tier(self, entity_id: str, tier: str) -> None:
        """Store an entity's own retention setting (retention.py)."""
        self.retention.set_tier(entity_id, tier)

    async def async_purge_now(
        self,
        by_tier: dict[int, list[str]],
        *,
        apply: Callable[[], None],
        action: str,
        details: dict[str, Any],
        revert: undo.Revert | None = None,
    ) -> retention.Purged:
        """Change settings and purge what they no longer keep, after the safety chain."""
        return await self.retention.async_purge_now(
            by_tier, apply=apply, action=action, details=details, revert=revert
        )

    async def async_apply_recorder_changes(
        self,
        *,
        retention: dict[str, str] | None = None,
        excluded: dict[str, bool] | None = None,
        purge_now: bool = True,
        skip_backup: bool = False,
        log_action: str = "recorder_changes",
        log_details: dict[str, Any] | None = None,
        expect: list[str] | None = None,
    ) -> retention.Applied:
        """Apply a draft from the panel or an action call."""
        return await self.retention.async_apply_recorder_changes(
            retention=retention,
            excluded=excluded,
            purge_now=purge_now,
            skip_backup=skip_backup,
            log_action=log_action,
            log_details=log_details,
            expect=expect,
        )

    async def async_apply_preview(
        self, *, retention: dict[str, str], excluded: dict[str, bool]
    ) -> retention.DraftPreview:
        """What applying a draft deletes right away, and the safety chain before it."""
        return await self.retention.async_apply_preview(retention=retention, excluded=excluded)

    async def async_run_retention(self, *, include_drop: bool, include_daily: bool) -> int:
        """Enforce retention tiers (called by the scheduler); returns the entities purged."""
        return await self.retention.async_run_retention(
            include_drop=include_drop, include_daily=include_daily
        )

    # ---- Emergency (emergency.py)

    async def async_emergency_plan(self) -> emergency.Plan:
        """The emergency path when the disk is nearly full, step by step."""
        return await self.emergency.async_emergency_plan()

    def orphans(self) -> emergency.Orphans:
        """Recorded entities / statistics whose entity no longer exists."""
        return self.emergency.orphans()

    def backup_plan(
        self, backup_list: backup_mod.Listing | None = None
    ) -> list[backup_mod.Planned]:
        """Rotation plan for local backup copies."""
        return self.emergency.backup_plan(backup_list)

    def events_overview(self) -> list[EventType]:
        """Recorded event types with what deleting them would mean."""
        return self.emergency.events_overview()

    def system_log_events(self) -> emergency.SystemLog | None:
        """system_log_event rows pile up when system_log fires an event per log entry."""
        return self.emergency.system_log_events()

    def events_selection(self, event_types: list[str] | None) -> list[EventType]:
        """Event types to delete: the given ones, else every excluded type."""
        return self.emergency.events_selection(event_types)
