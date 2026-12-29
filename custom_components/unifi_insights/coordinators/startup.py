# Copyright 2026 UniFi Insights contributors
"""Owner of the overlapped initial refreshes of one config entry (#642)."""

from __future__ import annotations

import asyncio
import logging
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

from homeassistant.exceptions import ConfigEntryAuthFailed

if TYPE_CHECKING:
    from collections.abc import Callable, Coroutine, Iterable, Sequence

    from homeassistant.helpers.update_coordinator import DataUpdateCoordinator
    from unifi_official_api.access import UniFiAccessClient
    from unifi_official_api.access.models import AccessDoor

    from .access import UnifiInsightsAccessCoordinator
    from .config import UnifiInsightsConfigCoordinator
    from .device import UnifiInsightsDeviceCoordinator

_LOGGER = logging.getLogger(__name__)


async def async_close_access(client: UniFiAccessClient) -> None:
    """Close the optional client without exposing secrets or blocking teardown."""
    try:
        await client.close()
    except Exception as err:
        _LOGGER.debug("Error closing Access client (%s)", type(err).__name__)


@dataclass(slots=True)
class AccessStartup:
    """
    The optional Access client and coordinator, with their single cleanup.

    Setup fills it in one or two phases: the client once the probe answered,
    the coordinator once the console namespace is known. ``async_close`` can
    run from the startup owner, from Access setup and from the entry's unload
    callback; only the first call finds anything to close.
    """

    client: UniFiAccessClient | None = None
    coordinator: UnifiInsightsAccessCoordinator | None = None
    initial_doors: list[AccessDoor] | None = None

    async def async_close(self) -> None:
        """Shut the coordinator down, then close the client, at most once."""
        client, self.client = self.client, None
        coordinator, self.coordinator = self.coordinator, None
        self.initial_doors = None
        try:
            if coordinator is not None:
                await coordinator.async_shutdown()
        finally:
            if client is not None:
                await async_close_access(client)


def _failed(task: asyncio.Task[Any]) -> bool:
    """Return True if the task has ended without a result."""
    return task.done() and (task.cancelled() or task.exception() is not None)


def _failure_rank(task: asyncio.Task[Any]) -> int:
    """Rank a failed task: rejected credentials, other errors, cancellation."""
    if task.cancelled():
        return 2
    return 0 if isinstance(task.exception(), ConfigEntryAuthFailed) else 1


async def _async_abort(
    tasks: Sequence[asyncio.Task[Any]],
    coordinators: Iterable[DataUpdateCoordinator[Any]],
    access: AccessStartup,
) -> None:
    """Cancel and drain every task before releasing what the tasks were using."""
    for task in tasks:
        task.cancel()
    try:
        await asyncio.gather(*tasks, return_exceptions=True)
    finally:
        for coordinator in coordinators:
            try:
                await coordinator.async_shutdown()
            except Exception:
                # Cleanup must never replace the error that stopped the setup.
                _LOGGER.debug("Error shutting down %s", coordinator.name, exc_info=True)
        await access.async_close()


async def async_refresh_initial_data(
    config_coordinator: UnifiInsightsConfigCoordinator,
    device_coordinator: UnifiInsightsDeviceCoordinator,
    siblings: Iterable[DataUpdateCoordinator[Any]],
    *,
    access: AccessStartup,
    prepare_access: Callable[[], Coroutine[Any, Any, object]] | None = None,
) -> None:
    """
    Run the initial refreshes together, with Config as the mandatory gate.

    Device starts from Config's private site view and publishes only after
    Config has succeeded. Nothing is decided before Config has ended, so its
    error always wins, even over a sibling that failed earlier. After that a
    failed Device or sibling refresh stops the others, and rejected
    credentials win over other errors. ``prepare_access`` handles its own
    expected failures; only an unexpected one fails the setup.

    On any failure or cancellation every task is drained, the coordinators
    are shut down and Access is closed before the original error is raised.
    The caller closes the other clients.
    """
    loop = asyncio.get_running_loop()
    required_coordinators = [device_coordinator, *siblings]
    site_handoff = config_coordinator.arm_startup_site_handoff()
    commit_gate: asyncio.Future[None] = loop.create_future()
    device_coordinator.arm_startup_overlap(site_handoff, commit_gate)

    config_task = loop.create_task(
        config_coordinator.async_config_entry_first_refresh()
    )
    required = [
        loop.create_task(coordinator.async_config_entry_first_refresh())
        for coordinator in required_coordinators
    ]
    optional = [] if prepare_access is None else [loop.create_task(prepare_access())]

    succeeded = False
    try:
        # asyncio.wait leaves the tasks alone when setup itself is cancelled.
        await asyncio.wait([config_task])
        if not _failed(config_task):
            # A refresh that ended without offering a view (Home Assistant is
            # stopping) must not leave Device waiting for one.
            site_handoff.cancel()
            commit_gate.set_result(None)
            await asyncio.wait(required, return_when=asyncio.FIRST_EXCEPTION)
            if not any(_failed(task) for task in required):
                await asyncio.gather(*optional)
                succeeded = True
    finally:
        if not succeeded:
            await _async_abort(
                [config_task, *required, *optional],
                [config_coordinator, *required_coordinators],
                access,
            )
            site_handoff.cancel()
            commit_gate.cancel()

    if not succeeded:
        failed = [task for task in required if _failed(task)]
        if _failed(config_task):
            failed = [config_task]
        # Raises the original error, never an ExceptionGroup.
        min(failed, key=_failure_rank).result()
