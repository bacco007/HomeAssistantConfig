"""Which entities' values InfluxDB does not take, why, and the way out of it.

Home Assistant writes a refused value to the log with InfluxDB 1, and says
nothing at all with 2 and 3 (tried on 1.13.2, 2.10.3 and 3 Core). With 3 a
refused value takes along all others sent in the same moment.

Once a night one question tells the newest value InfluxDB has of each entity.
Where that is older than the entity's state, the state is written once more, as
Home Assistant sends it: that changes nothing where it arrived, and otherwise
the answer names the reason. So only entities are named that were refused then.

The reason is mostly a field that holds something else in this table: the first
value there decides whether it is a number or a text. When it is an attribute,
it can be left out for all entities; what the recorder still has is then sent.
"""

from __future__ import annotations

import asyncio
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
import logging
import re
import time
from typing import TYPE_CHECKING, Any, TypedDict

from homeassistant.core import State, split_entity_id

from . import influx_check
from .influx_check import Way
from .influx_client import MEASUREMENT, InfluxClient, InfluxError, point, quoted, quoted_text, tag
from .influx_watch import Convert, InfluxWatch, made_of
from .store import Healed, Refusal, Refused, is_damaged

if TYPE_CHECKING:
    from collections.abc import Awaitable, Callable

    from .coordinator import StorageCoordinator
    from .influx_keep import Target

_LOGGER = logging.getLogger(__name__)

DAY = 86400
# states older than this are not asked for: they were, the night after they came
WINDOW = 25 * 3600
# a value waits a moment before Home Assistant sends it
LATE = 60
# written at the same time: InfluxDB 3 answers only once a second
AT_ONCE = 8
# how long the page says that an entity arrives again
HEALED_SHOWN = 7 * DAY

# versions 1 and 2, and version 3
_CONFLICTS = (
    re.compile(
        r'input field "(?P<field>.+?)" on .*? is type (?P<sent>\w+), .*? type (?P<held>\w+)'
    ),
    re.compile(
        r"column type for column '(?P<field>.+?)', "
        r"expected [\w:]*?(?P<held>\w+), got [\w:]*?(?P<sent>\w+)(?!\w|:)"
    ),
)


class Row(TypedDict):
    """An entity InfluxDB refuses, for the panel."""

    id: str
    # attribute, value, limit or other
    reason: str
    # the attribute, or for "value" the table
    name: str
    # what Home Assistant sends and InfluxDB holds: "float", "string", "integer" …
    sent: str | None
    held: str | None
    # InfluxDB's own words, where the reason is another
    detail: str
    # its last value that arrived; None: none did, or that is not known
    since: float | None
    never: bool


class Status(TypedDict):
    """What the page shows about refused values."""

    at: float | None
    running: bool
    # why it could not be looked
    error: str | None
    rows: list[Row]
    # the attributes left out
    ignored: list[str]
    healed: dict[str, Healed]


@dataclass(frozen=True)
class _Try:
    """The state of an entity as Home Assistant sends it."""

    state: State
    made: Mapping[str, Any]
    line: str


def _said(detail: str) -> str:
    """InfluxDB's words out of an answer that may be cut off."""
    text = detail.replace('\\"', '"').replace("\\u0027", "'").strip()
    text = text.partition(" ")[2] if text[:3].isdigit() else text
    for name in ("error_message", "message", "error"):
        _before, found, said = text.partition(f'"{name}":"')
        if found:
            return said.partition('","')[0].removesuffix('"}').strip()
    return text


def explain(state: State, made: Mapping[str, Any], detail: str, plain: Iterable[str]) -> Refusal:
    """Why a point was refused. ``plain``: the fields of the state without attributes."""
    said = _said(detail)
    found: Refusal = {
        "reason": "limit" if "limit" in said.lower() else "other",
        "name": str(made["measurement"]),
        "sent": None,
        "held": None,
        "detail": said,
        "since": None,
        "never": False,
    }
    if not (match := next((m for one in _CONFLICTS if (m := one.search(said))), None)):
        return found
    name = match["field"]
    found["sent"], found["held"] = match["sent"], match["held"]
    if name in plain:
        found["reason"] = "value"
        return found
    # Home Assistant puts something behind the name of some attributes
    for ending in ("", "_", "_str", "__str"):
        attribute = name.removesuffix(ending)
        if name.endswith(ending) and attribute in state.attributes:
            return {**found, "reason": "attribute", "name": attribute}
    return found


def _unit(state: State) -> dict[str, Any]:
    """The unit alone: without it the state would go to another table."""
    unit = state.attributes.get("unit_of_measurement")
    return {} if unit is None else {"unit_of_measurement": unit}


class InfluxRefused:
    """The nightly look, what it found, and the attributes left out."""

    def __init__(
        self,
        coordinator: StorageCoordinator,
        target: Callable[[], Awaitable[Target]],
        watch: InfluxWatch,
        precision: Callable[[], str],
        sends: Callable[[], Callable[[str], bool] | None],
    ) -> None:
        """``sends``: which entities Home Assistant sends now."""
        self._c = coordinator
        self._target = target
        self._watch = watch
        self._precision = precision
        self._sends = sends
        self._lock = asyncio.Lock()
        # looks begun and not over
        self._open = 0

    @property
    def _data(self) -> Refused:
        return self._c.store.data.influx["refused"]

    @property
    def running(self) -> bool:
        """Whether it looks, or adds what was missing, just now."""
        return self._open > 0

    # ---- for the panel ---------------------------------------------------

    def _still(self) -> dict[str, Refusal]:
        """Those of the last look that are still sent."""
        sends = self._sends()
        return {e: r for e, r in self._data["entities"].items() if sends is None or sends(e)}

    def status(self) -> Status:
        """What the page shows, without asking InfluxDB."""
        data, young = self._data, time.time() - HEALED_SHOWN
        return {
            "at": data["at"],
            "running": self.running,
            "error": data["error"],
            "rows": [{"id": e, **r} for e, r in sorted(self._still().items())],
            "ignored": list(data["ignored"]),
            "healed": {e: h for e, h in data["healed"].items() if h["at"] > young},
        }

    def problem(self) -> bool:
        """Whether values are refused, for the problem sensor."""
        return bool(self._still())

    def follow_rename(self, old: str, new: str) -> bool:
        """An entity got another id."""
        moved = False
        held: tuple[dict[str, Any], ...] = (self._data["entities"], self._data["healed"])
        for names in held:
            if old in names:
                names[new] = names.pop(old)
                moved = True
        return moved

    # ---- the look --------------------------------------------------------

    def start(self, heal: Mapping[str, str] | None = None) -> None:
        """Look in the background. ``heal``: entities and the attribute just left out for them."""
        self._open += 1
        self._c.config_entry.async_create_background_task(
            self._c.hass, self._async_run(heal or {}), "storage_manager_influx_refused"
        )

    async def async_check(self) -> None:
        """Look now."""
        self._open += 1
        await self._async_run({})

    async def _async_run(self, heal: Mapping[str, str]) -> None:
        data = self._data
        try:
            async with self._lock:
                self._c.async_update_listeners()
                way = await self._async_way()
                back = await self._async_look(way)
                await self._async_heal(way, {**dict.fromkeys(back), **heal})
                data["error"] = None
        except InfluxError as err:
            _LOGGER.debug("Refused values not looked for: %s (%s)", err.key, err.detail)
            data["error"] = err.key
        except Exception:  # noqa: BLE001 - logged; the next night tries again
            _LOGGER.warning("Refused values were not looked for", exc_info=True)
            data["error"] = "failed"
        finally:
            self._open -= 1
        self._c.store.schedule_save()
        self._c.async_update_listeners()
        if self.problem() is not ("influxdb_refused" in (self._c.data or {}).get("problems", ())):
            await self._c.async_request_refresh()  # the problem sensor

    async def _async_way(self) -> Way:
        target = await self._target()
        if target.connection is None:
            raise InfluxError("not_connected")
        data = self._data
        if data["target"] != target.connection.target:
            # another database: what the one before refused says nothing about it
            data["target"] = target.connection.target
            data["entities"], data["healed"], data["at"] = {}, {}, None
        convert, sends = self._watch.sender()
        if not sends:
            raise InfluxError("not_sending")
        if convert is None:
            raise InfluxError("version")
        client = InfluxClient(self._c.hass, target.connection)
        await client.async_version()  # away: said at once
        return Way(client, convert, self._precision(), target.own)

    def _tries(self, way: Way, entities: Iterable[str]) -> dict[str, _Try]:
        """The state of these entities, where Home Assistant sends it."""
        found = {}
        for entity_id in entities:
            state = self._c.hass.states.get(entity_id)
            if state is None or (made := made_of(state, way.convert)) is None:
                continue
            if line := point(made, way.precision, way.client.connection.api):
                found[entity_id] = _Try(state, made, line)
        return found

    @staticmethod
    async def _async_tables(way: Way) -> list[tuple[str, str]]:
        """The fields to ask for, each with its tables.

        Version 3 answers with an error when the field is a number in one table
        and a text in another (tried on 3.12.4), and the copied statistics have a
        number in "state": only tables that hold the same are asked together.
        """
        if not (await way.client.async_version() or "").startswith("3"):
            return [("value", "/.*/"), ("state", "/.*/")]
        alike: dict[tuple[str, str], list[str]] = {}
        for series in await way.client.async_query("SHOW FIELD KEYS"):
            for name, kind in series.get("values", ()):
                if name in ("value", "state") and series["name"] != MEASUREMENT:
                    alike.setdefault((name, kind), []).append(quoted(series["name"]))
        return [(name, ", ".join(tables)) for (name, _kind), tables in alike.items()]

    async def _async_newest(self, way: Way) -> dict[str, float]:
        """Entity -> the time of the newest value InfluxDB has, of the last day."""
        found: dict[str, float] = {}
        since = int(time.time()) - WINDOW
        for name, tables in await self._async_tables(way):
            for series in await way.client.async_query(
                f"SELECT last({quoted(name)}) FROM {tables} WHERE time >= {since}s "
                f"GROUP BY {tag('domain')}, {tag('entity_id')}"
            ):
                tags = series.get("tags") or {}
                if tags.get("domain") and tags.get("entity_id"):
                    entity_id = f"{tags['domain']}.{tags['entity_id']}"
                    at = float(series["values"][0][0])
                    found[entity_id] = max(at, found.get(entity_id, at))
        return found

    async def _async_look(self, way: Way) -> list[str]:
        """Find what does not arrive, and ask for the reason by sending it once more.

        Returns the entities that arrive again.
        """
        data, now, before = self._data, time.time(), self._still()
        newest = await self._async_newest(way)
        states = self._c.hass.states
        names = [
            state.entity_id
            for state in states.async_all()
            # a refusal that is known is looked at again however old the state is
            if state.entity_id in before
            or (
                (at := state.last_updated.timestamp()) > now - WINDOW
                and newest.get(state.entity_id, 0.0) < at - LATE
            )
        ]
        tries = self._tries(way, names)
        refused = await self._async_ask(way, tries)
        # without a value to try with nothing is known: what was found stands
        found = {e: old for e, old in before.items() if e not in tries and states.get(e)}
        for entity_id, detail in refused.items():
            one = tries[entity_id]
            why = explain(one.state, one.made, detail, self._plain(one.state, way.convert))
            if (old := before.get(entity_id)) is not None:
                why["since"], why["never"] = old["since"], old["never"]
            else:
                why["since"], why["never"] = await self._async_last(way, entity_id, one)
            found[entity_id] = why
            data["healed"].pop(entity_id, None)
        data["entities"], data["at"] = found, time.time()
        return [e for e in before if e in tries and e not in refused]

    @staticmethod
    def _plain(state: State, convert: Convert) -> set[str]:
        """The fields of the value itself."""
        made = made_of(State(state.entity_id, state.state, _unit(state)), convert)
        return set(made["fields"]) if made else {"value", "state"}

    async def _async_ask(self, way: Way, tries: Mapping[str, _Try]) -> dict[str, str]:
        """Entity -> InfluxDB's answer, for those it refuses; many are asked together."""
        refused: dict[str, str] = {}
        gate = asyncio.Semaphore(AT_ONCE)

        async def ask(names: list[str]) -> list[list[str]]:
            async with gate:
                try:
                    await way.client.async_write([tries[n].line for n in names], way.precision)
                except InfluxError as err:
                    # 400 and 422 are about the values, everything else about the server
                    if err.key != "answer" or not err.detail.startswith(("400", "422")):
                        raise
                    if len(names) == 1:
                        refused[names[0]] = err.detail
                        return []
                    half = len(names) // 2
                    return [names[:half], names[half:]]
            return []

        groups = [sorted(tries)] if tries else []
        while groups:
            groups = [half for made in await asyncio.gather(*map(ask, groups)) for half in made]
        return refused

    async def _async_last(self, way: Way, entity_id: str, one: _Try) -> tuple[float | None, bool]:
        """When its last value arrived, and whether none ever did."""
        domain, name = split_entity_id(entity_id)
        try:
            found = await way.client.async_query(
                f'SELECT "value"::float, "state"::string FROM {quoted(str(one.made["measurement"]))} '
                f"WHERE {tag('domain')} = {quoted_text(domain)} "
                f"AND {tag('entity_id')} = {quoted_text(name)} ORDER BY time DESC LIMIT 1"
            )
        except InfluxError as err:
            _LOGGER.debug("Last value of %s not known: %s", entity_id, err.key)
            return None, False
        times = [float(s["values"][0][0]) for s in found if s.get("values")]
        return (max(times), False) if times else (None, True)

    # ---- the way out -----------------------------------------------------

    def leave(self, attribute: str, *, out: bool) -> dict[str, str]:
        """Note an attribute as left out or sent again; returns the entities it concerns."""
        data = self._data
        data["ignored"] = sorted({*data["ignored"]} - {attribute} | ({attribute} if out else set()))
        if out:
            return {
                e: attribute
                for e, r in self._still().items()
                if r["reason"] == "attribute" and r["name"] == attribute
            }
        for entity_id in [e for e, h in data["healed"].items() if h["attribute"] == attribute]:
            del data["healed"][entity_id]
        return {}

    async def _async_heal(self, way: Way, entities: Mapping[str, str | None]) -> None:
        """Send what the recorder has and InfluxDB does not."""
        store, data = self._c.store, self._data
        ready = self._c.database_ready and not is_damaged(store.data.integrity)
        for entity_id, attribute in entities.items():
            if entity_id in data["entities"]:
                continue  # refused for another reason as well
            sent = 0
            if ready:
                found = await influx_check.async_check(
                    self._c.hass, way, entity_id, time.time(), lambda: store.closed
                )
                sent = found.written
            data["healed"][entity_id] = {"at": time.time(), "points": sent, "attribute": attribute}
