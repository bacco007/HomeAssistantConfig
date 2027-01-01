"""How InfluxDB is doing: whether it answers, how it grows, and what it missed.

Home Assistant gives up a value it cannot send. Four times a minute InfluxDB is
asked for a sign of life; a time without it that is shorter can be missed. After a time without one, what the recorder kept of that time
is sent once more, made into points by Home Assistant's own code: same name,
same tags, same time. A value InfluxDB has already is replaced by itself, so it
does no harm to begin a little early and to end a little late.

An entity that was switched off for a moment only is made up for in the same way.

Once a day the size is noted. Only a whole week with nothing changed says how
much InfluxDB grows.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from functools import partial
import logging
import time
from typing import TYPE_CHECKING, Any

from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import EVENT_STATE_CHANGED
from homeassistant.core import Event, State
from homeassistant.util import dt as dt_util
from homeassistant.util.json import json_loads
from sqlalchemy import bindparam, text
from sqlalchemy.orm import Session

from . import database, influx_sparse
from .influx_client import INFLUX_DOMAIN, Connection, InfluxClient, InfluxError, point
from .store import InfluxState, is_damaged

if TYPE_CHECKING:
    from .coordinator import StorageCoordinator

_LOGGER = logging.getLogger(__name__)

DAY = 86400
# a sign of life has to come within this
TIMEOUT = 10
# before the last sign of life: a value waits a moment before it is sent
EARLY = 60
# after the return: the recorder has written everything by then
LATE = 60
# rows of the recorder sent together
ROWS = 5000
# away for this long is worth a look; an update or a restart of it is shorter
AWAY_LONG = 3600
SAMPLES = 90
SAMPLE_EVERY = DAY - 1800

Convert = Callable[[Event[Any]], dict[str, Any] | None]

_ROWS = (
    "SELECT s.state_id, s.last_updated_ts, m.entity_id, s.state, a.shared_attrs "
    "FROM states s JOIN states_meta m ON m.metadata_id = s.metadata_id "
    "LEFT JOIN state_attributes a ON a.attributes_id = s.attributes_id "
    "WHERE s.last_updated_ts >= :at AND s.last_updated_ts < :end "
    "AND (s.last_updated_ts > :at OR s.state_id > :after) AND s.state IS NOT NULL "
)
_ORDER = "ORDER BY s.last_updated_ts, s.state_id LIMIT :rows"
_ALL_ROWS = text(_ROWS + _ORDER)
_SOME_ROWS = text(f"{_ROWS}AND m.entity_id IN :only {_ORDER}").bindparams(
    bindparam("only", expanding=True)
)


@dataclass(frozen=True)
class _Row:
    """One value of the recorder."""

    state_id: int
    at: float
    entity_id: str
    state: str
    attributes: str | None


def _read(
    session: Session, at: float, after: int, end: float, only: list[str] | None = None
) -> list[_Row]:
    values: dict[str, Any] = {"at": at, "after": after, "end": end, "rows": ROWS}
    if only is not None:
        values["only"] = only
    return [
        _Row(int(i), float(ts), str(entity), str(state), attributes)
        for i, ts, entity, state, attributes in session.execute(
            _ALL_ROWS if only is None else _SOME_ROWS, values
        )
    ]


def made(
    entity_id: str, state: str, attributes: str | None, at: float, convert: Convert
) -> dict[str, Any] | None:
    """The point Home Assistant would have sent for a row of the recorder; None: none."""
    when = dt_util.utc_from_timestamp(at)
    known = json_loads(attributes) if attributes else {}
    return made_of(
        State(
            entity_id,
            state,
            known if isinstance(known, dict) else {},
            last_changed=when,
            last_updated=when,
            validate_entity_id=False,
        ),
        convert,
    )


def made_of(state: State, convert: Convert) -> dict[str, Any] | None:
    """The point Home Assistant sends for a state; None: none."""
    event: Event[Any] = Event(
        EVENT_STATE_CHANGED,
        {"entity_id": state.entity_id, "old_state": None, "new_state": state},
        time_fired_timestamp=state.last_updated.timestamp(),
    )
    return convert(event)


def _points(rows: list[_Row], convert: Convert, precision: str, api: str) -> list[str]:
    """The rows as Home Assistant would have sent them."""
    found = (made(row.entity_id, row.state, row.attributes, row.at, convert) for row in rows)
    return [line for one in found if one and (line := point(one, precision, api))]


class InfluxWatch:
    """Signs of life, sizes, and what is made up for."""

    def __init__(self, coordinator: StorageCoordinator) -> None:
        """Keep the coordinator: hass and store come from it."""
        self._c = coordinator
        self._seen: float | None = None
        self._busy = False
        # the last look found nobody; what is stored may be from before a restart
        self._missed = False

    @property
    def _data(self) -> InfluxState:
        return self._c.store.data.influx

    def follow(self, connection: Connection) -> None:
        """Another database: what was seen of the one before says nothing about it."""
        data = self._data
        if data["watched"] != connection.target:
            data["watched"], data["sizes"] = connection.target, []
            data["filled"] = data["gap"] = data["refill"] = None
            data["steady_since"] = data["rate_before"] = data["shard_rate"] = None
            data["away_since"] = None
            self._seen = None
            self._c.store.schedule_save()

    # ---- is it there ---------------------------------------------------

    async def async_look(self, connection: Connection | None, precision: str) -> None:
        """Ask for a sign of life, and make up for what it missed."""
        data = self._data
        if connection is None:
            if data["away_since"] or data["gap"]:
                data["away_since"] = data["gap"] = None
                self._c.store.schedule_save()
            self._seen = None
            self._missed = False
            return
        if self._busy:
            return
        self.follow(connection)
        self._busy = True
        try:
            client = InfluxClient(self._c.hass, connection, TIMEOUT)
            try:
                await client.async_version()
            except InfluxError as err:
                if err.key == "unreachable":
                    self._gone()
                return
            self._back()
            await self._async_fill(connection, precision)
            await self._async_refill(connection, precision)
        finally:
            self._busy = False

    def _gone(self) -> None:
        data, now = self._data, time.time()
        self._missed = True
        if data["away_since"] is None:
            data["away_since"] = now
            # what was sent before the last change may carry its time in another
            # precision: sent again, it would be there twice
            begin = max((self._seen or self._c.setup_at) - EARLY, data["steady_since"] or 0)
            # away again before the last time was made up for: one time in all
            before = data["gap"][0] if data["gap"] else None
            data["gap"] = [begin if before is None else min(begin, before), None]
            self._c.store.schedule_save()
            self._c.async_update_listeners()
        elif data["gap"]:
            data["gap"][1] = None

    def _switched_off(self) -> bool:
        """The user switched Home Assistant's integration off: nothing is sent on purpose."""
        return any(
            entry.disabled_by is not None
            for entry in self._c.hass.config_entries.async_entries(INFLUX_DOMAIN)
        )

    def away_long(self) -> bool:
        """Whether InfluxDB does not answer, and has not for so long that it needs a look."""
        since = self._data["away_since"]
        return (
            self._missed
            and since is not None
            and time.time() - since >= AWAY_LONG
            and not self._switched_off()
        )

    def sender(self) -> tuple[Convert | None, bool]:
        """Home Assistant's way to make a point; and whether it sends just now."""
        hass = self._c.hass
        sender, sends = hass.data.get(INFLUX_DOMAIN), True
        entries = hass.config_entries.async_entries(INFLUX_DOMAIN)
        for entry in entries:
            sends = entry.state is ConfigEntryState.LOADED
            sender = getattr(entry, "runtime_data", None) if sends else None
        if not entries and sender is None:
            sends = False  # before 2026.3: it tries again once a minute
        convert = getattr(sender, "event_to_json", None)
        return convert if callable(convert) else None, sends

    def _back(self) -> None:
        data = self._data
        self._seen = time.time()
        self._missed = False
        if data["away_since"] is not None:
            data["away_since"] = None
            self._c.store.schedule_save()
            self._c.async_update_listeners()
        gap = data["gap"]
        # Home Assistant itself comes back a little later: missed until then
        if gap and gap[1] is None and (self.sender()[1] or self._switched_off()):
            gap[1] = time.time() + LATE / 2
            self._c.store.schedule_save()

    # ---- what it missed ------------------------------------------------

    async def _async_fill(self, connection: Connection, precision: str) -> None:
        data = self._data
        gap = data["gap"]
        begin, end = gap or (None, None)
        if begin is None or end is None or time.time() < end + LATE / 2:
            return
        convert, sends = self.sender()
        damaged = is_damaged(self._c.store.data.integrity)
        if not sends or not self._c.database_ready or damaged:
            return
        if convert is None:
            # a version of Home Assistant that works differently: said, not guessed
            _LOGGER.warning("What InfluxDB missed cannot be made up for in this Home Assistant")
            data["gap"] = data["filled"] = None
            self._c.store.schedule_save()
            return
        sent = await self._async_send(connection, precision, convert, begin, end)
        if sent is None:
            return  # this time stays open and the next look tries again
        if data["gap"] is not gap:
            return
        data["gap"] = None
        data["filled"] = {"from": begin + EARLY, "to": end, "points": sent}
        self._filled(sent)

    async def _async_refill(self, connection: Connection, precision: str) -> None:
        """What entities missed that were switched off for a moment only (influx_pick.py)."""
        data = self._data
        refill = data["refill"]
        if refill is None or data["gap"] is not None or time.time() < refill["to"] + LATE:
            return
        convert, sends = self.sender()
        damaged = is_damaged(self._c.store.data.integrity)
        if not sends or not self._c.database_ready or damaged:
            return
        begin, end, only = refill["from"], refill["to"] + LATE / 2, refill["entities"]
        sent = 0
        if convert is not None:
            made = await self._async_send(connection, precision, convert, begin, end, only)
            if made is None:
                return
            sent = made
        if data["refill"] is not refill:
            return
        data["refill"] = None
        self._c.store.schedule_save()
        if sent:
            data["filled"] = {"from": begin, "to": refill["to"], "points": sent}
            self._filled(sent)

    def _filled(self, sent: int) -> None:
        # a line that comes and goes must not push the rest out of the activity
        self._c.store.log_daily("influx_filled", 0, sent)
        self._c.store.schedule_save()
        self._c.async_update_listeners()

    async def _async_send(
        self,
        connection: Connection,
        precision: str,
        convert: Convert,
        begin: float,
        end: float,
        only: list[str] | None = None,
    ) -> int | None:
        """Send what the recorder has of this time; None: InfluxDB is away again."""
        client = InfluxClient(self._c.hass, connection)
        at, after, sent = begin, 0, 0
        while rows := await database.async_read(
            self._c.hass, partial(_read, at=at, after=after, end=end, only=only)
        ):
            lines = await self._c.hass.async_add_executor_job(
                _points, rows, convert, precision, client.connection.api
            )
            try:
                if lines:
                    await client.async_write(lines, precision)
                    sent += len(lines)
            except InfluxError as err:
                if err.key != "answer" or not err.detail.startswith(("400", "422")):
                    _LOGGER.debug("Not made up for yet: %s (%s)", err.key, err.detail)
                    return None
                # a single value it does not take; the others are written
                _LOGGER.debug("InfluxDB did not take every value: %s", err.detail)
            at, after = rows[-1].at, rows[-1].state_id
            if len(rows) < ROWS:
                break
        return sent

    # ---- how it grows --------------------------------------------------

    def steady(self) -> None:
        """Something changed that shows in the size: measure from here on."""
        self._data["steady_since"] = time.time()
        self._c.store.schedule_save()

    async def async_measure(self, connection: Connection, *, now: bool = False) -> None:
        """Note the size, once a day or ``now``."""
        self.follow(connection)
        data, at = self._data, time.time()
        samples = data["sizes"]
        if samples and not now and at - samples[-1][0] < SAMPLE_EVERY:
            return
        client = InfluxClient(self._c.hass, connection, TIMEOUT)
        try:
            shards = await client.async_shards()
        except InfluxError as err:
            _LOGGER.debug("Size of InfluxDB not known: %s (%s)", err.key, err.detail)
            return
        if shards is None:
            return
        if data["steady_since"] is None:
            data["steady_since"] = at
        samples.append([at, sum(shards.values())])
        del samples[:-SAMPLES]
        if data["shard_rate"] is None and not data["sparse"]:
            try:
                data["shard_rate"] = await client.async_full_shard(shards, at)
            except InfluxError as err:
                _LOGGER.debug("Shards not known: %s (%s)", err.key, err.detail)
        self._c.store.schedule_save()

    def rate(self) -> float | None:
        """Bytes a day, measured; None: not known yet."""
        data = self._data
        if data["steady_since"] is None:
            return None
        measured = influx_sparse.growth(data["sizes"], data["steady_since"])
        if measured is None and not data["sparse"] and not data["left_out"]:
            shard: float = data["shard_rate"] or 0
            return shard or None
        return measured
