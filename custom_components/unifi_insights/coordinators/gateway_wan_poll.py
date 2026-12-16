# Copyright 2026 UniFi Insights contributors
"""Local-only 5-second gateway WAN traffic fast poller (#597)."""

from __future__ import annotations

import asyncio
import logging
import time
from collections.abc import Mapping
from contextlib import suppress
from http import HTTPStatus
from typing import TYPE_CHECKING, Any, Final, NamedTuple

from homeassistant.core import callback
from homeassistant.helpers.event import async_track_time_interval
from unifi_official_api import (
    UniFiAuthenticationError,
    UniFiResponseError,
    UniFiUnsupportedError,
)

from custom_components.unifi_insights.const import (
    CONF_CONNECTION_TYPE,
    CONNECTION_TYPE_LOCAL,
    DOMAIN,
    SCAN_INTERVAL_GATEWAY_WAN,
)
from custom_components.unifi_insights.data_transforms import (
    NETWORK_FACTS_KEY,
    build_site_network_facts,
    device_kind,
    normalize_legacy_active_wan,
    normalize_legacy_active_wan_link,
    normalize_legacy_speedtest,
    normalize_legacy_uplink_rates,
    normalize_legacy_wan_geo,
    normalize_legacy_wan_ip,
    normalize_legacy_wan_ipv6,
    normalize_legacy_wans,
)

if TYPE_CHECKING:
    from collections.abc import Callable
    from datetime import datetime

    from homeassistant.config_entries import ConfigEntry
    from homeassistant.core import HomeAssistant
    from unifi_official_api.network import UniFiNetworkClient

_LOGGER = logging.getLogger(__name__)

_FAST_POLL_BASE_BACKOFF_SECONDS: Final = 10.0
_FAST_POLL_MAX_BACKOFF_SECONDS: Final = 60.0


class GatewayTarget(NamedTuple):
    """One local gateway eligible for 5-second WAN telemetry sampling."""

    site_id: str
    device_id: str
    legacy_site_name: str
    mac: str


def record_legacy_wan_seqs(
    site_id: str,
    devices: list[dict[str, Any]],
    legacy_device_for: Callable[[dict[str, Any]], dict[str, Any] | None],
    legacy_seq: int,
    target: dict[tuple[str, str], int] | None,
) -> None:
    """Record the legacy-read sequence for every device matched in a site fetch."""
    if target is None or legacy_seq <= 0:
        return
    for device in devices:
        dev_id = device.get("id")
        if dev_id and legacy_device_for(device) is not None:
            target[(site_id, str(dev_id))] = legacy_seq


def merge_legacy_wan_fields(
    device_dict: dict[str, Any],
    legacy_device: dict[str, Any],
) -> None:
    """Merge normalized WAN, Active WAN, IP, geo, speedtest, and link fields."""
    wans = normalize_legacy_wans(legacy_device)
    if wans:
        device_dict["wans"] = wans
    active_wan = normalize_legacy_active_wan(legacy_device)
    if active_wan is not None:
        device_dict["active_wan"] = active_wan
    active_wan_link = normalize_legacy_active_wan_link(legacy_device)
    if active_wan_link is not None:
        device_dict["active_wan_link"] = active_wan_link
    if (
        wans
        or active_wan is not None
        or device_kind(device_dict) == "gateway"
        or device_kind(legacy_device) == "gateway"
    ):
        wan_ip = normalize_legacy_wan_ip(legacy_device, active_wan=active_wan)
        if wan_ip is not None:
            device_dict["wan_ip"] = wan_ip
        wan_ipv6 = normalize_legacy_wan_ipv6(legacy_device, active_wan=active_wan)
        if wan_ipv6 is not None:
            device_dict["wan_ipv6"] = wan_ipv6
        wan_geo = normalize_legacy_wan_geo(legacy_device)
        if wan_geo:
            device_dict["wan_geo"] = wan_geo
        speedtest = normalize_legacy_speedtest(legacy_device)
        if speedtest is not None:
            device_dict["speedtest"] = speedtest


def discover_gateway_targets(
    snapshot: Mapping[str, Any],
    resolve_legacy_site_name: Callable[[str], str | None],
) -> tuple[GatewayTarget, ...]:
    """Return local gateway targets from the latest DeviceCoordinator snapshot."""
    devices_by_site = snapshot.get("devices")
    if not isinstance(devices_by_site, Mapping):
        return ()

    targets: list[GatewayTarget] = []
    for site_id, site_devices in devices_by_site.items():
        if not isinstance(site_devices, Mapping):
            continue
        site_key = str(site_id)
        raw_site_name = resolve_legacy_site_name(site_key)
        if not isinstance(raw_site_name, str) or not raw_site_name.strip():
            continue
        legacy_site_name = raw_site_name.strip()

        for device_id, device in site_devices.items():
            if not isinstance(device, Mapping):
                continue
            if not (
                device_kind(device) == "gateway"
                or bool(device.get("wans"))
                or device.get("active_wan") is not None
            ):
                continue
            raw_mac = (
                device.get("macAddress")
                or device.get("mac")
                or device.get("mac_address")
            )
            if not isinstance(raw_mac, str) or not raw_mac.strip():
                continue
            targets.append(
                GatewayTarget(
                    site_id=str(site_id),
                    device_id=str(device_id),
                    legacy_site_name=legacy_site_name,
                    mac=raw_mac.strip().lower(),
                )
            )
    return tuple(targets)


def apply_gateway_wan_sample(
    snapshot: Mapping[str, Any],
    *,
    site_id: str,
    device_id: str,
    legacy_device: Mapping[str, Any],
) -> dict[str, Any] | None:
    """
    Return a copy-on-write snapshot updated with one gateway's live WAN sample.

    Updates live uplink RX/TX rates, ``wan_ip``, ``active_wan``, ``wans``, and
    ``active_wan_link`` (``uplink.up``) without mutating the existing snapshot.
    Returns ``None`` when the gateway is no longer present or the sample carries
    no usable fields.
    """
    devices_by_site = snapshot.get("devices")
    if not isinstance(devices_by_site, Mapping):
        return None
    site_devices = devices_by_site.get(site_id)
    if not isinstance(site_devices, Mapping) or device_id not in site_devices:
        return None
    existing_device = site_devices[device_id]
    if not isinstance(existing_device, Mapping):
        return None

    has_uplink_block = isinstance(legacy_device.get("uplink"), Mapping)
    rx_bytes_s, tx_bytes_s = normalize_legacy_uplink_rates(legacy_device)
    wans = normalize_legacy_wans(dict(legacy_device))
    active_wan = normalize_legacy_active_wan(legacy_device)
    wan_ip = normalize_legacy_wan_ip(legacy_device, active_wan=active_wan)
    wan_ipv6 = normalize_legacy_wan_ipv6(legacy_device, active_wan=active_wan)
    active_wan_link = normalize_legacy_active_wan_link(legacy_device)
    clears_stale_field = (has_uplink_block or bool(wans)) and (
        (active_wan_link is None and "active_wan_link" in existing_device)
        or (wan_ip is None and "wan_ip" in existing_device)
        or (wan_ipv6 is None and "wan_ipv6" in existing_device)
    )

    if (
        rx_bytes_s is None
        and tx_bytes_s is None
        and not wans
        and active_wan is None
        and wan_ip is None
        and wan_ipv6 is None
        and active_wan_link is None
        and not clears_stale_field
    ):
        return None

    new_device = dict(existing_device)
    if wans:
        new_device["wans"] = wans
    if active_wan is not None:
        new_device["active_wan"] = active_wan
    elif wans:
        new_device.pop("active_wan", None)
    if wan_ip is not None:
        new_device["wan_ip"] = wan_ip
    elif has_uplink_block or wans:
        new_device.pop("wan_ip", None)
    if wan_ipv6 is not None:
        new_device["wan_ipv6"] = wan_ipv6
    elif has_uplink_block or wans:
        new_device.pop("wan_ipv6", None)
    if active_wan_link is not None:
        new_device["active_wan_link"] = active_wan_link
    elif has_uplink_block or wans:
        new_device.pop("active_wan_link", None)

    stats_by_site = snapshot.get("stats")
    existing_site_stats = (
        stats_by_site.get(site_id, {}) if isinstance(stats_by_site, Mapping) else {}
    )
    existing_stats = (
        existing_site_stats.get(device_id, {})
        if isinstance(existing_site_stats, Mapping)
        else {}
    )
    new_stats = dict(existing_stats) if isinstance(existing_stats, Mapping) else {}

    if rx_bytes_s is not None or tx_bytes_s is not None:
        raw_uplink = new_stats.get("uplink")
        new_uplink = dict(raw_uplink) if isinstance(raw_uplink, Mapping) else {}
        if rx_bytes_s is not None:
            rx_bps = float(rx_bytes_s) * 8.0
            new_stats["rx_bytes_per_sec"] = rx_bytes_s
            new_stats["rxRateBps"] = rx_bps
            new_stats["rx_rate_bps"] = rx_bps
            new_uplink["rx_bytes_per_sec"] = rx_bytes_s
            new_uplink["rxRateBps"] = rx_bps
            new_uplink["rx_rate_bps"] = rx_bps
        if tx_bytes_s is not None:
            tx_bps = float(tx_bytes_s) * 8.0
            new_stats["tx_bytes_per_sec"] = tx_bytes_s
            new_stats["txRateBps"] = tx_bps
            new_stats["tx_rate_bps"] = tx_bps
            new_uplink["tx_bytes_per_sec"] = tx_bytes_s
            new_uplink["txRateBps"] = tx_bps
            new_uplink["tx_rate_bps"] = tx_bps
        new_stats["uplink"] = new_uplink

    new_site_devices = {**site_devices, device_id: new_device}
    new_devices_by_site = {**devices_by_site, site_id: new_site_devices}

    new_site_stats = (
        {**existing_site_stats, device_id: new_stats}
        if isinstance(existing_site_stats, Mapping)
        else {device_id: new_stats}
    )
    new_stats_by_site = (
        {**stats_by_site, site_id: new_site_stats}
        if isinstance(stats_by_site, Mapping)
        else {site_id: new_site_stats}
    )

    new_facts_by_site = dict(snapshot.get(NETWORK_FACTS_KEY) or {})
    new_facts_by_site[site_id] = build_site_network_facts(
        new_site_devices,
        new_site_stats,
    )

    return {
        **snapshot,
        "devices": new_devices_by_site,
        "stats": new_stats_by_site,
        NETWORK_FACTS_KEY: new_facts_by_site,
    }


def _is_permanent_disable_error(err: Exception) -> bool:
    """Return True when the fast-poll endpoint is unsupported or unauthorized."""
    if isinstance(err, (UniFiUnsupportedError, UniFiAuthenticationError)):
        return True
    if isinstance(err, UniFiResponseError):
        return err.status_code in (
            HTTPStatus.NOT_FOUND,
            HTTPStatus.METHOD_NOT_ALLOWED,
        )
    return False


class GatewayWanFastPoller:
    """
    Entry-scoped 5-second local gateway WAN poller owned by DeviceCoordinator.

    Automatically enabled only on local console entries with at least one
    discovered gateway. Disables cleanly on unsupported responses, backs off on
    transient errors without failing the 30-second DeviceCoordinator, and
    cancels all timers/tasks on shutdown.
    """

    def __init__(
        self,
        hass: HomeAssistant,
        entry: ConfigEntry,
        network_client: UniFiNetworkClient,
        *,
        get_data: Callable[[], dict[str, Any]],
        publish_data: Callable[[dict[str, Any]], None],
    ) -> None:
        """Initialize the local gateway WAN fast poller."""
        self._hass = hass
        self._entry = entry
        self._network_client = network_client
        self._get_data = get_data
        self._publish_data = publish_data
        self._is_local: bool = (
            entry.data.get(CONF_CONNECTION_TYPE, CONNECTION_TYPE_LOCAL)
            == CONNECTION_TYPE_LOCAL
        )
        self._targets: tuple[GatewayTarget, ...] = ()
        self._disabled: bool = not self._is_local
        self._unsub_timer: Callable[[], None] | None = None
        self._task: asyncio.Task[None] | None = None
        self._consecutive_failures: int = 0
        self._backoff_until: float = 0.0
        self._wan_seq: int = 0
        self._published_wan_seq: dict[tuple[str, str], int] = {}
        self._latest_samples: dict[tuple[str, str], tuple[int, dict[str, Any]]] = {}

    def published_seqs_snapshot(self) -> dict[tuple[str, str], int]:
        """Return a snapshot of the latest committed WAN sequence per gateway."""
        return dict(self._published_wan_seq)

    def next_wan_seq(self) -> int:
        """Return a strictly increasing sequence number for a WAN read."""
        self._wan_seq += 1
        return self._wan_seq

    @property
    def is_running(self) -> bool:
        """Return True when the 5-second fast-poll timer is active."""
        return self._unsub_timer is not None

    @property
    def is_disabled(self) -> bool:
        """Return True when fast polling is disabled (remote or unsupported)."""
        return self._disabled

    def sync_from_snapshot(
        self,
        snapshot: Mapping[str, Any],
        resolve_legacy_site_name: Callable[[str], str | None],
    ) -> None:
        """Update local gateway targets from the latest coordinator snapshot."""
        if self._disabled:
            return
        self._targets = discover_gateway_targets(snapshot, resolve_legacy_site_name)
        active_keys = {(target.site_id, target.device_id) for target in self._targets}
        self._latest_samples = {
            key: value
            for key, value in self._latest_samples.items()
            if key in active_keys
        }
        self._published_wan_seq = {
            key: seq
            for key, seq in self._published_wan_seq.items()
            if key in active_keys
        }
        if self._targets:
            self._start_timer()
        else:
            self._stop_timer()

    def reconcile_full_refresh(
        self,
        snapshot: dict[str, Any],
        *,
        device_legacy_seqs: Mapping[tuple[str, str], int],
        fallback_published_seqs: Mapping[tuple[str, str], int] | None = None,
    ) -> dict[str, Any]:
        """
        Reconcile a full DeviceCoordinator refresh against fast-poll WAN samples.

        Every gateway WAN read (full refresh or fast poll) takes a strictly
        increasing sequence from ``next_wan_seq()`` before its ``await``:
        - When a gateway's full legacy read succeeded (``full_seq > 0``) and a
          fast-poll sample has a higher sequence, re-apply the newer fast-poll
          sample so the full refresh never reverts a failover or link drop.
        - When a gateway's full legacy read failed or omitted it
          (``full_seq == 0``), compare against ``fallback_published_seqs`` (the
          published WAN sequence captured when the full refresh started, before
          ``_reuse_previous_wans`` copied fallback state): re-apply a fast-poll
          sample when it was published *during* this refresh
          (``latest_seq > fallback_seq``) even if the request started just
          before the full refresh began, while retiring pre-existing samples so
          failed legacy reads never resurrect superseded state or hold stale
          WAN state past ``DeviceCoordinator``'s bounded reuse window.
        - Whenever a full refresh supersedes or retires a fast-poll sample,
          remove it from ``_latest_samples`` and advance ``_published_wan_seq``
          (when ``full_seq > 0``) so late-arriving older fast polls are dropped.
        """
        current = snapshot
        all_keys = set(device_legacy_seqs) | set(self._latest_samples)
        for key in all_keys:
            site_id, device_id = key
            full_seq = device_legacy_seqs.get(key, 0)
            fallback_seq = (
                fallback_published_seqs.get(key, 0)
                if fallback_published_seqs is not None
                else 0
            )
            effective_seq = full_seq if full_seq > 0 else fallback_seq
            latest = self._latest_samples.get(key)
            if latest is not None and latest[0] > effective_seq:
                updated = apply_gateway_wan_sample(
                    current,
                    site_id=site_id,
                    device_id=device_id,
                    legacy_device=latest[1],
                )
                if updated is not None:
                    current = updated
                self._published_wan_seq[key] = max(
                    self._published_wan_seq.get(key, 0), latest[0]
                )
            else:
                if full_seq > 0:
                    self._published_wan_seq[key] = max(
                        self._published_wan_seq.get(key, 0), full_seq
                    )
                self._latest_samples.pop(key, None)
        return current

    def _start_timer(self) -> None:
        """Start the 5-second fast-poll timer if not already running."""
        if self._unsub_timer is not None:
            return
        self._unsub_timer = async_track_time_interval(
            self._hass,
            self._handle_tick,
            SCAN_INTERVAL_GATEWAY_WAN,
            cancel_on_shutdown=True,
        )

    def _stop_timer(self) -> None:
        """Stop the 5-second fast-poll timer if running."""
        if self._unsub_timer is not None:
            self._unsub_timer()
            self._unsub_timer = None

    @callback
    def _handle_tick(self, _now: datetime | None = None) -> None:
        """Schedule one non-overlapping fast-poll refresh when not backed off."""
        if self._disabled or not self._targets:
            return
        if self._task is not None and not self._task.done():
            return
        if time.monotonic() < self._backoff_until:
            return
        self._task = self._entry.async_create_background_task(
            self._hass,
            self.async_poll_once(),
            name=f"{DOMAIN}_gateway_wan_fast_poll_{self._entry.entry_id}",
        )

    async def async_poll_once(self) -> None:
        """Fetch live WAN telemetry once for every tracked local gateway."""
        if self._disabled or not self._targets:
            return

        samples: list[tuple[GatewayTarget, int, dict[str, Any]]] = []
        for target in self._targets:
            sample_seq = self.next_wan_seq()
            try:
                legacy_device = (
                    await self._network_client.devices.get_legacy_device_stats(
                        target.legacy_site_name,
                        target.mac,
                    )
                )
            except asyncio.CancelledError:
                raise
            except Exception as err:
                if _is_permanent_disable_error(err):
                    self._disabled = True
                    self._stop_timer()
                    _LOGGER.info(
                        "Gateway WAN fast poll disabled "
                        "(endpoint unsupported or unauthorized): %s",
                        type(err).__name__,
                    )
                    return
                self._consecutive_failures += 1
                exponent = min(self._consecutive_failures - 1, 10)
                delay = min(
                    _FAST_POLL_BASE_BACKOFF_SECONDS * (2**exponent),
                    _FAST_POLL_MAX_BACKOFF_SECONDS,
                )
                self._backoff_until = time.monotonic() + delay
                _LOGGER.debug(
                    "Gateway WAN fast poll transient error (%s); backing off for %.0fs",
                    type(err).__name__,
                    delay,
                )
                return

            if isinstance(legacy_device, dict) and legacy_device:
                samples.append((target, sample_seq, legacy_device))

        self._consecutive_failures = 0
        self._backoff_until = 0.0
        if not samples:
            return

        # Read the latest published snapshot only after the last await so a
        # concurrent DeviceCoordinator refresh or overlay is never clobbered (ADR-013),
        # and drop any slow sample superseded by a newer committed read.
        current_snapshot = self._get_data()
        updated = False
        for target, sample_seq, legacy_device in samples:
            key = (target.site_id, target.device_id)
            if sample_seq < self._published_wan_seq.get(key, 0):
                continue
            self._latest_samples[key] = (sample_seq, legacy_device)
            self._published_wan_seq[key] = sample_seq
            next_snapshot = apply_gateway_wan_sample(
                current_snapshot,
                site_id=target.site_id,
                device_id=target.device_id,
                legacy_device=legacy_device,
            )
            if next_snapshot is not None:
                current_snapshot = next_snapshot
                updated = True

        if updated:
            self._publish_data(current_snapshot)

    async def async_shutdown(self) -> None:
        """Cancel timer and any in-flight fast-poll task cleanly."""
        self._stop_timer()
        task = self._task
        self._task = None
        if task is not None and not task.done():
            task.cancel()
            with suppress(asyncio.CancelledError):
                await task
