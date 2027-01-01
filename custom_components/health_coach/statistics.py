"""Rolling baselines read from Home Assistant's long-term statistics."""

from __future__ import annotations

import logging
from collections.abc import Iterable, Mapping
from datetime import datetime, timedelta
from typing import Any

from homeassistant.components.recorder import get_instance
from homeassistant.components.recorder.statistics import statistics_during_period
from homeassistant.core import HomeAssistant
from homeassistant.util import dt as dt_util

_LOGGER = logging.getLogger(__name__)

# A "usual day" needs at least this many complete days, or it is not shown.
MIN_TYPICAL_DAYS = 3

Rows = Iterable[Mapping[str, Any]]
Units = Mapping[str, str]


def summarise_mean(rows: Rows) -> float | None:
    """Return the average of the rows' 'mean' values, ignoring gaps."""
    values = [row["mean"] for row in rows if row.get("mean") is not None]
    if not values:
        return None
    return sum(values) / len(values)


def summarise_peak(rows: Rows) -> float | None:
    """Return the highest 'state' value in the rows (a daily running total)."""
    values = [row["state"] for row in rows if row.get("state") is not None]
    if not values:
        return None
    return max(values)


def _start_timestamp(row: Mapping[str, Any]) -> float | None:
    start = row.get("start")
    if isinstance(start, datetime):
        return start.timestamp()
    return float(start) if start is not None else None


def summarise_daily_totals(
    rows: Rows, before: float, days: int, min_days: int = MIN_TYPICAL_DAYS
) -> float | None:
    """Average the daily 'change' of the last ``days`` days that ended before ``before``.

    ``before`` is a timestamp (the start of today), so a partial day is never
    counted in the baseline. With fewer than ``min_days`` usable days there is no
    reliable "usual day", so None is returned.
    """
    totals = []
    for row in rows:
        start = _start_timestamp(row)
        if start is None or start >= before or row.get("change") is None:
            continue
        totals.append((start, row["change"]))
    totals.sort()
    recent = [change for _, change in totals[-days:]]
    if len(recent) < min_days:
        return None
    return sum(recent) / len(recent)


async def _fetch(
    hass: HomeAssistant,
    start: datetime,
    end: datetime,
    entity_ids: set[str],
    period: str,
    types: set[str],
    units: Units | None = None,
) -> dict[str, list[Mapping[str, Any]]]:
    """Fetch statistics through the recorder's own executor."""
    if "recorder" not in hass.config.components:
        return {}
    try:
        return await get_instance(hass).async_add_executor_job(
            statistics_during_period,
            hass,
            start,
            end,
            entity_ids,
            period,
            dict(units) if units else None,
            types,
        )
    except Exception:
        _LOGGER.debug("Could not read statistics for %s", entity_ids, exc_info=True)
        return {}


async def async_mean_baselines(
    hass: HomeAssistant,
    entity_ids: Mapping[str, str],
    days: int,
    units: Mapping[str, Units | None] | None = None,
) -> dict[str, float | None]:
    """Return the mean of daily means over the last ``days`` days.

    ``entity_ids`` maps a caller key to an entity id. ``units`` optionally maps
    the same keys to ``{unit_class: unit}`` so each average comes back in the
    unit the live value is converted to (for example grams to kilograms).
    Keys whose entity has no statistics map to None.
    """
    result: dict[str, float | None] = dict.fromkeys(entity_ids)
    if not entity_ids:
        return result
    end = dt_util.utcnow()
    start = end - timedelta(days=days)
    for key, entity_id in entity_ids.items():
        stats = await _fetch(
            hass,
            start,
            end,
            {entity_id},
            "day",
            {"mean"},
            (units or {}).get(key),
        )
        result[key] = summarise_mean(stats.get(entity_id, []))
    return result


async def async_daily_total_typical(
    hass: HomeAssistant,
    entity_id: str,
    days: int = 7,
    units: Units | None = None,
) -> float | None:
    """Return the usual daily total of a running-total sensor (steps, exercise).

    Averages the last ``days`` complete days; today's partial total is excluded.
    """
    end = dt_util.utcnow()
    start = end - timedelta(days=days + 2)
    today = dt_util.start_of_local_day().timestamp()
    stats = await _fetch(hass, start, end, {entity_id}, "day", {"change"}, units)
    return summarise_daily_totals(stats.get(entity_id, []), today, days)


async def async_previous_day_peak(
    hass: HomeAssistant, entity_id: str, units: Units | None = None
) -> float | None:
    """Return the highest running total seen in the last 24 hours.

    Daily totals (steps, exercise minutes) reset at midnight. Reading the peak
    over the last 24 hours lets a morning review still see yesterday's total.
    """
    end = dt_util.utcnow()
    start = end - timedelta(hours=24)
    stats = await _fetch(hass, start, end, {entity_id}, "hour", {"state"}, units)
    return summarise_peak(stats.get(entity_id, []))


async def async_history_days(hass: HomeAssistant, entity_id: str, days: int = 60) -> int:
    """Return how many of the last ``days`` days have statistics for ``entity_id``.

    This is how long the data has really been collected, which can be much
    longer than the time since this integration was installed.
    """
    end = dt_util.utcnow()
    start = end - timedelta(days=days)
    stats = await _fetch(hass, start, end, {entity_id}, "day", {"mean"})
    return sum(1 for row in stats.get(entity_id, []) if row.get("mean") is not None)
