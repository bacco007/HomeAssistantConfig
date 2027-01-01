"""Does Home Assistant's nightly purge keep up with the retention?

Every night at 04:12 the recorder deletes what is older than its number of
days. When that fails or never gets to its end, the database grows although
nothing records more than before. Every analysis therefore looks at the oldest
row the recorder should have deleted by now.

Old rows alone prove nothing: after a shorter retention or an Undo they wait
for the next night. So the backlog must outlast two nights with the same
number of days, and must not be shrinking (a large first purge takes a while).
The number is the one the recorder runs with, so entities kept longer
(keep_longer.py) are not a backlog.
"""

from __future__ import annotations

from collections.abc import Iterable
from datetime import datetime, timedelta
import logging
import time
from typing import TYPE_CHECKING, NotRequired, TypedDict

from homeassistant.helpers.recorder import get_instance
from homeassistant.util import dt as dt_util

from . import database, safety
from .analysis_types import Analysis
from .store import Backlog, is_damaged

if TYPE_CHECKING:
    from .coordinator import StorageCoordinator

_LOGGER = logging.getLogger(__name__)

DAY = 86400
# one night missed is no fault: the oldest row may be this much too old
SLACK_DAYS = 3
CONFIRM_AFTER = 2 * DAY  # two nights with the same number of days
SAMPLE_EVERY = 20 * 3600  # one count per day ...
SAMPLES = 7  # ... over a week
SHRUNK = 0.9  # fewer than this share of the rows a week ago: it is getting there

PURGE_AT = (4, 12)  # local time of the recorder's nightly purge
PURGE_NEEDS = timedelta(hours=2)  # stopped sooner after its start: cut short
NIGHTS = 3

# states of the watch
OFF = "off"
KEEPS_UP = "ok"
WAITS = "waits"
SHRINKS = "shrinks"
STUCK = "stuck"

# why it is stuck, as far as can be told from here
DAMAGED = "damaged"
SPACE = "space"
OFFLINE = "offline"

Run = tuple[datetime, datetime | None, bool]


def follow(
    before: Backlog | None,
    *,
    oldest: float | None,
    rows: int,
    keep_days: int,
    now: float,
) -> Backlog | None:
    """The backlog after an analysis (a new dict, pure); None: there is none."""
    if oldest is None or now - oldest <= (keep_days + SLACK_DAYS) * DAY:
        return None
    since, samples = now, []
    if before is not None and before["keep_days"] == keep_days:
        since, samples = before["since"], [list(s) for s in before["samples"]]
    if not samples or now - samples[-1][0] >= SAMPLE_EVERY:
        samples = [*samples, [now, rows]][-SAMPLES:]
    return {
        "since": since,
        "keep_days": keep_days,
        "oldest": oldest,
        "rows": rows,
        "samples": samples,
        "at": now,
        "cause": None,
    }


def state(backlog: Backlog | None) -> str:
    """What the backlog means (pure)."""
    if backlog is None:
        return KEEPS_UP
    if backlog["at"] - backlog["since"] < CONFIRM_AFTER:
        return WAITS
    if backlog["rows"] < backlog["samples"][0][1] * SHRUNK:
        return SHRINKS
    return STUCK


def purge_times(now: datetime) -> list[datetime]:
    """The last nights' purge times that are long enough ago to judge."""
    local = dt_util.as_local(now)
    first = local.replace(hour=PURGE_AT[0], minute=PURGE_AT[1], second=0, microsecond=0)
    nights = (first - timedelta(days=n) for n in range(NIGHTS + 1))
    return [night for night in nights if night + PURGE_NEEDS <= now][:NIGHTS]


def offline(runs: Iterable[Run], nights: list[datetime]) -> bool:
    """Whether Home Assistant was off or stopped soon after the start of every purge.

    A run that ended without a goodbye (a power cut) has the time of the next
    start as its end. When it really ended is unknown, so it proves nothing.
    """
    known = list(runs)

    def cut(night: datetime) -> bool:
        return not any(
            start <= night and (end is None or unclean or end >= night + PURGE_NEEDS)
            for start, end, unclean in known
        )

    return bool(known) and bool(nights) and all(cut(night) for night in nights)


class PurgeStatus(TypedDict):
    """How the nightly purge gets on; the figures only with a backlog."""

    # OFF, KEEPS_UP, WAITS, SHRINKS or STUCK
    state: str
    cause: NotRequired[str | None]
    # the age of the oldest row
    days: NotRequired[int]
    keep_days: NotRequired[int]
    rows: NotRequired[int]


class PurgeWatch:
    """Follow the rows the nightly purge should have deleted."""

    def __init__(self, coordinator: StorageCoordinator) -> None:
        """Keep the coordinator: hass, store and the data come from it."""
        self._c = coordinator

    async def async_update(self, analysis: Analysis) -> None:
        """Compare the oldest rows with the retention after an analysis."""
        data = self._c.store.data
        obsolete = analysis.get("obsolete") or {}
        if not get_instance(self._c.hass).auto_purge:
            data.purge_backlog = None
            return
        backlog = follow(
            data.purge_backlog,
            oldest=obsolete.get("oldest"),
            rows=int(obsolete.get("states") or 0) + int(obsolete.get("events") or 0),
            keep_days=int(obsolete.get("keep_days") or 0),
            now=time.time(),
        )
        if backlog is not None and state(backlog) == STUCK:
            backlog["cause"] = await self._async_cause()
        data.purge_backlog = backlog

    async def _async_cause(self) -> str | None:
        """Why the purge does not get through; None when it cannot be told from here."""
        if is_damaged(self._c.store.data.integrity):
            return DAMAGED
        if self._c.data and self._c.data["disk"]["free"] < safety.EMERGENCY_BELOW:
            return SPACE
        nights = purge_times(dt_util.utcnow())
        try:
            runs = await database.async_recorder_runs(self._c.hass, nights[-1])
        except Exception as err:  # noqa: BLE001 - only the reason is missing then
            _LOGGER.debug("Reading the recorder's runs failed: %s", err)
            return None
        return OFFLINE if offline(runs, nights) else None

    def status(self) -> PurgeStatus | None:
        """For the health check and the repair issue; None: no analysis has looked yet."""
        if not get_instance(self._c.hass).auto_purge:
            return {"state": OFF}
        obsolete = (self._c.store.data.analysis or {}).get("obsolete") or {}
        if "oldest" not in obsolete:
            return None  # none yet, or one from before 2.1
        backlog = self._c.store.data.purge_backlog
        if backlog is None:
            return {"state": KEEPS_UP}
        return {
            "state": state(backlog),
            "cause": backlog["cause"],
            "days": int((backlog["at"] - backlog["oldest"]) / DAY),
            "keep_days": backlog["keep_days"],
            "rows": backlog["rows"],
        }
