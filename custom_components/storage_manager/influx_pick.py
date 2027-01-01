"""Which entities go to InfluxDB: one list with a switch for each.

What the switches start from is the user's own filter in YAML, or their choice
in the panel, or simply everything. Only what differs from that is kept: what
was switched on besides, what was switched off, and areas and labels whose
entities come along. All of it goes into the package file beside the user's
lines (influx_filter.py), and Home Assistant adds both up.

A switch is stored at once and applied a moment after the last one, so that
several are one reload, and one that is back as it was is none. Switched off
and on again within the hour, the time between is made up for from the recorder.
"""

from __future__ import annotations

import asyncio
from collections.abc import Awaitable, Callable, Collection, Iterable, Mapping
from dataclasses import dataclass, replace
from fnmatch import fnmatchcase
from functools import cached_property
import logging
import time
from typing import TYPE_CHECKING, Any, Literal, NotRequired, TypedDict

from homeassistant.core import HomeAssistant, split_entity_id
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import area_registry as ar
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers import label_registry as lr

from . import influx_advice, influx_filter, influx_yaml
from .influx_client import InfluxError
from .influx_yaml import Own, Sides
from .store import InfluxState

if TYPE_CHECKING:
    from .advisor import EntityFacts
    from .coordinator import StorageCoordinator

_LOGGER = logging.getLogger(__name__)

HOUR = 3600
# seconds without another switch before the filter is written
SETTLE = 5
# an entity counts as new for so long
NEW = 30 * 86400
# switched on again within this, the time between was no intention
SOON_AGAIN = HOUR
# what a switch changes; taken back together when Home Assistant refuses it
type Switched = Literal["entities", "added", "left_out", "added_areas", "added_labels"]
SWITCHED: tuple[Switched, ...] = ("entities", "added", "left_out", "added_areas", "added_labels")


# the two halves of a filter
_BOTH: tuple[Literal["include"], Literal["exclude"]] = ("include", "exclude")


class Row(TypedDict):
    """One entity of the list; what does not apply is not there."""

    id: str
    sent: bool
    # why it is sent or not, and which domain, pattern, area or label says so
    why: str
    by: NotRequired[str]
    # only the user's own lines can change it
    locked: NotRequired[bool]
    changed: NotRequired[bool]
    # switched a moment ago, not applied yet
    pending: NotRequired[bool]
    device: NotRequired[str]
    device_id: NotRequired[str]
    # when it was created, for a new one
    new: NotRequired[float]
    # it is of little use there: the reason, and its share of all values
    hint: NotRequired[str]
    share: NotRequired[float]
    # it has no state at the moment
    gone: NotRequired[bool]


class Pattern(TypedDict):
    """Many entities under ever new names, switched together."""

    id: str
    example: str
    count: int
    share: float | None
    sent: bool


class Auto(TypedDict):
    """What happens to an entity that is new."""

    # all: everything; rest: all but what the lines leave out; some: only these
    kind: str
    yaml: list[str]
    area_ids: list[str]
    label_ids: list[str]
    areas: list[str]
    labels: list[str]


class Listed(TypedDict):
    """The list for the panel."""

    # ready, or why nothing can be switched
    state: str
    rows: list[Row]
    patterns: list[Pattern]
    # how many are sent, of how many
    sent: int | None
    total: int
    pending: bool
    # why the last switches were taken back
    error: str | None
    analysed: bool
    own_filter: bool
    auto: Auto | None


def members(
    hass: HomeAssistant, areas: Collection[str], labels: Collection[str]
) -> dict[str, tuple[str, str]]:
    """The entities in these areas or with these labels, and which of them it is.

    An area or a label of the device counts for its entities, a label of the
    area too, as on the pages of Home Assistant.
    """
    if not areas and not labels:
        return {}
    devices, rooms, tags = dr.async_get(hass), ar.async_get(hass), lr.async_get(hass)
    wanted = set(labels)
    found: dict[str, tuple[str, str]] = {}
    for entity in er.async_get(hass).entities.values():
        device = devices.async_get(entity.device_id) if entity.device_id else None
        area_id = entity.area_id or (device.area_id if device else None)
        area = rooms.async_get_area(area_id) if area_id else None
        if area and area.id in areas:
            found[entity.entity_id] = ("area", area.name)
            continue
        own = {*entity.labels, *(device.labels if device else ()), *(area.labels if area else ())}
        for label_id in sorted(own & wanted):
            label = tags.async_get_label(label_id)
            found[entity.entity_id] = ("label", label.name if label else label_id)
            break
    return found


@dataclass(frozen=True)
class Plan:
    """What is sent: what it starts from, and what was switched."""

    # the user's own lines, and what their filter names; None: Home Assistant refuses it
    own: Mapping[str, Any]
    names: Sides | None
    theirs: Callable[[str], bool] | None
    # chosen in the panel, without a filter in YAML; None: no such choice
    chosen: frozenset[str] | None
    # in an area or with a label that comes along
    along: Mapping[str, tuple[str, str]]
    added: frozenset[str]
    out: frozenset[str]

    def named(self, entity_id: str) -> bool:
        """Whether the user's lines include it by name: nothing beside them changes that."""
        return entity_id in self._included

    def shut_out(self, entity_id: str) -> bool:
        """Whether the user's lines leave it out by name and nothing beside them changes that.

        So it is in some versions of Home Assistant when the lines leave out a
        domain or a pattern too: asked of its own filter, not of a version.
        """
        names = self.names
        if names is None or entity_id not in self._excluded or self.named(entity_id):
            return False
        return self._trial is not None and not self._trial(entity_id)

    # each of these once for a plan: a list asks for thousands of entities

    @cached_property
    def _included(self) -> frozenset[str]:
        return frozenset(self.names["include"]["entities"] if self.names else ())

    @cached_property
    def _excluded(self) -> frozenset[str]:
        return frozenset(self.names["exclude"]["entities"] if self.names else ())

    @cached_property
    def _trial(self) -> Callable[[str], bool] | None:
        """Home Assistant's filter if everything left out by name were included by name as well."""
        names = self.names
        if not names or not (names["exclude"]["domains"] or names["exclude"]["entity_globs"]):
            return None
        both: dict[str, Any] = {}
        influx_filter.merge(both, self.own)
        influx_filter.merge(both, {"include": {"entities": sorted(self._excluded)}})
        return influx_yaml.sends(both)

    @property
    def takes_patterns(self) -> bool:
        """Whether a pattern can be left out.

        Beside nothing but single entities it would turn "only these" into "all except".
        """
        if self.names is None:
            return True
        inside, outside = self.names["include"], self.names["exclude"]
        broad = any(side["domains"] or side["entity_globs"] for side in (inside, outside))
        return broad or not inside["entities"]

    @cached_property
    def _patterns(self) -> list[str]:
        return [n for n in self.out if influx_filter.is_glob(n)] if self.takes_patterns else []

    def left(self, entity_id: str) -> bool:
        """Whether it was switched off, by itself or with a pattern."""
        return entity_id not in self.added and (
            entity_id in self.out or any(fnmatchcase(entity_id, p) for p in self._patterns)
        )

    def basis(self, entity_id: str) -> bool:
        """Whether it is sent as long as nobody switched it."""
        if self.chosen is not None:
            return entity_id in self.chosen
        return entity_id in self.along or bool(self.theirs and self.theirs(entity_id))

    def sends(self, entity_id: str) -> bool:
        """Whether it is to be sent."""
        if self.named(entity_id):
            return True
        if self.shut_out(entity_id):
            return False
        if entity_id in self.added:
            return True
        return self.basis(entity_id) and not self.left(entity_id)

    def lines(self, more: Mapping[str, Any] | None = None) -> dict[str, Any] | None:
        """What our file has to say for that."""
        patterns = self._patterns
        out = [*patterns, *(n for n in self.out - self.added if not influx_filter.is_glob(n))]
        if self.chosen is not None:
            return influx_filter.lines(self.chosen, out, more, added=self.added)
        added = {
            e
            for e in (*self.added, *self.along)
            if not self.left(e)
            and not (self.theirs and self.theirs(e) and not any(fnmatchcase(e, p) for p in out))
        }
        names = self.names
        given = names is not None and any(names["include"].values())
        broad = bool(names and (names["exclude"]["domains"] or names["exclude"]["entity_globs"]))
        # single entities included and single ones left out, with nothing broader, mean
        # "only those included" to Home Assistant: what was sent so far is then named too
        rest = bool(added) and not given and not broad and not patterns
        return influx_filter.lines(None, out, more, added=added, rest=rest)

    def why(self, entity_id: str) -> tuple[str, str | None]:
        """Why it is sent or not, and the domain, pattern, area or label that says so."""
        if self.named(entity_id):
            return "named", None
        if self.shut_out(entity_id):
            return "shut_out", None
        if entity_id in self.added:
            return "on", None
        if self.left(entity_id) and self.basis(entity_id):
            return "off", None
        if self.chosen is not None:
            return ("chosen" if entity_id in self.chosen else "not_chosen"), None
        if self.theirs and self.theirs(entity_id):
            return self._rule(entity_id)
        if entity_id in self.along:
            return self.along[entity_id]
        excluded = self.names is not None and not any(self.names["include"].values())
        return ("excluded" if excluded else "absent"), None

    def _rule(self, entity_id: str) -> tuple[str, str | None]:
        """Which line of the user's lets it through."""
        if self.names is None or influx_yaml.is_empty(self.names):
            return "all", None
        inside = self.names["include"]
        domain = split_entity_id(entity_id)[0]
        if domain in inside["domains"]:
            return "domain", domain
        for glob in inside["entity_globs"]:
            if fnmatchcase(entity_id, glob):
                return "glob", glob
        return "rest", None


class InfluxPick:
    """The list and its switches."""

    def __init__(
        self,
        coordinator: StorageCoordinator,
        read: Callable[[], Awaitable[tuple[bool, Own]]],
        follow: Callable[[], Awaitable[bool]],
        choice_changed: Callable[[], None],
    ) -> None:
        """``read``: whether InfluxDB is connected, and the user's lines.

        ``follow``: write the file and reload. ``choice_changed``: what the copy
        of the statistics covers is another now.
        """
        self._c = coordinator
        self._read = read
        self._follow = follow
        self._choice_changed = choice_changed
        self._task: asyncio.Task[None] | None = None
        self._due = 0.0
        self._applying = asyncio.Lock()
        # as it was before the first switch that is not applied yet
        self._before: dict[Switched, list[str]] | None = None
        self._about: Own = {"own": None, "filtered": False, "dialog": False, "sending": None}
        # why the last switches were taken back
        self._error: str | None = None

    @property
    def _data(self) -> InfluxState:
        return self._c.store.data.influx

    @property
    def pending(self) -> bool:
        """Whether a switch waits to be applied."""
        return self._before is not None

    # ---- what is sent ----------------------------------------------------

    def plan(self, about: Own, data: InfluxState | None = None) -> Plan:
        """What is to be sent, with these lines of the user's."""
        data = self._data if data is None else data
        own, filtered = about["own"] or {}, about["filtered"]
        chosen = None
        along: dict[str, tuple[str, str]] = {}
        if filtered:
            along = members(self._c.hass, data["added_areas"], data["added_labels"])
        elif data["mode"] == "chosen":
            chosen = frozenset(
                {*data["entities"], *members(self._c.hass, data["areas"], data["labels"])}
            )
        return Plan(
            own=own,
            names=influx_yaml.names(own),
            theirs=influx_yaml.sends(own),
            chosen=chosen,
            along=along,
            added=frozenset(data["added"]),
            out=frozenset(data["left_out"]),
        )

    def _plan_before(self, about: Own, before: Mapping[Switched, list[str]]) -> Plan:
        """The same as it was before what is not applied yet."""
        data = self._data.copy()
        for key, names in before.items():
            data[key] = names
        return self.plan(about, data)

    def lines(self, about: Own, more: Mapping[str, Any] | None) -> dict[str, Any] | None:
        """What our file has to say, checked with Home Assistant's own filter."""
        plan = self.plan(about)
        wanted = plan.lines(more)
        both: dict[str, Any] = {}
        influx_filter.merge(both, plan.own)
        influx_filter.merge(both, wanted or {})
        ours = influx_yaml.sends(both)
        if plan.theirs and ours:
            present = self._c.hass.states.async_entity_ids()
            if any(ours(e) and not plan.sends(e) for e in present):
                # rather nothing of ours than more than was meant
                _LOGGER.warning("The switches for InfluxDB do not fit the lines in YAML")
                return influx_filter.lines(None, (), more)
        return wanted

    # ---- the list --------------------------------------------------------

    async def _async_state(self, connected: bool, about: Own) -> str:
        """Whether something can be switched, and why not."""
        own = about["own"]
        if not connected:
            return "not_connected"
        if own is None and about["filtered"]:
            return "unreadable"
        if influx_yaml.sends(own or {}) is None:
            return "refused"
        if not self._c.packages.available:
            return "packages"
        ours: dict[str, Any] = {side: {"entities": []} for side in ("include", "exclude")}
        if self._data["by_hand"] or not influx_filter.fits(own or {}, ours):
            return "by_hand"
        free = await self._c.hass.async_add_executor_job(influx_filter.free, self._c.packages)
        return "ready" if free else "by_hand"

    async def async_list(self) -> Listed:
        """Every entity with its switch."""
        connected, about = await self._read()
        self._about = about
        state = await self._async_state(connected, about)
        found: Listed = {
            "state": state,
            "rows": [],
            "patterns": [],
            "sent": None,
            "total": 0,
            "pending": self.pending,
            "error": self._error,
            "analysed": False,
            "own_filter": bool(about["filtered"]),
            "auto": None,
        }
        if state in ("not_connected", "unreadable", "refused"):
            return found
        plan = self.plan(about)
        before = self._plan_before(about, self._before) if self._before else None
        if state != "ready":
            # nothing of ours can stand beside the user's lines: they alone count
            plan = replace(plan, chosen=None, along={}, added=frozenset(), out=frozenset())
        facts = [
            self._c.entity_facts(e, info)
            for e, info in ((self._c.store.data.analysis or {}).get("entities") or {}).items()
        ]
        present = set(self._c.hass.states.async_entity_ids())
        patterns, hints = self._advice(plan, facts, present)
        rows = self._rows(plan, before, present, hints)
        found["rows"], found["patterns"] = rows, patterns
        found["sent"] = sum(row["sent"] for row in rows if "gone" not in row)
        found["total"] = len(present)
        found["analysed"] = bool(facts)
        found["auto"] = self._auto(plan)
        return found

    def _rows(
        self,
        plan: Plan,
        before: Plan | None,
        present: set[str],
        hints: Mapping[str, influx_advice.Candidate],
    ) -> list[Row]:
        registry, devices = er.async_get(self._c.hass), dr.async_get(self._c.hass)
        # what was switched stays in the list without a state too: it can be taken back
        switched = {n for n in (*plan.added, *plan.out) if not influx_filter.is_glob(n)}
        youngest = time.time() - NEW
        rows: list[Row] = []
        for entity_id in sorted(present | switched):
            why, by = plan.why(entity_id)
            row: Row = {"id": entity_id, "sent": plan.sends(entity_id), "why": why}
            if by is not None:
                row["by"] = by
            if why in ("named", "shut_out"):
                row["locked"] = True
            if why in ("on", "off"):
                row["changed"] = True
            if before is not None and before.sends(entity_id) != row["sent"]:
                row["pending"] = True
            if entity_id not in present:
                row["gone"] = True
            if (entry := registry.async_get(entity_id)) is not None:
                if (created := entry.created_at.timestamp()) > youngest:
                    row["new"] = created
                device = devices.async_get(entry.device_id) if entry.device_id else None
                if device is not None:
                    row["device_id"] = device.id
                    row["device"] = device.name_by_user or device.name or device.id
            if (hint := hints.get(entity_id)) is not None:
                row["hint"] = hint["reason"]
                if hint["share"] is not None:
                    row["share"] = hint["share"]
            rows.append(row)
        return rows

    def _advice(
        self, plan: Plan, facts: list[EntityFacts], present: set[str]
    ) -> tuple[list[Pattern], dict[str, influx_advice.Candidate]]:
        """What need not go there: single entities, and patterns with what was left out so."""

        def can_leave(name: str, entity_id: str) -> bool:
            pattern = influx_filter.is_glob(name)
            held = plan.named(entity_id) or (pattern and entity_id in plan.added)
            return not held and (plan.takes_patterns or not pattern)

        found = influx_advice.candidates(facts, present, plan.sends, can_leave)
        patterns: list[Pattern] = [
            {"id": name, "example": name, "count": 0, "share": None, "sent": False}
            for name in sorted(plan.out)
            if influx_filter.is_glob(name)
        ]
        hints = {}
        for one in found:
            if not influx_filter.is_glob(one["id"]):
                hints[one["id"]] = one
            elif not one["by_hand"]:
                patterns.append(
                    {
                        "id": one["id"],
                        "example": one["example"],
                        "count": one["count"],
                        "share": one["share"],
                        "sent": True,
                    }
                )
        return patterns, hints

    def _auto(self, plan: Plan) -> Auto:
        """What happens to an entity that is new."""
        data, names = self._data, plan.names
        areas, labels = data["added_areas"], data["added_labels"]
        inside: list[str] = []
        outside: list[str] = []
        if plan.chosen is not None:
            kind, areas, labels = "some", data["areas"], data["labels"]
        elif names is not None and not influx_yaml.is_empty(names):
            inside, outside = (
                [*names[side]["domains"], *names[side]["entity_globs"]] for side in _BOTH
            )
            kind = "some" if any(names["include"].values()) and (inside or not outside) else "rest"
        else:
            kind, areas, labels = "all", [], []
        rooms, tags = ar.async_get(self._c.hass), lr.async_get(self._c.hass)
        return {
            "kind": kind,
            "yaml": inside if kind == "some" else outside,
            "area_ids": areas,
            "label_ids": labels,
            "areas": [a.name for i in areas if (a := rooms.async_get_area(i))],
            "labels": [tag.name for i in labels if (tag := tags.async_get_label(i))],
        }

    # ---- the switches ----------------------------------------------------

    async def _async_ready(self) -> Own:
        """The user's lines, where something can be switched."""
        connected, about = await self._read()
        state = await self._async_state(connected, about)
        if state != "ready":
            raise InfluxError("not_connected" if state == "not_connected" else "lines")
        self._about = about
        return about

    async def async_unsent(self, entities: Iterable[str]) -> list[str]:
        """Those of the entities Home Assistant does not send."""
        connected, about = await self._read()
        plan = self.plan(about)
        if await self._async_state(connected, about) != "ready":
            # as in async_list: the user's lines alone count
            plan = replace(plan, chosen=None, along={}, added=frozenset(), out=frozenset())
        return [e for e in entities if not plan.sends(e)]

    async def async_switch(self, names: Iterable[str], *, on: bool) -> Listed:
        """Send these entities or patterns, or send them no longer. What is there stays."""
        about = await self._async_ready()
        data = self._data
        plan = self.plan(about)
        single = {n for n in names if not influx_filter.is_glob(n)}
        patterns = set(names) - single
        if any(map(plan.shut_out if on else plan.named, single)):
            raise InfluxError("named")
        self._remember()
        listed = plan.chosen is not None
        if on:
            data["left_out"] = sorted({*data["left_out"]} - single - patterns)
            # only what differs from the user's lines is kept
            both: tuple[Switched, ...] = ("entities", "added") if listed else ("added",)
            for key in both:
                now = self.plan(about)
                data[key] = sorted({*data[key], *(e for e in single if not now.sends(e))})
        else:
            data["added"] = sorted({*data["added"]} - single)
            if listed:
                data["entities"] = sorted({*data["entities"]} - single)
            now = self.plan(about)
            data["left_out"] = sorted(
                {*data["left_out"], *patterns, *(e for e in single if now.sends(e))}
            )
        self._c.renames.remember()
        self._soon()
        return await self.async_list()

    async def async_along(self, areas: Iterable[str], labels: Iterable[str]) -> Listed:
        """Beside the user's filter: areas and labels whose entities come along."""
        await self._async_ready()
        self._remember()
        self._data["added_areas"] = sorted(set(areas))
        self._data["added_labels"] = sorted(set(labels))
        self._soon()
        return await self.async_list()

    def _remember(self) -> None:
        self._error = None
        if self._before is None:
            self._before = {k: list(self._data[k]) for k in SWITCHED}

    def _soon(self) -> None:
        """Apply it once nothing more is switched for a moment."""
        self._c.store.schedule_save()
        self._due = time.monotonic() + SETTLE
        if self._task is None:
            self._task = self._c.config_entry.async_create_background_task(
                self._c.hass, self._async_wait(), "storage_manager_influx_switches"
            )

    async def _async_wait(self) -> None:
        while (left := self._due - time.monotonic()) > 0:
            await asyncio.sleep(left)
        self._task = None  # what is switched from here on waits for a moment of its own
        try:
            await self.async_apply()
        except (HomeAssistantError, OSError):
            _LOGGER.warning("The switches for InfluxDB were not applied", exc_info=True)

    async def async_apply(self) -> None:
        """Apply what was switched, or take it back when Home Assistant refuses it."""
        async with self._applying:
            before, self._before = self._before, None
            if before is None:
                return
            data = self._data
            present = self._c.hass.states.async_entity_ids()
            old, new = self._plan_before(self._about, before), self.plan(self._about)
            off = {e for e in present if old.sends(e) and not new.sends(e)}
            on = {e for e in present if new.sends(e) and not old.sends(e)}
            now = time.time()
            try:
                reloaded = await self._follow()
                if data["by_hand"]:
                    raise InfluxError("lines")
            except (InfluxError, OSError) as err:
                for key, names in before.items():
                    data[key] = names
                self._before = None
                self._error = err.key if isinstance(err, InfluxError) else "lines"
                _LOGGER.warning("What goes to InfluxDB stays as it was: %s", err)
                await self._follow()
                self._c.store.schedule_save()
                self._c.async_update_listeners()
                return
            self._applied(on, off, now, reloaded)
            was, left = set(before["left_out"]), set(data["left_out"])
            for action, count in (
                ("influx_left_out", len(off | (left - was))),
                ("influx_sent_again", len(on | (was - left))),
            ):
                if count:
                    self._c.store.log(action, 0, {"count": count})
            if before["entities"] != data["entities"]:
                self._choice_changed()
            self._c.store.schedule_save()
            self._c.async_update_listeners()

    def _applied(self, on: set[str], off: set[str], now: float, reloaded: bool) -> None:
        """Note since when what is not sent, and what was off for a moment only."""
        data = self._data
        since = {e: at for e, at in data["off_at"].items() if now - at < SOON_AGAIN}
        # without a reload Home Assistant went on as before
        again = {e: since[e] for e in on if e in since} if reloaded else {}
        since = {e: at for e, at in since.items() if e not in on}
        if reloaded:
            since |= dict.fromkeys(off, now)
        data["off_at"] = since
        if again:
            open_ = data["refill"]
            data["refill"] = {
                "from": min(open_["from"] if open_ else now, *again.values()),
                "to": time.time(),
                "entities": sorted({*(open_["entities"] if open_ else ()), *again}),
            }

    def follow_rename(self, old: str, new: str) -> bool:
        """An entity got another id: its switch follows."""
        moved = False
        followed: tuple[Switched, ...] = ("added", "left_out", "entities")
        holders: list[InfluxState | dict[Switched, list[str]]] = [self._data]
        if self._before is not None:
            holders.append(self._before)
        for holder in holders:
            for key in followed:
                if old in holder[key]:
                    holder[key] = sorted({new if e == old else e for e in holder[key]})
                    moved = True
        return moved
