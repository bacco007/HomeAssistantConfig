# Copyright 2026 UniFi Insights contributors
"""Device coordinator site, telemetry, details, and VPN fetch helpers."""

from __future__ import annotations

import asyncio
import logging
from contextlib import nullcontext, suppress
from http import HTTPStatus
from typing import TYPE_CHECKING, Any, Final, Literal, NamedTuple

from unifi_official_api import UniFiAuthenticationError, UniFiResponseError
from unifi_official_api.network.models import device_id_is_mac, parse_port_metrics

from custom_components.unifi_insights.const import (
    SCAN_INTERVAL_DEVICE,
    SCAN_INTERVAL_DEVICE_DETAILS,
)
from custom_components.unifi_insights.data_transforms import (
    CPU_STAT_KEYS,
    MEMORY_STAT_KEYS,
    UPTIME_STAT_KEYS,
    _has_feature,
    normalize_legacy_wan_interfaces,
    normalize_official_ports,
    radio_band_map,
)

from .device_inventory import LEGACY_UNVERIFIED, LegacyMacs
from .device_speedtest import is_gateway_for_speedtest
from .gateway_wan_poll import record_legacy_wan_seqs

if TYPE_CHECKING:
    from collections.abc import Callable, Coroutine, Iterable, Mapping

    from unifi_official_api.network import UniFiNetworkClient

    from custom_components.unifi_insights.data_transforms import OfficialPortDetails

    from .device_speedtest import DeviceSpeedtestHelper

_LOGGER = logging.getLogger(__name__)

# How many consecutive polls a device's last good statistics are reused for
# when its statistics call keeps failing, before its stats are dropped. Site
# VPN connection state is bounded the same way.
MAX_STATS_REUSE_POLLS: Final = 3


class SiteProcessResult(NamedTuple):
    """Result of processing a single site's devices and clients."""

    devices: dict[str, dict[str, Any]]
    stats: dict[str, dict[str, Any]]
    clients: dict[str, dict[str, Any]]
    source: Literal["v1", "legacy"]
    device_macs: dict[str, str]
    # Raw controller outlet arrays by device ID, captured before the display
    # normalizer runs. Private poll data: never added to a device record.
    raw_outlet_arrays: dict[str, dict[str, Any]]
    # Access point radio settings by device ID, as published to the facade.
    radio_details: dict[str, dict[str, Any]]
    port_details: dict[str, OfficialPortDetails]
    # Canonical WAN ID -> interface name (e.g. {"WAN1": "eth8"}) by device ID.
    wan_interfaces: dict[str, dict[str, str]]
    legacy_macs: LegacyMacs = None


class LegacySiteEnricher(NamedTuple):
    """Callbacks mapping and merging classic controller device fields."""

    normalize_mac: Callable[[Any], str | None]
    legacy_device_for: Callable[
        [dict[str, Any], dict[str, dict[str, Any]]], dict[str, Any] | None
    ]
    legacy_device_to_v1_dict: Callable[[dict[str, Any]], dict[str, Any]]
    merge_legacy_led_data: Callable[[dict[str, Any], dict[str, Any] | None], None]
    raw_outlet_arrays: Callable[[Mapping[str, Any]], dict[str, Any]]
    merge_device_fields: Callable[..., None]


class SiteV1FetchResult(NamedTuple):
    """Result of fetching v1 devices and clients for a single site."""

    devices_models: list[Any]
    clients_models: list[Any]
    v1_devices_error: UniFiResponseError | None


class SiteLegacyFetchResult(NamedTuple):
    """Result of fetching classic controller devices for a single site."""

    devices: list[dict[str, Any]]
    failed: bool
    seq: int
    error: Exception | None = None


async def async_gather_settled(
    coros: Iterable[Coroutine[Any, Any, Any]],
    *,
    return_exceptions: bool = False,
) -> list[Any]:
    """
    Run coroutines concurrently, cancelling and draining all on error or cancellation.

    Unlike bare ``asyncio.gather``, every created task is guaranteed to have
    completed (cancelled and awaited) before this function returns or raises.
    """
    loop = asyncio.get_running_loop()
    tasks: list[asyncio.Task[Any]] = [loop.create_task(coro) for coro in coros]
    if not tasks:
        return []
    try:
        if return_exceptions:
            return await asyncio.gather(*tasks, return_exceptions=True)
        done, pending = await asyncio.wait(tasks, return_when=asyncio.FIRST_EXCEPTION)
        if pending:
            for task in pending:
                task.cancel()
            await asyncio.gather(*pending, return_exceptions=True)
            failed = next(
                task
                for task in tasks
                if task in done and (task.cancelled() or task.exception() is not None)
            )
            failed.result()
        return [task.result() for task in tasks]
    except BaseException:
        for task in tasks:
            if not task.done():
                task.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)
        raise


def fill_missing_stat(
    stats: dict[str, Any],
    target_key: str,
    existing_keys: tuple[str, ...],
    value: Any,
    caster: Callable[[Any], Any],
) -> None:
    """Set ``target_key`` from a legacy reading when v1 reported none."""
    if value is None or any(stats.get(key) is not None for key in existing_keys):
        return
    with suppress(TypeError, ValueError):
        stats[target_key] = caster(value)


def legacy_system_stats(legacy_device: dict[str, Any]) -> tuple[Any, Any, Any]:
    """
    Return ``(cpu, memory, uptime)`` from a legacy controller device dict.

    Gateways keyed by MAC rather than a v1 UUID report CPU and memory
    percentages under ``system-stats``. The similarly named ``sys_stats``
    object holds raw counters (``loadavg_*``, ``mem_total``, ``mem_used``) and
    carries no ``cpu``/``mem`` keys, yet real consoles report both objects.
    Each key is therefore resolved across ``system-stats``, ``sys_stats`` and
    the device root in turn, rather than picking a single object up front.
    """
    sources = [
        source
        for source in (
            legacy_device.get("system-stats"),
            legacy_device.get("sys_stats"),
            legacy_device,
        )
        if isinstance(source, dict)
    ]

    def _pick(key: str) -> Any:
        for source in sources:
            value = source.get(key)
            if value is not None:
                return value
        return None

    return _pick("cpu"), _pick("mem"), _pick("uptime")


def merge_legacy_system_stats(
    stats: dict[str, Any], legacy_device: dict[str, Any]
) -> None:
    """Fill CPU, memory and uptime in ``stats`` from a legacy device dict."""
    cpu, mem, uptime = legacy_system_stats(legacy_device)
    fill_missing_stat(stats, "cpuUtilizationPct", CPU_STAT_KEYS, cpu, float)
    fill_missing_stat(stats, "memoryUtilizationPct", MEMORY_STAT_KEYS, mem, float)
    fill_missing_stat(stats, "uptimeSec", UPTIME_STAT_KEYS, uptime, int)


def unavailable_port_details(
    previous: OfficialPortDetails | None,
) -> OfficialPortDetails:
    """Mark an optional read failure without discarding known ports."""
    if previous is None:
        return {"reported": False, "available": False}
    return {**previous, "available": False}


def published_radio_details(
    radio_details_by_site: Mapping[str, Any],
    site_id: str,
    device_id: str,
) -> dict[str, Any] | None:
    """Return a device's published radio record, or None."""
    record = radio_details_by_site.get(site_id, {}).get(device_id)
    return record if isinstance(record, dict) else None


def details_due(
    site_id: str,
    device_id: str,
    *,
    last_attempts: Mapping[tuple[str, str], float],
    monotonic: Callable[[], float],
) -> bool:
    """Use one rate limit per official device details endpoint."""
    last_attempt = last_attempts.get((site_id, device_id))
    if last_attempt is None:
        return True
    return monotonic() - last_attempt >= SCAN_INTERVAL_DEVICE_DETAILS.total_seconds()


def radio_details_due(
    site_id: str,
    device: dict[str, Any],
    device_id: str,
    *,
    last_attempts: Mapping[tuple[str, str], float],
    monotonic: Callable[[], float],
) -> bool:
    """
    Return whether a device's radio settings are due for a fetch.

    Only access points are asked: the details endpoint is per device, so a
    console's switches and gateways would cost a request each for radios
    they do not have. A device keyed on its MAC (the API sent no id) cannot
    be looked up by id, as with statistics.
    """
    if (
        not device_id
        or device_id_is_mac(device)
        or not _has_feature(device.get("features"), "accessPoint")
    ):
        return False
    return details_due(
        site_id,
        device_id,
        last_attempts=last_attempts,
        monotonic=monotonic,
    )


def has_official_details_id(
    site_id: str,
    device: dict[str, Any],
    device_id: str,
    source: Literal["v1", "legacy"],
    *,
    aliases: Mapping[str, Mapping[str, str]],
    normalize_mac: Callable[[Any], str | None],
) -> bool:
    """Verify the ID belongs to the official API for the current site."""
    if device_id_is_mac(device):
        return False
    if source == "v1":
        return True
    mac = normalize_mac(device.get("macAddress") or device.get("mac"))
    return bool(mac and aliases.get(site_id, {}).get(mac) == device_id)


async def async_fetch_vpn_connections(
    *,
    network_client: UniFiNetworkClient,
    site_id: str,
    legacy_site_name: str | None,
    semaphore: asyncio.Semaphore | None = None,
) -> dict[str, dict[str, Any]] | None:
    """
    Return the site's live VPN connections keyed by network_id.

    Returns None when the state cannot be read (call failed, or no classic
    site name to ask with), so the caller can tell that apart from a site
    with no connected VPNs ({}). This only feeds optional entities, so a
    failure must never fail the device refresh - auth problems surface
    through ``async_process_site``.
    """
    if legacy_site_name is None:
        return None
    try:
        async with semaphore or nullcontext():
            connections = await network_client.vpn_clients.list_vpn_connections(
                legacy_site_name
            )
    except Exception as err:
        _LOGGER.debug(
            "Device coordinator: VPN connections unavailable for site %s: %s",
            site_id,
            err,
        )
        return None
    return {connection["network_id"]: connection for connection in connections}


async def async_fetch_site_v1_data(
    *,
    network_client: UniFiNetworkClient,
    site_id: str,
    legacy_site_name: str | None,
    semaphore: asyncio.Semaphore | None = None,
) -> SiteV1FetchResult:
    """
    Fetch v1 devices and clients in parallel with HTTP 500 fallback gating.

    Results are inspected individually so a ``clients.get_all()`` failure
    cannot trigger the legacy device fallback when ``devices.get_all()``
    succeeded. When v1 devices returns HTTP 500 and a classic site name is
    available, a concurrent clients failure is retried once.
    """

    async def _fetch_devices() -> list[Any]:
        async with semaphore or nullcontext():
            return await network_client.devices.get_all(site_id)

    async def _fetch_clients() -> list[Any]:
        async with semaphore or nullcontext():
            return await network_client.clients.get_all(site_id)

    devices_result, clients_result = await async_gather_settled(
        (_fetch_devices(), _fetch_clients()),
        return_exceptions=True,
    )

    v1_devices_error: UniFiResponseError | None = None
    devices_models: list[Any] = []
    clients_models: list[Any] = []

    if isinstance(devices_result, BaseException):
        if (
            isinstance(devices_result, UniFiResponseError)
            and devices_result.status_code == HTTPStatus.INTERNAL_SERVER_ERROR
            and legacy_site_name is not None
        ):
            _LOGGER.debug(
                "Device coordinator: v1 devices endpoint returned %s for "
                "site %s; falling back to legacy /stat/device",
                devices_result.status_code,
                site_id,
            )
            v1_devices_error = devices_result
        else:
            raise devices_result
    else:
        devices_models = devices_result

    if isinstance(clients_result, BaseException):
        if v1_devices_error is None:
            raise clients_result
        # The clients endpoint is independent of the devices endpoint, so
        # its 5xx is likely transient: retry once. A failed retry
        # propagates and fails the whole refresh, keeping the previous
        # site data instead of writing empty client data.
        _LOGGER.debug(
            "Device coordinator: Clients fetch also failed for site %s "
            "after v1 devices failure; retrying clients",
            site_id,
        )
        clients_models = await _fetch_clients()
    else:
        clients_models = clients_result

    return SiteV1FetchResult(
        devices_models=devices_models,
        clients_models=clients_models,
        v1_devices_error=v1_devices_error,
    )


async def async_fetch_site_legacy_devices(
    *,
    network_client: UniFiNetworkClient,
    site_id: str,
    legacy_site_name: str | None,
    next_wan_seq: Callable[[], int],
    semaphore: asyncio.Semaphore | None = None,
) -> SiteLegacyFetchResult:
    """Fetch classic ``/stat/device`` records for one site with WAN sequencing."""
    if legacy_site_name is None:
        return SiteLegacyFetchResult(devices=[], failed=False, seq=0)

    legacy_seq = 0
    try:
        async with semaphore or nullcontext():
            # Allocate the WAN sequence after acquiring the read permit so full
            # refresh reads stay ordered against concurrent fast polls.
            legacy_seq = next_wan_seq()
            legacy_devices = await network_client.devices.get_legacy_site_devices(
                legacy_site_name
            )
    except Exception as err:
        _LOGGER.debug(
            "Device coordinator: Failed to fetch legacy device data "
            "for site %s (%s): %s",
            site_id,
            legacy_site_name,
            err,
        )
        return SiteLegacyFetchResult(devices=[], failed=True, seq=legacy_seq, error=err)

    return SiteLegacyFetchResult(devices=legacy_devices, failed=False, seq=legacy_seq)


async def async_process_device(
    *,
    network_client: UniFiNetworkClient,
    get_site: Callable[[str], Any],
    site_id: str,
    device_dict: dict[str, Any],
    clients: list[dict[str, Any]],
    legacy_site_name: str | None,
    legacy_device: dict[str, Any] | None,
    clients_by_uplink: dict[str, list[dict[str, Any]]] | None,
    previous_stats_by_site: Mapping[str, Any],
    stats_failures: dict[str, int],
    reused_stats: set[str],
    model_to_dict: Callable[[Any], dict[str, Any]],
    is_unsupported_response: Callable[[Exception], bool],
    semaphore: asyncio.Semaphore | None = None,
) -> tuple[str, dict[str, Any], dict[str, Any]]:
    """
    Process a single device and its stats.

    If ``clients_by_uplink`` is provided, clients for this device are looked up
    directly; otherwise falls back to scanning the ``clients`` list. Port
    metrics are parsed from ``legacy_device`` when it is a non-empty dict; a
    per-device ``get_port_metrics()`` request is made only when that record is
    missing or empty.
    """
    device_id: str = device_dict.get("id", "")
    device_name = device_dict.get("name", device_id)

    try:
        device_mac = (
            device_dict.get("mac")
            or device_dict.get("macAddress")
            or device_dict.get("mac_address")
        )
        site_name = legacy_site_name or site_id
        if not legacy_site_name:
            try:
                site_obj = get_site(site_id)
                if isinstance(site_obj, dict):
                    site_name = (
                        site_obj.get("internalReference")
                        or site_obj.get("internal_reference")
                        or site_name
                    )
            except Exception as err:
                _LOGGER.debug(
                    "Device coordinator: Unable to resolve internal "
                    "site reference for %s: %s",
                    site_id,
                    err,
                )

        async def _fetch_v1_stats() -> dict[str, Any]:
            async with semaphore or nullcontext():
                stats_model = await network_client.devices.get_statistics(
                    site_id, device_id=device_id
                )
            return model_to_dict(stats_model) if stats_model else {}

        async def _fetch_port_metrics(target_site: str, target_mac: str) -> Any | None:
            try:
                if isinstance(legacy_device, dict) and legacy_device:
                    return parse_port_metrics(legacy_device)
                async with semaphore or nullcontext():
                    return await network_client.devices.get_port_metrics(
                        target_site, target_mac
                    )
            except Exception as err:
                _LOGGER.debug(
                    "Legacy PoE/metrics fetch failed: %s",
                    err,
                )
                return None

        # Run v1 statistics and legacy port metrics concurrently; MAC-keyed
        # devices have no v1 UUID. Port metrics come from the site's
        # /stat/device record when present and only fall back to a per-device
        # request under the shared leaf-read semaphore when it is missing or
        # empty.
        fetch_v1 = not device_id_is_mac(device_dict)
        coros: list[Coroutine[Any, Any, Any]] = []
        if fetch_v1:
            coros.append(_fetch_v1_stats())
        fetch_ports = False
        if device_mac and site_name:
            fetch_ports = True
            coros.append(_fetch_port_metrics(site_name, device_mac))

        read_results = await async_gather_settled(coros)
        idx = 0
        stats: dict[str, Any] = read_results[idx] if fetch_v1 else {}
        if fetch_v1:
            idx += 1
        metrics = read_results[idx] if fetch_ports else None

        # Apply legacy per-port metrics after both reads settle so v1 stats
        # keep precedence over legacy CPU/memory/uptime readings.
        if metrics is not None:
            if metrics.port_bytes:
                stats["port_bytes"] = {
                    port_idx: {"rx_bytes": pb.rx_bytes, "tx_bytes": pb.tx_bytes}
                    for port_idx, pb in metrics.port_bytes.items()
                }

            if metrics.poe_ports:
                stats["poe_ports"] = dict(metrics.poe_ports)

            if metrics.poe_total_w is not None:
                stats["poe_total_w"] = metrics.poe_total_w

            fill_missing_stat(
                stats,
                "cpu_utilization_pct",
                CPU_STAT_KEYS,
                metrics.cpu_utilization_pct,
                float,
            )
            fill_missing_stat(
                stats,
                "memory_utilization_pct",
                MEMORY_STAT_KEYS,
                metrics.memory_utilization_pct,
                float,
            )
            fill_missing_stat(
                stats,
                "uptime_sec",
                UPTIME_STAT_KEYS,
                metrics.uptime_sec,
                int,
            )

        if isinstance(legacy_device, dict):
            merge_legacy_system_stats(stats, legacy_device)

        # Add client data to stats
        if stats:
            if clients_by_uplink is not None:
                stats["clients"] = clients_by_uplink.get(device_id, [])
            else:
                # Use camelCase uplinkDeviceId as returned with aliases
                stats["clients"] = [
                    c
                    for c in clients
                    if (c.get("uplinkDeviceId") or c.get("uplink_device_id"))
                    == device_id
                ]
            stats["id"] = device_id

        stats_failures.pop(device_id, None)
        return device_id, device_dict, stats

    except Exception as err:
        if is_unsupported_response(err):
            stats_failures.pop(device_id, None)
            _LOGGER.debug(
                "Statistics not available for device %s (%s): %s",
                device_name,
                device_id,
                err,
            )
            return device_id, device_dict, {}
        if isinstance(err, UniFiAuthenticationError):
            # Revoked credentials: fail the refresh so reauth starts.
            raise
        # One device's statistics timing out, erroring or being rate
        # limited should not fail every entity on every site, and blanking
        # them would make its sensors drop to unknown. Reuse its last good
        # statistics for a few polls; a persistent failure then drops them
        # so frozen values don't stay "available" indefinitely.
        failures = stats_failures.get(device_id, 0) + 1
        stats_failures[device_id] = failures
        previous = previous_stats_by_site.get(site_id, {}).get(device_id)
        if failures <= MAX_STATS_REUSE_POLLS and isinstance(previous, dict):
            _LOGGER.debug(
                "Error getting stats for device %s (%s), keeping last known stats: %s",
                device_name,
                device_id,
                err,
            )
            reused_stats.add(device_id)
            return device_id, device_dict, previous
        log = (
            _LOGGER.warning if failures == MAX_STATS_REUSE_POLLS + 1 else _LOGGER.debug
        )
        log(
            "Statistics for device %s (%s) failed %d times in a row: %s",
            device_name,
            device_id,
            failures,
            err,
        )
        return device_id, device_dict, {}


async def async_fetch_device_details(
    *,
    network_client: UniFiNetworkClient,
    site_id: str,
    device: dict[str, Any],
    source: Literal["v1", "legacy"],
    radio_details_by_site: Mapping[str, Any],
    port_details_by_site: Mapping[str, Any],
    aliases: Mapping[str, Mapping[str, str]],
    last_attempts: dict[tuple[str, str], float],
    details_semaphore: asyncio.Semaphore,
    normalize_mac: Callable[[Any], str | None],
    model_to_dict: Callable[[Any], dict[str, Any]],
    is_unsupported_response: Callable[[Exception], bool],
    monotonic: Callable[[], float],
    semaphore: asyncio.Semaphore | None = None,
) -> tuple[str, dict[str, Any] | None, OfficialPortDetails | None]:
    """Poll one official response for both radio settings and port inventory."""
    device_id: str = device["id"]
    radio = published_radio_details(radio_details_by_site, site_id, device_id)
    ports: OfficialPortDetails | None = None
    official_id = has_official_details_id(
        site_id,
        device,
        device_id,
        source,
        aliases=aliases,
        normalize_mac=normalize_mac,
    )
    switching = _has_feature(device.get("features"), "switching")
    if official_id:
        previous = port_details_by_site.get(site_id, {}).get(device_id)
        if switching:
            ports = previous
        elif source == "legacy" and previous is not None:
            # Classic inventory can omit the feature list for known switches.
            ports = unavailable_port_details(previous)
    radio_due = radio_details_due(
        site_id,
        device,
        device_id,
        last_attempts=last_attempts,
        monotonic=monotonic,
    )
    ports_due = (
        official_id
        and switching
        and details_due(
            site_id,
            device_id,
            last_attempts=last_attempts,
            monotonic=monotonic,
        )
    )
    if not (radio_due or ports_due):
        return device_id, radio, ports

    try:
        # Bound optional I/O and semaphore wait to one device poll interval.
        async with (
            asyncio.timeout(SCAN_INTERVAL_DEVICE.total_seconds()),
            details_semaphore,
            semaphore or nullcontext(),
        ):
            last_attempts[(site_id, device_id)] = monotonic()
            model = await network_client.devices.get(site_id, device_id)
    except Exception as err:
        if isinstance(err, UniFiAuthenticationError) and not is_unsupported_response(
            err
        ):
            raise
        _LOGGER.debug("Network device details unavailable (%s)", type(err).__name__)
        if radio_due and radio is not None:
            radio = {**radio, "available": False}
        if ports_due:
            ports = unavailable_port_details(ports)
        return device_id, radio, ports

    if radio_due:
        details = model_to_dict(model) if model else {}
        interfaces = details.get("interfaces")
        raw_radios = interfaces.get("radios") if isinstance(interfaces, dict) else None
        radios = raw_radios if isinstance(raw_radios, list) else []
        radio = {
            "radios": radios,
            "radios_by_band": radio_band_map(radios),
            "available": True,
        }
    if ports_due:
        try:
            ports = normalize_official_ports(
                model.model_dump(by_alias=True, exclude_unset=True) if model else {}
            )
        except Exception as err:
            _LOGGER.debug("Invalid Network port details (%s)", type(err).__name__)
            ports = unavailable_port_details(ports)
    return device_id, radio, ports


async def async_process_site(
    *,
    network_client: UniFiNetworkClient,
    site_id: str,
    legacy_site_name: str | None,
    device_legacy_seqs: dict[tuple[str, str], int] | None,
    next_wan_seq: Callable[[], int],
    aliases: Mapping[str, Mapping[str, str]],
    legacy_fallback_sites: set[str],
    legacy_wan_failures: dict[str, int],
    reuse_previous_wans: Callable[[str, list[dict[str, Any]]], None],
    speedtest: DeviceSpeedtestHelper,
    legacy_enricher: LegacySiteEnricher,
    process_device: Callable[..., Any],
    fetch_device_details: Callable[[str, dict[str, Any], Literal["v1", "legacy"]], Any],
    model_to_dict: Callable[[Any], dict[str, Any]],
    semaphore: asyncio.Semaphore | None = None,
) -> SiteProcessResult:
    """Process a single site's devices and clients (v1 with legacy fallback)."""
    v1_fetch, legacy_fetch = await async_gather_settled(
        (
            async_fetch_site_v1_data(
                network_client=network_client,
                site_id=site_id,
                legacy_site_name=legacy_site_name,
                semaphore=semaphore,
            ),
            async_fetch_site_legacy_devices(
                network_client=network_client,
                site_id=site_id,
                legacy_site_name=legacy_site_name,
                next_wan_seq=next_wan_seq,
                semaphore=semaphore,
            ),
        )
    )

    legacy_devices = legacy_fetch.devices
    legacy_as_primary = False
    legacy_failed = legacy_fetch.failed
    legacy_seq = legacy_fetch.seq
    normalize_mac = legacy_enricher.normalize_mac

    # When v1 devices failed with HTTP 500, use legacy devices as the
    # primary device list, mapped to v1-shaped dicts.
    if v1_fetch.v1_devices_error is not None:
        if legacy_fetch.failed:
            # Both v1 and legacy failed. Re-raise the v1 error so the
            # refresh fails and the previous device state is kept,
            # rather than wiping the device registry with empty data.
            raise v1_fetch.v1_devices_error from legacy_fetch.error
        if not legacy_devices:
            # The legacy endpoint served nothing useful. It cannot be
            # distinguished from an empty site, so fail the refresh and
            # keep the previous device state rather than wiping it.
            raise v1_fetch.v1_devices_error
        devices = [
            legacy_enricher.legacy_device_to_v1_dict(legacy_device)
            for legacy_device in legacy_devices
            if isinstance(legacy_device, dict)
        ]
        site_aliases = aliases.get(site_id, {})
        for device in devices:
            mac = normalize_mac(device.get("macAddress") or device.get("mac"))
            if mac and mac in site_aliases:
                device["id"] = site_aliases[mac]

        legacy_as_primary = True
        source: Literal["v1", "legacy"] = "legacy"
        log = _LOGGER.debug if site_id in legacy_fallback_sites else _LOGGER.info
        legacy_fallback_sites.add(site_id)
        log(
            "Device coordinator: Using %d legacy devices as primary "
            "source for site %s (v1 endpoint unavailable)",
            len(devices),
            site_id,
        )
    else:
        # Enrich poll-owned copies, including dictionary-shaped API records.
        devices = [
            dict(d) if isinstance(d, dict) else model_to_dict(d)
            for d in v1_fetch.devices_models
        ]
        source = "v1"
        if site_id in legacy_fallback_sites:
            legacy_fallback_sites.remove(site_id)
            _LOGGER.info(
                "Device coordinator: v1 devices endpoint recovered for site %s",
                site_id,
            )

    clients = [model_to_dict(c) for c in v1_fetch.clients_models]

    device_macs: dict[str, str] = {}
    for device in devices:
        dev_id = device.get("id")
        mac = normalize_mac(device.get("macAddress") or device.get("mac"))
        if dev_id and mac:
            device_macs[str(dev_id)] = mac

    legacy_devices_by_mac = {
        normalized_mac: legacy_device
        for legacy_device in legacy_devices
        if isinstance(legacy_device, dict)
        and (
            normalized_mac := normalize_mac(
                legacy_device.get("mac") or legacy_device.get("macAddress")
            )
        )
        is not None
    }

    # Capture the controller's untouched outlet arrays before
    # ``_merge_legacy_outlet_data`` replaces ``outlet_table`` with the
    # normalizer's model dump. The display record keeps that model; the
    # payload rule judges only these raw values.
    raw_outlet_arrays: dict[str, dict[str, Any]] = {}
    for device in devices:
        raw_device_id = device.get("id")
        if raw_device_id is None:
            continue
        if not legacy_as_primary:
            led_mac = normalize_mac(device.get("macAddress", device.get("mac")))
            led_source = (
                legacy_devices_by_mac.get(led_mac) if led_mac is not None else None
            )
            legacy_enricher.merge_legacy_led_data(device, led_source)
        raw_source = legacy_enricher.legacy_device_for(device, legacy_devices_by_mac)
        raw_outlet_arrays[str(raw_device_id)] = legacy_enricher.raw_outlet_arrays(
            raw_source if raw_source is not None else device
        )

    if legacy_devices_by_mac:
        for device in devices:
            legacy_enricher.merge_device_fields(
                device,
                legacy_devices_by_mac,
                legacy_as_primary=legacy_as_primary,
            )
        record_legacy_wan_seqs(
            site_id,
            devices,
            lambda dev: legacy_enricher.legacy_device_for(dev, legacy_devices_by_mac),
            legacy_seq,
            device_legacy_seqs,
        )

    wan_interfaces: dict[str, dict[str, str]] = {}
    if legacy_devices_by_mac:
        for device in devices:
            dev_id = device.get("id")
            if not dev_id:
                continue
            legacy_dev = legacy_enricher.legacy_device_for(
                device, legacy_devices_by_mac
            )
            if legacy_dev is not None and (
                ifaces := normalize_legacy_wan_interfaces(legacy_dev)
            ):
                wan_interfaces[str(dev_id)] = ifaces

    def _legacy_device_for(dev: dict[str, Any]) -> dict[str, Any] | None:
        return legacy_enricher.legacy_device_for(dev, legacy_devices_by_mac)

    gateway_devices: list[dict[str, Any]] = []
    if legacy_failed:
        reuse_previous_wans(site_id, devices)
    else:
        legacy_wan_failures.pop(site_id, None)
        gateway_devices = [
            device
            for device in devices
            if is_gateway_for_speedtest(device, _legacy_device_for(device))
        ]

    legacy_macs: LegacyMacs = None
    if legacy_site_name is not None:
        # An empty legacy answer next to a non-empty v1 one is not
        # evidence that a device is gone, just as it is not a usable
        # fallback list above.
        legacy_macs = (
            frozenset(legacy_devices_by_mac)
            if legacy_devices_by_mac
            else LEGACY_UNVERIFIED
        )

    _LOGGER.debug(
        "Device coordinator: Site %s - Found %d devices and %d clients",
        site_id,
        len(devices),
        len(clients),
    )

    # Log sample device keys for debugging data format issues
    if devices:
        sample_device = devices[0]
        _LOGGER.debug(
            "Device coordinator: Sample device keys for site %s: %s",
            site_id,
            list(sample_device.keys()),
        )

    # Group clients by uplink device in a single pass
    clients_by_uplink: dict[str, list[dict[str, Any]]] = {}
    for client in clients:
        uplink_id = client.get("uplinkDeviceId") or client.get("uplink_device_id")
        if isinstance(uplink_id, str) and uplink_id:
            clients_by_uplink.setdefault(uplink_id, []).append(client)

    # Overlap per-device stats, details, and v2 speedtest history reads.
    device_coros = [
        process_device(
            site_id,
            device,
            clients,
            legacy_site_name=legacy_site_name,
            legacy_device=_legacy_device_for(device),
            clients_by_uplink=clients_by_uplink,
        )
        for device in devices
    ]
    # One details request per device serves both optional projections.
    detail_devices = {
        device["id"]: device
        for device in devices
        if isinstance(device.get("id"), str) and device["id"]
    }
    detail_coros = [
        fetch_device_details(site_id, device, source)
        for device in detail_devices.values()
    ]
    wave_coros: list[Coroutine[Any, Any, Any]] = [*device_coros, *detail_coros]
    fetch_speedtest = False
    if gateway_devices and legacy_site_name is not None:
        fetch_speedtest = True
        wave_coros.append(
            speedtest.async_fetch_v2_history(
                network_client,
                site_id,
                legacy_site_name,
                semaphore=semaphore,
            )
        )
    wave_results = await async_gather_settled(wave_coros)
    n_devices = len(device_coros)
    n_details = len(detail_coros)
    results = wave_results[:n_devices]
    detail_results = wave_results[n_devices : n_devices + n_details]
    v2_records: list[Any] | None = (
        wave_results[n_devices + n_details] if fetch_speedtest else None
    )

    # Reconcile gateway speedtest fields only after the concurrent wave settles
    # so device dicts are never mutated while device/details tasks read them.
    if gateway_devices:
        speedtest.reconcile_site_gateways(
            site_id=site_id,
            legacy_site_name=legacy_site_name,
            gateway_devices=gateway_devices,
            legacy_device_for=_legacy_device_for,
            v2_records=v2_records,
        )

    # Organize results
    devices_dict = {}
    stats_dict = {}
    for device_id, device, stats in results:
        if device_id:
            devices_dict[device_id] = device
            stats_dict[device_id] = stats

    clients_dict: dict[str, dict[str, Any]] = {
        str(client.get("id")): client for client in clients if client.get("id")
    }

    radio_details: dict[str, dict[str, Any]] = {
        radio_device_id: radio_record
        for radio_device_id, radio_record, _ in detail_results
        if radio_device_id and isinstance(radio_record, dict)
    }

    return SiteProcessResult(
        devices=devices_dict,
        stats=stats_dict,
        clients=clients_dict,
        source=source,
        device_macs=device_macs,
        raw_outlet_arrays=raw_outlet_arrays,
        radio_details=radio_details,
        port_details={
            device_id: ports
            for device_id, _, ports in detail_results
            if ports is not None
        },
        wan_interfaces=wan_interfaces,
        legacy_macs=legacy_macs,
    )
