"""Bring one entity's history in InfluxDB in line with the recorder, value by value.

What the recorder has is turned into points by Home Assistant's own code and
looked up in InfluxDB: same name, same tags, same time, same value. What is not
there is written, and looked up once more. Only what was found then counts as
kept; the archive (influx_archive.py) deletes nothing else.

Nothing is remembered between two looks: each compares every value again.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from functools import partial
import math
from typing import Any

from homeassistant.const import STATE_UNAVAILABLE, STATE_UNKNOWN
from homeassistant.core import HomeAssistant, split_entity_id
from sqlalchemy import text
from sqlalchemy.orm import Session

from . import database
from .influx_client import InfluxClient, InfluxError, point, quoted, quoted_text, tag
from .influx_watch import Convert, made

# rows of the recorder compared together
ROWS = 5000
# a question over less than this is not halved any more
SHORTEST = 600
# what Home Assistant never sends
_NOTHING = (STATE_UNKNOWN, STATE_UNAVAILABLE, "")
# microseconds; an earlier setting of the precision may have cut the time off
_CUT = {"ns": 1, "us": 1, "ms": 10**3, "s": 10**6}

_ROWS = text(
    "SELECT s.state_id, s.last_updated_ts, s.state, a.shared_attrs "
    "FROM states s JOIN states_meta m ON m.metadata_id = s.metadata_id "
    "LEFT JOIN state_attributes a ON a.attributes_id = s.attributes_id "
    "WHERE m.entity_id = :entity AND s.last_updated_ts >= :at AND s.last_updated_ts < :end "
    "AND s.state IS NOT NULL ORDER BY s.last_updated_ts, s.state_id LIMIT :rows"
)

Row = tuple[int, float, str, str | None]


@dataclass
class Checked:
    """What a look at one entity found."""

    # values compared, and of those written now
    values: int = 0
    written: int = 0
    # still not there
    missing: int = 0
    # the time of the oldest of those
    oldest: float | None = None
    # "unavailable", "unknown" and what is no number: InfluxDB never gets them
    without: int = 0
    # not_sent: Home Assistant sends this entity no longer; refused: see missing
    problem: str | None = None


@dataclass
class _Page:
    """The points of some rows, by measurement and microsecond."""

    points: dict[tuple[str, int], list[dict[str, Any]]] = field(default_factory=dict)
    without: int = 0
    not_sent: bool = False


@dataclass(frozen=True)
class Way:
    """How the values get to InfluxDB."""

    client: InfluxClient
    convert: Convert
    precision: str
    # the tags the user gives each value
    own: Mapping[str, str]


def _read(session: Session, entity: str, at: float, end: float) -> list[Row]:
    """The next rows, never a part of a second: a question to InfluxDB asks for whole ones."""
    limit = ROWS
    while True:
        rows: list[Row] = [
            (int(i), float(ts), str(state), attributes)
            for i, ts, state, attributes in session.execute(
                _ROWS, {"entity": entity, "at": at, "end": end, "rows": limit}
            )
        ]
        if len(rows) < limit:
            return rows
        last = int(rows[-1][1])
        if whole := [row for row in rows if int(row[1]) < last]:
            return whole
        limit *= 2


def _page(rows: list[Row], entity: str, way: Way) -> _Page:
    page, cut = _Page(), _CUT.get(way.precision, 1)
    for _id, at, state, attributes in rows:
        if state in _NOTHING:
            page.without += 1
            continue
        one = made(entity, state, attributes, at, way.convert)
        if one is None:
            page.not_sent = True
            continue
        value = one["fields"].get("value")
        if one["fields"].get("state") is None and not (value is not None and math.isfinite(value)):
            page.without += 1
            continue
        when = int(one["time"].replace(microsecond=0).timestamp()) * 10**6 + one["time"].microsecond
        # what falls on the same time there is one point: the last one stands
        page.points.setdefault((str(one["measurement"]), when // cut * cut), []).append(one)
    return page


async def _async_series(
    client: InfluxClient, asked: str, start: int, end: int
) -> list[dict[str, Any]]:
    try:
        return await client.async_query(
            f"{asked} AND time >= {start}s AND time < {end}s GROUP BY *", epoch="ns"
        )
    except InfluxError as err:
        if err.key not in ("too_long", "partial") or end - start <= SHORTEST:
            raise
        middle = (start + end) // 2
        return [
            *await _async_series(client, asked, start, middle),
            *await _async_series(client, asked, middle, end),
        ]


Found = dict[tuple[str, int], list[tuple[Any, Any]]]


async def _async_there(way: Way, entity: str, names: list[str], start: int, end: int) -> Found:
    """What InfluxDB holds of the entity in these measurements."""
    domain, name = split_entity_id(entity)
    found: Found = {}
    for series in await _async_series(
        way.client,
        f'SELECT "value"::float, "state"::string FROM {", ".join(map(quoted, names))} '
        f"WHERE {tag('domain')} = {quoted_text(domain)} "
        f"AND {tag('entity_id')} = {quoted_text(name)}",
        start,
        end,
    ):
        tags = series.get("tags") or {}
        # with another value of the user's own tag it is a second Home Assistant's
        if any(tags.get(key) not in (None, "", value) for key, value in way.own.items()):
            continue
        for at, value, state in series["values"]:
            # one of the two client libraries is some nanoseconds off
            key = (str(series["name"]), round(int(at) / 1000))
            found.setdefault(key, []).append((value, state))
    return found


def _same(fields: Mapping[str, Any], value: Any, state: Any) -> bool:
    number, said = fields.get("value"), fields.get("state")
    # every version gives back the very number (tried on 1.13.2, 2.10.3 and 3 Core),
    # large ones as a whole number
    if number is None or not math.isfinite(number):
        same = True
    else:
        same = value is not None and float(value) == float(number)
    return same and (said is None or said == state)


def _gaps(page: _Page, there: Found) -> list[tuple[str, int]]:
    """The points that are not there as they should be."""
    left = []
    for (name, at), points in page.points.items():
        times = {at // cut * cut for cut in _CUT.values()}
        held = [pair for time in times for pair in there.get((name, time), ())]
        if not any(_same(one["fields"], *pair) for one in points for pair in held):
            left.append((name, at))
    return left


async def async_check(
    hass: HomeAssistant,
    way: Way,
    entity: str,
    end: float,
    stopped: Callable[[], bool] = lambda: False,
) -> Checked:
    """Compare everything up to ``end``, and write what is missing.

    InfluxError where InfluxDB cannot be asked: then nothing is known.
    """
    done, at = Checked(), 0.0
    run = hass.async_add_executor_job
    while rows := await database.async_read(hass, partial(_read, entity=entity, at=at, end=end)):
        if stopped():
            raise InfluxError("stopped")
        page = await run(_page, rows, entity, way)
        done.without += page.without
        if page.not_sent:
            done.problem, done.oldest = "not_sent", rows[0][1]
            return done
        if page.points:
            names = sorted({name for name, _at in page.points})
            start, until = int(rows[0][1]), int(rows[-1][1]) + 1
            there = await _async_there(way, entity, names, start, until)
            left = await run(_gaps, page, there)
            done.values += len(page.points)
            if left:
                lines = [
                    line
                    for key in left
                    for one in page.points[key]
                    if (line := point(one, way.precision, way.client.connection.api))
                ]
                try:
                    await way.client.async_write(lines, way.precision)
                except InfluxError as err:
                    if err.key != "answer" or not err.detail.startswith(("400", "422")):
                        raise
                    # a value it does not take; what is there now says which
                there = await _async_there(way, entity, names, start, until)
                still = await run(_gaps, page, there)
                done.written += len(left) - len(still)
                done.missing += len(still)
                if still and done.oldest is None:
                    done.oldest = min(at for _name, at in still) / 10**6
        # whole seconds were read: the next one begins behind them
        at = int(rows[-1][1]) + 1.0
    if done.missing:
        done.problem = "refused"
    return done
