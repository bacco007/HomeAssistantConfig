# Copyright 2026 UniFi Insights contributors
"""Pure gateway speedtest transforms, reconciliation, and restore checks (ADR-018)."""

from __future__ import annotations

import math
from collections.abc import Collection, Iterable, Mapping
from datetime import datetime
from typing import Any, Final, Literal

from homeassistant.util import dt as dt_util

from .wan_transforms import (
    _ActiveWanCandidate,
    _bounded_text,
    _collect_wan_candidates,
    _first_not_none,
    _unique_candidate,
    canonical_wan_id,
)

# --- Gateway speedtest (Classic & v2 API) ------------------------------------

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


def _utc_datetime(raw: object) -> datetime | None:
    """Normalize a datetime, epoch, or ISO timestamp to a UTC-aware datetime."""
    if isinstance(raw, datetime):
        dt_val = raw if raw.tzinfo is not None else raw.replace(tzinfo=dt_util.UTC)
        return dt_val if _speedtest_timestamp(dt_val.timestamp()) is not None else None
    ts = _speedtest_timestamp(raw)
    return datetime.fromtimestamp(ts, tz=dt_util.UTC) if ts is not None else None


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
    """Assemble one atomic gateway speedtest record, dropping zero stubs."""
    lacks_valid_metrics = not any(
        val is not None and val > 0 for val in (download_mbps, upload_mbps, ping_ms)
    ) or (download_mbps == 0.0 and upload_mbps == 0.0)
    if lacks_valid_metrics:
        if source == "v2_history":
            return None
        if last_run is None:
            download_mbps = upload_mbps = ping_ms = None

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


__all__ = [
    "SPEEDTEST_ATTRIBUTION_VERSION",
    "SPEEDTEST_SERVER_ATTRIBUTIONS",
    "SPEEDTEST_THROUGHPUT_ATTRIBUTIONS",
    "normalize_legacy_speedtest",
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
    "validate_restored_speedtest_state",
    "wan_speedtest_attribution",
    "wan_speedtest_record",
    "wan_speedtest_value",
]
