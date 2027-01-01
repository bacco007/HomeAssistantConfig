"""How large the database gets within a year, as things are and with the recommendations.

At today's rate of writing: each entity ends up with the days it keeps, events
stay as they are, and every long-term statistic grows by an hourly row unless
a limit stops it. An estimate for a sentence in the panel, nothing acts on it.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, TypedDict

from . import database, estimate
from . import usage as usage_mod
from .analysis_types import EntityInfo, StatisticInfo
from .const import TIER_DROP, tier_days

if TYPE_CHECKING:
    from .coordinator import StorageCoordinator

YEAR_DAYS = 365
YEAR_HOURS = 24 * YEAR_DAYS
MONTH_HOURS = 730
SHORT_ROWS_PER_DAY = 288  # 5-minute statistics are counted with the hourly ones


def _window(tier: str | None, excluded: bool, standard: int) -> float:
    """Days an entity holds after a year."""
    if excluded:
        return 0.0
    if tier == TIER_DROP:
        return 1 / 24
    days = tier_days(tier)
    return float(min(days if days is not None else standard, YEAR_DAYS))


class InAYear(TypedDict):
    """The size of the database: bytes."""

    now: int
    year: int
    # with every recommendation accepted
    year_advised: int
    # of it, what the long-term statistics grow by
    statistics: int


class Outlook:
    """The size of the database in a year."""

    def __init__(self, coordinator: StorageCoordinator) -> None:
        """Keep the coordinator: the analysis, the settings and the advice come from it."""
        self._c = coordinator

    def _states(self, entities: Mapping[str, EntityInfo], windows: Mapping[str, float]) -> float:
        """Bytes gained (+) or freed (-) once every entity holds its window."""
        delta = 0.0
        for entity_id, days in windows.items():
            info = entities[entity_id]
            rows = int(info.get("rows") or 0)
            size = estimate.state_bytes(info)
            if rows and size:
                delta += size / rows * estimate.rate(info) * days - size
        return delta

    def _statistics(self, statistics: Mapping[str, StatisticInfo], energy: set[str]) -> float:
        """Bytes the long-term statistics grow by."""
        data = self._c.store.data
        known = self._c.known_entities()
        short = SHORT_ROWS_PER_DAY * self._c.standard_days()
        grown = 0.0
        for statistic_id, info in statistics.items():
            rows = int(info.get("rows") or 0)
            if not rows or not (statistic_id in known or ":" in statistic_id):
                continue
            months = (
                None
                if statistic_id in data.stats_forever
                else data.energy_stats_keep_months
                if statistic_id in energy
                else data.stats_keep_months
            )
            more = YEAR_HOURS
            if months is not None:
                more = max(0, min(more, months * MONTH_HOURS + short - rows))
            grown += int(info.get("est_bytes") or 0) / rows * more
        return grown

    async def async_get(self) -> InAYear | None:
        """Bytes now, in a year, and in a year with every recommendation accepted."""
        c = self._c
        analysis = c.store.data.analysis or {}
        entities = analysis.get("entities") or {}
        size = await database.async_database_size(c.hass, analysis)
        if not entities or not size:
            return None
        data = c.store.data
        rules = await c.group_rules.async_enforced()
        excluded = {*data.excluded, *data.rule_excluded}
        standard = c.standard_days()
        known = c.known_entities()

        def window(entity_id: str) -> float:
            tier = data.retention.get(entity_id) or rules.get(entity_id)
            return _window(tier, entity_id in excluded, standard)

        # what is gone from Home Assistant writes nothing more, its rows stay until cleaned
        windows = {e: window(e) for e in entities if e in known}
        advised = dict(windows)
        for entity_id, advice in (await c.async_advice()).items():
            action = advice.get("action")
            if action and not advice.get("conflict") and entity_id in advised:
                advised[entity_id] = _window(action, action == "excluded", standard)
        try:
            energy = await usage_mod.async_energy_statistics(c.hass)
        except usage_mod.EnergyUnknownError:
            energy = set()  # only an estimate: they count with the others
        used = max(0, size - int(analysis.get("freelist_bytes") or 0))
        grown = self._statistics(analysis.get("statistics") or {}, energy)
        return {
            "now": int(size),
            "year": max(0, int(used + self._states(entities, windows) + grown)),
            "year_advised": max(0, int(used + self._states(entities, advised) + grown)),
            "statistics": int(grown),
        }
