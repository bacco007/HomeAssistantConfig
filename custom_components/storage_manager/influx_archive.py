"""Keep old values in InfluxDB, and only a few days of them in Home Assistant.

Switching an entity on deletes nothing: everything the recorder has of it is
copied and compared value by value (influx_check.py). A time in Home Assistant
is a setting of the entity's own (``retention.py``), confirmed once with a
preview.

From then on the archive is a gate. No run of ours deletes history of an
archived entity by its age, except the one here, and only after it found every
value it is about to delete in InfluxDB. Where that fails, the entity stays as
it is. The scheduled runs hand over what they would have deleted
(``hold_back``).

What cannot be held back is Home Assistant's own purge at the standard number
of days. A repair issue comes before that.
"""

from __future__ import annotations

import asyncio
from collections.abc import Awaitable, Callable, Iterable, Mapping
import logging
import time
from typing import TYPE_CHECKING, Any, TypedDict

from homeassistant.exceptions import HomeAssistantError

from . import database, estimate, group_rules, influx_check, safety, undo
from .const import (
    CONF_TARGETED_BACKUP,
    RETENTION_TIERS,
    TIER_DEFAULT,
    TIER_DROP,
    TIER_EXCLUDED,
    tier_days,
)
from .errors import raise_if_busy
from .influx_check import Checked, Way
from .influx_client import InfluxClient, InfluxError
from .influx_keep import CLOCK, Target
from .influx_pick import InfluxPick
from .influx_watch import InfluxWatch
from .store import Archive, ArchiveEntry, ArchiveLast, ArchiveRun, is_damaged
from .usage import EntityUsage

if TYPE_CHECKING:
    from .coordinator import StorageCoordinator

_LOGGER = logging.getLogger(__name__)

DAY = 86400
# days in Home Assistant that can be chosen, as far as they are below the standard
DAYS = tuple(days for days in RETENTION_TIERS.values() if days)
# the newest values may still be on their way to InfluxDB
LATE = 60
# what is compared before a deletion reaches this much further than the deletion
AHEAD = 6 * 3600
# Home Assistant's own purge cannot be held back: its next days are compared before
EARLY = 3 * DAY
# switched off again so soon, nothing is lost that was not going anyway
JUST = 3600
# and the deletion has to begin this long after the comparison did, at the latest
SLOW = 4 * 3600
# not working for so long is worth a repair issue
FAILED_LONG = DAY
WAIT = 8
TELL_EVERY = 2
# "worth it": the entities that make up this share of what can be freed
WORTH = 0.9
WORTH_BYTES = 256 * 1024
NAMES = 50


class Goes(TypedDict):
    """What goes of an entity: all but so many days, and how much that is."""

    days: int
    bytes: int


class Step(TypedDict):
    """What is done just now, and how far it is."""

    step: str
    done: int
    of: int


class Later(TypedDict):
    """What a change deletes at night only, once InfluxDB has every value."""

    entities: int
    bytes: int
    names: list[str]


class Unproven(TypedDict):
    """Archived entities InfluxDB may not have every value of."""

    entities: int
    names: list[str]


# since when values can be in the archive; "from" is a word of Python, hence this form
_From = TypedDict("_From", {"from": float | None})


class Status(_From):
    """The few figures for the page."""

    # how many are archived, and how many of them keep less in Home Assistant
    on: int
    short: int
    # days in Home Assistant: as chosen last, those to choose from, and the standard
    days: int
    options: list[int]
    standard: int
    # days in InfluxDB; None: for ever
    keep: int | None
    freed: int
    problems: int
    unchecked: int
    running: Step | None
    error: str | None
    last: ArchiveLast | None
    # when Home Assistant's own purge reaches values that are not in InfluxDB for sure
    deadline: float | None


class Preview(TypedDict):
    """What a shorter time deletes in Home Assistant."""

    days: int
    standard: int
    entities: int
    entity_ids: list[str]
    # what is confirmed: entity -> days
    plan: dict[str, int]
    longer: dict[str, int]
    # so far kept longer than the standard, because someone wanted that
    were_longer: dict[str, int]
    bytes: int
    before: int
    values: int
    without: int
    # entity -> why it stays as it is
    stays: dict[str, str]
    # no curve in Home Assistant for the time before
    no_statistics: list[str]
    dashboards: int
    keep: int | None
    safety: safety.ChainPlan | None


class Entity(TypedDict, total=False):
    """An entity that can be archived, for the list."""

    on: bool
    # state history now, and what goes with the days asked for
    bytes: int
    frees: int
    # days it then has in Home Assistant; None: it stays as it is
    days: int | None
    # why it keeps more than asked for: reader, outside, dashboard or unknown
    why: str
    worth: bool
    # kept longer than the standard so far, in days
    longer: int
    # cannot be archived: excluded or drop
    locked: str
    # as long as it is on
    checked: float | None
    values: int | None
    without: int | None
    missing: int | None
    problem: str | None
    # shortened in Home Assistant, and the days it had before
    short: bool
    before: int
    # switched on, values there go after the archive's days; so far they stayed longer
    ends: int
    # switched off, this goes without a copy
    loses: Goes


class Listed(TypedDict):
    """The list for the panel."""

    # ready, or why nothing can be compared
    state: str
    rows: dict[str, Entity]
    status: Status


# the tier of its own, and the days its settings and rules keep it
type Setting = tuple[str, int | None]


class InfluxArchive:
    """The switches, the check, and the only deletion of archived history."""

    def __init__(
        self,
        coordinator: StorageCoordinator,
        target: Callable[[], Awaitable[Target]],
        pick: InfluxPick,
        watch: InfluxWatch,
        precision: Callable[[], str],
    ) -> None:
        """``target``: where the values go now. ``precision``: how exact their time is."""
        self._c = coordinator
        self._target = target
        self._pick = pick
        self._watch = watch
        self._precision = precision
        self._task: asyncio.Task[None] | None = None
        self._lock = asyncio.Lock()
        self._step: Step | None = None
        self._told = 0.0
        # entity -> days, as the runs of today would have deleted
        self._due: dict[str, int] = {}
        # when Undo last wrote rows back: they are not compared yet
        self._came_back = float("-inf")
        # entity -> the setting it had when the last preview named it
        self._shown: dict[str, Setting] = {}

    @property
    def _data(self) -> Archive:
        return self._c.store.data.influx["archive"]

    @property
    def _on(self) -> dict[str, ArchiveEntry]:
        return self._data["on"]

    # ---- the gate ------------------------------------------------------

    def archives(self, entity_id: str) -> bool:
        """Whether this entity is archived."""
        return entity_id in self._on

    def split(
        self, by_days: dict[int, list[str]]
    ) -> tuple[dict[int, list[str]], dict[int, list[str]]]:
        """Those not archived, and the archived ones.

        0 days (nothing is kept) goes at once: only a setting of the entity's own
        says that of an archived one, and it ends the archiving (``settle``).
        """
        now: dict[int, list[str]] = {}
        later: dict[int, list[str]] = {}
        for days, ids in by_days.items():
            for entity_id in ids:
                part = later if days and entity_id in self._on else now
                part.setdefault(days, []).append(entity_id)
        return now, later

    def later(self, by_days: dict[int, list[str]]) -> Later | None:
        """For a preview: what goes at night, once InfluxDB has every value."""
        ids = sorted(e for found in by_days.values() for e in found)
        if not ids:
            return None
        size = self._c.estimate_purge(by_days)
        return {"entities": len(ids), "bytes": size, "names": ids[:NAMES]}

    def before(self) -> dict[str, str]:
        """Entity -> the setting it had, where the one it has is the archive's."""
        return {
            e: entry["before"]
            for e, entry in self._on.items()
            if entry["set"] and self._c.tier_of(e) == entry["set"]
        }

    def _days_before(self) -> dict[str, int]:
        """The same in days: without a setting of its own, those of the rule that reaches it."""
        standard = self._c.standard_days()
        rules = self._c.group_rules.resolve(own_too=True)
        out: dict[str, int] = {}
        for entity_id, tier in self.before().items():
            if tier == TIER_DEFAULT and (rule := rules.get(entity_id)):
                tier = rule["tier"]
            out[entity_id] = tier_days(tier) or standard
        return out

    def hold_back(self, by_days: dict[int, list[str]]) -> dict[int, list[str]]:
        """The same for a scheduled run: what it leaves is deleted here, once it is compared."""
        rows = self._c.store.data.retention
        # a rule that keeps the last hour only: a day, and compared like the rest
        hour = [e for e in by_days.get(0, ()) if e in self._on and rows.get(e) != TIER_DROP]
        if hour:
            by_days = {**by_days, 0: [e for e in by_days[0] if e not in hour]}
            by_days[1] = [*by_days.get(1, ()), *hour]
        now, later = self.split(by_days)
        for days, ids in later.items():
            for entity_id in ids:
                self._due[entity_id] = min(days, self._due.get(entity_id, days))
        return now

    def rows_came_back(self) -> None:
        """Undo writes rows into the recorder: a comparison from before does not cover them."""
        self._came_back = time.monotonic()

    def settle(self) -> None:
        """The settings changed: what records nothing any more is not archived either."""
        data = self._c.store.data
        out = {*data.excluded, *(e for e, tier in data.retention.items() if tier == TIER_DROP)}
        gone = [e for e in self._on if e in out]
        held = [e for e in gone if self._holds(self._on[e])]
        for entity_id in gone:
            del self._on[entity_id]
        for entity_id, entry in self._on.items():
            if entry["set"] and self._c.tier_of(entity_id) != entry["set"]:
                # another time was chosen, or Undo put the one before back
                entry.update({"set": None, "freed": None})
        if gone:
            self._hold(held)
            self._c.store.log("influx_archive_off", 0, {"count": len(gone)})
            self._c.store.schedule_save()

    # ---- can it be done ------------------------------------------------

    async def _async_way(self) -> Way:
        """How to compare; InfluxError with the reason where that is not possible."""
        c = self._c
        if not c.database_ready:
            raise InfluxError("database")
        if is_damaged(c.store.data.integrity):
            raise InfluxError("damaged")
        target = await self._target()
        if target.connection is None:
            raise InfluxError("not_connected")
        client = InfluxClient(c.hass, target.connection)
        version = await client.async_version() or ""
        if await client.async_away() > CLOCK:
            raise InfluxError("clock")
        if await client.async_keeps() is not None:
            # the server itself deletes what gets old: no place for an only copy
            raise InfluxError("keeps")
        if not version.startswith("3"):  # it has no mappings between names
            await client.async_same_place()
        convert, sends = self._watch.sender()
        if not sends:
            raise InfluxError("not_sending")
        if convert is None:
            raise InfluxError("version")
        return Way(client, convert, self._precision(), target.own)

    def _stopped(self) -> bool:
        return self._c.store.closed

    async def _async_check(self, way: Way, entity_id: str, end: float) -> Checked:
        """Compare one entity and note what was found."""
        found = await influx_check.async_check(self._c.hass, way, entity_id, end, self._stopped)
        if entry := self._on.get(entity_id):
            entry.update(
                {
                    "problem": found.problem,
                    "missing": found.missing or None,
                    "oldest": found.oldest,
                }
            )
        return found

    # ---- how long in Home Assistant --------------------------------------

    @property
    def _options(self) -> list[int]:
        return [days for days in DAYS if days < self._c.standard_days()]

    def _fits(
        self, days: int, current: int | None, used: EntityUsage | None
    ) -> tuple[int | None, str | None]:
        """Days in Home Assistant when ``days`` are asked for; and why it is more.

        None: what applies now stays. ``current``: what it keeps by a setting of
        its own or a rule.
        """
        if current is not None and current <= days:
            return None, None
        if used is None or used.unknown:
            return None, "unknown"
        standard = self._c.standard_days()
        for more in self._options:
            if more >= days and not group_rules.protects(used, str(more), standard):
                if current is not None and current <= more:
                    return None, None
                return more, "dashboard" if more > days else None
        if used.history_readers:
            return None, "reader"
        return None, "outside" if used.outside_history else "dashboard"

    async def _async_days(
        self, entities: Iterable[str], days: int
    ) -> dict[str, tuple[int | None, str | None]]:
        """Entity -> the days it gets, and why it is not the number asked for."""
        wanted = set(entities)
        own = await self._async_own()
        usage = await self._c.async_usage(wanted)
        return {e: self._fits(days, own.get(e), usage.get(e)) for e in wanted}

    async def _async_own(self) -> dict[str, int]:
        """Entity -> days, where a setting of its own or a rule says so."""
        tiers = {**await self._c.group_rules.async_enforced(), **self._c.store.data.retention}
        own = {e: days for e, tier in tiers.items() if (days := tier_days(tier)) is not None}
        for entity_id, days in self._c.keep_longer.held().items():
            # no rule keeps it that long any more, and nobody was asked yet
            if entity_id not in self._c.store.data.retention:
                own[entity_id] = max(days, own.get(entity_id, 0))
        return own

    async def _async_longer(self) -> dict[str, int]:
        """Entity -> days, where someone wanted it kept longer than the standard."""
        standard = self._c.standard_days()
        return {e: days for e, days in (await self._async_own()).items() if days > standard}

    # ---- what the panel shows ------------------------------------------

    def deadline(self) -> float | None:
        """When Home Assistant's own purge reaches values that are not in InfluxDB for sure.

        None: nothing fails, or the standard is enforced here, where they are held back.
        """
        found = [at for at in (self._refused_until(), self._away_until()) if at is not None]
        return min(found, default=None)

    def _refused_until(self) -> float | None:
        """For the oldest value InfluxDB did not take."""
        if self._c.keep_longer.enforced():
            return None
        oldest = [e["oldest"] for e in self._on.values() if e["problem"] and e["oldest"]]
        # at the latest the next purge
        return max(min(oldest) + self._c.standard_days() * DAY, time.time()) if oldest else None

    def _away_until(self) -> float | None:
        """While nothing can be compared at all."""
        data = self._data
        if data["error"] is None or not self._on or self._c.keep_longer.enforced():
            return None
        standard = self._c.standard_days() * DAY
        away: float | None = self._c.store.data.influx["away_since"]
        if data["error"] == "unreachable" and away is not None:
            return away + standard  # until then it was sent as it came
        last = data["good_at"] or min((e["since"] or 0.0 for e in self._on.values()), default=0.0)
        return max(
            time.time(), float(last) + standard - max(self._short().values(), default=0) * DAY
        )

    def _short(self) -> dict[str, int]:
        """Archived entity -> days, where it keeps less than the standard by its own setting."""
        tiers, standard = self._c.store.data.retention, self._c.standard_days()
        return {
            e: days
            for e in self._on
            if (days := tier_days(tiers.get(e)) or 0) > 0 and days < standard
        }

    def failing_long(self) -> bool:
        """Whether it is worth a repair: it fails for long, or a value goes before long."""
        since, soon = self._data["failed_since"], self._refused_until()
        late = since is not None and time.time() - since > FAILED_LONG
        return bool(self._on) and (late or (soon is not None and soon - time.time() <= EARLY))

    def _from(self) -> float | None:
        """Since when values can be in the archive: what Home Assistant had when it began."""
        days, standard = self._days_before(), self._c.standard_days()
        began = [
            e["since"] - days.get(i, standard) * DAY for i, e in self._on.items() if e["since"]
        ]
        return min(began, default=None)

    def status(self) -> Status:
        """The few figures for the page, without asking InfluxDB."""
        data = self._data
        return {
            "on": len(self._on),
            "short": len(self._short()),
            "days": data["days"],
            "options": self._options,
            "standard": self._c.standard_days(),
            "keep": data["keep"],
            "from": self._from(),
            "freed": sum(entry["freed"] or 0 for entry in self._on.values()),
            "problems": sum(entry["problem"] is not None for entry in self._on.values()),
            "unchecked": sum(entry["checked"] is None for entry in self._on.values()),
            "running": self._step,
            "error": data["error"],
            "last": data["last"],
            "deadline": self.deadline(),
        }

    async def async_list(self, days: int | None = None) -> Listed:
        """Every entity with history, whether it is archived and what that frees."""
        try:
            await self._async_way()
            state = "ready"
        except InfluxError as err:
            state = err.key
        data = self._c.store.data
        infos = (data.analysis or {}).get("entities") or {}
        known = sorted({*infos, *self._on})
        days = self._check_days(self._data["days"] if days is None else days)
        fits = await self._async_days(known, days)
        excluded, short = set(data.excluded), self._short()
        longer, before = await self._async_longer(), self._days_before()
        loses, ends = await self._async_loses(self._on), self._ends(known)
        rows: dict[str, Entity] = {}
        for entity_id in known:
            info = infos.get(entity_id) or {}
            wanted, why = fits[entity_id]
            row: Entity = {
                "on": entity_id in self._on,
                "bytes": estimate.state_bytes(info),
                "frees": estimate.freed_bytes(info, wanted) if wanted else 0,
                "days": wanted,
            }
            if why:
                row["why"] = why
            if entity_id in longer:
                row["longer"] = longer[entity_id]
            if entity_id in excluded:
                row["locked"] = "excluded"
            elif data.retention.get(entity_id) == TIER_DROP:
                row["locked"] = "drop"
            if entry := self._on.get(entity_id):
                row["checked"] = entry["checked"]
                row["values"], row["without"] = entry["values"], entry["without"]
                row["problem"], row["missing"] = entry["problem"], entry["missing"]
                row["short"] = entity_id in short
                if entity_id in before:
                    row["before"] = before[entity_id]
                if entity_id in loses:
                    row["loses"] = loses[entity_id]
            elif entity_id in ends:
                row["ends"] = ends[entity_id]
            rows[entity_id] = row
        for entity_id in _worth(rows):
            rows[entity_id]["worth"] = True
        return {"state": state, "rows": rows, "status": self.status()}

    # ---- the switches --------------------------------------------------

    def _ends(self, entities: Iterable[str]) -> dict[str, int]:
        """Entity -> the archive's days in InfluxDB, where values stayed longer there so far."""
        keep = self._data["keep"]
        if keep is None:
            return {}
        times = self._c.influx.keep.times
        return {
            e: keep
            for e in entities
            if e not in times.archived and ((days := times.of(e)) is None or days > keep)
        }

    async def _async_loses(self, entities: Iterable[str]) -> dict[str, Goes]:
        """Entity -> days and bytes that go once it is archived no longer, without a copy.

        Values InfluxDB does not have for sure wait here for as long as it is
        archived. Then the time that applies takes them, with the next run.
        """
        data, standard = self._c.store.data, self._c.standard_days()
        open_ = [
            e
            for e in entities
            if (entry := self._on.get(e))
            and self._unproven(entry)
            # switched on a moment ago: nothing waits for it yet
            and (entry["problem"] or time.time() - (entry["since"] or 0.0) > JUST)
        ]
        if not open_:
            return {}
        rules = await self._c.group_rules.async_enforced()
        before, enforced = self.before(), self._c.keep_longer.enforced()
        infos = (data.analysis or {}).get("entities") or {}
        out: dict[str, Goes] = {}
        for entity_id in open_:
            tier = before.get(entity_id) or self._c.tier_of(entity_id)
            if tier == TIER_DEFAULT:
                tier = rules.get(entity_id, tier)
            days = tier_days(tier)
            if tier == TIER_EXCLUDED or (days is None and not enforced):
                continue  # only Home Assistant's own purge, as before
            days = standard if days is None else days
            info = infos.get(entity_id) or {}
            oldest = info.get("oldest")
            if days > standard or (days == standard and not enforced):
                continue
            if oldest is not None and oldest >= time.time() - days * DAY:
                continue
            out[entity_id] = {"days": days, "bytes": estimate.freed_bytes(info, days)}
        return out

    async def async_switch(self, names: Iterable[str], *, on: bool, final: bool = False) -> Status:
        """Archive these entities, or archive them no longer. Neither deletes anything.

        What a later run deletes because of it is refused unless ``final``: the
        person was told and confirmed it.
        """
        names = sorted(set(names))
        if not final:
            if on and self._ends(names):
                raise InfluxError("archive_ends")
            if not on and await self._async_loses(names):
                raise InfluxError("archive_loses")
        if on:
            await self._async_way()
            data = self._c.store.data
            if any(e in data.excluded or data.retention.get(e) == TIER_DROP for e in names):
                raise InfluxError("not_recorded")
            if unsent := await self._pick.async_unsent(names):
                await self._pick.async_switch(unsent, on=True)
                await self._pick.async_apply()
                if await self._pick.async_unsent(unsent):
                    raise InfluxError("lines")
            fresh = [e for e in names if e not in self._on]
            for entity_id in fresh:
                self._on[entity_id] = new_entry(time.time())
        else:
            fresh = [e for e in names if e in self._on]
            # what got older than Home Assistant keeps is there only, also of one never shortened
            self._hold([e for e in fresh if self._holds(self._on[e])])
            for entity_id in fresh:
                entry = self._on.pop(entity_id)
                self._due.pop(entity_id, None)
                if entry["set"] and self._c.tier_of(entity_id) == entry["set"]:
                    # as it was before; that keeps more, so nothing goes
                    self._c.retention.set_tier(entity_id, entry["before"], settle=False)
            self._c.retention.settled()
            if not self._on:
                self._data["error"] = self._data["failed_since"] = None
        if fresh:
            action = "influx_archive_on" if on else "influx_archive_off"
            self._c.store.log(action, 0, {"count": len(fresh)})
            self._c.renames.remember()
            self._c.store.schedule_save()
            self._c.async_update_listeners()
        self.start()
        return self.status()

    def start(self) -> None:
        """Compare in the background what was switched on and is not compared yet."""
        if self._busy or all(entry["checked"] for entry in self._on.values()):
            return
        self._begin(self._async_new())

    @property
    def _busy(self) -> bool:
        return self._lock.locked() or (self._task is not None and not self._task.done())

    def _begin(self, work: Any) -> asyncio.Task[None]:
        self._task = self._c.config_entry.async_create_background_task(
            self._c.hass, work, "storage_manager_influx_archive"
        )
        return self._task

    async def _async_new(self) -> None:
        async with self._lock:
            try:
                way = await self._async_way()
                done = 0
                while new := [e for e, entry in self._on.items() if entry["checked"] is None]:
                    self._tell("checking", done, done + len(new))
                    end = time.time() - LATE
                    found = await self._async_check(way, new[0], end)
                    if entry := self._on.get(new[0]):
                        entry.update(
                            {"checked": end, "values": found.values, "without": found.without}
                        )
                    done += 1
                self._good()
            except InfluxError as err:
                self._failed(err)
            except Exception:  # noqa: BLE001 - logged; the next hour tries again
                _LOGGER.warning("The history was not compared with InfluxDB", exc_info=True)
                self._failed(InfluxError("failed"))
            finally:
                self._tell(None)
                self._c.store.schedule_save()

    def _good(self) -> None:
        """InfluxDB answered; whether every entity is well is another matter."""
        data, now = self._data, time.time()
        data["error"] = None
        if any(entry["problem"] for entry in self._on.values()):
            data["failed_since"] = data["failed_since"] or now
        else:
            data["failed_since"], data["good_at"] = None, now

    def _failed(self, err: InfluxError) -> None:
        data = self._data
        level = logging.DEBUG if data["error"] else logging.WARNING
        _LOGGER.log(level, "Nothing goes to the archive: %s (%s)", err.key, err.detail)
        data["error"] = err.key
        data["failed_since"] = data["failed_since"] or time.time()

    def _tell(self, step: str | None, done: int = 0, of: int = 0) -> None:
        self._step = {"step": step, "done": done, "of": of} if step else None
        if step is None or time.monotonic() - self._told > TELL_EVERY:
            self._told = time.monotonic()
            self._c.async_update_listeners()

    # ---- shorter in Home Assistant ---------------------------------------

    def _check_days(self, days: int) -> int:
        if days not in DAYS:
            raise HomeAssistantError(f"Unsupported number of days: {days}")
        return days

    async def _async_plan(self, days: int) -> tuple[dict[str, int], dict[str, str]]:
        """Entity -> the shorter time it gets; and why the others stay as they are."""
        fits = await self._async_days(self._on, self._check_days(days))
        plan: dict[str, int] = {}
        stays: dict[str, str] = {}
        for entity_id, (wanted, why) in sorted(fits.items()):
            entry = self._on[entity_id]
            if entry["checked"] is None or entry["problem"]:
                stays[entity_id] = entry["problem"] or "unchecked"
            elif wanted is not None:
                plan[entity_id] = wanted
            elif why:
                stays[entity_id] = why
        return plan, stays

    async def async_preview(self, days: int) -> Preview:
        """What the shorter time deletes in Home Assistant."""
        plan, stays = await self._async_plan(days)
        infos = (self._c.store.data.analysis or {}).get("entities") or {}
        frees = {e: estimate.freed_bytes(infos.get(e) or {}, kept) for e, kept in plan.items()}
        usage = await self._c.async_usage(set(plan))
        longer = await self._async_longer()
        lasting = await database.async_first_hours(self._c.hass, sorted(plan))
        planned = undo.AVAILABLE and bool(self._c.options[CONF_TARGETED_BACKUP])
        by_size = sorted(plan, key=lambda e: (-frees[e], e))
        self._shown = await self._async_settings(plan)
        total = sum(frees.values())
        return {
            "days": days,
            "standard": self._c.standard_days(),
            "entities": len(plan),
            "entity_ids": by_size,
            "plan": plan,
            "longer": {e: kept for e, kept in plan.items() if kept != days},
            "were_longer": {e: longer[e] for e in by_size if e in longer},
            "bytes": total,
            "before": sum(estimate.state_bytes(infos.get(e) or {}) for e in plan),
            "values": sum(self._on[e]["values"] or 0 for e in plan),
            "without": sum(self._on[e]["without"] or 0 for e in plan),
            "stays": stays,
            "no_statistics": [e for e in by_size if e not in lasting][:NAMES],
            "dashboards": sum(bool(u.dashboards or u.dashboard_cards) for u in usage.values()),
            "keep": self._data["keep"],
            "safety": await self._c.async_safety_plan(delete_bytes=total, undo=planned)
            if plan
            else None,
        }

    async def async_shorten(self, days: int, expect: Mapping[str, int]) -> Status:
        """The confirmed change: compare once more, then keep less in Home Assistant.

        ``expect``: entity -> the days the preview named; nothing else is shortened.
        """
        self._check_days(days)
        raise_if_busy(self._c.lock)
        if self._busy:
            raise HomeAssistantError("Another cleanup is running")
        await self._async_way()
        task = self._begin(self._async_shorten(days, dict(expect)))
        await asyncio.wait({task}, timeout=WAIT)
        return self.status()

    async def _async_shorten(self, days: int, expect: dict[str, int]) -> None:
        data = self._data
        last: ArchiveLast = {"at": time.time(), "entities": 0, "bytes": 0, "error": None}
        async with self._lock:
            try:
                way = await self._async_way()
                rules = dict(self._c.store.data.group_rules)
                was = {**await self._async_settings(expect), **self._shown}
                good, begun = await self._async_compared(way, await self._async_same(expect, was))
                # a longer time chosen meanwhile, or a dashboard that needs more by now
                still = await self._async_same(good, was)
                good = {e: kept for e, kept in good.items() if e in still}
                data["days"] = days
                last["left_out"] = len(expect) - len(good)
                if good:
                    await self._async_cut(good, begun, was, rules, last)
                self._good()
            except InfluxError as err:
                last["error"] = err.key
                self._failed(err)
            except HomeAssistantError as err:
                _LOGGER.warning("The archived history was not shortened: %s", err)
                last["error"] = "failed"
            except Exception:  # noqa: BLE001 - logged, and the page says so
                _LOGGER.warning("The archived history was not shortened", exc_info=True)
                last["error"] = "failed"
            finally:
                data["last"] = last
                self._tell(None)
                self._c.store.schedule_save()

    async def _async_settings(self, entities: Iterable[str]) -> dict[str, Setting]:
        own = await self._async_own()
        return {e: (self._c.tier_of(e), own.get(e)) for e in entities}

    async def _async_same(self, expect: dict[str, int], was: dict[str, Setting]) -> dict[str, int]:
        """Those of a confirmed change that would get the same days now, from the same setting."""
        now = await self._async_settings(expect)
        found: dict[str, int] = {}
        for days in sorted(set(expect.values())):
            asked = [e for e, kept in expect.items() if kept == days and e in self._on]
            for entity_id, (wanted, _why) in (await self._async_days(asked, days)).items():
                entry = self._on[entity_id]
                ready = entry["checked"] is not None and not entry["problem"]
                if ready and wanted == days and now[entity_id] == was[entity_id]:
                    found[entity_id] = days
        return found

    async def _async_compared(
        self, way: Way, plan: dict[str, int]
    ) -> tuple[dict[str, int], tuple[float, float]]:
        """Those of the plan InfluxDB holds completely; and when the comparison began."""
        begun = (time.time(), time.monotonic())
        good: dict[str, int] = {}
        for done, (entity_id, kept) in enumerate(plan.items()):
            self._tell("checking", done, len(plan))
            found = await self._async_check(way, entity_id, begun[0] - kept * DAY + AHEAD)
            if found.problem is None:
                good[entity_id] = kept
        self._tell("deleting", len(plan), len(plan))
        return good, begun

    def _covers(self, begun: tuple[float, float]) -> None:
        """Right before a deletion: whether the comparison still says something about it."""
        at, tick = begun
        if self._came_back >= tick or not -60 <= time.time() - at <= SLOW:
            raise InfluxError("slow")

    async def _async_cut(
        self,
        good: dict[str, int],
        begun: tuple[float, float],
        was: dict[str, Setting],
        rules: dict[str, str],
        last: ArchiveLast,
    ) -> None:
        """Shorten them, and note in ``last`` how it went."""
        retention = self._c.retention
        before = {e: self._c.tier_of(e) for e in good}
        by_days: dict[int, list[str]] = {}
        for entity_id, kept in good.items():
            by_days.setdefault(kept, []).append(entity_id)
        infos = (self._c.store.data.analysis or {}).get("entities") or {}
        frees = {e: estimate.freed_bytes(infos.get(e) or {}, kept) for e, kept in good.items()}

        def apply() -> None:
            self._covers(begun)
            if self._c.store.data.group_rules != rules or any(
                e not in self._on or self._c.tier_of(e) != was[e][0] for e in good
            ):
                raise InfluxError("changed")
            for entity_id, kept in good.items():
                retention.set_tier(entity_id, str(kept), settle=False)
                entry = self._on[entity_id]
                if entry["set"] is None:
                    entry["before"] = before[entity_id]
                entry["set"] = str(kept)
                entry["freed"] = (entry["freed"] or 0) + frees[entity_id]
            self._hold(good)
            retention.settled()

        done = await retention.async_purge_now(
            by_days,
            apply=apply,
            action="influx_archive",
            details={"days": min(by_days)},
            revert={"retention": {e: [before[e], str(kept)] for e, kept in good.items()}},
        )
        self._c.invalidate_usage()
        self._c.invalidate("files")
        if done["blocked"]:
            last["error"] = "blocked"
            last["reason"] = done["blocked"]["reason"]
            last["detail"] = done["blocked"].get("detail")
            return
        last["entities"], last["bytes"] = len(good), done["estimate"]
        last["undo"], last["rows_left"] = bool(done["undo"]), done.get("rows_left")

    def _unproven(self, entry: ArchiveEntry) -> bool:
        """Whether InfluxDB may lack values of it: something is wrong, or nothing was compared."""
        return bool(entry["problem"] or entry["checked"] is None or self._data["error"])

    @staticmethod
    def _holds(entry: ArchiveEntry) -> bool:
        """Whether InfluxDB can have values by now that Home Assistant has no longer."""
        return entry["checked"] is not None or time.time() - (entry["since"] or 0.0) > DAY

    def _hold(self, entities: Iterable[str]) -> None:
        """InfluxDB has the only copy from now on: its time there is the archive's."""
        influx = self._c.store.data.influx
        self._data["held"] = sorted({*self._data["held"], *entities})
        for entity_id in entities:
            influx["keep_own"].pop(entity_id, None)

    # ---- the scheduled run -----------------------------------------------

    async def async_run(self) -> int:
        """After the nightly runs: compare, then delete what they left to this one."""
        self.settle()
        if not self._on or self._busy:
            return 0
        if not (await self._c.async_schema())["ok"]:
            _LOGGER.warning("The archive waits: the recorder schema is not the expected one")
            return 0
        async with self._lock:
            try:
                return await self._async_night(await self._async_way())
            except InfluxError as err:
                self._failed(err)
                return 0
            finally:
                self._tell(None)
                self._c.store.schedule_save()

    async def _async_night(self, way: Way) -> int:
        rules = await self._async_rules()
        due = self._still(self._due, rules)
        good, begun = await self._async_compared(way, due)
        standard = self._c.standard_days()
        for entity_id in [e for e in self._on if e not in due]:
            # Home Assistant itself deletes these next: early enough to say so before
            await self._async_check(way, entity_id, begun[0] - standard * DAY + EARLY + AHEAD)
        async with self._c.lock:
            self._covers(begun)
            # another time chosen meanwhile, or Undo: that counts
            good = self._still(good, rules)
            by_days: dict[int, list[str]] = {}
            for entity_id, days in good.items():
                by_days.setdefault(days, []).append(entity_id)
            details = {"entities": len(good), "kept": len(due) - len(good)}
            left = 0

            def write(failed: dict[str, Any]) -> None:
                self._c.store.log("influx_archive_run", 0, {**details, **failed})

            if due:
                self._hold(good)
                async with self._c.store.async_scheduled("influx_archive", dict(details), write):
                    for days, ids in by_days.items():
                        left += await database.async_purge_entities(self._c.hass, ids, days)
                    if left:
                        details["rows_left"] = left
        self._due = {e: days for e, days in self._due.items() if e in due and e not in good}
        run: ArchiveRun = {
            "at": time.time(),
            "entities": len(good),
            "kept": len(due) - len(good),
        }
        if left:
            run["rows_left"] = left
        self._data["run"] = run
        self._good()
        return len(good)

    async def _async_rules(self) -> set[str]:
        """Entities a rule may cut now: a use that needs more days protects them."""
        try:
            return set(await self._c.group_rules.async_due())
        except Exception:  # noqa: BLE001 - what a rule would cut stays until the next run
            _LOGGER.warning("What uses archived entities could not be read", exc_info=True)
            return set()

    def _still(self, due: dict[str, int], rules: set[str]) -> dict[str, int]:
        """Those archived entities the settings of now still keep for these days only."""
        c = self._c
        standard = c.standard_days() if c.keep_longer.enforced() else None
        reached, held = c.group_rules.resolve(), c.keep_longer.held()

        def still(entity_id: str, days: int) -> bool:
            if entity_id not in self._on:
                return False
            tier = c.tier_of(entity_id)
            if tier == TIER_DEFAULT:
                if days < held.get(entity_id, 0):
                    return False  # its notice is not over yet
                if (rule := reached.get(entity_id)) and entity_id in rules:
                    tier = "1" if rule["tier"] == TIER_DROP else rule["tier"]
            own = tier_days(tier)
            if days == standard:
                return own is None or own <= days
            return own == days

        return {e: days for e, days in due.items() if still(e, days)}

    # ---- for a cleanup -----------------------------------------------------

    def unproven(self) -> Unproven | None:
        """Archived entities with old values a purge now takes, and InfluxDB may not have."""
        limit = time.time() - self._c.standard_days() * DAY
        infos = (self._c.store.data.analysis or {}).get("entities") or {}
        found = [
            e
            for e, entry in self._on.items()
            if self._unproven(entry)
            and ((oldest := (infos.get(e) or {}).get("oldest")) is None or oldest < limit)
        ]
        return {"entities": len(found), "names": sorted(found)[:NAMES]} if found else None

    async def async_tick(self) -> None:
        """Every hour: what could not be done goes on once InfluxDB is back."""
        if self._data["error"] and self._on:
            await self.async_run()
        self.start()

    # ---- renames -------------------------------------------------------

    def follow_rename(self, old: str, new: str) -> bool:
        """The switch goes along; what was sent under the old name keeps its time."""
        moved = False
        if (entry := self._on.pop(old, None)) is not None:
            self._on[new] = entry
            if self._holds(entry):
                # what was sent under the old name may be the only copy
                self._hold([old, new])
            moved = True
        if (days := self._due.pop(old, None)) is not None:
            self._due[new] = days
        if old in self._data["held"] and new not in self._data["held"]:
            self._data["held"] = sorted([*self._data["held"], new])
            moved = True
        return moved


def new_entry(since: float | None) -> ArchiveEntry:
    """An entity just switched on."""
    return {
        "since": since,
        "checked": None,
        "values": None,
        "without": None,
        "missing": None,
        "oldest": None,
        "problem": None,
        "set": None,
        "before": TIER_DEFAULT,
        "freed": None,
    }


def _worth(rows: dict[str, Entity]) -> list[str]:
    """The few entities that make up most of what can be freed."""
    free = {
        e: row["frees"]
        for e, row in rows.items()
        # one that someone keeps longer is not proposed
        if row["frees"] >= WORTH_BYTES and not row["on"] and "longer" not in row
    }
    open_ = (row for row in rows.values() if not row["on"] and "longer" not in row)
    total, seen, found = sum(row["frees"] for row in open_), 0, []
    for entity_id in sorted(free, key=lambda e: (-free[e], e)):
        if seen >= total * WORTH:
            break
        found.append(entity_id)
        seen += free[entity_id]
    return found
