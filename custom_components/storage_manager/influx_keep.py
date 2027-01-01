"""How long InfluxDB keeps what Home Assistant sent there: a time for all, and exceptions.

A shorter time is previewed and confirmed once; what it deletes then is saved
to an Undo file first, as long as that is not too much. From then on the night
deletes what passed the limit since the night before, and nothing older: values
that turn up later with an old time (an import, another database) wait for the
next confirmation.

The copy of the long-term statistics and the values of other programs in the
same database are never touched (influx_points.py).
"""

from __future__ import annotations

import asyncio
from collections.abc import Awaitable, Callable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass, field, replace
import logging
import time
from typing import TYPE_CHECKING, Any, NotRequired, TypedDict

from homeassistant.exceptions import HomeAssistantError
from homeassistant.util import dt as dt_util

from . import database, influx_points, undo
from .const import CONF_TARGETED_BACKUP
from .errors import raise_if_busy
from .influx_client import Connection, InfluxClient, InfluxError
from .influx_points import Places, Series, Span
from .store import InfluxState, KeepLast, LogEntry, is_damaged
from .targets import UNDO_SPACE_MARGIN

if TYPE_CHECKING:
    from .coordinator import StorageCoordinator
    from .grafana import Loses
    from .undo_service import Preview as UndoPreview
    from .undo_service import Undone

_LOGGER = logging.getLogger(__name__)

DAY = 86400
# days that can be chosen; None: for ever. An exception says "for ever" with 0
OPTIONS = (7, 30, 90, 180, 365, 730, 1095, 1825)
FOREVER = 0
# for the only copy: no time that is easily missed
ARCHIVE_OPTIONS = tuple(days for days in OPTIONS if days >= 90)
# a large database counts and deletes for minutes
TIMEOUT = 900
# the night looks back a little further than the night before
OVERLAP = 2 * DAY
RUN_HOUR = 5
RUN_MAX_AGE = 26 * 3600
# a short run is waited for, a long one goes on behind the page
WAIT = 8
# room for one saved value, until the file shows it
BYTES_PER_POINT = 20
NAMES = 50
MONTH = 30.4375
# not one night for so long: a pause this long, or a clock that is wrong
LONG_AGO = 60 * DAY
CLOCK = 6 * 3600


class KeepChange(TypedDict, total=False):
    """Another time, as asked for; what is not there stays as it is."""

    # days for all and for archived entities; None: for ever
    default: int | None
    archive: int | None
    # for single entities; None: that exception ends
    own: dict[str, int | None]


class KeepStatus(TypedDict):
    """What the panel shows of the times."""

    # false where the server cannot delete values
    possible: bool
    away: bool
    options: list[int]
    default: int | None
    own: dict[str, int]
    # the time of archived entities, and how many there are
    archive: int | None
    archive_options: list[int]
    archived: int
    # confirmed for other values: nothing is deleted
    paused: bool
    running: str | None
    # confirmed, and not finished yet: the night goes on
    open: bool
    last: KeepLast | None


class KeepPreview(TypedDict):
    """What a change deletes at once."""

    points: int
    entities: int
    names: list[str]
    # a time gets shorter: the night deletes from now on, also when nothing goes today
    shorter: bool
    # more than what was changed: a time not confirmed yet, or a run cut short
    all: bool
    # archived ones among them: Home Assistant has their values no more
    archived: int
    # with the tags of Home Assistant, but not named as it does: they stay
    foreign: list[str]
    size: float | None
    bytes: int | None
    uncovered: int
    uncovered_names: list[str]
    # the hourly values stay in InfluxDB as well
    copied: bool
    # why it cannot be undone; None: it can
    no_undo: str | None
    # other dashboards that lose what goes (grafana.py)
    grafana: NotRequired[Loses | None]


@dataclass(frozen=True)
class Target:
    """Where the values go, and how Home Assistant marks and names them."""

    connection: Connection | None
    # the tags the user gives each value
    own: dict[str, str]
    # whether a measurement, for a domain, is one Home Assistant would write
    named: Callable[[str, str], bool]
    # the names of attributes Home Assistant sends as tags
    marks: tuple[str, ...] = ()


@contextmanager
def _understood() -> Iterator[None]:
    """An answer of another shape is an error of InfluxDB, not one of ours."""
    try:
        yield
    except (KeyError, IndexError, TypeError, ValueError, AttributeError) as err:
        raise InfluxError("answer", f"{type(err).__name__}: {err}") from err


@dataclass(frozen=True)
class Times:
    """The time for all in days (None: for ever) and those of single entities."""

    default: int | None
    own: dict[str, int]
    # archived entities (influx_archive.py): nothing but their own time counts
    archive: int | None = None
    archived: frozenset[str] = frozenset()

    def of(self, entity_id: str) -> int | None:
        """Days this entity is kept; None: for ever."""
        if entity_id in self.archived:
            return self.archive
        return self.own.get(entity_id, self.default) or None

    @property
    def single(self) -> set[str]:
        """The entities the time for all does not count for."""
        return {*self.own, *self.archived}

    @property
    def any(self) -> bool:
        """Whether anything is not kept for ever."""
        return bool(self.default or any(self.own.values()) or (self.archive and self.archived))

    def changed(self, change: KeepChange) -> Times:
        """With a change: ``default``, ``archive``, and ``own`` with None for one that ends."""
        default = change.get("default", self.default)
        own = {**self.own, **change.get("own", {})}
        return replace(
            self,
            default=default,
            own={e: days for e, days in own.items() if days is not None},
            archive=change.get("archive", self.archive),
        )


def _shorter(new: int | None, old: int | None) -> bool:
    return new is not None and (old is None or new < old)


def spans(
    times: Times,
    domains: list[str],
    now: float,
    *,
    only: list[str] | None = None,
    since: float | None = None,
    floor: float | None = None,
) -> list[Span]:
    """What the times no longer keep.

    ``only``: of these entities. ``since``: the last run. ``floor``: what had
    passed its limit by then stays: Undo brought it back.
    """
    single: dict[tuple[str, int], list[str]] = {}
    named: dict[str, list[str]] = {}
    for entity_id in sorted(times.single if only is None else only):
        domain, _, name = entity_id.partition(".")
        named.setdefault(domain, []).append(name)
        if days := times.of(entity_id):
            single.setdefault((domain, days), []).append(name)

    def made(domain: str, names: list[str], days: int, *, but: bool = False) -> Span:
        end = now - days * DAY
        start = None if since is None else max(since - OVERLAP, floor or 0) - days * DAY
        return Span(domain, tuple(names), end, start, but)

    found = [made(domain, names, days) for (domain, days), names in single.items()]
    if only is None and times.default:
        found += [made(d, named.get(d, []), times.default, but=True) for d in domains]
    return [span for span in found if span.domain in domains]


@dataclass
class _Job:
    """A change, and what it deletes."""

    change: KeepChange
    client: InfluxClient
    own: dict[str, str]
    # the entities it is about; None: all
    only: list[str] | None
    places: Places = field(default_factory=lambda: Places("", []))
    spans: list[Span] = field(default_factory=list)
    series: list[Series] = field(default_factory=list)

    @property
    def points(self) -> int:
        return sum(s.points for s in self.series)


class InfluxKeep:
    """The times, the confirmed run, the nightly one, and Undo."""

    def __init__(
        self, coordinator: StorageCoordinator, target: Callable[[], Awaitable[Target]]
    ) -> None:
        """``target``: says where the values go now."""
        self._c = coordinator
        self._target = target
        self._task: asyncio.Task[None] | None = None
        self._lock = asyncio.Lock()
        # one question after the other: each counts through the whole database
        self._looking = asyncio.Lock()
        self._step: str | None = None

    @property
    def _data(self) -> InfluxState:
        return self._c.store.data.influx

    @property
    def times(self) -> Times:
        """How long InfluxDB keeps values, as set now."""
        return self._times

    @property
    def _times(self) -> Times:
        data = self._data
        archive, own = data["archive"], dict(data["keep_own"])
        # no longer archived, and given another time since: that one counts
        left = {e for e in archive["held"] if e not in own}
        return Times(data["keep"], own, archive["keep"], frozenset({*archive["on"], *left}))

    @property
    def active(self) -> bool:
        """Whether anything is deleted by age."""
        return self._times.any

    @property
    def _busy(self) -> bool:
        return self._step is not None or self._lock.locked()

    @property
    def _failed(self) -> bool:
        """Whether the last run did not work."""
        last = self._data["keep_last"]
        return last is not None and bool(last["error"])

    def _moved(self, connection: Connection, own: dict[str, str] | None) -> bool:
        """Whether the times were confirmed for other values than those of now.

        Another database, or other tags: without the one that tells two Home
        Assistants apart, the values of the other would be meant too. ``own``:
        None while the lines cannot be read.
        """
        data = self._data
        return data["keep_target"] != connection.target or (
            own is not None and data["keep_tags"] != own
        )

    def status(
        self,
        connection: Connection,
        version: str | None,
        own: dict[str, str] | None,
        *,
        away: bool = False,
    ) -> KeepStatus:
        """What the panel shows."""
        data = self._data
        return {
            # a server that never answered says nothing about what it can do
            "possible": not version.startswith("3") if version else self.active,
            "away": away,
            "options": list(OPTIONS),
            "default": data["keep"],
            "own": dict(data["keep_own"]),
            "archive": data["archive"]["keep"],
            "archive_options": list(ARCHIVE_OPTIONS),
            "archived": len(self._times.archived),
            "paused": self.active and self._moved(connection, own),
            "running": self._step,
            "open": data["keep_open"] is not None and self._step is None,
            "last": data["keep_last"],
        }

    # ---- preview and confirmed run -------------------------------------

    async def _async_client(self) -> tuple[InfluxClient, Target]:
        target = await self._target()
        if target.connection is None:
            raise InfluxError("not_connected")
        client = InfluxClient(self._c.hass, target.connection, TIMEOUT)
        if (await client.async_version() or "").startswith("3"):
            raise InfluxError("no_delete")
        if await client.async_away() > CLOCK:
            raise InfluxError("clock")
        return client, target

    def _check(self, change: KeepChange) -> None:
        wanted = [change["default"]] if change.get("default") is not None else []
        wanted += [d for d in change.get("own", {}).values() if d not in (None, FOREVER)]
        archive = change.get("archive")
        if any(days not in OPTIONS for days in wanted) or archive not in (None, *ARCHIVE_OPTIONS):
            raise HomeAssistantError(f"Unsupported number of days: {wanted or archive}")
        if any(e in self._data["archive"]["on"] for e in change.get("own", {})):
            raise InfluxError("archived")

    def _scope(
        self, change: KeepChange, connection: Connection, own: dict[str, str]
    ) -> list[str] | None:
        """The entities that keep less than now; None: any of them can."""
        before, data = self._times, self._data
        after = before.changed(change)
        if self.active and self._moved(connection, own):
            if change.get("own"):
                # that would confirm the times of all others along the way
                raise InfluxError("paused")
            return None
        if data["keep_open"]:
            return None
        if _shorter(after.default, before.default):
            return None
        both = {*before.single, *after.single}
        return sorted(e for e in both if _shorter(after.of(e), before.of(e)))

    async def _async_look(self, change: KeepChange) -> _Job:
        self._check(change)
        client, target = await self._async_client()
        own = target.own
        after = self._times.changed(change)
        only = self._scope(change, client.connection, own)
        job = _Job(change, client, own, only)
        if only != []:
            with _understood():
                job.places = await influx_points.async_places(
                    client, target.named, (*own, *target.marks)
                )
                job.spans = spans(after, job.places.domains, time.time(), only=only)
                job.series = await influx_points.async_count(client, job.places, job.spans, own)
                await influx_points.async_whole(client, job.places, job.series, own)
        return job

    async def _async_no_undo(self, points: int) -> str | None:
        """Why what goes cannot be saved first; None: it can."""
        if not self._c.options[CONF_TARGETED_BACKUP]:
            return "off"
        if points > undo.MAX_ROWS:
            return "too_many"
        need = points * BYTES_PER_POINT
        if int(self._c.data["disk"]["free"]) < need + UNDO_SPACE_MARGIN:
            return "no_space"
        room = await self._async_room()
        last = self._data["keep_last"]
        tried, then = (last.get("too_large") if last else None) or (float("inf"), 0)
        if need <= room and not (points >= tried and room <= then):
            return None
        # with all the room free it does not get better by waiting
        return "full" if room < undo.MAX_TOTAL_BYTES else "too_many"

    async def _async_room(self) -> int:
        """Bytes for a new Undo file: an earlier change keeps its way back."""
        config_dir, spare = self._c.hass.config.config_dir, self._c.undo.undone_ids()
        kept = await self._c.hass.async_add_executor_job(
            lambda: undo.kept_bytes(config_dir, spare=spare)
        )
        return undo.MAX_TOTAL_BYTES - kept

    async def _async_uncovered(self, job: _Job) -> list[str]:
        """Entities of which something of the time that goes is in no long-term statistics."""
        data, series = self._c.store.data, job.series
        entities = sorted({s.entity_id for s in series})
        if not entities:
            return []
        with _understood():
            oldest = await influx_points.async_oldest(job.client, job.places, job.spans, job.own)
        begun = await database.async_first_hours(self._c.hass, entities)
        limits = [m for m in (data.stats_keep_months, data.energy_stats_keep_months) if m]
        kept = min(limits) * MONTH if limits and not self._copied else None
        now = time.time()
        return sorted(
            {
                s.entity_id
                for s in series
                # the first hour is whole a little after the first value
                if begun.get(s.entity_id, now) > oldest.get(s.entity_id, 0) + DAY
                or (kept is not None and (now - s.span.end) / DAY >= kept)
            }
        )

    @property
    def _copied(self) -> bool:
        """Whether InfluxDB holds the long-term statistics, as far as is known."""
        data = self._data
        return bool(data["copy"] and data["checked_at"] and not data["error"])

    async def async_preview(self, change: KeepChange) -> tuple[KeepPreview, list[str]]:
        """What a change deletes at once, and all entities that takes from."""
        async with self._looking:
            return await self._async_preview(change)

    async def _async_preview(self, change: KeepChange) -> tuple[KeepPreview, list[str]]:
        job = await self._async_look(change)
        points, series = job.points, job.series
        per_entity: dict[str, int] = {}
        for one in series:
            per_entity[one.entity_id] = per_entity.get(one.entity_id, 0) + one.points
        size = self._data["sizes"][-1][1] if self._data["sizes"] else None
        goes = None
        if points and size is not None:
            with _understood():
                total = await influx_points.async_total(job.client)
            goes = int(size * points / max(total, points))
        by_size = sorted(per_entity, key=lambda e: (-per_entity[e], e))
        uncovered = await self._async_uncovered(job)
        found: KeepPreview = {
            "points": points,
            "entities": len(per_entity),
            "names": by_size[:NAMES],
            "shorter": job.only != [] and self._times.changed(change).any,
            "all": job.only is None and "default" not in change,
            "archived": len(self._times.archived & set(per_entity)),
            "foreign": job.places.foreign[:NAMES],
            "size": size,
            "bytes": goes,
            "uncovered": len(uncovered),
            "uncovered_names": uncovered[:NAMES],
            "copied": self._copied,
            "no_undo": await self._async_no_undo(points) if points else None,
        }
        return found, by_size

    async def async_set(self, change: KeepChange, *, final: bool) -> None:
        """Take a change over. ``final``: confirmed that what goes cannot come back."""
        raise_if_busy(self._c.lock)
        if self._busy:
            raise HomeAssistantError("Another cleanup is running")
        async with self._lock:
            job = await self._async_look(change)
            if not job.points:
                self._save(job)
                self._data["keep_open"] = None
                self._c.store.log("influx_keep", 0, self._said(change))
                self._c.store.schedule_save()
                return
            if not final and await self._async_no_undo(job.points):
                raise InfluxError("no_undo")
        self._step = "deleting" if final else "saving"
        self._task = self._c.config_entry.async_create_background_task(
            self._c.hass,
            self._async_run(job, final),
            "storage_manager_influx_keep",
        )
        await asyncio.wait({self._task}, timeout=WAIT)

    def _said(self, change: KeepChange) -> dict[str, Any]:
        said: dict[str, Any] = {}
        if "default" in change:
            said["days"] = change["default"]
        if own := change.get("own"):
            said["own"] = own
        if "archive" in change:
            said["archive"] = change["archive"]
        return said

    def _save(self, job: _Job) -> None:
        after = self._times.changed(job.change)
        apart = {
            said
            for said in self._data["keep_apart"]
            if job.only is not None and said.rpartition(": ")[2] not in job.only
        }
        if job.only is None or not self.active:
            # what is older goes now: the nights begin here, whenever the last one was
            self._data["keep_at"] = None
        data = self._data
        data["keep_at"] = data["keep_at"] or time.time()
        data["keep"], data["keep_own"] = after.default, after.own
        data["keep_target"], data["keep_tags"] = job.client.connection.target, job.own
        data["keep_apart"] = sorted(apart | job.places.mixed)
        data["keep_last"] = None
        data["archive"]["keep"] = after.archive
        self._c.renames.remember()
        # what is there changes with it: measure anew
        self._c.influx.watch.steady()

    async def _async_run(self, job: _Job, final: bool) -> None:
        data, client, points = self._data, job.client, job.points
        async with self._lock:
            details = self._said(job.change)
            try:
                with _understood():
                    saved = None if final else await self._async_export(client, job)
                before = self._times
                self._save(job)
                data["keep_open"] = {"only": job.only}
                # until it is done, the night has the rest to do
                details |= {"points": points, "failed": "interrupted"}
                if saved:
                    details["undo"] = saved
                    details["revert"] = {"influx_keep": _pairs(before, self._times)}
                # logged before it deletes: a stop in between must not lose the
                # way back, and the night deletes what is left
                self._c.store.log("influx_keep", 0, details)
                await self._c.store.async_save()
                self._tell("deleting")
                with _understood():
                    await influx_points.async_delete(
                        client, job.places, job.series, job.own, self._stopped
                    )
                    try:
                        left = await influx_points.async_count(
                            client, job.places, job.spans, job.own
                        )
                    except InfluxError as err:
                        # deleted, but not looked at: the night does it again
                        raise InfluxError("left", err.detail) from err
                if left:
                    raise InfluxError("left", str(sum(s.points for s in left)))
                data["keep_open"] = None
                del details["failed"]
                data["keep_last"] = {
                    "at": time.time(),
                    "points": points,
                    "error": None,
                    "undo": saved is not None,
                }
            except (HomeAssistantError, undo.UndoError, OSError) as err:
                key = err.key if isinstance(err, InfluxError) else "no_copy"
                _LOGGER.warning("InfluxDB was not shortened: %s", getattr(err, "detail", "") or err)
                if "failed" in details:
                    details["failed"] = key
                last: KeepLast = {"at": time.time(), "points": None, "error": key}
                data["keep_last"] = last
                if isinstance(err, undo.UndoError) and err.reason == "too_large":
                    room = await self._async_room()
                    last["error"], last["too_large"] = "undo_full", [points, room]
            finally:
                self._tell(None)
                self._c.store.schedule_save()

    def _stopped(self) -> bool:
        """Unloaded meanwhile: the times may be others by now."""
        return self._c.store.closed

    def _tell(self, step: str | None) -> None:
        self._step = step
        self._c.async_update_listeners()

    async def _async_export(self, client: InfluxClient, job: _Job) -> dict[str, Any]:
        hass, service = self._c.hass, self._c.undo
        config_dir = hass.config.config_dir
        spare = service.undone_ids()
        undo_id = undo.new_id()
        info = await influx_points.async_save(
            hass,
            client,
            undo.path_for(config_dir, undo_id),
            job.places,
            job.series,
            await self._async_room(),
        )
        await hass.async_add_executor_job(lambda: undo.prune(config_dir, keep=undo_id, spare=spare))
        self._c.invalidate("files")
        return {"id": undo_id, **info}

    # ---- the night -----------------------------------------------------

    async def async_tick(self, hour: int) -> None:
        """Every hour: once a night what passed the limit since the last run."""
        data, now = self._data, time.time()
        last = data["keep_at"]
        if not self.active or self._busy:
            return
        if last is not None and hour != RUN_HOUR and now - last < RUN_MAX_AGE:
            return
        if is_damaged(self._c.store.data.integrity):
            _LOGGER.warning("Old values stay in InfluxDB: the database failed its integrity check")
            return  # what is there may be the only good copy
        if last is not None and now - last > LONG_AGO:
            # the clock is wrong, or much piled up: looked at once more first
            _LOGGER.warning("Old values stay in InfluxDB until the times are confirmed again")
            data["keep_target"] = None
            self._c.store.schedule_save()
            return
        begun = data["keep_open"]
        begun_deleting = False

        def gone(points: int) -> None:
            """Name what went at once: a stop in between must not lose it."""
            nonlocal begun_deleting
            begun_deleting = True
            if points:
                self._c.store.log_daily("influx_keep_run", 0, points)

        async with self._lock:
            try:
                client, target = await self._async_client()
                own = target.own
                if self._moved(client.connection, own):
                    return
                with _understood():
                    places = await influx_points.async_places(
                        client, target.named, (*own, *target.marks)
                    )
                    apart, series = data["keep_apart"], []
                    # confirmed, and cut short: all that is older, each value once
                    rest = begun["only"] if begun else []
                    if rest != []:
                        wanted = spans(self._times, places.domains, now, only=rest)
                        series += await influx_points.async_count(
                            client, places, wanted, own, apart
                        )
                    if rest is not None:
                        wanted = spans(
                            self._times, places.domains, now, since=last, floor=data["keep_floor"]
                        )
                        found = await influx_points.async_count(client, places, wanted, own, apart)
                        series += [s for s in found if s.entity_id not in rest]
                    await influx_points.async_delete(
                        client, places, series, own, self._stopped, gone
                    )
            except InfluxError as err:
                if begun_deleting:
                    self._c.store.log_daily("influx_keep_run", 0, 0, last={"failed": err.key})
                level = logging.DEBUG if self._failed else logging.WARNING
                _LOGGER.log(level, "Old values stay in InfluxDB: %s (%s)", err.key, err.detail)
                data["keep_last"] = {"at": now, "points": None, "error": err.key}
            else:
                data["keep_at"], data["keep_open"] = now, None
                if self._failed:
                    data["keep_last"] = None
            self._c.store.schedule_save()

    def follow_rename(self, old: str, new: str) -> bool:
        """The exception goes along, and stays for what was sent under the old name.

        One the new id still has was set for an entity that is gone. Where it is
        shorter it goes: nobody confirmed it for this entity (as in renames.py).
        """
        own, times = self._data["keep_own"], self._times
        if new in own and not _shorter(times.of(new), times.of(old)):
            return False
        if old in own:
            own[new] = own[old]
            return True
        return own.pop(new, None) is not None

    def drop_leftover(self, entity_id: str) -> int | None:
        """Another entity took this id: a time shorter than the one for all goes."""
        own, times = self._data["keep_own"], self._times
        if entity_id in own and _shorter(times.of(entity_id), times.default):
            return own.pop(entity_id)
        return None

    # ---- Undo ----------------------------------------------------------

    def _back(self, entry: LogEntry | None) -> KeepChange:
        """The change that puts the times back, as far as nobody changed them since."""
        revert = ((entry.get("details") if entry else None) or {}).get("revert") or {}
        pairs = revert.get("influx_keep") or {}
        times = self._times
        change: KeepChange = {}
        if (pair := pairs.get("default")) and times.default == pair[1]:
            change["default"] = pair[0]
        if (pair := pairs.get("archive")) and times.archive == pair[1]:
            change["archive"] = pair[0]
        own: dict[str, int | None] = {}
        said = dt_util.parse_datetime(str((entry.get("time") if entry else None) or ""))
        since = said.timestamp() if said else 0.0
        for entity_id, (old, new) in (pairs.get("own") or {}).items():
            # renamed since: the time is there under both names
            now = undo.follow(self._c.store.data.renamed, entity_id, since)
            own |= {e: old for e in (entity_id, now) if times.own.get(e) == new}
        if own:
            change["own"] = own
        return change

    async def async_undo_preview(self, undo_id: str) -> UndoPreview:
        """What Undo writes back, in the shape of undo_service.async_preview."""
        path = undo.path_for(self._c.hass.config.config_dir, undo_id)
        try:
            info = await self._c.hass.async_add_executor_job(influx_points.describe, path)
        except undo.UndoError as err:
            raise HomeAssistantError(f"undo_{err.reason}") from err
        connection = (await self._target()).connection
        if connection is None or connection.target != info["target"]:
            raise InfluxError("other_database")
        entry = self._c.undo.entry(undo_id)
        return {
            "created": info["created"],
            "rows": {"influx": info["points"]},
            "bytes": info["bytes"],
            "spec": {"influx": info["entities"]},
            "influx": {"entities": len(info["entities"]), "times": bool(self._back(entry))},
            "undone": (entry["details"] or {}).get("undone") if entry else None,
            "schema_ok": True,
            "schema_changed": False,
            "missing": [],
            "enable": [],
            "statistics_on": [],
            "retention": {},
            # only read here: it is written where InfluxDB runs
            "need": 0,
            "free": int(self._c.data["disk"]["free"]),
        }

    async def async_undo(self, undo_id: str) -> Undone:
        """Write the values back; the times first, or the night could delete them again."""
        await self.async_undo_preview(undo_id)
        if self._busy:
            raise HomeAssistantError("Another cleanup is running")
        async with self._lock:
            connection = (await self._target()).connection
            if connection is None:  # pragma: no cover - gone since the preview
                raise InfluxError("not_connected")
            after = self._times.changed(self._back(self._c.undo.entry(undo_id)))
            self._data["keep"], self._data["keep_own"] = after.default, after.own
            self._data["keep_last"] = None
            self._data["archive"]["keep"] = after.archive
            # not finished deleting: what comes back must not go in the night
            self._data["keep_open"] = None
            self._data["keep_floor"] = time.time()
            await self._c.store.async_save()
            self._tell("restoring")
            try:
                sent = await influx_points.async_restore(
                    self._c.hass,
                    InfluxClient(self._c.hass, connection, TIMEOUT),
                    undo.path_for(self._c.hass.config.config_dir, undo_id),
                )
            except undo.UndoError as err:  # pragma: no cover - read whole a moment ago
                raise HomeAssistantError(f"undo_{err.reason}") from err
            except InfluxError as err:
                self._c.store.log("undo", 0, {"undo_id": undo_id, "failed": err.key})
                raise
            finally:
                self._tell(None)
            self._c.undo.mark_undone(undo_id)
            self._c.influx.watch.steady()
            result: Undone = {"added": {"influx": sent}}
            self._c.store.log("undo", 0, {"undo_id": undo_id, **result})
            await self._c.store.async_save()
        return result


def _pairs(before: Times, after: Times) -> dict[str, Any]:
    """What changed, as [old, new]."""
    pairs: dict[str, Any] = {}
    if before.default != after.default:
        pairs["default"] = [before.default, after.default]
    if before.archive != after.archive:
        pairs["archive"] = [before.archive, after.archive]
    changed = {e for e in {*before.own, *after.own} if before.own.get(e) != after.own.get(e)}
    if changed:
        pairs["own"] = {e: [before.own.get(e), after.own.get(e)] for e in sorted(changed)}
    return pairs
