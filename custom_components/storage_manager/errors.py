"""Error texts for actions and buttons.

The panel reads the short keys of its errors (``schema_unknown``,
``emergency_targets``) and shows its own text. An action in an automation or
a button press shows the error itself: there the keys become translated texts.
"""

from __future__ import annotations

import asyncio
from collections.abc import Iterator
from contextlib import contextmanager
from typing import TYPE_CHECKING, Literal

from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.translation import async_get_translations

from .const import DOMAIN

if TYPE_CHECKING:
    from .safety import Blocked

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
    "keep_longer_yaml": "keep_longer_yaml",
    "keep_longer_purge_off": "keep_longer_purge_off",
    "keep_longer_only": "keep_longer_only",
    "Analysis stopped": "analysis_stopped",
    "Recorder tasks are not available": "recorder_tasks_missing",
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


def human_size(value: float | None, language: str = "en") -> str:
    """Bytes for a text, with the decimal comma where the language has one."""
    value = float(value or 0)
    for unit in ("B", "KB", "MB", "GB"):
        if value < 1024 or unit == "GB":
            text = f"{value:.0f} {unit}" if unit == "B" else f"{value:.1f} {unit}"
            break
        value /= 1024
    # the decimal comma of the languages this integration speaks besides English
    return text if language.split("-")[0] == "en" else text.replace(".", ",")


async def async_blocked(hass: HomeAssistant, stopped: Blocked, *, what: str) -> HomeAssistantError:
    """A safety step stopped the action: nothing was changed or deleted.

    The reason is a sentence in Home Assistant's language; one that has none
    yet stays the short key.
    """
    reason, detail = str(stopped["reason"]), str(stopped.get("detail") or "")
    if reason == "no_space" and detail.isdigit():
        detail = human_size(int(detail), hass.config.language)
    if (reason, detail) == ("undo_failed", "purge"):
        reason = "undo_failed_purge"
    texts = await async_get_translations(hass, hass.config.language, "exceptions", {DOMAIN})
    said = texts.get(f"component.{DOMAIN}.exceptions.stopped_{reason}.message", reason)
    return HomeAssistantError(
        translation_domain=DOMAIN,
        translation_key=what,
        translation_placeholders={"reason": said.replace("{detail}", detail)},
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
