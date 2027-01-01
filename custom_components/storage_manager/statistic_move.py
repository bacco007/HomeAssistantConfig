"""Move the long-term statistic of a sensor that is gone to its successor.

After a device is replaced, the new sensor starts a statistic of its own and
the old one stays behind under the old name: the energy dashboard loses the
years before the swap. Instead of deleting the old statistic, it can go to
the successor:

- the successor has no statistic yet: the old statistic is renamed;
- it has one: the old hours are put in front of the new ones. This needs the
  same unit, the same kind of statistic and no hour both have.

A meter (a statistic with a sum) runs on without a drop. Home Assistant
continues a sum from the newest 5-minute row of the statistic. With a
successor that has rows of its own, its sums are raised by the last old sum.
Without, a 5-minute row is added that carries the last old sum with the
successor's current reading, so the next compile continues from there.

What is checked first: the old statistic belongs to no entity Home Assistant
knows and has not been written for a day (a YAML sensor whose integration did
not load yet is not taken for gone), and the successor is a sensor with a
state class of the same kind and unit.

Before writing, the safety chain runs and the rows of both statistics are
written to an undo file. Undo puts the old hours back under the old name,
removes the added 5-minute row and takes the raise off the new sums, also
those compiled since. It is refused when the successor's statistic is no
longer the one the move wrote to.
"""

from __future__ import annotations

from difflib import SequenceMatcher
import importlib
import logging
import math
from pathlib import Path
import time
from typing import TYPE_CHECKING, Any, NotRequired, TypedDict

from homeassistant.core import CoreState, HomeAssistant, State, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.util import dt as dt_util
from sqlalchemy import text
from sqlalchemy.orm import Session

from . import database, safety, undo
from . import usage as usage_mod
from .const import CARRY_TS
from .errors import raise_if_busy
from .recorder_tasks import async_run_on_recorder
from .store import LogEntry

if TYPE_CHECKING:
    from .coordinator import StorageCoordinator

_LOGGER = logging.getLogger(__name__)

RENAME = "rename"
MERGE = "merge"
LONG = "statistics"
SHORT = "statistics_short_term"
TABLES = (LONG, SHORT)
PERIOD = {LONG: 3600, SHORT: 300}
SUCCESSORS_SHOWN = 30
ACTION = "statistic_moved"
# the old statistic must not have been written for this long
QUIET = 86400
# the added 5-minute row lies two periods back: Home Assistant compiled
# that period already, so its own next row cannot collide with it
CONTINUITY_BACK = 600
METER_CLASSES = ("total", "total_increasing")
MEAN_CLASSES = ("measurement", "measurement_angle")


class Span(TypedDict):
    """The rows of a statistic in one table."""

    rows: int
    first: float | None
    last: float | None


class Kind(TypedDict):
    """What a successor must have in common with it."""

    unit: str | None
    has_sum: bool


class Side(Kind):
    """One of the two statistics."""

    mean_type: int | None
    source: str | None
    # the hours, and the 5-minute rows
    rows: int
    short_rows: int
    first: float | None
    last: float | None
    # when its newest row ends
    written: float | None
    spans: dict[str, Span]


class Target(TypedDict):
    """The successor's current state."""

    unit: str | None
    state_class: str | None
    reading: float | None
    last_reset_ts: float | None


class Continuity(TypedDict):
    """The 5-minute row that carries the total on."""

    start: float
    sum: float
    state: float | None
    last_reset_ts: float | None


class Plan(TypedDict):
    """What a move would do; where it stops at a block, the rest is missing."""

    statistic_id: str
    target: str
    # why it cannot run
    blocked: str | None
    # the successor's total carried on for deleted hours, and its reading
    carry: tuple[float, float | None] | None
    old: NotRequired[Side]
    # None: the successor has no statistic yet
    new: NotRequired[Side | None]
    mode: NotRequired[str]
    # what the successor's sums are raised by
    adjustment: NotRequired[float]
    # where each table splits between old and new
    split: NotRequired[dict[str, float]]
    continuity: NotRequired[Continuity | None]


class Done(Plan):
    """A move that was written."""

    # the old statistic's row in statistics_meta, without its id
    meta: dict[str, Any]
    old_metadata_id: int
    target_metadata_id: int


class Moved(TypedDict):
    """What Undo needs to move a statistic back."""

    statistic_id: str
    target: str
    mode: str
    split: dict[str, float]
    adjustment: float
    # a list, read from the activity; missing in entries of older versions
    carry: NotRequired[tuple[float, float | None] | None]
    meta: dict[str, Any]
    continuity: Continuity | None
    target_metadata_id: int


class Back(TypedDict):
    """Rows moved back per table, and the statistics concerned."""

    statistics: int
    statistics_short_term: int
    metadata_ids: list[int]


class Successor(TypedDict):
    """A sensor that could take a statistic."""

    entity_id: str
    name: str
    # how similar the names are, 0 to 1
    score: float


class Successors(TypedDict):
    """The sensors that could take a statistic, most similar name first."""

    statistic_id: str
    unit: str | None
    items: list[Successor]


class Preview(Plan):
    """A move as the panel shows it, and what came of it."""

    # the Energy dashboard uses the old statistic
    energy: bool
    detail: NotRequired[str | None]
    done: NotRequired[bool]
    undo: NotRequired[undo.Saved | None]


def _meta(session: Session, statistic_id: str) -> dict[str, Any] | None:
    row = (
        session.execute(
            text("SELECT * FROM statistics_meta WHERE statistic_id = :sid"), {"sid": statistic_id}
        )
        .mappings()
        .first()
    )
    return dict(row) if row is not None else None


def _span(session: Session, table: str, metadata_id: int) -> Span:
    """Its rows; a total carried on (database.py) is none."""
    row = session.execute(
        text(
            f"SELECT COUNT(*), MIN(start_ts), MAX(start_ts) FROM {table} "  # noqa: S608 - fixed names
            "WHERE metadata_id = :m AND start_ts > :carry"
        ),
        {"m": metadata_id, "carry": CARRY_TS},
    ).first()
    count, first, last = row if row is not None else (0, None, None)
    return {"rows": int(count or 0), "first": first, "last": last}


def _newest_sum(session: Session, metadata_id: int) -> float:
    """The sum of the row that ends last, of both tables (an hour may not be compiled yet)."""
    best: tuple[float, float] | None = None
    for table in TABLES:
        row = session.execute(
            text(
                f"SELECT start_ts, sum FROM {table} "  # noqa: S608 - fixed names
                "WHERE metadata_id = :m AND sum IS NOT NULL ORDER BY start_ts DESC LIMIT 1"
            ),
            {"m": metadata_id},
        ).first()
        if row is not None:
            end = float(row[0]) + PERIOD[table]
            if best is None or end > best[0]:
                best = (end, float(row[1]))
    return best[1] if best is not None else 0.0


def _side(session: Session, meta: dict[str, Any]) -> Side:
    spans = {table: _span(session, table, int(meta["id"])) for table in TABLES}
    lasts = [float(s["last"]) + PERIOD[t] for t, s in spans.items() if s["last"] is not None]
    return {
        "unit": meta.get("unit_of_measurement"),
        "has_sum": bool(meta.get("has_sum")),
        "mean_type": meta.get("mean_type", 1 if meta.get("has_mean") else 0),
        "source": meta.get("source"),
        "rows": spans[LONG]["rows"],
        "short_rows": spans[SHORT]["rows"],
        "first": spans[LONG]["first"],
        "last": spans[LONG]["last"],
        "written": max(lasts) if lasts else None,
        "spans": spans,
    }


def target_facts(state: State | None) -> Target | None:
    """What the plan needs to know of the successor's current state."""
    if state is None or state.domain != "sensor":
        return None
    try:
        reading: float | None = float(state.state)
    except ValueError:
        reading = None
    last_reset = state.attributes.get("last_reset")
    reset_ts: float | None = None
    if isinstance(last_reset, str) and (parsed := dt_util.parse_datetime(last_reset)) is not None:
        reset_ts = parsed.timestamp()
    return {
        "unit": state.attributes.get("unit_of_measurement"),
        "state_class": state.attributes.get("state_class"),
        "reading": reading,
        "last_reset_ts": reset_ts,
    }


def _target_fits(old: Kind, target: Target | None) -> bool:
    if target is None or target["unit"] != old["unit"]:
        return False
    if old["has_sum"]:
        return target["state_class"] in METER_CLASSES and target["reading"] is not None
    return target["state_class"] in MEAN_CLASSES


def plan(
    session: Session,
    old_id: str,
    new_id: str,
    now: float,
    target: Target | None,
) -> Plan:
    """What moving old_id to new_id would do, or why it cannot (blocked)."""
    result: Plan = {"statistic_id": old_id, "target": new_id, "blocked": None, "carry": None}
    if new_id == old_id:
        result["blocked"] = "same"
        return result
    old_meta = _meta(session, old_id)
    if old_meta is None:
        result["blocked"] = "missing"
        return result
    old = _side(session, old_meta)
    result["old"] = old
    new_meta = _meta(session, new_id)
    now_split: dict[str, float] = {
        table: (int(now) // PERIOD[table]) * PERIOD[table] for table in TABLES
    }
    new: Side | None = None
    if new_meta is None:
        result.update({"mode": RENAME, "new": None, "adjustment": 0.0, "split": now_split})
        new_short = 0
    else:
        new = _side(session, new_meta)
        result.update({"mode": MERGE, "new": new})
        same_kind = (old["has_sum"], old["mean_type"], old["source"]) == (
            new["has_sum"],
            new["mean_type"],
            new["source"],
        )
        if old["unit"] != new["unit"]:
            result["blocked"] = "unit"
        elif not same_kind:
            result["blocked"] = "kind"
        # each table splits at the successor's first row, or now when it has none
        split = {
            table: first
            if (first := new["spans"][table]["first"]) is not None
            else now_split[table]
            for table in TABLES
        }
        result["split"] = split
        if result["blocked"] is None and any(
            (last := old["spans"][t]["last"]) is not None and last >= split[t] for t in TABLES
        ):
            result["blocked"] = "overlap"
        new_short = new["short_rows"]
        # successor rows of their own continue from 0 (or from the total carried on for
        # deleted ones, which the old hours take the place of): they rise by the old total
        result["carry"] = database.carried_total(session, int(new_meta["id"]))
        result["adjustment"] = (
            _newest_sum(session, int(old_meta["id"])) - (result["carry"] or (0.0,))[0]
            if old["has_sum"] and (new["rows"] or new_short)
            else 0.0
        )
    if result["blocked"] is None and not _target_fits(old, target):
        result["blocked"] = "target"
    if result["blocked"] is None and old["written"] is not None and old["written"] > now - QUIET:
        result["blocked"] = "recent"
    # a meter whose successor has no 5-minute row of its own: one carries the total on,
    # the successor's newest (raised) sum when it has hours of its own, else the old one
    carried = _newest_sum(session, int(old_meta["id"]))
    if new_meta is not None and new is not None and new["rows"]:
        carried = _newest_sum(session, int(new_meta["id"])) + float(result["adjustment"])
    result["continuity"] = (
        {
            "start": now_split[SHORT] - CONTINUITY_BACK,
            "sum": carried,
            "state": target["reading"] if target else None,
            "last_reset_ts": target["last_reset_ts"] if target else None,
        }
        if old["has_sum"] and not new_short
        else None
    )
    return result


def _insert_continuity(session: Session, metadata_id: int, row: Continuity, now: float) -> None:
    session.execute(
        text(
            "INSERT INTO statistics_short_term "
            "(created_ts, metadata_id, start_ts, state, sum, last_reset_ts) "
            "VALUES (:created, :m, :start, :state, :sum, :reset)"
        ),
        {
            "created": now,
            "m": metadata_id,
            "start": row["start"],
            "state": row["state"],
            "sum": row["sum"],
            "reset": row["last_reset_ts"],
        },
    )


def move(
    session: Session,
    old_id: str,
    new_id: str,
    now: float,
    target: Target | None,
    expect: dict[str, Any] | None = None,
) -> Done:
    """Do the move (on the recorder thread); the plan it followed.

    The plan is made again here, in the same transaction as the writes: when
    it no longer is what was confirmed (``expect``), nothing is written.
    """
    done = plan(session, old_id, new_id, now, target)
    if done["blocked"]:
        raise HomeAssistantError(f"move_{done['blocked']}")
    if expect is not None and not _as_expected(done, expect):
        raise HomeAssistantError("move_changed")
    old_meta = _meta(session, old_id)
    assert old_meta is not None  # noqa: S101 - plan() found it in the same session
    if done["mode"] == RENAME:
        session.execute(
            text("UPDATE statistics_meta SET statistic_id = :new WHERE id = :old"),
            {"new": new_id, "old": old_meta["id"]},
        )
        target_id = int(old_meta["id"])
    else:
        new_meta = _meta(session, new_id)
        assert new_meta is not None  # noqa: S101 - plan() found it in the same session
        target_id = int(new_meta["id"])
        adjustment = float(done["adjustment"])
        if done["old"]["rows"]:
            # its hours take the place of the total carried on; without any it is raised too
            database.drop_carried_total(session, target_id)
        for table in TABLES:
            if adjustment:
                session.execute(
                    text(
                        f"UPDATE {table} SET sum = sum + :adj "  # noqa: S608 - fixed names
                        "WHERE metadata_id = :new AND sum IS NOT NULL"
                    ),
                    {"adj": adjustment, "new": target_id},
                )
            session.execute(
                text(f"UPDATE {table} SET metadata_id = :new WHERE metadata_id = :old"),  # noqa: S608
                {"new": target_id, "old": old_meta["id"]},
            )
        session.execute(
            text("DELETE FROM statistics_meta WHERE id = :old"), {"old": old_meta["id"]}
        )
    if done["continuity"] is not None:
        _insert_continuity(session, target_id, done["continuity"], now)
    return {
        **done,
        "meta": {k: v for k, v in old_meta.items() if k != "id"},
        "old_metadata_id": int(old_meta["id"]),
        "target_metadata_id": target_id,
    }


def _moved(result: Done) -> Moved:
    return {
        "statistic_id": result["statistic_id"],
        "target": result["target"],
        "mode": result["mode"],
        "split": result["split"],
        "adjustment": result["adjustment"],
        "carry": result["carry"],
        "meta": result["meta"],
        "continuity": result["continuity"],
        "target_metadata_id": result["target_metadata_id"],
    }


def _aged(session: Session, metadata_id: int, split: float) -> bool:
    """Whether no hour before ``split`` is left."""
    return (
        session.execute(
            text(
                "SELECT 1 FROM statistics WHERE metadata_id = :m "
                "AND start_ts > :carry AND start_ts < :split LIMIT 1"
            ),
            {"m": metadata_id, "carry": CARRY_TS, "split": split},
        ).first()
        is None
    )


def not_revertible(session: Session, moved: Moved) -> str | None:
    """Why a move cannot be taken back; None when it can."""
    new_meta = _meta(session, moved["target"])
    if new_meta is None or int(new_meta["id"]) != int(moved["target_metadata_id"]):
        # deleted or created anew since: not the statistic the move wrote to
        return "move_undo_changed"
    return "move_undo_taken" if _meta(session, moved["statistic_id"]) is not None else None


def revert(session: Session, moved: Moved) -> Back:
    """Put the old hours back under the old name; take the raise off the new sums."""
    if reason := not_revertible(session, moved):
        raise HomeAssistantError(reason)
    new_meta = _meta(session, moved["target"])
    assert new_meta is not None  # noqa: S101 - checked just now
    target_id = int(new_meta["id"])
    if (row := moved.get("continuity")) is not None:
        session.execute(
            text("DELETE FROM statistics_short_term WHERE metadata_id = :m AND start_ts = :s"),
            {"m": target_id, "s": row["start"]},
        )
    meta = dict(moved["meta"])
    meta["statistic_id"] = moved["statistic_id"]
    names = list(meta)
    session.execute(
        text(
            f"INSERT INTO statistics_meta ({', '.join(names)}) "  # noqa: S608 - names from the row
            f"VALUES ({', '.join(':' + n for n in names)})"
        ),
        meta,
    )
    old_meta = _meta(session, moved["statistic_id"])
    assert old_meta is not None  # noqa: S101 - inserted just now
    back: dict[str, int] = {}
    # what the successor's sums carry of the old meter: the raise of a merge, or else
    # the total the continuity row handed on (rows compiled since continue from it)
    adjustment = float(moved.get("adjustment") or 0.0)
    if not adjustment and (row := moved.get("continuity")) is not None:
        adjustment = float(row.get("sum") or 0.0)
    for table in TABLES:
        split = moved["split"][table]
        # all old hours deleted by age since: the total carried on is the successor's
        aged = table == LONG and _aged(session, target_id, split)
        after = CARRY_TS if aged else 0
        rows = session.execute(
            text(
                f"UPDATE {table} SET metadata_id = :old "  # noqa: S608 - fixed names
                "WHERE metadata_id = :new AND start_ts < :split AND start_ts > :after"
            ),
            {"old": old_meta["id"], "new": target_id, "split": split, "after": after},
        )
        back[table] = int(getattr(rows, "rowcount", 0) or 0)
        if adjustment:
            session.execute(
                text(
                    f"UPDATE {table} SET sum = sum - :adj "  # noqa: S608 - fixed names
                    "WHERE metadata_id = :new AND sum IS NOT NULL"
                ),
                {"adj": adjustment, "new": target_id},
            )
        if table == LONG and not aged and (carry := moved.get("carry")):
            database.carry_total(session, target_id, *carry)
    return {
        "statistics": back[LONG],
        "statistics_short_term": back[SHORT],
        "metadata_ids": [target_id, int(old_meta["id"])],
    }


def cache_api_available() -> bool:
    """Whether the recorder's cache of the newest 5-minute rows can be reached."""
    try:
        statistics = importlib.import_module("homeassistant.components.recorder.statistics")
    except ImportError:  # pragma: no cover - the recorder is a dependency
        return False
    return all(
        callable(getattr(statistics, name, None))
        for name in (
            "get_short_term_statistics_run_cache",
            "cache_latest_short_term_statistic_id_for_metadata_id",
        )
    )


def forget_latest_rows(hass: HomeAssistant, session: Session, metadata_ids: list[int]) -> None:
    """Drop the recorder's cached newest 5-minute row of these statistics, then look it up again.

    Home Assistant keeps the id of each statistic's newest 5-minute row to
    continue its sum. After rows changed their statistic, a cached id can
    belong to another one, and the next 5-minute run fails for every sensor.
    The cache is internal: without it the lookup is left to Home Assistant.
    """
    try:
        statistics = importlib.import_module("homeassistant.components.recorder.statistics")
        cache = statistics.get_short_term_statistics_run_cache(hass)
        latest = getattr(cache, "_latest_id_by_metadata_id", None)
        if isinstance(latest, dict):
            for metadata_id in metadata_ids:
                latest.pop(metadata_id, None)
        for metadata_id in metadata_ids:
            statistics.cache_latest_short_term_statistic_id_for_metadata_id(
                cache, session, metadata_id
            )
    except Exception:  # noqa: BLE001 - recorder internals may change
        _LOGGER.debug("Could not refresh the recorder's 5-minute run cache", exc_info=True)


def _similar(a: str, b: str) -> float:
    return SequenceMatcher(None, a.split(".", 1)[-1], b.split(".", 1)[-1]).ratio()


def _as_expected(done: Plan, expect: dict[str, Any]) -> bool:
    """Whether a plan still is the one confirmed: same mode, same raise of the sums."""
    try:
        wanted = float(expect.get("adjustment") or 0)
    except (TypeError, ValueError):
        return False
    return (
        math.isfinite(wanted)
        and expect.get("mode") == done["mode"]
        and abs(wanted - float(done["adjustment"])) <= 1e-6
    )


# reasons a move does not run; raised as "move_<reason>" inside the recorder job
BLOCK_REASONS = (
    "same",
    "missing",
    "unit",
    "kind",
    "overlap",
    "target",
    "recent",
    "changed",
    "unavailable",
)


def _own_error(err: HomeAssistantError) -> HomeAssistantError:
    """The error a recorder job raised (a code the panel knows), not the wrapper."""
    cause = err.__cause__
    return cause if isinstance(cause, HomeAssistantError) else err


class StatisticMove:
    """Successors for a statistic whose sensor is gone, and the move itself."""

    def __init__(self, coordinator: StorageCoordinator) -> None:
        self._c = coordinator

    async def async_successors(self, statistic_id: str) -> Successors:
        """Sensors that could take the statistic: same unit and kind, most similar name first."""
        hass = self._c.hass
        meta = await database.async_read(hass, lambda s: _meta(s, statistic_id))
        if meta is None:
            raise HomeAssistantError("move_missing")
        old: Kind = {
            "unit": meta.get("unit_of_measurement"),
            "has_sum": bool(meta.get("has_sum")),
        }
        found: list[Successor] = []
        for state in hass.states.async_all("sensor"):
            if state.entity_id == statistic_id or not _target_fits(old, target_facts(state)):
                continue
            found.append(
                {
                    "entity_id": state.entity_id,
                    "name": state.name,
                    "score": round(_similar(statistic_id, state.entity_id), 3),
                }
            )
        found.sort(key=lambda item: (-item["score"], item["entity_id"]))
        return {
            "statistic_id": statistic_id,
            "unit": old["unit"],
            "items": found[:SUCCESSORS_SHOWN],
        }

    async def async_move(
        self,
        statistic_id: str,
        target: str,
        *,
        dry_run: bool = False,
        expect: dict[str, Any] | None = None,
    ) -> Preview:
        """Preview, or move with the safety chain, an undo file and a history entry.

        ``expect`` holds the mode and adjustment the panel showed: if the move
        would now do something else, nothing is written.
        """
        hass = self._c.hass
        if hass.state is not CoreState.running:
            # integrations still loading: their sensors look gone
            raise HomeAssistantError("move_not_ready")
        if statistic_id in self._c.known_entities():
            raise HomeAssistantError("move_not_orphan")
        if not dry_run:
            raise_if_busy(self._c.lock)
        facts = target_facts(hass.states.get(target))
        now = time.time()
        planning: Plan = await database.async_read(
            hass, lambda s: plan(s, statistic_id, target, now, facts)
        )
        # a plan is a preview with one key more
        shown: Any = {**planning, "energy": False}
        preview: Preview = shown
        if not preview["blocked"] and preview.get("mode") != RENAME and not cache_api_available():
            # the hours go to another statistic: without Home Assistant's cache
            # of the newest 5-minute row, its next 5-minute run could fail
            preview["blocked"] = "unavailable"
        try:
            preview["energy"] = statistic_id in await usage_mod.async_energy_statistics(hass)
        except Exception:  # noqa: BLE001 - only a hint in the preview
            _LOGGER.debug("Energy dashboard statistics not readable", exc_info=True)
        if dry_run or preview["blocked"]:
            return preview
        if expect is not None and not _as_expected(preview, expect):
            return {**preview, "blocked": "changed"}
        schema = await self._c.async_schema()
        if not schema["ok"]:
            raise HomeAssistantError("schema_unknown")
        async with self._c.lock:
            self._c.set_busy("move_statistic")
            try:
                planned = self._c.undo.planned(["statistics"])
                try:
                    safety_result = await self._c.async_safety(
                        skip_backup=planned, delete_bytes=0, backup_needed=True
                    )
                except safety.SafetyError as err:
                    return {**preview, "blocked": err.reason, "detail": err.detail}
                undo_info = None
                if planned:
                    spec = undo.Spec(statistics=sorted({statistic_id, target}))
                    try:
                        undo_info = await self._c.undo.async_protect(spec, 0, False, safety_result)
                    except safety.SafetyError as err:
                        # like a failed safety step: explained, nothing moved
                        return {**preview, "blocked": err.reason, "detail": err.detail}
                results: list[Done] = []
                # the entry written when the caller is cut short (Home Assistant
                # stopping): the write may still commit afterwards
                cut: list[LogEntry] = []

                @callback
                def written(done: Done) -> None:
                    # what Undo needs to move back, also when the caller is gone
                    forever = self._c.store.data.stats_forever
                    if statistic_id in forever and target not in forever:
                        # "keep forever" goes along; the old one keeps it for an Undo
                        self._c.store.data.stats_forever = sorted([*forever, target])
                        self._c.renames.remember()
                    for entry in cut:
                        entry["details"]["moved"] = _moved(done)
                        entry["details"]["rows"] = int(done["old"]["rows"])
                    if cut:
                        # saved now: when Home Assistant is stopping, a delayed
                        # save could come after its final write
                        self._c.hass.async_create_task(
                            self._c.store.async_flush(), eager_start=True
                        )

                def job(instance: Any) -> None:
                    def write(session: Session) -> Done:
                        done = move(session, statistic_id, target, time.time(), facts, expect)
                        forget_latest_rows(
                            instance.hass,
                            session,
                            [done["old_metadata_id"], done["target_metadata_id"]],
                        )
                        return done

                    done = database.run_write(instance, write)
                    results.append(done)
                    try:
                        undo.reset_caches(instance)
                    except Exception:
                        # written and committed: the move stands, with its
                        # Undo; only the recorder's caches may be stale
                        _LOGGER.warning("Caches not reset after the move", exc_info=True)
                    instance.hass.loop.call_soon_threadsafe(written, done)

                # a restart in the write keeps the Undo reachable ("interrupted")
                note: dict[str, Any] = {"statistic_id": statistic_id, "target": target}
                if undo_info is not None:
                    note["undo"] = undo_info
                elif made := safety_result["backup"]:
                    note["backup"] = made["name"]
                # old hours come to the target: the sweep must not clear them
                self._c.store.data.stats_off_sweep.pop(target, None)
                await self._c.store.async_mark_running(ACTION, note)
                try:
                    if not await async_run_on_recorder(hass, job):  # pragma: no cover
                        raise HomeAssistantError("move_unavailable")
                except HomeAssistantError as err:
                    await self._c.store.async_clear_running()
                    # nothing was written: the undo file has nothing to undo
                    if undo_info is not None:
                        path = undo.path_for(hass.config.config_dir, undo_info["id"])
                        await hass.async_add_executor_job(Path.unlink, path, True)
                    own = str(_own_error(err))
                    if own.startswith("move_") and own[5:] in BLOCK_REASONS:
                        # changed while the backup ran: what was confirmed does not hold
                        return {**preview, "blocked": own[5:]}
                    raise _own_error(err) from None
                except BaseException as err:
                    # the write may have run (cancelled while Home Assistant
                    # stops, or failed in an unexpected way): logged with its Undo
                    self._c.store.data.running = None
                    self._c.store.log(
                        ACTION, 0, {**note, "failed": str(err)[:200] or type(err).__name__}
                    )
                    cut.append(self._c.store.data.history[-1])
                    if results:
                        written(results[-1])
                    self._c.store.schedule_save()
                    raise
                # cleared with the entry logged below: one write, never neither
                self._c.store.data.running = None
            finally:
                self._c.set_busy(None)
        result = results[-1]
        details: dict[str, Any] = {"moved": _moved(result), "rows": int(result["old"]["rows"])}
        if undo_info is not None:
            details["undo"] = undo_info
        elif made := safety_result["backup"]:
            details["backup"] = made["name"]
        self._c.store.log(ACTION, 0, details)
        self._c.schedule_reanalysis()
        await self._c.async_refresh()
        return {**preview, "done": True, "undo": undo_info}

    async def async_revert(self, entry: LogEntry | None) -> undo.Rows:
        """Undo a move logged in the history, once."""
        details = (entry.get("details") if entry else None) or {}
        if details.get("undone"):
            raise HomeAssistantError("move_undo_done")
        noted: Any = dict(details.get("moved") or {})
        moved: Moved = noted
        back: undo.Rows = {}

        def job(instance: Any) -> None:
            def write(session: Session) -> Back:
                result = revert(session, moved)
                forget_latest_rows(instance.hass, session, result["metadata_ids"])
                return result

            done = database.run_write(instance, write)
            back["statistics"] = done["statistics"]
            back["statistics_short_term"] = done["statistics_short_term"]
            undo.reset_caches(instance)

        try:
            if not await async_run_on_recorder(self._c.hass, job):  # pragma: no cover
                raise HomeAssistantError("undo_unavailable")
        except HomeAssistantError as err:
            raise _own_error(err) from None
        return back
