"""Coordinator and actions for Storage Manager."""

from __future__ import annotations

import asyncio
from collections.abc import Awaitable, Callable, Mapping
from datetime import timedelta
import logging
import time
from typing import Any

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
    database,
    disk,
    files,
    health,
    logs,
    recorder_config,
    recorder_usage,
    repack,
    safety,
    write_heatmap,
)
from . import backups as backup_mod
from . import usage as usage_mod
from .advice import Advice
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
    PACKAGE_AT_START,
    RULES_START_GRACE,
    SAMPLE_INTERVAL_MIN,
    SCHEMA_MAX_AGE,
    SIGNAL_UPDATED,
)
from .db_storage_import import DbStorageImport
from .dead import DeadEntities
from .emergency import Emergency
from .entity_list import EntityList
from .errors import ClosingLock, stopped_by_unload
from .event_retention import EventRetention
from .folder_explorer import FolderExplorer
from .group_rules import GroupRules
from .lean_templates import LeanTemplates
from .notifications import Notifier
from .recorder_settings import RecorderSettings
from .renames import Renames
from .retention import Retention
from .safety_service import Safety
from .statistic_move import StatisticMove
from .statistics_age import StatisticsAge
from .store import ManagerStore
from .switched_off import SwitchedOff
from .thinning import BackupThinning
from .undo_service import UndoService
from .unused_statistics import UnusedStatistics
from .watch import PostDisableWatch

_LOGGER = logging.getLogger(__name__)


class StorageCoordinator(DataUpdateCoordinator[dict[str, Any]]):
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
        self.db_storage_import = DbStorageImport(self)
        self.renames = Renames(self)
        self.thinning = BackupThinning(self)
        self.group_rules = GroupRules(self)
        self.notifier = Notifier(self)
        self.event_retention = EventRetention(self)
        self.statistic_move = StatisticMove(self)
        self.lean_templates = LeanTemplates(self)
        self.folders = FolderExplorer(self)
        self.emergency = Emergency(self)
        self.retention = Retention(self)
        self.safety = Safety(self)
        self.entity_list = EntityList(self)
        self.unused = UnusedStatistics(self)
        self.advice = Advice(self)
        self.cleanup = CleanupService(self)
        self.watch = PostDisableWatch(self)
        self.switched_off = SwitchedOff(self)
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
        self.locked_settings: dict[str, Any] = {}
        self.core_entity_options = recorder_config.core_entity_options()
        self.yaml_filters: dict[str, Any] = {}
        # the recorder schema check (async_schema); None until it ran
        self.schema: dict[str, Any] | None = None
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
        self._analysis_task: asyncio.Task[dict[str, Any]] | None = None
        self._analysis_forced = False
        # no scheduled analysis before this time (after a stop or a failure)
        self._auto_analysis_after = 0.0
        # set by Stop alone: it holds for the measurement after a change too
        self._stopped_until = 0.0
        # when Home Assistant had started (0: before this instance; a reload)
        self._running_since: float | None = 0.0 if hass.state is CoreState.running else None
        self.busy: str | None = None
        self._analysis_control: database.AnalysisControl | None = None
        self.analysis_progress: dict[str, Any] | None = None
        self._progress_sent = 0.0

    # ------------------------------------------------------------------
    # setup
    # ------------------------------------------------------------------

    async def async_detect_packages(self) -> None:
        """(Re-)detect the packages directory."""
        self.packages = await self.hass.async_add_executor_job(
            recorder_config.detect_packages, self.hass.config.config_dir
        )

    async def async_prepare(self) -> None:
        """One-time preparation before the first refresh."""
        await self.async_detect_packages()
        hass = self.hass
        current = await hass.async_add_executor_job(recorder_config.read_package, self.packages)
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
        if not data.package_written and current:
            # package file exists but the store was lost: adopt the file
            data.excluded = recorder_config.block_entities(current)
            data.filters = recorder_config.block_filters(current)
            data.settings = recorder_config.block_settings(current)
            # statistics switched off (customize: state_class null) stay off
            data.stats_off = sorted(
                e for e in current.get(recorder_config.CUSTOMIZE_KEY) or [] if isinstance(e, str)
            )
            data.package_written = dict(current)
            self.lean_templates.adopt(current)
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
            data.unreadable = []
            self.store.schedule_save()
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
                _LOGGER.warning("Collecting %s failed: %s", key, err)
                self._cache.setdefault(key, None)
            self._cache_at[key] = time.time()
        return self._cache[key]

    def cached_value(self, key: str) -> Any:
        """The last value a cached collector returned, without running it."""
        return self._cache.get(key)

    def invalidate(self, *keys: str) -> None:
        """Force re-collection of cached parts on the next refresh."""
        for key in keys or tuple(self._cache_at):
            self._cache_at.pop(key, None)

    async def _async_update_data(self) -> dict[str, Any]:
        hass = self.hass
        try:
            usage = await hass.async_add_executor_job(disk.local_disk_usage, hass.config.config_dir)
        except OSError as err:
            raise UpdateFailed(f"Cannot read disk usage: {err}") from err

        if self.database_ready and self.schema is not None and not self.schema["ok"]:
            # a failed check (the recorder starting, a database restarting)
            # is repeated with every update until it passes
            await self.async_schema()

        now = time.time()
        if now - self._last_sample >= SAMPLE_INTERVAL_MIN * 60 - 30:
            self.store.add_sample(usage["used"], usage["total"])
            self._last_sample = now

        breakdown = await self.cached(
            "breakdown",
            BREAKDOWN_MAX_AGE,
            lambda: disk.async_supervisor_breakdown(hass),
        )
        installed = await self.cached(
            "addons", ADDONS_MAX_AGE, lambda: addons.async_installed(hass)
        )
        if self._running_since is None and "files" not in self._cache:
            # the walk through the config folder waits until Home Assistant has
            # started: it does not slow the start (the panel says "not known yet")
            files_scan = None
        else:
            files_scan = await self.cached(
                "files",
                FILES_MAX_AGE,
                lambda: hass.async_add_executor_job(files.scan, hass.config.config_dir),
            )
        backup_list = await self.cached(
            "backups", BACKUPS_MAX_AGE, lambda: backup_mod.async_list(hass)
        )

        analysis = self.store.data.analysis
        db_size = await database.async_database_size(hass, analysis)
        if not self.analysis_paused() and (
            analysis is None or now - float(analysis.get("generated_at", 0)) > ANALYSIS_MAX_AGE
        ):
            self.async_schedule_analysis()

        plan = self.backup_plan(backup_list)
        plan_deletable = sum(p["local_size"] for p in plan if p["action"] == "delete_local")
        backup_deletable = plan_deletable if self.options[CONF_BACKUP_ROTATION] else 0
        file_safe = int((files_scan or {}).get("reclaimable_safe", 0))
        orphans = self.orphans()
        # attribute rows no state uses: nothing of Home Assistant removes them
        totals = (analysis or {}).get("totals") or {}
        unused_attributes = int(totals.get("loose_attribute_bytes") or 0)
        freelist = int((analysis or {}).get("freelist_bytes") or 0)
        repack_plan = await repack.async_plan(hass, database.sqlite_path(hass), usage["free"])
        if repack_plan is not None:
            freelist = int(repack_plan["free_pages_bytes"])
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
        # neighbours of entities disabled lately: did one fail since?
        self.watch.check(now)
        backup_info = await self.cached(
            "backup_info", BACKUPS_MAX_AGE, lambda: health.async_backup_info(hass)
        )

        fc = disk.forecast(self.store.data.samples, now)
        percent_used = round(usage["used"] / usage["total"] * 100, 1) if usage["total"] else 0
        problems = self.problems(percent_used, usage["free"], backup_info)

        result = {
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
                "keep_days": get_instance(hass).keep_days,
                "analysis_at": (analysis or {}).get("generated_at"),
                "analysis_running": self.analysis_running,
                "analysis_progress": self.analysis_progress,
                "freelist_bytes": freelist,
                # without an analysis nobody knows: None, not 0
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
                "count": len((backup_list or {}).get("backups", [])),
                "local_count": sum(
                    1 for b in (backup_list or {}).get("backups", []) if b["local_agents"]
                ),
                "local_total": (backup_list or {}).get("local_total", 0),
                "rotation_enabled": bool(self.options[CONF_BACKUP_ROTATION]),
                "thinning_paused": self.thinning.paused(),
                "deletable_bytes": plan_deletable,
                "deletable_count": sum(1 for p in plan if p["action"] == "delete_local"),
                # every copy with no other location, whatever keeps it (or not)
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
            # the disk is nearly full: the panel offers the emergency path
            "emergency": usage["free"] < safety.EMERGENCY_BELOW,
            "retention_potential": potential,
            "logging": {
                "debug": logs.debug_sources(),
                "log_bytes": await hass.async_add_executor_job(
                    logs.log_file_size, hass.config.config_dir
                ),
            },
            "heavy_writers": self.store.data.heavy_writers,
            "unused_statistics": unused,
            "dead_entities": dead,
            "switched_off": switched_off,
            "post_disable": self.watch.summary(),
            # for the problem sensor: what needs a look now (see problems())
            "problems": problems,
            # problems that could not be judged this time (notifications keep their state)
            "problems_unknown": [] if backup_info is not None else ["backups"],
            # where entities are used cannot all be read now: lists offer less (panel note)
            "usage_unknown": self.entity_list.usage_unknown(),
            "system_log": self.system_log_events(),
            "freed_total": self.store.data.freed_total,
            "busy": self.busy,
        }
        # what the overview suggests, counted for automations
        result["open_recommendations"] = [r["id"] for r in self.advice.recommendations(result)]
        return result

    def problems(
        self, percent_used: float, free: int, backup_info: dict[str, Any] | None
    ) -> list[str]:
        """What needs a look now, for automations (the problem sensor).

        - low_space: free space below the warning threshold of the options
        - backups: the backup protection is red (no backup with the
          database, or the last one failed)
        - database_damaged: the last integrity check found damage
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
            )
            if health.summary(checks) == health.ERROR:
                found.append("backups")
        if (self.store.data.integrity or {}).get("result") == "corrupt":
            found.append("database_damaged")
        return found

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
        await self.folders.async_close()
        if self._lock.closed:
            return  # closed already (an unload tried before)
        if self._lock.locked():
            _LOGGER.info("Waiting for the running change to finish before unloading")
        await self._lock.async_close()

    def reopen_changes(self) -> None:
        """The unload failed: this instance stays and may change the database again."""
        self._lock.reopen()
        # the store is closed only after the platforms unloaded, so a failed
        # unload never closed it: nothing to reopen there
        self.folders.reopen()

    async def async_shutdown(self) -> None:
        """Stop a running analysis when the entry unloads."""
        self.stop_analysis()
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

    async def async_schema(self, *, force: bool = False) -> dict[str, Any]:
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

    async def async_run_analysis(self, *, force_sizes: bool = False) -> dict[str, Any]:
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

    async def _async_analyze(self, force_sizes: bool) -> dict[str, Any]:
        """One analysis run (async_run_analysis starts it and lets others join)."""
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
            self.advice.update_writers(result)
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

    async def async_nightly(self, trigger: str) -> dict[str, Any]:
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
        summary = {
            "trigger": trigger,
            "entities": entities,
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

    async def async_folder_roots(self) -> dict[str, Any]:
        """Folders that may be scanned, with their last scan."""
        return await self.folders.async_roots()

    async def async_folder_scan(self, root: str) -> dict[str, Any]:
        """Scan one of the allowed roots (read-only) and show its top level."""
        return await self.folders.async_scan(root)

    def thinning_paused(self) -> bool:
        """Nightly thinning waits for a yes (rotation on since 1.x)."""
        return self.thinning.paused()

    def thinning_due_if_on(self) -> int:
        """Local copies the nightly thinning would delete once agreed."""
        return self.thinning.due_if_on()

    def cancel_folder_scan(self) -> dict[str, Any]:
        """Stop the running folder scan; it returns what it has seen so far."""
        return self.folders.cancel()

    async def async_lean_template_setup(
        self, entity_id: str, attributes: list[str], language: str | None = None
    ) -> dict[str, Any]:
        """Set up a lean copy of an entity without its costly attributes."""
        return await self.lean_templates.async_setup(entity_id, attributes, language)

    async def async_lean_template_remove(self, entity_id: str) -> dict[str, Any]:
        """Take a lean copy out and record the original again."""
        return await self.lean_templates.async_remove(entity_id)

    async def async_folder_browse(self, root: str, path: str) -> dict[str, Any]:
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
                kept = 0 if keep_days == 0 else min(info["rows_24h"] * keep_days, info["rows"])
                share = kept / info["rows"]
                state_bytes = info.get("est_state_bytes", info.get("est_bytes", 0))
                stat_bytes = info.get("est_bytes", 0) - state_bytes
                info["rows"] = int(kept)
                info["rows_24h"] = min(info["rows_24h"], int(kept))
                info["est_state_bytes"] = int(state_bytes * share)
                info["est_bytes"] = info["est_state_bytes"] + stat_bytes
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

    async def async_preview(self, targets: list[str], **kwargs: Any) -> dict[str, Any]:
        """What a cleanup would delete, and the safety chain before it."""
        return await self.cleanup.async_preview(targets, **kwargs)

    async def async_clean(self, targets: list[str], **kwargs: Any) -> dict[str, Any]:
        """Run cleanup targets."""
        return await self.cleanup.async_clean(targets, **kwargs)

    async def async_undo_preview(self, undo_id: str) -> dict[str, Any]:
        """What Undo would bring back and set back."""
        return await self.undo.async_preview(undo_id)

    async def async_undo(self, undo_id: str) -> dict[str, Any]:
        """Bring the rows of a cleanup back."""
        return await self.undo.async_undo(undo_id)

    async def async_undo_available(self) -> list[str]:
        """Undo files that still exist."""
        return await self.undo.async_available()

    async def async_prune_undo(self) -> None:
        """Drop old undo files."""
        await self.undo.async_prune()

    # ---- dead entities (dead.py) -----------------------------------------

    async def async_dead_entities(self) -> dict[str, Any]:
        """Entities that have shown no real value for DEAD_DAYS."""
        return await self.dead.async_list()

    async def async_dead_selection(self, entity_ids: list[str] | None) -> list[dict[str, Any]]:
        """The given entities, as far as the check still lists them as selectable."""
        return await self.dead.async_selection(entity_ids)

    def disable_entities(self, entity_ids: list[str]) -> list[str]:
        """Disable entities in the registry and remember that we did."""
        return self.dead.disable(entity_ids)

    async def async_disable_dead(self, entity_ids: list[str]) -> dict[str, Any]:
        """Disable dead entities (only those the check still lists as selectable)."""
        return await self.dead.async_disable(entity_ids)

    async def async_enable_dead(self, entity_ids: list[str]) -> dict[str, Any]:
        """Enable entities again that Storage Manager disabled."""
        return await self.dead.async_enable(entity_ids)

    # ---- after disabling: the neighbours (watch.py) -----------------------

    def watch_start(self, entity_ids: list[str]) -> list[str]:
        """Before disabling: watch the working neighbours of these entities."""
        return self.watch.start(entity_ids)

    def watch_forget(self, entity_ids: list[str]) -> None:
        """Entities enabled again leave their watch."""
        self.watch.forget(entity_ids)

    async def async_watch_enable(self, watch_id: str) -> dict[str, Any]:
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

    async def async_switched_off(self) -> dict[str, Any]:
        """Switched-off helpers, automations, scripts and scenes nothing uses."""
        return await self.switched_off.async_list()

    # ---- long-term statistics by age (statistics_age.py) ------------------

    def statistics_retention(self) -> dict[str, Any]:
        """Limits for long-term statistics and whether the nightly run follows them."""
        return self.statistics_age.status()

    def set_statistics_retention(
        self, stats_months: int | None, energy_months: int | None
    ) -> dict[str, Any]:
        """Save the limits; nothing is deleted until they are applied once."""
        return self.statistics_age.set_limits(stats_months, energy_months)

    async def async_statistics_age_plan(
        self, stats_months: int | None, energy_months: int | None
    ) -> dict[str, Any]:
        """Long-term rows the limits would delete, split into energy dashboard and other."""
        return await self.statistics_age.async_plan(stats_months, energy_months)

    async def async_statistics_age_current(self) -> dict[str, Any]:
        """async_statistics_age_current"""
        return await self.statistics_age.async_current()

    async def async_delete_old_statistics(self, plan: dict[str, Any]) -> int:
        """async_delete_old_statistics"""
        return await self.statistics_age.async_delete(plan)

    async def async_run_statistics_age(self) -> int:
        """Nightly: keep the applied limits (rows that aged past them since)."""
        return await self.statistics_age.async_run()

    # ---- recorder settings and exclusions (recorder_settings.py) ----------

    def desired_block(self) -> dict[str, Any]:
        """The recorder block the package file should contain."""
        return self.recorder_settings.desired_block()

    def recorder_status(self) -> dict[str, Any]:
        """Status of tiers/exclusions/settings incl. pending restart."""
        return self.recorder_settings.status()

    async def async_sync_package(self) -> bool:
        """Write the package file if it differs. False when packages are missing.

        The exclusions of "don't record" rules are brought up to date first.
        """
        await self.group_rules.async_refresh_excluded()
        return await self.recorder_settings.async_sync_package()

    async def async_apply_settings(
        self,
        *,
        filters: dict[str, list[str]] | None = None,
        settings: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Change exclusion filters and/or global recorder settings."""
        return await self.recorder_settings.async_apply(filters=filters, settings=settings)

    def exclusion_orphans(self) -> dict[str, list[str]]:
        """Our exclusions that match nothing that exists any more."""
        return self.recorder_settings.exclusion_orphans()

    async def async_remove_exclusion_orphans(self) -> dict[str, Any]:
        """Drop exclusions that match nothing."""
        return await self.recorder_settings.async_remove_exclusion_orphans()

    async def async_gui_recorder_preview(self) -> dict[str, Any]:
        """GUI Recorder's exclusions, each judged before the import."""
        return await self.recorder_settings.async_gui_recorder_preview()

    async def async_import_gui_recorder(self, entity_ids: list[str]) -> dict[str, Any]:
        """Take the chosen ones of GUI Recorder's exclusions over."""
        return await self.recorder_settings.async_import_gui_recorder(entity_ids)

    async def async_db_storage_preview(self) -> dict[str, Any]:
        """DB Storage Manager's rules, each judged before the import."""
        return await self.db_storage_import.async_preview()

    async def async_import_db_storage(
        self, entity_ids: list[str], statistics: bool
    ) -> dict[str, Any]:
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
    ) -> dict[str, Any]:
        """Keep one event type shorter than the standard, or back to it (or preview it)."""
        return await self.event_retention.async_set(event_type, days, dry_run=dry_run)

    async def async_write_heatmap(self) -> dict[str, Any]:
        """New states per local hour over the last seven days (write_heatmap.py)."""
        return await write_heatmap.async_heatmap(self.hass)

    # ---- statistic to a successor (statistic_move.py) ------------------

    async def async_statistic_successors(self, statistic_id: str) -> dict[str, Any]:
        """Sensors that could take over the statistic of a sensor that is gone."""
        return await self.statistic_move.async_successors(statistic_id)

    async def async_move_statistic(
        self,
        statistic_id: str,
        target: str,
        *,
        dry_run: bool = False,
        expect: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Move a statistic to its successor, or preview it."""
        return await self.statistic_move.async_move(
            statistic_id, target, dry_run=dry_run, expect=expect
        )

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
    ) -> dict[str, Any]:
        """Preview or set the retention rule of a device or an integration.

        ``expect``: the entities the preview showed as deleted now; no other
        entity's history goes right away (a later one: the nightly run).
        """
        if dry_run:
            return await self.group_rules.async_preview(key, tier)
        return await self.group_rules.async_set(key, tier, expect=expect)

    async def async_follow_rename(self, old: str, new: str) -> list[str]:
        """Move the rules of a renamed entity to its new id (renames.py)."""
        return await self.renames.async_follow(old, new)

    def invalidate_usage(self) -> None:
        """Read where entities are used again on the next request."""
        self.entity_list._usage_at = 0.0

    # ---- Advice (advice.py)

    async def async_advice(self) -> dict[str, dict[str, Any]]:
        """Recommendation per analysed entity."""
        return await self.advice.async_advice()

    def recommendations(self) -> list[dict[str, Any]]:
        """Ranked list of cleanup suggestions with a single action each."""
        return self.advice.recommendations()

    def retention_whatif(self, days: list[int]) -> list[dict[str, int]]:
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

    async def async_unused_statistics(self) -> dict[str, Any]:
        """Long-term statistics that only cost space."""
        return await self.unused.async_unused_statistics()

    async def async_sweep_statistics_off(self) -> list[str]:
        """Clear what was compiled before the state_class removal took effect."""
        return await self.unused.async_sweep_statistics_off()

    async def async_statistics_on(self, entity_ids: list[str]) -> dict[str, Any]:
        """Undo switching statistics off (takes effect after a restart)."""
        return await self.unused.async_statistics_on(entity_ids)

    async def async_unused_selection(self, statistic_ids: list[str] | None) -> list[dict[str, Any]]:
        """Unused statistics, limited to the given ids when there are any."""
        return await self.unused.async_unused_selection(statistic_ids)

    # ---- EntityList (entity_list.py)

    async def async_raw_rows(
        self, entity_id: str, kind: str, before: float | None, limit: int
    ) -> dict[str, Any]:
        """A page of stored rows, newest first, with the cursor for the next page."""
        return await self.entity_list.async_raw_rows(entity_id, kind, before, limit)

    async def async_writers(self, start: float, end: float) -> dict[str, Any]:
        """Who wrote in a period, with the bytes estimated from the analysis."""
        return await self.entity_list.async_writers(start, end)

    async def async_entity_detail(self, entity_id: str) -> dict[str, Any]:
        """Detail sheet data for one entity."""
        return await self.entity_list.async_entity_detail(entity_id)

    async def async_attribute_template(
        self, entity_id: str, attributes: list[str], language: str | None = None
    ) -> dict[str, Any]:
        """YAML for a template entity that records only what is needed."""
        return await self.entity_list.async_attribute_template(entity_id, attributes, language)

    async def async_entity_rows(self) -> dict[str, Any]:
        """All entities with recording info and advice, sorted by size."""
        return await self.entity_list.async_entity_rows()

    async def async_usage(self, entity_ids: set[str]) -> dict[str, usage_mod.EntityUsage]:
        """Usage of entities, cached for USAGE_MAX_AGE seconds."""
        return await self.entity_list.async_usage(entity_ids)

    # ---- Safety (safety_service.py)

    async def async_safety_plan(
        self, *, delete_bytes: int = 0, backup_needed: bool = True, undo: bool = False
    ) -> dict[str, Any]:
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
    ) -> dict[str, Any]:
        """Run the safety chain on fresh numbers; raises safety.SafetyError."""
        return await self.safety.async_safety(
            skip_backup=skip_backup,
            delete_bytes=delete_bytes,
            backup_needed=backup_needed,
            emergency=emergency,
        )

    async def async_check_integrity(self) -> dict[str, Any]:
        """Run the integrity check now (from the panel)."""
        return await self.safety.async_check_integrity()

    async def async_health(self, *, force: bool = False) -> dict[str, Any]:
        """Health checks for the database and the backups (cached)."""
        return await self.safety.async_health(force=force)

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
        revert: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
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
    ) -> dict[str, Any]:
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
    ) -> dict[str, Any]:
        """What applying a draft deletes right away, and the safety chain before it."""
        return await self.retention.async_apply_preview(retention=retention, excluded=excluded)

    async def async_run_retention(self, *, include_drop: bool, include_daily: bool) -> int:
        """Enforce retention tiers (called by the scheduler); returns the entities purged."""
        return await self.retention.async_run_retention(
            include_drop=include_drop, include_daily=include_daily
        )

    # ---- Emergency (emergency.py)

    async def async_emergency_plan(self) -> dict[str, Any]:
        """The emergency path when the disk is nearly full, step by step."""
        return await self.emergency.async_emergency_plan()

    def orphans(self) -> dict[str, Any]:
        """Recorded entities / statistics whose entity no longer exists."""
        return self.emergency.orphans()

    def backup_plan(self, backup_list: dict[str, Any] | None = None) -> list[dict[str, Any]]:
        """Rotation plan for local backup copies."""
        return self.emergency.backup_plan(backup_list)

    def events_overview(self) -> list[dict[str, Any]]:
        """Recorded event types with what deleting them would mean."""
        return self.emergency.events_overview()

    def system_log_events(self) -> dict[str, Any] | None:
        """system_log_event rows pile up when system_log fires an event per log entry."""
        return self.emergency.system_log_events()

    def events_selection(self, event_types: list[str] | None) -> list[dict[str, Any]]:
        """Event types to delete: the given ones, else every excluded type."""
        return self.emergency.events_selection(event_types)
