"""Long-term statistics nothing shows: finding them, switching them off or deleting them."""

from __future__ import annotations

import logging
import time
from typing import TYPE_CHECKING, Any

from homeassistant.helpers import (
    entity_registry as er,
)
from homeassistant.helpers.recorder import get_instance

from . import (
    advisor,
    database,
)
from .const import (
    USAGE_MAX_AGE,
)

if TYPE_CHECKING:
    from .coordinator import StorageCoordinator

_LOGGER = logging.getLogger(__name__)
STALE_IMPORT_DAYS = 90  # imported statistics without a new row for this long


class UnusedStatistics:
    """Long-term statistics nothing shows: finding them, switching them off or deleting them."""

    def __init__(self, coordinator: StorageCoordinator) -> None:
        """Keep the coordinator: hass, store and the shared data come from it."""
        self._c = coordinator
        self._unused: dict[str, int] | None = None
        self._unused_key: tuple[Any, ...] | None = None

    async def async_unused_statistics(self) -> dict[str, Any]:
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
        stats: dict[str, dict[str, Any]] = analysis.get("statistics") or {}
        entities: dict[str, dict[str, Any]] = analysis.get("entities") or {}
        ent_reg = er.async_get(self._c.hass)
        now = time.time()
        off = set(data.stats_off)
        found: list[dict[str, Any]] = []
        candidates: dict[str, dict[str, Any]] = {}
        recorded = getattr(get_instance(self._c.hass), "entity_filter", None)
        for sid, info in stats.items():
            item = {
                "statistic_id": sid,
                "bytes": int(info.get("est_bytes") or 0),
                "rows": int(info.get("rows") or 0),
                "last": info.get("last"),
            }
            if info.get("source") != "recorder":
                last = info.get("last")
                if last is not None and now - float(last) > STALE_IMPORT_DAYS * 86400:
                    candidates[sid] = {**item, "kind": "stale_import", "source": info.get("source")}
                continue
            if sid in off:
                continue
            entry = ent_reg.async_get(sid)
            if entry is not None and entry.disabled_by is not None:
                candidates[sid] = {**item, "kind": "disabled"}
                continue
            exists = entry is not None or self._c.hass.states.get(sid) is not None
            if exists and recorded is not None and not recorded(sid):
                candidates[sid] = {**item, "kind": "excluded"}
                continue
            if self._c.hass.states.get(sid) is None or sid not in entities:
                continue
            kind = advisor.statistics_noise(self._c.advice.facts(sid, entities[sid]))
            if kind is not None:
                candidates[sid] = {**item, "kind": kind}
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
        whatever is left is cleared.
        """
        if self._c.lock.locked():
            # a change runs (an Undo may be putting such rows back): next time
            return []
        async with self._c.lock:
            ids = [
                entity_id
                for entity_id in self._c.store.data.stats_off
                if (state := self._c.hass.states.get(entity_id)) is not None
                and state.attributes.get("state_class") is None
            ]
            if ids:
                await database.async_clear_statistics(self._c.hass, ids)
            return ids

    async def async_statistics_on(self, entity_ids: list[str]) -> dict[str, Any]:
        """Undo switching statistics off (takes effect after a restart)."""
        data = self._c.store.data
        data.stats_off = sorted(set(data.stats_off) - set(entity_ids))
        self._c.store.schedule_save()
        written = await self._c.async_sync_package()
        self._c.store.log("statistics_on", 0, {"entities": len(entity_ids)})
        await self._c.async_refresh()
        return {
            "stats_off": data.stats_off,
            "packages_missing": not written,
            "restart_required": self._c.recorder_status()["restart_required"],
        }

    async def async_summary(self) -> dict[str, int] | None:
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

    async def async_unused_selection(self, statistic_ids: list[str] | None) -> list[dict[str, Any]]:
        """Unused statistics: all for None, the given ids otherwise (an empty list names none)."""
        items: list[dict[str, Any]] = (await self.async_unused_statistics())["items"]
        if statistic_ids is not None:
            wanted = set(statistic_ids)
            items = [i for i in items if i["statistic_id"] in wanted]
        if not self._c.packages.available:
            # without the package file they would just be compiled again
            items = [i for i in items if i["kind"] not in ("noise", "time")]
        return items
