"""Long-term statistics by age: limits, plan and the nightly run."""

from __future__ import annotations

import logging
import time
from typing import TYPE_CHECKING, Any, NotRequired, TypedDict

from homeassistant.exceptions import HomeAssistantError

from . import database, safety
from . import usage as usage_mod

if TYPE_CHECKING:
    from .coordinator import StorageCoordinator

_LOGGER = logging.getLogger(__name__)

STATS_KEEP_MONTHS = (6, 12, 18, 24, 36, 48, 60, 84)
STATS_ROW_BYTES = 100  # fallback size of one long-term statistics row
DAYS_PER_MONTH = 30.4375
# what the nightly run may delete unasked: rows that passed the limit lately. A
# statistic with older ones changed its group (another meter in the Energy
# dashboard), took over a predecessor's rows, or was imported: that waits
NIGHTLY_DAYS = 45


class Status(TypedDict):
    """The limits, and whether the nightly run follows them."""

    stats_months: int | None
    energy_months: int | None
    # the months there are to choose from
    options: list[int]
    # the nightly run follows limits that keep at least what was applied
    active: bool
    applied: list[int | None] | None
    # statistics no limit reaches
    forever: list[str]
    # past the limit by more than a night can explain: kept until confirmed
    waiting: list[str]


class Group(TypedDict):
    """What a limit deletes of its statistics."""

    # None: no limit
    months: int | None
    statistics: int
    rows: int
    bytes: int
    cutoff: NotRequired[float]
    oldest: NotRequired[float | None]


class Item(TypedDict):
    """A statistic with rows past its limit."""

    statistic_id: str
    metadata_id: int
    rows: int
    cutoff: float
    group: str
    oldest: float


class Summary(TypedDict):
    """What the limits delete: the energy dashboard's ("energy") and the others ("other")."""

    groups: dict[str, Group]
    rows: int
    bytes: int


class Plan(Summary):
    """The same with each statistic."""

    items: list[Item]


def _limits_cover(applied: list[int | None], new: list[int | None]) -> bool:
    """Whether the new limits keep at least as much as the applied ones."""
    return all(n is None or (a is not None and n >= a) for a, n in zip(applied, new, strict=True))


class StatisticsAge:
    """The limits for old long-term statistics and the runs that keep them."""

    def __init__(self, coordinator: StorageCoordinator) -> None:
        """Keep the coordinator: data, store and hass come from it."""
        self._c = coordinator

    def status(self) -> Status:
        """Limits for long-term statistics and whether the nightly run follows them."""
        data = self._c.store.data
        current = [data.stats_keep_months, data.energy_stats_keep_months]
        return {
            "stats_months": data.stats_keep_months,
            "energy_months": data.energy_stats_keep_months,
            "options": list(STATS_KEEP_MONTHS),
            "active": any(current)
            and data.stats_limits_applied is not None
            and _limits_cover(data.stats_limits_applied, current),
            "applied": data.stats_limits_applied,
            "forever": list(data.stats_forever),
            "waiting": list(data.stats_waiting),
        }

    def set_limits(self, stats_months: int | None, energy_months: int | None) -> Status:
        """Save the limits; nothing is deleted until they are applied once."""
        for months in (stats_months, energy_months):
            if months is not None and months not in STATS_KEEP_MONTHS:
                raise HomeAssistantError(f"Unsupported number of months: {months}")
        data = self._c.store.data
        data.stats_keep_months = stats_months
        data.energy_stats_keep_months = energy_months
        data.stats_waiting = []  # the next night looks again, by the new limits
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

    def set_forever(self, statistic_id: str, on: bool) -> Status:
        """Keep one statistic forever, whatever the limits say, or treat it like the others again."""
        data = self._c.store.data
        if on == (statistic_id in data.stats_forever):
            return self.status()
        if on:
            data.stats_forever = sorted({*data.stats_forever, statistic_id})
        else:
            data.stats_forever = [s for s in data.stats_forever if s != statistic_id]
            # its old rows would go in the night without a preview: the run
            # waits for a confirmed one, as after a shorter limit
            data.stats_limits_applied = None
        data.stats_waiting = [s for s in data.stats_waiting if s != statistic_id]
        self._c.renames.remember()
        self._c.store.schedule_save()
        self._c.store.log("statistics_forever", 0, {"statistic_id": statistic_id, "on": on})
        return self.status()

    def forget_gone(self) -> None:
        """After an analysis: ids kept forever that have neither rows nor an entity.

        A rename leaves the old id behind (renames.py) for the case that its
        rows stayed there. An imported statistic (``source:id``) has no entity:
        it stays, the import may come back.
        """
        data = self._c.store.data
        there = {*((data.analysis or {}).get("statistics") or {}), *self._c.known_entities()}
        if there:
            data.stats_forever = [s for s in data.stats_forever if s in there or ":" in s]

    def row_bytes(self) -> float:
        stats = (self._c.store.data.analysis or {}).get("statistics") or {}
        rows = sum(int(v.get("rows") or 0) for v in stats.values())
        size = sum(int(v.get("est_bytes") or 0) for v in stats.values())
        return size / rows if rows and size else float(STATS_ROW_BYTES)

    async def async_plan(self, stats_months: int | None, energy_months: int | None) -> Plan:
        """Long-term rows the limits would delete, split into energy dashboard and other."""
        now = time.time()
        energy = await usage_mod.async_energy_statistics(self._c.hass)
        forever = set(self._c.store.data.stats_forever)
        per_row = self.row_bytes()
        groups: dict[str, Group] = {}
        items: list[Item] = []
        for group, months in (("other", stats_months), ("energy", energy_months)):
            info: Group = {"months": months, "statistics": 0, "rows": 0, "bytes": 0}
            groups[group] = info
            if months is None:
                continue
            cutoff = now - months * DAYS_PER_MONTH * 86400
            info["cutoff"] = cutoff
            oldest: float | None = None
            for statistic_id, metadata_id, rows, first in await database.async_old_statistics(
                self._c.hass, cutoff
            ):
                if statistic_id in forever or (statistic_id in energy) != (group == "energy"):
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
                        "oldest": first,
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

    async def async_current(self) -> Plan:
        data = self._c.store.data
        return await self.async_plan(data.stats_keep_months, data.energy_stats_keep_months)

    async def async_delete(self, plan: Plan) -> int:
        by_cutoff: dict[float, list[int]] = {}
        for item in plan["items"]:
            by_cutoff.setdefault(item["cutoff"], []).append(item["metadata_id"])
        return await database.async_delete_old_statistics(
            self._c.hass, [(ids, cutoff) for cutoff, ids in by_cutoff.items()]
        )

    def _wait_for(self, statistic_ids: list[str]) -> None:
        data = self._c.store.data
        if statistic_ids != data.stats_waiting:
            data.stats_waiting = statistic_ids
            self._c.store.schedule_save()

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
        result = data.integrity.get("result") if data.integrity else None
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
            due: list[Item] = []
            waiting: list[Item] = []
            for item in plan["items"]:
                late = item["oldest"] < item["cutoff"] - NIGHTLY_DAYS * 86400
                (waiting if late else due).append(item)
            self._wait_for(sorted(i["statistic_id"] for i in waiting))
            plan["items"] = due
            if not due:
                return 0
            rows = 0

            def write(failed: dict[str, Any]) -> None:
                if failed:
                    # how many went until then is not known
                    told = {"statistics": len(due), **failed}
                else:
                    told = {"rows": rows, "statistics": len(due)}
                if rows or failed:
                    self._c.store.log("statistics_age_run", 0, told)

            async with self._c.store.async_scheduled(
                "statistics_age", {"statistics": len(due)}, write
            ):
                rows = await self.async_delete(plan)
        return rows
