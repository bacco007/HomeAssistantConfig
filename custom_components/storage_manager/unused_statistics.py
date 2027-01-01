"""Long-term statistics nothing shows: finding them, switching them off or deleting them."""

from __future__ import annotations

from collections.abc import Iterable
import logging
import time
from typing import TYPE_CHECKING, Any, NotRequired, TypedDict

from homeassistant.helpers import (
    entity_registry as er,
)
from homeassistant.helpers.recorder import get_instance

from . import (
    advisor,
    database,
)
from .analysis_types import Amount, StatisticInfo
from .const import (
    USAGE_MAX_AGE,
)
from .store import is_damaged
from .targets import LOG_IDS_MAX

if TYPE_CHECKING:
    from .coordinator import StorageCoordinator

_LOGGER = logging.getLogger(__name__)
STALE_IMPORT_DAYS = 90  # imported statistics without a new row for this long


class Unused(TypedDict):
    """A statistic that only costs space."""

    statistic_id: str
    bytes: int
    rows: int
    last: float | None
    # noise, time, disabled, excluded or stale_import
    kind: str
    name: NotRequired[str]
    # of an import: what filled it
    source: NotRequired[str | None]


def _unused(statistic_id: str, info: StatisticInfo, kind: str) -> Unused:
    """A statistic of the analysis that only costs space."""
    return {
        "statistic_id": statistic_id,
        "bytes": int(info.get("est_bytes") or 0),
        "rows": int(info.get("rows") or 0),
        "last": info.get("last"),
        "kind": kind,
    }


class Listed(TypedDict):
    """Every statistic that only costs space, the largest first."""

    items: list[Unused]
    bytes: int
    # switched off already
    off: list[str]
    # the package file can be used: without it none can be switched off
    packages: bool


class SwitchedOn(TypedDict):
    """After switching statistics on again."""

    stats_off: list[str]
    packages_missing: bool
    restart_required: bool


class UnusedStatistics:
    """Long-term statistics nothing shows: finding them, switching them off or deleting them."""

    def __init__(self, coordinator: StorageCoordinator) -> None:
        """Keep the coordinator: hass, store and the shared data come from it."""
        self._c = coordinator
        self._unused: Amount | None = None
        self._unused_key: tuple[Any, ...] | None = None

    async def async_unused_statistics(self) -> Listed:
        """Long-term statistics that only cost space.

        - diagnostic and time sensors that still compile statistics, unless an
          energy dashboard or statistics card shows them: switched off by
          removing their state_class, then cleared
        - statistics of disabled entities: nothing adds to them any more
        - statistics of entities the recorder no longer records (excluded by
          us, by YAML or left out of an include list): they stopped growing
        - imported statistics without a new row for STALE_IMPORT_DAYS
        Statistics of deleted entities are the "statistics" target.
        """
        data = self._c.store.data
        analysis = data.analysis or {}
        stats = analysis.get("statistics") or {}
        entities = analysis.get("entities") or {}
        ent_reg = er.async_get(self._c.hass)
        now = time.time()
        # switched off already, or kept forever on purpose
        off = set(data.stats_off)
        skip = {*off, *data.stats_forever}
        found: list[Unused] = []
        candidates: dict[str, Unused] = {}
        recorded = getattr(get_instance(self._c.hass), "entity_filter", None)
        for sid, info in stats.items():
            if sid in skip:
                continue
            if info.get("source") != "recorder":
                last = info.get("last")
                if last is not None and now - float(last) > STALE_IMPORT_DAYS * 86400:
                    candidates[sid] = _unused(sid, info, "stale_import")
                    candidates[sid]["source"] = info.get("source")
                continue
            if info.get("imported"):
                # filled by an import, not by the entity: that one being
                # disabled or not recorded says nothing about it
                continue
            entry = ent_reg.async_get(sid)
            if entry is not None and entry.disabled_by is not None:
                candidates[sid] = _unused(sid, info, "disabled")
                continue
            exists = entry is not None or self._c.hass.states.get(sid) is not None
            if exists and recorded is not None and not recorded(sid):
                candidates[sid] = _unused(sid, info, "excluded")
                continue
            if self._c.hass.states.get(sid) is None or sid not in entities:
                continue
            kind = advisor.statistics_noise(self._c.advice.facts(sid, entities[sid]))
            if kind is not None:
                candidates[sid] = _unused(sid, info, kind)
        if candidates:
            # an Energy dashboard or a statistics card still shows old hours,
            # also of a disabled meter or a former provider's import
            usage = await self._c.async_usage(set(candidates))
            found.extend(
                item
                for sid, item in candidates.items()
                if not (usage.get(sid) and usage[sid].needs_statistics)
            )
        for item in found:
            state = self._c.hass.states.get(item["statistic_id"])
            item["name"] = (state.name if state else None) or item["statistic_id"]
        found.sort(key=lambda i: i["bytes"], reverse=True)
        return {
            "items": found,
            "bytes": sum(i["bytes"] for i in found),
            "off": sorted(off),
            "packages": self._c.packages.available,
        }

    async def async_sweep_statistics_off(self) -> list[str]:
        """Clear what was compiled before the state_class removal took effect.

        Until Home Assistant restarts with the customize entry, the sensor keeps
        compiling hourly rows. Once its state has no state_class any more,
        what came since is cleared, once. A statistic with older rows is left
        alone: they came from elsewhere (another sensor renamed to this id,
        hours moved or restored), and nothing would bring them back.
        """
        if self._c.lock.locked():
            # a change runs (an Undo may be putting such rows back): next time
            return []
        data = self._c.store.data
        if gone := set(data.stats_off_sweep) - set(data.stats_off):
            # switched on again: also while the rest waits, or a later switching
            # off would clear everything since the first
            self.forget_sweeps(gone)
        if not data.stats_off_sweep:
            return []
        if is_damaged(self._c.store.data.integrity):
            _LOGGER.warning(
                "Clearing switched-off statistics waits: the database failed its integrity check"
            )
            return []
        async with self._c.lock:
            waiting = {e: t for e, t in data.stats_off_sweep.items() if e in data.stats_off}
            due = [
                entity_id
                for entity_id in sorted(waiting)
                if (state := self._c.hass.states.get(entity_id)) is not None
                and state.attributes.get("state_class") is None
            ]
            # imported under the id since: not what the sensor compiled
            spare = await database.async_imported_statistics(self._c.hass, due)
            spare |= await database.async_statistics_with_older_rows(
                # the first hour compiled began before the switch
                self._c.hass,
                {e: waiting[e] - 3600 for e in due},
            )
            ids = [i for i in due if i not in spare]
            if ids:
                await database.async_clear_statistics(self._c.hass, ids)
                self._c.store.log("statistics_off_run", 0, {"statistics": ids[:LOG_IDS_MAX]})
            left = {e: t for e, t in waiting.items() if e not in due}
            if left != data.stats_off_sweep:
                data.stats_off_sweep = left
                self._c.store.schedule_save()
            return ids

    def forget_sweeps(self, entity_ids: Iterable[str]) -> None:
        """Nothing compiled since is cleared: these are switched on again."""
        data = self._c.store.data
        for entity_id in entity_ids:
            data.stats_off_sweep.pop(entity_id, None)
        self._c.store.schedule_save()

    async def async_statistics_on(self, entity_ids: list[str]) -> SwitchedOn:
        """Undo switching statistics off (takes effect after a restart)."""
        data = self._c.store.data
        data.stats_off = sorted(set(data.stats_off) - set(entity_ids))
        self.forget_sweeps(entity_ids)
        written = await self._c.async_sync_package()
        self._c.store.log("statistics_on", 0, {"entities": len(entity_ids)})
        await self._c.async_refresh()
        return {
            "stats_off": data.stats_off,
            "packages_missing": not written,
            "restart_required": self._c.recorder_status()["restart_required"],
        }

    async def async_summary(self) -> Amount | None:
        """Count and size of unused statistics for the overview (cached)."""
        analysis = self._c.store.data.analysis
        if not analysis or not analysis.get("statistics"):
            return None
        key = (
            analysis.get("generated_at"),
            len(analysis.get("statistics") or {}),
            tuple(self._c.store.data.stats_off),
            int(time.time() // USAGE_MAX_AGE),
        )
        if key != self._unused_key:
            try:
                unused = await self.async_unused_statistics()
            except Exception:  # noqa: BLE001 - the overview must not fail on it
                _LOGGER.debug("Unused statistics not available", exc_info=True)
                return None
            items = [
                i
                for i in unused["items"]
                if unused["packages"] or i["kind"] not in ("noise", "time")
            ]
            self._unused = {"count": len(items), "bytes": sum(i["bytes"] for i in items)}
            self._unused_key = key
        return self._unused

    async def async_unused_selection(self, statistic_ids: list[str] | None) -> list[Unused]:
        """Unused statistics: all for None, the given ids otherwise (an empty list names none).

        For None (the action, without a preview) imported ones without new rows
        stay: the old years of a meter look the same, and nothing brings them back.
        """
        items = (await self.async_unused_statistics())["items"]
        if statistic_ids is not None:
            wanted = set(statistic_ids)
            items = [i for i in items if i["statistic_id"] in wanted]
        else:
            items = [i for i in items if i["kind"] != "stale_import"]
        # asked now: an older analysis does not know which were imported
        ask = [i["statistic_id"] for i in items if i["kind"] != "stale_import"]
        imported = await database.async_imported_statistics(self._c.hass, ask)
        items = [i for i in items if i["statistic_id"] not in imported]
        if not self._c.packages.available:
            # without the package file they would just be compiled again
            items = [i for i in items if i["kind"] not in ("noise", "time")]
        return items
