"""When an entity writes: rows per hour of the day.

The database query counts rows per quarter hour since a start on a full
quarter hour, which works the same on every engine. This module folds those
quarters onto the 24 hours of the local day, with Home Assistant's time zone:
each quarter lies within one clock hour (also where the zone is half an hour
off UTC), and a daylight saving change lands each row on the hour the clock
showed.
"""

from __future__ import annotations

from datetime import UTC, datetime, tzinfo
from typing import TypedDict

# The busiest hour is only named when it stands out: at least twice the
# share an even spread would give (1/24), and with enough rows to mean it.
STANDS_OUT = 2 / 24
MIN_ROWS = 48
BUCKET = 900  # seconds per bucket of the query


class Hours(TypedDict):
    """Rows per local hour of the day."""

    hourly: list[int]
    # None: no hour stands out
    busiest_hour: int | None
    # its share of all rows, 0 to 1
    busiest_share: float | None
    # why no hour is named: too few rows to say, or spread over the day
    busiest_none: str | None


def hours_of_day(buckets: dict[int, int], start: float, tz: tzinfo) -> Hours:
    """Rows per local hour of the day and the busiest hour (pure function).

    ``buckets`` maps the quarter-hour index since ``start`` (0, 1, …) to a row
    count; ``start`` lies on a full quarter hour.
    """
    hourly = [0] * 24
    for index, count in buckets.items():
        if count <= 0 or index < 0:
            continue
        moment = datetime.fromtimestamp(start + index * BUCKET + BUCKET / 2, UTC).astimezone(tz)
        hourly[moment.hour] += int(count)
    total = sum(hourly)
    busiest = max(range(24), key=lambda h: hourly[h]) if total else None
    share = hourly[busiest] / total if busiest is not None else 0.0
    stands_out = total >= MIN_ROWS and share >= STANDS_OUT
    return {
        "hourly": hourly,
        "busiest_hour": busiest if stands_out else None,
        "busiest_share": round(share, 3) if stands_out else None,
        "busiest_none": None if stands_out else ("few_rows" if total < MIN_ROWS else "even"),
    }
