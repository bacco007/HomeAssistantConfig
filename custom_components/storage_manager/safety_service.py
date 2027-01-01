"""The safety chain and the health checks as the coordinator offers them."""

from __future__ import annotations

import time
from typing import TYPE_CHECKING, Any

from homeassistant.exceptions import HomeAssistantError
from homeassistant.util import dt as dt_util

from . import (
    database,
    external_backups,
    health,
    safety,
    statistics_check,
)
from .const import (
    BACKUPS_MAX_AGE,
    CONF_BACKUP_BEFORE_DELETE,
    CONF_BACKUP_ROTATION,
    CONF_TARGETED_BACKUP,
    HEALTH_MAX_AGE,
    STATISTICS_CHECK_MAX_AGE,
)
from .errors import raise_if_busy
from .targets import (
    UNDO_SPACE_MARGIN,
)

if TYPE_CHECKING:
    from .coordinator import StorageCoordinator


def _wal_size(path: Any) -> int | None:
    """Size of the SQLite write-ahead log (blocking)."""
    if path is None:
        return None
    try:
        return int(path.with_name(path.name + "-wal").stat().st_size)
    except OSError:
        return 0


class Safety:
    """The safety chain and the health checks as the coordinator offers them."""

    def __init__(self, coordinator: StorageCoordinator) -> None:
        """Keep the coordinator: hass, store and the shared data come from it."""
        self._c = coordinator

    async def async_safety_plan(
        self, *, delete_bytes: int = 0, backup_needed: bool = True, undo: bool = False
    ) -> safety.ChainPlan:
        """Preview of the safety chain for the current state.

        With a targeted backup the full backup is only the fallback: the plan
        shows the targeted one and how much space it needs.
        """
        plan = await self._safety_plan(
            delete_bytes=delete_bytes, backup_needed=backup_needed and not undo
        )
        in_backup = database.in_backup(self._c.hass)
        if undo:
            # what happens when the undo file is not possible: the full backup,
            # or the deletion stops (no backup wanted, or none holds the database)
            plan["backup"] = {
                "action": "undo",
                "fallback": bool(self._c.options[CONF_BACKUP_BEFORE_DELETE]) and in_backup,
            }
            plan["space"]["undo"] = delete_bytes // 2 + UNDO_SPACE_MARGIN
        elif (
            plan["backup"]["action"] == "disabled"
            and backup_needed
            and self._c.options[CONF_TARGETED_BACKUP]
        ):
            # rows no undo file takes (outdated rows with the nightly purge off),
            # and no full backup wanted: the run stops and asks (cleanup.py)
            plan["backup"] = {"action": "stop_no_copy"}
        elif plan["backup"]["action"] in ("create", "reuse") and not in_backup:
            # the run stops: the preview says so instead of promising a backup
            plan["backup"] = {"action": "without_database"}
        return plan

    async def _safety_plan(
        self, *, delete_bytes: int = 0, backup_needed: bool = True
    ) -> safety.ChainPlan:
        return await safety.async_plan(
            self._c.hass,
            path=database.sqlite_path(self._c.hass),
            store=self._c.store,
            db_size=int(self._c.data["database"]["size"] or 0),
            live_bytes=self.live_bytes(),
            delete_bytes=delete_bytes,
            disk_free=int(self._c.data["disk"]["free"]),
            backup_enabled=bool(self._c.options[CONF_BACKUP_BEFORE_DELETE]),
            backup_needed=backup_needed,
            server=database.on_server(self._c.hass),
            addon=database.database_addon(self._c.hass),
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
        await self._c.async_refresh()
        try:
            return await safety.async_run(
                self._c.hass,
                path=database.sqlite_path(self._c.hass),
                store=self._c.store,
                db_size=int(self._c.data["database"]["size"] or 0),
                live_bytes=self.live_bytes(),
                delete_bytes=delete_bytes,
                disk_free=int(self._c.data["disk"]["free"]),
                backup=bool(self._c.options[CONF_BACKUP_BEFORE_DELETE])
                and backup_needed
                and not skip_backup,
                on_step=lambda key: self._c.set_busy(f"safety_{key}"),
                server=database.on_server(self._c.hass),
                emergency=emergency,
                addon=database.database_addon(self._c.hass),
                in_backup=database.in_backup(self._c.hass),
            )
        finally:
            self._c.set_busy(None)

    async def async_check_integrity(self) -> safety.Checked:
        """Run the integrity check now (from the panel)."""
        raise_if_busy(self._c.lock)
        async with self._c.lock:
            self._c.set_busy("safety_integrity")
            try:
                result = await safety.async_integrity(
                    self._c.hass, database.sqlite_path(self._c.hass), self._c.store, force=True
                )
            finally:
                self._c.set_busy(None)
        self._c.invalidate("health")
        await self._c.async_refresh()
        return result

    async def async_health(self, *, force: bool = False) -> health.Health:
        """Health checks for the database and the backups (cached)."""
        if force:
            self._c.invalidate("health", "statistics_issues", "backup_info", "counted_by")
        found: health.Health | None = await self._c.cached(
            "health", HEALTH_MAX_AGE, self._async_build_health
        )
        if found is None:
            # failed (logged): tried again with the next look, not in ten minutes
            self._c.invalidate("health")
            raise HomeAssistantError("health_unavailable")
        return found.copy()

    async def _async_build_health(self) -> health.Health:
        hass = self._c.hass
        stat_issues: statistics_check.Report | None = await self._c.cached(
            "statistics_issues",
            STATISTICS_CHECK_MAX_AGE,
            lambda: statistics_check.async_report(hass),
        )
        if stat_issues:
            # which statistics belong to no entity Home Assistant knows: those can move
            known = self._c.known_entities()
            for item in stat_issues["items"]:
                item["orphan"] = item["statistic_id"] not in known
        info: health.BackupInfo | None = await self._c.cached(
            "backup_info", BACKUPS_MAX_AGE, lambda: health.async_backup_info(hass)
        )
        path = database.sqlite_path(hass)
        wal = await hass.async_add_executor_job(_wal_size, path)
        data = self._c.data
        addons = data["addons"] if data else None
        db_checks = health.database_checks(
            dialect=(self._c.store.data.analysis or {}).get("dialect"),
            file_bytes=data["database"]["size"] if data else None,
            wal_bytes=wal,
            samples=self._c.store.data.db_samples,
            integrity=self._c.store.data.integrity,
            statistics_issues=stat_issues,
            now=time.time(),
            writers=self._c.store.data.heavy_writers,
            purge=self._c.purge_watch.status(),
        )
        backup_checks = health.backup_checks(
            info,
            disk_free=data["disk"]["free"] if data else 0,
            attestations=self._c.store.data.attestations,
            now=dt_util.utcnow(),
            external=self._c.external_backups(),
            auto=external_backups.auto_backup(self._c.hass),
            rotation=bool(self._c.options[CONF_BACKUP_ROTATION]) and not self._c.thinning.paused(),
            small=await self._c.async_small_backups_status() if self._c.small_backups.on else None,
            installed=[a["slug"] for a in (addons["items"] if addons else [])],
        )
        if health.mark_hidden(backup_checks, self._c.store.data.hidden_checks):
            self._c.store.schedule_save()
        return {
            "database": {"status": health.summary(db_checks), "checks": db_checks},
            "backups": {"status": health.summary(backup_checks), "checks": backup_checks},
            "checked_at": dt_util.utcnow().isoformat(),
        }

    def attest(self, key: str, done: bool) -> None:
        """Record (or clear) a user confirmation such as a restore test."""
        if key not in health.ATTESTATIONS:
            raise HomeAssistantError(f"Unknown confirmation {key}")
        if done:
            self._c.store.data.attestations[key] = dt_util.utcnow().isoformat()
        else:
            self._c.store.data.attestations.pop(key, None)
        self._c.store.schedule_save()
        self._c.invalidate("health")

    async def async_hide_check(self, key: str, hidden: bool) -> health.Health:
        """Hide a backup warning until its situation changes, or show it again."""
        data = self._c.store.data
        if hidden:
            checks = (await self._c.async_health())["backups"]["checks"]
            if not health.hide(checks, key, data.hidden_checks):
                raise HomeAssistantError(f"Cannot hide {key}")
        else:
            data.hidden_checks.pop(key, None)
        self._c.store.schedule_save()
        self._c.invalidate("health")
        return await self._c.async_health()

    def safe_targets(self) -> list[str]:
        """Targets of the one-click safe cleanup (backups only with rotation on)."""
        targets = ["files"]
        if self._c.options[CONF_BACKUP_ROTATION]:
            targets.insert(0, "backups")
        return targets

    def repack_possible(self) -> bool:
        """Whether a repack fits on the disk (SQLite: measured page layout)."""
        if not self._c.data:
            return False
        plan = self._c.data["database"].get("repack")
        if plan is not None:
            return plan["method"] is not None
        size = float(self._c.data["database"]["size"] or 0)
        return bool(self._c.data["disk"]["free"] > size * 1.1)

    def live_bytes(self) -> int:
        """Data in the database file (without free pages) as far as known."""
        repack_plan = self._c.data["database"].get("repack")
        if repack_plan is not None:
            return int(repack_plan["live_bytes"])
        return int(self._c.data["database"]["size"] or 0)
