"""Bring the long-term statistics of a damaged database copy back.

After damage Home Assistant starts an empty database and leaves the old one as
``home-assistant_v2.db.corrupt.<time>``: the graphs and the Energy dashboard
begin anew. salvage.py reads what is left of the hours in that copy; here they
go in front of the hours the database has now.

Only for statistics that exist now with the same unit and kind, and only hours
before the first one they have: no value of today is replaced. What the copy
knows beyond that is counted and named, not written.

A meter's sum started again at 0 in the new database. The sums of now are
raised by the total of the copy plus what the meter counted in between (its
reading then and now), so no graph has a jump where the two meet. When the
reading says more than the meter ever used in that time, it is another device
or was reset: then nothing is made up for the time in between.

The rows keep the time they were first written, so they do not look imported.

Each statistic is one transaction on the recorder thread; between two of them
Home Assistant records as usual. Nothing is deleted, so there is no backup:
the undo file lists, before the first write, what each statistic is to get.
Which ones got it, and as which rows, is saved with the activity after each
statistic (``written``; ``open`` is the one being written, should Home
Assistant stop right then). Undo deletes only these rows and lowers the sums
of only these statistics: hours imported meanwhile or brought by another run
stay.
"""

from __future__ import annotations

import asyncio
import contextlib
from copy import deepcopy
from itertools import pairwise
import logging
from pathlib import Path
import secrets
import threading
import time
from typing import TYPE_CHECKING, Any, NotRequired, TypedDict

from homeassistant.core import CALLBACK_TYPE, CoreState, HassJob, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.event import async_call_later
from homeassistant.util import dt as dt_util
from sqlalchemy import column, table, text
from sqlalchemy.orm import Session

from . import database, files, safety, salvage, undo
from . import usage as usage_mod
from .const import CARRY_TS
from .errors import raise_if_busy
from .recorder_tasks import async_run_on_recorder
from .statistics_age import DAYS_PER_MONTH, Status

if TYPE_CHECKING:
    from .coordinator import StorageCoordinator

_LOGGER = logging.getLogger(__name__)

ACTION = "statistics_rescued"
HOG = "corrupt_databases"
MARKER = ".corrupt."
WORK_DIR = ".storage/storage_manager/rescue"
HOUR = 3600
# a row with its two indexes, generously
ROW_BYTES = 200
# a total this many times the largest use of an hour is not the use of one hour
UNEXPLAINED = 20
# what was read is thrown away when nobody goes on with it
KEEP_SCAN = 3600
# hours of now that show how much a meter uses
FIRST_HOURS = 48
CHUNK = 5000
DAY = 86400

_COLUMNS = ("metadata_id", "start_ts", *salvage.KEPT)
_STATISTICS = table("statistics", *(column(name) for name in _COLUMNS))


class Copy(TypedDict):
    """A damaged copy next to the database."""

    name: str
    size: int
    damaged_at: float


class Copies(TypedDict):
    """The damaged copies there are."""

    copies: list[Copy]


class Here(TypedDict):
    """A statistic as it is now."""

    id: int
    unit: str | None
    has_sum: bool
    mean_type: int
    # its first hour; None: it has none yet
    first: float | None
    # the total carried on for hours deleted by age, and its reading
    carry: tuple[float, float | None] | None


class First(TypedDict):
    """The first hour of a meter that has a sum."""

    start_ts: float
    state: float | None
    sum: float
    last_reset_ts: float | None
    # the largest use of an hour of those after it
    most: NotRequired[float]


class Match(TypedDict):
    """A statistic of the copy and the one of now it belongs to."""

    statistic_id: str
    metadata_id: int
    # its id in the copy
    old_id: int
    unit: str | None
    sum: bool
    before: float
    carry: tuple[float, float | None] | None


class Item(Match):
    """What a statistic gets."""

    # taken off the hours of the copy, added to all sums of now (join)
    base: float
    shift: float
    # the first sum of now; None: nothing to fit the hours to
    start_sum: float | None
    # hours left out: their sum is a broken number
    bad: int
    rows: int
    first: float
    last: float


class ShownItem(TypedDict):
    """A statistic in the preview."""

    statistic_id: str
    rows: int
    first: float
    last: float


class Left(TypedDict):
    """Statistics of the copy that stay there, for one reason."""

    count: int
    names: list[str]


class Preview(Copy):
    """What a copy would bring back."""

    id: str
    statistics: int
    hours: int
    meters: int
    energy: int
    first: float | None
    last: float | None
    items: list[ShownItem]
    # what the copy knows and stays there: how many, and which
    left: dict[str, Left]
    lost: int
    open_end: bool
    bad: int
    whole: bool
    need: int
    free: int


class Scan(TypedDict):
    """A copy that was read and waits for the yes."""

    id: str
    copy: Copy
    work: Path
    items: list[Item]
    hours: int
    # what the answer hangs on
    basis: Any
    answer: Preview


class Brought(TypedDict, total=False):
    """What writing the hours did, or why it did not run."""

    blocked: str
    detail: str | None
    # False: it was stopped, reading the copy again brings the rest
    done: bool
    statistics: int
    hours: int
    # no longer what was shown: left as they are
    changed: int
    undo: undo.Saved


class Taken(TypedDict):
    """What Undo took back."""

    removed: int
    # no longer the statistic that got the hours
    changed: int


def work_dir(config_dir: str) -> Path:
    """Where the hours read from a copy wait for the yes."""
    return Path(config_dir) / WORK_DIR


def clear_work(config_dir: str) -> None:
    """Delete what an earlier reading left behind (blocking)."""
    folder = work_dir(config_dir)
    if folder.is_dir() and not folder.is_symlink():
        for path in folder.glob("*.db*"):
            path.unlink(missing_ok=True)


def copies(config_dir: str) -> list[Copy]:
    """The damaged copies next to the database, newest damage first (blocking)."""
    found: list[Copy] = []
    for path in files.matches(config_dir, HOG):
        try:
            info = path.stat()
        except OSError:
            continue
        if not path.is_file():
            continue
        try:
            when = dt_util.parse_datetime(path.name.partition(MARKER)[2])
        except ValueError:  # looks like a date, but is none
            when = None
        damaged = dt_util.as_utc(when).timestamp() if when is not None else info.st_mtime
        found.append({"name": path.name, "size": info.st_size, "damaged_at": damaged})
    return sorted(found, key=lambda c: -c["damaged_at"])


def _now(session: Session) -> dict[str, Here]:
    """The statistics of entities as they are now, each with its first hour."""
    out: dict[str, Here] = {}
    for row in session.execute(
        text(
            "SELECT id, statistic_id, unit_of_measurement, has_sum, mean_type "
            "FROM statistics_meta WHERE source = 'recorder'"
        )
    ).mappings():
        out[str(row["statistic_id"])] = {
            "id": int(row["id"]),
            "unit": row["unit_of_measurement"],
            "has_sum": bool(row["has_sum"]),
            "mean_type": int(row["mean_type"] or 0),
            "first": None,
            "carry": None,
        }
    by_id = {item["id"]: item for item in out.values()}
    for metadata_id, first in session.execute(
        text(
            "SELECT metadata_id, MIN(start_ts) FROM statistics "
            "WHERE start_ts > :carry GROUP BY metadata_id"
        ),
        {"carry": CARRY_TS},
    ):
        if metadata_id in by_id and first is not None:
            by_id[metadata_id]["first"] = float(first)
    for metadata_id, total, state in session.execute(
        text("SELECT metadata_id, sum, state FROM statistics WHERE start_ts = :carry"),
        {"carry": CARRY_TS},
    ):
        if metadata_id in by_id and total is not None:
            by_id[metadata_id]["carry"] = (float(total), state)
    return out


def _first_sum(session: Session, metadata_id: int) -> First | None:
    """The first hour of a meter that has a sum, and the largest use of those after it."""
    rows = (
        session.execute(
            text(
                "SELECT start_ts, state, sum, last_reset_ts FROM statistics "
                "WHERE metadata_id = :m AND sum IS NOT NULL AND start_ts > :carry "
                "ORDER BY start_ts LIMIT :hours"
            ),
            {"m": metadata_id, "carry": CARRY_TS, "hours": FIRST_HOURS},
        )
        .mappings()
        .all()
    )
    if not rows:
        return None
    return {
        "start_ts": rows[0]["start_ts"],
        "state": rows[0]["state"],
        "sum": rows[0]["sum"],
        "last_reset_ts": rows[0]["last_reset_ts"],
        "most": _most([(float(r["start_ts"]), float(r["sum"])) for r in rows]),
    }


def _most(sums: list[tuple[float, float]]) -> float:
    """The largest use of an hour in ``(start, sum)``."""
    return max(
        (abs(b[1] - a[1]) / max((b[0] - a[0]) / HOUR, 1) for a, b in pairwise(sums)), default=0.0
    )


def join(
    rows: list[salvage.Hour], first: First, falls: bool, carried: float = 0.0
) -> tuple[float, float]:
    """How the sums of the copy and of now fit together: ``(base, shift)``.

    ``base`` is taken off the hours of the copy (its first ones are lost: the
    sum would start with a jump from 0), ``shift`` is added to all sums of
    now. ``falls``: the meter may count backwards (state class ``total``).
    ``carried``: the total before the first hour of now, of hours deleted by age.
    """
    most = _most([(r["start"], r["sum"]) for r in rows])
    base = rows[0]["sum"] if abs(rows[0]["sum"]) > most else 0.0
    last = rows[-1]
    hours = (first["start_ts"] - last["start"]) / HOUR
    possible = most * hours
    use = float(first["sum"]) - carried
    if not carried and abs(use) > max(most, first.get("most", 0.0)) * max(hours, UNEXPLAINED):
        # hours before it were deleted elsewhere: the whole total is not the
        # use of one hour, and would stand in the graphs as a jump. A first
        # hour that only used more than any in a short copy keeps its use. A
        # meter with no use in the copy nor now has nothing to compare with
        use = 0.0
    if (
        last["state"] is not None
        and first["state"] is not None
        and last["last_reset_ts"] == first["last_reset_ts"]
    ):
        counted = float(first["state"]) - last["state"]
        # a meter with the same use every hour is equal but for the rounding
        slack = 1e-9 * max(abs(first["state"]), abs(last["state"]), 1.0)
        if (counted >= 0 or falls) and abs(counted) <= possible + slack:
            use = counted
    return base, last["sum"] - base + use - float(first["sum"])


class Rescue:
    """Reads a damaged copy, shows what is in it and brings it back."""

    def __init__(self, coordinator: StorageCoordinator) -> None:
        self._c = coordinator
        self._stop = threading.Event()
        self._reading: tuple[str, asyncio.Task[Preview]] | None = None
        self._scan: Scan | None = None
        self._forget: CALLBACK_TYPE | None = None

    # ---- reading ---------------------------------------------------------

    async def async_copies(self) -> Copies:
        """The damaged copies there are."""
        found = await self._c.hass.async_add_executor_job(copies, self._c.hass.config.config_dir)
        return {"copies": found}

    def _now_reading(self) -> tuple[str, asyncio.Task[Preview]] | None:
        """The copy being read; one whose answer is there no longer counts."""
        return None if self._reading is None or self._reading[1].done() else self._reading

    def status(self) -> dict[str, str | None]:
        """Which copy is being read, or was read and waits for a yes."""
        reading = self._now_reading()
        return {
            "reading": reading[0] if reading is not None else None,
            "read": self._scan["copy"]["name"] if self._scan is not None else None,
        }

    async def async_preview(self, name: str) -> Preview:
        """Read a copy and say what it would bring back. Changes nothing.

        Reading a large file takes minutes. Who asks again meanwhile (the panel
        after a lost connection) gets the answer of the same reading, and who
        asks later the one that was read, while nothing changed that it hangs on.
        """
        if self._c.hass.state is not CoreState.running:
            raise HomeAssistantError("rescue_not_ready")
        if (reading := self._now_reading()) is not None:
            running, task = reading
            if running != name:
                raise HomeAssistantError("rescue_reading")
            return await asyncio.shield(task)
        raise_if_busy(self._c.lock)
        task = self._c.hass.async_create_background_task(
            self._async_read(name), "storage_manager_rescue_read"
        )
        self._reading = (name, task)

        @callback
        def ended(done: asyncio.Task[Preview]) -> None:
            if self._reading is not None and self._reading[1] is done:
                self._reading = None
            if not done.cancelled():
                done.exception()  # seen, also when nobody waits for it any more
            self._c.notify()

        task.add_done_callback(ended)
        self._c.notify()  # the panel shows it, also after the page was left
        return await asyncio.shield(task)

    async def _async_read(self, name: str) -> Preview:
        hass = self._c.hass
        config_dir = hass.config.config_dir
        copy = next((c for c in (await self.async_copies())["copies"] if c["name"] == name), None)
        if copy is None:
            raise HomeAssistantError("rescue_gone")
        if not (await self._c.async_schema())["ok"]:
            raise HomeAssistantError("schema_unknown")
        work = work_dir(config_dir) / f"{secrets.token_hex(8)}.db"
        now = await database.async_read(hass, _now)
        since, energy, limits = await self._async_since()
        basis = deepcopy((copy, now, energy, limits, self._c.store.data.renamed))
        if self._scan is not None and self._scan["basis"] == basis:
            self._keep()
            return {**self._scan["answer"], "free": int(self._c.data["disk"]["free"])}
        await self.async_forget()
        self._stop.clear()
        path = Path(config_dir) / name
        try:
            known = await hass.async_add_executor_job(salvage.read_meta, path)
            wanted, matches, left = self._match(known, now, since, copy["damaged_at"])
            found = await hass.async_add_executor_job(
                salvage.collect, path, work, wanted, self._stop, safety.MIN_FREE
            )
        except salvage.SalvageError as err:
            _LOGGER.warning("%s could not be read: %s", name, err)
            raise HomeAssistantError(f"rescue_{err.reason}") from err
        firsts = await database.async_read(
            hass,
            lambda s: {
                i["metadata_id"]: _first_sum(s, i["metadata_id"]) for i in matches if i["sum"]
            },
        )
        falls = {
            s.entity_id
            for s in hass.states.async_all("sensor")
            if s.attributes.get("state_class") == "total"
        }
        try:
            items = await hass.async_add_executor_job(self._measure, work, matches, firsts, falls)
        except salvage.SalvageError as err:
            raise HomeAssistantError(f"rescue_{err.reason}") from err
        items.sort(key=lambda i: (i["statistic_id"] not in energy, -i["rows"], i["statistic_id"]))
        hours = sum(i["rows"] for i in items)
        scan_id = work.stem
        need = self._space(hours)
        answer: Preview = {
            "id": scan_id,
            **copy,
            "statistics": len(items),
            "hours": hours,
            "meters": sum(i["sum"] for i in items),
            "energy": sum(i["statistic_id"] in energy for i in items),
            "first": min((i["first"] for i in items), default=None),
            "last": max((i["last"] for i in items), default=None),
            "items": [
                {
                    "statistic_id": i["statistic_id"],
                    "rows": i["rows"],
                    "first": i["first"],
                    "last": i["last"],
                }
                for i in items
            ],
            "left": {k: {"count": len(v), "names": sorted(v)} for k, v in left.items() if v},
            "lost": found["lost"],
            "open_end": found["open_end"],
            "bad": found["bad"] + sum(i["bad"] for i in items),
            "whole": found["whole"],
            "need": need,
            "free": int(self._c.data["disk"]["free"]),
        }
        self._scan = {
            "id": scan_id,
            "copy": copy,
            "work": work,
            "items": items,
            "hours": hours,
            "basis": basis,
            "answer": answer,
        }
        self._keep()
        return answer

    def _keep(self) -> None:
        """What was read stays for an hour from now."""
        if self._forget is not None:
            self._forget()
        self._forget = async_call_later(
            self._c.hass, KEEP_SCAN, HassJob(self._async_expire, cancel_on_shutdown=True)
        )

    def _space(self, hours: int) -> int:
        """Room the hours need on this disk (none when the database is on a server)."""
        if database.on_server(self._c.hass):
            return 0
        return int(hours * ROW_BYTES + safety.MIN_FREE)

    async def _async_since(self) -> tuple[Any, set[str], Status | None]:
        """From when on each statistic is kept: older hours would only go again.

        Also the Energy dashboard's statistics and the limits this follows.
        """
        status = self._c.statistics_age.status()
        try:
            energy = await usage_mod.async_energy_statistics(self._c.hass)
        except Exception:  # noqa: BLE001 - without it nothing is left out for its age
            _LOGGER.debug("Energy dashboard statistics not readable", exc_info=True)
            return (lambda _sid: 0.0), set(), None
        forever = set(status["forever"])
        now = time.time()

        def since(statistic_id: str) -> float:
            months = status["energy_months" if statistic_id in energy else "stats_months"]
            if not status["active"] or months is None or statistic_id in forever:
                return 0.0
            return float(now - months * DAYS_PER_MONTH * DAY)

        return since, energy, status

    def _match(
        self, known: dict[int, salvage.Meta], now: dict[str, Here], since: Any, damaged_at: float
    ) -> tuple[dict[int, tuple[float, float, bool]], list[Match], dict[str, list[str]]]:
        """Which statistic of the copy belongs to which one of now."""
        wanted: dict[int, tuple[float, float, bool]] = {}
        items: list[Match] = []
        left: dict[str, list[str]] = {"missing": [], "unit": [], "new": [], "external": []}
        taken: set[str] = set()
        for old_id, meta in known.items():
            old_name = meta["statistic_id"]
            if ":" in old_name:
                # its integration writes it with sums of its own
                left["external"].append(old_name)
                continue
            name = undo.follow(self._c.store.data.renamed, old_name, damaged_at)
            here = now.get(name)
            if here is None or name in taken:
                left["missing"].append(old_name)
            elif (meta["unit_of_measurement"], meta["has_sum"], meta["mean_type"]) != (
                here["unit"],
                here["has_sum"],
                here["mean_type"],
            ):
                left["unit"].append(old_name)
            elif here["first"] is None:
                left["new"].append(old_name)
            else:
                taken.add(name)
                wanted[old_id] = (since(name), here["first"], meta["has_sum"])
                items.append(
                    {
                        "statistic_id": name,
                        "metadata_id": here["id"],
                        "old_id": old_id,
                        "unit": here["unit"],
                        "sum": here["has_sum"],
                        "before": here["first"],
                        "carry": here["carry"],
                    }
                )
        return wanted, items, left

    def _measure(
        self,
        work: Path,
        matches: list[Match],
        firsts: dict[int, First | None],
        falls: set[str],
    ) -> list[Item]:
        """What each statistic gets, and how its sums fit together (blocking)."""
        out: list[Item] = []
        for match in matches:
            if self._stop.is_set():
                raise salvage.SalvageError("stopped")
            item: Item = {
                **match,
                "base": 0.0,
                "shift": 0.0,
                "start_sum": None,
                "bad": 0,
                "rows": 0,
                "first": 0.0,
                "last": 0.0,
            }
            if match["sum"]:
                raw = salvage.hours(work, match["old_id"])
                rows = salvage.without_spikes(raw)
                if not rows:
                    continue
                first = firsts.get(match["metadata_id"])
                if first is not None:
                    item["base"], item["shift"] = join(
                        rows,
                        first,
                        match["statistic_id"] in falls,
                        match["carry"][0] if match["carry"] else 0.0,
                    )
                    item["start_sum"] = float(first["sum"])
                item["bad"] = len(raw) - len(rows)
                item["rows"] = len(rows)
                item["first"], item["last"] = rows[0]["start"], rows[-1]["start"]
            else:
                count, first_at, last_at = salvage.span(work, match["old_id"])
                if first_at is None or last_at is None:
                    continue
                item["rows"], item["first"], item["last"] = count, first_at, last_at
            out.append(item)
        return out

    async def _async_expire(self, _now: Any) -> None:
        self._forget = None
        if self._c.lock.locked():
            # not while its hours may be being written: an hour later again
            self._keep()
            return
        await self.async_forget()
        self._c.notify()

    async def async_forget(self) -> None:
        """Throw away what was read from a copy."""
        self._scan = None
        if self._forget is not None:
            self._forget()
            self._forget = None
        await self._c.hass.async_add_executor_job(clear_work, self._c.hass.config.config_dir)

    async def async_close(self) -> None:
        """The entry unloads, no hours are being written any more."""
        if self._reading is not None:
            with contextlib.suppress(HomeAssistantError):  # it was told to stop
                await asyncio.shield(self._reading[1])
        await self.async_forget()

    def stop(self) -> None:
        """Home Assistant stops or the entry unloads: end after the current step."""
        self._stop.set()

    # ---- writing ---------------------------------------------------------

    async def async_bring(self, scan_id: str) -> Brought:
        """Write the hours the preview ``scan_id`` showed."""
        scan = self._scan
        if scan is None or scan["id"] != scan_id or self._now_reading() is not None:
            raise HomeAssistantError("rescue_expired")
        if not scan["items"]:
            raise HomeAssistantError("rescue_nothing")
        raise_if_busy(self._c.lock)
        async with self._c.lock:
            self._stop.clear()
            try:
                try:
                    await self._c.async_safety(skip_backup=True, backup_needed=False)
                except safety.SafetyError as err:
                    return {"blocked": err.reason, "detail": err.detail}
                need = self._space(scan["hours"])
                if int(self._c.data["disk"]["free"]) < need:
                    return {"blocked": "no_space", "detail": str(need)}
                result = await self._async_write(scan)
            finally:
                self._c.set_busy(None)
        await self.async_forget()
        self._c.schedule_reanalysis()
        await self._c.async_refresh()
        return result

    async def _async_write(self, scan: Scan) -> Brought:
        hass = self._c.hass
        self._c.set_busy("rescue")
        undo_id = undo.new_id()
        path = undo.path_for(hass.config.config_dir, undo_id)
        rescued: list[undo.RescuedHours] = [
            {
                "statistic_id": i["statistic_id"],
                "metadata_id": i["metadata_id"],
                "unit": i["unit"],
                "rows": i["rows"],
                "first": i["first"],
                "last": i["last"],
                "before": i["before"],
                "shift": i["shift"],
                "carry": i["carry"],
            }
            for i in scan["items"]
        ]
        spec = undo.Spec(rescued=rescued)
        info = await database.async_read(hass, lambda s: undo.export(s, path, spec))
        done = {"statistics": 0, "hours": 0, "changed": 0}
        written: dict[str, list[int]] = {}
        note: dict[str, Any] = {
            **done,
            "written": written,
            "open": None,
            # whose sums it raises: these can only be undone newest first
            "shifted": [i["statistic_id"] for i in scan["items"] if i["shift"]],
            "copy": scan["copy"]["name"],
            "undo": {"id": undo_id, "bytes": info["bytes"], "rows": info["rows"]},
        }
        await self._c.store.async_mark_running(ACTION, note)
        failed: str | None = "stopped"
        try:
            for item in scan["items"]:
                if self._stop.is_set():
                    break
                rows = await hass.async_add_executor_job(self._rows, scan["work"], item)
                note["open"] = item["metadata_id"]
                await self._c.store.async_mark_running(ACTION, note)
                ids = await self._async_one(item, rows)
                if ids is not None:
                    written[str(item["metadata_id"])] = ids
                    done["statistics"] += 1
                    done["hours"] += len(rows)
                else:
                    done["changed"] += 1
                note.update(done, open=None)
            else:
                failed = None
        except Exception as err:
            failed = str(err)[:200] or type(err).__name__
            raise
        finally:
            # also when it was cut short: what is written stays, with its Undo,
            # and reading the copy again brings the rest
            self._c.store.data.running = None
            self._c.store.log(ACTION, 0, {**note, **({"failed": failed} if failed else {})})
        return {
            "done": failed is None,
            "statistics": done["statistics"],
            "hours": done["hours"],
            "changed": done["changed"],
            "undo": note["undo"],
        }

    @staticmethod
    def _rows(work: Path, item: Item) -> list[dict[str, Any]]:
        """The rows of one statistic as they go into the database (blocking)."""
        hours = salvage.hours(work, item["old_id"])
        if item["sum"]:
            hours = salvage.without_spikes(hours)
        rows = []
        for hour in hours:
            row: dict[str, Any] = {
                **hour,
                "metadata_id": item["metadata_id"],
                "start_ts": hour["start"],
            }
            del row["start"]
            if item["base"]:
                row["sum"] -= item["base"]
            rows.append(row)
        return rows

    async def _async_one(self, item: Item, rows: list[dict[str, Any]]) -> list[int] | None:
        """Write one statistic, all of it or nothing: the first and last id of its new rows.

        None when it is no longer what was shown.
        """
        out: list[list[int] | None] = []

        def write(session: Session) -> list[int] | None:
            here = session.execute(
                text(
                    "SELECT m.statistic_id, m.unit_of_measurement, MIN(s.start_ts) "
                    "FROM statistics_meta m JOIN statistics s ON s.metadata_id = m.id "
                    "WHERE m.id = :m AND s.start_ts > :carry "
                    "GROUP BY m.statistic_id, m.unit_of_measurement"
                ),
                {"m": item["metadata_id"], "carry": CARRY_TS},
            ).first()
            if here is None or tuple(here) != (item["statistic_id"], item["unit"], item["before"]):
                return None
            if item["start_sum"] is not None:
                first = _first_sum(session, item["metadata_id"])
                if first is None or abs(float(first["sum"]) - item["start_sum"]) > 1e-6:
                    return None
            if item["shift"]:
                _raise_sums(session, item["metadata_id"], item["before"], item["shift"])
            # the hours come before the first one now: no total is carried on to it any more
            database.drop_carried_total(session, item["metadata_id"])
            for i in range(0, len(rows), CHUNK):
                session.execute(_STATISTICS.insert(), rows[i : i + CHUNK])
            # nothing was before the first hour of now: all rows there are new
            ids = session.execute(
                text(
                    "SELECT MIN(id), MAX(id) FROM statistics "
                    "WHERE metadata_id = :m AND start_ts < :before"
                ),
                {"m": item["metadata_id"], "before": item["before"]},
            ).one()
            return [int(ids[0]), int(ids[1])]

        def job(instance: Any) -> None:
            out.append(database.run_write(instance, write))

        if not await async_run_on_recorder(self._c.hass, job):  # pragma: no cover
            raise HomeAssistantError("rescue_unavailable")
        return out[-1]

    # ---- undo ------------------------------------------------------------

    async def async_revert(
        self, items: list[undo.RescuedHours], since: float, details: dict[str, Any]
    ) -> Taken:
        """Delete the rows a rescue wrote and lower the sums again.

        ``details`` is its entry in the activity. What was taken back is taken
        off it at once: doing this twice changes nothing, also when the hours
        were brought back once more in between.
        """
        result: Taken = {"removed": 0, "changed": 0}
        written = details.get("written") or {}
        for item in items:
            key = str(item["metadata_id"])
            ids = written.get(key)
            if ids is None and (
                details.get("open") != item["metadata_id"] or self._by_another(key, details)
            ):
                continue  # this run did not get to it, or left it as it was
            name = undo.follow(self._c.store.data.renamed, str(item["statistic_id"]), since)
            out: list[int | None] = []

            def job(
                instance: Any,
                item: undo.RescuedHours = item,
                name: str = name,
                ids: list[int] | None = ids,
                out: list[int | None] = out,
            ) -> None:
                out.append(database.run_write(instance, lambda s: _take_back(s, item, name, ids)))

            if not await async_run_on_recorder(self._c.hass, job):  # pragma: no cover
                raise HomeAssistantError("undo_unavailable")
            if out[-1] is None:
                pass  # the whole statistic was deleted, and the raised sums with it
            elif out[-1]:
                result["removed"] += out[-1]
            elif ids is not None:
                result["changed"] += 1
                continue
            written.pop(key, None)
            if ids is None:
                details["open"] = None
            await self._c.store.async_save()
        return result

    def _by_another(self, key: str, details: dict[str, Any]) -> bool:
        """Whether another run is known to have written this statistic."""
        data = self._c.store.data
        return any(
            key in (other.get("written") or {})
            for entry in (*data.history, *data.undo_meta.values())
            if (other := entry.get("details") or {}).get("undo") != details.get("undo")
        )


def _raise_sums(session: Session, metadata_id: int, start: float, by: float) -> None:
    for name in ("statistics", "statistics_short_term"):
        session.execute(
            text(
                f"UPDATE {name} SET sum = sum + :by "  # noqa: S608 - fixed names
                "WHERE metadata_id = :m AND start_ts >= :start AND sum IS NOT NULL"
            ),
            {"by": by, "m": metadata_id, "start": start},
        )


def _carry_as_before(session: Session, item: undo.RescuedHours) -> None:
    """The total carried on before the rescue; one that is there now is of hours taken back."""
    left = session.execute(
        text(
            "SELECT 1 FROM statistics "
            "WHERE metadata_id = :m AND start_ts > :carry AND start_ts < :before LIMIT 1"
        ),
        {"m": item["metadata_id"], "carry": CARRY_TS, "before": item["before"]},
    ).first()
    if left is not None:
        return  # hours imported meanwhile are in front
    database.drop_carried_total(session, item["metadata_id"])
    if carry := item.get("carry"):
        database.carry_total(session, item["metadata_id"], *carry)


def _hours(session: Session, where: str, span: dict[str, Any]) -> tuple[Any, ...]:
    """How many hours there are, the first and the last."""
    return tuple(
        session.execute(
            text(f"SELECT COUNT(*), MIN(start_ts), MAX(start_ts) FROM statistics {where}"),  # noqa: S608 - fixed text
            span,
        ).one()
    )


def _take_back(
    session: Session, item: undo.RescuedHours, name: str, ids: list[int] | None
) -> int | None:
    """Rows deleted; 0 when they are gone or the statistic is no longer the one that got them.

    None: the statistic was deleted.

    Without ``ids`` Home Assistant stopped while this statistic was written:
    its rows are there only when exactly the announced hours are.
    """
    here = session.execute(
        text("SELECT statistic_id, unit_of_measurement FROM statistics_meta WHERE id = :m"),
        {"m": item["metadata_id"]},
    ).first()
    if here is None:
        return None
    if tuple(here) != (name, item["unit"]):
        return 0
    span = {"m": item["metadata_id"], "first": item["first"], "before": item["before"]}
    where = "WHERE metadata_id = :m AND start_ts >= :first AND start_ts < :before"
    found = _hours(session, where, span)
    if found != (item["rows"], item["first"], item["last"]):
        if ids is None:
            return 0
        where += " AND id >= :low AND id <= :high"
        span |= {"low": ids[0], "high": ids[1]}
        known = _hours(session, where, span)[0]
        if known < item["rows"] and known < found[0]:
            # some were deleted and came back with another id: which of the
            # hours left are the rescue's can no longer be told
            return 0
    gone = session.execute(text(f"DELETE FROM statistics {where}"), span)  # noqa: S608 - fixed text
    removed = int(getattr(gone, "rowcount", 0) or 0)
    if removed and item["shift"]:
        _raise_sums(session, item["metadata_id"], item["before"], -item["shift"])
    if removed:
        _carry_as_before(session, item)
    return removed
