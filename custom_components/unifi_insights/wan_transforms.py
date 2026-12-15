# Copyright 2026 UniFi Insights contributors
"""Pure WAN, IPv6, local geolocation, and speedtest transforms (ADR-018)."""

from __future__ import annotations

import ipaddress
import math
import re
from collections.abc import Collection, Iterable, Mapping
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Final, Literal

from homeassistant.util import dt as dt_util


def _clean_text(value: Any) -> str | None:
    """Return a stripped non-empty string, or None."""
    if not isinstance(value, str):
        return None
    value = value.strip()
    return value or None


def _first_not_none(*values: Any) -> Any:
    """Return the first value that is not None."""
    for value in values:
        if value is not None:
            return value
    return None


def _bounded_text(value: object, max_length: int = 255) -> str | None:
    """Return a stripped non-empty string bounded by ``max_length``, or None."""
    text = _clean_text(value)
    return text if text is not None and len(text) <= max_length else None


def _utc_datetime(raw: object) -> datetime | None:
    """Normalize a datetime, epoch, or ISO timestamp to a UTC-aware datetime."""
    if isinstance(raw, datetime):
        dt_val = raw if raw.tzinfo is not None else raw.replace(tzinfo=dt_util.UTC)
        return dt_val if _speedtest_timestamp(dt_val.timestamp()) is not None else None
    ts = _speedtest_timestamp(raw)
    return datetime.fromtimestamp(ts, tz=dt_util.UTC) if ts is not None else None


def _matching_active_wans(device: Mapping[str, Any]) -> list[Mapping[str, Any]]:
    """Return normalized ``wans`` entries matching the gateway's Active WAN."""
    active_id = active_wan_value(device)
    wans = device.get("wans")
    if active_id is None or not isinstance(wans, list):
        return []
    return [
        wan
        for wan in wans
        if isinstance(wan, Mapping)
        and canonical_wan_id(wan.get("name") or wan.get("key")) == active_id
    ]


def _is_unspecified_address(value: str) -> bool:
    """Return True for 0.0.0.0 / ::, the placeholder a down link reports."""
    try:
        return ipaddress.ip_address(value).is_unspecified
    except ValueError:
        return False


_WAN_KEY_RE: Final = re.compile(r"wan(\d*)", re.IGNORECASE)
_RAW_KERNEL_IFACE_RE: Final = re.compile(
    r"^(?:eth|ppp|gre|wg|br|vlan|enp|ens|eno|wwan|usb|sfp|switch)\d+(?:\.\d+)?$|^lo$|^if!",
    re.IGNORECASE,
)
_GENERIC_PORT_LABEL_RE: Final = re.compile(r"^port\s+\d+$", re.IGNORECASE)
_WAN_FRIENDLY_NAME_KEYS: Final = ("comment", "description", "display_name", "name")
_EXPLICIT_ACTIVE_WAN_KEYS: Final = (
    "active_wan",
    "active_wan_interface",
    "active_uplink",
)
_EXPLICIT_UPLINK_WAN_KEYS: Final = ("wan_name", "wan", "active_wan")


@dataclass(slots=True)
class _ActiveWanCandidate:
    """Normalized candidate WAN collected from a Classic API gateway record."""

    canonical_id: str
    display_name: str
    ips: set[str] = field(default_factory=set)
    uplink_ifnames: set[str] = field(default_factory=set)
    ifnames: set[str] = field(default_factory=set)
    friendly_name: str | None = None
    physical_ports: list[int] = field(default_factory=list)
    up: bool | None = None
    status: str | None = None
    alive: bool | None = None

    @property
    def is_reachable(self) -> bool:
        """Return whether this candidate has cross-checked WAN internet reachability."""
        if self.up is False:
            return False
        if self.status is not None:
            return self.status.lower() == "online"
        return self.alive is True


def canonical_wan_id(raw: object) -> str | None:
    """Map a WAN label ('WAN', 'wan1', 'WAN3') to a canonical ID ('WAN1', 'WAN3')."""
    text = _clean_text(raw)
    if text is None:
        return None
    match = _WAN_KEY_RE.fullmatch(text)
    if match is None:
        return None
    digits = match.group(1)
    if not digits:
        return "WAN1"
    number = int(digits)
    return f"WAN{number}" if number >= 1 else None


def _positive_port_int(value: object) -> int | None:
    """Return a positive integer chassis port number, rejecting booleans."""
    if isinstance(value, bool) or not isinstance(value, int) or value < 1:
        return None
    return value


def _is_friendly_wan_label(value: str) -> bool:
    """Return True when a WAN label is a custom human-readable description."""
    return (
        _RAW_KERNEL_IFACE_RE.match(value) is None
        and _GENERIC_PORT_LABEL_RE.match(value) is None
        and canonical_wan_id(value) is None
    )


def _extract_friendly_wan_name(block: Mapping[str, Any]) -> str | None:
    """Extract a friendly WAN description from a WAN block, skipping raw names."""
    for key in _WAN_FRIENDLY_NAME_KEYS:
        text = _clean_text(block.get(key))
        if text is not None and _is_friendly_wan_label(text):
            return text
    return None


def _extract_physical_ports(block: Mapping[str, Any]) -> list[int]:
    """Extract ordered, deduplicated chassis port numbers from a WAN block."""
    ports: list[int] = []
    raw_ports = block.get("physical_ports")
    if isinstance(raw_ports, (list, tuple)):
        for item in raw_ports:
            port_num = (
                _positive_port_int(
                    _first_not_none(item.get("port_idx"), item.get("idx"))
                )
                if isinstance(item, Mapping)
                else _positive_port_int(item)
            )
            if port_num is not None and port_num not in ports:
                ports.append(port_num)
    elif (single := _positive_port_int(raw_ports)) is not None:
        ports.append(single)

    if not ports:
        direct = _positive_port_int(
            _first_not_none(block.get("port_idx"), block.get("idx"))
        )
        if direct is not None:
            ports.append(direct)
    return ports


def _add_candidate_details(
    candidate: _ActiveWanCandidate, block: Mapping[str, Any]
) -> None:
    """Record usable IP, interface, friendly name, and chassis port metadata."""
    ip = _clean_text(block.get("ip"))
    if ip is not None and not _is_unspecified_address(ip):
        candidate.ips.add(ip)
    uplink_ifname = _clean_text(block.get("uplink_ifname"))
    if uplink_ifname is not None:
        candidate.uplink_ifnames.add(uplink_ifname.lower())
    for key in ("ifname", "name"):
        iface = _clean_text(block.get(key))
        if iface is not None:
            candidate.ifnames.add(iface.lower())
    if candidate.friendly_name is None:
        candidate.friendly_name = _extract_friendly_wan_name(block)
    if not candidate.physical_ports:
        candidate.physical_ports.extend(_extract_physical_ports(block))


def _collect_wan_candidates(
    legacy_device: Mapping[str, Any],
) -> dict[str, _ActiveWanCandidate]:
    """Collect canonical WAN candidates from Classic API status and wanN blocks."""
    candidates: dict[str, _ActiveWanCandidate] = {}

    def _get_or_create(canonical_id: str, display_name: str) -> _ActiveWanCandidate:
        existing = candidates.get(canonical_id)
        if existing is None:
            existing = _ActiveWanCandidate(
                canonical_id=canonical_id,
                display_name=display_name,
            )
            candidates[canonical_id] = existing
        return existing

    statuses = legacy_device.get("last_wan_status")
    interfaces = legacy_device.get("last_wan_interfaces")
    statuses_map = statuses if isinstance(statuses, Mapping) else {}
    interfaces_map = interfaces if isinstance(interfaces, Mapping) else {}

    for raw_name in dict.fromkeys((*statuses_map, *interfaces_map)):
        if not isinstance(raw_name, str):
            continue
        canonical_id = canonical_wan_id(raw_name)
        if canonical_id is None:
            continue
        candidate = _get_or_create(canonical_id, raw_name.strip())
        raw_status = statuses_map.get(raw_name)
        if isinstance(raw_status, str):
            candidate.status = raw_status
        iface_block = interfaces_map.get(raw_name)
        if isinstance(iface_block, Mapping):
            _add_candidate_details(candidate, iface_block)
            raw_alive = iface_block.get("alive")
            if isinstance(raw_alive, bool):
                candidate.alive = raw_alive

    for canonical_id, value in _legacy_wan_blocks(legacy_device).items():
        candidate = _get_or_create(canonical_id, canonical_id)
        _add_candidate_details(candidate, value)
        raw_up = value.get("up")
        if isinstance(raw_up, bool):
            candidate.up = raw_up

    return candidates


def _unique_candidate(
    matches: list[_ActiveWanCandidate],
) -> _ActiveWanCandidate | None:
    """Return the sole matching candidate, or None when empty or ambiguous."""
    return matches[0] if len(matches) == 1 else None


def _match_explicit_active_wan(
    legacy_device: Mapping[str, Any],
    candidates: Mapping[str, _ActiveWanCandidate],
) -> tuple[bool, _ActiveWanCandidate | None]:
    """Resolve an explicit active WAN / interface field when present."""
    raw_values: list[str] = [
        val
        for key in _EXPLICIT_ACTIVE_WAN_KEYS
        if (val := _clean_text(legacy_device.get(key))) is not None
    ]
    uplink = legacy_device.get("uplink")
    if isinstance(uplink, Mapping):
        raw_values.extend(
            val
            for key in _EXPLICIT_UPLINK_WAN_KEYS
            if (val := _clean_text(uplink.get(key))) is not None
        )

    for raw_value in raw_values:
        canonical_id = canonical_wan_id(raw_value)
        if canonical_id is not None and canonical_id in candidates:
            return True, candidates[canonical_id]
        lowered = raw_value.lower()
        for matched in (
            [cand for cand in candidates.values() if lowered in cand.uplink_ifnames],
            [cand for cand in candidates.values() if lowered in cand.ifnames],
            [
                cand
                for cand in candidates.values()
                if cand.display_name.lower() == lowered
                or (
                    cand.friendly_name is not None
                    and cand.friendly_name.lower() == lowered
                )
            ],
        ):
            if matched:
                return True, _unique_candidate(matched)
    return False, None


def _match_port_table_entries(
    legacy_device: Mapping[str, Any], candidate: _ActiveWanCandidate
) -> list[tuple[int, str | None]]:
    """Match controller ``port_table`` entries by the candidate's WAN interface name."""
    port_table = legacy_device.get("port_table")
    if not isinstance(port_table, list):
        return []
    for iface_set in (candidate.ifnames, candidate.uplink_ifnames):
        if not iface_set:
            continue
        matched: list[tuple[int, str | None]] = []
        seen: set[int] = set()
        for entry in port_table:
            if not isinstance(entry, Mapping):
                continue
            iface = _clean_text(entry.get("ifname"))
            if iface is None or iface.lower() not in iface_set:
                continue
            port_idx = _positive_port_int(
                _first_not_none(entry.get("port_idx"), entry.get("idx"))
            )
            if port_idx is None or port_idx in seen:
                continue
            seen.add(port_idx)
            port_name = _clean_text(entry.get("name"))
            friendly = (
                port_name
                if port_name is not None and _is_friendly_wan_label(port_name)
                else None
            )
            matched.append((port_idx, friendly))
        if matched:
            return matched
    return []


def _format_chassis_port(ports: list[int]) -> str | None:
    """Format one or more 1-based chassis port numbers as ``Port N`` / ``Ports ...``."""
    if not ports:
        return None
    if len(ports) == 1:
        return f"Port {ports[0]}"
    return f"Ports {', '.join(str(port) for port in ports)}"


def _resolve_active_wan_display_name(
    legacy_device: Mapping[str, Any], candidate: _ActiveWanCandidate
) -> str:
    """Format friendly Active WAN display name qualified by controller chassis port."""
    port_table_matches = _match_port_table_entries(legacy_device, candidate)
    ports = list(candidate.physical_ports)
    if not ports and port_table_matches:
        ports = [port_idx for port_idx, _ in port_table_matches]

    base_name = candidate.friendly_name
    if base_name is None:
        for _, port_friendly in port_table_matches:
            if port_friendly is not None:
                base_name = port_friendly
                break
    if base_name is None:
        base_name = candidate.display_name

    chassis_label = _format_chassis_port(ports)
    if chassis_label is not None and chassis_label.lower() not in base_name.lower():
        return f"{base_name} ({chassis_label})"
    return base_name


def _active_wan_result(
    legacy_device: Mapping[str, Any],
    candidate: _ActiveWanCandidate,
    match_source: str,
) -> dict[str, str]:
    """Build the normalized active_wan payload attached to a gateway record."""
    return {
        "id": candidate.canonical_id,
        "display_name": _resolve_active_wan_display_name(legacy_device, candidate),
        "match_source": match_source,
    }


def normalize_legacy_active_wan(
    legacy_device: Mapping[str, Any],
) -> dict[str, str] | None:
    """
    Resolve the active local WAN from a Classic API gateway record.

    Precedence: explicit WAN/interface -> unique ``uplink.ip`` -> unique
    ``uplink.name``/``ifname`` -> sole WAN ``up`` -> sole reachable WAN.
    Returns ``None`` on ties or when no WAN is up or reachable.
    """
    candidates = _collect_wan_candidates(legacy_device)
    if not candidates:
        return None

    explicit_matched, explicit = _match_explicit_active_wan(legacy_device, candidates)
    if explicit_matched:
        return (
            _active_wan_result(legacy_device, explicit, "explicit")
            if explicit is not None
            else None
        )

    uplink = legacy_device.get("uplink")
    if isinstance(uplink, Mapping):
        uplink_ip = _clean_text(uplink.get("ip"))
        if uplink_ip is not None and not _is_unspecified_address(uplink_ip):
            ip_matches = [cand for cand in candidates.values() if uplink_ip in cand.ips]
            if ip_matches:
                winner = _unique_candidate(ip_matches)
                return (
                    _active_wan_result(legacy_device, winner, "uplink_ip")
                    if winner is not None
                    else None
                )

        uplink_ifaces = {
            val.lower()
            for key in ("name", "ifname")
            if (val := _clean_text(uplink.get(key))) is not None
        }
        if uplink_ifaces:
            for iface_matches in (
                [
                    cand
                    for cand in candidates.values()
                    if uplink_ifaces & cand.uplink_ifnames
                ],
                [cand for cand in candidates.values() if uplink_ifaces & cand.ifnames],
            ):
                if iface_matches:
                    winner = _unique_candidate(iface_matches)
                    return (
                        _active_wan_result(legacy_device, winner, "uplink_interface")
                        if winner is not None
                        else None
                    )

    up_matches = [cand for cand in candidates.values() if cand.up is True]
    if len(up_matches) == 1:
        return _active_wan_result(legacy_device, up_matches[0], "only_wan_up")

    alive_matches = [cand for cand in candidates.values() if cand.is_reachable]
    if len(alive_matches) == 1:
        return _active_wan_result(legacy_device, alive_matches[0], "only_wan_alive")

    return None


def active_wan_value(device: Mapping[str, Any]) -> str | None:
    """Return the canonical active WAN identifier for a gateway device."""
    active_wan = device.get("active_wan")
    if not isinstance(active_wan, Mapping):
        return None
    return _clean_text(active_wan.get("id"))


def active_wan_name_value(device: Mapping[str, Any]) -> str | None:
    """Return the friendly Active WAN display name for a gateway device."""
    active_wan = device.get("active_wan")
    if not isinstance(active_wan, Mapping):
        return None
    return _clean_text(active_wan.get("display_name"))


def active_wan_attributes(device: Mapping[str, Any]) -> dict[str, Any] | None:
    """Return display_name and match_source attributes for the Active WAN sensor."""
    active_wan = device.get("active_wan")
    if not isinstance(active_wan, Mapping):
        return None
    attrs = {
        key: val
        for key in ("display_name", "match_source")
        if (val := _clean_text(active_wan.get(key))) is not None
    }
    return attrs or None


def _legacy_wan_blocks(
    legacy_device: Mapping[str, Any],
) -> dict[str, Mapping[str, Any]]:
    """Index Classic API ``wan1..wanN`` blocks by canonical WAN ID."""
    blocks: dict[str, Mapping[str, Any]] = {}
    for key, value in legacy_device.items():
        if not isinstance(value, Mapping):
            continue
        canonical_id = canonical_wan_id(key)
        if canonical_id is None:
            continue
        # Prefer explicit numbered keys (e.g. wan1) over bare "wan".
        if canonical_id not in blocks or any(ch.isdigit() for ch in key):
            blocks[canonical_id] = value
    return blocks


_MAX_IP_TEXT_LEN: Final = 128
_MAX_IPV6_CANDIDATES: Final = 64
_IPV6_SCALAR_KEYS: Final = (
    "ip6",
    "ip6_address",
    "ipv6_address",
    "ip6Address",
    "ipv6Address",
)
_IPV6_COLLECTION_KEYS: Final = (
    "ipv6",
    "ip6_addresses",
    "ipv6_addresses",
    "ip6Addresses",
    "ipv6Addresses",
)
_IPV6_ENTRY_KEYS: Final = ("address", "ip6", "ip")


def _valid_ipv4(value: object) -> str | None:
    """Return a cleaned non-unspecified IPv4 string, or None."""
    text = _clean_text(value)
    if text is None or len(text) > _MAX_IP_TEXT_LEN:
        return None
    try:
        address = ipaddress.ip_address(text)
    except ValueError:
        return None
    if not isinstance(address, ipaddress.IPv4Address) or address.is_unspecified:
        return None
    return text


def _routable_ipv6(value: object) -> str | None:
    """Return canonical routable IPv6 (stripping CIDR), or None for non-routable."""
    text = _clean_text(value)
    if text is None or len(text) > _MAX_IP_TEXT_LEN:
        return None
    try:
        address = (
            ipaddress.ip_interface(text).ip
            if "/" in text
            else ipaddress.ip_address(text)
        )
    except ValueError:
        return None
    if (
        not isinstance(address, ipaddress.IPv6Address)
        or address.is_link_local
        or address.is_unspecified
        or address.is_loopback
        or address.is_multicast
        or address.ipv4_mapped is not None
        or address.scope_id is not None
    ):
        return None
    return str(address)


def _extract_ipv6_from_mapping(entry: Mapping[str, Any]) -> str | None:
    """Return the first routable IPv6 address from a structured address dict."""
    for key in _IPV6_ENTRY_KEYS:
        if (addr := _routable_ipv6(entry.get(key))) is not None:
            return addr
    return None


def extract_routable_ipv6(block: Mapping[str, Any]) -> str | None:
    """Extract the first routable IPv6 address across UniFi scalar/collection keys."""
    for key in _IPV6_SCALAR_KEYS:
        if (addr := _routable_ipv6(block.get(key))) is not None:
            return addr
    for key in _IPV6_COLLECTION_KEYS:
        raw = block.get(key)
        if isinstance(raw, str):
            if (addr := _routable_ipv6(raw)) is not None:
                return addr
        elif isinstance(raw, Mapping):
            if (addr := _extract_ipv6_from_mapping(raw)) is not None:
                return addr
        elif isinstance(raw, (list, tuple)):
            for item in raw[:_MAX_IPV6_CANDIDATES]:
                if isinstance(item, str):
                    if (addr := _routable_ipv6(item)) is not None:
                        return addr
                elif (
                    isinstance(item, Mapping)
                    and (addr := _extract_ipv6_from_mapping(item)) is not None
                ):
                    return addr
    return None


def _iter_last_wan_interfaces(
    legacy_device: Mapping[str, Any],
) -> list[tuple[str, Mapping[str, Any]]]:
    """Return ``(canonical_wan_id, block)`` pairs from ``last_wan_interfaces``."""
    interfaces = legacy_device.get("last_wan_interfaces")
    if not isinstance(interfaces, Mapping):
        return []
    return [
        (canonical_id, iface_block)
        for raw_name, iface_block in interfaces.items()
        if isinstance(raw_name, str)
        and isinstance(iface_block, Mapping)
        and (canonical_id := canonical_wan_id(raw_name)) is not None
    ]


def normalize_legacy_wan_ip(
    legacy_device: Mapping[str, Any],
    *,
    active_wan: Mapping[str, Any] | None = None,
) -> str | None:
    """Extract active WAN IPv4 from ``uplink.ip`` or active WAN blocks."""
    uplink = legacy_device.get("uplink")
    if (
        isinstance(uplink, Mapping)
        and (uplink_ip := _valid_ipv4(uplink.get("ip"))) is not None
    ):
        return uplink_ip

    active_id = (
        _clean_text(active_wan.get("id")) if isinstance(active_wan, Mapping) else None
    )
    if active_id is None:
        return None

    for canonical_id, iface_block in _iter_last_wan_interfaces(legacy_device):
        if (
            canonical_id == active_id
            and (iface_ip := _valid_ipv4(iface_block.get("ip"))) is not None
        ):
            return iface_ip

    wan_block = _legacy_wan_blocks(legacy_device).get(active_id)
    return _valid_ipv4(wan_block.get("ip")) if wan_block is not None else None


def wan_ip_value(device: Mapping[str, Any]) -> str | None:
    """Return active WAN IPv4 (``wan_ip`` -> ``uplink.ip`` -> active WAN -> gateway)."""
    if (merged := _valid_ipv4(device.get("wan_ip"))) is not None:
        return merged
    uplink = device.get("uplink")
    if (
        isinstance(uplink, Mapping)
        and (uplink_ip := _valid_ipv4(uplink.get("ip"))) is not None
    ):
        return uplink_ip
    for wan in _matching_active_wans(device):
        if (wan_ip := _valid_ipv4(wan.get("ip"))) is not None:
            return wan_ip
    for key in ("ipAddress", "ip_address", "ip"):
        if key in device and device[key] is not None:
            return _clean_text(device[key])
    return None


def _wan_ipv6_for_canonical_id(
    legacy_device: Mapping[str, Any],
    canonical_id: str,
    wan_blocks: Mapping[str, Mapping[str, Any]],
) -> str | None:
    """Extract routable IPv6 for one canonical WAN ID from interfaces or wanN."""
    for entry_id, iface_block in _iter_last_wan_interfaces(legacy_device):
        if (
            entry_id == canonical_id
            and (iface_ip6 := extract_routable_ipv6(iface_block)) is not None
        ):
            return iface_ip6
    wan_block = wan_blocks.get(canonical_id)
    return extract_routable_ipv6(wan_block) if wan_block is not None else None


def _unique_wan_id_for_ipv4(
    legacy_device: Mapping[str, Any],
    ipv4: str,
    wan_blocks: Mapping[str, Mapping[str, Any]],
) -> str | None:
    """Return the sole canonical WAN ID matching an uplink IPv4, or None."""
    matched = {
        canonical_id
        for canonical_id, block in (
            *_iter_last_wan_interfaces(legacy_device),
            *wan_blocks.items(),
        )
        if _valid_ipv4(block.get("ip")) == ipv4
    }
    return next(iter(matched)) if len(matched) == 1 else None


def normalize_legacy_wan_ipv6(
    legacy_device: Mapping[str, Any],
    *,
    active_wan: Mapping[str, Any] | None = None,
) -> str | None:
    """Extract active WAN routable IPv6 (``uplink`` -> matching WAN -> gateway root)."""
    uplink = legacy_device.get("uplink")
    if (
        isinstance(uplink, Mapping)
        and (uplink_ip6 := extract_routable_ipv6(uplink)) is not None
    ):
        return uplink_ip6

    wan_blocks = _legacy_wan_blocks(legacy_device)
    target_wan_id = (
        _clean_text(active_wan.get("id")) if isinstance(active_wan, Mapping) else None
    )
    if target_wan_id is None and isinstance(uplink, Mapping):
        uplink_ipv4 = _valid_ipv4(uplink.get("ip"))
        if uplink_ipv4 is not None:
            target_wan_id = _unique_wan_id_for_ipv4(
                legacy_device, uplink_ipv4, wan_blocks
            )

    if target_wan_id is not None:
        wan_ip6 = _wan_ipv6_for_canonical_id(legacy_device, target_wan_id, wan_blocks)
        if wan_ip6 is not None:
            return wan_ip6

    return extract_routable_ipv6(legacy_device)


def wan_ipv6_value(device: Mapping[str, Any]) -> str | None:
    """Return active WAN IPv6 (``wan_ipv6`` -> ``uplink`` -> active WAN -> root)."""
    if (merged := _routable_ipv6(device.get("wan_ipv6"))) is not None:
        return merged
    uplink = device.get("uplink")
    if (
        isinstance(uplink, Mapping)
        and (uplink_ip6 := extract_routable_ipv6(uplink)) is not None
    ):
        return uplink_ip6
    for wan in _matching_active_wans(device):
        if (wan_ip6 := extract_routable_ipv6(wan)) is not None:
            return wan_ip6
    return extract_routable_ipv6(device)


def valid_wan_entries(device: Mapping[str, Any]) -> list[Mapping[str, Any]]:
    """Return normalized WAN entries with a non-empty string key."""
    wans = device.get("wans")
    if not isinstance(wans, list):
        return []
    return [
        wan
        for wan in wans
        if isinstance(wan, Mapping) and _clean_text(wan.get("key")) is not None
    ]


def wan_entry_reachable(wan: Mapping[str, Any]) -> bool:
    """Return whether one normalized WAN dict has working internet reachability."""
    if wan.get("up") is False:
        return False
    connected = wan.get("connected")
    if isinstance(connected, bool):
        return connected
    status = wan.get("status")
    if isinstance(status, str):
        return status.lower() == "online"
    return wan.get("alive") is True


def wan_internet_reachable(device: Mapping[str, Any]) -> bool | None:
    """Return whether any merged WAN is reachable, or None when no WANs exist."""
    wans = device.get("wans")
    if not isinstance(wans, list):
        return None
    valid_wans = [wan for wan in wans if isinstance(wan, Mapping)]
    if not valid_wans:
        return None
    return any(wan_entry_reachable(wan) for wan in valid_wans)


def wan_entry_ipv4_value(wan: Mapping[str, Any]) -> str | None:
    """Return a validated non-unspecified IPv4 address for one WAN entry."""
    return _valid_ipv4(wan.get("ip"))


def wan_entry_ipv6_value(wan: Mapping[str, Any]) -> str | None:
    """Return a validated routable IPv6 address for one WAN entry."""
    return extract_routable_ipv6(wan)


def normalize_legacy_wans(legacy_device: dict[str, Any]) -> list[dict[str, Any]]:
    """
    Return per-WAN connection state from a legacy gateway record.

    Combines ``last_wan_status``, ``last_wan_interfaces``, and ``wan1..wanN``
    (where ``up=False`` overrides cached reachability to disconnected).
    """
    statuses = legacy_device.get("last_wan_status")
    interfaces = legacy_device.get("last_wan_interfaces")
    statuses = statuses if isinstance(statuses, dict) else {}
    interfaces = interfaces if isinstance(interfaces, dict) else {}
    wan_blocks = _legacy_wan_blocks(legacy_device)

    wans: list[dict[str, Any]] = []
    for name in dict.fromkeys((*statuses, *interfaces)):
        if not isinstance(name, str) or not name:
            continue
        status = statuses.get(name)
        status = status if isinstance(status, str) else None
        interface = interfaces.get(name)
        interface = interface if isinstance(interface, dict) else {}
        alive = interface.get("alive")
        alive = alive if isinstance(alive, bool) else None
        canonical_id = canonical_wan_id(name)
        wan_block = wan_blocks.get(canonical_id) if canonical_id is not None else None
        ip = _valid_ipv4(interface.get("ip"))
        if ip is None and wan_block is not None:
            ip = _valid_ipv4(wan_block.get("ip"))
        ip6 = extract_routable_ipv6(interface)
        if ip6 is None and wan_block is not None:
            ip6 = extract_routable_ipv6(wan_block)
        raw_up = wan_block.get("up") if wan_block is not None else None
        up = raw_up if isinstance(raw_up, bool) else None
        # The controller's status is authoritative; "alive" (its
        # reachability probe) only decides when no status is given.
        reachable = status.lower() == "online" if status is not None else alive is True
        entry: dict[str, Any] = {
            "key": name.lower(),
            "name": name,
            "status": status,
            "alive": alive,
            "up": up,
            "ip": ip,
            "connected": False if up is False else reachable,
        }
        if ip6 is not None:
            entry["ip6"] = ip6
        wans.append(entry)
    return wans


_WAN_GEO_INFO_BLOCKS: Final[tuple[str, ...]] = (
    "geo_info",
    "active_geo_info",
    "last_geo_info",
)
_WAN_GEO_FIELD_ALIASES: Final[tuple[tuple[str, tuple[str, ...]], ...]] = (
    ("isp_name", ("isp_name", "isp")),
    ("isp_organization", ("isp_organization", "isp_org", "organization")),
    ("asn", ("asn", "isp_asn")),
    ("city", ("city",)),
    ("country_name", ("country_name", "country")),
)
_WAN_GEO_TEXT_MAX_LENGTH: Final = 255
_WAN_GEO_MAX_ASN: Final = 4_294_967_295


def _clean_geo_text(value: object) -> str | None:
    """Return a bounded non-empty geolocation string (<= 255 chars), or None."""
    return _bounded_text(value, _WAN_GEO_TEXT_MAX_LENGTH)


def _clean_geo_asn(value: object) -> str | None:
    """Normalize a controller ASN (positive 32-bit int or bounded string), or None."""
    if isinstance(value, bool):
        return None
    if isinstance(value, int):
        return str(value) if 0 < value <= _WAN_GEO_MAX_ASN else None
    text = _clean_geo_text(value)
    if text is None or text == "0":
        return None
    return text


def wan_display_label(wan: Mapping[str, Any]) -> str:
    """Return a canonical per-WAN label (e.g. ``WAN1``, ``WAN2``) for UI display."""
    raw_name = _clean_text(wan.get("name"))
    raw_key = _clean_text(wan.get("key"))
    canonical = canonical_wan_id(raw_name or raw_key)
    if canonical is not None:
        return canonical
    if raw_name is not None:
        return raw_name
    return (raw_key or "WAN").upper()


def normalize_legacy_wan_geo(
    legacy_device: Mapping[str, Any],
) -> dict[str, dict[str, str]]:
    """Extract allowlisted per-WAN ISP geolocation across ``geo_info`` blocks."""
    merged: dict[str, dict[str, str]] = {}
    for block_name in _WAN_GEO_INFO_BLOCKS:
        block = legacy_device.get(block_name)
        if not isinstance(block, Mapping):
            continue
        for raw_wan_key, raw_entry in block.items():
            canonical_id = canonical_wan_id(raw_wan_key)
            if canonical_id is None or not isinstance(raw_entry, Mapping):
                continue
            target = merged.setdefault(canonical_id, {})
            for field_name, aliases in _WAN_GEO_FIELD_ALIASES:
                if field_name in target:
                    continue
                cleaner = _clean_geo_asn if field_name == "asn" else _clean_geo_text
                for alias in aliases:
                    cleaned = cleaner(raw_entry.get(alias))
                    if cleaned is not None:
                        target[field_name] = cleaned
                        break
    return {wan_id: fields for wan_id, fields in merged.items() if fields}


def _active_wan_geo_entry(device: Mapping[str, Any]) -> Mapping[str, Any] | None:
    """Return the geolocation record for the gateway's Active WAN, or None."""
    wan_geo = device.get("wan_geo")
    if not isinstance(wan_geo, Mapping) or not wan_geo:
        return None
    active_id = active_wan_value(device)
    if active_id is not None:
        entry = wan_geo.get(active_id)
        return entry if isinstance(entry, Mapping) else None

    valid_wans = valid_wan_entries(device)
    if len(valid_wans) > 1:
        return None
    if len(valid_wans) == 1:
        sole_id = canonical_wan_id(
            valid_wans[0].get("name") or valid_wans[0].get("key")
        )
        entry = wan_geo.get(sole_id) if sole_id is not None else None
        return entry if isinstance(entry, Mapping) else None
    if len(wan_geo) == 1:
        sole_entry = next(iter(wan_geo.values()))
        return sole_entry if isinstance(sole_entry, Mapping) else None
    return None


def wan_geo_entry_field(entry: Mapping[str, Any] | None, field_name: str) -> str | None:
    """Read one normalized geolocation field from a WAN geolocation record."""
    if entry is None:
        return None
    cleaner = _clean_geo_asn if field_name == "asn" else _clean_geo_text
    return cleaner(entry.get(field_name))


def wan_isp_value(device: Mapping[str, Any]) -> str | None:
    """Return the local ISP name for the gateway's Active WAN."""
    return wan_geo_entry_field(_active_wan_geo_entry(device), "isp_name")


def wan_isp_organization_value(device: Mapping[str, Any]) -> str | None:
    """Return the local ISP organization for the gateway's Active WAN."""
    return wan_geo_entry_field(_active_wan_geo_entry(device), "isp_organization")


def wan_asn_value(device: Mapping[str, Any]) -> str | None:
    """Return the local ASN for the gateway's Active WAN."""
    return wan_geo_entry_field(_active_wan_geo_entry(device), "asn")


def wan_city_value(device: Mapping[str, Any]) -> str | None:
    """Return the local geolocation city for the gateway's Active WAN."""
    return wan_geo_entry_field(_active_wan_geo_entry(device), "city")


def wan_country_value(device: Mapping[str, Any]) -> str | None:
    """Return the local geolocation country for the gateway's Active WAN."""
    return wan_geo_entry_field(_active_wan_geo_entry(device), "country_name")


def wan_geo_field_for_wan(
    device: Mapping[str, Any], wan_key: str, field_name: str
) -> str | None:
    """Return one local geolocation field strictly for the named WAN, or None."""
    wan_geo = device.get("wan_geo")
    canonical_id = canonical_wan_id(wan_key) if isinstance(wan_geo, Mapping) else None
    entry = (
        wan_geo.get(canonical_id)
        if canonical_id is not None and isinstance(wan_geo, Mapping)
        else None
    )
    return (
        wan_geo_entry_field(entry, field_name) if isinstance(entry, Mapping) else None
    )


# --- Gateway speedtest (Classic API) -----------------------------------------

_SPEEDTEST_MAX_TEXT_LENGTH: Final = 255
_SPEEDTEST_MAX_EPOCH: Final = 253_402_300_799.0  # 9999-12-31T23:59:59+00:00
_SPEEDTEST_MS_THRESHOLD: Final = 1_000_000_000_000.0
_SPEEDTEST_SERVER_FIELDS: Final = ("provider", "provider_url", "city", "country")
_SPEEDTEST_MAX_V2_RECORDS: Final = 512
_SPEEDTEST_THROUGHPUT_KEYS: Final = (
    "download_mbps",
    "upload_mbps",
    "ping_ms",
    "last_run",
)
_SPEEDTEST_RESTORE_UNAVAILABLE_STATES: Final[frozenset[str]] = frozenset(
    {"unknown", "unavailable"}
)

SPEEDTEST_ATTRIBUTION_VERSION: Final = 2
SPEEDTEST_THROUGHPUT_ATTRIBUTIONS: Final[frozenset[str]] = frozenset(
    {
        "v2_history",
        "v2_interface",
        "source_interface",
        "single_wan",
        "active_wan_fallback",
    }
)
SPEEDTEST_SERVER_ATTRIBUTIONS: Final[frozenset[str]] = frozenset(
    {
        "v2_history",
        "v2_interface",
        "source_interface",
        "single_wan",
    }
)
_SPEEDTEST_ATTRIBUTION_RANK: Final[dict[str, int]] = {
    "v2_history": 5,
    "v2_interface": 4,
    "source_interface": 3,
    "single_wan": 2,
    "active_wan_fallback": 1,
}


def _speedtest_number(value: object) -> float | None:
    """Return a non-negative finite float for a speedtest metric, or None."""
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        parsed = float(value)
    elif isinstance(value, str):
        text = value.strip()
        if not text:
            return None
        try:
            parsed = float(text)
        except ValueError:
            return None
    else:
        return None
    if not math.isfinite(parsed) or parsed < 0:
        return None
    return parsed


def _speedtest_timestamp(value: object) -> float | None:
    """Return a validated positive UTC epoch timestamp in seconds, or None."""
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        ts = float(value)
    elif isinstance(value, str):
        text = value.strip()
        if not text:
            return None
        try:
            ts = float(text)
        except ValueError:
            parsed_dt = dt_util.parse_datetime(text)
            if parsed_dt is None:
                return None
            if parsed_dt.tzinfo is None:
                parsed_dt = parsed_dt.replace(tzinfo=dt_util.UTC)
            ts = parsed_dt.timestamp()
    else:
        return None
    if not math.isfinite(ts) or ts <= 0:
        return None
    if ts >= _SPEEDTEST_MS_THRESHOLD:
        ts /= 1000.0
    if ts > _SPEEDTEST_MAX_EPOCH:
        return None
    return ts


def _speedtest_text(value: object) -> str | None:
    """Return a stripped, bounded string (<= 255 chars), or None."""
    return _bounded_text(value, _SPEEDTEST_MAX_TEXT_LENGTH)


def _parse_speedtest_server(raw_status: Mapping[str, Any]) -> dict[str, str]:
    """Read test-server metadata strictly from the ``server`` sub-object."""
    raw_server = raw_status.get("server")
    if not isinstance(raw_server, Mapping):
        return {}
    server: dict[str, str] = {}
    for field_name in _SPEEDTEST_SERVER_FIELDS:
        cleaned = _speedtest_text(raw_server.get(field_name))
        if cleaned is not None:
            server[field_name] = cleaned
    return server


def _build_speedtest_record(
    *,
    source: Literal["speedtest_status", "uplink", "v2_history"],
    download_mbps: float | None,
    upload_mbps: float | None,
    ping_ms: float | None,
    last_run: float | None,
    source_interface: str | None = None,
    server: dict[str, str] | None = None,
) -> dict[str, Any] | None:
    """Assemble one atomic gateway speedtest record, dropping unrun zero stubs."""
    has_positive_metric = any(
        val is not None and val > 0 for val in (download_mbps, upload_mbps, ping_ms)
    )
    if last_run is None and (
        not has_positive_metric or (download_mbps == 0.0 and upload_mbps == 0.0)
    ):
        download_mbps = None
        upload_mbps = None
        ping_ms = None

    record: dict[str, Any] = {"source": source}
    if download_mbps is not None:
        record["download_mbps"] = download_mbps
    if upload_mbps is not None:
        record["upload_mbps"] = upload_mbps
    if ping_ms is not None:
        record["ping_ms"] = ping_ms
    if last_run is not None:
        record["last_run"] = last_run
    if source_interface is not None:
        record["source_interface"] = source_interface
    if server:
        record["server"] = server

    return record if len(record) > 1 else None


def normalize_legacy_speedtest(
    legacy_device: Mapping[str, Any],
) -> dict[str, Any] | None:
    """Parse passive speedtest atomically (``speedtest-status`` or ``uplink``)."""
    raw_status = legacy_device.get("speedtest-status")
    if isinstance(raw_status, Mapping) and raw_status:
        return _build_speedtest_record(
            source="speedtest_status",
            download_mbps=_speedtest_number(raw_status.get("xput_download")),
            upload_mbps=_speedtest_number(raw_status.get("xput_upload")),
            ping_ms=_speedtest_number(raw_status.get("latency")),
            last_run=_speedtest_timestamp(raw_status.get("rundate")),
            source_interface=_speedtest_text(raw_status.get("source_interface")),
            server=_parse_speedtest_server(raw_status),
        )

    raw_uplink = legacy_device.get("uplink")
    if isinstance(raw_uplink, Mapping):
        return _build_speedtest_record(
            source="uplink",
            download_mbps=_speedtest_number(raw_uplink.get("xput_down")),
            upload_mbps=_speedtest_number(raw_uplink.get("xput_up")),
            ping_ms=_speedtest_number(raw_uplink.get("speedtest_ping")),
            last_run=_speedtest_timestamp(raw_uplink.get("speedtest_lastrun")),
        )

    return None


def _speedtest_record(device: Mapping[str, Any]) -> Mapping[str, Any] | None:
    """Return the normalized speedtest mapping on a device record, if any."""
    record = device.get("speedtest")
    return record if isinstance(record, Mapping) else None


def _speedtest_server_field(device: Mapping[str, Any], key: str) -> str | None:
    """Return one string field from a gateway device's speedtest server sub-object."""
    record = _speedtest_record(device)
    if record is None:
        return None
    server = record.get("server")
    if not isinstance(server, Mapping):
        return None
    return _speedtest_text(server.get(key))


def _speedtest_metric(device: Mapping[str, Any], key: str) -> float | None:
    """Return one numeric metric from a gateway device's speedtest record."""
    record = _speedtest_record(device)
    return _speedtest_number(record.get(key)) if record is not None else None


def speedtest_download_value(device: Mapping[str, Any]) -> float | None:
    """Return gateway speedtest download rate in Mbit/s, or None."""
    return _speedtest_metric(device, "download_mbps")


def speedtest_upload_value(device: Mapping[str, Any]) -> float | None:
    """Return gateway speedtest upload rate in Mbit/s, or None."""
    return _speedtest_metric(device, "upload_mbps")


def speedtest_ping_value(device: Mapping[str, Any]) -> float | None:
    """Return gateway speedtest ping latency in milliseconds, or None."""
    return _speedtest_metric(device, "ping_ms")


def speedtest_last_run_value(device: Mapping[str, Any]) -> datetime | None:
    """Return gateway speedtest last-run timestamp as UTC datetime, or None."""
    record = _speedtest_record(device)
    return _utc_datetime(record.get("last_run")) if record is not None else None


def speedtest_server_provider_value(device: Mapping[str, Any]) -> str | None:
    """Return the speedtest test server provider name, or None."""
    return _speedtest_server_field(device, "provider")


def speedtest_server_provider_url_value(device: Mapping[str, Any]) -> str | None:
    """Return the speedtest test server provider URL, or None."""
    return _speedtest_server_field(device, "provider_url")


def speedtest_server_city_value(device: Mapping[str, Any]) -> str | None:
    """Return the speedtest test server city, or None."""
    return _speedtest_server_field(device, "city")


def speedtest_server_country_value(device: Mapping[str, Any]) -> str | None:
    """Return the speedtest test server country, or None."""
    return _speedtest_server_field(device, "country")


def normalize_speedtest_interface(raw: object) -> str | None:
    """Strip an optional ``if!`` prefix and lowercase a bounded WAN interface name."""
    text = _speedtest_text(raw)
    if text is None:
        return None
    if text.lower().startswith("if!"):
        text = text[3:].strip()
    return text.lower() or None


def _match_wan_by_interface(
    raw_interface: object,
    candidates: Mapping[str, _ActiveWanCandidate],
) -> str | None:
    """Match a speedtest interface string to a unique canonical WAN ID, or None."""
    iface = normalize_speedtest_interface(raw_interface)
    if iface is None or not candidates:
        return None
    for attr in ("uplink_ifnames", "ifnames"):
        match = _unique_candidate(
            [cand for cand in candidates.values() if iface in getattr(cand, attr)]
        )
        if match is not None:
            return match.canonical_id
    canonical = canonical_wan_id(iface)
    return canonical if canonical is not None and canonical in candidates else None


def _speedtest_metric_count(record: Mapping[str, Any]) -> int:
    """Count populated numeric/timestamp throughput fields on a speedtest record."""
    return sum(1 for key in _SPEEDTEST_THROUGHPUT_KEYS if record.get(key) is not None)


def _speedtest_has_throughput(record: Mapping[str, Any]) -> bool:
    """Return True when a speedtest record has at least one throughput or time field."""
    return _speedtest_metric_count(record) > 0


def _speedtest_attr_rank(attributed_by: object) -> int:
    """Return the precedence rank for a speedtest attribution source."""
    return (
        _SPEEDTEST_ATTRIBUTION_RANK.get(attributed_by, 0)
        if isinstance(attributed_by, str)
        else 0
    )


def _is_newer_speedtest_throughput(
    candidate: Mapping[str, Any],
    current: Mapping[str, Any] | None,
) -> bool:
    """Return True when candidate throughput should supersede current monotonically."""
    if current is None or not _speedtest_has_throughput(current):
        return _speedtest_has_throughput(candidate)
    if not _speedtest_has_throughput(candidate):
        return False

    cand_ts = _speedtest_timestamp(candidate.get("last_run"))
    curr_ts = _speedtest_timestamp(current.get("last_run"))
    if cand_ts is not None and curr_ts is not None:
        if cand_ts != curr_ts:
            return cand_ts > curr_ts
    elif cand_ts is not None:
        return True
    elif curr_ts is not None:
        return False

    cand_rank = _speedtest_attr_rank(candidate.get("attributed_by"))
    curr_rank = _speedtest_attr_rank(current.get("attributed_by"))
    if cand_rank != curr_rank:
        return cand_rank > curr_rank
    return _speedtest_metric_count(candidate) > _speedtest_metric_count(current)


def _is_newer_speedtest_server(
    cand_ts: float | None,
    cand_attr: str | None,
    curr_ts: float | None,
    curr_attr: str | None,
) -> bool:
    """Return True when candidate server metadata should supersede current."""
    if cand_ts is not None and curr_ts is not None:
        if cand_ts != curr_ts:
            return cand_ts > curr_ts
        return _speedtest_attr_rank(cand_attr) >= _speedtest_attr_rank(curr_attr)
    if cand_ts is not None:
        return True
    return curr_ts is None


def _extract_server_fields(raw_server: object) -> dict[str, str]:
    """Copy validated test-server fields from a server mapping."""
    if not isinstance(raw_server, Mapping):
        return {}
    return _parse_speedtest_server({"server": raw_server})


def _merge_speedtest_records(
    current: Mapping[str, Any] | None,
    candidate: Mapping[str, Any],
    *,
    allow_server: bool,
) -> dict[str, Any]:
    """
    Merge two speedtest records monotonically without mixing throughput fields.

    Throughput fields (``download_mbps``, ``upload_mbps``, ``ping_ms``,
    ``last_run``, ``source``, ``source_interface``, ``attributed_by``) update
    atomically when ``candidate`` is newer or higher-authority. Server metadata
    (``server``, ``server_last_run``, ``server_attributed_by``) updates
    independently and monotonically ONLY when ``allow_server`` is True.
    """
    use_candidate = _is_newer_speedtest_throughput(candidate, current)
    winner = candidate if use_candidate else (current or candidate)

    merged: dict[str, Any] = {}
    for key in (
        "source",
        "download_mbps",
        "upload_mbps",
        "ping_ms",
        "last_run",
        "source_interface",
        "attributed_by",
    ):
        value = winner.get(key)
        if value is not None:
            merged[key] = value

    curr_server = (
        _extract_server_fields(current.get("server")) if current is not None else {}
    )
    curr_srv_ts = (
        _speedtest_timestamp(
            _first_not_none(current.get("server_last_run"), current.get("last_run"))
        )
        if current is not None and curr_server
        else None
    )
    curr_srv_attr = (
        current.get("server_attributed_by")
        if current is not None and isinstance(current.get("server_attributed_by"), str)
        else None
    )

    chosen_server = curr_server
    chosen_srv_ts = curr_srv_ts
    chosen_srv_attr = curr_srv_attr

    if allow_server:
        cand_server = _extract_server_fields(candidate.get("server"))
        if cand_server:
            cand_srv_attr_raw = _first_not_none(
                candidate.get("server_attributed_by"), candidate.get("attributed_by")
            )
            cand_srv_attr = (
                cand_srv_attr_raw if isinstance(cand_srv_attr_raw, str) else None
            )
            cand_srv_ts = _speedtest_timestamp(
                _first_not_none(
                    candidate.get("server_last_run"), candidate.get("last_run")
                )
            )
            if not curr_server or _is_newer_speedtest_server(
                cand_srv_ts, cand_srv_attr, curr_srv_ts, curr_srv_attr
            ):
                chosen_server = cand_server
                chosen_srv_ts = cand_srv_ts
                chosen_srv_attr = cand_srv_attr

    if chosen_server:
        merged["server"] = chosen_server
        if chosen_srv_ts is not None:
            merged["server_last_run"] = chosen_srv_ts
        if chosen_srv_attr is not None:
            merged["server_attributed_by"] = chosen_srv_attr

    return merged


def _v2_record_field(item: object, *names: str) -> object:
    """Read one field from a SpeedtestResult model or raw dict record."""
    if isinstance(item, Mapping):
        for name in names:
            if name in item and item[name] is not None:
                return item[name]
        return None
    for name in names:
        val = getattr(item, name, None)
        if val is not None:
            return val
    return None


def _v2_timestamp(value: object) -> float | None:
    """Normalize a v2 SpeedtestResult timestamp (datetime, epoch, or ISO) to seconds."""
    if isinstance(value, datetime):
        aware = value if value.tzinfo is not None else value.replace(tzinfo=dt_util.UTC)
        return _speedtest_timestamp(aware.timestamp())
    return _speedtest_timestamp(value)


def normalize_v2_speedtest_records(
    records: Iterable[Any],
    *,
    legacy_device: Mapping[str, Any] | None = None,
    known_wan_ids: Collection[str] = (),
) -> dict[str, dict[str, Any]]:
    """
    Normalize v2 speedtest history records into the newest valid record per WAN.

    Attributes records strictly from ``wan_networkgroup``, unique interface
    matching against gateway WAN interfaces, or sole-WAN ownership on
    single-WAN gateways. Never trusts ``requested_wan``.
    """
    candidates = (
        _collect_wan_candidates(legacy_device)
        if isinstance(legacy_device, Mapping)
        else {}
    )
    all_known_wans: set[str] = set(candidates)
    for raw_id in known_wan_ids:
        if (canonical := canonical_wan_id(raw_id)) is not None:
            all_known_wans.add(canonical)

    by_wan: dict[str, dict[str, Any]] = {}
    for index, item in enumerate(records):
        if index >= _SPEEDTEST_MAX_V2_RECORDS:
            break
        if item is None or isinstance(
            item, (str, bytes, int, float, bool, list, tuple)
        ):
            continue

        raw_wan = _v2_record_field(item, "wan_networkgroup")
        raw_iface = _v2_record_field(item, "interface_name", "source_interface")
        raw_server = _v2_record_field(item, "server")
        parsed_server = _extract_server_fields(raw_server)

        record = _build_speedtest_record(
            source="v2_history",
            download_mbps=_speedtest_number(
                _v2_record_field(item, "download_mbps", "xput_download")
            ),
            upload_mbps=_speedtest_number(
                _v2_record_field(item, "upload_mbps", "xput_upload")
            ),
            ping_ms=_speedtest_number(_v2_record_field(item, "latency_ms", "latency")),
            last_run=_v2_timestamp(_v2_record_field(item, "timestamp", "time")),
            source_interface=_speedtest_text(raw_iface),
            server=parsed_server or None,
        )
        if record is None:
            continue

        wan_id = canonical_wan_id(raw_wan)
        if wan_id is not None:
            attributed_by = "v2_history"
        elif (iface_wan := _match_wan_by_interface(raw_iface, candidates)) is not None:
            wan_id = iface_wan
            attributed_by = "v2_interface"
        elif len(all_known_wans) == 1:
            wan_id = next(iter(all_known_wans))
            attributed_by = "single_wan"
        else:
            continue

        record["attributed_by"] = attributed_by
        if parsed_server:
            record["server_attributed_by"] = attributed_by
            if "last_run" in record:
                record["server_last_run"] = record["last_run"]

        by_wan[wan_id] = _merge_speedtest_records(
            by_wan.get(wan_id), record, allow_server=True
        )

    return by_wan


def _copy_speedtest_record(record: Mapping[str, Any]) -> dict[str, Any]:
    """Return a shallow copy of a speedtest record with its server dict cloned."""
    copied = dict(record)
    if isinstance(srv := record.get("server"), Mapping):
        copied["server"] = dict(srv)
    return copied


def _attribute_status_record(
    status_record: Mapping[str, Any], attributed_by: str
) -> dict[str, Any]:
    """Return a copy of a Classic status record stamped with explicit attribution."""
    attributed = dict(status_record)
    attributed["attributed_by"] = attributed_by
    if attributed.get("server"):
        attributed["server_attributed_by"] = attributed_by
        if "last_run" in attributed:
            attributed["server_last_run"] = attributed["last_run"]
    return attributed


def _existing_wan_for_speedtest_timestamp(
    by_wan: Mapping[str, Mapping[str, Any]],
    status_ts: float | None,
    *,
    preferred_wan: str | None = None,
) -> str | None:
    """Return the WAN already holding ``status_ts``, preferring ``preferred_wan``."""
    if status_ts is None:
        return None
    if (
        preferred_wan is not None
        and preferred_wan in by_wan
        and _speedtest_timestamp(by_wan[preferred_wan].get("last_run")) == status_ts
    ):
        return preferred_wan
    for wan_id, record in by_wan.items():
        if _speedtest_timestamp(record.get("last_run")) == status_ts:
            return wan_id
    return None


def reconcile_gateway_speedtest(
    legacy_device: Mapping[str, Any] | None,
    *,
    v2_records: Iterable[Any] | None = None,
    v2_available: bool = False,
    active_wan_id: str | None = None,
    previous_by_wan: Mapping[str, Any] | None = None,
    previous_gateway: Mapping[str, Any] | None = None,
) -> tuple[dict[str, Any] | None, dict[str, dict[str, Any]]]:
    """
    Reconcile gateway-wide and per-WAN speedtest records with strict attribution.

    Combines previously latched per-WAN records, fresh v2 per-WAN history, and
    Classic API ``speedtest-status`` / ``uplink`` records:
    - Never uses ``requested_wan``.
    - Allows Active WAN fallback ONLY for throughput when ``v2_available`` is
      False; NEVER attaches test-server metadata via Active WAN fallback, and
      NEVER copies an unchanged historical timestamp onto another WAN on failover.
    - Enforces monotonic timestamps so recorded results never move backwards.
    - Tracks the Active WAN's newest valid result for gateway-wide sensors
      without dropping during mid-run gateway status rewrites.
    """
    candidates = (
        _collect_wan_candidates(legacy_device)
        if isinstance(legacy_device, Mapping)
        else {}
    )
    resolved_active = canonical_wan_id(active_wan_id)

    # Seed from previously latched per-WAN records (fresh copies, never mutate).
    by_wan: dict[str, dict[str, Any]] = {}
    if isinstance(previous_by_wan, Mapping):
        for raw_wan_key, prev_record in previous_by_wan.items():
            if not isinstance(prev_record, Mapping):
                continue
            canonical = canonical_wan_id(raw_wan_key)
            if canonical is not None:
                by_wan[canonical] = _copy_speedtest_record(prev_record)

    # Merge v2 per-WAN history records (highest authority).
    if v2_records is not None:
        v2_by_wan = normalize_v2_speedtest_records(
            v2_records,
            legacy_device=legacy_device,
            known_wan_ids=candidates.keys(),
        )
        for wan_id, v2_rec in v2_by_wan.items():
            by_wan[wan_id] = _merge_speedtest_records(
                by_wan.get(wan_id), v2_rec, allow_server=True
            )

    # Parse Classic speedtest-status / legacy uplink record.
    status_record = (
        normalize_legacy_speedtest(legacy_device)
        if isinstance(legacy_device, Mapping)
        else None
    )
    status_explicit_wan: str | None = None
    if status_record is not None:
        matched_iface_wan = _match_wan_by_interface(
            status_record.get("source_interface"), candidates
        )
        if matched_iface_wan is not None:
            status_explicit_wan = matched_iface_wan
            attributed = _attribute_status_record(status_record, "source_interface")
            by_wan[matched_iface_wan] = _merge_speedtest_records(
                by_wan.get(matched_iface_wan), attributed, allow_server=True
            )
        elif len(candidates) == 1:
            sole_wan = next(iter(candidates))
            status_explicit_wan = sole_wan
            attributed = _attribute_status_record(status_record, "single_wan")
            by_wan[sole_wan] = _merge_speedtest_records(
                by_wan.get(sole_wan), attributed, allow_server=True
            )
        elif len(candidates) > 1 and not v2_available and resolved_active is not None:
            # Active WAN fallback: throughput ONLY when v2 is unavailable, NEVER server.
            # Preserve the original WAN when this timestamp was already attributed.
            throughput_only = {
                key: value
                for key, value in status_record.items()
                if key not in ("server", "server_last_run", "server_attributed_by")
            }
            if _speedtest_has_throughput(throughput_only):
                status_ts = _speedtest_timestamp(throughput_only.get("last_run"))
                existing_wan = _existing_wan_for_speedtest_timestamp(
                    by_wan, status_ts, preferred_wan=resolved_active
                )
                target_wan = (
                    existing_wan if existing_wan is not None else resolved_active
                )
                throughput_only["attributed_by"] = "active_wan_fallback"
                by_wan[target_wan] = _merge_speedtest_records(
                    by_wan.get(target_wan), throughput_only, allow_server=False
                )

    # Select the gateway-wide speedtest record tracking the Active WAN.
    effective_active = resolved_active or (
        next(iter(candidates)) if len(candidates) == 1 else None
    )
    gateway_speedtest: dict[str, Any] | None = None
    if effective_active is not None:
        if effective_active in by_wan:
            gateway_speedtest = _copy_speedtest_record(by_wan[effective_active])
            gateway_speedtest["wan_id"] = effective_active
        else:
            prev_for_active = (
                previous_gateway
                if isinstance(previous_gateway, Mapping)
                and previous_gateway.get("wan_id") == effective_active
                else None
            )
            if (
                len(candidates) <= 1
                and status_record is not None
                and status_explicit_wan is None
            ):
                gateway_speedtest = _merge_speedtest_records(
                    prev_for_active, status_record, allow_server=True
                )
                gateway_speedtest["wan_id"] = effective_active
            elif prev_for_active is not None:
                gateway_speedtest = _copy_speedtest_record(prev_for_active)
    else:
        prev_gw = previous_gateway if isinstance(previous_gateway, Mapping) else None
        if len(candidates) <= 1 and len(by_wan) == 1:
            sole_record = next(iter(by_wan.values()))
            gateway_speedtest = _merge_speedtest_records(
                prev_gw, sole_record, allow_server=True
            )
        elif status_record is not None and status_explicit_wan is None:
            gateway_speedtest = _merge_speedtest_records(
                prev_gw, status_record, allow_server=True
            )
        elif prev_gw is not None:
            gateway_speedtest = _copy_speedtest_record(prev_gw)

    return gateway_speedtest, by_wan


def wan_speedtest_record(
    device: Mapping[str, Any],
    wan_key: str,
) -> Mapping[str, Any] | None:
    """Return one WAN's reconciled speedtest record on a gateway device, or None."""
    canonical = canonical_wan_id(wan_key)
    by_wan = device.get("speedtest_by_wan")
    if canonical is None or not isinstance(by_wan, Mapping):
        return None
    record = by_wan.get(canonical)
    return record if isinstance(record, Mapping) else None


def wan_speedtest_value(
    device: Mapping[str, Any],
    wan_key: str,
    field: str,
    *,
    is_server_field: bool = False,
) -> float | datetime | str | None:
    """Return one speedtest metric, timestamp, or server field for a specific WAN."""
    record = wan_speedtest_record(device, wan_key)
    if record is None:
        return None
    if is_server_field:
        server = record.get("server")
        if not isinstance(server, Mapping):
            return None
        return _speedtest_text(server.get(field))
    if field == "last_run":
        return _utc_datetime(record.get("last_run"))
    return _speedtest_number(record.get(field))


def wan_speedtest_attribution(
    device: Mapping[str, Any],
    wan_key: str,
    *,
    is_server_field: bool = False,
) -> tuple[str | None, float | None]:
    """Return ``(attributed_by, last_run_epoch)`` for one WAN's speedtest or server."""
    record = wan_speedtest_record(device, wan_key)
    if record is None:
        return (None, None)
    if is_server_field:
        raw_attr = record.get("server_attributed_by")
        raw_ts = _first_not_none(record.get("server_last_run"), record.get("last_run"))
    else:
        raw_attr = record.get("attributed_by")
        raw_ts = record.get("last_run")
    attributed_by = raw_attr if isinstance(raw_attr, str) else None
    return (attributed_by, _speedtest_timestamp(raw_ts))


def validate_restored_speedtest_state(
    state_value: object,
    extra_native_value: object,
    attributes: Mapping[str, Any],
    *,
    field: str,
    is_server_field: bool = False,
) -> tuple[float | datetime | str, str, float | None] | None:
    """
    Validate restored Home Assistant state for a per-WAN speedtest sensor.

    Requires ``attribution_version == SPEEDTEST_ATTRIBUTION_VERSION`` (exact
    int, never bool) and an allowed ``attributed_by`` value for the sensor
    category (server sensors reject ``active_wan_fallback``; all sensors reject
    ``requested_wan`` and unknown attributions).
    """
    version = attributes.get("attribution_version")
    if isinstance(version, bool) or version != SPEEDTEST_ATTRIBUTION_VERSION:
        return None

    attributed_by = attributes.get("attributed_by")
    allowed = (
        SPEEDTEST_SERVER_ATTRIBUTIONS
        if is_server_field
        else SPEEDTEST_THROUGHPUT_ATTRIBUTIONS
    )
    if not isinstance(attributed_by, str) or attributed_by not in allowed:
        return None

    candidate = extra_native_value
    if candidate is None:
        if (
            not isinstance(state_value, str)
            or state_value.strip().lower() in _SPEEDTEST_RESTORE_UNAVAILABLE_STATES
        ):
            return None
        candidate = state_value

    restored_ts = _speedtest_timestamp(attributes.get("last_run"))

    if is_server_field:
        text = _speedtest_text(candidate)
        return (text, attributed_by, restored_ts) if text is not None else None

    if field == "last_run":
        dt_val = _utc_datetime(candidate)
        return (
            (dt_val, attributed_by, dt_val.timestamp()) if dt_val is not None else None
        )

    numeric = _speedtest_number(candidate)
    return (numeric, attributed_by, restored_ts) if numeric is not None else None


_WAN_INTERFACE_NAME_RE: Final = re.compile(r"^[0-9A-Za-z][0-9A-Za-z._:@-]{0,63}$")


def clean_wan_interface_name(raw: object) -> str | None:
    """Return a bounded WAN interface name (e.g. ``eth8``, ``ppp0``), or None."""
    text = _clean_text(raw)
    if text is None:
        return None
    if text.lower().startswith("if!"):
        text = text[3:].strip()
    return text if text and _WAN_INTERFACE_NAME_RE.fullmatch(text) else None


def normalize_legacy_wan_interfaces(
    legacy_device: Mapping[str, Any] | None,
) -> dict[str, str]:
    """
    Extract canonical WAN ID -> interface name (e.g. ``{"WAN1": "eth8"}``).

    Checks explicit interface fields (``ifname`` / ``uplink_ifname``) across
    both ``wan1..wanN`` blocks and ``last_wan_interfaces`` before falling back
    to ``name`` so a label such as ``wan1.name == "WAN1"`` never masks an
    explicit interface name in ``last_wan_interfaces``. Values are bounded and
    validated to match the upstream speedtest trigger interface pattern.
    """
    if not isinstance(legacy_device, Mapping):
        return {}
    wan_blocks = _legacy_wan_blocks(legacy_device)
    last_wan_blocks: dict[str, Mapping[str, Any]] = {}
    for fallback_id, iface_block in _iter_last_wan_interfaces(legacy_device):
        last_wan_blocks.setdefault(fallback_id, iface_block)

    result: dict[str, str] = {}
    for blocks, keys in (
        (wan_blocks, ("ifname", "uplink_ifname")),
        (last_wan_blocks, ("uplink_ifname", "ifname")),
        (wan_blocks, ("name",)),
        (last_wan_blocks, ("name",)),
    ):
        for canonical_id, block in blocks.items():
            if canonical_id in result:
                continue
            for key in keys:
                if (iface := clean_wan_interface_name(block.get(key))) is not None:
                    result[canonical_id] = iface
                    break
    return result


def speedtest_in_progress_value(
    data: Mapping[str, Any] | None,
    site_id: str,
    device_id: str,
) -> bool:
    """Return True when the facade snapshot marks a speedtest active on a gateway."""
    in_progress = (
        data.get("speedtest_in_progress") if isinstance(data, Mapping) else None
    )
    site_map = in_progress.get(site_id) if isinstance(in_progress, Mapping) else None
    return isinstance(site_map, Mapping) and site_map.get(device_id) is True


def speedtest_timestamp_snapshot(
    device: Mapping[str, Any] | None,
) -> dict[str, float]:
    """
    Capture gateway-wide and per-WAN speedtest timestamps (epoch seconds).

    Used by the completion watcher to detect when any speedtest timestamp
    advances after a triggered run.
    """
    if not isinstance(device, Mapping):
        return {}
    timestamps: dict[str, float] = {}
    if (gw_dt := speedtest_last_run_value(device)) is not None:
        timestamps["__gateway__"] = gw_dt.timestamp()
    by_wan = device.get("speedtest_by_wan")
    if isinstance(by_wan, Mapping):
        for wan_key, record in by_wan.items():
            if not isinstance(wan_key, str) or not isinstance(record, Mapping):
                continue
            canonical = canonical_wan_id(wan_key)
            if canonical is None:
                continue
            if (ts := _v2_timestamp(record.get("last_run"))) is not None:
                timestamps[canonical] = ts
    return timestamps


def speedtest_timestamp_advanced(
    before: Mapping[str, float],
    after: Mapping[str, float],
) -> bool:
    """
    Return True when a genuine speedtest timestamp advanced past baseline.

    A concrete per-WAN key completes when it advances past its own baseline (or
    appears newly with a timestamp strictly newer than every timestamp in
    ``before``). ``__gateway__`` completes only when it is strictly newer than
    every timestamp in ``before``, so a failover between WANs with different
    historical timestamps never falsely finishes an active watcher while a
    gateway-only result (e.g. unknown Active WAN without ``source_interface``)
    still completes promptly.
    """
    baseline_max = max(before.values(), default=None)
    before_wans = {k: v for k, v in before.items() if k != "__gateway__"}
    after_wans = {k: v for k, v in after.items() if k != "__gateway__"}

    for wan_key, after_ts in after_wans.items():
        before_ts = before_wans.get(wan_key)
        if before_ts is not None:
            if after_ts > before_ts:
                return True
        elif baseline_max is None or after_ts > baseline_max:
            return True

    after_gw = after.get("__gateway__")
    if after_gw is None:
        return False
    return baseline_max is None or after_gw > baseline_max


def _non_negative_rate(value: Any) -> int | float | None:
    """Return a finite non-negative numeric rate, rejecting booleans."""
    if (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and math.isfinite(value)
        and value >= 0
    ):
        return value
    return None


def normalize_legacy_active_wan_link(
    legacy_device: Mapping[str, Any],
) -> bool | None:
    """Return the active uplink's own ``uplink.up`` boolean when present."""
    uplink = legacy_device.get("uplink")
    up = uplink.get("up") if isinstance(uplink, Mapping) else None
    return up if isinstance(up, bool) else None


def active_wan_link_value(device: Mapping[str, Any]) -> bool | None:
    """Return the gateway's active uplink ``up`` state independent of per-port WANs."""
    direct = device.get("active_wan_link")
    return (
        direct if isinstance(direct, bool) else normalize_legacy_active_wan_link(device)
    )


def normalize_legacy_uplink_rates(
    legacy_device: Mapping[str, Any],
) -> tuple[int | float | None, int | float | None]:
    """Return ``(rx_bytes_per_sec, tx_bytes_per_sec)`` from legacy ``uplink``."""
    uplink = legacy_device.get("uplink")
    if not isinstance(uplink, Mapping):
        return None, None
    return _non_negative_rate(uplink.get("rx_bytes-r")), _non_negative_rate(
        uplink.get("tx_bytes-r")
    )


__all__ = [
    "SPEEDTEST_ATTRIBUTION_VERSION",
    "SPEEDTEST_SERVER_ATTRIBUTIONS",
    "SPEEDTEST_THROUGHPUT_ATTRIBUTIONS",
    "active_wan_attributes",
    "active_wan_link_value",
    "active_wan_name_value",
    "active_wan_value",
    "canonical_wan_id",
    "clean_wan_interface_name",
    "extract_routable_ipv6",
    "normalize_legacy_active_wan",
    "normalize_legacy_active_wan_link",
    "normalize_legacy_speedtest",
    "normalize_legacy_uplink_rates",
    "normalize_legacy_wan_geo",
    "normalize_legacy_wan_interfaces",
    "normalize_legacy_wan_ip",
    "normalize_legacy_wan_ipv6",
    "normalize_legacy_wans",
    "normalize_speedtest_interface",
    "normalize_v2_speedtest_records",
    "reconcile_gateway_speedtest",
    "speedtest_download_value",
    "speedtest_in_progress_value",
    "speedtest_last_run_value",
    "speedtest_ping_value",
    "speedtest_server_city_value",
    "speedtest_server_country_value",
    "speedtest_server_provider_url_value",
    "speedtest_server_provider_value",
    "speedtest_timestamp_advanced",
    "speedtest_timestamp_snapshot",
    "speedtest_upload_value",
    "valid_wan_entries",
    "validate_restored_speedtest_state",
    "wan_asn_value",
    "wan_city_value",
    "wan_country_value",
    "wan_display_label",
    "wan_entry_ipv4_value",
    "wan_entry_ipv6_value",
    "wan_entry_reachable",
    "wan_geo_entry_field",
    "wan_geo_field_for_wan",
    "wan_internet_reachable",
    "wan_ip_value",
    "wan_ipv6_value",
    "wan_isp_organization_value",
    "wan_isp_value",
    "wan_speedtest_attribution",
    "wan_speedtest_record",
    "wan_speedtest_value",
]
