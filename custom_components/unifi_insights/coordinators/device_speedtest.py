# Copyright 2026 UniFi Insights contributors
"""Gateway speedtest runtime state, v2 polling, and watcher orchestration (ADR-018)."""

from __future__ import annotations

import asyncio
import logging
import math
import time
from contextlib import suppress
from http import HTTPStatus
from typing import TYPE_CHECKING, Any

from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from unifi_official_api import (
    UniFiNotFoundError,
    UniFiResponseError,
    UniFiUnsupportedError,
)

from custom_components.unifi_insights.const import DOMAIN
from custom_components.unifi_insights.data_transforms import (
    canonical_wan_id,
    clean_wan_interface_name,
    device_facts,
    device_kind,
    normalize_legacy_wan_interfaces,
    reconcile_gateway_speedtest,
    speedtest_timestamp_advanced,
    speedtest_timestamp_snapshot,
    valid_wan_entries,
)

from .base import CommandFailure, async_execute_command

if TYPE_CHECKING:
    from collections.abc import Awaitable, Callable, Collection, Coroutine, Mapping

    from homeassistant.config_entries import ConfigEntry
    from homeassistant.core import HomeAssistant
    from unifi_official_api.network import UniFiNetworkClient

_LOGGER = logging.getLogger(__name__)


def is_gateway_for_speedtest(
    device: Mapping[str, Any],
    legacy_device: Mapping[str, Any] | None,
) -> bool:
    """Return True when a device should receive gateway speedtest reconciliation."""
    return (
        bool(device.get("wans"))
        or device.get("active_wan") is not None
        or device_kind(device) == "gateway"
        or (legacy_device is not None and device_kind(legacy_device) == "gateway")
    )


def gateway_log_label(device: Mapping[str, Any], device_id: str) -> str:
    """Return a safe gateway label for logs (name or ID, never IPs/MACs)."""
    name = device.get("name")
    if isinstance(name, str) and name.strip():
        return name.strip()
    return device_id


class DeviceSpeedtestHelper:
    """Internal speedtest state, v2 history polling, and watcher helper."""

    def __init__(self) -> None:
        """Initialize empty session-scoped speedtest runtime state."""
        # v2 per-WAN speedtest history capability (None=unprobed, True=supported,
        # False=latched unsupported on 404/405 for the session).
        self.v2_supported: bool | None = None
        # Targeted per-WAN speedtest trigger capability (None=unprobed,
        # True=confirmed, False=latched unsupported for the session).
        self.targeted_supported: bool | None = None
        self.in_progress: set[tuple[str, str]] = set()
        self.tasks: dict[tuple[str, str], asyncio.Task[None]] = {}
        self.wan_interfaces: dict[tuple[str, str], dict[str, str]] = {}
        self.latched_by_wan: dict[tuple[str, str], dict[str, dict[str, Any]]] = {}
        self.latched_gateway: dict[tuple[str, str], dict[str, Any]] = {}

    def build_in_progress_map(
        self, site_ids: Collection[str] | None = None
    ) -> dict[str, dict[str, bool]]:
        """Build a fresh copy-on-write map of active speedtests for the snapshot."""
        result: dict[str, dict[str, bool]] = {}
        for site_id, device_id in sorted(self.in_progress):
            if site_ids is not None and site_id not in site_ids:
                continue
            result.setdefault(site_id, {})[device_id] = True
        return result

    def prune_sites(self, site_ids: Collection[str]) -> None:
        """Drop latched speedtest state and WAN interfaces for removed sites."""
        for cache in (
            self.latched_by_wan,
            self.latched_gateway,
            self.wan_interfaces,
        ):
            for key in [k for k in cache if k[0] not in site_ids]:
                del cache[key]

    def prune_devices(self, polled_device_keys: Collection[tuple[str, str]]) -> None:
        """Drop latched speedtest state and WAN interfaces for removed devices."""
        for cache in (
            self.latched_by_wan,
            self.latched_gateway,
            self.wan_interfaces,
        ):
            for key in [k for k in cache if k not in polled_device_keys]:
                del cache[key]

    async def async_shutdown(self, publish_in_progress: Callable[[], None]) -> None:
        """Cancel active speedtest watchers and clear state before shutdown."""
        tasks = list(self.tasks.values())
        self.tasks.clear()
        for task in tasks:
            if not task.done():
                task.cancel()
        if tasks:
            with suppress(Exception):
                await asyncio.gather(*tasks, return_exceptions=True)
        if self.in_progress:
            self.in_progress.clear()
            publish_in_progress()

    def resolve_wan_interface_name(
        self,
        site_id: str,
        device_id: str,
        device: Mapping[str, Any],
        canonical_wan: str,
    ) -> str | None:
        """Return the gateway's WAN interface name (e.g. ``eth8``) for one WAN."""
        if (
            cached := self.wan_interfaces.get((site_id, device_id), {}).get(
                canonical_wan
            )
        ) is not None:
            return cached
        from_device = normalize_legacy_wan_interfaces(device).get(canonical_wan)
        if from_device is not None:
            return from_device
        for wan in valid_wan_entries(device):
            if canonical_wan_id(wan.get("name") or wan.get("key")) != canonical_wan:
                continue
            for field in ("ifname", "interface_name", "uplink_ifname"):
                if (iface := clean_wan_interface_name(wan.get(field))) is not None:
                    return iface
        return None

    async def async_fetch_v2_history(
        self,
        network_client: UniFiNetworkClient,
        site_id: str,
        legacy_site_name: str,
    ) -> list[Any] | None:
        """
        Fetch v2 per-WAN speedtest history for one site.

        Latches ``v2_supported = False`` once on HTTP 404/405 without log spam,
        and rides out transient errors without clearing latched state.
        """
        if self.v2_supported is False:
            return None
        try:
            records = await network_client.speedtest.get_history(legacy_site_name)
        except (UniFiNotFoundError, UniFiUnsupportedError) as err:
            self.v2_supported = False
            _LOGGER.info(
                "Device coordinator: v2 speedtest history unsupported for site %s "
                "(%s); disabling v2 speedtest polling for this session",
                site_id,
                err,
            )
            return None
        except UniFiResponseError as err:
            if err.status_code in (
                HTTPStatus.NOT_FOUND,
                HTTPStatus.METHOD_NOT_ALLOWED,
            ):
                self.v2_supported = False
                _LOGGER.info(
                    "Device coordinator: v2 speedtest history unsupported for site %s "
                    "(HTTP %s); disabling v2 speedtest polling for this session",
                    site_id,
                    err.status_code,
                )
                return None
            _LOGGER.debug(
                "Device coordinator: Transient v2 speedtest history failure "
                "for site %s: %s",
                site_id,
                err,
            )
            return None
        except Exception as err:
            _LOGGER.debug(
                "Device coordinator: Transient v2 speedtest history failure "
                "for site %s: %s",
                site_id,
                err,
            )
            return None
        self.v2_supported = True
        return records

    async def async_reconcile_site_gateways(
        self,
        *,
        network_client: UniFiNetworkClient,
        site_id: str,
        legacy_site_name: str | None,
        devices: list[dict[str, Any]],
        legacy_device_for: Callable[[dict[str, Any]], dict[str, Any] | None],
    ) -> None:
        """Fetch v2 history and reconcile gateway-wide and per-WAN speedtests."""
        gateway_devices = [
            device
            for device in devices
            if is_gateway_for_speedtest(device, legacy_device_for(device))
        ]
        if not gateway_devices:
            return
        v2_records = (
            await self.async_fetch_v2_history(network_client, site_id, legacy_site_name)
            if legacy_site_name is not None
            else None
        )
        v2_available = self.v2_supported is not False and legacy_site_name is not None
        for device in gateway_devices:
            dev_id = device.get("id")
            cache_key = (site_id, str(dev_id)) if dev_id else None
            legacy_device = legacy_device_for(device)
            active_wan = device.get("active_wan")
            active_wan_id = (
                active_wan.get("id") if isinstance(active_wan, dict) else None
            )
            gateway_st, by_wan = reconcile_gateway_speedtest(
                legacy_device,
                v2_records=v2_records,
                v2_available=v2_available,
                active_wan_id=active_wan_id,
                previous_by_wan=(
                    self.latched_by_wan.get(cache_key)
                    if cache_key is not None
                    else None
                ),
                previous_gateway=(
                    self.latched_gateway.get(cache_key)
                    if cache_key is not None
                    else None
                ),
            )
            if gateway_st is not None:
                device["speedtest"] = gateway_st
                if cache_key is not None:
                    self.latched_gateway[cache_key] = gateway_st
            else:
                device.pop("speedtest", None)
            if by_wan:
                device["speedtest_by_wan"] = by_wan
                if cache_key is not None:
                    self.latched_by_wan[cache_key] = by_wan
            else:
                device.pop("speedtest_by_wan", None)

    async def async_poll_until_advanced(
        self,
        *,
        site_id: str,
        device_id: str,
        baseline_timestamps: Mapping[str, float],
        get_device: Callable[[str, str], dict[str, Any] | None],
        async_refresh: Callable[[], Awaitable[None]],
        sleep_fn: Callable[[float], Awaitable[None]],
        poll_interval: float,
        poll_timeout: float,
    ) -> bool:
        """Poll until a speedtest timestamp advances past baseline or times out."""
        deadline = time.monotonic() + poll_timeout
        max_polls = (
            max(1, math.ceil(poll_timeout / poll_interval)) if poll_interval > 0 else 1
        )
        for _ in range(max_polls):
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                break
            await sleep_fn(min(poll_interval, remaining))
            await async_refresh()
            current = speedtest_timestamp_snapshot(get_device(site_id, device_id))
            if speedtest_timestamp_advanced(baseline_timestamps, current):
                return True
        return False

    async def async_watch_completion(
        self,
        *,
        network_client: UniFiNetworkClient,
        site_id: str,
        device_id: str,
        site_name: str,
        device_mac: str,
        baseline_timestamps: Mapping[str, float],
        targeted_wan: str | None,
        get_device: Callable[[str, str], dict[str, Any] | None],
        async_refresh: Callable[[], Awaitable[None]],
        publish_in_progress: Callable[[], None],
        sleep_fn: Callable[[float], Awaitable[None]],
        poll_interval: float,
        poll_timeout: float,
    ) -> None:
        """Watch speedtest completion; fall back once on silent targeted timeout."""
        run_key = (site_id, device_id)
        try:
            advanced = await self.async_poll_until_advanced(
                site_id=site_id,
                device_id=device_id,
                baseline_timestamps=baseline_timestamps,
                get_device=get_device,
                async_refresh=async_refresh,
                sleep_fn=sleep_fn,
                poll_interval=poll_interval,
                poll_timeout=poll_timeout,
            )
            if advanced:
                if targeted_wan is not None:
                    self.targeted_supported = True
                return

            if targeted_wan is not None:
                self.targeted_supported = False
                device = get_device(site_id, device_id) or {}
                gateway_label = gateway_log_label(device, device_id)
                _LOGGER.warning(
                    "Targeted speedtest for %s on gateway %s timed out without "
                    "updating results; falling back to whole-gateway speedtest and "
                    "disabling targeted speedtests for this session",
                    targeted_wan,
                    gateway_label,
                )
                try:
                    await network_client.speedtest.trigger(site_name, device_mac)
                except Exception as err:
                    _LOGGER.warning(
                        "Fallback whole-gateway speedtest trigger failed on gateway "
                        "%s: %s",
                        gateway_label,
                        type(err).__name__,
                    )
                    return
                await self.async_poll_until_advanced(
                    site_id=site_id,
                    device_id=device_id,
                    baseline_timestamps=baseline_timestamps,
                    get_device=get_device,
                    async_refresh=async_refresh,
                    sleep_fn=sleep_fn,
                    poll_interval=poll_interval,
                    poll_timeout=poll_timeout,
                )
            else:
                _LOGGER.debug(
                    "Speedtest completion watcher timed out for gateway %s in site %s",
                    device_id,
                    site_id,
                )
        finally:
            self.tasks.pop(run_key, None)
            if run_key in self.in_progress:
                self.in_progress.discard(run_key)
                publish_in_progress()

    async def async_run_speedtest(
        self,
        *,
        hass: HomeAssistant,
        config_entry: ConfigEntry,
        network_client: UniFiNetworkClient,
        coordinator_data: Mapping[str, Any],
        site_id: str,
        device_id: str,
        wan_key: str | None,
        get_device: Callable[[str, str], dict[str, Any] | None],
        resolve_legacy_site_name: Callable[[str], Awaitable[str]],
        async_refresh: Callable[[], Awaitable[None]],
        publish_in_progress: Callable[[], None],
        sleep_fn: Callable[[float], Awaitable[None]],
        poll_interval: float,
        poll_timeout: float,
    ) -> None:
        """Validate, trigger, and watch a gateway or per-WAN speedtest."""
        device = get_device(site_id, device_id)
        if device is None:
            msg = f"Device {device_id} was not found in site {site_id}"
            raise ServiceValidationError(
                msg,
                translation_domain=DOMAIN,
                translation_key="device_not_found",
                translation_placeholders={
                    "device_id": str(device_id),
                    "site_id": str(site_id),
                },
            )

        facts = device_facts(coordinator_data, site_id, device_id)
        valid_wans = valid_wan_entries(device)
        is_gateway = (facts is not None and facts.kind == "gateway") or bool(valid_wans)
        if not is_gateway:
            msg = f"Device {device_id} is not a UniFi gateway"
            raise ServiceValidationError(
                msg,
                translation_domain=DOMAIN,
                translation_key="speedtest_device_not_gateway",
                translation_placeholders={"device_id": str(device_id)},
            )

        canonical_wan: str | None = None
        if wan_key is not None:
            canonical_wan = canonical_wan_id(wan_key)
            known_wan_ids = {
                wan_id
                for wan in valid_wans
                if (wan_id := canonical_wan_id(wan.get("name") or wan.get("key")))
                is not None
            }
            if canonical_wan is None or canonical_wan not in known_wan_ids:
                msg = f"WAN {wan_key} was not found on gateway {device_id}"
                raise ServiceValidationError(
                    msg,
                    translation_domain=DOMAIN,
                    translation_key="speedtest_wan_not_found",
                    translation_placeholders={
                        "wan": str(wan_key),
                        "device_id": str(device_id),
                    },
                )

        run_key = (site_id, device_id)
        if run_key in self.in_progress:
            msg = f"A speedtest is already in progress on gateway {device_id}"
            raise HomeAssistantError(
                msg,
                translation_domain=DOMAIN,
                translation_key="speedtest_in_progress",
                translation_placeholders={"device_id": str(device_id)},
            )

        raw_mac = (
            device.get("macAddress") or device.get("mac") or device.get("mac_address")
        )
        device_mac = raw_mac.strip() if isinstance(raw_mac, str) else ""
        if not device_mac:
            msg = f"Unable to determine MAC address for gateway {device_id}"
            raise HomeAssistantError(
                msg,
                translation_domain=DOMAIN,
                translation_key="speedtest_failed",
                translation_placeholders={"device_id": str(device_id)},
            )

        site_name = await resolve_legacy_site_name(site_id)
        if run_key in self.in_progress:
            msg = f"A speedtest is already in progress on gateway {device_id}"
            raise HomeAssistantError(
                msg,
                translation_domain=DOMAIN,
                translation_key="speedtest_in_progress",
                translation_placeholders={"device_id": str(device_id)},
            )

        baseline_timestamps = speedtest_timestamp_snapshot(device)
        interface_name = (
            self.resolve_wan_interface_name(site_id, device_id, device, canonical_wan)
            if canonical_wan is not None
            else None
        )
        gateway_label = gateway_log_label(device, device_id)
        failure = CommandFailure(
            translation_key="speedtest_failed",
            translation_placeholders={"device_id": str(device_id)},
            message=f"Unable to run speedtest on gateway {device_id}",
        )

        async def _trigger_targeted_or_fallback(
            target_wan: str,
            target_interface: str,
        ) -> bool:
            try:
                await network_client.speedtest.trigger(
                    site_name, device_mac, interface_name=target_interface
                )
            except UniFiUnsupportedError:
                self.targeted_supported = False
                _LOGGER.warning(
                    "Targeted speedtest for %s on gateway %s is not supported; "
                    "falling back to whole-gateway speedtest for this session",
                    target_wan,
                    gateway_label,
                )
                await network_client.speedtest.trigger(site_name, device_mac)
                return False
            return True

        self.in_progress.add(run_key)
        publish_in_progress()
        ran_targeted = False
        watcher: Coroutine[Any, Any, None] | None = None
        try:
            if (
                canonical_wan is not None
                and interface_name is not None
                and self.targeted_supported is not False
            ):
                ran_targeted = await async_execute_command(
                    failure,
                    _trigger_targeted_or_fallback,
                    canonical_wan,
                    interface_name,
                )
            else:
                if (
                    canonical_wan is not None
                    and interface_name is None
                    and self.targeted_supported is not False
                ):
                    _LOGGER.warning(
                        "Unable to determine interface name for %s on gateway %s; "
                        "running whole-gateway speedtest instead",
                        canonical_wan,
                        gateway_label,
                    )
                await async_execute_command(
                    failure,
                    network_client.speedtest.trigger,
                    site_name,
                    device_mac,
                )

            watcher = self.async_watch_completion(
                network_client=network_client,
                site_id=site_id,
                device_id=device_id,
                site_name=site_name,
                device_mac=device_mac,
                baseline_timestamps=baseline_timestamps,
                targeted_wan=canonical_wan if ran_targeted else None,
                get_device=get_device,
                async_refresh=async_refresh,
                publish_in_progress=publish_in_progress,
                sleep_fn=sleep_fn,
                poll_interval=poll_interval,
                poll_timeout=poll_timeout,
            )
            task_name = f"{DOMAIN}_speedtest_{site_id}_{device_id}"
            task = config_entry.async_create_background_task(
                hass,
                watcher,
                name=task_name,
            )
        except BaseException:
            if watcher is not None:
                watcher.close()
            self.in_progress.discard(run_key)
            publish_in_progress()
            raise

        if not task.done():
            self.tasks[run_key] = task
