# Copyright 2026 UniFi Insights contributors
"""Protect poll cycle, reconcile tick, and sensor refresh orchestration."""

from __future__ import annotations

import asyncio
import logging
from typing import TYPE_CHECKING, Any, Final

from homeassistant.exceptions import ConfigEntryAuthFailed
from unifi_official_api import (
    UniFiAuthenticationError,
    UniFiConnectionError,
    UniFiResponseError,
    UniFiTimeoutError,
)

from custom_components.unifi_insights.const import DOMAIN

from .polling import PollOutcome, is_backoff_eligible_error
from .protect_events import PollCompleted, PollStarted

if TYPE_CHECKING:
    from collections.abc import Sequence
    from typing import Protocol

    from homeassistant.config_entries import ConfigEntry
    from homeassistant.core import HomeAssistant
    from unifi_official_api.protect import UniFiProtectClient

    from .polling import PollCycleTracker
    from .protect_events import ReconcilerInput, Step

    class ProtectPollHost(Protocol):
        """Narrow coordinator interface used by Protect poll orchestration."""

        hass: HomeAssistant
        config_entry: ConfigEntry
        protect_client: UniFiProtectClient | None
        data: dict[str, Any]
        _poll_cycles: PollCycleTracker
        _sensor_task_outcomes: dict[asyncio.Task[None], PollOutcome]
        _sensor_refresh_task: asyncio.Task[None] | None
        _sensor_refresh_pending: bool

        def async_update_listeners(self) -> None:
            """Notify listeners without resetting the scheduled poll timer."""

        def _apply(self, event: ReconcilerInput) -> Step:
            """Apply one input through the pure Protect reconciler."""
            ...

        def _mark_poll_complete(self) -> None:
            """Mark the coordinator available and stamp ``last_update``."""
            ...

        def _any_nvr_uses_external_alarm_manager(self) -> bool:
            """Return True if any NVR uses the external alarm manager."""
            ...

        def _disable_external_arm_profiles(self) -> None:
            """Clear external arm profiles and invalidate in-flight reads."""
            ...

        async def _run_sensor_fetch(self, outcome: PollOutcome) -> None:
            """Run ``_fetch_sensors`` under its own isolated ``PollOutcome``."""

        async def async_refresh_sensors(
            self, *, notify: bool = True, raise_on_error: bool = False
        ) -> None:
            """Refresh sensor data independently with bounded coalescing."""

        async def _reconcile_nvr_arm_mode(self) -> None: ...
        async def _reconcile_sirens(self) -> None: ...
        async def _reconcile_external_arm_profiles(self) -> None: ...

        async def _fetch_cameras(self) -> None: ...
        async def _fetch_lights(self) -> None: ...
        async def _fetch_nvr(self) -> bool: ...
        async def _probe_global_alarm_manager(self) -> None: ...
        async def _fetch_chimes(self) -> None: ...
        async def _fetch_viewers(self) -> None: ...
        async def _fetch_liveviews(self) -> None: ...
        async def _fetch_fobs(self) -> None: ...
        async def _fetch_link_stations(self) -> None: ...
        async def _fetch_alarm_hubs(self) -> None: ...
        async def _fetch_sirens(self) -> None: ...
        async def _fetch_speakers(self) -> None: ...
        async def _fetch_external_arm_profiles(self) -> None: ...

        def _handle_auth_error(self, err: UniFiAuthenticationError) -> None: ...
        def _handle_connection_error(self, err: UniFiConnectionError) -> None: ...
        def _handle_timeout_error(self, err: UniFiTimeoutError) -> None: ...
        def _handle_response_error(self, err: UniFiResponseError) -> None: ...
        def _handle_generic_error(self, err: Exception) -> None: ...
        def _record_poll_failure(self, err: Exception) -> None: ...
        def _record_poll_success(self) -> None: ...


_LOGGER = logging.getLogger(__name__)

# Hard cap on how many times `async_refresh_sensors`'s owner loop may
# re-fetch for a request that keeps arriving while the previous fetch is
# still in flight. Coalescing is intentionally "at most 2" per burst (see
# that function's docstring), not true single-flight; this cap prevents an
# unbroken stream of overlapping callers from turning that into an
# unbounded back-to-back REST call loop.
MAX_SENSOR_REFRESH_LOOP_ITERATIONS: Final = 2


async def _fetch_nvr_chain(host: ProtectPollHost) -> None:
    """Run the NVR-dependent poll steps in strict sequence."""
    await host._fetch_nvr()
    await host._probe_global_alarm_manager()
    if host._any_nvr_uses_external_alarm_manager():
        await host._fetch_external_arm_profiles()
    else:
        host._disable_external_arm_profiles()


def _select_family_error(results: Sequence[Any]) -> BaseException | None:
    """
    Choose which settled family error should represent a failed poll cycle.

    Precedence:
    1. Non-``Exception`` ``BaseException`` (for example ``CancelledError``)
    2. Auth failures (``ConfigEntryAuthFailed`` / ``UniFiAuthenticationError``)
    3. First remaining ``Exception`` in declared family order
    """
    for result in results:
        if isinstance(result, BaseException) and not isinstance(result, Exception):
            return result
    for result in results:
        if isinstance(result, (ConfigEntryAuthFailed, UniFiAuthenticationError)):
            return result
    for result in results:
        if isinstance(result, Exception):
            return result
    return None


async def _run_family_fetches(host: ProtectPollHost) -> None:
    """Run independent Protect family fetches concurrently and settle all tasks."""
    tasks: list[asyncio.Task[Any]] = [
        asyncio.create_task(host._fetch_cameras()),
        asyncio.create_task(host._fetch_lights()),
        # Fetch sensors (coordinated through async_refresh_sensors).
        # raise_on_error=True ensures sustained /sensors outages fail the poll.
        asyncio.create_task(
            host.async_refresh_sensors(notify=False, raise_on_error=True)
        ),
        asyncio.create_task(_fetch_nvr_chain(host)),
        asyncio.create_task(host._fetch_chimes()),
        asyncio.create_task(host._fetch_viewers()),
        asyncio.create_task(host._fetch_liveviews()),
        # Fetch Protect 7.3.70 security devices
        asyncio.create_task(host._fetch_fobs()),
        asyncio.create_task(host._fetch_link_stations()),
        asyncio.create_task(host._fetch_alarm_hubs()),
        asyncio.create_task(host._fetch_sirens()),
        asyncio.create_task(host._fetch_speakers()),
    ]
    try:
        results = await asyncio.gather(*tasks, return_exceptions=True)
    except BaseException:
        for task in tasks:
            task.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)
        raise

    if (err := _select_family_error(results)) is not None:
        raise err


async def async_run_protect_poll(host: ProtectPollHost) -> dict[str, Any]:
    """Run one full Protect poll cycle with concurrent family fetches."""
    if not host.protect_client:
        _LOGGER.debug("Protect coordinator: No Protect client available")
        return host.data

    outcome, token = host._poll_cycles.begin_cycle()
    try:
        _LOGGER.debug("Protect coordinator: Fetching Protect data")

        # Expire stale event latches against the pre-poll data, before
        # `_fetch_cameras` rebuilds the cameras from REST.
        host._apply(PollStarted())

        await _run_family_fetches(host)

        host._mark_poll_complete()

        # Count missing devices and remove stale ones (Gold requirement).
        host._apply(PollCompleted())

        _LOGGER.debug(
            "Protect coordinator: Update complete - "
            "%d cameras, %d lights, %d sensors, %d NVRs, "
            "%d chimes, %d viewers, %d liveviews, "
            "%d fobs, %d link stations, %d alarm hubs, %d sirens, %d speakers",
            len(host.data["cameras"]),
            len(host.data["lights"]),
            len(host.data["sensors"]),
            len(host.data["nvrs"]),
            len(host.data["chimes"]),
            len(host.data["viewers"]),
            len(host.data["liveviews"]),
            len(host.data["fobs"]),
            len(host.data["link_stations"]),
            len(host.data["alarm_hubs"]),
            len(host.data["sirens"]),
            len(host.data["speakers"]),
        )

        return host.data

    except ConfigEntryAuthFailed as err:
        host._poll_cycles.record_cycle_exception(err, auth_failed=True)
        raise
    except UniFiAuthenticationError as err:
        host._poll_cycles.record_cycle_exception(err, auth_failed=True)
        host._handle_auth_error(err)
    except UniFiConnectionError as err:
        host._poll_cycles.record_cycle_exception(err)
        host._handle_connection_error(err)
    except UniFiTimeoutError as err:
        host._poll_cycles.record_cycle_exception(err, recorded_backoff=True)
        host._handle_timeout_error(err)
    except UniFiResponseError as err:
        host._poll_cycles.record_cycle_exception(
            err, recorded_backoff=is_backoff_eligible_error(err)
        )
        host._handle_response_error(err)
    except Exception as err:
        host._poll_cycles.record_cycle_exception(err)
        host._handle_generic_error(err)
    finally:
        host._poll_cycles.finish_cycle(
            outcome,
            token,
            record_failure=host._record_poll_failure,
            record_success=host._record_poll_success,
        )

    # Should never reach here due to raises above
    return host.data  # pragma: no cover


async def async_reconcile_nvr_arm_mode(host: ProtectPollHost) -> None:
    """Re-read the NVR arm mode and global alarm manager on the reconcile timer."""
    before_nvr = host.data["nvrs"]
    before_global_manager = host.data["global_alarm_manager"]
    published = await host._fetch_nvr()
    await host._probe_global_alarm_manager()
    if host.data["global_alarm_manager"] != before_global_manager or (
        not published and host.data["nvrs"] != before_nvr
    ):
        host.async_update_listeners()


async def async_reconcile_sirens(host: ProtectPollHost) -> None:
    """Re-read sirens on the reconcile timer, notifying listeners on change."""
    before = host.data["sirens"]
    await host._fetch_sirens()
    if host.data["sirens"] != before:
        host.async_update_listeners()


async def async_reconcile_external_arm_profiles(host: ProtectPollHost) -> None:
    """Reconcile external arm profiles on the 30s timer when enabled on an NVR."""
    if not host._any_nvr_uses_external_alarm_manager():
        host._disable_external_arm_profiles()
        return

    before = host.data.get("external_arm_profiles", {})
    await host._fetch_external_arm_profiles()
    if host.data.get("external_arm_profiles") != before:
        host.async_update_listeners()


async def async_run_reconcile_refresh(host: ProtectPollHost) -> None:
    """Run periodic reconcile-timer refresh, routing auth failures to reauth."""
    outcome, token = host._poll_cycles.begin_cycle()
    auth_failed = False
    try:
        await host._reconcile_nvr_arm_mode()
        try:
            await host.async_refresh_sensors()
        except ConfigEntryAuthFailed:
            auth_failed = True
            host.config_entry.async_start_reauth(host.hass)
        await host._reconcile_sirens()
        await host._reconcile_external_arm_profiles()
    finally:
        host._poll_cycles.finish_cycle(
            outcome,
            token,
            auth_failed=auth_failed,
            record_failure=host._record_poll_failure,
            record_success=host._record_poll_success,
        )


async def async_refresh_sensors(
    host: ProtectPollHost, *, notify: bool = True, raise_on_error: bool = False
) -> None:
    """
    Refresh sensor data independently with bounded request coalescing.

    Coalescing is "at most 2 REST calls per overlapping burst", not true
    single-flight: a caller that arrives while a fetch is already in flight
    (a "waiter") awaits that in-flight fetch AND marks a follow-up as pending,
    so the owner runs exactly one more fetch after the first completes. The
    waiter's own `await` returns as soon as the *original* in-flight fetch
    finishes - it does not wait for that follow-up fetch.
    """
    if not host.protect_client:
        return

    if host._sensor_refresh_task is not None and not host._sensor_refresh_task.done():
        host._sensor_refresh_pending = True
        awaited_task = host._sensor_refresh_task
        task_outcome = host._sensor_task_outcomes.get(awaited_task)
        error: Exception | None = None
        try:
            await awaited_task
        except ConfigEntryAuthFailed:
            raise
        except Exception as err:
            error = err
            _LOGGER.debug(
                "Protect coordinator: Awaited sensor refresh failed: %s",
                err,
            )
        host._poll_cycles.merge_task_outcome(task_outcome, error)
        if notify:
            host.async_update_listeners()
        if raise_on_error and error is not None:
            raise error
        return

    error = None
    iterations = 0
    while True:
        iterations += 1
        host._sensor_refresh_pending = False
        task_outcome = PollOutcome()
        task = host.config_entry.async_create_background_task(
            host.hass,
            host._run_sensor_fetch(task_outcome),
            name=f"{DOMAIN}_protect_fetch_sensors",
        )
        host._sensor_refresh_task = task
        host._sensor_task_outcomes[task] = task_outcome
        try:
            await task
            error = None
        except ConfigEntryAuthFailed:
            raise
        except Exception as err:
            error = err
            _LOGGER.debug("Protect coordinator: Sensor refresh failed: %s", err)
        finally:
            host._sensor_task_outcomes.pop(task, None)
            if host._sensor_refresh_task is task:
                host._sensor_refresh_task = None
        host._poll_cycles.merge_task_outcome(task_outcome, error)

        if notify:
            host.async_update_listeners()

        if not host._sensor_refresh_pending:
            break
        if iterations >= MAX_SENSOR_REFRESH_LOOP_ITERATIONS:
            _LOGGER.debug(
                "Protect coordinator: sensor refresh loop hit the %d-"
                "iteration cap with a refresh still pending; deferring "
                "to the next reconcile tick instead of looping "
                "indefinitely",
                MAX_SENSOR_REFRESH_LOOP_ITERATIONS,
            )
            break

    if raise_on_error and error is not None:
        raise error
