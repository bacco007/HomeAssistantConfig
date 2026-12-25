"""Tie one private grant owner to one exact Zone load. Nothing registers by default (#304).

Withdrawal is the first statement of async_unload_entry: on every supported Core
that is the first integration code to run, before platforms unload and before
any async_on_unload callback (those run only after a successful unload).

Failure states. Cancelled unload: the owner is still closed and drained before
the cancellation surfaces. Drain or platform failure: the owner is closed and
unregistered, and that load can never be registered again. Its entities may keep
working. Core does not reload an entry in FAILED_UNLOAD, so only a restart of
Home Assistant gives it a new load that can take a new owner.
"""

from __future__ import annotations

import asyncio
import logging
from collections.abc import Callable
from contextlib import suppress
from weakref import WeakSet

from homeassistant.config_entries import ConfigEntry, ConfigEntryState
from homeassistant.const import EVENT_HOMEASSISTANT_STOP
from homeassistant.core import Event, HomeAssistant, callback
from homeassistant.util.hass_dict import HassKey

from ._attempt_binding import _SESSION_REVOCATION
from ._attempt_owner import AttemptOwner
from .const import CONF_INSTANCE_TYPE, DOMAIN, INSTANCE_TYPE_ZONE

_LOGGER = logging.getLogger(__name__)


class _Registration:
    __slots__ = ("entry", "owner", "unsubscribe")

    def __init__(self, entry: ConfigEntry, owner: AttemptOwner) -> None:
        self.entry: ConfigEntry = entry
        self.owner: AttemptOwner = owner
        self.unsubscribe: Callable[[], None] | None = None

    def __repr__(self) -> str:
        return "<AttemptOwnerRegistration>"


class _Registry(dict[str, _Registration]):
    """Keyed by entry ID, which repr must never reveal."""

    def __init__(self) -> None:
        super().__init__()
        # Loads (coordinators) that have started to unload or shut down.
        self.withdrawn: WeakSet[object] = WeakSet()

    def __repr__(self) -> str:
        return f"<AttemptOwnerRegistry {len(self)}>"


_REGISTRATIONS: HassKey[_Registry] = HassKey("abcemergency.attempts.registrations")


def async_register_attempt_owner(
    hass: HomeAssistant, entry: ConfigEntry, owner: AttemptOwner
) -> bool:
    """Bind an unused owner to the current load of a loaded Zone entry, or refuse."""
    registry: _Registry | None = hass.data.get(_REGISTRATIONS)
    coordinator: object | None = owner._coordinator
    if (
        not _SESSION_REVOCATION
        or hass.is_stopping
        or owner._closed
        or owner._hass is not hass
        or owner._entry is not entry
        or entry.domain != DOMAIN
        or entry.data.get(CONF_INSTANCE_TYPE) != INSTANCE_TYPE_ZONE
        or hass.config_entries.async_get_entry(entry.entry_id) is not entry
        or entry.state is not ConfigEntryState.LOADED
        or entry.disabled_by is not None
        or coordinator is None
        or hass.data.get(DOMAIN, {}).get(entry.entry_id) is not coordinator
        or (
            registry is not None
            and (
                entry.entry_id in registry
                or coordinator in registry.withdrawn
                or any(other.owner is owner for other in registry.values())
            )
        )
    ):
        return False
    if registry is None:
        registry = hass.data[_REGISTRATIONS] = _Registry()
    registration = registry[entry.entry_id] = _Registration(entry, owner)

    @callback
    def shutdown(_: Event) -> None:
        registration.unsubscribe = None
        if (withdrawn := _withdraw(hass, entry)) is not None:
            hass.async_create_task(_drain_logged(withdrawn), eager_start=False)

    registration.unsubscribe = hass.bus.async_listen_once(EVENT_HOMEASSISTANT_STOP, shutdown)
    return True


def _withdraw(hass: HomeAssistant, entry: ConfigEntry) -> AttemptOwner | None:
    """Synchronously close and revoke this exact entry's owner, if any."""
    registry: _Registry | None = hass.data.get(_REGISTRATIONS)
    if registry is None:
        return None
    registration = registry.get(entry.entry_id)
    if registration is None or registration.entry is not entry:
        return None
    del registry[entry.entry_id]
    owner = registration.owner
    owner.withdraw()
    registry.withdrawn.add(owner._coordinator)
    if registration.unsubscribe is not None:
        registration.unsubscribe()
        registration.unsubscribe = None
    return owner


async def _drain(hass: HomeAssistant, owner: AttemptOwner) -> None:
    """Finish closing even if the caller is cancelled, then re-raise it."""
    task = hass.async_create_task(owner.async_close())
    try:
        await asyncio.shield(task)
    except asyncio.CancelledError:
        while not task.done():
            with suppress(asyncio.CancelledError):
                await asyncio.wait([task])
        # Cancellation wins over a drain failure, which must not go unretrieved.
        if not task.cancelled():
            task.exception()
        raise


async def _drain_logged(owner: AttemptOwner) -> None:
    try:
        await owner.async_close()
    except Exception:
        # No ID, session or exception text: it may carry private details.
        _LOGGER.error("Could not finish closing a private ABC Emergency grant")


async def async_withdraw_attempt_owner(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Withdraw before the first await, then drain. A no-op with no owner."""
    if (owner := _withdraw(hass, entry)) is not None:
        await _drain(hass, owner)
