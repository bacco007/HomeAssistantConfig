"""Error texts for actions and buttons.

The panel reads the short keys of its errors (``schema_unknown``,
``emergency_targets``) and shows its own text. An action in an automation or
a button press shows the error itself: there the keys become translated texts.
"""

from __future__ import annotations

import asyncio
from collections.abc import Iterator
from contextlib import contextmanager
from typing import Literal

from homeassistant.exceptions import HomeAssistantError

from .const import DOMAIN

# the message the services raise -> the translation key under "exceptions"
KNOWN = {
    "Another cleanup is running": "busy",
    "schema_unknown": "schema_unknown",
    "emergency_targets": "emergency_targets",
    "emergency_server": "emergency_server",
    "emergency_not_needed": "emergency_not_needed",
    "orphans_not_ready": "orphans_not_ready",
    "recorder_stopped": "recorder_stopped",
    "recorder_stuck": "recorder_stuck",
}


@contextmanager
def for_people() -> Iterator[None]:
    """Turn a known short error into a translated one."""
    try:
        yield
    except HomeAssistantError as err:
        key = KNOWN.get(str(err)) if err.translation_key is None else None
        if key is None:
            raise
        raise HomeAssistantError(translation_domain=DOMAIN, translation_key=key) from err
    except RuntimeError as err:
        # the recorder before its first connection: said, not a stack trace
        if "connection has not been established" not in str(err):
            raise
        raise HomeAssistantError(
            translation_domain=DOMAIN, translation_key="database_unavailable"
        ) from err


def blocked(reason: str, *, what: str) -> HomeAssistantError:
    """A safety step stopped the action: nothing was changed or deleted."""
    return HomeAssistantError(
        translation_domain=DOMAIN, translation_key=what, translation_placeholders={"reason": reason}
    )


def stopped_by_unload(err: BaseException) -> bool:
    """A step stopped because the entry unloads (the closed lock), not a failure."""
    return isinstance(err, HomeAssistantError) and err.translation_key == "not_loaded"


class ClosingLock(asyncio.Lock):
    """The lock every database change runs under; closed when the entry unloads.

    Unloading takes the lock and closes it: a change still waiting for it
    (the nightly run, a queued cleanup) wakes up, finds it closed and stops
    instead of waiting for ever or changing the database beside the next
    instance. A failed unload opens it again.
    """

    closed = False
    # the unload is waiting for the lock: changes queued before it stop too
    # (an asyncio lock serves its waiters in order, so they would come first)
    closing = False

    async def acquire(self) -> Literal[True]:
        """Take the lock, or stop when it was closed (or is closing) while waiting."""
        await super().acquire()
        if self.closed or self.closing:
            self.release()
            raise HomeAssistantError(translation_domain=DOMAIN, translation_key="not_loaded")
        return True

    async def async_close(self) -> None:
        """Wait for the running change, then close: no change starts any more."""
        self.closing = True
        try:
            await super().acquire()
            self.closed = True
            self.release()
        finally:
            self.closing = False

    def reopen(self) -> None:
        """A failed unload: changes may run again."""
        self.closed = False
        self.closing = False


def raise_if_busy(lock: ClosingLock) -> None:
    """A change cannot start now: the entry unloads (not_loaded) or another runs (busy)."""
    if lock.closed or lock.closing:
        raise HomeAssistantError(translation_domain=DOMAIN, translation_key="not_loaded")
    if lock.locked():
        raise HomeAssistantError("Another cleanup is running")
