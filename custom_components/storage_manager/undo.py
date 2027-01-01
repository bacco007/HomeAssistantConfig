"""Targeted undo: the rows a cleanup deletes, saved before it deletes them.

A cleanup of orphaned history, statistics, dead entities or events can be
undone without restoring a whole Home Assistant backup. Before it deletes,
Storage Manager writes the affected rows to a gzip-compressed NDJSON file:

    {"kind": "header", ...}           format, recorder schema, what was saved
    {"t": "meta", ...}                lookup rows: entity ids, attributes,
    {"t": "attr", ...}                statistic metadata, event types and data,
    {"t": "smeta", ...}               each with its id at export time
    {"t": "state", ...}               data rows pointing to those ids
    {"kind": "end", "rows": {...}}    row counts; a file without it is refused

Restoring runs on the recorder thread. Lookup rows are matched to what the
database holds now (or inserted), data rows that exist already are skipped,
so restoring twice adds nothing.
"""

from __future__ import annotations

import base64
from collections.abc import Collection, Iterator
from dataclasses import dataclass, field
from datetime import datetime
import gzip
import json
import logging
from pathlib import Path
import re
import secrets
from stat import S_ISREG
import time
from typing import Any, NotRequired, TypedDict

from sqlalchemy import delete, func, insert, select
from sqlalchemy.orm import Session

from .const import CARRY_TS

_LOGGER = logging.getLogger(__name__)

# 2 (1.5): NULL values are left out of the rows, and the header lists the
# columns of every table at export. Files of format 1 still restore; a
# version that knows only 1 refuses format 2 instead of failing halfway.
FORMAT = 2
READABLE_FORMATS = frozenset({1, 2})
UNDO_DIR = ".storage/storage_manager/undo"
SUFFIX = ".ndjson.gz"
# beside a file while it is being restored: the statistics the restore created
STARTED_SUFFIX = ".started.json"
PAGE = 5000
CHUNK = 2000
COMMIT_EVERY = 20
MAX_ROWS = 5_000_000  # larger cleanups fall back to the full backup
KEEP_DAYS = 14
MAX_TOTAL_BYTES = 1024 * 1024 * 1024
# cleanup targets whose deletions a targeted undo can take back
UNDO_TARGETS = frozenset(
    {"orphans", "statistics", "unused_statistics", "events", "dead", "statistics_age"}
)

try:
    from homeassistant.components.recorder.db_schema import (
        SCHEMA_VERSION,
        EventData,
        Events,
        EventTypes,
        StateAttributes,
        States,
        StatesMeta,
        Statistics,
        StatisticsMeta,
        StatisticsShortTerm,
    )

    AVAILABLE = True
except ImportError:  # pragma: no cover - recorder internals changed
    AVAILABLE = False
    SCHEMA_VERSION = 0


class UndoError(Exception):
    """The file cannot be restored; ``reason`` is a translation key."""

    def __init__(self, reason: str, detail: str = "") -> None:
        super().__init__(f"{reason}: {detail}" if detail else reason)
        self.reason = reason
        self.detail = detail


class Rows(TypedDict, total=False):
    """Data rows per kind, as the panel shows them."""

    states: int
    # hours and short-term rows together
    statistics: int
    events: int
    # apart from the hours, where a move of statistics was taken back
    statistics_short_term: int
    # values, in a file of influx_points.py
    influx: int


class RescuedHours(TypedDict):
    """The hours a rescue adds to one statistic."""

    statistic_id: str
    metadata_id: int
    unit: str | None
    rows: int
    first: float
    last: float
    # the first hour there was
    before: float
    # what the sums of now are raised by
    shift: float
    # the total carried on before, and its reading (a list, read from a file)
    carry: NotRequired[tuple[float, float | None] | None]


class SpecNote(TypedDict, total=False):
    """What was deleted, as the header of the file says it."""

    entities: list[str]
    statistics: list[str]
    event_types: list[str]
    old_statistics: list[str]
    # hours a rescue added (Spec.rescued)
    rescued: list[RescuedHours]
    # entities whose values were deleted in InfluxDB
    influx: list[str]


class Header(TypedDict, total=False):
    """The first line of a file. A damaged one has nothing."""

    kind: str
    format: int
    # the recorder's schema version
    schema: int
    columns: dict[str, list[str]]
    created: float
    spec: SpecNote
    # in a file of influx_points.py: the InfluxDB the values came from
    influx: str


class Exported(TypedDict):
    """A file that was written and read back."""

    bytes: int
    rows: Rows
    schema: int


class Saved(TypedDict):
    """The file of a change, as the activity notes it."""

    id: str
    bytes: int
    rows: Rows


class Described(TypedDict):
    """What a file would bring back."""

    created: float
    schema: int
    schema_changed: bool
    schema_ok: bool
    # columns the current schema needs and the file does not have
    missing: list[str]
    spec: SpecNote
    rows: Rows
    bytes: int


class Restored(TypedDict):
    """What a restore brought back, and what was there already."""

    added: Rows
    skipped: Rows
    # statistics Home Assistant created anew since: their old rows stay in the file
    recreated: list[str]


class Revert(TypedDict, total=False):
    """The settings a change set, ``[old, new]`` each, as its entry notes them."""

    retention: dict[str, list[Any]]
    excluded: dict[str, list[Any]]
    group_rules: dict[str, list[Any]]
    event_retention: dict[str, list[Any]]
    # these waited for a notice until the change: [days, rule]
    held: dict[str, list[Any]]


@dataclass
class Spec:
    """What a cleanup is about to delete."""

    # entity_id -> delete rows older than this timestamp (None: all rows)
    states: dict[str, float | None] = field(default_factory=dict)
    statistics: list[str] = field(default_factory=list)
    event_types: list[str] = field(default_factory=list)
    # events up to this id (None: all): newer ones are not deleted either
    events_max_id: int | None = None
    # only events fired before this timestamp (retention per event type)
    events_before: float | None = None
    # statistic_id -> long-term rows older than this timestamp (metadata stays)
    old_statistics: dict[str, float] = field(default_factory=dict)
    # statistics the same sensor compiles again until a restart (switched off
    # by removing state_class): Undo adds the old rows to them, it does not
    # take them for a statistic someone else created anew
    compiled_again: list[str] = field(default_factory=list)
    # hours a rescue adds (rescue.py): nothing is deleted, so no rows are
    # saved; the header lists what each statistic was to get
    rescued: list[RescuedHours] = field(default_factory=list)

    def empty(self) -> bool:
        return not (self.states or self.statistics or self.event_types or self.old_statistics)

    def as_dict(self) -> SpecNote:
        note: SpecNote = {
            "entities": sorted(self.states),
            "statistics": sorted(self.statistics),
            "event_types": sorted(self.event_types),
            "old_statistics": sorted(self.old_statistics),
        }
        if self.rescued:
            note["rescued"] = self.rescued
        return note


# ----------------------------------------------------------------------
# values
# ----------------------------------------------------------------------


def _encode(value: Any) -> Any:
    if isinstance(value, bytes | bytearray | memoryview):
        return {"$b": base64.b64encode(bytes(value)).decode()}
    if isinstance(value, datetime):
        return {"$dt": value.isoformat()}
    return value


def _decode(value: Any) -> Any:
    if isinstance(value, dict):
        if "$b" in value:
            return base64.b64decode(value["$b"])
        if "$dt" in value:
            return datetime.fromisoformat(value["$dt"])
    return value


# values JSON takes as they are; everything else goes through _encode
_PLAIN = frozenset({str, int, float, bool})


def _row(mapping: Any, skip: tuple[str, ...]) -> dict[str, Any]:
    """A row for the file: NULL columns left out (they come back as NULL).

    Millions of rows pass through here, so the common values skip _encode.
    """
    return {
        k: v if type(v) in _PLAIN else _encode(v)
        for k, v in mapping.items()
        if v is not None and k not in skip
    }


def _columns(
    table: Any, row: dict[str, Any], known: set[str], skip: tuple[str, ...] = ()
) -> dict[str, Any]:
    """The columns the current schema has, decoded, the key aside.

    ``known``: the columns the file's schema had. One the row leaves out was
    NULL there (the export skips NULL values) and is NULL again, so that a
    batch insert has the same columns in every row. A column the file's
    schema did not have yet is left out, so its default applies.
    """
    out: dict[str, Any] = {}
    for column in table.__table__.c:
        name = column.name
        if column.primary_key or name in skip:
            continue
        if name in row:
            out[name] = _decode(row[name])
        elif name in known:
            out[name] = None
    return out


# ----------------------------------------------------------------------
# files
# ----------------------------------------------------------------------


def undo_dir(config_dir: str) -> Path:
    return Path(config_dir) / UNDO_DIR


UNDO_ID = re.compile(r"[0-9]+-[0-9a-f]+")


def path_for(config_dir: str, undo_id: str) -> Path:
    """The file of an undo id; refuses ids that would leave the folder."""
    if not undo_id or any(c not in "0123456789abcdef-" for c in undo_id):
        raise UndoError("unknown")
    return undo_dir(config_dir) / f"{undo_id}{SUFFIX}"


def _started_path(path: Path) -> Path:
    return path.with_name(path.name.removesuffix(SUFFIX) + STARTED_SUFFIX)


def _started(path: Path) -> set[int]:
    """Metadata ids an earlier restore of the file created and did not finish filling."""
    try:
        ids = json.loads(_started_path(path).read_text(encoding="utf-8"))
        return {int(i) for i in ids}
    except (OSError, ValueError, TypeError):
        return set()


def new_id() -> str:
    return f"{int(time.time())}-{secrets.token_hex(4)}"


def prune(
    config_dir: str,
    *,
    keep_days: int = KEEP_DAYS,
    max_bytes: int | None = None,
    keep: str | None = None,
    spare: Collection[str] = (),
) -> list[str]:
    """Delete files older than ``keep_days`` and the oldest beyond ``max_bytes`` (blocking).

    ``keep`` names the file just written: it stays, and counts first.
    ``spare``: files of changes already undone; they count last, so they go
    first when room is needed.
    """
    if max_bytes is None:  # the limit as it is now (read at the call)
        max_bytes = MAX_TOTAL_BYTES
    folder = undo_dir(config_dir)
    if not folder.is_dir():
        return []
    files: list[tuple[Path, float, int]] = []
    for path in folder.glob(f"*{SUFFIX}"):
        try:
            info = path.lstat()  # one call per file; a link is not a regular file
        except OSError:
            continue
        if S_ISREG(info.st_mode):
            files.append((path, info.st_mtime, info.st_size))
    spared = {f"{name}{SUFFIX}" for name in spare}
    files.sort(
        key=lambda item: (item[0].name != f"{keep}{SUFFIX}", item[0].name in spared, -item[1])
    )
    removed: list[str] = []
    limit = time.time() - keep_days * 86400
    total = 0
    for path, mtime, size in files:
        own = keep is not None and path.name == f"{keep}{SUFFIX}"
        if not own and (mtime < limit or total + size > max_bytes):
            path.unlink(missing_ok=True)
            _started_path(path).unlink(missing_ok=True)
            removed.append(path.name[: -len(SUFFIX)])
            continue
        total += size
    for tmp in folder.glob("*.tmp"):
        if tmp.stat().st_mtime < time.time() - 86400:
            tmp.unlink(missing_ok=True)
    return removed


def kept_bytes(
    config_dir: str,
    *,
    keep_days: int = KEEP_DAYS,
    without: str | None = None,
    spare: Collection[str] = (),
) -> int:
    """Bytes of the Undo files still inside their days, without ``without`` (blocking).

    ``spare`` (changes already undone) do not count: they may go for room.
    """
    folder = undo_dir(config_dir)
    if not folder.is_dir():
        return 0
    limit = time.time() - keep_days * 86400
    total = 0
    for path in folder.glob(f"*{SUFFIX}"):
        name = path.name[: -len(SUFFIX)]
        if name == without or name in spare:
            continue
        try:
            info = path.lstat()
        except OSError:
            continue
        if S_ISREG(info.st_mode) and info.st_mtime >= limit:
            total += info.st_size
    return total


def existing(config_dir: str) -> set[str]:
    """Undo ids that still have a file (blocking)."""
    folder = undo_dir(config_dir)
    if not folder.is_dir():
        return set()
    found = {p.name[: -len(SUFFIX)] for p in folder.glob(f"*{SUFFIX}")}
    # not a copy somebody put there
    return {i for i in found if UNDO_ID.fullmatch(i)}


# ----------------------------------------------------------------------
# export
# ----------------------------------------------------------------------


def _ids(session: Session, column: Any, key: Any, values: list[str]) -> dict[str, int]:
    found: dict[str, int] = {}
    for i in range(0, len(values), 500):
        for name, ident in session.execute(
            select(column, key).where(column.in_(values[i : i + 500]))
        ):
            found[str(name)] = int(ident)
    return found


# larger than any row id: "no bound" in a comparison
MAX_ID = 2**63 - 1


def _paged(session: Session, table: Any, pk: Any, where: Any) -> Iterator[dict[str, Any]]:
    last = -1
    while True:
        rows = (
            session.execute(select(table).where(where, pk > last).order_by(pk).limit(PAGE))
            .mappings()
            .all()
        )
        if not rows:
            return
        for row in rows:
            yield dict(row)
        last = int(rows[-1][pk.name])


def count(session: Session, spec: Spec) -> int:
    """Rows the export would write (data rows only), for the size limit."""
    total = 0
    st = States.__table__
    meta = _ids(session, StatesMeta.entity_id, StatesMeta.metadata_id, list(spec.states))
    for entity_id, metadata_id in meta.items():
        before = spec.states[entity_id]
        where = st.c.metadata_id == metadata_id
        if before is not None:
            where = where & (st.c.last_updated_ts < before)
        total += int(
            session.execute(select(func.count()).select_from(st).where(where)).scalar() or 0
        )
    smeta = _ids(session, StatisticsMeta.statistic_id, StatisticsMeta.id, spec.statistics)
    if smeta:
        for table in (Statistics, StatisticsShortTerm):
            t = table.__table__
            total += int(
                session.execute(
                    select(func.count())
                    .select_from(t)
                    .where(t.c.metadata_id.in_(list(smeta.values())))
                ).scalar()
                or 0
            )
    old = _ids(session, StatisticsMeta.statistic_id, StatisticsMeta.id, list(spec.old_statistics))
    stt = Statistics.__table__
    for statistic_id, meta_id in old.items():
        total += int(
            session.execute(
                select(func.count())
                .select_from(stt)
                .where(
                    stt.c.metadata_id == meta_id,
                    stt.c.start_ts < spec.old_statistics[statistic_id],
                )
            ).scalar()
            or 0
        )
    types = _ids(session, EventTypes.event_type, EventTypes.event_type_id, spec.event_types)
    if types:
        et = Events.__table__
        total += int(
            session.execute(
                select(func.count())
                .select_from(et)
                .where(
                    et.c.event_type_id.in_(list(types.values())),
                    et.c.event_id
                    <= (spec.events_max_id if spec.events_max_id is not None else MAX_ID),
                    et.c.time_fired_ts
                    < (spec.events_before if spec.events_before is not None else MAX_ID),
                )
            ).scalar()
            or 0
        )
    return total


def export(session: Session, path: Path, spec: Spec) -> Exported:
    """Write the rows ``spec`` covers to ``path`` and verify the file (blocking)."""
    if not AVAILABLE:  # pragma: no cover - recorder internals changed
        raise UndoError("unavailable")
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    rows: dict[str, int] = {}

    def put(out: Any, line: dict[str, Any]) -> None:
        out.write(json.dumps(line, separators=(",", ":")).encode() + b"\n")
        if "t" in line:
            rows[line["t"]] = rows.get(line["t"], 0) + 1

    with gzip.open(tmp, "wb", compresslevel=6) as out:
        put(
            out,
            {
                "kind": "header",
                "format": FORMAT,
                "schema": SCHEMA_VERSION,
                # what the rows had, NULL included (the rows leave NULL out)
                "columns": {
                    kind: sorted(c.name for c in table.__table__.c)
                    for kind, table in _tables().items()
                },
                "created": time.time(),
                "spec": spec.as_dict(),
            },
        )
        # states with their entity ids and attributes
        st = States.__table__
        meta = _ids(session, StatesMeta.entity_id, StatesMeta.metadata_id, list(spec.states))
        attr_ids: set[int] = set()
        for entity_id, metadata_id in sorted(meta.items()):
            put(out, {"t": "meta", "id": metadata_id, "entity_id": entity_id})
            before = spec.states[entity_id]
            where = st.c.metadata_id == metadata_id
            if before is not None:
                where = where & (st.c.last_updated_ts < before)
            for row in _paged(session, st, st.c.state_id, where):
                if row.get("attributes_id") is not None:
                    attr_ids.add(int(row["attributes_id"]))
                put(
                    out,
                    {
                        "t": "state",
                        "m": metadata_id,
                        "a": row.get("attributes_id"),
                        "r": _row(
                            row, ("state_id", "metadata_id", "attributes_id", "old_state_id")
                        ),
                    },
                )
        at = StateAttributes.__table__
        ordered = sorted(attr_ids)
        for i in range(0, len(ordered), 500):
            for attr in session.execute(
                select(at).where(at.c.attributes_id.in_(ordered[i : i + 500]))
            ).mappings():
                put(
                    out,
                    {"t": "attr", "id": attr["attributes_id"], "r": _row(attr, ("attributes_id",))},
                )
        # statistics with their metadata
        sm = StatisticsMeta.__table__
        for i in range(0, len(spec.statistics), 500):
            for smeta in session.execute(
                select(sm).where(sm.c.statistic_id.in_(spec.statistics[i : i + 500]))
            ).mappings():
                meta_id = int(smeta["id"])
                # "gone": the change deletes the statistic itself, with its metadata
                gone = smeta["statistic_id"] not in spec.compiled_again
                put(out, {"t": "smeta", "id": meta_id, "gone": gone, "r": _row(smeta, ("id",))})
                for kind, table in (("stat", Statistics), ("stst", StatisticsShortTerm)):
                    t = table.__table__
                    for stat in _paged(session, t, t.c.id, t.c.metadata_id == meta_id):
                        put(out, {"t": kind, "m": meta_id, "r": _row(stat, ("id", "metadata_id"))})
        # old long-term rows of statistics that stay
        exported = set(spec.statistics)
        old = sorted(set(spec.old_statistics) - exported)
        st_long = Statistics.__table__
        for i in range(0, len(old), 500):
            for smeta in session.execute(
                select(sm).where(sm.c.statistic_id.in_(old[i : i + 500]))
            ).mappings():
                meta_id = int(smeta["id"])
                before = spec.old_statistics[str(smeta["statistic_id"])]
                put(out, {"t": "smeta", "id": meta_id, "r": _row(smeta, ("id",))})
                where = (st_long.c.metadata_id == meta_id) & (st_long.c.start_ts < before)
                for stat in _paged(session, st_long, st_long.c.id, where):
                    # with its id: a rescue knows the hours it brought back by theirs
                    put(out, {"t": "stat", "m": meta_id, "r": _row(stat, ("metadata_id",))})
        # events with their types and data
        types = _ids(session, EventTypes.event_type, EventTypes.event_type_id, spec.event_types)
        ev = Events.__table__
        data_ids: set[int] = set()
        for event_type, type_id in sorted(types.items()):
            put(out, {"t": "etype", "id": type_id, "event_type": event_type})
            where = ev.c.event_type_id == type_id
            if spec.events_max_id is not None:
                where = where & (ev.c.event_id <= spec.events_max_id)
            if spec.events_before is not None:
                where = where & (ev.c.time_fired_ts < spec.events_before)
            for row in _paged(session, ev, ev.c.event_id, where):
                if row.get("data_id") is not None:
                    data_ids.add(int(row["data_id"]))
                put(
                    out,
                    {
                        "t": "event",
                        "ty": type_id,
                        "d": row.get("data_id"),
                        "r": _row(row, ("event_id", "event_type_id", "data_id")),
                    },
                )
        ed = EventData.__table__
        ordered = sorted(data_ids)
        for i in range(0, len(ordered), 500):
            for data in session.execute(
                select(ed).where(ed.c.data_id.in_(ordered[i : i + 500]))
            ).mappings():
                put(out, {"t": "edata", "id": data["data_id"], "r": _row(data, ("data_id",))})
        out.write(json.dumps({"kind": "end", "rows": rows}).encode() + b"\n")
    header, found, _columns = read_header(tmp)
    if found != rows:  # pragma: no cover - the file system lost data
        tmp.unlink(missing_ok=True)
        raise UndoError("not_verified")
    tmp.replace(path)
    return {"bytes": path.stat().st_size, "rows": _summary(rows), "schema": header["schema"]}


def _summary(rows: dict[str, int]) -> Rows:
    """Data rows per kind, as the panel shows them."""
    return {
        "states": rows.get("state", 0),
        "statistics": rows.get("stat", 0) + rows.get("stst", 0),
        "events": rows.get("event", 0),
    }


# ----------------------------------------------------------------------
# reading
# ----------------------------------------------------------------------


def read_lines(path: Path) -> Iterator[dict[str, Any]]:
    try:
        with gzip.open(path, "rb") as src:
            for raw in src:
                yield json.loads(raw)
    except (OSError, EOFError, ValueError) as err:
        raise UndoError("damaged", str(err)) from err


# columns a restore cannot do without, per line kind (besides the ones the
# current schema requires); ids are remapped and never taken from the file
KEY_COLUMNS: dict[str, tuple[str, ...]] = {
    "state": ("last_updated_ts",),
    "attr": ("hash", "shared_attrs"),
    "smeta": ("statistic_id",),
    "stat": ("start_ts",),
    "stst": ("start_ts",),
    "edata": ("hash", "shared_data"),
    "event": ("time_fired_ts",),
}
_MAPPED = frozenset({"metadata_id", "attributes_id", "event_type_id", "data_id", "old_state_id"})


def _tables() -> dict[str, Any]:
    return {
        "state": States,
        "attr": StateAttributes,
        "smeta": StatisticsMeta,
        "stat": Statistics,
        "stst": StatisticsShortTerm,
        "edata": EventData,
        "event": Events,
    }


def missing_columns(columns: dict[str, set[str]]) -> list[str]:
    """Columns the current schema needs that the file does not have, as table.column."""
    missing: list[str] = []
    for kind, names in sorted(columns.items()):
        table = _tables().get(kind)
        if table is None:
            continue
        need = set(KEY_COLUMNS.get(kind, ()))
        need |= {
            c.name
            for c in table.__table__.c
            if not c.nullable
            and not c.primary_key
            and c.default is None
            and c.server_default is None
            and c.name not in _MAPPED
        }
        missing += [f"{table.__tablename__}.{n}" for n in sorted(need - names)]
    return missing


def read_header(path: Path) -> tuple[Header, dict[str, int], dict[str, set[str]]]:
    """Header, verified row counts and the columns per kind of line.

    Raises when the file is incomplete (blocking).
    """
    if not path.is_file():
        raise UndoError("missing")
    begin: Any = None
    counted: dict[str, int] = {}
    columns: dict[str, set[str]] = {}
    end: dict[str, Any] | None = None
    for line in read_lines(path):
        if end is not None:
            raise UndoError("damaged", "data after the end")
        if line.get("kind") == "header":
            begin = line
        elif line.get("kind") == "end":
            end = line
        elif "t" in line:
            kind = line["t"]
            counted[kind] = counted.get(kind, 0) + 1
            if isinstance(line.get("r"), dict):
                columns.setdefault(kind, set()).update(line["r"])
    if begin is None or end is None or end.get("rows") != counted:
        raise UndoError("incomplete")
    header: Header = begin
    if header.get("format") not in READABLE_FORMATS:
        raise UndoError("format", str(header.get("format")))
    listed = header.get("columns")
    if isinstance(listed, dict):
        # format 2: the columns at export; the rows leave NULL values out
        columns = {kind: set(names) for kind, names in listed.items() if kind in counted}
    return header, counted, columns


def head(path: Path) -> Header:
    """Only the header, without reading the rows (blocking); empty when it cannot be read."""
    try:
        first: Any = next(read_lines(path), {})
        header: Header = first
        return header
    except UndoError:
        return {}


def describe(path: Path) -> Described:
    """What a restore would bring back (blocking).

    A file from an older recorder schema can still be restored as long as it
    has every column the current schema needs; columns that no longer exist
    are left out.
    """
    header, rows, columns = read_header(path)
    missing = missing_columns(columns)
    return {
        "created": header["created"],
        "schema": header["schema"],
        "schema_changed": header["schema"] != SCHEMA_VERSION,
        "schema_ok": not missing,
        "missing": missing,
        "spec": header["spec"],
        "rows": _summary(rows),
        "bytes": path.stat().st_size,
    }


# ----------------------------------------------------------------------
# restore
# ----------------------------------------------------------------------


def _lookup(session: Session, table: Any, pk: Any, match: dict[str, Any]) -> int | None:
    where = [getattr(table.__table__.c, k) == v for k, v in match.items()]
    found = session.execute(select(pk).where(*where).limit(1)).scalar()
    return int(found) if found is not None else None


def _is_empty(session: Session, metadata_id: int, unit: Any) -> bool:
    """Whether a statistic has this unit and no row at all."""
    if (
        session.execute(
            select(StatisticsMeta.unit_of_measurement).where(StatisticsMeta.id == metadata_id)
        ).scalar()
        != unit
    ):
        return False
    return all(
        session.execute(select(table.id).where(table.metadata_id == metadata_id).limit(1)).first()
        is None
        for table in (Statistics, StatisticsShortTerm)
    )


def _insert_one(session: Session, table: Any, values: dict[str, Any]) -> int:
    result: Any = session.execute(table.__table__.insert().values(**values))
    return int(result.inserted_primary_key[0])


def _existing(
    session: Session, column_key: Any, column_ts: Any, key: int, stamps: list[float]
) -> set[float]:
    found = session.execute(
        select(column_ts).where(
            column_key == key, column_ts >= min(stamps), column_ts <= max(stamps)
        )
    ).scalars()
    return {float(v) for v in found if v is not None}


class _Batch:
    """Data rows of one table, inserted in chunks, skipping existing ones."""

    def __init__(self, session: Session, table: Any, key: str, ts: str) -> None:
        self.session = session
        self.table = table
        self.key = key
        self.ts = ts
        self.pending: list[dict[str, Any]] = []
        self.added = 0
        self.skipped = 0
        self.chunks = 0
        # stamps this restore inserted: rows of the file that share a time are no duplicate
        self.ours: dict[int, set[float]] = {}

    def _split(
        self, rows: list[dict[str, Any]]
    ) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
        """Rows that get their old id again, and rows that get a new one.

        An old id is taken only while it is free and below the newest one: the
        database has counted past it and never gives it to another row.
        """
        ids = [int(r["id"]) for r in rows if r.get("id") is not None]
        if not ids:
            return [], rows
        column = self.table.__table__.c.id
        newest = self.session.execute(select(func.max(column))).scalar() or 0
        taken = {
            int(i)
            for at in range(0, len(ids), 500)
            for i in self.session.execute(
                select(column).where(column.in_(ids[at : at + 500]))
            ).scalars()
        }
        old, new = [], []
        for row in rows:
            row_id = row.get("id")
            if row_id is not None and int(row_id) < newest and int(row_id) not in taken:
                old.append(row)
            else:
                new.append({k: v for k, v in row.items() if k != "id"})
        return old, new

    def add(self, values: dict[str, Any]) -> None:
        self.pending.append(values)
        if len(self.pending) >= CHUNK:
            self.flush()

    def flush(self) -> None:
        if not self.pending:
            return
        cols = self.table.__table__.c
        by_key: dict[int, list[dict[str, Any]]] = {}
        for values in self.pending:
            by_key.setdefault(int(values[self.key]), []).append(values)
        fresh: list[dict[str, Any]] = []
        for key, rows in by_key.items():
            stamps = [float(r[self.ts]) for r in rows if r.get(self.ts) is not None]
            have = (
                _existing(self.session, cols[self.key], cols[self.ts], key, stamps)
                if stamps
                else set()
            )
            # only rows that were there before the restore count as already back
            ours = self.ours.setdefault(key, set())
            before = have - ours
            for r in rows:
                stamp = r.get(self.ts)
                if stamp is not None and float(stamp) in before:
                    self.skipped += 1
                    continue
                if stamp is not None:
                    ours.add(float(stamp))
                fresh.append(r)
        if fresh:
            old, new = self._split(fresh)
            for part in (old, new):
                if part:
                    self.session.execute(self.table.__table__.insert(), part)
            self.added += len(fresh)
        self.pending = []
        self.chunks += 1
        if self.chunks % COMMIT_EVERY == 0:
            self.session.commit()


def _carry_back(
    session: Session, metadata_id: int, oldest: float | None, carried: dict[str, Any] | None
) -> bool:
    """Put the total before the oldest hour that came back; whether the file's one was written.

    The total there now stands for hours that are back, so it goes, and the one
    the file holds comes for the hours deleted before them. Not when older hours
    are there: a run before this one was taken back first, and they need none.
    """
    older = select(Statistics.id).where(
        Statistics.metadata_id == metadata_id, Statistics.start_ts > CARRY_TS
    )
    if oldest is not None:
        older = older.where(Statistics.start_ts < oldest)
    if session.execute(older.limit(1)).first() is not None:
        return False
    here = (Statistics.metadata_id == metadata_id, Statistics.start_ts == CARRY_TS)
    now = session.execute(select(Statistics.sum).where(*here)).first()
    if carried is not None and now is not None and now[0] == carried.get("sum"):
        return False
    session.execute(delete(Statistics).where(*here))
    if carried is not None:
        session.execute(insert(Statistics), [{k: v for k, v in carried.items() if k != "id"}])
    return carried is not None


def follow(renames: list[list[Any]] | None, name: str, since: float = 0.0) -> str:
    """The id an entity (or its statistic) has now, after the renames since ``since``.

    ``renames`` holds [old, new, time] in the order they happened. Only a
    rename after the file was written moves its rows: an id that was given to
    another entity before that still means the entity the file saved.
    """
    for old, new, when in renames or []:
        if float(when) > since and old == name:
            name = str(new)
    return name


def restore(session: Session, path: Path, renames: list[list[Any]] | None = None) -> Restored:
    """Bring the rows of ``path`` back (blocking, on the recorder thread).

    ``renames`` (old id -> new id) puts the rows of an entity renamed since
    under its new id, where Home Assistant has moved its history too.
    """
    if not AVAILABLE:  # pragma: no cover - recorder internals changed
        raise UndoError("unavailable")
    header, _rows, columns = read_header(path)
    since = float(header.get("created") or 0)
    missing = missing_columns(columns)
    if missing:
        raise UndoError("schema", ", ".join(missing))

    meta: dict[int, int] = {}
    attrs: dict[int, int] = {}
    smeta: dict[int, int | None] = {}
    recreated: list[str] = []
    # statistics this restore created, now or in an attempt that was cut off
    started = _started(path)
    created: set[int] = set()
    etypes: dict[int, int] = {}
    edata: dict[int, int] = {}
    # pass 1: lookup rows
    for line in read_lines(path):
        kind = line.get("t")
        if kind == "meta":
            entity_id = follow(renames, line["entity_id"], since)
            meta[int(line["id"])] = _lookup(
                session, StatesMeta, StatesMeta.metadata_id, {"entity_id": entity_id}
            ) or _insert_one(session, StatesMeta, {"entity_id": entity_id})
        elif kind == "attr":
            values = _columns(StateAttributes, line["r"], columns.get("attr", set()))
            attrs[int(line["id"])] = _lookup(
                session,
                StateAttributes,
                StateAttributes.attributes_id,
                {"hash": values.get("hash"), "shared_attrs": values.get("shared_attrs")},
            ) or _insert_one(session, StateAttributes, values)
        elif kind == "smeta":
            values = _columns(StatisticsMeta, line["r"], columns.get("smeta", set()))
            if values.get("source") == "recorder":
                # Home Assistant renames an entity's statistic with the entity
                values["statistic_id"] = follow(renames, str(values["statistic_id"]), since)
            found = _lookup(
                session, StatisticsMeta, StatisticsMeta.id, {"statistic_id": values["statistic_id"]}
            )
            ours = found is not None and (
                found in started
                # left empty by an attempt before 2.1.0b2 noted them: no new sum to mix with
                or _is_empty(session, found, values.get("unit_of_measurement"))
            )
            if found is not None and ours:
                created.add(found)
                smeta[int(line["id"])] = found
            elif found is not None and line.get("gone"):
                # deleted with the change, so it exists again only because its
                # integration created it anew: the old rows would run ahead of a
                # new sum (or carry another unit); they stay in the file
                smeta[int(line["id"])] = None
                recreated.append(str(values["statistic_id"]))
            elif found is not None:
                smeta[int(line["id"])] = found
            else:
                new = _insert_one(session, StatisticsMeta, values)
                created.add(new)
                smeta[int(line["id"])] = new
        elif kind == "etype":
            event_type = line["event_type"]
            etypes[int(line["id"])] = _lookup(
                session, EventTypes, EventTypes.event_type_id, {"event_type": event_type}
            ) or _insert_one(session, EventTypes, {"event_type": event_type})
        elif kind == "edata":
            values = _columns(EventData, line["r"], columns.get("edata", set()))
            edata[int(line["id"])] = _lookup(
                session,
                EventData,
                EventData.data_id,
                {"hash": values.get("hash"), "shared_data": values.get("shared_data")},
            ) or _insert_one(session, EventData, values)
    if created - started:
        # before the commit: a second attempt has to know these are not
        # statistics their integration created anew. No note, no commit
        note = _started_path(path)
        tmp = note.with_name(note.name + ".tmp")
        tmp.write_text(json.dumps(sorted(created)), encoding="utf-8")
        tmp.replace(note)
    session.commit()

    # pass 2: data rows
    states = _Batch(session, States, "metadata_id", "last_updated_ts")
    stats = _Batch(session, Statistics, "metadata_id", "start_ts")
    short = _Batch(session, StatisticsShortTerm, "metadata_id", "start_ts")
    events = _Batch(session, Events, "event_type_id", "time_fired_ts")
    skipped_recreated = 0
    # per statistic: the oldest hour in the file, and the total carried on it holds
    oldest: dict[int, float] = {}
    carried: dict[int, dict[str, Any]] = {}
    for line in read_lines(path):
        kind = line.get("t")
        if kind == "state":
            values = _columns(
                States, line["r"], columns.get("state", set()), ("state_id", "old_state_id")
            )
            values["metadata_id"] = meta[int(line["m"])]
            values["attributes_id"] = (
                attrs.get(int(line["a"])) if line.get("a") is not None else None
            )
            states.add(values)
        elif kind in ("stat", "stst"):
            table = Statistics if kind == "stat" else StatisticsShortTerm
            values = _columns(table, line["r"], columns.get(kind, set()), ("id",))
            metadata_id = smeta[int(line["m"])]
            if metadata_id is None:
                skipped_recreated += 1
                continue
            values["metadata_id"] = metadata_id
            if line["r"].get("id") is not None:
                values["id"] = line["r"]["id"]
            if kind == "stat":
                start = float(values.get("start_ts") or 0)
                if start == CARRY_TS:
                    carried[metadata_id] = values
                    continue
                oldest[metadata_id] = min(start, oldest.get(metadata_id, start))
            (stats if kind == "stat" else short).add(values)
        elif kind == "event":
            values = _columns(Events, line["r"], columns.get("event", set()), ("event_id",))
            values["event_type_id"] = etypes[int(line["ty"])]
            values["data_id"] = edata.get(int(line["d"])) if line.get("d") is not None else None
            events.add(values)
    for batch in (states, stats, short, events):
        batch.flush()
    for metadata_id in {*oldest, *carried}:
        done = _carry_back(session, metadata_id, oldest.get(metadata_id), carried.get(metadata_id))
        if metadata_id in carried:
            stats.added += done
            stats.skipped += not done
    session.commit()
    try:
        # complete: the database may give these ids to other statistics later
        _started_path(path).unlink(missing_ok=True)
    except OSError:
        _LOGGER.warning("Could not remove %s", _started_path(path), exc_info=True)
    return {
        "added": {
            "states": states.added,
            "statistics": stats.added + short.added,
            "events": events.added,
        },
        "skipped": {
            "states": states.skipped,
            "statistics": stats.skipped + short.skipped + skipped_recreated,
            "events": events.skipped,
        },
        "recreated": sorted(set(recreated)),
    }


def reset_caches(instance: Any) -> None:
    """Drop the recorder's id caches: rows came back under new ids."""
    for name in (
        "states_meta_manager",
        "state_attributes_manager",
        "statistics_meta_manager",
        "event_type_manager",
        "event_data_manager",
    ):
        manager = getattr(instance, name, None)
        reset = getattr(manager, "reset", None)
        if callable(reset):
            reset()
