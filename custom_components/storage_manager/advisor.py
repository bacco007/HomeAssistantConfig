"""Turn the database analysis into concrete, explained recommendations.

Pure functions only: inputs are plain dicts so the rules are easy to test.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
import re
from typing import NotRequired, TypedDict

from . import estimate
from .analysis_types import EntityInfo
from .const import long_days, tier_days
from .usage import EntityUsage

EXCLUDED = "excluded"


def strictness(tier: str) -> int:
    """How little a tier keeps, in steps; any number of days counts with the step above it."""
    if tier == EXCLUDED:
        return 5
    days = tier_days(tier)
    if days is None:
        return 0
    if long_days(tier):
        return -1
    return 4 if not days else 3 if days == 1 else 2 if days <= 3 else 1


def _days(tier: str) -> int | None:
    return 0 if tier == EXCLUDED else tier_days(tier)


# object ids that are almost always technical noise
NOISE_RE = re.compile(
    r"(rssi|linkquality|link_quality|signal_strength|signal_level|wifi_signal|"
    r"uptime|last_seen|last_restart|last_boot|last_update_trigger|ip_address|"
    r"ssid|bssid|firmware|heap|free_memory|connect_count|reconnects)"
)
NOISE_DEVICE_CLASSES = frozenset({"signal_strength", "timestamp"})

FREQUENT_PER_DAY = 288  # more often than every 5 minutes
ATTRIBUTE_SHARE = 0.6  # attributes dominate the entity's size
MIN_BYTES = 1024 * 1024  # never bother with less than 1 MiB
MIN_SHARE = 0.005  # ... or less than 0.5 % of the database
TOP_SHARE = 0.8  # "top causes" = entities that make up 80 % of the size
ATTR_ONLY_SHARE = 0.8  # rows where only attributes changed, the state did not
ATTR_ONLY_PER_DAY = 48  # ... and that at least every 30 minutes

# Rules by kind of sensor (see docs/sensor-rules.md for the reasoning)
POWER_PER_DAY = 96  # power readings more often than every 15 minutes
ENERGY_PER_DAY = 96
GPS_PER_DAY = 48
FAST_PER_DAY = 1440  # more than once a minute: worth throttling at the source
TIME_PLATFORMS = frozenset({"time_date", "worldclock"})
TIME_OBJECT_RE = re.compile(
    r"^(time|date|date_time|time_utc|date_time_utc|date_time_iso|clock|beat)$"
)
PRESENCE_RE = re.compile(
    r"(distance|moving_target|still_target|target_distance|detection_distance)"
)
SOURCE_HINTS = {"esphome": "esphome", "powercalc": "powercalc", "shelly": "shelly"}

# Kinds of sensor the user can configure; each rule reason belongs to one kind.
OFF = "off"
KINDS = (
    "noise",
    "time",
    "power",
    "energy",
    "gps",
    "presence",
    "attribute_updates",
    "attributes",
    "frequent",
)
REASON_KIND = {
    "noise": "noise",
    "noise_statistics": "noise",
    "time": "time",
    "time_statistics": "time",
    "power_statistics": "power",
    "energy_statistics": "energy",
    "gps_tracker": "gps",
    "fast_presence": "presence",
    "attribute_updates": "attribute_updates",
    "attributes": "attributes",
    "statistics_kept": "frequent",
    "frequent": "frequent",
}
# built-in tier per kind (entities with/without statistics may differ, see base_rule)
KIND_DEFAULTS = {
    "noise": EXCLUDED,
    "time": EXCLUDED,
    "power": "3",
    "energy": "7",
    "gps": "7",
    "presence": "1",
    "attribute_updates": "3",
    "attributes": "3",
    "frequent": "3",
}
# these kinds always have long-term statistics: "don't record" would drop them
KINDS_WITH_STATISTICS = frozenset({"power", "energy"})
POLICY_VALUES = ("7", "3", "1", "drop", EXCLUDED, OFF)
THROTTLE_REASONS = frozenset({"power_statistics", "fast_presence", "statistics_kept", "frequent"})


@dataclass(frozen=True, kw_only=True)
class EntityFacts:
    """What the advisor needs to know about one entity."""

    entity_id: str
    rows: int
    rows_24h: int
    attr_len: int
    state_len: int
    est_state_bytes: int
    est_bytes: int
    stat_rows: int
    est_attr_bytes: int
    state_class: str | None
    device_class: str | None
    entity_category: str | None
    current: str  # effective tier incl. "excluded"
    oldest: float | None = None  # time of its first row
    newest: float | None = None  # and of its last one
    cut_from: float | None = None  # where a purge since the analysis cut (estimate.py)
    attr_only: int = 0  # rows where only attributes changed
    platform: str | None = None  # integration that provides the entity
    unit: str | None = None
    source_type: str | None = None  # device trackers: gps, router, ...

    @property
    def domain(self) -> str:
        """Entity domain."""
        return self.entity_id.split(".", 1)[0]


def saving(facts: EntityFacts, action: str) -> int:
    """Bytes freed when the entity's history is cut to the action's days."""
    if not facts.rows:
        return 0
    keep = _days(action)
    if keep is None:
        return 0
    return estimate.freed_bytes(
        {
            "rows": facts.rows,
            "rows_24h": facts.rows_24h,
            "est_state_bytes": facts.est_state_bytes,
            "oldest": facts.oldest,
            "newest": facts.newest,
            "cut_from": facts.cut_from or 0.0,
        },
        keep,
    )


def attribute_share(facts: EntityFacts) -> float:
    """Share of the entity's state history that is attribute payload."""
    if not facts.est_state_bytes:
        return 0.0
    return min(facts.est_attr_bytes / facts.est_state_bytes, 1.0)


def _is_noise(facts: EntityFacts) -> bool:
    object_id = facts.entity_id.split(".", 1)[-1]
    return (
        facts.entity_category == "diagnostic"
        or facts.device_class in NOISE_DEVICE_CLASSES
        or bool(NOISE_RE.search(object_id))
    )


# device classes whose long-term trend people do look at, even on diagnostic entities
KEEP_STATISTICS_CLASSES = frozenset(
    {"battery", "temperature", "humidity", "voltage", "power", "energy", "current"}
)


def statistics_noise(facts: EntityFacts) -> str | None:
    """Kind of a sensor whose long-term statistics are of no use, else None.

    Stricter than the history rule: the diagnostic category alone is not
    enough here (battery levels or device temperatures are diagnostic, and
    their trend over months matters); the name or device class has to say
    signal, uptime, IP, firmware and the like, or it is a time sensor.
    """
    if facts.state_class is None or facts.device_class in KEEP_STATISTICS_CLASSES:
        return None
    if _is_time(facts):
        return "time"
    object_id = facts.entity_id.split(".", 1)[-1]
    if facts.device_class in NOISE_DEVICE_CLASSES or NOISE_RE.search(object_id):
        return "noise"
    return None


def _is_time(facts: EntityFacts) -> bool:
    object_id = facts.entity_id.split(".", 1)[-1]
    return facts.platform in TIME_PLATFORMS or (
        facts.domain == "sensor"
        and facts.platform in (None, "template")
        and bool(TIME_OBJECT_RE.match(object_id))
    )


def noise_kind(facts: EntityFacts) -> str | None:
    """ "time" or "noise" for a value nobody looks back at, else None."""
    if _is_time(facts):
        return "time"
    return "noise" if _is_noise(facts) else None


def _kind_rule(facts: EntityFacts) -> tuple[str, str] | None:
    """Rules by kind of sensor; long-term statistics are always kept."""
    has_statistics = facts.state_class is not None
    if _is_time(facts):
        return ("1", "time_statistics") if has_statistics else (EXCLUDED, "time")
    if (
        facts.device_class == "power"
        and facts.state_class == "measurement"
        and facts.rows_24h >= POWER_PER_DAY
    ):
        return "3", "power_statistics"
    if (
        facts.device_class == "energy"
        and facts.state_class in ("total", "total_increasing")
        and facts.rows_24h >= ENERGY_PER_DAY
    ):
        return "7", "energy_statistics"
    if facts.domain == "device_tracker" and facts.source_type == "gps":
        return ("7", "gps_tracker") if facts.rows_24h >= GPS_PER_DAY else None
    object_id = facts.entity_id.split(".", 1)[-1]
    if (
        facts.rows_24h >= FAST_PER_DAY
        and facts.domain in ("sensor", "binary_sensor")
        and (facts.device_class == "distance" or PRESENCE_RE.search(object_id))
    ):
        return "1", "fast_presence"
    return None


def base_rule(
    facts: EntityFacts, policy: Mapping[str, str] | None = None
) -> tuple[str, str] | None:
    """(action, reason) before usage constraints, with the user's rules per kind.

    ``policy`` maps a kind to a tier or ``off``; kinds not in it use the
    built-in rule. Long-term statistics are never given up: an entity with
    statistics keeps one day instead of not being recorded.
    """
    rule = builtin_rule(facts)
    if rule is None or not policy:
        return rule
    action, reason = rule
    value = policy.get(REASON_KIND[reason])
    if value is None:
        return rule
    if value == OFF:
        return None
    if value == EXCLUDED and facts.state_class is not None:
        value = "1"
    return value, reason


def builtin_rule(facts: EntityFacts) -> tuple[str, str] | None:
    """(action, reason) of the built-in rules, before usage constraints."""
    has_statistics = facts.state_class is not None
    if _is_noise(facts):
        # excluding would also drop long-term statistics, so keep 1 day for those
        return ("1", "noise_statistics") if has_statistics else (EXCLUDED, "noise")
    kind = _kind_rule(facts)
    if kind is not None:
        return kind
    if (
        facts.rows
        and facts.rows_24h >= ATTR_ONLY_PER_DAY
        and facts.attr_only / facts.rows >= ATTR_ONLY_SHARE
    ):
        return ("3", "attribute_updates") if has_statistics else ("1", "attribute_updates")
    if facts.est_state_bytes and attribute_share(facts) >= ATTRIBUTE_SHARE:
        return ("3", "attributes") if has_statistics else ("1", "attributes")
    if facts.rows_24h >= FREQUENT_PER_DAY:
        return ("3", "statistics_kept") if has_statistics else ("3", "frequent")
    return None


def _conflict(facts: EntityFacts, usage: EntityUsage | None) -> tuple[str, str] | None:
    """A current setting that breaks something -> the setting to go back to."""
    if usage is None or facts.current == "default":
        return None
    if usage.history_readers:
        return "default", "conflict_history_reader"
    if usage.outside_reads:
        return "default", "conflict_outside"
    if facts.current == EXCLUDED and usage.energy:
        return "3", "conflict_energy"
    min_days = usage.min_days
    if min_days and (_days(facts.current) or 0) < min_days:
        fitting = [t for t in ("1", "3", "7") if int(t) >= min_days]
        return (fitting[0] if fitting else "default"), "conflict_dashboard"
    return None


class Advised(TypedDict):
    """What to do with one entity's history, and why."""

    # a tier or "excluded"; None: nothing
    action: str | None
    reason: str | None
    # bytes
    saving: int
    # what forbids a shorter time: history_reader, outside or dashboard
    protected: str | None
    # energy, dashboard, automation: what was considered
    notes: list[str]
    # the user said no to this one
    dismissed: NotRequired[bool]
    # the setting now breaks something: the action goes back
    conflict: NotRequired[bool]
    # rule and integration (group_key)
    group: NotRequired[str]
    # worth it only together with the others of its group
    group_member: NotRequired[bool]
    # how its source can be made to send less (SOURCE_HINTS)
    hint: NotRequired[str]


class WhatIf(TypedDict):
    """State history gained or freed with another global retention."""

    days: int
    bytes: int
    rows: int


class Kind(TypedDict):
    """A kind of sensor and its rule."""

    kind: str
    # the built-in rule, and the user's own
    default: str
    value: str | None
    # it has long-term statistics, which are never given up
    statistics_only: bool
    entities: int
    bytes: int
    saving: int
    # new ones get the rule by themselves: since when
    auto: NotRequired[str | None]


def recommend(
    facts: EntityFacts,
    usage: EntityUsage | None,
    *,
    keep_days: int,
    total_bytes: int,
    dismissed: str | None = None,
    group_saving: int = 0,
    policy: Mapping[str, str] | None = None,
    ignore_size: bool = False,
) -> Advised:
    """Recommendation for one entity, including why and what it costs.

    ``group_saving`` is what the same rule saves for all entities of the same
    integration: many small sensors of one kind are worth it together even if
    each alone is not.
    """
    result: Advised = {
        "action": None,
        "reason": None,
        "saving": 0,
        "protected": None,
        "notes": [],
    }
    # kept longer than the standard: nothing reads more by going back to it
    longer = long_days(facts.current) > keep_days
    conflict = None if longer else _conflict(facts, usage)
    if conflict is not None:
        action, reason = conflict
        if dismissed == action:
            result["dismissed"] = True
            return result
        result["action"], result["reason"], result["conflict"] = action, reason, True
        return result
    if usage is not None and usage.history_readers:
        result["protected"] = "history_reader"
        return result
    if usage is not None and usage.outside_history:
        result["protected"] = "outside"
        return result

    threshold = max(MIN_BYTES, total_bytes * MIN_SHARE)
    rule = base_rule(facts, policy)
    if rule is None:
        return result
    action, reason = rule
    alone = ignore_size or facts.est_state_bytes >= threshold
    if not alone and group_saving < threshold:
        return result
    result["group"] = group_key(facts, reason)
    result["group_member"] = not alone
    if reason in THROTTLE_REASONS and facts.rows_24h >= FAST_PER_DAY:
        result["hint"] = SOURCE_HINTS.get(facts.platform or "", "generic")

    if usage is not None:
        if action == EXCLUDED and usage.energy:
            action, reason = "3", "energy"
            result["notes"].append("energy")
        min_days = usage.min_days
        if min_days and (action == EXCLUDED or (_days(action) or 0) < min_days):
            result["notes"].append("dashboard")
            fitting = [t for t in ("1", "3", "7") if int(t) >= min_days]
            if not fitting:
                result["protected"] = "dashboard"
                return result
            action = fitting[0]
        if usage.automations or usage.scripts:
            result["notes"].append("automation")

    if (_days(action) or 0) >= keep_days and action != EXCLUDED:
        return result  # would not shorten anything
    if long_days(facts.current) or strictness(facts.current) >= strictness(action):
        return result  # kept longer on purpose, or already at least as strict
    if dismissed == action:
        result["dismissed"] = True
        return result

    result["action"], result["reason"] = action, reason
    result["saving"] = saving(facts, action)
    return result


def group_key(facts: EntityFacts, reason: str) -> str:
    """Rule and integration: the unit that is judged and shown together."""
    return f"{reason}:{facts.platform or facts.domain}"


def group_savings(
    all_facts: list[EntityFacts], policy: Mapping[str, str] | None = None
) -> dict[str, int]:
    """What each rule would save per integration, before usage constraints."""
    totals: dict[str, int] = {}
    for facts in all_facts:
        rule = base_rule(facts, policy)
        if rule is None:
            continue
        action, reason = rule
        key = group_key(facts, reason)
        totals[key] = totals.get(key, 0) + saving(facts, action)
    return totals


def retention_whatif(
    entities: Mapping[str, EntityInfo],
    *,
    keep_days: int,
    days: int,
    tiers: Mapping[str, str],
    excluded: set[str] | frozenset[str] = frozenset(),
) -> WhatIf:
    """Bytes of state history gained (+) or freed (-) with another global retention.

    Each entity keeps min(its own tier, global days). The rows it would keep
    are estimated from its current rows and its rows per day; history that
    does not exist yet grows at its average rate. Statistics and events are not
    included.
    """
    delta = 0
    rows_delta = 0.0
    for entity_id, info in entities.items():
        if entity_id in excluded:
            continue
        rows = int(info.get("rows") or 0)
        per_day = estimate.rate(info)
        size = estimate.state_bytes(info)
        if not rows or not size:
            continue
        own = _days(tiers.get(entity_id, ""))
        longer = (
            own is not None and own > keep_days
        )  # kept longer than the standard, whatever it is
        now_window = keep_days if own is None else own if longer else min(own, keep_days)
        new_window = days if own is None else own if longer else min(own, days)
        if new_window == now_window:
            continue
        if new_window < now_window:
            kept = rows * estimate.kept_share(info, new_window)
        else:
            kept = rows + per_day * (new_window - now_window)
        rows_delta += kept - rows
        delta += int(size / rows * (kept - rows))
    return {"days": days, "bytes": delta, "rows": int(rows_delta)}


def kind_summary(
    all_facts: list[EntityFacts], policy: Mapping[str, str] | None = None
) -> list[Kind]:
    """Per kind: how many entities match and what the current rule would save.

    The saving ignores usage constraints and current settings; it shows the
    size of the kind, the inbox shows what is actually recommended.
    """
    counts = dict.fromkeys(KINDS, 0)
    sizes = dict.fromkeys(KINDS, 0)
    savings = dict.fromkeys(KINDS, 0)
    for facts in all_facts:
        rule = builtin_rule(facts)
        if rule is None:
            continue
        kind = REASON_KIND[rule[1]]
        counts[kind] += 1
        sizes[kind] += facts.est_state_bytes
        effective = base_rule(facts, policy)
        if effective is not None and strictness(facts.current) < strictness(effective[0]):
            savings[kind] += saving(facts, effective[0])
    return [
        {
            "kind": kind,
            "default": KIND_DEFAULTS[kind],
            "value": (policy or {}).get(kind),
            "statistics_only": kind in KINDS_WITH_STATISTICS,
            "entities": counts[kind],
            "bytes": sizes[kind],
            "saving": savings[kind],
        }
        for kind in KINDS
    ]


def mark_top(sizes: dict[str, int]) -> set[str]:
    """Largest entities that together make up TOP_SHARE of the total."""
    total = sum(sizes.values())
    if total <= 0:
        return set()
    top: set[str] = set()
    running = 0
    for entity_id, size in sorted(sizes.items(), key=lambda kv: kv[1], reverse=True):
        if running >= total * TOP_SHARE or size <= 0:
            break
        top.add(entity_id)
        running += size
    return top
