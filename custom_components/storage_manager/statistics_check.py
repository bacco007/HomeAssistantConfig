"""Check the long-term statistics, read only.

Three things, each in plain terms for the panel:

- what Home Assistant's own statistics check reports, per statistic (a
  changed unit, a removed state class, a statistic without its sensor);
- hours without statistics in the last 30 days: Home Assistant did not run
  then, nothing can fill them, but it explains a gap in an energy graph;
- hours a statistic has twice. The recorder's unique index on statistic and
  hour prevents them; only a database without that index is counted.
"""

from __future__ import annotations

import logging
import time
from typing import Any, NotRequired, TypedDict

from homeassistant.core import HomeAssistant
from homeassistant.helpers.recorder import get_instance
from sqlalchemy import inspect, text
from sqlalchemy.orm import Session

from . import database

_LOGGER = logging.getLogger(__name__)

GAP_DAYS = 30
HOUR = 3600
ITEMS_SHOWN = 20
SPANS_SHOWN = 30


class Issue(TypedDict):
    """A problem Home Assistant's own check reports."""

    statistic_id: str
    type: str
    # what Home Assistant says about it, by type
    data: dict[str, Any]
    # it belongs to no entity Home Assistant knows (safety_service.py)
    orphan: NotRequired[bool]


class Span(TypedDict):
    """Hours in a row without statistics."""

    start: int
    end: int
    hours: int


class Gaps(TypedDict):
    """The hours without statistics in the last ``days``."""

    hours: int
    spans: list[Span]
    days: int


class Report(TypedDict):
    """The state of the long-term statistics."""

    # problems by type
    types: dict[str, int]
    # the first ones, and how many there are beyond
    items: list[Issue]
    more: int
    # None: could not be read
    gaps: Gaps | None
    duplicates: int | None


def _plain(value: Any) -> Any:
    """A value the panel can show: text, number, bool or None."""
    return value if value is None or isinstance(value, (str, int, float, bool)) else str(value)


def _validate(hass: HomeAssistant) -> list[Issue]:
    from homeassistant.components.recorder.statistics import (  # noqa: PLC0415
        validate_statistics,
    )

    items: list[Issue] = []
    for statistic_id, issues in validate_statistics(hass).items():
        for issue in issues:
            data = {k: _plain(v) for k, v in (issue.data or {}).items()}
            items.append({"statistic_id": str(statistic_id), "type": str(issue.type), "data": data})
    items.sort(key=lambda item: (item["type"], item["statistic_id"]))
    return items


def hour_gaps(starts: list[float], since: float) -> Gaps:
    """Hours without statistics between the first and the last compiled hour.

    The hours after the last compiled one are not counted: the next is
    compiled at the turn of the hour. Spans newest first.
    """
    hours = sorted({int(round(s)) // HOUR for s in starts if s >= since})
    spans: list[Span] = []
    missing = 0
    for before, after in zip(hours, hours[1:], strict=False):
        gap = after - before - 1
        if gap > 0:
            missing += gap
            spans.append({"start": (before + 1) * HOUR, "end": after * HOUR, "hours": gap})
    spans.reverse()
    return {"hours": missing, "spans": spans[:SPANS_SHOWN], "days": GAP_DAYS}


def _unique_hours(session: Session) -> bool:
    """Whether an index lets each statistic have each hour once only."""
    for index in inspect(session.connection()).get_indexes("statistics"):
        if index.get("unique") and list(index.get("column_names") or []) == [
            "metadata_id",
            "start_ts",
        ]:
            return True
    return False


def _read(session: Session, since: float) -> tuple[list[float], int | None]:
    starts = [
        float(row[0])
        for row in session.execute(
            text("SELECT DISTINCT start_ts FROM statistics WHERE start_ts >= :since"),
            {"since": since},
        )
    ]
    if _unique_hours(session):
        return starts, 0
    duplicates = session.execute(
        text(
            "SELECT COUNT(*) FROM (SELECT metadata_id, start_ts FROM statistics "
            "GROUP BY metadata_id, start_ts HAVING COUNT(*) > 1) d"
        )
    ).scalar()
    return starts, int(duplicates or 0)


async def async_report(hass: HomeAssistant) -> Report | None:
    """Issues per statistic, missing hours and duplicate hours; None when unreadable."""
    try:
        items = await get_instance(hass).async_add_executor_job(_validate, hass)
    except Exception as err:  # noqa: BLE001 - recorder internals may change
        _LOGGER.debug("Statistics validation failed: %s", err)
        return None
    types: dict[str, int] = {}
    for item in items:
        types[item["type"]] = types.get(item["type"], 0) + 1
    since = (int(time.time()) // HOUR - GAP_DAYS * 24) * HOUR
    try:
        starts, duplicates = await database.async_read(hass, lambda s: _read(s, since))
        gaps: Gaps | None = hour_gaps(starts, since)
    except Exception as err:  # noqa: BLE001 - the check from Home Assistant still counts
        _LOGGER.debug("Reading the statistics hours failed: %s", err)
        gaps, duplicates = None, None
    return {
        "types": types,
        "items": items[:ITEMS_SHOWN],
        "more": max(len(items) - ITEMS_SHOWN, 0),
        "gaps": gaps,
        "duplicates": duplicates,
    }
