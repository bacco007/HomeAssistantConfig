"""The values Home Assistant sent to InfluxDB: count them, save them, delete them.

Home Assistant marks each of its values with the tags ``domain`` and
``entity_id``. Only values with both are ever looked at: the copy of the
long-term statistics has neither, nor has what other programs write into the
same database. Where the user's ``influxdb:`` lines give every value a tag of
its own, values with another one there are a second Home Assistant's and stay.

What is counted, saved and deleted is chosen by one condition, written once
(``condition``). Values someone condensed themselves often keep both tags. They
stay: only the series Home Assistant names its values after are touched, and
only in the retention policy it writes to. An entity of which something there
is not in the form Home Assistant writes, with ``value`` or ``state``, stays
whole in that measurement, and so does what carries a tag Home Assistant does
not give now.

A tag and a field can have the same name, and a field can be a number one week
and a text the next. So tags are always asked for with ``::tag`` and fields with
their type: without it InfluxQL takes the field, and one type only.
"""

from __future__ import annotations

from collections.abc import AsyncIterator, Callable, Collection, Iterable, Iterator, Mapping
from dataclasses import dataclass, field, replace
import gzip
import json
from pathlib import Path
import re
import time
from typing import IO, Any, Final

from homeassistant.components.sensor.const import DEVICE_CLASS_UNITS
from homeassistant.core import HomeAssistant

from . import undo
from .influx_client import (
    MEASUREMENT,
    InfluxClient,
    InfluxError,
    escaped,
    joined,
    quoted,
    quoted_text,
    tag,
)

# the format of the Undo file: one a version without InfluxDB refuses
FORMAT = 3
KIND: Final = "influx"
# read with one question, and written with one
PAGE = 10_000
_PLAIN = re.compile(r"[a-z0-9_]+")
# as measurement_attr names them: by entity, or by domain and kind
_BY_ENTITY = re.compile(r"[a-z0-9_]+\.[a-z0-9_]+|[a-z0-9_]+__[a-z0-9_]+")
# the names in the examples of Home Assistant's documentation
_COMMON = {"state", "units"}
_NO_POLICY = "retention policy not supported"
# asked for in one question
FIELDS = 40
# Home Assistant writes one of the two with every value
_VALUE, _STATE = '"value"::float', '"state"::string'
_TEXT = f"({_STATE} = '' OR {_STATE} != '')"
_HELD = f"({_VALUE} >= 0 OR {_VALUE} < 0 OR {_STATE} = '' OR {_STATE} != '')"


@dataclass(frozen=True)
class Span:
    """A time of some entities of one domain.

    ``names``: the part of the entity ids behind the dot. ``but``: all of the
    domain except these.
    """

    domain: str
    names: tuple[str, ...]
    end: float
    start: float | None = None
    but: bool = False


@dataclass(frozen=True)
class Series:
    """The values of one entity under one name, and how many are meant."""

    span: Span
    measurement: str
    tags: tuple[tuple[str, str], ...]
    entity_id: str
    points: int


@dataclass
class Places:
    """Where the values are."""

    # the retention policy Home Assistant writes to, and the others
    policy: str
    others: list[str]
    # domain -> measurements of Home Assistant
    names: dict[str, list[str]] = field(default_factory=dict)
    # measurement -> tags of others there
    marks: dict[str, tuple[str, ...]] = field(default_factory=dict)
    # measurement -> its fields and their types
    kinds: dict[str, dict[str, set[str]]] = field(default_factory=dict)
    # with its tags, but not named or marked as it does: they stay
    foreign: list[str] = field(default_factory=list)
    # "measurement: entity" that stays, because something else is among its points
    mixed: set[str] = field(default_factory=set)

    @property
    def domains(self) -> list[str]:
        """The domains there are values of."""
        return sorted(self.names)

    def tables(self, domain: str) -> list[tuple[tuple[str, ...], list[str]]]:
        """The measurements of a domain, by the tags of others in them."""
        found: dict[tuple[str, ...], list[str]] = {}
        for name in self.names.get(domain, []):
            found.setdefault(self.marks.get(name, ()), []).append(name)
        return list(found.items())


def naming(merged: Mapping[str, Any], units: Iterable[str]) -> Callable[[str, str], bool]:
    """Whether Home Assistant would give a measurement this name, for a domain.

    ``merged``: the ``influxdb:`` lines. ``units``: those in use here. A name
    from an earlier setting that is not recognised stays, which costs space only.
    """
    known = {str(u) for units_of in DEVICE_CLASS_UNITS.values() for u in units_of if u}
    known |= {*units, *_COMMON}
    parts = [merged]
    for key in ("component_config", "component_config_domain", "component_config_glob"):
        of = merged.get(key)
        parts += [p for p in of.values() if isinstance(p, dict)] if isinstance(of, dict) else []
    for part in parts:
        for key in ("override_measurement", "default_measurement"):
            if name := part.get(key):
                known.add(str(name))

    def named(name: str, domain: str) -> bool:
        own = _BY_ENTITY.fullmatch(name) and re.split(r"\.|__", name)[0] == domain
        return bool(own) or name == domain or name in known

    return named


def condition(span: Span, own: Mapping[str, str], marks: Iterable[str] = ()) -> str:
    """The values meant, in InfluxQL.

    ``own``: the tags the user gives each value. ``marks``: tags of others in the
    same measurement; what has one of them is not meant.
    """
    parts = [
        f"{tag('domain')} = {quoted_text(span.domain)}",
        f"{tag('entity_id')} != ''",
    ]
    names = [name for name in span.names if _PLAIN.fullmatch(name)]
    if len(names) != len(span.names):
        raise InfluxError("answer", "an entity id with other characters")
    if names:
        parts.append(f"{tag('entity_id')} {'!~' if span.but else '=~'} /^(?:{'|'.join(names)})$/")
    elif not span.but:
        raise InfluxError("answer", "no entity named")
    for key, value in sorted(own.items()):
        parts.append(f"({tag(key)} = {quoted_text(value)} OR {tag(key)} = '')")
    parts += [f"{tag(key)} = ''" for key in sorted(marks)]
    if span.start is not None:
        parts.append(f"time >= {int(span.start)}s")
    parts.append(f"time < {int(span.end)}s")
    return " AND ".join(parts)


async def async_places(
    client: InfluxClient, named: Callable[[str, str], bool], marks: Iterable[str] = ()
) -> Places:
    """The measurements that hold values of Home Assistant.

    ``named``: see ``naming``. ``marks``: the tags Home Assistant gives beside its two.
    """
    await client.async_same_place()
    policy, others = await client.async_policies()
    found = Places(policy, others)
    foreign = set()
    for series in await client.async_query(f"SHOW TAG VALUES WITH KEY = {quoted('domain')}"):
        for _key, domain in series["values"]:
            name = str(series["name"])
            if name == MEASUREMENT or not _PLAIN.fullmatch(str(domain)):
                continue
            if named(name, str(domain)):
                found.names.setdefault(str(domain), []).append(name)
            else:
                foreign.add(name)
    tables = sorted({name for names in found.names.values() for name in names})
    if tables:
        every = ", ".join(map(quoted, tables))
        known = {"domain", "entity_id", *marks}
        for series in await client.async_query(f"SHOW TAG KEYS FROM {every}"):
            if more := {str(row[0]) for row in series["values"]} - known:
                name = str(series["name"])
                found.marks[name] = tuple(sorted(more))
                foreign.add(f"{name} ({', '.join(sorted(more))})")
        # of all: naming many takes InfluxDB minutes
        meant = set(tables)
        for series in await client.async_query("SHOW FIELD KEYS"):
            if series["name"] not in meant:
                continue
            kinds = found.kinds.setdefault(str(series["name"]), {})
            for key, kind in series["values"]:
                kinds.setdefault(str(key), set()).add(str(kind))
    found.foreign = sorted(foreign)
    return found


def _other_fields(kinds: Mapping[str, set[str]]) -> list[str]:
    """The fields that could stand alone, each with its type.

    Home Assistant writes the text of an attribute under a name with ``_str``.
    """
    found = []
    for key, types in sorted(kinds.items()):
        for kind in sorted({"float" if k in ("integer", "unsigned") else k for k in types}):
            whole = (key, kind) in (("value", "float"), ("state", "string"))
            if not whole and not (kind == "string" and key.endswith("_str")):
                found.append(f"count({quoted(key)}::{kind})")
    return found


async def _async_strays(client: InfluxClient, name: str, fields: list[str], where: str) -> set[str]:
    """The entities (without domain) with points that have neither ``value`` nor ``state``."""
    found: set[str] = set()
    for at in range(0, len(fields), FIELDS):
        asked = f"SELECT {', '.join(fields[at : at + FIELDS])} FROM {quoted(name)} WHERE {where}"
        by = f"GROUP BY {tag('entity_id')}"
        counts: list[dict[str, list[Any]]] = [
            {
                str((series.get("tags") or {}).get("entity_id")): series["values"][0][1:]
                for series in await client.async_query(query)
            }
            for query in (f"{asked} {by}", f"{asked} AND {_HELD} {by}")
        ]
        found |= {e for e, row in counts[0].items() if row != counts[1].get(e)}
    return found


async def async_count(
    client: InfluxClient,
    places: Places,
    spans: list[Span],
    own: Mapping[str, str],
    apart: Collection[str] = (),
) -> list[Series]:
    """What the spans hold, series by series.

    ``apart``: see ``Places.mixed``, from when it was confirmed. A night looks at
    a few days only, and would not find the other points again.
    """
    found: list[Series] = []
    for span in spans:
        for marks, names in places.tables(span.domain):
            where = condition(span, own, marks)
            here: dict[str, list[Series]] = {}
            counted = await client.async_query(
                f"SELECT count({_VALUE}), count({_STATE}) FROM {', '.join(map(quoted, names))} "
                f"WHERE {where} GROUP BY *"
            )
            both = await _async_both(client, counted, where)
            for series in counted:
                tags = {k: str(v) for k, v in (series.get("tags") or {}).items() if v}
                values, texts = _two(series)
                points = values + texts - both.get(_key(series), 0)
                entity = tags.get("entity_id", "")
                if tags.get("domain") == span.domain and _PLAIN.fullmatch(entity) and points:
                    here.setdefault(str(series["name"]), []).append(
                        Series(
                            span=span,
                            measurement=str(series["name"]),
                            tags=tuple(sorted(tags.items())),
                            entity_id=f"{span.domain}.{entity}",
                            points=points,
                        )
                    )
            for name, held in here.items():
                strays: set[str] = set()
                if fields := _other_fields(places.kinds.get(name, {})):
                    strays = await _async_strays(client, name, fields, where)
                for one in held:
                    said = f"{name}: {one.entity_id}"
                    if said in apart or one.entity_id.partition(".")[2] in strays:
                        places.mixed.add(said)
                    else:
                        found.append(one)
    places.foreign = sorted({*places.foreign, *places.mixed})
    return found


def _two(series: Mapping[str, Any]) -> tuple[int, int]:
    """How many numbers and how many texts; the time comes first."""
    _at, values, texts = series["values"][0]
    return int(values or 0), int(texts or 0)


def _key(series: Mapping[str, Any]) -> tuple[str, frozenset[tuple[str, str]]]:
    tags = series.get("tags") or {}
    return str(series["name"]), frozenset((k, str(v)) for k, v in tags.items() if v)


async def _async_both(
    client: InfluxClient, counted: list[dict[str, Any]], where: str
) -> dict[tuple[str, frozenset[tuple[str, str]]], int]:
    """Series -> how many of its points have a number and a text.

    Home Assistant sends both for "on", a number alone for 5.3, a text alone for "low".
    """
    names = sorted({str(series["name"]) for series in counted if all(_two(series))})
    if not names:
        return {}
    return {
        _key(series): int(series["values"][0][1] or 0)
        for series in await client.async_query(
            f"SELECT count({_VALUE}) FROM {', '.join(map(quoted, names))} "
            f"WHERE {where} AND {_TEXT} GROUP BY *"
        )
    }


async def async_oldest(
    client: InfluxClient, places: Places, spans: list[Span], own: Mapping[str, str]
) -> dict[str, float]:
    """Entity -> the time of the oldest of its values in the spans."""
    found: dict[str, float] = {}
    for span in spans:
        for marks, names in places.tables(span.domain):
            for series in await client.async_query(
                f"SELECT {_VALUE}, {_STATE} FROM {', '.join(map(quoted, names))} "
                f"WHERE {condition(span, own, marks)} GROUP BY {tag('entity_id')} "
                "ORDER BY time ASC LIMIT 1"
            ):
                entity_id = f"{span.domain}.{(series.get('tags') or {}).get('entity_id')}"
                at = float(series["values"][0][0])
                found[entity_id] = min(at, found.get(entity_id, at))
    return found


async def async_total(client: InfluxClient) -> int:
    """How many values the whole database holds, the copied statistics too."""
    return sum(
        # a value is a number, a text or both; the time comes first
        max((int(n) for n in row[1:] if n), default=0)
        for series in await client.async_query(
            f"SELECT count({quoted('value')}), count({quoted('state')}), "
            f"count({quoted('mean')}) FROM /.*/"
        )
        for row in series["values"]
    )


def _tables(series: list[Series]) -> list[tuple[Span, str, int]]:
    """What was counted: of each measurement only the entities that were there, and how much."""
    found: dict[tuple[Span, str], list[Series]] = {}
    for one in series:
        found.setdefault((one.span, one.measurement), []).append(one)
    return [
        (
            replace(
                span, names=tuple(sorted({o.entity_id.partition(".")[2] for o in ones})), but=False
            ),
            name,
            sum(o.points for o in ones),
        )
        for (span, name), ones in found.items()
    ]


async def async_whole(
    client: InfluxClient, places: Places, series: list[Series], own: Mapping[str, str]
) -> bool:
    """Whether a DELETE has to do without the name of the retention policy.

    InfluxDB 1.8 and 1.11 take none, and delete in every policy (1.13 takes it). Where another
    one holds such values too, nothing may be deleted: InfluxError "policies".
    """
    if not places.others:
        # one policy: the name says the same, for a server that takes it
        return True
    try:
        # a measurement that is not there, and a time before all others
        await client.async_delete(
            f"DELETE FROM {quoted(places.policy)}.{quoted('storage_manager_none')} WHERE time < 1s"
        )
    except InfluxError as err:
        if _NO_POLICY not in err.detail:
            raise
    else:
        return False
    for policy in places.others:
        for span, name, _points in _tables(series):
            where = condition(span, own, places.marks.get(name, ()))
            if await client.async_query(
                f"SELECT * FROM {quoted(policy)}.{quoted(name)} WHERE {where} LIMIT 1"
            ):
                raise InfluxError("policies", f"{policy}: {name}")
    return True


async def async_delete(
    client: InfluxClient,
    places: Places,
    series: list[Series],
    own: Mapping[str, str],
    stopped: Callable[[], bool],
    gone: Callable[[int], None] = lambda _points: None,
) -> None:
    """Delete what was counted.

    ``stopped``: asked before each step. ``gone``: told 0 before the first
    deletion, and after each how many values it took.
    """
    whole = await async_whole(client, places, series, own)
    if series:
        gone(0)
    for span, name, points in _tables(series):
        if stopped():
            raise InfluxError("stopped")
        table = quoted(name) if whole else f"{quoted(places.policy)}.{quoted(name)}"
        where = condition(span, own, places.marks.get(name, ()))
        await client.async_delete(f"DELETE FROM {table} WHERE {where}")
        gone(points)


# ---- the Undo file -----------------------------------------------------


def _field(key: str, value: Any, kinds: set[str]) -> str:
    if isinstance(value, bool):
        return f"{escaped(key)}={'true' if value else 'false'}"
    if isinstance(value, str):
        said = value.replace("\\", "\\\\").replace('"', '\\"')
        return f'{escaped(key)}="{said}"'
    # a whole number looks the same in an answer whichever of the two it is
    if "float" in kinds or isinstance(value, float):
        return f"{escaped(key)}={float(value)!r}"
    return f"{escaped(key)}={value}{'u' if 'unsigned' in kinds else 'i'}"


def _columns(kinds: Mapping[str, set[str]]) -> dict[str, tuple[str, str]]:
    """Name of a column of its own -> field and type, where a field has several types.

    ``*`` gives one of them only.
    """
    found: dict[str, tuple[str, str]] = {}
    for key, types in sorted(kinds.items()):
        numbers = types & {"float", "integer", "unsigned"}
        plain = sorted(types - numbers)
        if numbers:
            plain.append("float" if "float" in numbers else min(numbers))
        if len(plain) > 1:
            for kind in plain:
                found[f"storage_manager_{len(found)}"] = (key, kind)
    return found


def _put(out: IO[bytes], lines: list[dict[str, Any]]) -> None:
    out.write(b"".join(json.dumps(line).encode() + b"\n" for line in lines))


def _open(path: Path) -> IO[bytes]:
    path.parent.mkdir(parents=True, exist_ok=True)
    return gzip.open(path, "wb", compresslevel=5)  # type: ignore[return-value]


async def async_save(
    hass: HomeAssistant,
    client: InfluxClient,
    path: Path,
    places: Places,
    series: list[Series],
    limit: int,
) -> dict[str, Any]:
    """Write every value of the series to an Undo file; UndoError when that fails."""
    tmp = path.with_name(path.name + ".tmp")
    run = hass.async_add_executor_job
    saved = 0
    try:
        out = await run(_open, tmp)
        try:
            head = {
                "kind": "header",
                "format": FORMAT,
                "created": time.time(),
                KIND: client.connection.target,
                "spec": {KIND: sorted({s.entity_id for s in series})},
            }
            await run(_put, out, [head])
            for one in series:
                kinds = places.kinds.get(one.measurement, {})
                async for lines in _async_lines(hass, client, one, kinds):
                    await run(_put, out, [{"t": KIND, "l": line} for line in lines])
                    saved += len(lines)
                    if (await run(tmp.stat)).st_size > limit:
                        raise undo.UndoError("too_large")
            await run(_put, out, [{"kind": "end", "rows": {KIND: saved}}])
        finally:
            await run(out.close)
        if (await run(tmp.stat)).st_size > limit:
            raise undo.UndoError("too_large")
        if await run(_checked, tmp) != saved or saved < sum(s.points for s in series):
            raise undo.UndoError("not_verified")
        await run(tmp.replace, path)
    except BaseException as err:
        await run(lambda: tmp.unlink(missing_ok=True))
        if isinstance(err, OSError):
            raise undo.UndoError("no_space", type(err).__name__) from err
        raise
    return {"bytes": (await run(path.stat)).st_size, "rows": {KIND: saved}}


def _lines(
    one: Series, columns: list[str], rows: list[list[Any]], kinds: dict[str, set[str]]
) -> list[str]:
    tags, lines, several = dict(one.tags), [], _columns(kinds)
    twice = {key for key, _kind in several.values()}
    for row in rows:
        fields = [
            _field(
                *(several[key][0], value) if key in several else (key, value), kinds.get(key, set())
            )
            for key, value in zip(columns[1:], row[1:], strict=True)
            if value is not None and key not in twice
        ]
        lines.append(joined(one.measurement, tags, fields, int(row[0])))
    return lines


async def _async_lines(
    hass: HomeAssistant, client: InfluxClient, one: Series, kinds: dict[str, set[str]]
) -> AsyncIterator[list[str]]:
    tags = dict(one.tags)
    same = " AND ".join(f"{tag(k)} = {quoted_text(v)}" for k, v in one.tags)
    more = "".join(
        f", {quoted(key)}::{kind} AS {quoted(name)}"
        for name, (key, kind) in _columns(kinds).items()
    )
    span = one.span
    after = "" if span.start is None else f"AND time >= {int(span.start)}s "
    while True:
        # by nanoseconds: the time decides whether a value written again is the same one
        found = await client.async_query(
            f"SELECT *{more} FROM {quoted(one.measurement)} WHERE {same} {after}"
            f"AND time < {int(span.end)}s GROUP BY * LIMIT {PAGE}",
            epoch="ns",
        )
        rows: list[list[Any]] = []
        columns: list[str] = []
        for series in found:
            # others can share all tags of this one and have one more
            if {k: str(v) for k, v in (series.get("tags") or {}).items() if v} == tags:
                rows, columns = series["values"], series["columns"]
        if rows:
            yield await hass.async_add_executor_job(_lines, one, columns, rows, kinds)
        if len(rows) < PAGE:
            return
        after = f"AND time > {int(rows[-1][0])} "


def _values(path: Path) -> Iterator[str]:
    """The lines of a file; UndoError when it is not whole."""
    head = ended = False
    count = 0
    for line in undo.read_lines(path):
        if line.get("kind") == "header":
            if line.get("format") != FORMAT:
                raise undo.UndoError("format", str(line.get("format")))
            head = True
        elif line.get("kind") == "end":
            ended = head and line.get("rows") == {KIND: count}
        else:
            count += 1
            yield str(line["l"])
    if not ended:
        raise undo.UndoError("incomplete")


def _checked(path: Path) -> int:
    return sum(1 for _line in _values(path))


def describe(path: Path) -> dict[str, Any]:
    """What a file would bring back (blocking)."""
    if not path.is_file():
        raise undo.UndoError("missing")
    count = _checked(path)
    head = undo.head(path)
    return {
        "created": float(head["created"]),
        "target": str(head[KIND]),
        "entities": [str(e) for e in head["spec"][KIND]],
        "points": count,
        "bytes": path.stat().st_size,
    }


def _next(values: Iterator[str]) -> list[str]:
    return [line for _i, line in zip(range(PAGE), values, strict=False)]


async def async_restore(hass: HomeAssistant, client: InfluxClient, path: Path) -> int:
    """Write the values of a file again; one that is there is replaced by itself."""
    values, sent = _values(path), 0
    while lines := await hass.async_add_executor_job(_next, values):
        await client.async_write(lines, "ns")
        sent += len(lines)
    return sent
