# Copyright 2026 UniFi Insights contributors
"""Site configuration and legacy section helpers for UnifiInsightsConfigCoordinator."""

from __future__ import annotations

import asyncio
import inspect
import logging
import math
import re
from collections import Counter
from collections.abc import Iterable, Mapping
from contextlib import nullcontext
from dataclasses import dataclass
from functools import partial
from http import HTTPStatus
from typing import TYPE_CHECKING, Any, Final, Literal, NamedTuple

from unifi_official_api import UniFiAuthenticationError
from unifi_official_api.network.models import is_predefined_nat_rule
from unifi_official_api.network.models.report import SiteReportBucket

from custom_components.unifi_insights.topology import normalize_mac

if TYPE_CHECKING:
    from collections.abc import Awaitable, Callable, Sequence

    from unifi_official_api.network import UniFiNetworkClient
    from unifi_official_api.network.models.stats import StatsSeries, StatsSeriesBucket

_LOGGER = logging.getLogger(__name__)

SECTION_OUTCOME_OK: Final = "ok"
SECTION_OUTCOME_UNSUPPORTED: Final = "unsupported"
SECTION_OUTCOME_FAILED: Final = "failed"

__all__ = [
    "SECTION_OUTCOME_FAILED",
    "SECTION_OUTCOME_OK",
    "SECTION_OUTCOME_UNSUPPORTED",
    "InternetActivityFetchResult",
    "SiteNetworkConfig",
    "aggregate_internet_activity_windows",
    "aggregate_modern_internet_activity_windows",
    "async_call_site_report",
    "async_fetch_site_firewall",
    "async_fetch_site_internet_activity",
    "async_fetch_site_modern_internet_activity",
    "async_fetch_site_network_config",
    "async_fetch_site_routes",
    "async_fetch_site_rule_section",
    "async_fetch_site_vouchers",
    "async_fetch_site_wifi_and_links",
    "async_gather_reads",
    "async_update_site_internet_activity",
    "client_links",
    "enrich_wifi",
    "is_derived_firewall_rule",
    "is_predefined_firewall_rule",
    "is_predefined_nat_rule",
    "map_legacy_site_names",
    "map_legacy_stats_site_ids",
    "resolve_report_site_name",
    "rule_display_name",
    "verified_legacy_site_name",
    "wifi_qr_payload",
]


async def async_gather_reads(*reads: Awaitable[Any]) -> list[Any]:
    """Drain every sibling and propagate one error, preferring reauthentication."""
    results = await asyncio.gather(*reads, return_exceptions=True)
    for result in results:
        if isinstance(result, UniFiAuthenticationError):
            raise result
    for result in results:
        if isinstance(result, BaseException):
            raise result
    return results


def map_legacy_site_names(
    integration_sites: dict[str, dict[str, Any]],
    legacy_sites: list[dict[str, Any]],
) -> dict[str, str]:
    """Map integration site IDs to classic ("legacy") site names."""

    def _norm(value: Any) -> str | None:
        if not isinstance(value, str):
            return None
        stripped = value.strip().lower()
        return stripped or None

    legacy: list[tuple[str, set[str]]] = []
    for site in legacy_sites:
        name = site.get("name")
        if not isinstance(name, str) or not name:
            continue
        candidates = {
            c
            for c in (
                _norm(name),
                _norm(site.get("desc")),
                _norm(site.get("description")),
            )
            if c is not None
        }
        legacy.append((name, candidates))

    mappings: dict[str, str] = {}
    for site_id, site_data in integration_sites.items():
        candidates = {
            c
            for c in (
                _norm(site_id),
                _norm(site_data.get("name")),
                _norm(site_data.get("description")),
                _norm(site_data.get("desc")),
            )
            if c is not None
        }
        for legacy_name, legacy_candidates in legacy:
            if candidates & legacy_candidates:
                mappings[site_id] = legacy_name
                break
        if site_id not in mappings and len(legacy) == 1:
            mappings[site_id] = legacy[0][0]
    return mappings


def wifi_qr_payload(
    ssid: str,
    passphrase: str | None,
    security: str | None,
    *,
    hidden: bool,
) -> str:
    """
    Build a standard ``WIFI:`` QR payload string.

    Follows the de-facto WiFi network config QR format consumed by phone
    cameras: ``WIFI:T:<auth>;S:<ssid>;P:<password>;H:<hidden>;;``.
    """

    def _escape(value: str) -> str:
        for char in ("\\", ";", ",", ":", '"'):
            value = value.replace(char, f"\\{char}")
        return value

    security_lower = (security or "").lower()
    if not passphrase or security_lower in ("", "open", "none"):
        auth = "nopass"
    elif "wep" in security_lower:
        auth = "WEP"
    else:
        auth = "WPA"

    parts = [f"T:{auth}", f"S:{_escape(ssid)}"]
    if auth != "nopass" and passphrase:
        parts.append(f"P:{_escape(passphrase)}")
    if hidden:
        parts.append("H:true")
    return "WIFI:" + ";".join(parts) + ";;"


def enrich_wifi(
    wifi_dict: dict[str, dict[str, Any]],
    legacy_configs: list[dict[str, Any]],
    active_clients: list[dict[str, Any]],
) -> None:
    """
    Add secrets, per-SSID client counts, and QR payloads to WiFi data.

    Secrets come from the classic ``/rest/wlanconf`` data (the official API
    redacts them); per-SSID counts are derived from active clients' essid.
    """
    configs_by_name = {
        config.get("name"): config for config in legacy_configs if config.get("name")
    }

    counts: dict[str, int] = {}
    for client in active_clients:
        if client.get("is_wired"):
            continue
        essid = client.get("essid")
        if essid:
            counts[essid] = counts.get(essid, 0) + 1

    for wifi in wifi_dict.values():
        ssid = wifi.get("name") or wifi.get("ssid")
        if not ssid:
            continue

        wifi["num_connected_clients"] = counts.get(ssid, 0)

        config = configs_by_name.get(ssid)
        if config is None:
            continue

        passphrase = config.get("x_passphrase")
        security = config.get("security")
        hidden = bool(config.get("hide_ssid"))
        wifi["ssid"] = ssid
        wifi["passphrase"] = passphrase
        wifi["security"] = security
        wifi["wpa_mode"] = config.get("wpa_mode")
        wifi["hide_ssid"] = hidden
        wifi["is_guest"] = config.get("is_guest", wifi.get("isGuest", False))
        wifi["qr_code"] = wifi_qr_payload(ssid, passphrase, security, hidden=hidden)


def client_links(active_clients: list[Any]) -> dict[str, dict[str, Any]]:
    """
    Extract each active client's switch port, AP, VLAN and network name.

    The v1 clients endpoint leaves swMac/swPort/apMac/vlan/networkId null
    on current firmware; the classic /stat/sta response (already fetched
    for per-SSID counts) carries them. Keyed by normalised client MAC so
    the topology builder can join it to v1 clients.
    """
    links: dict[str, dict[str, Any]] = {}
    for client in active_clients:
        if not isinstance(client, dict):
            continue
        client_mac = normalize_mac(client.get("mac"))
        if client_mac is None:
            continue
        link: dict[str, Any] = {}
        for key in ("sw_mac", "ap_mac"):
            mac = normalize_mac(client.get(key))
            if mac is not None:
                link[key] = mac
        sw_port = client.get("sw_port")
        if isinstance(sw_port, int) and not isinstance(sw_port, bool):
            link["sw_port"] = sw_port
        vlan = client.get("vlan")
        if isinstance(vlan, int) and not isinstance(vlan, bool) and vlan >= 1:
            link["vlan"] = vlan
        network_name = client.get("network")
        if isinstance(network_name, str) and network_name:
            link["network_name"] = network_name
        links[client_mac] = link
    return links


async def async_fetch_site_wifi_and_links(
    coordinator: Any,
    site_id: str,
    legacy_name: str | None,
    failed_sections: set[tuple[str, str]],
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Fetch WiFi networks, client links, and legacy WiFi enrichment for one site."""

    async def legacy_read(
        fetch: Callable[[str], Awaitable[list[Any]]], description: str
    ) -> list[Any] | None:
        if not legacy_name:
            return None
        try:
            async with coordinator.network_read_semaphore:
                return await fetch(legacy_name)
        except Exception as err:
            _LOGGER.debug(
                "Config coordinator: Unable to fetch %s for site %s: %s",
                description,
                site_id,
                err,
            )
            return None

    client = coordinator.network_client
    wifi_models, active_clients, legacy_configs = await async_gather_reads(
        coordinator._fetch_optional_section(
            "wifi", site_id, partial(client.wifi.get_all, site_id)
        ),
        legacy_read(client.clients.get_active_legacy, "active clients"),
        legacy_read(client.wifi.get_legacy_configs, "legacy WiFi configs"),
    )
    wifi_dict: dict[str, Any] = {}
    for wifi_model in wifi_models or []:
        wifi = coordinator._model_to_dict(wifi_model)
        wifi_id = wifi.get("id")
        if wifi_id:
            wifi_dict[wifi_id] = wifi

    site_links = (
        coordinator._client_links(active_clients)
        if active_clients is not None
        else coordinator.data["client_links"].get(site_id, {})
    )
    if (
        wifi_models is not None
        and active_clients is not None
        and legacy_configs is not None
    ):
        try:
            coordinator._enrich_wifi(wifi_dict, legacy_configs, active_clients)
        except Exception as err:
            _LOGGER.debug(
                "Config coordinator: Unable to enrich WiFi data for site %s: %s",
                site_id,
                err,
            )
    if wifi_models is None:
        failed_sections.add(("wifi", site_id))
        return coordinator.data["wifi"].get(site_id, {}), site_links
    return wifi_dict, site_links


async def async_fetch_site_firewall(
    coordinator: Any,
    site_id: str,
    failed_sections: set[tuple[str, str]],
    *,
    outcomes: dict[tuple[str, str], str] | None = None,
) -> dict[str, Any]:
    """Fetch firewall rules for one site."""
    firewall_models = await coordinator._fetch_optional_section(
        "firewall_rules",
        site_id,
        partial(coordinator.network_client.firewall.list_rules, site_id),
        outcomes=outcomes,
    )
    if firewall_models is None:
        failed_sections.add(("firewall_rules", site_id))
        return dict(coordinator.data["firewall_rules"].get(site_id, {}))
    firewall_rules_dict: dict[str, Any] = {}
    for firewall_model in firewall_models:
        firewall_rule = coordinator._model_to_dict(firewall_model)
        firewall_rule_id = firewall_rule.get("id")
        if firewall_rule_id:
            firewall_rules_dict[firewall_rule_id] = firewall_rule
    return firewall_rules_dict


async def async_fetch_site_vouchers(
    coordinator: Any,
    site_id: str,
    failed_sections: set[tuple[str, str]],
    *,
    voucher_seq: int,
) -> dict[str, Any]:
    """Fetch the voucher inventory of one site, keyed by voucher id."""
    models = await coordinator._fetch_optional_section(
        "vouchers",
        site_id,
        partial(coordinator.network_client.vouchers.get_all_pages, site_id),
        voucher_seq=voucher_seq,
    )
    if models is None:
        failed_sections.add(("vouchers", site_id))
        return dict(coordinator.data.get("vouchers", {}).get(site_id, {}))
    inventory: dict[str, Any] = {}
    for model in models:
        record = coordinator._model_to_dict(model)
        if voucher_id := record.get("id"):
            inventory[voucher_id] = record
    return inventory


def verified_legacy_site_name(site_data: Any) -> str | None:
    """
    Return the verified classic site name (internalReference) for older APIs.

    Spec: internal unique name of the site used in older APIs; never fuzzy.
    """
    if isinstance(site_data, dict):
        val = site_data.get("internalReference")
        if isinstance(val, str) and (stripped := val.strip()):
            return stripped
    return None


def rule_display_name(
    rule_data: Any,
    rule_id: str,
    name_field: str = "name",
) -> str:
    """Return stripped display name for a rule or fall back to rule_id."""
    if isinstance(rule_data, dict):
        rule_name = rule_data.get(name_field)
        if isinstance(rule_name, str) and (stripped := rule_name.strip()):
            return stripped
    return rule_id


def is_derived_firewall_rule(rule_data: Any) -> bool:
    """
    Return True for a firewall policy that the console generates.

    A policy with "Allow Return Traffic" gets a generated ``<name> (Return)``
    policy with ``metadata.origin == "DERIVED"``. It has no settings of its
    own and follows its parent policy. Its id is name-based, and the console
    re-assigns the ids when any policy is deleted.
    """
    if not isinstance(rule_data, dict):
        return False
    metadata = rule_data.get("metadata")
    return isinstance(metadata, dict) and metadata.get("origin") == "DERIVED"


def is_predefined_firewall_rule(rule_data: dict[str, Any]) -> bool:
    """Return True when a firewall rule is system-defined or console-generated."""
    if is_derived_firewall_rule(rule_data):
        return True
    metadata = rule_data.get("metadata")
    if isinstance(metadata, dict) and metadata.get("origin") == "SYSTEM_DEFINED":
        return True
    return bool(
        rule_data.get("predefined")
        or rule_data.get("isPredefined")
        or rule_data.get("isSystem")
    )


async def async_fetch_site_rule_section(
    coordinator: Any,
    section: str,
    site_id: str,
    site_name: str | None,
    fetch: Callable[[str], Awaitable[list[Any]]],
    *,
    failed_sections: set[tuple[str, str]],
    outcomes: dict[tuple[str, str], str] | None = None,
) -> dict[str, Any]:
    """Fetch one rule section (port forwards, traffic rules, NAT, routes)."""
    if site_name is None:
        return {}
    models = await coordinator._fetch_optional_section(
        section, site_id, partial(fetch, site_name), outcomes=outcomes
    )
    if models is None:
        failed_sections.add((section, site_id))
        return dict(coordinator.data.get(section, {}).get(site_id, {}))
    rules_dict: dict[str, Any] = {}
    for model in models:
        record = coordinator._model_to_dict(model)
        rule_id = record.get("_id") or record.get("id")
        if isinstance(rule_id, str) and rule_id:
            rules_dict[rule_id] = record
    return rules_dict


async def async_fetch_site_routes(
    network_client: UniFiNetworkClient,
    model_to_dict: Callable[[Any], dict[str, Any]],
    site_id: str,
    legacy_name: str | None,
    *,
    outcomes: dict[tuple[str, str], str] | None = None,
    semaphore: asyncio.Semaphore | None = None,
) -> dict[str, Any]:
    """
    Fetch policy-based routes (traffic routes) for a site.

    ``outcomes`` records whether this fetch was authoritative. The returned
    data is unchanged by it: a failed fetch still yields ``{}``.
    """
    if not legacy_name:
        return {}
    try:
        _LOGGER.debug(
            "Config coordinator: Fetching policy-based routes for site %s (%s)",
            site_id,
            legacy_name,
        )
        async with semaphore or nullcontext():
            route_models = await network_client.routes.list_routes(legacy_name)
        routes_dict: dict[str, Any] = {}
        for route_model in route_models:
            route = model_to_dict(route_model)
            route_id = route.get("id") or route.get("_id")
            if route_id:
                routes_dict[route_id] = route
        _LOGGER.debug(
            "Config coordinator: Successfully fetched %d policy-based routes "
            "for site %s",
            len(routes_dict),
            site_id,
        )
    except UniFiAuthenticationError:
        raise
    except Exception as err:
        _LOGGER.debug(
            "Config coordinator: Policy-based routes unavailable for site %s: %s",
            site_id,
            err,
        )
        if outcomes is not None:
            outcomes[("policy_based_routes", site_id)] = SECTION_OUTCOME_FAILED
        return {}
    if outcomes is not None:
        outcomes[("policy_based_routes", site_id)] = SECTION_OUTCOME_OK
    return routes_dict


# The only VPN client fields that are stored. The classic networkconf record
# also holds the VPN's credentials (password, private keys and whole client
# configuration files), and the library's model passes unknown keys through.
_VPN_CLIENT_KEYS: Final[frozenset[str]] = frozenset(
    {
        "_id",
        "id",
        "name",
        "purpose",
        "vpn_type",
        "enabled",
        "ip_subnet",
        "openvpn_id",
        "wireguard_id",
        "remote_host",
    }
)


class SiteNetworkConfig(NamedTuple):
    """Non-secret VPN and WAN views parsed from one ``rest/networkconf`` read."""

    vpn_clients: dict[str, Any]
    site_vpns: dict[str, Any]
    wan_configs: dict[str, Any]


async def async_fetch_site_network_config(
    network_client: UniFiNetworkClient,
    model_to_dict: Callable[[Any], dict[str, Any]],
    site_id: str,
    legacy_name: str | None,
    *,
    legacy_mapping_failed: bool,
    prior_site_vpns: dict[str, Any],
    prior_wan_configs: dict[str, Any],
    semaphore: asyncio.Semaphore | None = None,
) -> SiteNetworkConfig:
    """
    Fetch VPN clients, site-to-site VPNs and WAN configs in one read.

    Only the fields in ``_VPN_CLIENT_KEYS`` are stored for VPN clients, so no
    VPN credential reaches the coordinator data. The library strips WAN
    credentials before validation. An authentication error (including HTTP 403)
    propagates to trigger reauth, matching the prior VPN reads of this same
    endpoint. Any other error keeps the prior site-to-site VPNs and WAN configs
    and returns empty VPN clients. An invalid WAN record (``bundle.wan_configs
    is None``) keeps only the prior WAN configs while publishing the VPN views,
    and an unusable VPN client record empties only the VPN clients.
    """
    if not legacy_name:
        if legacy_mapping_failed:
            return SiteNetworkConfig(
                vpn_clients={},
                site_vpns=prior_site_vpns,
                wan_configs=prior_wan_configs,
            )
        return SiteNetworkConfig(vpn_clients={}, site_vpns={}, wan_configs={})
    try:
        _LOGGER.debug(
            "Config coordinator: Fetching network config bundle for site %s (%s)",
            site_id,
            legacy_name,
        )
        async with semaphore or nullcontext():
            bundle = await network_client.networks.get_legacy_network_config_bundle(
                legacy_name
            )
    except UniFiAuthenticationError:
        raise
    except Exception as err:
        _LOGGER.debug(
            "Config coordinator: Network config bundle unavailable for site %s: %s",
            site_id,
            type(err).__name__,
        )
        return SiteNetworkConfig(
            vpn_clients={},
            site_vpns=prior_site_vpns,
            wan_configs=prior_wan_configs,
        )

    vpn_clients: dict[str, Any] = {}
    try:
        for vpn_client_model in bundle.vpn_clients:
            vpn_client = {
                key: value
                for key, value in model_to_dict(vpn_client_model).items()
                if key in _VPN_CLIENT_KEYS
            }
            vpn_client_id = vpn_client.get("id") or vpn_client.get("_id")
            if vpn_client_id:
                vpn_clients[vpn_client_id] = vpn_client
    except Exception as err:
        # All or nothing: a partial set would remove the switch of the client
        # that could not be read.
        _LOGGER.debug(
            "Config coordinator: VPN clients invalid for site %s: %s",
            site_id,
            type(err).__name__,
        )
        vpn_clients = {}

    site_vpns = {tunnel["id"]: tunnel for tunnel in bundle.site_to_site_vpns}

    if bundle.wan_configs is None:
        _LOGGER.debug(
            "Config coordinator: WAN load-balancing configs invalid for site %s: %s",
            site_id,
            type(bundle.wan_error).__name__,
        )
        wan_configs = prior_wan_configs
    else:
        wan_configs = {}
        for config in bundle.wan_configs:
            record = model_to_dict(config)
            config_id = record.get("id")
            if isinstance(config_id, str) and config_id:
                wan_configs[config_id] = record

    _LOGGER.debug(
        "Config coordinator: Successfully fetched %d VPN clients, "
        "%d site-to-site VPNs, %d WAN configs for site %s",
        len(vpn_clients),
        len(site_vpns),
        len(wan_configs),
        site_id,
    )
    return SiteNetworkConfig(
        vpn_clients=vpn_clients,
        site_vpns=site_vpns,
        wan_configs=wan_configs,
    )


# --- Internet activity reports -----------------------------------------------

# Historical site-level internet activity aggregation and fetching helpers.

# Historical Internet Activity time windows (milliseconds)
WINDOW_1H_MS = 60 * 60 * 1000
WINDOW_1D_MS = 24 * WINDOW_1H_MS
WINDOW_1W_MS = 7 * WINDOW_1D_MS
WINDOW_1M_MS = 30 * WINDOW_1D_MS


def _sum_report_window(
    buckets: Sequence[SiteReportBucket | dict[str, Any] | object],
    cutoff_ms: int,
) -> dict[str, int] | None:
    """Sum download (RX) and upload (TX) bytes for buckets at or after ``cutoff_ms``."""
    rx_values: list[int] = []
    tx_values: list[int] = []

    for item in buckets:
        if isinstance(item, SiteReportBucket):
            bucket = item
        elif isinstance(item, dict):
            try:
                bucket = SiteReportBucket.model_validate(item)
            except Exception as err:
                _LOGGER.debug("Skipping invalid site report bucket: %s", err)
                continue
        else:
            continue

        if bucket.time < cutoff_ms:
            continue
        if bucket.rx_bytes is not None:
            rx_values.append(bucket.rx_bytes)
        if bucket.tx_bytes is not None:
            tx_values.append(bucket.tx_bytes)

    if not rx_values and not tx_values:
        return None

    window_totals: dict[str, int] = {}
    if rx_values:
        window_totals["rx_bytes"] = sum(rx_values)
    if tx_values:
        window_totals["tx_bytes"] = sum(tx_values)
    return window_totals


def aggregate_internet_activity_windows(
    five_minute_buckets: Sequence[SiteReportBucket | dict[str, Any]],
    hourly_buckets: Sequence[SiteReportBucket | dict[str, Any]],
    daily_buckets: Sequence[SiteReportBucket | dict[str, Any]],
    *,
    now_ms: int,
) -> dict[str, dict[str, int]]:
    """
    Aggregate site report buckets into ``1h``, ``1d``, ``1w``, and ``1m`` totals.

    - ``1h`` uses ``5minutes`` buckets with ``time >= now_ms - 1h``.
    - ``1d`` and ``1w`` reuse ``hourly`` buckets with ``1d`` and ``7d`` cutoffs.
    - ``1m`` uses ``daily`` buckets with ``time >= now_ms - 30d``.
    Windows without usable buckets are omitted rather than publishing zero.
    """
    windows: dict[str, dict[str, int]] = {}
    for window_key, source_buckets, duration_ms in (
        ("1h", five_minute_buckets, WINDOW_1H_MS),
        ("1d", hourly_buckets, WINDOW_1D_MS),
        ("1w", hourly_buckets, WINDOW_1W_MS),
        ("1m", daily_buckets, WINDOW_1M_MS),
    ):
        totals = _sum_report_window(source_buckets, now_ms - duration_ms)
        if totals is not None:
            windows[window_key] = totals
    return windows


# Same rule as unifi-official-api stats.get_recent_series(): the ID goes into
# the filter grammar, so only these characters are accepted.
_STATS_SITE_ID_RE = re.compile(r"[0-9A-Za-z-]{1,64}")


def _valid_stats_site_id(record: Mapping[str, Any]) -> str | None:
    """Return a legacy record's validated statistics ``_id``, or None."""
    raw_id = record.get("_id")
    if not isinstance(raw_id, str):
        return None
    stripped = raw_id.strip()
    if not _STATS_SITE_ID_RE.fullmatch(stripped):
        return None
    return stripped


@dataclass(frozen=True, slots=True)
class InternetActivityFetchResult:
    """Result of fetching internet activity for a site."""

    data: dict[str, dict[str, int]] | None
    status: dict[str, Any]


class MethodMissing:
    """Sentinel indicating report method is missing on client."""


METHOD_MISSING = MethodMissing()


async def async_call_site_report(
    network_client: Any,
    site_name: str,
    interval: str,
    *,
    start_ms: int,
    end_ms: int,
) -> Any:
    """Invoke the Network client's legacy site report endpoint for one interval."""
    reports_obj = getattr(network_client, "reports", None)
    target_fn = getattr(reports_obj, "get_site_report", None)
    if not callable(target_fn):
        target_fn = getattr(network_client, "get_site_report", None)
    if not callable(target_fn):
        return METHOD_MISSING

    result = target_fn(
        site_name,
        interval,
        start_ms=start_ms,
        end_ms=end_ms,
    )
    if inspect.isawaitable(result):
        result = await result
    if isinstance(result, (list, tuple)):
        return list(result)
    return result


async def async_fetch_site_internet_activity(
    fetch_optional_section: Callable[..., Awaitable[Any]],
    call_site_report: Callable[..., Awaitable[Any]],
    site_id: str,
    site_name: str,
    now_ms: int,
) -> InternetActivityFetchResult:
    """Fetch ``5minutes``, ``hourly``, and ``daily`` site reports and aggregate."""
    counts: dict[str, dict[str, int]] = {}
    raw_buckets: dict[str, list[SiteReportBucket]] = {}
    intervals: tuple[tuple[str, int], ...] = (
        ("5minutes", now_ms - WINDOW_1H_MS),
        ("hourly", now_ms - WINDOW_1W_MS),
        ("daily", now_ms - WINDOW_1M_MS),
    )

    unsupported_count = 0
    unrecognised_shape = False

    async def fetch_interval(
        interval_name: str, start_ms: int
    ) -> tuple[Any, str | None]:
        outcomes: dict[tuple[str, str], str] = {}
        # ``fetch_optional_section`` classifies every failure except a 401,
        # which it re-raises so the coordinator can trigger reauth.
        res = await fetch_optional_section(
            "internet_activity",
            site_id,
            partial(
                call_site_report,
                site_name,
                interval_name,
                start_ms=start_ms,
                end_ms=now_ms,
            ),
            outcomes=outcomes,
        )

        return res, outcomes.get(("internet_activity", site_id))

    reports = await async_gather_reads(
        *(fetch_interval(name, start) for name, start in intervals)
    )
    for (interval_name, _), (res, outcome) in zip(intervals, reports, strict=True):
        if outcome == SECTION_OUTCOME_FAILED or res is None:
            counts[interval_name] = {"received": 0, "usable": 0, "skipped": 0}
            return InternetActivityFetchResult(
                data=None,
                status={"source": "legacy", "reason": "failed", "counts": counts},
            )

        if res is METHOD_MISSING:
            counts[interval_name] = {"received": 0, "usable": 0, "skipped": 0}
            return InternetActivityFetchResult(
                data=None,
                status={
                    "source": "legacy",
                    "reason": "method_missing",
                    "counts": counts,
                },
            )

        if outcome == SECTION_OUTCOME_UNSUPPORTED:
            unsupported_count += 1
            counts[interval_name] = {"received": 0, "usable": 0, "skipped": 0}
            raw_buckets[interval_name] = []
            continue

        if not isinstance(res, list):
            unrecognised_shape = True
            counts[interval_name] = {"received": 0, "usable": 0, "skipped": 0}
            raw_buckets[interval_name] = []
            continue

        valid_items: list[SiteReportBucket] = []
        skipped = 0
        for item in res:
            if isinstance(item, SiteReportBucket):
                valid_items.append(item)
            elif isinstance(item, dict):
                try:
                    valid_items.append(SiteReportBucket.model_validate(item))
                except Exception as err:
                    _LOGGER.debug(
                        "Skipping invalid site report bucket (%s)",
                        type(err).__name__,
                    )
                    skipped += 1
            else:
                skipped += 1

        counts[interval_name] = {
            "received": len(res),
            "usable": len(valid_items),
            "skipped": skipped,
        }
        raw_buckets[interval_name] = valid_items

    if unrecognised_shape:
        return InternetActivityFetchResult(
            data=None,
            status={
                "source": "legacy",
                "reason": "unrecognised_shape",
                "counts": counts,
            },
        )

    if unsupported_count == len(intervals):
        return InternetActivityFetchResult(
            data={},
            status={"source": "legacy", "reason": "unsupported", "counts": counts},
        )

    total_received = sum(c["received"] for c in counts.values())
    if total_received == 0:
        return InternetActivityFetchResult(
            data={},
            status={"source": "legacy", "reason": "empty_response", "counts": counts},
        )

    windows = aggregate_internet_activity_windows(
        raw_buckets.get("5minutes", []),
        raw_buckets.get("hourly", []),
        raw_buckets.get("daily", []),
        now_ms=now_ms,
    )
    if windows:
        return InternetActivityFetchResult(
            data=windows,
            status={"source": "legacy", "reason": "ok", "counts": counts},
        )

    return InternetActivityFetchResult(
        data={},
        status={"source": "legacy", "reason": "no_usable_buckets", "counts": counts},
    )


def map_legacy_stats_site_ids(
    integration_sites: Mapping[str, Any] | Iterable[Any],
    legacy_sites: Iterable[Any],
) -> dict[str, str]:
    """
    Map an integration site ID to its classic statistics ``_id``.

    Resolution order, validated against the complete inventories:

    1. A unique legacy record whose ``external_id`` equals the integration ID.
    2. With no ``external_id`` match, a unique record without an
       ``external_id`` whose ``name`` equals the integration site's
       ``internalReference``.
    3. A single-site fallback, only when the full integration inventory and
       the full legacy inventory each hold exactly one record and that
       record's ``external_id`` is absent or equal to the integration ID.

    A conflict, a duplicate target ``_id``, an invalid or missing ``_id``, or
    more than one site competing for the same record leaves the site
    unresolved: the caller then skips modern statistics for it.
    """
    if not integration_sites or not legacy_sites:
        return {}
    if isinstance(integration_sites, Mapping):
        int_items = list(integration_sites.values())
    else:
        int_items = list(integration_sites)

    all_int_sites: dict[str, str | None] = {}
    for item in int_items:
        sid = item.get("id") if isinstance(item, Mapping) else getattr(item, "id", None)
        if isinstance(sid, str) and sid.strip():
            int_ref = (
                item.get("internalReference") or item.get("internal_reference")
                if isinstance(item, Mapping)
                else getattr(item, "internalReference", None)
                or getattr(item, "internal_reference", None)
            )
            all_int_sites[sid.strip()] = str(int_ref).strip() if int_ref else None

    if not all_int_sites:
        return {}

    legacy_records = [dict(rec) for rec in legacy_sites if isinstance(rec, Mapping)]
    if not legacy_records:
        return {}

    valid_legacy_sites: list[dict[str, Any]] = [
        rec for rec in legacy_records if _valid_stats_site_id(rec) is not None
    ]
    if not valid_legacy_sites:
        return {}

    # A target ``_id`` shared by two records is ambiguous wherever it is
    # used, even when only one of those records ends up as a candidate.
    valid_targets = [
        target
        for rec in valid_legacy_sites
        if (target := _valid_stats_site_id(rec)) is not None
    ]
    duplicate_targets = {
        tid for tid, count in Counter(valid_targets).items() if count > 1
    }

    candidates: dict[str, str] = {}
    for sid, int_ref in all_int_sites.items():
        ext_matches = [rec for rec in legacy_records if rec.get("external_id") == sid]
        if len(ext_matches) == 1:
            target = _valid_stats_site_id(ext_matches[0])
            if target is not None:
                candidates[sid] = target
            continue
        if len(ext_matches) > 1:
            continue
        if int_ref:
            ref_matches = [
                rec
                for rec in legacy_records
                if not rec.get("external_id") and rec.get("name") == int_ref
            ]
            if len(ref_matches) == 1:
                target = _valid_stats_site_id(ref_matches[0])
                if target is not None:
                    candidates[sid] = target

    # Fallback only for one integration site and one legacy record, and only
    # when that record does not name a different integration site.
    if len(all_int_sites) == 1 and len(legacy_records) == 1:
        sid = next(iter(all_int_sites))
        record = legacy_records[0]
        target = _valid_stats_site_id(record)
        if target is not None and record.get("external_id") in (None, "", sid):
            candidates[sid] = target

    target_counts = Counter(candidates.values())
    return {
        sid: tid
        for sid, tid in candidates.items()
        if target_counts[tid] == 1 and tid not in duplicate_targets
    }


def _sum_modern_window(
    buckets: Sequence[StatsSeriesBucket],
    cutoff_ms: int,
    now_ms: int,
) -> dict[str, int] | None:
    """Sum download and upload bytes for modern buckets at or after cutoff_ms."""
    rx_values: list[float] = []
    tx_values: list[float] = []
    for bucket in buckets:
        if bucket.timestamp < cutoff_ms or bucket.timestamp > now_ms:
            continue
        # StatsSeriesBucket already turns missing, bool, non-numeric, negative,
        # non-finite and oversized byte values into None and keeps a real 0,
        # so None is the only value to skip here.
        if bucket.rx_bytes is not None:
            rx_values.append(bucket.rx_bytes)
        if bucket.tx_bytes is not None:
            tx_values.append(bucket.tx_bytes)

    if not rx_values and not tx_values:
        return None

    window_totals: dict[str, int] = {}
    if rx_values:
        window_totals["rx_bytes"] = round(math.fsum(rx_values))
    if tx_values:
        window_totals["tx_bytes"] = round(math.fsum(tx_values))
    return window_totals


def aggregate_modern_internet_activity_windows(
    day_series: Sequence[StatsSeriesBucket],
    week_series: Sequence[StatsSeriesBucket],
    month_series: Sequence[StatsSeriesBucket],
    *,
    now_ms: int,
) -> dict[str, dict[str, int]]:
    """Aggregate modern statistics buckets into 1h, 1d, 1w, and 1m totals."""
    windows: dict[str, dict[str, int]] = {}
    for window_key, source_buckets, duration_ms in (
        ("1h", day_series, WINDOW_1H_MS),
        ("1d", day_series, WINDOW_1D_MS),
        ("1w", week_series, WINDOW_1W_MS),
        ("1m", month_series, WINDOW_1M_MS),
    ):
        totals = _sum_modern_window(source_buckets, now_ms - duration_ms, now_ms)
        if totals is not None:
            windows[window_key] = totals
    return windows


async def async_fetch_site_modern_internet_activity(
    fetch_optional_section: Callable[..., Awaitable[Any]],
    network_client: UniFiNetworkClient,
    site_id: str,
    stats_site_id: str,
    now_ms: int,
) -> InternetActivityFetchResult:
    """Fetch DAY, WEEK, and MONTH modern series and aggregate."""
    counts: dict[str, dict[str, int]] = {}
    series_by_period: dict[str, list[StatsSeriesBucket]] = {}
    periods: tuple[Literal["DAY", "WEEK", "MONTH"], ...] = ("DAY", "WEEK", "MONTH")

    unsupported_count = 0

    stats_ep = network_client.stats

    async def fetch_period(
        period: Literal["DAY", "WEEK", "MONTH"],
    ) -> tuple[Any, str | None, bool]:
        outcomes: dict[tuple[str, str], str] = {}
        is_403 = False

        async def _call_series() -> list[StatsSeries]:
            nonlocal is_403
            try:
                return await stats_ep.get_recent_series(
                    schema="wanBySite",
                    site_id=stats_site_id,
                    period=period,
                    end_ms=now_ms,
                    values=("rxBytes", "txBytes"),
                )
            except UniFiAuthenticationError as err:
                # Tag a stats-only permission denial at the call boundary:
                # the shared classifier reports it as unsupported, but the
                # activity status must say why the section has no data.
                if getattr(err, "status_code", None) in (
                    HTTPStatus.FORBIDDEN,
                    HTTPStatus.FORBIDDEN.value,
                ):
                    is_403 = True
                raise

        # ``fetch_optional_section`` classifies every failure except a 401,
        # which it re-raises so the coordinator can trigger reauth.
        res = await fetch_optional_section(
            "internet_activity",
            site_id,
            _call_series,
            outcomes=outcomes,
        )

        return res, outcomes.get(("internet_activity", site_id)), is_403

    reports = await async_gather_reads(*(fetch_period(period) for period in periods))
    for period, (res, outcome, is_403) in zip(periods, reports, strict=True):
        if is_403:
            counts[period] = {"received": 0, "usable": 0, "skipped": 0}
            return InternetActivityFetchResult(
                data=None,
                status={
                    "source": "modern",
                    "reason": "permission_denied",
                    "counts": counts,
                },
            )

        if outcome == SECTION_OUTCOME_FAILED or res is None:
            counts[period] = {"received": 0, "usable": 0, "skipped": 0}
            return InternetActivityFetchResult(
                data=None,
                status={"source": "modern", "reason": "failed", "counts": counts},
            )

        if outcome == SECTION_OUTCOME_UNSUPPORTED:
            unsupported_count += 1
            counts[period] = {"received": 0, "usable": 0, "skipped": 0}
            series_by_period[period] = []
            continue

        matching_series = [s for s in res if s.site_id == stats_site_id]
        if len(matching_series) > 1:
            counts[period] = {"received": 0, "usable": 0, "skipped": 0}
            return InternetActivityFetchResult(
                data=None,
                status={
                    "source": "modern",
                    "reason": "unrecognised_shape",
                    "counts": counts,
                },
            )

        if not matching_series:
            counts[period] = {"received": 0, "usable": 0, "skipped": 0}
            series_by_period[period] = []
            continue

        raw_buckets = matching_series[0].series
        timestamps = [bucket.timestamp for bucket in raw_buckets]
        if len(timestamps) != len(set(timestamps)):
            counts[period] = {
                "received": len(raw_buckets),
                "usable": 0,
                "skipped": len(raw_buckets),
            }
            return InternetActivityFetchResult(
                data=None,
                status={
                    "source": "modern",
                    "reason": "unrecognised_shape",
                    "counts": counts,
                },
            )

        usable = sum(
            1
            for bucket in raw_buckets
            if bucket.rx_bytes is not None or bucket.tx_bytes is not None
        )
        counts[period] = {
            "received": len(raw_buckets),
            "usable": usable,
            "skipped": len(raw_buckets) - usable,
        }
        series_by_period[period] = list(raw_buckets)

    if unsupported_count == len(periods):
        return InternetActivityFetchResult(
            data={},
            status={"source": "modern", "reason": "unsupported", "counts": counts},
        )

    total_received = sum(c["received"] for c in counts.values())
    if total_received == 0:
        return InternetActivityFetchResult(
            data={},
            status={"source": "modern", "reason": "empty_response", "counts": counts},
        )

    windows = aggregate_modern_internet_activity_windows(
        series_by_period.get("DAY", []),
        series_by_period.get("WEEK", []),
        series_by_period.get("MONTH", []),
        now_ms=now_ms,
    )
    if windows:
        return InternetActivityFetchResult(
            data=windows,
            status={"source": "modern", "reason": "ok", "counts": counts},
        )

    return InternetActivityFetchResult(
        data={},
        status={"source": "modern", "reason": "no_usable_buckets", "counts": counts},
    )


def resolve_report_site_name(
    site_id: str,
    site_data: Any,
    legacy_name: str | None,
) -> str:
    """Resolve the classic site name used for ``/stat/report/*.site`` requests."""
    if legacy_name:
        return str(legacy_name)
    if isinstance(site_data, dict):
        internal_ref = site_data.get("internal_reference") or site_data.get(
            "internalReference"
        )
        if internal_ref:
            return str(internal_ref)
    return str(site_id)


async def async_update_site_internet_activity(
    fetch_site_internet_activity: Callable[..., Awaitable[InternetActivityFetchResult]],
    *,
    site_id: str,
    site_data: Any,
    legacy_name: str | None,
    now_ms: int,
    prior_activity: Any,
    internet_activity_by_site: dict[str, dict[str, dict[str, int]]],
    failed_sections: set[tuple[str, str]],
    internet_activity_status: dict[str, dict[str, Any]] | None = None,
    stats_site_id: str | None = None,
    source: str = "legacy",
) -> None:
    """Refresh internet activity for one site and update coordinator state dicts."""
    report_site_name = resolve_report_site_name(site_id, site_data, legacy_name)
    result = await fetch_site_internet_activity(
        site_id=site_id,
        site_name=report_site_name,
        now_ms=now_ms,
        stats_site_id=stats_site_id,
        source=source,
    )

    if internet_activity_status is not None:
        internet_activity_status[site_id] = result.status

    if result.data is None:
        failed_sections.add(("internet_activity", site_id))
        if isinstance(prior_activity, dict) and prior_activity:
            internet_activity_by_site[site_id] = prior_activity
    elif result.data:
        internet_activity_by_site[site_id] = result.data
