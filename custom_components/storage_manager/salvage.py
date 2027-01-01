"""Read the long-term statistics out of a damaged SQLite database.

When Home Assistant finds its database damaged, it renames the file to
``home-assistant_v2.db.corrupt.<time>`` and starts an empty one. Usually only
a few pages of the old file are broken, but one query over a broken page ends
in an error. This module reads it in two ways:

1. With SQLite, row by row in the order of the ids. When a page cannot be read,
   it looks for the next id behind it that can: only the rows on the broken
   pages are missing then, not everything after them.
2. Where that leaves gaps, straight from the pages of the file
   (sqlite_pages.py). This also reads files SQLite refuses to open, such as one
   whose end is missing.

SQLite has no checksum per page, so a row can be read and still hold garbage.
Rows whose time or values cannot be right are left out and counted.

The damaged file is opened read-only and never changed. What is wanted from it
goes into a small SQLite file of its own, ordered by statistic and hour.
Everything here is blocking and knows nothing of Home Assistant.
"""

from __future__ import annotations

from bisect import bisect_right
from collections.abc import Iterator, Mapping
from contextlib import closing
from datetime import UTC, datetime
from itertools import pairwise
import math
from pathlib import Path
import shutil
import sqlite3
import threading
import time
from typing import Any, TypedDict

from . import sqlite_pages
from .const import CARRY_TS

HOUR = 3600
# further than any id: a search that gets here found nothing readable behind the damage
MAX_ID = 2**40
BATCH = 5000
# no reading of a home is larger (a petabyte in bytes), and no value but 0 is smaller: a broken
# floating point number lands far outside in nine of ten cases
LARGEST = 1e15
SMALLEST = 1e-30
# an hour whose sum jumps this many usual steps away and back is a broken number
SPIKE = 20
# before Home Assistant had statistics
OLDEST = datetime(2021, 1, 1, tzinfo=UTC).timestamp()
VALUES = ("mean", "mean_weight", "min", "max", "state", "sum")
KEPT = ("created_ts", "last_reset_ts", *VALUES)
TABLES = ("statistics_meta", "statistics")
META_NEEDS = {"statistic_id", "unit_of_measurement", "has_sum"}

type Gaps = list[tuple[int, int]]


class SalvageError(Exception):
    """Nothing can be read; ``reason`` is a key the panel knows."""

    def __init__(self, reason: str, detail: str = "") -> None:
        super().__init__(f"{reason}: {detail}" if detail else reason)
        self.reason = reason
        self.detail = detail


def connect(path: Path) -> sqlite3.Connection:
    """Open a damaged file: read-only, and nothing written next to it (no -wal, no -shm)."""
    conn = sqlite3.connect(f"{path.absolute().as_uri()}?mode=ro&immutable=1", uri=True)
    conn.text_factory = lambda raw: raw.decode("utf-8", "replace")
    conn.row_factory = sqlite3.Row
    # a broken page is noticed when it is loaded, not when a cell of it is used
    conn.execute("PRAGMA cell_size_check=ON")
    return conn


def _next_readable(conn: sqlite3.Connection, table: str, after: int) -> int | None:
    """The first id behind ``after`` that can be read; None when there is none."""
    query = f"SELECT id FROM {table} WHERE id >= ? ORDER BY id LIMIT 1"  # noqa: S608 - fixed names

    def look(start: int) -> tuple[bool, int | None]:
        try:
            row = conn.execute(query, (start,)).fetchone()
        except sqlite3.DatabaseError:
            return False, None
        if row is None:
            return True, None
        # an id that is not where it was looked for: the page is broken too
        return (isinstance(row[0], int) and row[0] >= start), row[0]

    step = 1
    while True:
        good, found = look(after + step)
        if good:
            break
        step *= 2
        if step > MAX_ID:
            return None
    # between the last start that failed and the first that worked
    low, high = after + step // 2, after + step
    while high - low > 1:
        middle = (low + high) // 2
        good, nearer = look(middle)
        if good:
            high, found = middle, nearer
        else:
            low = middle
    return found


def read_rows(
    conn: sqlite3.Connection, table: str, columns: list[str], gaps: Gaps
) -> Iterator[sqlite3.Row]:
    """Every readable row in the order of its id; ``gaps`` gets the ids skipped (first, last)."""
    query = f"SELECT id, {', '.join(columns)} FROM {table} WHERE id >= ? ORDER BY id"  # noqa: S608
    last = 0
    start: int | None = 1
    broken = False
    while start is not None:
        try:
            for row in conn.execute(query, (start,)):
                if not isinstance(row["id"], int) or row["id"] < start:
                    raise sqlite3.DatabaseError("ids out of order")
                if broken:
                    gaps.append((last + 1, row["id"] - 1))
                    broken = False
                last = row["id"]
                start = last + 1
                yield row
            break
        except sqlite3.DatabaseError:
            broken = True
            # always behind the start that failed: its id may be found although
            # the row cannot be read, and this loop has to get further each time
            start = _next_readable(conn, table, start)
    if broken:
        gaps.append((last + 1, MAX_ID))


def _columns(conn: sqlite3.Connection, table: str) -> list[str]:
    return [str(row[1]) for row in conn.execute(f"PRAGMA table_info({table})")]


def _layout(path: Path) -> dict[str, list[str]]:
    """The columns of the two tables, in the order the file stores them."""
    try:
        with closing(connect(path)) as conn:
            found = {t: _columns(conn, t) for t in TABLES}
        if all(found.values()):
            return found
    except sqlite3.Error:
        found = {}
    # SQLite does not open the file: its list of tables, straight from the pages
    with closing(sqlite3.connect(":memory:")) as blank:
        for _id, row in sqlite_pages.table_rows(path, look=_is_schema):
            if _is_schema(row) and row[1] in TABLES and not found.get(row[1]):
                try:
                    blank.execute(row[4])
                except sqlite3.Error:
                    continue
                found[row[1]] = _columns(blank, row[1])
    return found


def _is_schema(row: list[Any]) -> bool:
    return (
        len(row) == 5
        and row[0] in ("table", "index")
        and isinstance(row[4], str | None)
        and (row[0] == "index" or str(row[4]).lstrip().upper().startswith("CREATE TABLE"))
    )


class Meta(TypedDict):
    """A statistic the file knows."""

    statistic_id: str
    unit_of_measurement: str | None
    has_sum: bool
    mean_type: int


class Found(TypedDict):
    """What reading the hours came to."""

    # SQLite could read everything
    whole: bool
    # rows gone with broken pages, at most
    lost: int
    # rows whose values cannot be right
    bad: int
    # nobody knows how many are missing at the end
    open_end: bool


class Hour(TypedDict):
    """An hour as it was kept."""

    start: float
    created_ts: float
    last_reset_ts: float | None
    mean: float | None
    mean_weight: float | None
    min: float | None
    max: float | None
    state: float | None
    # every hour of a meter has one (_checked); in others it is None and not read
    sum: float


def _named(columns: list[str], rowid: int, row: list[Any]) -> dict[str, Any]:
    """A row from the pages by column name; columns added later are missing at its end."""
    out: dict[str, Any] = dict.fromkeys(columns)
    out.update(zip(columns, row, strict=False))
    out["id"] = rowid
    return out


def _meta(row: Mapping[str, Any]) -> Meta | None:
    name = row["statistic_id"]
    if not isinstance(name, str) or row["has_sum"] not in (0, 1):
        return None
    if not isinstance(row["unit_of_measurement"], str | None):
        return None
    # before Home Assistant 2025.4 there was only "has a mean"
    kind = row.get("mean_type")
    kind = kind if kind is not None else row.get("has_mean")
    return {
        "statistic_id": name,
        "unit_of_measurement": row["unit_of_measurement"],
        "has_sum": bool(row["has_sum"]),
        "mean_type": kind if isinstance(kind, int) else 0,
    }


def read_meta(path: Path) -> dict[int, Meta]:
    """The statistics the file knows: id -> name, unit and kind."""
    try:
        columns = _layout(path)
        if not set(columns.get("statistics_meta", ())) >= META_NEEDS:
            raise SalvageError("no_statistics" if _opens(path) else "unreadable")
        if not columns.get("statistics"):
            raise SalvageError("no_statistics")
        own = columns["statistics_meta"]
        found: dict[int, Meta] = {}
        gaps: Gaps = []
        try:
            with closing(connect(path)) as conn:
                for row in read_rows(conn, "statistics_meta", own, gaps):
                    if (meta := _meta(dict(row))) is not None:
                        found[int(row["id"])] = meta
        except sqlite3.Error:
            gaps = [(1, MAX_ID)]
        if gaps:
            at = own.index("statistic_id")

            def fits(row: list[Any]) -> bool:
                name = row[at] if at < len(row) <= len(own) else None
                return isinstance(name, str) and ("." in name or ":" in name)

            missing = _Ranges(gaps)
            names = {meta["statistic_id"] for meta in found.values()}
            for rowid, values in sqlite_pages.table_rows(path, look=fits):
                if not fits(values) or rowid not in missing or rowid in found:
                    continue
                meta = _meta(_named(own, rowid, values))
                if meta is not None and meta["statistic_id"] not in names:
                    names.add(meta["statistic_id"])
                    found[rowid] = meta
        return found
    except OSError as err:
        raise SalvageError("unreadable", str(err)) from err


def _opens(path: Path) -> bool:
    try:
        with closing(connect(path)) as conn:
            conn.execute("SELECT name FROM sqlite_master").fetchall()
    except sqlite3.Error:
        return False
    return True


class _Ranges:
    """Whether an id lies in one of many ranges, without looking at each."""

    def __init__(self, ranges: Gaps) -> None:
        self.firsts: list[int] = []
        self.lasts: list[int] = []
        for first, last in sorted(ranges):
            if self.lasts and first <= self.lasts[-1] + 1:
                self.lasts[-1] = max(self.lasts[-1], last)
            else:
                self.firsts.append(first)
                self.lasts.append(last)

    def __contains__(self, rowid: int) -> bool:
        at = bisect_right(self.firsts, rowid) - 1
        return at >= 0 and rowid <= self.lasts[at]


def _stamp(row: Mapping[str, Any], name: str) -> float | None:
    """A time, also from the text column of databases before 2023."""
    value = row.get(f"{name}_ts")
    if value is None and isinstance(row.get(name), str):
        try:
            value = datetime.fromisoformat(row[name]).replace(tzinfo=UTC).timestamp()
        except ValueError:
            return None
    return float(value) if isinstance(value, int | float) else None


def _plausible(value: Any) -> bool:
    if value is None:
        return True
    if not isinstance(value, int | float) or not math.isfinite(value):
        return False
    return value == 0 or SMALLEST < abs(value) < LARGEST


def _hourly(start: float | None, created: float | None) -> bool:
    """A row of the hourly table: the 5-minute one looks the same, but its rows
    are written five minutes after their start, not an hour."""
    if start is None or start % HOUR:
        return False
    return created is None or created >= start + HOUR


def _checked(row: Mapping[str, Any], meter: bool, now: float) -> tuple[Any, ...] | None:
    """The row as it is kept, or None when it cannot be right."""
    start = _stamp(row, "start")
    created = _stamp(row, "created")
    if start is None or not _hourly(start, created) or not OLDEST <= start <= now:
        return None
    values = {name: row.get(name) for name in VALUES}
    if not all(_plausible(v) for v in values.values()):
        return None
    if values["sum" if meter else "mean"] is None:
        return None
    low, mean, high = values["min"], values["mean"], values["max"]
    if low is not None and high is not None:
        slack = 1e-6 * max(abs(low), abs(high), 1.0)
        if low > high + slack or (mean is not None and not low - slack <= mean <= high + slack):
            return None
    # when the row was written: kept, so it never looks like an import made today
    if created is None or created > now:
        created = start + HOUR + 10
    reset = _stamp(row, "last_reset")
    if reset is not None and not 0 <= reset <= now:
        reset = None
    return (start, created, reset, *(values[name] for name in VALUES))


def collect(
    path: Path,
    work: Path,
    wanted: dict[int, tuple[float, float, bool]],
    stop: threading.Event | None = None,
    keep_free: int = 0,
) -> Found:
    """Copy the wanted hours into the file ``work``.

    ``wanted``: id in the damaged file -> (from, before, is a meter). Returns
    how many rows are lost with broken pages (at most: ids of rows deleted
    earlier count too), how many were left out because their values cannot be
    right, whether SQLite could read everything (``whole``), and whether an
    unknown number is missing at the end. Stops when less than ``keep_free``
    bytes are left on the disk.
    """
    work.parent.mkdir(parents=True, exist_ok=True)
    work.unlink(missing_ok=True)
    try:
        with closing(sqlite3.connect(work)) as out:
            result = _Collector(path, out, wanted, stop, keep_free).run()
            out.commit()
            return result
    except (sqlite3.Error, OSError) as err:
        work.unlink(missing_ok=True)
        # what is broken in the damaged file is handled above: this is the new one
        raise SalvageError("no_space", str(err)) from err
    except SalvageError:
        work.unlink(missing_ok=True)
        raise


class _Collector:
    """One pass, or two, over the hours of a damaged file."""

    def __init__(
        self,
        path: Path,
        out: sqlite3.Connection,
        wanted: dict[int, tuple[float, float, bool]],
        stop: threading.Event | None,
        keep_free: int,
    ) -> None:
        self.path = path
        self.out = out
        self.wanted = wanted
        self.stop = stop
        self.keep_free = keep_free
        self.now = time.time()
        self.bad = 0
        self.seen = 0
        self.batch: list[tuple[Any, ...]] = []
        self.insert = f"INSERT OR IGNORE INTO hours VALUES ({', '.join('?' * (len(KEPT) + 2))})"

    def run(self) -> Found:
        self.out.execute("PRAGMA journal_mode=OFF")
        self.out.execute("PRAGMA synchronous=OFF")
        self.out.execute(
            f"CREATE TABLE hours (m INTEGER, start REAL, {' REAL, '.join(KEPT)} REAL, "
            "PRIMARY KEY (m, start)) WITHOUT ROWID"
        )
        columns = _layout(self.path).get("statistics") or []
        if not {"metadata_id", "sum", "mean"} <= set(columns):
            raise SalvageError("no_statistics")
        gaps: Gaps = []
        # ids that are missing without an error: deleted rows, or a broken page
        # that SQLite took for another one. Looked for only in a file with damage
        jumps: Gaps = []
        last_id = 0
        try:
            with closing(connect(self.path)) as conn:
                for row in read_rows(conn, "statistics", columns, gaps):
                    if row["id"] > last_id + 1:
                        jumps.append((last_id + 1, row["id"] - 1))
                    last_id = row["id"]
                    self.add(dict(row))
        except sqlite3.Error:
            gaps = [(1, MAX_ID)]
        self.flush()
        found, last = self.from_pages(columns, gaps, jumps) if gaps else (0, 0)
        # the end is open: nobody knows how many rows came after the last one found
        open_end = bool(gaps) and gaps[-1][1] == MAX_ID
        ids = sum(end - first + 1 for first, end in gaps if end != MAX_ID)
        if open_end:
            ids += max(last - gaps[-1][0] + 1, 0)
        return {
            "whole": not gaps,
            "lost": max(ids - found, 0),
            "bad": self.bad,
            "open_end": open_end,
        }

    def from_pages(self, columns: list[str], gaps: Gaps, jumps: Gaps) -> tuple[int, int]:
        """The missing rows, straight from the pages: how many of the gaps, and the last id."""
        ids: set[int] = set()
        # in order and without overlap: a jump over a gap covers it
        missing = _Ranges([*gaps, *jumps])
        meta = columns.index("metadata_id")
        text = [i for i, c in enumerate(columns) if c in ("created", "start", "last_reset")]

        def fits(row: list[Any]) -> bool:
            return (
                meta < len(row) <= len(columns)
                and isinstance(row[meta], int)
                and all(isinstance(v, int | float | None) or i in text for i, v in enumerate(row))
            )

        for rowid, values in sqlite_pages.table_rows(self.path, look=fits, stop=self.stop):
            if not fits(values) or rowid not in missing or rowid in ids:
                continue
            row = _named(columns, rowid, values)
            if not _hourly(_stamp(row, "start"), _stamp(row, "created")):
                continue  # most are the 5-minute statistics: neither lost nor broken
            ids.add(rowid)
            self.add(row)
        self.flush()
        in_gaps = _Ranges(gaps)
        return sum(i in in_gaps for i in ids), max(ids, default=0)

    def add(self, row: Mapping[str, Any]) -> None:
        self.seen += 1
        if self.seen % BATCH == 0:
            self.flush()
        known = self.wanted.get(row["metadata_id"])
        if known is None or _stamp(row, "start") == CARRY_TS:
            return  # a carried total is no hour: the sums are fitted anyway
        kept = _checked(row, known[2], self.now)
        if kept is None:
            self.bad += 1
        elif known[0] <= kept[0] < known[1]:
            self.batch.append((row["metadata_id"], *kept))

    def flush(self) -> None:
        if self.stop is not None and self.stop.is_set():
            raise SalvageError("stopped")
        if shutil.disk_usage(self.path.parent).free < self.keep_free:
            raise SalvageError("no_space")
        self.out.executemany(self.insert, self.batch)
        self.batch.clear()


def hours(work: Path, metadata_id: int) -> list[Hour]:
    """The hours of one statistic, oldest first."""
    with closing(sqlite3.connect(f"{work.absolute().as_uri()}?mode=ro", uri=True)) as conn:
        conn.row_factory = sqlite3.Row
        query = f"SELECT start, {', '.join(KEPT)} FROM hours WHERE m = ? ORDER BY start"  # noqa: S608
        rows: Any = [dict(row) for row in conn.execute(query, (metadata_id,))]
        found: list[Hour] = rows
        return found


def span(work: Path, metadata_id: int) -> tuple[int, float | None, float | None]:
    """How many hours of one statistic there are, the first and the last."""
    with closing(sqlite3.connect(f"{work.absolute().as_uri()}?mode=ro", uri=True)) as conn:
        count, first, last = conn.execute(
            "SELECT COUNT(*), MIN(start), MAX(start) FROM hours WHERE m = ?", (metadata_id,)
        ).fetchone()
        return int(count), first, last


def _backed(a: Hour, b: Hour) -> bool | None:
    """Whether the meter reading moved like the sum between two hours; None: it cannot tell."""
    if a["state"] is None or b["state"] is None or a["last_reset_ts"] != b["last_reset_ts"]:
        return None
    read, counted = b["state"] - a["state"], b["sum"] - a["sum"]
    if read < 0 <= counted:
        return None  # the device was reset: its reading starts again
    slack = 1e-6 * max(abs(read), abs(counted)) + 1e-9 * max(abs(b["state"]), abs(b["sum"]))
    return bool(abs(read - counted) <= slack)


def without_spikes(rows: list[Hour]) -> list[Hour]:
    """Leave out hours whose sum is a broken number, not consumption.

    Within the rows that is a jump far away and right back: the hours around
    it fit together. The first and the last hour have a neighbour on one side
    only, and the total of all later hours hangs on them. One that is far from
    its neighbour stays only when the meter reading says the same; in doubt
    it goes, which costs an hour instead of shifting every sum.
    """
    steps = sorted(step for a, b in pairwise(rows) if (step := abs(b["sum"] - a["sum"])) > 0)
    if not steps:
        return rows
    # of one or two steps nobody can say which is usual
    usual = steps[len(steps) // 2] if len(steps) > 2 else 0.0
    out = rows[:1]
    for row, after in pairwise(rows[1:]):
        there, back = row["sum"] - out[-1]["sum"], after["sum"] - row["sum"]
        if there * back < 0 and min(abs(there), abs(back)) > SPIKE * max(
            usual, abs(after["sum"] - out[-1]["sum"])
        ):
            continue
        out.append(row)
    out.append(rows[-1])

    def off(a: Hour, b: Hour) -> bool:
        step = abs(b["sum"] - a["sum"]) / max((b["start"] - a["start"]) / HOUR, 1)
        backed = _backed(a, b)
        # a reading that says otherwise makes a smaller jump suspicious
        return not backed and step > usual * (SPIKE if backed is None else 2)

    first, end = 0, len(out)
    while end - first > 1 and off(out[end - 2], out[end - 1]):
        end -= 1
    while end - first > 1 and off(out[first], out[first + 1]):
        first += 1
    return out[first:end]
