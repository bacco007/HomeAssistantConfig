"""Recorder database analysis (bytes, not just rows) and maintenance.

All queries run in the recorder's own database executor through a
read-only session, so they work for SQLite, MariaDB/MySQL and PostgreSQL.
"""

from __future__ import annotations

import asyncio
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import UTC, datetime
import json
import logging
import os
from pathlib import Path
import threading
import time
from typing import Any, NotRequired, TypedDict

from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.hassio import is_hassio
from homeassistant.helpers.recorder import get_instance, session_scope
from homeassistant.util import dt as dt_util
from sqlalchemy import DateTime, bindparam, column, inspect, make_url, or_, select, text
from sqlalchemy import table as sql_table
from sqlalchemy.orm import Session
from sqlalchemy.sql import Select

from . import activity
from .analysis_types import Analysis, EntityInfo, EventInfo, StatisticInfo
from .const import CARRY_TS
from .recorder_tasks import async_run_on_recorder

_LOGGER = logging.getLogger(__name__)

# Fallback row sizes when the engine cannot report table sizes
DEFAULT_STATE_ROW = 110
DEFAULT_STAT_ROW = 90
DEFAULT_ATTR_FACTOR = 1.25

TOP_EVENTS = 15

Q_STATES_CHUNK = text(
    """
    SELECT s.metadata_id,
           COUNT(*) AS cnt,
           SUM(CASE WHEN s.last_updated_ts >= :since THEN 1 ELSE 0 END) AS cnt24,
           COALESCE(SUM(LENGTH(s.state)), 0) AS state_len,
           MIN(s.last_updated_ts) AS oldest,
           MAX(s.last_updated_ts) AS newest,
           SUM(CASE WHEN s.last_changed_ts IS NOT NULL THEN 1 ELSE 0 END) AS attr_only,
           SUM(CASE WHEN s.last_updated_ts < :cutoff THEN 1 ELSE 0 END) AS obsolete
    FROM states s
    WHERE s.state_id >= :lo AND s.state_id < :hi
    GROUP BY s.metadata_id
    """
)

# every state row that points at an attribute row of this id range; an
# attribute row shared by several entities is split between them
Q_ATTRS_CHUNK = text(
    """
    SELECT d.metadata_id, d.attributes_id, LENGTH(sa.shared_attrs)
    FROM (SELECT DISTINCT metadata_id, attributes_id FROM states
          WHERE attributes_id >= :lo AND attributes_id < :hi) d
    JOIN state_attributes sa ON sa.attributes_id = d.attributes_id
    """
)

# attribute rows no state points at any more: no purge of Home Assistant looks
# at them again (see unused_attributes.py)
Q_LOOSE_ATTRS_CHUNK = text(
    """
    SELECT COUNT(*), COALESCE(SUM(LENGTH(sa.shared_attrs)), 0)
    FROM state_attributes sa
    WHERE sa.attributes_id >= :lo AND sa.attributes_id < :hi
      AND NOT EXISTS (SELECT 1 FROM states s WHERE s.attributes_id = sa.attributes_id)
    """
)

Q_STATS_CHUNK = (
    "SELECT metadata_id, COUNT(*), MAX(start_ts) FROM {table} "  # noqa: S608 - constant table
    "WHERE id >= :lo AND id < :hi GROUP BY metadata_id"
)

# Statistics (long-term, by metadata_id) with hours the sensor cannot have
# compiled itself, read from when each row was written (created_ts):
# - Home Assistant writes one hour of a statistic at a time, also when it
#   catches up after days off: each has a time of its own. An import writes
#   all its hours with one and the same time (Home Assistant 2025.1 and newer).
# - Older versions gave each imported row its own time. Then only the delay
#   tells: catching up goes back as far as the history is kept, never further.
# - Home Assistant always writes the time; a row without one is not from it.
Q_IMPORTED = (
    "SELECT DISTINCT metadata_id FROM ("
    "SELECT metadata_id FROM statistics WHERE {where} "
    "AND (created_ts IS NULL OR created_ts - start_ts > :late) "
    "GROUP BY metadata_id, created_ts "
    "HAVING COUNT(*) > 1 OR created_ts IS NULL OR MAX(created_ts - start_ts) > :too_late"
    ") found"
)
# an hour is written about an hour after its start
IMPORT_LATE = 2 * 3600
# the history may have been kept longer once than it is now
CATCH_UP_DAYS = 31

Q_EVENTS_CHUNK = text(
    """
    SELECT event_type_id, COUNT(*),
           SUM(CASE WHEN time_fired_ts < :cutoff THEN 1 ELSE 0 END),
           MIN(time_fired_ts)
    FROM events
    WHERE event_id >= :lo AND event_id < :hi
    GROUP BY event_type_id
    """
)

RANGES = {
    "states": "SELECT MIN(state_id), MAX(state_id) FROM states",
    "state_attributes": "SELECT MIN(attributes_id), MAX(attributes_id) FROM state_attributes",
    "statistics": "SELECT MIN(id), MAX(id) FROM statistics",
    "statistics_short_term": "SELECT MIN(id), MAX(id) FROM statistics_short_term",
    "events": "SELECT MIN(event_id), MAX(event_id) FROM events",
}

# phase -> (start, end) of the overall progress
PHASES = {
    "states": (0.0, 0.5),
    "state_attributes": (0.5, 0.8),
    "statistics": (0.8, 0.86),
    "statistics_short_term": (0.86, 0.9),
    "events": (0.9, 1.0),
}

Q_TABLE_SIZES = {
    # one row per table or index (aggregate); sqlite_master maps indexes to tables
    "sqlite": text(
        "SELECT COALESCE(m.tbl_name, d.name), SUM(d.pgsize) FROM dbstat d "
        "LEFT JOIN sqlite_master m ON d.name = m.name "
        "WHERE d.aggregate = TRUE GROUP BY COALESCE(m.tbl_name, d.name)"
    ),
    "mysql": text(
        "SELECT table_name, data_length + index_length FROM information_schema.tables "
        "WHERE table_schema = DATABASE()"
    ),
    "postgresql": text(
        "SELECT relname, pg_total_relation_size(relid) FROM pg_catalog.pg_statio_user_tables"
    ),
}
# SQLite before 3.31 has no aggregate column
Q_TABLE_SIZES_SQLITE_LEGACY = text(
    "SELECT COALESCE(m.tbl_name, d.name), SUM(d.pgsize) FROM dbstat d "
    "LEFT JOIN sqlite_master m ON d.name = m.name GROUP BY COALESCE(m.tbl_name, d.name)"
)
# seconds between chunks so the recorder's executor is not monopolised
CHUNK_PAUSE = 0.05
# dbstat reads every page, so its result is reused for a day
TABLE_SIZES_MAX_AGE = 86400
# MariaDB/MySQL take sizes from InnoDB statistics, which are estimates
ESTIMATED_SIZES = frozenset({"mysql"})


class AnalysisCancelled(HomeAssistantError):
    """The user stopped the analysis."""


@dataclass(kw_only=True)
class AnalysisControl:
    """Stop flag, progress callback and pacing of a chunked analysis."""

    stop: threading.Event = field(default_factory=threading.Event)
    progress: Callable[[str, float], None] | None = None
    target_seconds: float = 2.0
    initial_step: int = 50_000
    min_step: int = 1_000
    max_step: int = 5_000_000
    pause: float = field(default_factory=lambda: CHUNK_PAUSE)


def _dialect(hass: HomeAssistant) -> str:
    instance = get_instance(hass)
    dialect = instance.dialect_name
    if dialect is None:
        return "sqlite"
    return str(getattr(dialect, "value", dialect))


class Engine(TypedDict):
    """The database product."""

    name: str
    version: str | None


def engine(hass: HomeAssistant) -> Engine:
    """The database product and version: MariaDB and MySQL share a dialect.

    MariaDB counts its versions from 10 on, MySQL is at 8 or 9.
    """
    info = getattr(get_instance(hass), "database_engine", None)
    dialect = _dialect(hass)
    version = getattr(info, "version", None)
    name = {"sqlite": "SQLite", "postgresql": "PostgreSQL"}.get(dialect, dialect)
    if dialect == "mysql":
        try:
            name = "MariaDB" if int(str(getattr(version, "major", None))) >= 10 else "MySQL"
        except (TypeError, ValueError):
            # no version, or one that is not a number: either of the two
            name = "MariaDB/MySQL"
    return {"name": name, "version": str(version) if version is not None else None}


# the tables and columns Storage Manager's own SQL reads and deletes; a new
# recorder schema without one of them switches those functions off
SCHEMA_NEEDS: dict[str, tuple[str, ...]] = {
    "states": (
        "state_id",
        "metadata_id",
        "attributes_id",
        "state",
        "last_updated_ts",
        "last_changed_ts",
    ),
    "states_meta": ("metadata_id", "entity_id"),
    "state_attributes": ("attributes_id", "shared_attrs"),
    "statistics": (
        "id",
        "metadata_id",
        "start_ts",
        "created_ts",
        "last_reset_ts",
        "mean",
        "mean_weight",
        "min",
        "max",
        "sum",
        "state",
    ),
    "statistics_short_term": ("id", "metadata_id", "start_ts"),
    "statistics_meta": (
        "id",
        "statistic_id",
        "source",
        "unit_of_measurement",
        "has_sum",
        "mean_type",
        "name",
    ),
    "events": ("event_id", "event_type_id", "data_id", "time_fired_ts"),
    "event_types": ("event_type_id", "event_type"),
    "event_data": ("data_id", "shared_data"),
    "recorder_runs": ("start", "end", "closed_incorrect"),
}


class Schema(TypedDict):
    """Whether the recorder's tables have what Storage Manager's own SQL needs."""

    ok: bool
    # tables, or "table.column"
    missing: list[str]
    version: int | None
    checked_at: NotRequired[float]
    # the check itself failed
    error: NotRequired[str]


def check_schema(session: Session) -> Schema:
    """Whether the tables and columns Storage Manager uses are there (blocking)."""
    inspector = inspect(session.connection())
    tables = set(inspector.get_table_names())
    missing: list[str] = []
    for table, columns in SCHEMA_NEEDS.items():
        if table not in tables:
            missing.append(table)
            continue
        have = {str(c["name"]) for c in inspector.get_columns(table)}
        missing += [f"{table}.{c}" for c in columns if c not in have]
    version = None
    if "schema_changes" in tables:
        version = session.execute(text("SELECT MAX(schema_version) FROM schema_changes")).scalar()
    return {
        "ok": not missing,
        "missing": missing,
        "version": int(version) if version is not None else None,
        "checked_at": time.time(),
    }


async def async_check_schema(hass: HomeAssistant) -> Schema:
    """The schema check in the recorder's executor, once the recorder is ready."""
    await get_instance(hass).async_db_ready
    result: Schema = await async_read(hass, check_schema)
    return result


LOCAL_HOSTS = frozenset({"", "localhost", "127.0.0.1", "::1"})


def _db_host(hass: HomeAssistant) -> str:
    try:
        return str(make_url(str(get_instance(hass).db_url or "")).host or "")
    except Exception as err:  # noqa: BLE001 - an odd URL: treat it as local
        _LOGGER.debug("Database URL not understood, treated as local: %s", type(err).__name__)
        return ""


def database_addon(hass: HomeAssistant) -> str | None:
    """The add-on that runs the database on this machine (MariaDB add-on), if any.

    Add-ons answer under a host name of one label (``core-mariadb``); their
    data lies on this disk, and only a backup that includes them holds the
    database.
    """
    if _dialect(hass) == "sqlite" or not is_hassio(hass):
        return None
    host = _db_host(hass)
    if host in LOCAL_HOSTS or "." in host or ":" in host:
        return None
    return host.replace("-", "_")


def in_backup(hass: HomeAssistant) -> bool:
    """Whether a backup of Home Assistant holds the recorder's data.

    Home Assistant's backup holds an SQLite file inside the configuration
    folder, and the MariaDB add-on when the backup includes it. A database
    server elsewhere (also one in another container on this machine) and an
    SQLite file outside the configuration folder are in no backup.
    """
    if _dialect(hass) == "sqlite":
        path = sqlite_path(hass)
        if path is None:
            return True
        config = Path(os.path.abspath(hass.config.config_dir))
        return Path(os.path.abspath(path)).is_relative_to(config)
    return database_addon(hass) is not None


def _same_device(path: Path, config_dir: str) -> bool:
    try:
        return os.stat(path).st_dev == os.stat(config_dir).st_dev
    except OSError:
        return True  # not found yet: nothing to tell, the space check stays


async def async_frees_here(hass: HomeAssistant) -> bool:
    """Whether deleting rows frees room on the disk of the configuration folder.

    Not for a database on another machine, nor for an SQLite file on another
    disk of this one: the emergency path deletes without a backup only to
    make room here.
    """
    if on_server(hass):
        return False
    path = sqlite_path(hass)
    if path is None:
        return True
    return bool(await hass.async_add_executor_job(_same_device, path, hass.config.config_dir))


def on_server(hass: HomeAssistant) -> bool:
    """A database on another machine: deletions need room there, not on this disk.

    A local socket, localhost or an add-on of this machine count as this disk
    (when unsure, this disk: its space is then checked, which only stops early).
    """
    if _dialect(hass) == "sqlite":
        return False
    return _db_host(hass) not in LOCAL_HOSTS and database_addon(hass) is None


def purges_nightly(hass: HomeAssistant) -> bool:
    """Whether the recorder deletes history beyond its retention every night."""
    return bool(getattr(get_instance(hass), "auto_purge", True))


def sqlite_path(hass: HomeAssistant) -> Path | None:
    """Resolve the SQLite file of the recorder, None for other engines."""
    url = str(get_instance(hass).db_url or "")
    if not url.startswith("sqlite"):
        return None
    _, _, raw = url.partition("://")
    raw = raw.split("?", 1)[0]
    if not raw.strip("/"):
        return None
    if raw.startswith("//"):
        return Path(raw[1:])
    return Path(hass.config.path(raw.lstrip("/")))


def sqlite_file_size(path: Path | None) -> int | None:
    """Size of the SQLite file incl. WAL and SHM sidecars (blocking)."""
    if path is None:
        return None
    total = 0
    for suffix in ("", "-wal", "-shm"):
        candidate = path.with_name(path.name + suffix)
        try:
            total += candidate.stat().st_size
        except OSError:
            continue
    return total


def _table_sizes(session: Session, dialect: str, errors: list[str] | None = None) -> dict[str, int]:
    queries = [Q_TABLE_SIZES.get(dialect)]
    if dialect == "sqlite":
        queries.append(Q_TABLE_SIZES_SQLITE_LEGACY)
    for query in queries:
        if query is None:
            continue
        sizes: dict[str, int] = {}
        try:
            for name, size in session.execute(query):
                sizes[str(name).lower()] = sizes.get(str(name).lower(), 0) + int(size or 0)
        except Exception as err:  # noqa: BLE001 - dbstat may be compiled out
            _LOGGER.debug("Table sizes not available on %s: %s", dialect, err)
            if errors is not None:
                errors.append(str(err).splitlines()[0][:200])
            session.rollback()
            continue
        return sizes
    return {}


def _range(hass: HomeAssistant, table: str) -> tuple[int, int] | None:
    with session_scope(hass=hass, read_only=True) as session:
        low, high = session.execute(text(RANGES[table])).one()
    if low is None or high is None:
        return None
    return int(low), int(high)


def _chunks(
    hass: HomeAssistant,
    control: AnalysisControl,
    table: str,
    run: Callable[[Session, int, int], None],
) -> None:
    """Call ``run`` for id ranges of ``table``, each in its own short session.

    Short read transactions keep SQLite free to checkpoint its WAL while a
    large database is analysed. The step adapts to about two seconds.
    """
    start, end = PHASES[table]
    bounds = _range(hass, table)
    if bounds is None:
        _report(control, table, end)
        return
    low, high = bounds
    step = control.initial_step
    current = low
    while current <= high:
        if control.stop.is_set():
            raise AnalysisCancelled("Analysis stopped")
        began = time.monotonic()
        with session_scope(hass=hass, read_only=True) as session:
            try:
                run(session, current, current + step)
            except Exception:
                # Home Assistant stops and closed the database under this chunk:
                # no fault, and the session would log it as one
                if not control.stop.is_set():
                    raise
        if control.stop.is_set():
            raise AnalysisCancelled("Analysis stopped")
        took = max(time.monotonic() - began, 0.001)
        current += step
        done = min((current - low) / (high - low + 1), 1.0)
        _report(control, table, start + (end - start) * done)
        factor = min(max(control.target_seconds / took, 0.5), 2.0)
        step = int(min(max(step * factor, control.min_step), control.max_step))
        if control.pause:
            time.sleep(control.pause)


def _import_delays(keep_days: int) -> dict[str, float]:
    """The delays Q_IMPORTED compares with, in seconds."""
    return {
        "late": IMPORT_LATE,
        "too_late": (max(keep_days, CATCH_UP_DAYS) + 1) * 86400,
    }


def _report(control: AnalysisControl, phase: str, share: float) -> None:
    if control.progress is not None:
        control.progress(phase, round(share, 3))


def _blank() -> EntityInfo:
    return {
        "rows": 0,
        "rows_24h": 0,
        "state_len": 0,
        "attr_len": 0,
        "attr_only": 0,
        "oldest": None,
        "newest": None,
        "stat_rows": 0,
    }


class _CachedSizes(TypedDict):
    """The table sizes of the analysis before, and when they were measured."""

    sizes: dict[str, int]
    at: float


def _analyze(
    hass: HomeAssistant,
    dialect: str,
    keep_days: int = 10,
    control: AnalysisControl | None = None,
    cached_sizes: _CachedSizes | None = None,
) -> Analysis:
    """Run the analysis in chunks (blocking, recorder executor)."""
    control = control or AnalysisControl()
    started = time.monotonic()
    now = time.time()
    since = now - 86400
    cutoff = now - keep_days * 86400

    by_meta: dict[int, EntityInfo] = {}
    obsolete = {"states": 0, "events": 0}
    oldest_row: float | None = None

    def look_at(oldest: float | None) -> None:
        nonlocal oldest_row
        if oldest is not None and (oldest_row is None or oldest < oldest_row):
            oldest_row = float(oldest)

    def states_chunk(session: Session, low: int, high: int) -> None:
        params = {"since": since, "cutoff": cutoff, "lo": low, "hi": high}
        for meta, cnt, cnt24, state_len, oldest, newest, attr_only, old in session.execute(
            Q_STATES_CHUNK, params
        ):
            obsolete["states"] += int(old or 0)
            look_at(oldest)
            if meta is None:
                continue
            info = by_meta.setdefault(int(meta), _blank())
            info["rows"] += int(cnt or 0)
            info["rows_24h"] += int(cnt24 or 0)
            info["state_len"] += int(state_len or 0)
            info["attr_only"] += int(attr_only or 0)
            if oldest is not None and (info["oldest"] is None or oldest < info["oldest"]):
                info["oldest"] = float(oldest)
            if newest is not None and (info["newest"] is None or newest > info["newest"]):
                info["newest"] = float(newest)

    attr_totals = {"shared_rows": 0, "loose_rows": 0, "loose_len": 0}

    def attrs_chunk(session: Session, low: int, high: int) -> None:
        params = {"lo": low, "hi": high}
        owners: dict[int, list[int]] = {}
        lengths: dict[int, int] = {}
        for meta, attributes_id, length in session.execute(Q_ATTRS_CHUNK, params):
            if meta is None:
                continue
            owners.setdefault(int(attributes_id), []).append(int(meta))
            lengths[int(attributes_id)] = int(length or 0)
        for attributes_id, metas in owners.items():
            if len(metas) > 1:
                attr_totals["shared_rows"] += 1
            share = lengths[attributes_id] / len(metas)
            for meta in metas:
                by_meta.setdefault(meta, _blank())["attr_len"] += share
        loose_rows, loose_len = session.execute(Q_LOOSE_ATTRS_CHUNK, params).one()
        attr_totals["loose_rows"] += int(loose_rows or 0)
        attr_totals["loose_len"] += int(loose_len or 0)

    stat_rows: dict[int, int] = {}
    stat_last: dict[int, float] = {}

    def stats_chunk(table: str) -> Callable[[Session, int, int], None]:
        query = text(Q_STATS_CHUNK.format(table=table))

        def run(session: Session, low: int, high: int) -> None:
            for meta, cnt, last in session.execute(query, {"lo": low, "hi": high}):
                stat_rows[int(meta)] = stat_rows.get(int(meta), 0) + int(cnt or 0)
                if last is not None:
                    stat_last[int(meta)] = max(stat_last.get(int(meta), 0.0), float(last))

        return run

    import_rows: set[int] = set()
    find_imports = text(Q_IMPORTED.format(where="id >= :lo AND id < :hi"))

    def long_term_chunk(session: Session, low: int, high: int) -> None:
        stats_chunk("statistics")(session, low, high)
        params = {"lo": low, "hi": high, **_import_delays(keep_days)}
        import_rows.update(int(m) for (m,) in session.execute(find_imports, params))

    event_rows: dict[int | None, int] = {}

    def events_chunk(session: Session, low: int, high: int) -> None:
        params = {"cutoff": cutoff, "lo": low, "hi": high}
        for type_id, cnt, old, oldest in session.execute(Q_EVENTS_CHUNK, params):
            key = int(type_id) if type_id is not None else None
            event_rows[key] = event_rows.get(key, 0) + int(cnt or 0)
            obsolete["events"] += int(old or 0)
            look_at(oldest)

    _chunks(hass, control, "states", states_chunk)
    _chunks(hass, control, "state_attributes", attrs_chunk)
    _chunks(hass, control, "statistics", long_term_chunk)
    _chunks(hass, control, "statistics_short_term", stats_chunk("statistics_short_term"))
    _chunks(hass, control, "events", events_chunk)
    if control.stop.is_set():
        raise AnalysisCancelled("Analysis stopped")

    with session_scope(hass=hass, read_only=True) as session:
        meta_names = {
            int(m): str(e)
            for m, e in session.execute(text("SELECT metadata_id, entity_id FROM states_meta"))
        }
        stat_meta = {
            int(i): (str(sid), str(source), bool(name))
            for i, sid, source, name in session.execute(
                text("SELECT id, statistic_id, source, name FROM statistics_meta")
            )
        }
        type_names = {
            int(i): str(name)
            for i, name in session.execute(
                text("SELECT event_type_id, event_type FROM event_types")
            )
        }
        fresh = (
            cached_sizes is not None
            and dialect == "sqlite"
            and time.time() - cached_sizes["at"] < TABLE_SIZES_MAX_AGE
        )
        size_errors: list[str] = []
        if fresh and cached_sizes is not None:
            table_sizes = dict(cached_sizes["sizes"])
            sizes_at = cached_sizes["at"]
        else:
            table_sizes = _table_sizes(session, dialect, size_errors)
            sizes_at = time.time()
        freelist_bytes = None
        live_bytes = None
        if dialect == "sqlite":
            try:
                page_size = int(session.execute(text("PRAGMA page_size")).scalar() or 0)
                free_pages = int(session.execute(text("PRAGMA freelist_count")).scalar() or 0)
                pages = int(session.execute(text("PRAGMA page_count")).scalar() or 0)
                freelist_bytes = page_size * free_pages
                live_bytes = page_size * max(pages - free_pages, 0)
            except Exception as err:  # noqa: BLE001
                _LOGGER.debug("PRAGMA freelist_count failed: %s", err)

    entities: dict[str, EntityInfo] = {}
    for meta, info in by_meta.items():
        entity_id = meta_names.get(meta)
        if entity_id is None:
            continue
        info["attr_len"] = int(info["attr_len"])
        entities[entity_id] = info

    statistics: dict[str, StatisticInfo] = {}
    for meta, cnt in stat_rows.items():
        known = stat_meta.get(meta)
        if known is None:
            continue
        statistic_id, source, named = known
        item = statistics.setdefault(statistic_id, {"source": source, "rows": 0, "last": None})
        item["rows"] += cnt
        if named or meta in import_rows:
            # a sensor's statistic never has a name, nor hours written together
            item["imported"] = True
        if meta in stat_last:
            item["last"] = max(item["last"] or 0.0, stat_last[meta])

    counted: dict[str, int] = {}
    for key, cnt in event_rows.items():
        name = type_names.get(key, "unknown") if key is not None else "unknown"
        counted[name] = counted.get(name, 0) + cnt
    events: list[EventInfo] = [
        {"event_type": name, "rows": cnt}
        for name, cnt in sorted(counted.items(), key=lambda item: item[1], reverse=True)
    ]

    total_rows = sum(e["rows"] for e in entities.values())
    total_attr_len = sum(e["attr_len"] for e in entities.values()) + attr_totals["loose_len"]
    total_stat_rows = sum(s["rows"] for s in statistics.values())
    total_event_rows = sum(e["rows"] for e in events)

    # Calibrate byte estimates with real table sizes when available
    states_bytes = table_sizes.get("states", 0) + table_sizes.get("states_meta", 0)
    state_row = states_bytes / total_rows if states_bytes and total_rows else DEFAULT_STATE_ROW
    attr_table = table_sizes.get("state_attributes", 0)
    attr_factor = (
        attr_table / total_attr_len if attr_table and total_attr_len else DEFAULT_ATTR_FACTOR
    )
    stat_bytes = table_sizes.get("statistics", 0) + table_sizes.get("statistics_short_term", 0)
    stat_row = stat_bytes / total_stat_rows if stat_bytes and total_stat_rows else DEFAULT_STAT_ROW
    event_bytes = table_sizes.get("events", 0) + table_sizes.get("event_data", 0)
    event_row = event_bytes / max(total_event_rows, 1) if table_sizes else DEFAULT_STATE_ROW

    # Without per-table sizes (SQLite built without dbstat) the default row
    # sizes are far off. Scale them so that everything together matches the
    # bytes in use in the file; the split between tables stays an estimate.
    scaled = False
    if not table_sizes and live_bytes:
        raw = (
            total_rows * state_row
            + total_attr_len * attr_factor
            + total_stat_rows * stat_row
            + total_event_rows * event_row
        )
        if raw > 0:
            factor = live_bytes / raw
            state_row *= factor
            attr_factor *= factor
            stat_row *= factor
            event_row *= factor
            scaled = True

    for item in statistics.values():
        item["est_bytes"] = int(item["rows"] * stat_row)
    for event in events:
        event["est_bytes"] = int(event["rows"] * event_row)

    for entity_id, info in entities.items():
        stat = statistics.get(entity_id)
        info["stat_rows"] = stat["rows"] if stat else 0
        info["est_attr_bytes"] = int(info["attr_len"] * attr_factor)
        info["est_state_bytes"] = int(info["rows"] * state_row) + info["est_attr_bytes"]
        info["est_bytes"] = info["est_state_bytes"] + int(info["stat_rows"] * stat_row)

    return {
        "generated_at": time.time(),
        "duration_s": round(time.monotonic() - started, 2),
        "dialect": dialect,
        "entities": entities,
        "statistics": statistics,
        "events": events[:TOP_EVENTS],
        "table_sizes": table_sizes,
        "table_sizes_at": sizes_at,
        "freelist_bytes": freelist_bytes,
        "obsolete": {
            "states": obsolete["states"],
            "events": obsolete["events"],
            "bytes": int(obsolete["states"] * state_row + obsolete["events"] * event_row),
            "keep_days": keep_days,
            # the oldest state or event, whether it is due or not
            "oldest": oldest_row,
        },
        "totals": {
            "state_rows": total_rows,
            "statistic_rows": total_stat_rows,
            "event_rows": total_event_rows,
            "calibrated": bool(table_sizes),
            "estimated_sizes": dialect in ESTIMATED_SIZES or not table_sizes,
            "scaled_to_file": scaled,
            "table_sizes_error": size_errors[-1] if size_errors else None,
            "shared_attribute_rows": attr_totals["shared_rows"],
            "loose_attribute_rows": attr_totals["loose_rows"],
            "loose_attribute_bytes": int(attr_totals["loose_len"] * attr_factor),
        },
    }


async def async_analyze(
    hass: HomeAssistant,
    control: AnalysisControl | None = None,
    previous: Analysis | None = None,
    *,
    force_sizes: bool = False,
) -> Analysis:
    """Analyze the recorder database."""
    instance = get_instance(hass)
    await instance.async_db_ready
    dialect = _dialect(hass)
    cached = None
    if previous and not force_sizes and previous.get("table_sizes"):
        cached = _CachedSizes(
            sizes=previous["table_sizes"], at=float(previous.get("table_sizes_at") or 0)
        )
    result = await instance.async_add_executor_job(
        _analyze, hass, dialect, instance.keep_days, control, cached
    )
    _LOGGER.debug(
        "Database analysis finished in %ss (%s entities)",
        result["duration_s"],
        len(result["entities"]),
    )
    return result


DAY_BUCKET = {
    "sqlite": "CAST((s.last_updated_ts - :start) / 86400 AS INTEGER)",
    "mysql": "FLOOR((s.last_updated_ts - :start) / 86400)",
    "postgresql": "FLOOR((s.last_updated_ts - :start) / 86400)",
}
# quarter hours since a start on a full quarter hour: each bucket lies within
# one clock hour, also in time zones half an hour off UTC
QUARTER_BUCKET = {
    "sqlite": "CAST((s.last_updated_ts - :aligned) / 900 AS INTEGER)",
    "mysql": "FLOOR((s.last_updated_ts - :aligned) / 900)",
    "postgresql": "FLOOR((s.last_updated_ts - :aligned) / 900)",
}
DETAIL_DAYS = 14
TOP_ATTRIBUTES = 8
DRIVER_SAMPLE = 2000  # newest rows looked at for changing attributes
DRIVER_RATE = 0.5  # an attribute that changes in at least every second row


class Attribute(TypedDict):
    """An attribute and the bytes of its value."""

    name: str
    bytes: int


class Driver(Attribute):
    """An attribute over the newest rows: its bytes are the average with its name."""

    # of all attribute bytes, 0 to 1
    share: float
    # how often it differs from the row before, 0 to 1
    change_rate: float
    # it is why new attribute rows keep being written
    driver: bool


class EntityDetail(activity.Hours):
    """What the detail sheet reads from the database about one entity."""

    entity_id: str
    # rows per day, the oldest day first
    daily: list[int]
    days: int
    attribute_variants: int
    attributes: list[Attribute]
    drivers: list[Driver]
    # the newest rows looked at, and those only an attribute caused
    sample_rows: int
    sample_attr_only: int


def _entity_detail(hass: HomeAssistant, dialect: str, entity_id: str) -> EntityDetail:
    """Daily rows and attribute breakdown of one entity (blocking)."""
    now = time.time()
    start = now - DETAIL_DAYS * 86400
    daily = [0] * DETAIL_DAYS
    buckets: dict[int, int] = {}
    aligned = start - start % activity.BUCKET
    attributes: list[Attribute] = []
    variants = 0
    blobs: list[str] = []
    sampled = attr_only = 0
    with session_scope(hass=hass, read_only=True) as session:
        metadata_id = session.execute(
            text("SELECT metadata_id FROM states_meta WHERE entity_id = :e"), {"e": entity_id}
        ).scalar()
        if metadata_id is not None:
            bucket = DAY_BUCKET.get(dialect, DAY_BUCKET["sqlite"])
            rows = session.execute(
                text(
                    f"SELECT {bucket} AS day, COUNT(*) FROM states s "  # noqa: S608 - constant expression
                    "WHERE s.metadata_id = :m AND s.last_updated_ts >= :start GROUP BY day"
                ),
                {"m": metadata_id, "start": start},
            )
            for day, count in rows:
                index = int(day or 0)
                if 0 <= index < DETAIL_DAYS:
                    daily[index] += int(count or 0)
            quarter = QUARTER_BUCKET.get(dialect, QUARTER_BUCKET["sqlite"])
            per_hour = session.execute(
                text(
                    f"SELECT {quarter} AS q, COUNT(*) FROM states s "  # noqa: S608 - constant expression
                    "WHERE s.metadata_id = :m AND s.last_updated_ts >= :start GROUP BY q"
                ),
                {"m": metadata_id, "start": start, "aligned": aligned},
            )
            buckets = {int(h or 0): int(count or 0) for h, count in per_hour}
            variants = int(
                session.execute(
                    text(
                        "SELECT COUNT(DISTINCT attributes_id) FROM states "
                        "WHERE metadata_id = :m AND attributes_id IS NOT NULL"
                    ),
                    {"m": metadata_id},
                ).scalar()
                or 0
            )
            largest = session.execute(
                text(
                    "SELECT sa.shared_attrs FROM state_attributes sa WHERE sa.attributes_id IN "
                    "(SELECT DISTINCT attributes_id FROM states WHERE metadata_id = :m "
                    "AND attributes_id IS NOT NULL) ORDER BY LENGTH(sa.shared_attrs) DESC LIMIT 1"
                ),
                {"m": metadata_id},
            ).scalar()
            attributes = attribute_sizes(largest)
            sample = session.execute(
                text(
                    "SELECT sa.shared_attrs, s.last_changed_ts FROM states s "
                    "JOIN state_attributes sa ON s.attributes_id = sa.attributes_id "
                    "WHERE s.metadata_id = :m ORDER BY s.last_updated_ts DESC LIMIT :n"
                ),
                {"m": metadata_id, "n": DRIVER_SAMPLE},
            ).all()
            blobs = [str(row[0]) for row in reversed(sample) if row[0]]
            sampled = len(sample)
            attr_only = sum(1 for row in sample if row[1] is not None)
    return {
        "entity_id": entity_id,
        "daily": daily,
        "days": DETAIL_DAYS,
        **activity.hours_of_day(buckets, aligned, dt_util.get_default_time_zone()),
        "attribute_variants": variants,
        "attributes": attributes,
        "drivers": attribute_drivers(blobs) if metadata_id is not None else [],
        "sample_rows": sampled if metadata_id is not None else 0,
        "sample_attr_only": attr_only if metadata_id is not None else 0,
    }


def attribute_drivers(blobs: list[str]) -> list[Driver]:
    """Which attributes take the space and which keep changing (pure function).

    ``blobs`` are attribute JSON strings, oldest first. For every key: its
    average size, its share of the attribute bytes and how often its value
    differs from the row before. A key that changes in at least every second
    row is a driver: it is why new attribute rows keep being written.
    """
    parsed: dict[str, dict[str, Any]] = {}
    rows: list[dict[str, Any]] = []
    for blob in blobs:
        if blob not in parsed:
            try:
                value = json.loads(blob)
            except ValueError:
                value = None
            parsed[blob] = value if isinstance(value, dict) else {}
        rows.append(parsed[blob])
    if not rows:
        return []
    sizes: dict[str, int] = {}
    changes: dict[str, int] = {}
    previous: dict[str, str] = {}
    for index, row in enumerate(rows):
        current: dict[str, str] = {}
        for key, value in row.items():
            text_value = json.dumps(value, separators=(",", ":"), sort_keys=True)
            current[key] = text_value
            sizes[key] = sizes.get(key, 0) + len(text_value) + len(key) + 4
            if index and previous.get(key) != text_value:
                changes[key] = changes.get(key, 0) + 1
        for key in previous.keys() - current.keys():
            changes[key] = changes.get(key, 0) + 1
        previous = current
    total = sum(sizes.values()) or 1
    steps = max(len(rows) - 1, 1)
    result: list[Driver] = []
    for key, size in sizes.items():
        rate = round(changes.get(key, 0) / steps, 3) if len(rows) > 1 else 0.0
        result.append(
            {
                "name": key,
                "bytes": round(size / len(rows)),
                "share": round(size / total, 3),
                "change_rate": rate,
                "driver": rate >= DRIVER_RATE,
            }
        )
    result.sort(key=lambda item: (not item["driver"], -item["share"]))
    return result[:TOP_ATTRIBUTES]


def attribute_sizes(shared_attrs: str | None) -> list[Attribute]:
    """Largest attributes of a stored attribute JSON blob."""
    if not shared_attrs:
        return []
    try:
        data = json.loads(shared_attrs)
    except ValueError:
        return []
    if not isinstance(data, dict):
        return []
    sizes = sorted(
        ((str(key), len(json.dumps(value, separators=(",", ":")))) for key, value in data.items()),
        key=lambda item: item[1],
        reverse=True,
    )
    return [{"name": name, "bytes": size} for name, size in sizes[:TOP_ATTRIBUTES]]


async def async_entity_detail(hass: HomeAssistant, entity_id: str) -> EntityDetail:
    """Detail data of one entity."""
    instance = get_instance(hass)
    return await instance.async_add_executor_job(_entity_detail, hass, _dialect(hass), entity_id)


async def async_database_size(hass: HomeAssistant, analysis: Analysis | None) -> int | None:
    """Best known size of the recorder database in bytes."""
    path = sqlite_path(hass)
    if path is not None:
        return await hass.async_add_executor_job(sqlite_file_size, path)
    if analysis and analysis.get("table_sizes"):
        return int(sum(analysis["table_sizes"].values()))
    return None


PURGE_WAIT_TIMEOUT = 1800
PURGE_POLL_INTERVAL = 2.0
_IDS_PER_QUERY = 400


def _rows_older(hass: HomeAssistant, entity_ids: list[str], before: float) -> int:
    """State rows of these entities older than ``before`` (blocking)."""
    query = text(
        "SELECT COUNT(*) FROM states s JOIN states_meta m ON m.metadata_id = s.metadata_id "
        "WHERE m.entity_id IN :ids AND s.last_updated_ts < :before"
    ).bindparams(bindparam("ids", expanding=True))
    total = 0
    with session_scope(hass=hass, read_only=True) as session:
        for i in range(0, len(entity_ids), _IDS_PER_QUERY):
            chunk = entity_ids[i : i + _IDS_PER_QUERY]
            total += int(session.execute(query, {"ids": chunk, "before": before}).scalar() or 0)
    return total


def _any_older(hass: HomeAssistant, entity_ids: list[str], before: float) -> bool:
    """Whether a state row of these entities older than ``before`` is left (blocking).

    One index seek per chunk, not a count: polled every few seconds while a
    large purge runs, a count would read every row still to go each time.
    """
    query = text(
        "SELECT 1 FROM states s JOIN states_meta m ON m.metadata_id = s.metadata_id "
        "WHERE m.entity_id IN :ids AND s.last_updated_ts < :before LIMIT 1"
    ).bindparams(bindparam("ids", expanding=True))
    with session_scope(hass=hass, read_only=True) as session:
        for i in range(0, len(entity_ids), _IDS_PER_QUERY):
            chunk = entity_ids[i : i + _IDS_PER_QUERY]
            if session.execute(query, {"ids": chunk, "before": before}).first() is not None:
                return True
    return False


def _read(hass: HomeAssistant, job: Callable[[Session], Any]) -> Any:
    with session_scope(hass=hass, read_only=True) as session:
        return job(session)


async def async_read(hass: HomeAssistant, job: Callable[[Session], Any]) -> Any:
    """Run a read-only job with a database session in the recorder's executor."""
    return await get_instance(hass).async_add_executor_job(_read, hass, job)


class _Rows:
    """A query result read to the end, usable after its session closed."""

    def __init__(self, rows: list[Any]) -> None:
        self._rows = rows

    def __iter__(self) -> Any:
        return iter(self._rows)

    def all(self) -> list[Any]:
        return list(self._rows)

    def mappings(self) -> _Rows:
        return _Rows([row._mapping for row in self._rows])


class ShortSessions:
    """Runs every query in a read session of its own.

    A long export then holds no read transaction open, so SQLite's
    write-ahead log can be checkpointed while it runs.
    """

    def __init__(self, hass: HomeAssistant) -> None:
        self._hass = hass

    def execute(self, *args: Any, **kwargs: Any) -> _Rows:
        with session_scope(hass=self._hass, read_only=True) as session:
            return _Rows(list(session.execute(*args, **kwargs)))


async def async_read_short(hass: HomeAssistant, job: Callable[[Any], Any]) -> Any:
    """Like async_read, but every query of the job in a short session of its own."""
    return await get_instance(hass).async_add_executor_job(job, ShortSessions(hass))


def run_write(instance: Any, job: Callable[[Session], Any]) -> Any:
    """Run a writing job with a session (on the recorder thread)."""
    with session_scope(session=instance.get_session()) as session:
        return job(session)


RAW_KINDS = ("states", "statistics", "statistics_short_term")


class StateRow(TypedDict):
    """A stored state."""

    ts: float
    state: str | None
    # when the state itself changed; None: with this row
    changed: float | None
    # as stored, a JSON text
    attributes: str | None


class StatisticRow(TypedDict):
    """A stored hour, or five minutes, of a statistic."""

    ts: float
    mean: float | None
    min: float | None
    max: float | None
    state: float | None
    sum: float | None


def _raw_rows(
    session: Session, entity_id: str, kind: str, before: float | None, limit: int
) -> list[StateRow] | list[StatisticRow]:
    """Stored rows of one entity or statistic, newest first."""
    until = before if before is not None else 1e12
    if kind == "states":
        query = text(
            "SELECT s.state, s.last_updated_ts, s.last_changed_ts, a.shared_attrs "
            "FROM states s JOIN states_meta m ON m.metadata_id = s.metadata_id "
            "LEFT JOIN state_attributes a ON a.attributes_id = s.attributes_id "
            "WHERE m.entity_id = :e AND s.last_updated_ts < :until "
            "ORDER BY s.last_updated_ts DESC LIMIT :n"
        )
        states: list[StateRow] = [
            {
                "state": state,
                "ts": float(updated),
                "changed": float(changed) if changed is not None else None,
                "attributes": attrs,
            }
            for state, updated, changed, attrs in session.execute(
                query, {"e": entity_id, "until": until, "n": limit}
            )
        ]
        return states
    table = "statistics" if kind == "statistics" else "statistics_short_term"
    query = text(
        f"SELECT s.start_ts, s.mean, s.min, s.max, s.state, s.sum FROM {table} s "  # noqa: S608 - fixed name
        "JOIN statistics_meta m ON m.id = s.metadata_id "
        "WHERE m.statistic_id = :e AND s.start_ts < :until ORDER BY s.start_ts DESC LIMIT :n"
    )
    rows: list[StatisticRow] = [
        {"ts": float(start), "mean": mean, "min": low, "max": high, "state": state, "sum": total}
        for start, mean, low, high, state, total in session.execute(
            query, {"e": entity_id, "until": until, "n": limit}
        )
    ]
    return rows


async def async_raw_rows(
    hass: HomeAssistant, entity_id: str, kind: str, before: float | None, limit: int
) -> list[StateRow] | list[StatisticRow]:
    """Stored rows for the inspector (read-only)."""
    if kind not in RAW_KINDS:
        raise HomeAssistantError(f"Unknown kind {kind}")
    rows: list[StateRow] | list[StatisticRow] = await async_read(
        hass, lambda s: _raw_rows(s, entity_id, kind, before, limit)
    )
    return rows


class Writers(TypedDict):
    """Who wrote the most rows in a period: (entity or event type, rows)."""

    states: list[tuple[str, int]]
    events: list[tuple[str, int]]


def _writers(session: Session, start: float, end: float, limit: int) -> Writers:
    states = session.execute(
        text(
            "SELECT m.entity_id, COUNT(*) FROM states s "
            "JOIN states_meta m ON m.metadata_id = s.metadata_id "
            "WHERE s.last_updated_ts >= :a AND s.last_updated_ts < :b "
            "GROUP BY m.entity_id ORDER BY COUNT(*) DESC LIMIT :n"
        ),
        {"a": start, "b": end, "n": limit},
    ).all()
    events = session.execute(
        text(
            "SELECT t.event_type, COUNT(*) FROM events e "
            "JOIN event_types t ON t.event_type_id = e.event_type_id "
            "WHERE e.time_fired_ts >= :a AND e.time_fired_ts < :b "
            "GROUP BY t.event_type ORDER BY COUNT(*) DESC LIMIT :n"
        ),
        {"a": start, "b": end, "n": limit},
    ).all()
    return {
        "states": [(str(e), int(n)) for e, n in states],
        "events": [(str(e), int(n)) for e, n in events],
    }


async def async_writers(hass: HomeAssistant, start: float, end: float, limit: int = 30) -> Writers:
    """Entities and event types with the most rows in a period (as still stored)."""
    result: Writers = await async_read(hass, lambda s: _writers(s, start, end, limit))
    return result


NO_VALUE_STATES = ("unavailable", "unknown")


class LastValue(TypedDict):
    """When an entity was last recorded with a real value, and its oldest row."""

    last: float | None
    oldest: float


def _last_values(hass: HomeAssistant, entity_ids: list[str]) -> dict[str, LastValue]:
    """Last recorded real value and oldest row per entity (blocking).

    ``last`` is the newest row with a real state: not unavailable/unknown and
    not the empty row written when an entity is removed or disabled (None if
    every recorded row is one of them), ``oldest`` the oldest row at all.
    """
    # one index seek per entity (states_meta x ix_states_metadata_id_last_updated_ts)
    # instead of reading every row: at startup many entities are unavailable
    query = text(
        "SELECT m.entity_id, "
        "(SELECT s.last_updated_ts FROM states s WHERE s.metadata_id = m.metadata_id "
        "AND s.last_updated_ts IS NOT NULL AND s.state IS NOT NULL AND s.state NOT IN :none "
        "ORDER BY s.last_updated_ts DESC LIMIT 1), "
        "(SELECT MIN(s.last_updated_ts) FROM states s WHERE s.metadata_id = m.metadata_id) "
        "FROM states_meta m WHERE m.entity_id IN :ids"
    ).bindparams(bindparam("ids", expanding=True), bindparam("none", expanding=True))
    found: dict[str, LastValue] = {}
    with session_scope(hass=hass, read_only=True) as session:
        for i in range(0, len(entity_ids), _IDS_PER_QUERY):
            chunk = entity_ids[i : i + _IDS_PER_QUERY]
            for entity_id, last, oldest in session.execute(
                query, {"ids": chunk, "none": list(NO_VALUE_STATES)}
            ):
                if oldest is None:
                    continue  # no recorded row at all, as before
                found[str(entity_id)] = {
                    "last": float(last) if last is not None else None,
                    "oldest": float(oldest),
                }
    return found


async def async_last_values(hass: HomeAssistant, entity_ids: list[str]) -> dict[str, LastValue]:
    """When each entity last had a real value in the database."""
    if not entity_ids:
        return {}
    return await get_instance(hass).async_add_executor_job(_last_values, hass, sorted(entity_ids))


# The recorder stores every action call as an event and refuses the data of one
# over 32768 bytes with a warning (MAX_EVENT_DATA_BYTES in its db_schema); the
# rest of the call takes about 100 bytes
PURGE_CALL_BYTES = 30000


def _purge_calls(entity_ids: list[str]) -> list[list[str]]:
    """The entities in as many calls as it takes to stay below PURGE_CALL_BYTES."""
    calls: list[list[str]] = [[]]
    size = 0
    for entity_id in entity_ids:
        cost = len(entity_id.encode()) + 3  # its quotes and the comma
        if calls[-1] and size + cost > PURGE_CALL_BYTES:
            calls.append([])
            size = 0
        calls[-1].append(entity_id)
        size += cost
    return calls


def _purge_targets(entity_ids: list[str]) -> dict[str, list[str]]:
    """Name the entities so that every Home Assistant purges these and no others.

    Before 2026.9 the action replaces a ``group.*`` in ``entity_id`` by the
    members of the group: their history went instead of its own. A group
    without members, or one that no longer exists, left no entity at all, and
    a purge without any entity purges all of them. A pattern is never replaced,
    and an entity ID has no character with a meaning in one.
    """
    targets = {
        "entity_id": [e for e in entity_ids if not e.startswith("group.")],
        "entity_globs": [e for e in entity_ids if e.startswith("group.")],
    }
    return {key: ids for key, ids in targets.items() if ids}


async def async_purge_entities(
    hass: HomeAssistant, entity_ids: list[str], keep_days: int, *, wait: bool = True
) -> int:
    """Purge recorded states of entities older than keep_days (0 = everything).

    The service only queues the purge, and a large purge queues itself again
    in batches, so the call returns long before the rows are gone. Many
    entities go in several calls (see PURGE_CALL_BYTES). With ``wait`` this
    polls until no row older than the cut-off is left and returns how many
    were still there at the timeout (0 = done).
    """
    if not entity_ids:
        return 0
    before = time.time() - keep_days * 86400
    ids = sorted(entity_ids)
    for part in _purge_calls(ids):
        await hass.services.async_call(
            "recorder",
            "purge_entities",
            {**_purge_targets(part), "keep_days": keep_days},
            blocking=True,
        )
    if not wait:
        return 0
    instance = get_instance(hass)
    loop = asyncio.get_running_loop()
    deadline = loop.time() + PURGE_WAIT_TIMEOUT
    while True:
        if not await instance.async_add_executor_job(_any_older, hass, ids, before):
            return 0
        if loop.time() >= deadline:
            left = await instance.async_add_executor_job(_rows_older, hass, ids, before)
            if left:
                _LOGGER.warning(
                    "Purge of %s entities still has %s rows left after %s s",
                    len(ids),
                    left,
                    PURGE_WAIT_TIMEOUT,
                )
            return left
        await asyncio.sleep(PURGE_POLL_INTERVAL)


async def async_purge(hass: HomeAssistant) -> None:
    """Purge everything older than the global retention now (no repack)."""
    await hass.services.async_call(
        "recorder",
        "purge",
        {"keep_days": get_instance(hass).keep_days, "repack": False},
        blocking=True,
    )


def _recorder_runs(
    hass: HomeAssistant, since: datetime
) -> list[tuple[datetime, datetime | None, bool]]:
    """(start, end, ended without a goodbye) of the recorder's runs (blocking)."""
    # "end" is a reserved word on some engines: SQLAlchemy quotes it
    moment = DateTime(timezone=True)
    start_at, end_at = column("start", moment), column("end", moment)
    query: Select[Any] = (
        select(start_at, end_at, column("closed_incorrect"))
        .select_from(sql_table("recorder_runs"))
        .where(or_(end_at.is_(None), end_at >= bindparam("since", type_=moment)))
    )
    with session_scope(hass=hass, read_only=True) as session:
        # stored in UTC, on SQLite and MariaDB without saying so
        rows = session.execute(query, {"since": since.astimezone(UTC)}).all()
    return [
        (
            start.replace(tzinfo=UTC) if start.tzinfo is None else start,
            end.replace(tzinfo=UTC) if end is not None and end.tzinfo is None else end,
            bool(unclean),
        )
        for start, end, unclean in rows
    ]


async def async_recorder_runs(
    hass: HomeAssistant, since: datetime
) -> list[tuple[datetime, datetime | None, bool]]:
    """When Home Assistant recorded: the runs that ended after ``since`` or still go on."""
    return await get_instance(hass).async_add_executor_job(_recorder_runs, hass, since)


# the recorder repacks only through its purge: with this many days to keep,
# the purge before the repack finds nothing to delete
REPACK_KEEP_DAYS = 36500


async def async_repack(hass: HomeAssistant) -> None:
    """Repack (VACUUM / OPTIMIZE) without deleting anything.

    Not with the recorder's own retention: with the nightly cleanup off,
    history older than it would go with the repack, without a backup.
    """
    await hass.services.async_call(
        "recorder",
        "purge",
        {"keep_days": REPACK_KEEP_DAYS, "repack": True},
        blocking=True,
    )


EVENT_DELETE_CHUNK = 20000
# never offered: legacy state rows may still point at these, and HA's own
# purge handles them together with the states
PROTECTED_EVENT_TYPES = frozenset({"state_changed"})


def delete_events_chunk(
    session: Session,
    event_types: list[str],
    limit: int,
    purged_data: set[int] | None = None,
    max_id: int | None = None,
    before: float | None = None,
) -> int:
    """Delete up to ``limit`` events of the given types and the event data only they used.

    With ``before`` only events fired before that timestamp go (retention
    per event type).

    Only the data rows of the deleted events are checked, so a chunk stays
    small on a large table. Deleted data ids go to ``purged_data``: the
    recorder keeps them in a cache and must forget them, or the next event
    with the same data points at a row that is gone.
    """
    type_ids = [
        int(row[0])
        for row in session.execute(
            text("SELECT event_type_id FROM event_types WHERE event_type IN :types").bindparams(
                bindparam("types", expanding=True)
            ),
            {"types": event_types},
        )
    ]
    if not type_ids:
        return 0
    # events up to max_id only: newer ones are not in the backup for undo
    bound = "" if max_id is None else " AND event_id <= :max"
    params: dict[str, Any] = {"types": type_ids, "n": limit}
    if max_id is not None:
        params["max"] = max_id
    if before is not None:
        bound += " AND time_fired_ts < :before"
        params["before"] = before
    rows = session.execute(
        text(
            f"SELECT event_id, data_id FROM events WHERE event_type_id IN :types{bound} LIMIT :n"  # noqa: S608
        ).bindparams(bindparam("types", expanding=True)),
        params,
    ).all()
    ids = [int(event_id) for event_id, _ in rows]
    data_ids = sorted({int(data_id) for _, data_id in rows if data_id is not None})
    if ids:
        session.execute(
            text("DELETE FROM events WHERE event_id IN :ids").bindparams(
                bindparam("ids", expanding=True)
            ),
            {"ids": ids},
        )
    loose: list[int] = []
    if data_ids:
        used = {
            int(row[0])
            for row in session.execute(
                text("SELECT DISTINCT data_id FROM events WHERE data_id IN :ids").bindparams(
                    bindparam("ids", expanding=True)
                ),
                {"ids": data_ids},
            )
        }
        loose = [d for d in data_ids if d not in used]
    if loose:
        session.execute(
            text("DELETE FROM event_data WHERE data_id IN :ids").bindparams(
                bindparam("ids", expanding=True)
            ),
            {"ids": loose},
        )
        if purged_data is not None:
            purged_data.update(loose)
    # the events alone: the data rows that went with them are not events
    return len(ids)


def evict_event_data(instance: Any, data_ids: set[int]) -> None:
    """Make the recorder forget deleted event data (recorder thread)."""
    manager = getattr(instance, "event_data_manager", None)
    if manager is None or not data_ids:
        return
    try:
        manager.evict_purged(data_ids)
    except Exception:  # noqa: BLE001 - an older recorder: drop the whole cache
        _LOGGER.debug("evict_purged failed, resetting the event data cache", exc_info=True)
        manager.reset()


async def async_delete_events(
    hass: HomeAssistant,
    event_types: list[str],
    *,
    chunk: int = EVENT_DELETE_CHUNK,
    max_id: int | None = None,
    before: float | None = None,
) -> int:
    """Delete recorded events of these types in chunks on the recorder thread.

    The recorder has no purge by event type: excluding a type only stops new
    rows. Each chunk is its own recorder task, so state writes keep flowing
    between chunks. With ``max_id`` only events up to that id go: a type that
    is still recorded keeps writing while the cleanup runs. Returns the number
    of events deleted.
    """
    types = sorted(set(event_types) - PROTECTED_EVENT_TYPES)
    if not types:
        return 0
    total = 0
    while True:
        counted: list[int] = []

        def job(instance: Any, out: list[int] = counted) -> None:
            purged: set[int] = set()
            with session_scope(session=instance.get_session()) as session:
                out.append(delete_events_chunk(session, types, chunk, purged, max_id, before))
            evict_event_data(instance, purged)

        if not await async_run_on_recorder(hass, job):  # pragma: no cover
            raise HomeAssistantError("Recorder tasks are not available")
        done = counted[0] if counted else 0
        total += done
        if done == 0:
            return total
        await asyncio.sleep(0)


async def async_count_events(hass: HomeAssistant, event_type: str, before: float) -> int:
    """Rows of one event type fired before a timestamp."""

    def job(session: Session) -> int:
        return int(
            session.execute(
                text(
                    "SELECT COUNT(*) FROM events e JOIN event_types t "
                    "ON t.event_type_id = e.event_type_id "
                    "WHERE t.event_type = :type AND e.time_fired_ts < :before"
                ),
                {"type": event_type, "before": before},
            ).scalar()
            or 0
        )

    result: int = await async_read(hass, job)
    return result


async def async_max_event_id(hass: HomeAssistant) -> int:
    """The newest event id (0 without events): the bound for an event cleanup."""

    def job(session: Session) -> int:
        return int(session.execute(text("SELECT MAX(event_id) FROM events")).scalar() or 0)

    return int(await async_read(hass, job))


STATS_DELETE_CHUNK = 20000


async def async_recorded_entities(hass: HomeAssistant) -> list[str]:
    """Every entity the database holds states of."""

    def job(session: Session) -> list[str]:
        found = session.execute(text("SELECT entity_id FROM states_meta")).scalars()
        return sorted(str(e) for e in found if e)

    return list(await async_read(hass, job))


async def async_event_types(hass: HomeAssistant) -> list[str]:
    """Every event type the database knows."""

    def job(session: Session) -> list[str]:
        found = session.execute(text("SELECT event_type FROM event_types")).scalars()
        return sorted(str(e) for e in found if e)

    return list(await async_read(hass, job))


async def async_delete_short_term(
    hass: HomeAssistant, before: float, *, chunk: int = STATS_DELETE_CHUNK
) -> int:
    """Delete 5-minute statistics older than ``before``, in chunks on the recorder."""
    total = 0
    while True:
        counted: list[int] = []

        def job(instance: Any, out: list[int] = counted) -> None:
            with session_scope(session=instance.get_session()) as session:
                ids = [
                    int(i)
                    for i in session.execute(
                        text("SELECT id FROM statistics_short_term WHERE start_ts < :c LIMIT :n"),
                        {"c": before, "n": chunk},
                    ).scalars()
                ]
                if ids:
                    session.execute(
                        text("DELETE FROM statistics_short_term WHERE id IN :ids").bindparams(
                            bindparam("ids", expanding=True)
                        ),
                        {"ids": ids},
                    )
                out.append(len(ids))

        if not await async_run_on_recorder(hass, job):  # pragma: no cover
            raise HomeAssistantError("Recorder tasks are not available")
        done = counted[0] if counted else 0
        total += done
        if done == 0:
            return total
        await asyncio.sleep(0)


def _old_statistics(session: Session, cutoff: float) -> list[tuple[str, int, int, float]]:
    """(statistic_id, metadata_id, rows, oldest start) of long-term rows before cutoff."""
    rows = session.execute(
        text(
            "SELECT m.statistic_id, m.id, COUNT(*), MIN(s.start_ts) FROM statistics s "
            "JOIN statistics_meta m ON m.id = s.metadata_id "
            "WHERE s.start_ts < :cutoff AND s.start_ts > :carry GROUP BY m.statistic_id, m.id"
        ),
        {"cutoff": cutoff, "carry": CARRY_TS},
    )
    return [(str(sid), int(mid), int(n), float(oldest)) for sid, mid, n, oldest in rows]


async def async_old_statistics(
    hass: HomeAssistant, cutoff: float
) -> list[tuple[str, int, int, float]]:
    """Long-term statistics with rows older than ``cutoff``, per statistic."""
    return list(await async_read(hass, lambda s: _old_statistics(s, cutoff)))


def carried_total(session: Session, metadata_id: int) -> tuple[float, float | None] | None:
    """The total carried on for a meter whose older hours are deleted, and its reading."""
    row = session.execute(
        text("SELECT sum, state FROM statistics WHERE metadata_id = :m AND start_ts = :carry"),
        {"m": metadata_id, "carry": CARRY_TS},
    ).first()
    return (float(row[0]), row[1]) if row is not None and row[0] is not None else None


def drop_carried_total(session: Session, metadata_id: int) -> None:
    """Take it away: the hours it stands for are there again."""
    session.execute(
        text("DELETE FROM statistics WHERE metadata_id = :m AND start_ts = :carry"),
        {"m": metadata_id, "carry": CARRY_TS},
    )


def carry_total(session: Session, metadata_id: int, total: float, state: float | None) -> None:
    """Put ``total`` before the hours that are left, or nothing when none is left.

    Without rows Home Assistant starts the meter at 0 again.
    """
    drop_carried_total(session, metadata_id)
    left = session.execute(
        text("SELECT 1 FROM statistics WHERE metadata_id = :m LIMIT 1"), {"m": metadata_id}
    ).first()
    if left is not None:
        session.execute(
            text(
                "INSERT INTO statistics (created_ts, metadata_id, start_ts, state, sum) "
                "VALUES (:created, :m, :carry, :state, :sum)"
            ),
            {
                # as late as Home Assistant writes an hour: no import (Q_IMPORTED)
                "created": CARRY_TS + 3600,
                "m": metadata_id,
                "carry": CARRY_TS,
                "state": state,
                "sum": total,
            },
        )


def delete_statistics_chunk(
    session: Session, metadata_ids: list[int], cutoff: float, limit: int
) -> int:
    """Delete up to ``limit`` long-term rows before ``cutoff`` of these statistics.

    The oldest go first, and a meter's total is carried on in the same
    transaction: its use stays right also when the run is cut off.
    """
    rows = session.execute(
        text(
            "SELECT id, metadata_id, sum, state FROM statistics "
            "WHERE metadata_id IN :m AND start_ts < :c AND start_ts > :carry "
            "ORDER BY metadata_id, start_ts LIMIT :n"
        ).bindparams(bindparam("m", expanding=True)),
        {"m": metadata_ids, "c": cutoff, "carry": CARRY_TS, "n": limit},
    ).all()
    if rows:
        session.execute(
            text("DELETE FROM statistics WHERE id IN :ids").bindparams(
                bindparam("ids", expanding=True)
            ),
            {"ids": [int(row[0]) for row in rows]},
        )
    totals = {int(m): (float(total), state) for _id, m, total, state in rows if total is not None}
    for metadata_id, (total, state) in totals.items():
        carry_total(session, metadata_id, total, state)
    return len(rows)


async def async_delete_old_statistics(
    hass: HomeAssistant,
    groups: list[tuple[list[int], float]],
    *,
    chunk: int = STATS_DELETE_CHUNK,
) -> int:
    """Delete long-term rows older than each group's cutoff, in chunks on the recorder.

    Home Assistant has no purge for long-term statistics; it keeps them
    forever. Each chunk is its own recorder task so writes keep flowing.
    """
    total = 0
    for metadata_ids, cutoff in groups:
        if not metadata_ids:
            continue
        while True:
            counted: list[int] = []

            def job(
                instance: Any,
                out: list[int] = counted,
                ids: list[int] = metadata_ids,
                before: float = cutoff,
            ) -> None:
                with session_scope(session=instance.get_session()) as session:
                    out.append(delete_statistics_chunk(session, ids, before, chunk))

            if not await async_run_on_recorder(hass, job):  # pragma: no cover
                raise HomeAssistantError("Recorder tasks are not available")
            done = counted[0] if counted else 0
            total += done
            if done == 0:
                break
            await asyncio.sleep(0)
    return total


async def async_first_hours(hass: HomeAssistant, statistic_ids: list[str]) -> dict[str, float]:
    """Statistic -> its oldest hour, for those of the ids that have one."""
    query = text(
        # one look into the index for each, not a walk over all its hours
        "SELECT m.statistic_id, (SELECT MIN(s.start_ts) FROM statistics s "
        "WHERE s.metadata_id = m.id AND s.start_ts > :carry) "
        "FROM statistics_meta m WHERE m.statistic_id IN :ids"
    ).bindparams(bindparam("ids", expanding=True))

    def read(session: Session) -> dict[str, float]:
        found: dict[str, float] = {}
        for i in range(0, len(statistic_ids), 500):
            params = {"ids": statistic_ids[i : i + 500], "carry": CARRY_TS}
            found |= {str(s): float(at) for s, at in session.execute(query, params) if at}
        return found

    first: dict[str, float] = await async_read(hass, read)
    return first


async def async_imported_statistics(hass: HomeAssistant, statistic_ids: list[str]) -> set[str]:
    """Those of the ids that hold imported hours, read from the database now.

    Told by a name (Home Assistant writes none for a sensor's statistic) or by
    when the hours were written (Q_IMPORTED).
    """
    if not statistic_ids:
        return set()
    wanted = set(statistic_ids)
    instance = get_instance(hass)
    delays = _import_delays(instance.keep_days)
    query = text(Q_IMPORTED.format(where="metadata_id IN :ids")).bindparams(
        bindparam("ids", expanding=True)
    )

    def read() -> set[str]:
        found: set[str] = set()
        ids: dict[int, str] = {}
        with session_scope(hass=hass, read_only=True) as session:
            for meta, sid, name in session.execute(
                text("SELECT id, statistic_id, name FROM statistics_meta")
            ):
                if sid not in wanted:
                    continue
                if name:
                    found.add(str(sid))
                else:
                    ids[int(meta)] = str(sid)
            ordered = sorted(ids)
            for i in range(0, len(ordered), 500):
                params = {"ids": ordered[i : i + 500], **delays}
                found.update(ids[int(m)] for (m,) in session.execute(query, params))
        return found

    return await instance.async_add_executor_job(read)


async def async_statistics_with_older_rows(
    hass: HomeAssistant, before: dict[str, float]
) -> set[str]:
    """Those of the ids (id -> timestamp) that hold a row from before their timestamp."""
    if not before:
        return set()

    def read(session: Session) -> set[str]:
        found: set[str] = set()
        for table in ("statistics", "statistics_short_term"):
            query = text(
                f"SELECT 1 FROM {table} s JOIN statistics_meta m ON m.id = s.metadata_id "  # noqa: S608 - fixed name
                "WHERE m.statistic_id = :sid AND s.start_ts < :before LIMIT 1"
            )
            for sid, limit in before.items():
                if session.execute(query, {"sid": sid, "before": limit}).first() is not None:
                    found.add(sid)
        return found

    result: set[str] = await async_read(hass, read)
    return result


async def async_clear_statistics(hass: HomeAssistant, statistic_ids: list[str]) -> None:
    """Delete long-term statistics of the given ids."""
    if statistic_ids:
        get_instance(hass).async_clear_statistics(statistic_ids)


def probe_pause(round_: int) -> float:
    """Seconds between two looks at the recorder's queue: soon at first, then every 2 s."""
    return float(min(0.2 * 1.5**round_, 2.0))


async def async_wait_idle(hass: HomeAssistant, timeout: float = 900) -> bool:
    """Wait until queued recorder work (purges re-queue themselves) is done.

    Recorder services only enqueue tasks. A probe runs on the recorder thread
    and reads the queue there: a purge batch that re-queued itself sits behind
    the probe and is counted. Read from the event loop afterwards, the
    recorder may already have taken that batch out of the queue and be running
    it, and the queue would look empty while the purge goes on. Returns False
    on timeout.
    """
    loop = asyncio.get_running_loop()
    deadline = loop.time() + timeout
    idle_rounds = 0
    rounds = 0
    seen: dict[str, int] = {}

    def probe(rec: Any) -> None:
        seen["backlog"] = int(rec.backlog)

    while loop.time() < deadline:
        seen.clear()

        try:
            ran = await asyncio.wait_for(
                # it only reads the queue: no commit of the recorder's session each time
                async_run_on_recorder(hass, probe, commit_before=False),
                max(deadline - loop.time(), 1),
            )
        except TimeoutError:
            return False
        if not ran:  # pragma: no cover - recorder internals changed
            await asyncio.sleep(5)
            return True
        if seen.get("backlog", 0) == 0:
            idle_rounds += 1
            if idle_rounds >= 2:
                return True
        else:
            idle_rounds = 0
        await asyncio.sleep(probe_pause(rounds))
        rounds += 1
    return False
