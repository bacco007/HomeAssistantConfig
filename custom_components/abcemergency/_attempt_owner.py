"""Inert, single-load owner for an already authorised private Zone grant (#304)."""

from __future__ import annotations

import asyncio
from collections.abc import Callable
from contextlib import suppress

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant

from ._attempt_binding import FixedBinding
from ._attempts import Attempts, AttemptsUnavailable, Snapshot
from .const import DOMAIN


class AttemptOwner:
    """Take exclusive custody of fresh grants, never issue or provision them.

    Event-loop only. The trusted caller must revoke synchronously on withdrawal
    and await async_close on teardown. Neither registration nor wiring lives here.
    """

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        self._hass = hass
        self._entry = entry
        self._coordinator = hass.data.get(DOMAIN, {}).get(entry.entry_id)
        self._lock = asyncio.Lock()
        self._closed = False
        self._grant: FixedBinding | None = None
        self._journal: Attempts | None = None
        self._published = False

    def revoke(self) -> None:
        """Fence even a queued or opening grant before any asynchronous drain."""
        if self._grant is not None:
            self._published = False
            self._grant.revoke()
            self._grant = None

    def resolve(self, principal: str, session_id: str) -> Attempts | None:
        """Never expose an opening grant or the previous grant's journal."""
        if not self._published or self._grant is None or self._journal is None:
            return None
        journal = self._grant.resolve(principal, session_id)
        return journal if journal is self._journal else None

    async def _drain(self) -> None:
        if self._journal is not None:
            await self._journal.async_close()
            self._journal = None

    async def _transition(
        self, grant: FixedBinding, current: Callable[[], Snapshot | None]
    ) -> None:
        await self._drain()
        if self._grant is grant:
            self._journal = await grant.async_open(current)

    async def _finish(self, task: asyncio.Task[None]) -> None:
        # A cancelled waiter must not release the lock during storage I/O.
        while not task.done():
            with suppress(asyncio.CancelledError):
                await asyncio.wait([task])
        task.result()

    async def _wait_for_cleanup(self, task: asyncio.Task[None]) -> None:
        """Delay cancellation until cleanup completes, without consuming it."""
        try:
            await asyncio.shield(task)
        except asyncio.CancelledError:
            await self._finish(task)
            raise

    async def async_replace(
        self, grant: FixedBinding, current: Callable[[], Snapshot | None]
    ) -> bool:
        """Accept only a fresh grant for the original loaded Zone coordinator.

        Invalid offers remain the caller's responsibility. Once accepted, a
        replacement retires its predecessor even if opening raises AttemptsUnavailable.
        """
        if (
            self._closed
            or grant is self._grant
            or grant._hass is not self._hass
            or grant._entry is not self._entry
            or grant._coordinator is not self._coordinator
            or grant._journal is not None
            or not grant.channels(grant._user.id)
        ):
            return False
        self.revoke()
        self._grant = grant
        try:
            async with self._lock:
                task = self._hass.async_create_task(self._transition(grant, current))
                try:
                    await asyncio.shield(task)
                except asyncio.CancelledError:
                    grant.revoke()
                    # A concurrent storage refusal cannot supersede cancellation.
                    with suppress(AttemptsUnavailable):
                        await self._finish(task)
                    await self._finish(self._hass.async_create_task(self._drain()))
                    raise
                if (
                    self._grant is grant
                    and self._journal is not None
                    and grant.resolve(grant._user.id, grant._session_id) is self._journal
                ):
                    self._published = True
                    return True
                await self._wait_for_cleanup(self._hass.async_create_task(self._drain()))
                return False
        finally:
            if self._grant is grant and not self._published:
                self.revoke()

    async def _close(self) -> None:
        async with self._lock:
            await self._drain()

    def withdraw(self) -> None:
        """Permanently refuse grants and fence the current one, without awaiting."""
        self._closed = True
        self.revoke()

    async def async_close(self) -> None:
        """Permanently retire this owner before waiting for any pending open."""
        self.withdraw()
        await self._wait_for_cleanup(self._hass.async_create_task(self._close()))
