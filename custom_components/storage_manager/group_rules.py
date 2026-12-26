"""Retention rules for a whole device or a whole integration.

A rule gives every entity of a device (or an integration) a retention tier,
also entities that are added later. The most exact rule wins: an entity's own
tier or exclusion first, then its device, then its integration, then the
standard; "standard" set for one entity on purpose keeps it out of every
rule. Usage protection: an entity a dashboard, an automation or a history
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

from dataclasses import dataclass, replace
import logging
from typing import TYPE_CHECKING, Any

from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.recorder import get_instance
from homeassistant.util import dt as dt_util

from . import undo
from .const import (
    CONF_TARGETED_BACKUP,
    RETENTION_TIERS,
    RULE_TIERS,
    TIER_EXCLUDED,
    TIER_STANDARD,
)

if TYPE_CHECKING:
    from .coordinator import StorageCoordinator
    from .usage import EntityUsage

_LOGGER = logging.getLogger(__name__)

DEVICE = "device"
INTEGRATION = "integration"
# a rule that reaches an entity with older history for the first time (or
# keeps it shorter than before) waits this long, with a repair issue, first
NOTICE_SECONDS = 24 * 3600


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
            elif tier in RETENTION_TIERS:
                retention[entity_id] = tier
        out = set(self.excluded)
        for entity_id, flag in excluded.items():
            (out.add if flag else out.discard)(entity_id)
        return replace(self, retention=retention, excluded=frozenset(out), optout=frozenset(optout))


def _split(key: str) -> tuple[str, str]:
    kind, _, ref = key.partition(":")
    if kind not in (DEVICE, INTEGRATION) or not ref:
        raise HomeAssistantError(f"Unknown rule key {key}")
    return kind, ref


def rule_days(tier: str) -> int | None:
    """Days of history a tier keeps ("don't record" keeps none); None for no tier at all."""
    return 0 if tier == TIER_EXCLUDED else RETENTION_TIERS.get(tier)


def protects(used: EntityUsage, tier: str) -> bool:
    """Whether this use keeps a rule of ``tier`` away from the entity (use known).

    History read for longer than the rule keeps, or by a history helper;
    for "don't record" also any history a dashboard shows, the long-term
    statistics the Energy dashboard or a statistics card needs, and an
    entity a custom card of an unknown kind names (it may draw history).
    """
    if used.history_readers or used.min_days > (rule_days(tier) or 0):
        return True
    return tier == TIER_EXCLUDED and (
        used.min_days > 0 or used.needs_statistics or bool(used.custom_cards)
    )


class GroupRules:
    """Rules per device and per integration, and the entities they reach."""

    def __init__(self, coordinator: StorageCoordinator) -> None:
        """Keep the coordinator: hass and the store come from it."""
        self._c = coordinator

    def rules(self) -> dict[str, str]:
        """The rules as stored: ``device:<id>`` or ``integration:<domain>`` -> tier."""
        return dict(self._c.store.data.group_rules)

    def members(self, key: str) -> list[str]:
        """The entities a rule key names, whatever their own tier."""
        kind, ref = _split(key)
        reg = er.async_get(self._c.hass)
        if kind == DEVICE:
            return sorted(e.entity_id for e in er.async_entries_for_device(reg, ref, True))
        return sorted(e.entity_id for e in reg.entities.values() if e.platform == ref)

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
    ) -> dict[str, dict[str, str]]:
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
        out: dict[str, dict[str, str]] = {}
        for entry in er.async_get(self._c.hass).entities.values():
            if entry.entity_id in own:
                continue
            for key in (f"{DEVICE}:{entry.device_id}", f"{INTEGRATION}:{entry.platform}"):
                if key in rules:
                    out[entry.entity_id] = {"tier": rules[key], "rule": key}
                    break
        return out

    def reaching(self) -> dict[str, list[dict[str, str]]]:
        """Entity -> every rule that names it, most exact first (device, then integration).

        The first one applies unless the entity has a setting of its own;
        the others are overridden. Explains "why" in the panel.
        """
        rules = self.settings().rules
        if not rules:
            return {}
        out: dict[str, list[dict[str, str]]] = {}
        for entry in er.async_get(self._c.hass).entities.values():
            found = [
                {"tier": rules[key], "rule": key}
                for key in (f"{DEVICE}:{entry.device_id}", f"{INTEGRATION}:{entry.platform}")
                if key in rules
            ]
            if found:
                out[entry.entity_id] = found
        return out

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
            if protects(used, tier):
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
        days = {e: RETENTION_TIERS[t] for e, t in enforced.items() if t in RETENTION_TIERS}
        if watch is None:
            self._c.store.data.rule_watch = {"seen": days, "pending": {}}
            self._c.store.schedule_save()
            return enforced
        seen: dict[str, int] = watch["seen"]
        pending: dict[str, float] = watch["pending"]
        before = (dict(seen), dict(pending))
        for entity_id in [e for e in seen if e not in days and e not in in_doubt]:
            # no longer reached, or protected by a known use: a later return is new
            # again; while its use is in doubt it keeps what the runs knew
            del seen[entity_id]
        for entity_id in [e for e in pending if e not in days]:
            del pending[entity_id]
        held: set[str] = set()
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
        pending = (watch or {}).get("pending", {})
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
        watch = self._c.store.data.rule_watch or {}
        held = set(watch.get("pending") or {})
        kept_before: dict[str, int] = {
            e: int(d) for e, d in (watch.get("seen") or {}).items() if e in held
        }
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
            if new is not None and (old is None or new < old):
                out.setdefault(new, []).append(entity_id)
        return out

    async def _forecast(self, key: str, after: Settings) -> dict[str, int] | None:
        """State history the rule's members hold for good, without and with the change.

        Per member: bytes per row x rows per day x the days it keeps (the
        effective retention: excluded keeps nothing, then its own tier, then
        an enforced rule, else the recorder's standard). Steady state at
        today's rate of writing; statistics and events are not included.
        None before the first analysis.
        """
        entities = (self._c.store.data.analysis or {}).get("entities") or {}
        if not entities:
            return None
        standard = float(get_instance(self._c.hass).keep_days)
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
            days = RETENTION_TIERS.get(tier)
            if days is None:  # "standard" against rules, or a hand-edited value
                return standard
            return min(days or 1 / 24, standard)

        total_before = total_after = now = 0.0
        for entity_id in self.members(key):
            info = entities.get(entity_id) or {}
            rows = int(info.get("rows") or 0)
            size = int(info.get("est_state_bytes", info.get("est_bytes", 0)) or 0)
            if not rows or not size:
                continue
            per_day_bytes = size / rows * int(info.get("rows_24h") or 0)
            now += size
            total_before += per_day_bytes * window(before, rules_before, entity_id)
            total_after += per_day_bytes * window(after, rules_after, entity_id)
        return {"now": int(now), "before": int(total_before), "after": int(total_after)}

    def _reached(self, key: str, tier: str | None) -> tuple[list[str], list[str]]:
        """Members a rule would govern, and those with something more exact."""
        data = self._c.store.data
        rules = data.group_rules
        reg = er.async_get(self._c.hass)
        kind, _ = _split(key)
        governed: list[str] = []
        own: list[str] = []
        for entity_id in self.members(key):
            entry = reg.async_get(entity_id)
            more_exact = (
                entity_id in data.retention
                or entity_id in data.excluded
                or entity_id in data.group_optout
                or (
                    kind == INTEGRATION
                    and entry is not None
                    and f"{DEVICE}:{entry.device_id}" in rules
                )
            )
            (own if more_exact else governed).append(entity_id)
        return governed, own

    async def async_preview(self, key: str, tier: str | None) -> dict[str, Any]:
        """What a rule would reach and delete now: members, the more exact, the protected."""
        self._check(key, tier)
        governed, own = self._reached(key, tier)
        protected: set[str] = set()
        waiting: set[str] = set()
        cut: list[str] = []
        if tier is not None:
            protected, waiting = await self._judge(dict.fromkeys(governed, tier))
            cut = [e for e in governed if e not in protected]
        # what keeps less afterwards: also members that fall back to a shorter rule
        by_tier = await self.async_shortened(
            self.settings().with_rule(key, tier), set(self.members(key))
        )
        return {
            "key": key,
            "tier": tier,
            "forecast": await self._forecast(key, self.settings().with_rule(key, tier)),
            "entities": len(cut),
            "deletes": sum(len(v) for v in by_tier.values()),
            "own": own,
            "protected": sorted(protected - waiting),
            "waiting": sorted(waiting),
            "bytes": self._c.estimate_purge(by_tier) if by_tier else 0,
            "by_tier": {str(k): v for k, v in by_tier.items()},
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
                if protects(used, TIER_EXCLUDED):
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
    ) -> dict[str, Any]:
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
        if expect is not None:
            shown = set(expect)
            by_tier = {
                k: kept for k, v in by_tier.items() if (kept := [e for e in v if e in shown])
            }

        def save() -> None:
            if tier is None:
                rules.pop(key, None)
            else:
                rules[key] = tier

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
        self._c.store.schedule_save()
        self._c.invalidate_usage()
        await self._c.async_refresh()
        return {**preview, "blocked": None, "undo": purge.get("undo"), "rules": self.rules()}

    def forget_device(self, device_id: str) -> bool:
        """A removed device takes its rule with it (a re-paired one is a new device)."""
        key = f"{DEVICE}:{device_id}"
        rules = self._c.store.data.group_rules
        if key not in rules:
            return False
        tier = rules.pop(key)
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
        if tier not in RULE_TIERS:
            raise HomeAssistantError(f"Unknown tier {tier}")
        if tier == TIER_EXCLUDED and not self._c.packages.available:
            raise HomeAssistantError("Not recording needs the packages folder")
        if kind == DEVICE and dr.async_get(self._c.hass).async_get(ref) is None:
            raise HomeAssistantError(f"Unknown device {ref}")
        if kind == INTEGRATION and not any(
            e.platform == ref for e in er.async_get(self._c.hass).entities.values()
        ):
            raise HomeAssistantError(f"Unknown integration {ref}")
