# Copyright 2026 UniFi Insights contributors
"""
Multi-WAN load-balancing state of a site's gateway (#607).

The config coordinator publishes the allowlisted Classic ``rest/networkconf``
WAN records that ``unifi-official-api`` returns (``LegacyWanConfig``). This
module turns them into one read-only view: the multi-WAN mode, and for each
WAN its traffic weight, role and failover priority. It never guesses: when the
records are missing, unrecognized or contradict each other the mode is
unknown (``None``), and a weight is only shown when the weighted WANs' weights
are valid and add up to 100 percent. The module does no I/O.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Any, Final, Literal

from .data_transforms import site_section
from .wan_transforms import canonical_wan_id

MULTI_WAN_MODE_LOAD_BALANCING: Final = "load_balancing"
MULTI_WAN_MODE_FAILOVER: Final = "failover"
MULTI_WAN_MODE_SINGLE_WAN: Final = "single_wan"
MULTI_WAN_MODES: Final = (
    MULTI_WAN_MODE_LOAD_BALANCING,
    MULTI_WAN_MODE_FAILOVER,
    MULTI_WAN_MODE_SINGLE_WAN,
)

WAN_ROLE_LOAD_BALANCED: Final = "load_balanced"
WAN_ROLE_PRIMARY: Final = "primary"
WAN_ROLE_BACKUP: Final = "backup"
WAN_ROLES: Final = (WAN_ROLE_LOAD_BALANCED, WAN_ROLE_PRIMARY, WAN_ROLE_BACKUP)

type MultiWanMode = Literal["load_balancing", "failover", "single_wan"]
type WanRole = Literal["load_balanced", "primary", "backup"]

_WEIGHTED: Final = "weighted"
_FAILOVER_ONLY: Final = "failover-only"
_WEIGHT_TOTAL: Final = 100

__all__ = [
    "MULTI_WAN_MODES",
    "MULTI_WAN_MODE_FAILOVER",
    "MULTI_WAN_MODE_LOAD_BALANCING",
    "MULTI_WAN_MODE_SINGLE_WAN",
    "WAN_ROLES",
    "WAN_ROLE_BACKUP",
    "WAN_ROLE_LOAD_BALANCED",
    "WAN_ROLE_PRIMARY",
    "WanBalance",
    "WanLoadBalancing",
    "normalize_wan_load_balancing",
    "site_wan_load_balancing",
]


@dataclass(frozen=True, slots=True)
class WanBalance:
    """One enabled WAN's load-balancing view; ``None`` means unknown."""

    weight: int | None = None
    role: WanRole | None = None
    priority: int | None = None


@dataclass(frozen=True, slots=True)
class WanLoadBalancing:
    """A site's multi-WAN mode and its enabled WANs by canonical ID (``WAN1``)."""

    mode: MultiWanMode | None = None
    wans: Mapping[str, WanBalance] = field(default_factory=dict)

    def for_wan(self, wan_key: object) -> WanBalance | None:
        """Return the view of a device WAN key (``wan``, ``wan2``), or None."""
        canonical = canonical_wan_id(wan_key)
        return None if canonical is None else self.wans.get(canonical)


_UNKNOWN: Final = WanLoadBalancing()


@dataclass(frozen=True, slots=True)
class _Record:
    """One enabled WAN config record, validated."""

    lb_type: str | None
    weight: int | None
    priority: int | None


def _strict_int(value: object) -> int | None:
    """Return an integer, rejecting booleans and every other type."""
    if isinstance(value, bool) or not isinstance(value, int):
        return None
    return value


def _record_wan_id(record: Mapping[str, Any]) -> str | None:
    """Return a record's canonical WAN ID from its network group or purpose."""
    return canonical_wan_id(record.get("wan_networkgroup")) or canonical_wan_id(
        record.get("purpose")
    )


def _enabled_records(configs: object) -> dict[str, _Record] | None:
    """
    Return the enabled WAN records by canonical ID, or None when contradictory.

    A record whose WAN cannot be named, whose load-balancing type is
    unrecognized, or a second record for the same WAN, makes the whole view
    unknown rather than partially guessed. A missing type is allowed here: a
    single enabled WAN needs none, and two or more without one are unknown.
    """
    if not isinstance(configs, list):
        return None
    records: dict[str, _Record] = {}
    for config in configs:
        if not isinstance(config, Mapping) or config.get("enabled") is False:
            continue
        wan_id = _record_wan_id(config)
        lb_type = config.get("wan_load_balance_type")
        if (
            wan_id is None
            or wan_id in records
            or lb_type not in (_WEIGHTED, _FAILOVER_ONLY, None)
        ):
            return None
        records[wan_id] = _Record(
            lb_type=lb_type,
            weight=_strict_int(config.get("wan_load_balance_weight")),
            priority=_strict_int(config.get("wan_failover_priority")),
        )
    return records or None


def _valid_weights(weighted: Mapping[str, _Record]) -> bool:
    """Return whether every weighted WAN has a 0-100 weight and they total 100."""
    weights = [record.weight for record in weighted.values()]
    return all(
        weight is not None and 0 <= weight <= _WEIGHT_TOTAL for weight in weights
    ) and sum(weight for weight in weights if weight is not None) == (_WEIGHT_TOTAL)


def _primary_by_priority(records: Mapping[str, _Record]) -> str | None:
    """Return the WAN with the unique lowest failover priority, or None."""
    priorities = {wan_id: record.priority for wan_id, record in records.items()}
    if any(priority is None for priority in priorities.values()):
        return None
    lowest = min(priority for priority in priorities.values() if priority is not None)
    holders = [wan_id for wan_id, priority in priorities.items() if priority == lowest]
    return holders[0] if len(holders) == 1 else None


def _failover(records: Mapping[str, _Record]) -> WanLoadBalancing:
    """Return the failover view: one primary WAN, the rest backups."""
    weighted = [wan_id for wan_id, r in records.items() if r.lb_type == _WEIGHTED]
    primary = weighted[0] if weighted else _primary_by_priority(records)
    wans: dict[str, WanBalance] = {}
    for wan_id, record in records.items():
        role: WanRole | None = None
        if primary is not None:
            role = WAN_ROLE_PRIMARY if wan_id == primary else WAN_ROLE_BACKUP
        wans[wan_id] = WanBalance(role=role, priority=record.priority)
    return WanLoadBalancing(mode=MULTI_WAN_MODE_FAILOVER, wans=wans)


def _load_balancing(records: Mapping[str, _Record]) -> WanLoadBalancing:
    """Return the weighted view: weighted WANs share traffic, others back up."""
    weighted = {
        wan_id: record
        for wan_id, record in records.items()
        if record.lb_type == _WEIGHTED
    }
    show_weights = _valid_weights(weighted)
    wans: dict[str, WanBalance] = {}
    for wan_id, record in records.items():
        if wan_id in weighted:
            wans[wan_id] = WanBalance(
                weight=record.weight if show_weights else None,
                role=WAN_ROLE_LOAD_BALANCED,
            )
        else:
            wans[wan_id] = WanBalance(role=WAN_ROLE_BACKUP, priority=record.priority)
    return WanLoadBalancing(mode=MULTI_WAN_MODE_LOAD_BALANCING, wans=wans)


def normalize_wan_load_balancing(configs: object) -> WanLoadBalancing:
    """
    Return a site's multi-WAN load-balancing view from its WAN config records.

    ``configs`` is the list of allowlisted ``LegacyWanConfig`` dicts. Two or
    more weighted WANs is load balancing; at most one weighted WAN with the
    rest failover-only is failover; one enabled WAN is single-WAN.
    """
    records = _enabled_records(configs)
    if records is None:
        return _UNKNOWN
    if len(records) == 1:
        return WanLoadBalancing(
            mode=MULTI_WAN_MODE_SINGLE_WAN,
            wans={wan_id: WanBalance() for wan_id in records},
        )
    if any(record.lb_type is None for record in records.values()):
        return _UNKNOWN
    weighted_count = sum(1 for r in records.values() if r.lb_type == _WEIGHTED)
    if weighted_count >= 2:  # noqa: PLR2004 - two WANs make a balance
        return _load_balancing(records)
    return _failover(records)


def site_wan_load_balancing(data: Mapping[str, Any], site_id: str) -> WanLoadBalancing:
    """Return a site's multi-WAN view from the facade snapshot (ADR-013)."""
    records = site_section(data, "wan_configs", site_id)
    if not records:
        return _UNKNOWN
    return normalize_wan_load_balancing(list(records.values()))
