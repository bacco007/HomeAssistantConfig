"""Long-term statistics by age: limits, plan and the nightly run."""

from __future__ import annotations

import logging
import time
from typing import TYPE_CHECKING, Any

from homeassistant.exceptions import HomeAssistantError

from . import database, safety
from . import usage as usage_mod

if TYPE_CHECKING:
    from .coordinator import StorageCoordinator

_LOGGER = logging.getLogger(__name__)

STATS_KEEP_MONTHS = (6, 12, 18, 24, 36, 48, 60, 84)
STATS_ROW_BYTES = 100  # fallback size of one long-term statistics row
DAYS_PER_MONTH = 30.4375


def _limits_cover(applied: list[int | None], new: list[int | None]) -> bool:
    """Whether the new limits keep at least as much as the applied ones."""
    return all(n is None or (a is not None and n >= a) for a, n in zip(applied, new, strict=True))


class StatisticsAge:
    """The limits for old long-term statistics and the runs that keep them."""

    def __init__(self, coordinator: StorageCoordinator) -> None:
        """Keep the coordinator: data, store and hass come from it."""
        self._c = coordinator

    def status(self) -> dict[str, Any]:
        """Limits for long-term statistics and whether the nightly run follows them."""
        data = self._c.store.data
        current = [data.stats_keep_months, data.energy_stats_keep_months]
        return {
            "stats_months": data.stats_keep_months,
            "energy_months": data.energy_stats_keep_months,
            "options": list(STATS_KEEP_MONTHS),
            # the nightly run follows limits that keep at least what was applied
            "active": any(current)
            and data.stats_limits_applied is not None
            and _limits_cover(data.stats_limits_applied, current),
            "applied": data.stats_limits_applied,
        }

    def set_limits(self, stats_months: int | None, energy_months: int | None) -> dict[str, Any]:
        """Save the limits; nothing is deleted until they are applied once."""
        for months in (stats_months, energy_months):
            if months is not None and months not in STATS_KEEP_MONTHS:
                raise HomeAssistantError(f"Unsupported number of months: {months}")
        data = self._c.store.data
        data.stats_keep_months = stats_months
        data.energy_stats_keep_months = energy_months
        applied = data.stats_limits_applied
        if applied is not None and not _limits_cover(applied, [stats_months, energy_months]):
            # shorter than what was applied: the nightly run waits for a confirmed run
            data.stats_limits_applied = None
        self._c.store.schedule_save()
        self._c.store.log(
            "statistics_retention",
            0,
            {"stats_months": stats_months, "energy_months": energy_months},
        )
        return self.status()

    def row_bytes(self) -> float:
        stats = (self._c.store.data.analysis or {}).get("statistics") or {}
        rows = sum(int(v.get("rows") or 0) for v in stats.values())
        size = sum(int(v.get("est_bytes") or 0) for v in stats.values())
        return size / rows if rows and size else float(STATS_ROW_BYTES)

    async def async_plan(
        self, stats_months: int | None, energy_months: int | None
    ) -> dict[str, Any]:
        """Long-term rows the limits would delete, split into energy dashboard and other."""
        now = time.time()
        energy = await usage_mod.async_energy_statistics(self._c.hass)
        per_row = self.row_bytes()
        groups: dict[str, dict[str, Any]] = {}
        items: list[dict[str, Any]] = []
        for group, months in (("other", stats_months), ("energy", energy_months)):
            info: dict[str, Any] = {"months": months, "statistics": 0, "rows": 0, "bytes": 0}
            groups[group] = info
            if months is None:
                continue
            cutoff = now - months * DAYS_PER_MONTH * 86400
            info["cutoff"] = cutoff
            oldest: float | None = None
            for statistic_id, metadata_id, rows, first in await database.async_old_statistics(
                self._c.hass, cutoff
            ):
                if (statistic_id in energy) != (group == "energy"):
                    continue
                info["statistics"] += 1
                info["rows"] += rows
                oldest = first if oldest is None else min(oldest, first)
                items.append(
                    {
                        "statistic_id": statistic_id,
                        "metadata_id": metadata_id,
                        "rows": rows,
                        "cutoff": cutoff,
                        "group": group,
                    }
                )
            info["bytes"] = int(info["rows"] * per_row)
            info["oldest"] = oldest
        return {
            "groups": groups,
            "rows": sum(g["rows"] for g in groups.values()),
            "bytes": sum(g["bytes"] for g in groups.values()),
            "items": items,
        }

    async def async_current(self) -> dict[str, Any]:
        data = self._c.store.data
        return await self.async_plan(data.stats_keep_months, data.energy_stats_keep_months)

    async def async_delete(self, plan: dict[str, Any]) -> int:
        by_cutoff: dict[float, list[int]] = {}
        for item in plan["items"]:
            by_cutoff.setdefault(item["cutoff"], []).append(item["metadata_id"])
        return await database.async_delete_old_statistics(
            self._c.hass, [(ids, cutoff) for cutoff, ids in by_cutoff.items()]
        )

    async def async_run(self) -> int:
        """Nightly: keep the applied limits (rows that aged past them since)."""
        data = self._c.store.data
        if not self.status()["active"]:
            return 0
        if not (await self._c.async_schema())["ok"]:
            _LOGGER.warning(
                "Statistics limits skipped: the recorder schema is not the expected one"
            )
            return 0
        result = (data.integrity or {}).get("result")
        if result == safety.RESULT_ERROR:
            # the last check could not run: check again before deleting rows
            # that nothing brings back (the retention run, like Home
            # Assistant's own purge, only waits for a damaged file)
            result = (
                await safety.async_integrity(
                    self._c.hass, database.sqlite_path(self._c.hass), self._c.store, force=True
                )
            )["result"]
        if result in (safety.RESULT_CORRUPT, safety.RESULT_ERROR):
            _LOGGER.warning("Statistics limits skipped: the database integrity check failed")
            return 0
        async with self._c.lock:
            # the plan from the limits as they are once it is this run's turn:
            # a change while it waited (limits off or longer) holds
            if not self.status()["active"]:
                return 0
            plan = await self.async_current()
            if not plan["items"]:
                return 0
            await self._c.store.async_mark_running(
                "statistics_age", {"statistics": len(plan["items"])}
            )
            try:
                rows = await self.async_delete(plan)
            finally:
                await self._c.store.async_clear_running()
        _LOGGER.debug("Deleted %s long-term statistics rows past the limits", rows)
        return rows
