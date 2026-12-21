"""The slow data, saved between restarts so its entities exist from setup.

Entities built from the slow coordinator's data (images, volumes, networks,
schedules, git stacks, settings, each container's vulnerability counts) can
only be added once that data is there, and its first fetch runs in the
background so Home Assistant's startup never waits on it. Until an entity
Home Assistant already knows is added, it shows as no longer provided and
offers deletion. So the last fetched data is saved, and setup starts the slow
coordinator from it marked as not fetched (`last_update_success` False):
the entities are added and unavailable, and registry cleanup, which only acts
on fetched data (`slow_valid`), ignores it. The first real fetch replaces it.

Only a fetch that worked throughout is saved: Home Assistant counts a poll
as successful even when one of its parts failed or came back unconfirmed
(an offline environment's volumes, say), and that part would be saved
empty, leaving its entities out at the next setup. The last clean copy is
kept instead. Whatever is saved, cleanup never acts on it.

A saved copy that's out of date is harmless: entities for things gone since
are removed by cleanup once the real data is in, and new things are added
then as usual.
"""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING, Any

from homeassistant.core import CALLBACK_TYPE, HomeAssistant, callback
from homeassistant.helpers.storage import Store

from .const import DOMAIN

if TYPE_CHECKING:
    from .coordinator import DockhandSlowCoordinator

_LOGGER = logging.getLogger(__name__)

STORAGE_VERSION = 1
# Written at most this often while running (about 250 KB for a large
# install), and always on shutdown and unload.
SAVE_DELAY = 3600

# JSON has no sets and only string keys; the slow data has both
# (fetch_failures, environments by id).
_SET = "__set__"
_PAIRS = "__pairs__"


class _Unsupported(TypeError):
    """A value JSON can't carry back as it was."""


def _encode(value: Any) -> Any:
    if isinstance(value, dict):
        if all(isinstance(key, str) for key in value):
            return {key: _encode(item) for key, item in value.items()}
        return {_PAIRS: [[_encode(k), _encode(v)] for k, v in value.items()]}
    if isinstance(value, (set, frozenset)):
        return {_SET: [_encode(item) for item in value]}
    if isinstance(value, list):
        return [_encode(item) for item in value]
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    raise _Unsupported(type(value).__name__)


def _clean(data: dict[str, Any]) -> bool:
    """No part of the fetch failed or came back unconfirmed."""
    if data.get("fetch_failures"):
        return False
    return not any(
        env.get("fetch_failures") or env.get("unconfirmed")
        for env in (data.get("environments") or {}).values()
    )


def _decode(value: Any) -> Any:
    if isinstance(value, dict):
        if set(value) == {_SET}:
            return {_decode(item) for item in value[_SET]}
        if set(value) == {_PAIRS}:
            return {_decode(k): _decode(v) for k, v in value[_PAIRS]}
        return {key: _decode(item) for key, item in value.items()}
    if isinstance(value, list):
        return [_decode(item) for item in value]
    return value


class SlowSnapshot:
    """One config entry's saved slow data."""

    def __init__(self, hass: HomeAssistant, entry_id: str, version: str) -> None:
        # Keyed by the integration's version: another release's data may
        # not have the shape this one's entities expect.
        self._version = version
        self._store: Store[dict[str, Any]] = Store(
            hass, STORAGE_VERSION, f"{DOMAIN}.{entry_id}.slow_data", private=True
        )
        self._payload: dict[str, Any] | None = None

    async def async_restore(self, slow: DockhandSlowCoordinator) -> bool:
        """Start the coordinator from the saved data, marked as not fetched."""
        saved = await self._store.async_load()
        if not saved or saved.get("version") != self._version:
            return False
        slow.data = _decode(saved["data"])
        slow.last_update_success = False
        return True

    @callback
    def async_track(self, slow: DockhandSlowCoordinator) -> CALLBACK_TYPE:
        """Save each fetched update, at most every SAVE_DELAY."""

        @callback
        def _fetched() -> None:
            if not (slow.last_update_success and slow.data and _clean(slow.data)):
                return
            try:
                payload = {"version": self._version, "data": _encode(slow.data)}
            except _Unsupported as err:
                _LOGGER.debug("Dockhand: slow data not saved, it holds a %s", err)
                return
            self._payload = payload
            self._store.async_delay_save(lambda: payload, SAVE_DELAY)

        return slow.async_add_listener(_fetched)

    async def async_save(self) -> None:
        """Write the latest fetched data now (unload)."""
        if self._payload is not None:
            await self._store.async_save(self._payload)

    async def async_remove(self) -> None:
        await self._store.async_remove()
