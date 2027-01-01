"""When the database is written to: new states per hour over the last week.

A grid of seven local days by 24 hours, as the rows still stored show it.
The query counts rows per quarter hour since a start on a full quarter hour
(the same on every engine, see activity.py); the quarters are folded onto
the local day and hour with Home Assistant's time zone. Hours still to come,
and hours older than the recorder keeps, have no count (None), not 0.

Each cell carries the time it starts, so the panel can ask who wrote in that
hour (``storage_manager/writers``).
"""

from __future__ import annotations

from datetime import UTC, datetime, timedelta, tzinfo
import time
from typing import TypedDict

from homeassistant.core import HomeAssistant
from homeassistant.helpers.recorder import get_instance
from homeassistant.util import dt as dt_util
from sqlalchemy import text
from sqlalchemy.orm import Session

from . import database
from .activity import BUCKET

DAYS = 7


class Day(TypedDict):
    """A local day by 24 hours."""

    date: str
    # new states; None: to come, or older than the recorder keeps
    hours: list[int | None]
    # when each hour starts; None: skipped by the clock
    starts: list[float | None]
    # seconds each hour lasts
    spans: list[int]


class Peak(TypedDict):
    """The hour with the most new states."""

    date: str
    hour: int
    rows: int
    start: float


class Grid(TypedDict):
    """Seven local days by 24 hours."""

    days: list[Day]
    total: int
    peak: Peak | None
    max: int


class Heatmap(Grid):
    """The grid, and how many days the recorder keeps."""

    keep_days: int


def _first_day(now: float, tz: tzinfo) -> datetime:
    today = datetime.fromtimestamp(now, UTC).astimezone(tz).date()
    first = today - timedelta(days=DAYS - 1)
    return datetime(first.year, first.month, first.day, tzinfo=tz)


def grid(buckets: dict[int, int], start: float, now: float, kept_from: float, tz: tzinfo) -> Grid:
    """Seven local days by 24 hours from quarter-hour counts since start (pure function)."""
    first = _first_day(now, tz).date()
    days: list[Day] = []
    counts = [[0] * 24 for _ in range(DAYS)]
    for offset in range(DAYS):
        date = first + timedelta(days=offset)
        starts: list[float | None] = []
        spans: list[int] = []
        for hour in range(24):
            local = datetime(date.year, date.month, date.day, hour, tzinfo=tz)
            # an hour the clock skips (daylight saving) has no start of its own
            back = datetime.fromtimestamp(local.timestamp(), UTC).astimezone(tz)
            starts.append(local.timestamp() if back.hour == hour else None)
            # the hour the clock shows twice lasts two hours
            following = (local.replace(tzinfo=None) + timedelta(hours=1)).replace(tzinfo=tz)
            spans.append(int(following.timestamp() - local.timestamp()))
        days.append({"date": date.isoformat(), "hours": [], "starts": starts, "spans": spans})
    for index, count in buckets.items():
        if count <= 0 or index < 0:
            continue
        moment = datetime.fromtimestamp(start + index * BUCKET + BUCKET / 2, UTC).astimezone(tz)
        row = (moment.date() - first).days
        if 0 <= row < DAYS:
            counts[row][moment.hour] += int(count)
    peak: Peak | None = None
    total = 0
    for day, counted in zip(days, counts, strict=True):
        for hour, rows in enumerate(counted):
            begin = day["starts"][hour]
            if begin is None or begin >= now or (begin + 3600 <= kept_from and not rows):
                # to come, skipped by the clock, or older than the recorder keeps
                # (rows the nightly purge has not reached yet still count)
                day["hours"].append(None)
                continue
            day["hours"].append(rows)
            total += rows
            if rows and (peak is None or rows > peak["rows"]):
                peak = {"date": day["date"], "hour": hour, "rows": rows, "start": begin}
    return {"days": days, "total": total, "peak": peak, "max": peak["rows"] if peak else 0}


def _counts(session: Session, dialect: str, aligned: float, end: float) -> dict[int, int]:
    quarter = database.QUARTER_BUCKET.get(dialect, database.QUARTER_BUCKET["sqlite"])
    rows = session.execute(
        text(
            f"SELECT {quarter} AS q, COUNT(*) FROM states s "  # noqa: S608 - constant expression
            "WHERE s.last_updated_ts >= :aligned AND s.last_updated_ts < :end GROUP BY q"
        ),
        {"aligned": aligned, "end": end},
    )
    return {int(q or 0): int(count or 0) for q, count in rows}


async def async_heatmap(hass: HomeAssistant) -> Heatmap:
    """New states per local hour over the last seven days."""
    instance = get_instance(hass)
    dialect = str(getattr(instance.dialect_name, "value", instance.dialect_name) or "sqlite")
    tz = dt_util.get_default_time_zone()
    now = time.time()
    start = _first_day(now, tz).timestamp()
    aligned = start - start % BUCKET
    buckets = await database.async_read(hass, lambda s: _counts(s, dialect, aligned, now))
    kept_from = now - instance.keep_days * 86400
    return {**grid(buckets, aligned, now, kept_from, tz), "keep_days": instance.keep_days}
