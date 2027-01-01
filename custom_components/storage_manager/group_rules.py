"""Retention rules for a whole device, area, kind of sensor or integration.

A rule gives every entity of its group a retention tier, also entities that are
added later. An entity's own tier or exclusion comes first, then its device's
rule. Area, kind of sensor and integration name an entity equally exactly: of
these the one that keeps longest applies. Then the standard; "standard" set for
one entity on purpose keeps it out of every rule. Rules for an area or a kind of
sensor only ever keep longer than the standard, so they never cut anything: with
a higher standard they simply do not count.

A group is what the registries say (``sensor_class``, the area of the entity or
of its device), never the state: that is missing at a start, and a rule that
does not reach an entity for a moment would cost its history. What a rule stops
keeping longer waits for its notice (keep_longer.py).

Usage protection: an entity a dashboard, an automation or a history
helper (statistics, history_stats, filter) reads for longer than the rule
keeps stays at the standard; when its use cannot be read, it stays too.

Any change of a setting is judged by what it does to each entity's effective
retention (``Settings`` before and after): whatever then keeps less than
before, also because removing a device rule lets a shorter integration rule
apply, is deleted right away, after a preview and the safety chain (saved
first, Undo in the activity); when the chain stops, nothing is changed. After that the
scheduled retention runs enforce it (nightly, and hourly for "only the last
hour"), like the tiers per entity. A removed device takes its rule along.
"""

from __future__ import annotations

from collections.abc import Collection, Mapping
from dataclasses import dataclass, replace
import logging
from typing import TYPE_CHECKING, Any, NotRequired, TypedDict

from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import area_registry as ar
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.recorder import get_instance
from homeassistant.util import dt as dt_util

from . import estimate, safety, undo
from .const import (
    CONF_TARGETED_BACKUP,
    NOTICE_SECONDS,
    TIER_EXCLUDED,
    TIER_STANDARD,
    is_rule_tier,
    long_days,
    tier_days,
)

if TYPE_CHECKING:
    from .coordinator import StorageCoordinator
    from .influx_archive import Later
    from .usage import EntityUsage

_LOGGER = logging.getLogger(__name__)

DEVICE = "device"
AREA = "area"
CLASS = "class"
INTEGRATION = "integration"
KINDS = (DEVICE, AREA, CLASS, INTEGRATION)
# whose device class tells the kind of sensor
CLASS_DOMAINS = ("sensor", "binary_sensor")


class NamedBy(TypedDict):
    """A rule that names an entity."""

    # "device:<id>", "integration:<domain>", ...
    rule: str
    tier: str


class OtherRule(TypedDict):
    """Another rule that names the same entities, and how many."""

    rule: str
    tier: str
    entities: int


class RulePreview(TypedDict):
    """What a rule would reach and delete now, and how setting it went."""

    key: str
    tier: str | None
    forecast: dict[str, int] | None
    # members that keep less under it
    entities: int
    # members that lose rows now, also those that fall back to a shorter rule
    deletes: int
    # members with a setting or a rule of their own
    own: list[str]
    # named by another rule too: one that keeps longer applies, one that keeps less gives way
    longer: list[OtherRule]
    shorter: list[OtherRule]
    # the recorder takes the higher number in at its next start
    restart: bool
    protected: list[str]
    # their use is not known yet
    waiting: list[str]
    bytes: int
    # days kept -> entities; gone once the rule is set
    by_tier: NotRequired[dict[str, list[str]]]
    # deleted at night, once InfluxDB has every value
    archived: Later | None
    # None: nothing to delete
    safety: safety.ChainPlan | None
    # once it is set (or not: then "blocked" says why)
    blocked: NotRequired[safety.Blocked | None]
    undo: NotRequired[undo.Saved | None]
    # all the rules there are now
    rules: NotRequired[dict[str, str]]


@dataclass(frozen=True)
class Settings:
    """The settings that decide an entity's retention, as stored or as a change would leave them."""

    rules: dict[str, str]
    retention: dict[str, str]
    excluded: frozenset[str]
    optout: frozenset[str]

    def own(self) -> set[str]:
        """Entities with a setting of their own: no rule reaches them."""
        return {*self.retention, *self.excluded, *self.optout}

    def with_rule(self, key: str, tier: str | None) -> Settings:
        rules = dict(self.rules)
        if tier is None:
            rules.pop(key, None)
        else:
            rules[key] = tier
        return replace(self, rules=rules)

    def with_entities(self, tiers: dict[str, str], excluded: dict[str, bool]) -> Settings:
        """As ``Retention.set_tier`` and the exclusions would leave them."""
        retention = dict(self.retention)
        optout = set(self.optout)
        for entity_id, tier in tiers.items():
            retention.pop(entity_id, None)
            optout.discard(entity_id)
            if tier == TIER_STANDARD:
                optout.add(entity_id)
            elif tier_days(tier) is not None:
                retention[entity_id] = tier
        out = set(self.excluded)
        for entity_id, flag in excluded.items():
            (out.add if flag else out.discard)(entity_id)
        return replace(self, retention=retention, excluded=frozenset(out), optout=frozenset(optout))


@dataclass(frozen=True)
class _Reached:
    """The members of a rule's group, by what decides how long they stay."""

    governed: list[str]
    own: list[str]
    # by the other rule: one that keeps longer, and one that gives way
    longer: dict[str, list[str]]
    shorter: dict[str, list[str]]


def _split(key: str) -> tuple[str, str]:
    kind, _, ref = key.partition(":")
    if kind not in KINDS or not ref:
        raise HomeAssistantError(f"Unknown rule key {key}")
    return kind, ref


def rule_days(tier: str) -> int | None:
    """Days of history a tier keeps ("don't record" keeps none); None for no tier at all."""
    return 0 if tier == TIER_EXCLUDED else tier_days(tier)


def sensor_class(entry: er.RegistryEntry) -> str | None:
    """The kind of sensor a rule can name: "sensor.temperature", from the registry only."""
    found = entry.device_class or entry.original_device_class
    return f"{entry.domain}.{found}" if found and entry.domain in CLASS_DOMAINS else None


def _less(tier: str) -> tuple[bool, int]:
    """Sort key: the tier that keeps longest first."""
    return tier == TIER_EXCLUDED, -(rule_days(tier) or 0)


def protects(used: EntityUsage, tier: str, standard: int) -> bool:
    """Whether this use keeps a rule of ``tier`` away from the entity (use known).

    Never away from a rule that keeps at least the standard: without it the
    entity would keep less.

    History read for longer than the rule keeps, by a history helper or by a
    program outside Home Assistant;
    for "don't record" also any history a dashboard shows, the long-term
    statistics the Energy dashboard or a statistics card needs, and an
    entity a custom card of an unknown kind names (it may draw history).
    """
    if (rule_days(tier) or 0) >= standard:
        return False
    if used.history_readers or used.outside_history or used.min_days > (rule_days(tier) or 0):
        return True
    return tier == TIER_EXCLUDED and (
        used.min_days > 0 or used.needs_statistics or bool(used.custom_cards)
    )


class GroupRules:
    """Rules per device, area, kind of sensor and integration, and the entities they reach."""

    def __init__(self, coordinator: StorageCoordinator) -> None:
        """Keep the coordinator: hass and the store come from it."""
        self._c = coordinator

    def rules(self) -> dict[str, str]:
        """The rules as stored: ``device:<id>``, ``area:<id>``, ``class:<domain>.<class>`` or
        ``integration:<domain>`` -> tier."""
        return dict(self._c.store.data.group_rules)

    def members(self, key: str) -> list[str]:
        """The entities a rule key names, whatever their own tier."""
        kind, ref = _split(key)
        reg = er.async_get(self._c.hass)
        if kind == DEVICE:
            return sorted(e.entity_id for e in er.async_entries_for_device(reg, ref, True))
        areas = self._areas()
        return sorted(e.entity_id for e in reg.entities.values() if key in self._keys(e, areas))

    def _areas(self) -> dict[str, str]:
        """Device -> its area."""
        # typed as a collection of devices, a mapping by id at run time
        items: Any = dr.async_get(self._c.hass).devices
        devices = items.values() if isinstance(items, Mapping) else items
        return {d.id: d.area_id for d in devices if d.area_id}

    @staticmethod
    def _keys(entry: er.RegistryEntry, areas: dict[str, str]) -> list[str]:
        """Every rule key that names an entity, its device's first."""
        area = entry.area_id or areas.get(entry.device_id or "")
        kind = sensor_class(entry)
        return [
            *([f"{DEVICE}:{entry.device_id}"] if entry.device_id else []),
            *([f"{AREA}:{area}"] if area else []),
            *([f"{CLASS}:{kind}"] if kind else []),
            f"{INTEGRATION}:{entry.platform}",
        ]

    def _ranked(self, rules: dict[str, str]) -> dict[str, list[NamedBy]]:
        """Entity -> the rules that name it, the one that applies first."""
        areas = self._areas() if any(k.startswith(f"{AREA}:") for k in rules) else {}
        standard = self._c.standard_days()
        out: dict[str, list[NamedBy]] = {}
        for entry in er.async_get(self._c.hass).entities.values():
            found: list[NamedBy] = [
                {"tier": rules[key], "rule": key}
                for key in self._keys(entry, areas)
                if key in rules
                and (
                    not key.startswith((f"{AREA}:", f"{CLASS}:"))
                    or long_days(rules[key]) > standard
                )
            ]
            if found:
                # stable: with the same time the area comes before the kind, then the integration
                found.sort(key=lambda r: (not r["rule"].startswith(f"{DEVICE}:"), _less(r["tier"])))
                out[entry.entity_id] = found
        return out

    def settings(self) -> Settings:
        """The settings as stored now."""
        data = self._c.store.data
        return Settings(
            rules=dict(data.group_rules),
            retention=dict(data.retention),
            excluded=frozenset(data.excluded),
            optout=frozenset(data.group_optout),
        )

    def resolve(
        self, *, own_too: bool = False, settings: Settings | None = None
    ) -> dict[str, NamedBy]:
        """Entity -> {"tier", "rule"} for entities a rule reaches and nothing more exact does.

        An entity's own tier, its exclusion, or "standard" set on purpose
        (``group_optout``) is more exact than any rule. ``own_too`` lists
        those as well: the rule that would apply without their own setting.
        """
        view = settings or self.settings()
        rules = view.rules
        if not rules:
            return {}
        own = set() if own_too else view.own()
        return {e: found[0] for e, found in self._ranked(rules).items() if e not in own}

    def reaching(self) -> dict[str, list[NamedBy]]:
        """Entity -> every rule that names it, the one that applies first.

        The first one applies unless the entity has a setting of its own;
        the others are overridden. Explains "why" in the panel.
        """
        rules = self.settings().rules
        return self._ranked(rules) if rules else {}

    async def _protected(self, tiers: dict[str, str], *, strict: bool = False) -> set[str]:
        """Entities a rule must not cut: read for longer, or read by a history helper.

        Read live for every entity (also those the last analysis does not
        know yet). When their use cannot be read, every one counts as
        protected: a rule never cuts what it cannot check.
        """
        protected, _waiting = await self._judge(tiers, strict=strict)
        return protected

    async def _judge(
        self, tiers: dict[str, str], *, strict: bool = False
    ) -> tuple[set[str], set[str]]:
        """The protected entities, and those of them protected only because their use is unknown."""
        standard = self._c.standard_days()
        # one that keeps the standard or longer cuts nothing: nothing to protect from
        tiers = {e: t for e, t in tiers.items() if (rule_days(t) or 0) < standard}
        if not tiers:
            return set(), set()
        try:
            usage = await self._c.async_usage(set(tiers))
        except Exception:  # noqa: BLE001 - unknown use: nothing is cut
            _LOGGER.warning(
                "Usage not readable: rules per device and integration wait", exc_info=True
            )
            # strict: unknown use protects nothing (it may be readable tomorrow)
            return (set(), set()) if strict else (set(tiers), set(tiers))
        protected: set[str] = set()
        waiting: set[str] = set()
        for entity_id, tier in tiers.items():
            used = usage.get(entity_id)
            if used is None or used.unknown:
                # unknown use (a dashboard not readable, far fewer entities
                # used than before) protects for now; strict asks what
                # applies once it can be read, and then the rule may apply
                if not strict:
                    protected.add(entity_id)
                    waiting.add(entity_id)
                continue
            if protects(used, tier, standard):
                protected.add(entity_id)
        return protected, waiting

    async def async_enforced(
        self, settings: Settings | None = None, *, strict: bool = False
    ) -> dict[str, str]:
        """Entity -> tier the retention runs enforce: protected entities left out.

        ``strict``: use that cannot be read now protects nothing, a real
        reader (a dashboard, a history helper) still does.
        """
        resolved = {e: r["tier"] for e, r in self.resolve(settings=settings).items()}
        protected = await self._protected(resolved, strict=strict)
        return {e: t for e, t in resolved.items() if e not in protected}

    async def async_due(self) -> dict[str, str]:
        """What the scheduled runs enforce now: ``async_enforced`` less what waits for its notice.

        A rule that reaches an entity for the first time, or keeps it shorter
        than the last run did, would cut history nobody previewed: a new
        device under an integration rule, a dashboard card that no longer
        protects it, an entity moved to another device. When that entity has
        history older than the rule keeps, the cut waits NOTICE_SECONDS and a
        repair issue names it; the user can keep it at the standard meanwhile.
        Young history (a new entity) is simply let through. The first run after
        an update takes what is enforced as known.
        """
        resolved = {e: r["tier"] for e, r in self.resolve().items()}
        protected, in_doubt = await self._judge(resolved)
        enforced = {e: t for e, t in resolved.items() if e not in protected}
        watch = self._c.store.data.rule_watch
        now = dt_util.utcnow().timestamp()
        # "don't record" is no cut by the runs: the package file excludes it
        # and one that keeps the standard or longer cuts nothing Home Assistant has not
        standard = self._c.standard_days()
        days = {
            e: keep
            for e, t in enforced.items()
            if (keep := tier_days(t)) is not None and keep < standard
        }
        # what a rule no longer keeps longer waits for a notice of its own
        waits = self._c.keep_longer.held()
        if watch is None:
            self._c.store.data.rule_watch = {"seen": days, "pending": {}}
            self._c.store.schedule_save()
            return {e: t for e, t in enforced.items() if e not in waits}
        seen = watch["seen"]
        pending = watch["pending"]
        before = (dict(seen), dict(pending))
        for entity_id in [e for e in seen if e not in days and e not in in_doubt]:
            # no longer reached, or protected by a known use: a later return is new
            # again; while its use is in doubt it keeps what the runs knew
            del seen[entity_id]
        for entity_id in [e for e in pending if e not in days]:
            del pending[entity_id]
        held = set(waits)
        for entity_id, keep in days.items():
            if entity_id in seen and seen[entity_id] <= keep:
                seen[entity_id] = keep
                pending.pop(entity_id, None)  # back to what it kept: nothing new to cut
                continue
            since = pending.get(entity_id)
            if (since is not None and now - since >= NOTICE_SECONDS) or self._young(
                entity_id, keep, now
            ):
                seen[entity_id] = keep
                pending.pop(entity_id, None)
                continue
            if since is None or since > now:  # a clock set back counts afresh
                pending[entity_id] = now
            held.add(entity_id)
        if (seen, pending) != before:
            self._c.store.schedule_save()
        return {e: t for e, t in enforced.items() if e not in held}

    def _young(self, entity_id: str, keep: int, now: float) -> bool:
        """Whether the entity has no history older than ``keep`` days, so a rule cuts nothing new."""
        limit = now - keep * 86400
        info = ((self._c.store.data.analysis or {}).get("entities") or {}).get(entity_id) or {}
        oldest = info.get("oldest")
        if isinstance(oldest, int | float) and not isinstance(oldest, bool):
            return oldest >= limit
        entry = er.async_get(self._c.hass).async_get(entity_id)
        return entry is not None and entry.created_at.timestamp() >= limit

    def mark_cut(self, by_tier: dict[int, list[str]]) -> None:
        """A change the user previewed has cut these entities: no notice for them afterwards."""
        watch = self._c.store.data.rule_watch
        if watch is None:
            return
        for keep, entity_ids in by_tier.items():
            for entity_id in entity_ids:
                watch["seen"][entity_id] = min(keep, watch["seen"].get(entity_id, keep))
                watch["pending"].pop(entity_id, None)

    def waiting(self) -> list[tuple[str, float]]:
        """Entities whose first cut by a rule waits for its notice, with when it was noticed.

        Only those a rule still reaches: one the user set to "standard" (as the
        notice advises) or whose rule went no longer counts, before the next run.
        """
        watch = self._c.store.data.rule_watch
        pending = watch["pending"] if watch else {}
        if not pending:
            return []
        reached = self.resolve()
        return sorted(
            ((e, t) for e, t in pending.items() if e in reached), key=lambda i: (i[1], i[0])
        )

    async def async_shortened(
        self, after: Settings, entities: set[str] | None = None, *, strict: bool = False
    ) -> dict[int, list[str]]:
        """Days kept -> entities that keep less after a change than now.

        Effective retention: excluded keeps nothing, then the own tier, then
        an enforced rule (usage protection applied), else the standard. Only
        a shortening deletes anything; ``entities`` limits the comparison to
        those a change can touch (None: every entity a rule reaches).

        With ``strict`` (use not readable) both sides ignore usage protection.
        That can call a change a lengthening that in fact cuts: undoing 3 -> 1
        days for an entity a 2-day dashboard reads keeps 3 days instead of the
        standard. Accepted: the rule restored is one the user confirmed with a
        preview, the Undo dialog names what goes again, and the rule notice
        (``rule_watch``) usually holds a first or shorter cut for a day.

        Not among them: archived entities. They are cut once InfluxDB has
        every value, not at once (``async_shortened_split``).
        """
        return (await self.async_shortened_split(after, entities, strict=strict))[0]

    async def async_shortened_split(
        self,
        after: Settings,
        entities: set[str] | None = None,
        *,
        strict: bool = False,
        confirms: Collection[str] = (),
    ) -> tuple[dict[int, list[str]], dict[int, list[str]]]:
        """``async_shortened``; and the same for archived entities, which go at night.

        ``confirms``: the entities whose notice this change ends (``KeepLonger.confirm``).
        """
        before = self.settings()
        # both judged the same way: with strict, use that cannot be read now
        # protects nothing on either side
        before_rules = await self.async_enforced(before, strict=strict)
        # a rule's cut that waits for its notice has not cut yet: the entity
        # still keeps what the last run kept (the standard when it was new to
        # the rule). An own setting the change gives it cuts at once, so that
        # one is compared with what it keeps; a rule's tier still waits for
        # the notice and is compared with the rule in force
        watch = self._c.store.data.rule_watch
        held = watch["pending"] if watch else {}
        kept_before = {e: d for e, d in watch["seen"].items() if e in held} if watch else {}
        # strict: use that cannot be read now protects nothing (it would let
        # a shortening through that applies once it can be read again); a
        # dashboard or history helper reading for longer still protects
        after_rules = await self.async_enforced(after, strict=strict)

        def keep(view: Settings, rules: dict[str, str], entity_id: str) -> int | None:
            if entity_id in view.excluded:
                return 0
            tier = view.retention.get(entity_id) or rules.get(entity_id)
            return rule_days(tier) if tier else None

        scope = entities if entities is not None else {*before_rules, *after_rules}
        standard = self._c.standard_days()
        waits = self._c.keep_longer.held()
        archived = self._c.influx.archive.archives
        out: dict[int, list[str]] = {}
        for entity_id in sorted(scope):
            new = keep(after, after_rules, entity_id)
            old = keep(before, before_rules, entity_id)
            # not for an Undo (strict): it puts back a setting confirmed with a
            # preview, compared with the rule in force (see above)
            if (
                not strict
                and entity_id in held
                and entity_id not in before.own()
                and (entity_id in after.retention or entity_id in after.excluded)
            ):
                old = kept_before.get(entity_id)
            if entity_id in waits and (
                entity_id in confirms or entity_id in after.own() or new != old
            ):
                # no rule keeps it longer any more, but it still is kept (keep_longer.held),
                # and this change is the answer that ends it
                old = max(waits[entity_id], old or 0)
            if (
                new is None
                and old is not None
                and old > standard
                and self._c.keep_longer.enforced()
            ):
                new = standard  # back from a longer tier: the rest goes now
            if new is not None and new >= standard and old is None:
                continue  # kept longer than before
            if new is not None and (old is None or new < old):
                if not new and archived(entity_id) and entity_id not in after.own():
                    if after_rules[entity_id] == TIER_EXCLUDED:
                        continue  # nothing new comes; what is there stays its time
                    new = 1  # a rule never takes what is not compared
                out.setdefault(new, []).append(entity_id)
        return self._c.influx.archive.split(out)

    async def _forecast(self, key: str, after: Settings) -> dict[str, int] | None:
        """State history the rule's members hold for good, without and with the change.

        Per member: bytes per row x rows per day x the days it keeps (the
        effective retention: excluded keeps nothing, then its own tier, then
        an enforced rule, else the recorder's standard). Steady state at
        the average rate of writing; statistics and events are not included.
        None before the first analysis.
        """
        entities = (self._c.store.data.analysis or {}).get("entities") or {}
        if not entities:
            return None
        standard = float(self._c.standard_days())
        before = self.settings()
        rules_before = await self.async_enforced(before)
        rules_after = await self.async_enforced(after)

        def window(view: Settings, rules: dict[str, str], entity_id: str) -> float:
            if entity_id in view.excluded:
                return 0.0
            tier = view.retention.get(entity_id) or rules.get(entity_id)
            if tier is None:
                return standard
            # "last hour only" keeps one hour; no tier keeps more than the standard
            if tier == TIER_EXCLUDED:
                return 0.0
            if long_days(tier):
                return float(long_days(tier))
            days = tier_days(tier)
            if days is None:  # "standard" against rules, or a hand-edited value
                return standard
            return min(days or 1 / 24, standard)

        total_before = total_after = now = 0.0
        for entity_id in self.members(key):
            info = entities.get(entity_id) or {}
            rows = int(info.get("rows") or 0)
            size = estimate.state_bytes(info)
            if not rows or not size:
                continue
            per_day_bytes = size / rows * estimate.rate(info)
            now += size
            total_before += per_day_bytes * window(before, rules_before, entity_id)
            total_after += per_day_bytes * window(after, rules_after, entity_id)
        return {"now": int(now), "before": int(total_before), "after": int(total_after)}

    def _reached(self, key: str, tier: str | None) -> _Reached:
        """Members a rule would govern, those with something more exact, and what else names them."""
        view = self.settings()
        rules = view.with_rule(key, tier or view.rules.get(key) or "1").rules
        ranked, exact = self._ranked(rules), view.own()
        found = _Reached([], [], {}, {})
        for entity_id in self.members(key):
            order = ranked.get(entity_id, [])
            first = order[0]["rule"] if order else key
            if entity_id in exact or (first != key and first.startswith(f"{DEVICE}:")):
                found.own.append(entity_id)
            elif first != key:
                found.longer.setdefault(first, []).append(entity_id)
            else:
                found.governed.append(entity_id)
                for other in order[1:2]:
                    found.shorter.setdefault(other["rule"], []).append(entity_id)
        return found

    def _others(self, found: dict[str, list[str]]) -> list[OtherRule]:
        """Other rules that name the same entities, for the preview."""
        rules = self._c.store.data.group_rules
        return [{"rule": k, "tier": rules[k], "entities": len(v)} for k, v in found.items()]

    async def async_preview(self, key: str, tier: str | None) -> RulePreview:
        """What a rule would reach and delete now: members, the more exact, the protected."""
        if long_days(tier) or self._c.keep_longer.by_hand:
            await self._c.async_refresh_locked()
        self._check(key, tier)
        reached = self._reached(key, tier)
        governed, own = reached.governed, reached.own
        protected: set[str] = set()
        waiting: set[str] = set()
        cut: list[str] = []
        if tier is not None:
            protected, waiting = await self._judge(dict.fromkeys(governed, tier))
            cut = [e for e in governed if e not in protected]
        # what keeps less afterwards: also members that fall back to a shorter rule
        members = set(self.members(key))
        by_tier, archived = await self.async_shortened_split(
            self.settings().with_rule(key, tier), members, confirms=members
        )
        return {
            "key": key,
            "tier": tier,
            "forecast": await self._forecast(key, self.settings().with_rule(key, tier)),
            "entities": len(cut),
            "deletes": sum(len(v) for v in by_tier.values()),
            "own": own,
            "longer": self._others(reached.longer),
            "shorter": self._others(reached.shorter),
            "restart": bool(governed)
            and long_days(tier) > int(get_instance(self._c.hass).keep_days),
            "protected": sorted(protected - waiting),
            "waiting": sorted(waiting),
            "bytes": self._c.estimate_purge(by_tier) if by_tier else 0,
            "by_tier": {str(k): v for k, v in by_tier.items()},
            "archived": self._c.influx.archive.later(archived),
            "safety": (
                await self._c.async_safety_plan(
                    delete_bytes=self._c.estimate_purge(by_tier),
                    undo=undo.AVAILABLE and bool(self._c.options[CONF_TARGETED_BACKUP]),
                )
                if by_tier
                else None
            ),
        }

    async def async_refresh_excluded(self, previewed: set[str] | None = None) -> bool:
        """Bring the entities "don't record" rules exclude up to date; True when they changed.

        Sticky while in doubt: an entity stays excluded as long as such a
        rule reaches it and nothing known needs its history; one is added
        only once its use is known and while rules may act (not right after
        a start). So a use that cannot be read for a while does not flip the
        package file (and ask for a restart) back and forth.
        """
        data = self._c.store.data
        current = set(data.rule_excluded)
        view = self.settings()
        reached = {e for e, r in self.resolve(settings=view).items() if r["tier"] == TIER_EXCLUDED}
        if not reached and not current:
            return False
        keep = current & reached
        if reached:
            try:
                usage = await self._c.async_usage(reached)
            except Exception:  # noqa: BLE001 - unknown use: nothing is added or lifted
                _LOGGER.warning('Usage not readable: "don\'t record" rules wait', exc_info=True)
                usage = {}
            ready = self._c.rules_ready()
            for entity_id in reached:
                used = usage.get(entity_id)
                if used is None or used.unknown or used.energy_unknown:
                    continue  # stays as it is: the package file does not flip
                if protects(used, TIER_EXCLUDED, self._c.standard_days()):
                    keep.discard(entity_id)
                elif ready or entity_id in (previewed or set()):
                    # a cut the user previewed: excluded also right after a start
                    keep.add(entity_id)
        # a rule changed while the use was read (the panel, an Undo): only what still applies
        reached_now = {e for e, r in self.resolve().items() if r["tier"] == TIER_EXCLUDED}
        keep &= reached_now
        current = set(data.rule_excluded)
        if keep == current:
            return False
        data.rule_excluded = sorted(keep)
        self._c.store.schedule_save()
        return True

    async def async_set(
        self, key: str, tier: str | None, *, expect: list[str] | None = None
    ) -> RulePreview:
        """Set or remove a rule. What keeps less afterwards is deleted right away, after
        the safety chain (saved first, Undo in the activity); when the chain stops, the
        rule stays as it was.

        ``expect``: what the confirmed preview listed. An entity that joined the
        device since, or lost its protection, is not purged at once: the
        nightly run applies the rule to it as to any later entity.
        """
        preview = await self.async_preview(key, tier)
        rules = self._c.store.data.group_rules
        previous = rules.get(key)
        by_tier = {int(k): v for k, v in preview.pop("by_tier").items()}
        joined: set[str] = set()
        if expect is not None:
            shown = set(expect)
            joined = {e for v in by_tier.values() for e in v} - shown
            by_tier = {
                k: kept for k, v in by_tier.items() if (kept := [e for e in v if e in shown])
            }

        def save() -> None:
            if tier is None:
                rules.pop(key, None)
            else:
                rules[key] = tier
            # previewed, except what joined since
            self._c.keep_longer.confirm(set(self.members(key)) - joined)
            self._c.keep_longer.note()

        details: dict[str, Any] = {
            "key": key,
            "tier": tier,
            "previous": previous,
            "reached": preview["entities"],
        }
        purge = await self._c.async_purge_now(
            by_tier,
            apply=save,
            action="group_rule",
            details=details,
            revert={"group_rules": {key: [previous, tier]}},
        )
        if purge["blocked"]:
            return {**preview, "blocked": purge["blocked"], "rules": self.rules()}
        if previous != tier and not by_tier:
            self._c.store.log("group_rule", 0, {**details, "entities": preview["entities"]})
        if TIER_EXCLUDED in (previous, tier):
            # the package file follows; the recorder takes it in at the next restart
            await self.async_refresh_excluded(set(by_tier.get(0, [])) if tier else None)
            await self._c.async_sync_package()
        elif long_days(previous) or long_days(tier):
            # the recorder's own purge has to leave the longest time alone
            await self._c.async_sync_package()
        self._c.store.schedule_save()
        self._c.invalidate_usage()
        await self._c.async_refresh()
        return {**preview, "blocked": None, "undo": purge["undo"], "rules": self.rules()}

    def forget_device(self, device_id: str) -> bool:
        """A removed device takes its rule with it (a re-paired one is a new device)."""
        key = f"{DEVICE}:{device_id}"
        rules = self._c.store.data.group_rules
        if key not in rules:
            return False
        tier = rules.pop(key)
        self._c.keep_longer.check()  # what it kept longer waits for an answer
        self._c.store.log(
            "group_rule", 0, {"key": key, "tier": None, "previous": tier, "gone": True}
        )
        self._c.store.schedule_save()
        return True

    def _check(self, key: str, tier: str | None) -> None:
        kind, ref = _split(key)
        if tier is None:
            # removing works also when the device or integration is gone
            return
        if not is_rule_tier(tier):
            raise HomeAssistantError(f"Unknown tier {tier}")
        standard = self._c.standard_days()
        if long_days(tier) > standard and (reason := self._c.keep_longer.unavailable()):
            raise HomeAssistantError(f"keep_longer_{reason}")
        if kind in (AREA, CLASS) and long_days(tier) <= standard:
            raise HomeAssistantError("keep_longer_only")
        if kind == AREA and ar.async_get(self._c.hass).async_get_area(ref) is None:
            raise HomeAssistantError(f"Unknown area {ref}")
        if tier == TIER_EXCLUDED and not self._c.packages.available:
            raise HomeAssistantError("Not recording needs the packages folder")
        if kind == DEVICE and dr.async_get(self._c.hass).async_get(ref) is None:
            raise HomeAssistantError(f"Unknown device {ref}")
        if kind == INTEGRATION and not any(
            e.platform == ref for e in er.async_get(self._c.hass).entities.values()
        ):
            raise HomeAssistantError(f"Unknown integration {ref}")
