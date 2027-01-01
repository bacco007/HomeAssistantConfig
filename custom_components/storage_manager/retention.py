"""Retention per entity and the recorder changes: preview, apply and the scheduled runs."""

from __future__ import annotations

from collections.abc import Callable, Iterable
import logging
import time
from typing import TYPE_CHECKING, Any, NotRequired, TypedDict

from homeassistant.exceptions import HomeAssistantError

from . import (
    database,
    estimate,
    safety,
    undo,
)
from .const import (
    CONF_TARGETED_BACKUP,
    TIER_DEFAULT,
    TIER_DROP,
    TIER_EXCLUDED,
    TIER_STANDARD,
    is_tier,
    long_days,
    tier_days,
)
from .errors import raise_if_busy
from .store import is_damaged
from .targets import (
    LOG_IDS_MAX,
    UNDO_CUTOFF_MARGIN,
)

if TYPE_CHECKING:
    from .coordinator import StorageCoordinator
    from .influx_archive import Later
    from .recorder_settings import RecorderStatus

_LOGGER = logging.getLogger(__name__)


class Purged(TypedDict):
    """How a purge at once went. ``blocked``: nothing was changed, and why."""

    blocked: safety.Blocked | None
    backup: safety.Copy | None
    undo: undo.Saved | None
    # rough bytes it frees
    estimate: int
    # Home Assistant goes on with these by itself
    rows_left: NotRequired[int]


class Applied(TypedDict):
    """How applying a draft went."""

    restart_required: bool
    # the packages line is not in configuration.yaml
    packages_missing: bool
    blocked: safety.Blocked | None
    backup: safety.Copy | None
    undo: undo.Saved | None
    rows_left: NotRequired[int]
    # left out when it was blocked
    status: NotRequired[RecorderStatus]


class Imported(Applied):
    """How taking over GUI Recorder's exclusions went."""

    imported: int


class DraftPreview(TypedDict):
    """What applying a draft deletes right away."""

    # entities whose own setting comes before a rule
    overrides: list[str]
    # how many lose rows at once, and which: named in the confirmation
    entities: int
    entity_ids: list[str]
    bytes: int
    # archived: deleted at night, once InfluxDB has every value
    archived: Later | None
    # what entities kept longer than the standard add over time
    grows: int
    # None: nothing to delete
    safety: safety.ChainPlan | None


class Retention:
    """Retention per entity and the recorder changes: preview, apply and the scheduled runs."""

    def __init__(self, coordinator: StorageCoordinator) -> None:
        """Keep the coordinator: hass, store and the shared data come from it."""
        self._c = coordinator

    async def _check_tiers(self, tiers: Iterable[str]) -> None:
        tiers = set(tiers)
        if any(long_days(t) for t in tiers) or self._c.keep_longer.by_hand:
            await self._c.async_refresh_locked()
        for tier in tiers:
            self._check_tier(tier)

    def _check_tier(self, tier: str) -> None:
        if not is_tier(tier):
            raise HomeAssistantError(f"Unknown tier {tier}")
        if long_days(tier) > self._c.standard_days() and (
            reason := self._c.keep_longer.unavailable()
        ):
            raise HomeAssistantError(f"keep_longer_{reason}")

    async def async_apply_recorder_changes(
        self,
        *,
        retention: dict[str, str] | None = None,
        excluded: dict[str, bool] | None = None,
        purge_now: bool = True,
        skip_backup: bool = False,
        log_action: str = "recorder_changes",
        log_details: dict[str, Any] | None = None,
        expect: list[str] | None = None,
    ) -> Applied:
        """Apply a draft from the panel or an action call.

        ``expect``: the entities the confirmed preview named. Only those are
        purged at once; one whose protection changed since follows with the
        nightly run, like a rule per device or integration.

        What an entity keeps less of afterwards (its own tier, an exclusion,
        or a rule it falls back to) is deleted right away, after the safety
        chain; when the chain stops, nothing is changed and ``blocked`` says
        why. With ``purge_now`` off the settings are saved as they are and the
        scheduled runs delete later (the action's explicit choice).
        """
        data = self._c.store.data
        retention = retention or {}
        excluded = excluded or {}
        await self._check_tiers(retention.values())
        if purge_now:
            raise_if_busy(self._c.lock)
        # what the entities had before: undo puts it back, or the next
        # retention run deletes the restored rows again
        previous_tiers = {e: self.tier_of(e) for e in retention}
        previous_excluded = {e: e in data.excluded for e in excluded}

        def save() -> None:
            for entity_id, tier in retention.items():
                self.set_tier(entity_id, tier, settle=False)
            self.settled()
            new_excluded = set(data.excluded)
            for entity_id, flag in excluded.items():
                (new_excluded.add if flag else new_excluded.discard)(entity_id)
            data.excluded = sorted(new_excluded)
            self._c.store.schedule_save()

        result: Applied = {
            "restart_required": False,
            "packages_missing": False,
            "blocked": None,
            "backup": None,
            "undo": None,
        }
        by_tier: dict[int, list[str]] = {}
        if purge_now:
            by_tier = await self._shortened(retention, excluded)
            if expect is not None:
                named = set(expect)
                by_tier = {
                    days: kept
                    for days, ids in by_tier.items()
                    if (kept := [e for e in ids if e in named])
                }
        purged = {e for ids in by_tier.values() for e in ids}
        purge = await self.async_purge_now(
            by_tier,
            apply=save,
            action="purge_entities",
            details=dict(log_details or {}),
            revert={
                "retention": {
                    e: [previous_tiers[e], tier]
                    for e, tier in retention.items()
                    if e in purged and previous_tiers[e] != tier
                },
                "excluded": {
                    e: [previous_excluded[e], flag]
                    for e, flag in excluded.items()
                    if e in purged and previous_excluded[e] != flag
                },
            },
            skip_backup=skip_backup,
        )
        result["blocked"] = purge["blocked"]
        result["backup"] = purge["backup"]
        result["undo"] = purge["undo"]
        if purge.get("rows_left"):
            result["rows_left"] = purge["rows_left"]
        changed = len(retention) + len(excluded)
        if purge["blocked"]:
            self._c.store.log(
                "recorder_changes", 0, {"entities": changed, "blocked": purge["blocked"]["reason"]}
            )
            return result
        if not await self._c.async_sync_package():
            result["packages_missing"] = True
        if changed and not by_tier:
            self._c.store.log(log_action, 0, {"entities": changed, **(log_details or {})})
        for entity_id in [*retention, *excluded]:
            self._c.store.data.dismissed.pop(entity_id, None)
        self._c.invalidate_usage()

        status = self._c.recorder_status()
        result["restart_required"] = status["restart_required"]
        result["status"] = status
        self._c.invalidate("files")
        await self._c.async_refresh()
        return result

    async def _shortened(
        self, retention: dict[str, str], excluded: dict[str, bool]
    ) -> dict[int, list[str]]:
        """Days kept -> entities that keep less after these changes than now."""
        rules = self._c.group_rules
        after = rules.settings().with_entities(retention, excluded)
        return await rules.async_shortened(after, {*retention, *excluded})

    def tier_of(self, entity_id: str) -> str:
        """The entity's own setting: a tier, "standard" against a rule, or "default"."""
        data = self._c.store.data
        if entity_id in data.retention:
            return data.retention[entity_id]
        return TIER_STANDARD if entity_id in data.group_optout else TIER_DEFAULT

    def set_tier(self, entity_id: str, tier: str, *, settle: bool = True) -> None:
        """Store an entity's own setting (no purge, no save).

        For many at once: ``settle=False``, and ``settled`` after the last.
        """
        data = self._c.store.data
        optout = set(data.group_optout)
        optout.discard(entity_id)
        data.retention.pop(entity_id, None)
        if tier == TIER_STANDARD:
            optout.add(entity_id)
        elif tier != TIER_DEFAULT:
            data.retention[entity_id] = tier
        data.group_optout = sorted(optout)
        if settle:
            self.settled()

    def settled(self) -> None:
        """What follows from the tiers: the number of days, and what a rename has to find."""
        self._c.influx.archive.settle()
        self._c.keep_longer.note()
        self._c.renames.remember()

    def estimate_purge(self, by_tier: dict[int, list[str]]) -> int:
        """Rough bytes freed when purging entities down to keep_days."""
        return self._estimate_purge(by_tier)

    async def async_purge_now(
        self,
        by_tier: dict[int, list[str]],
        *,
        apply: Callable[[], None],
        action: str,
        details: dict[str, Any],
        revert: undo.Revert | None = None,
        skip_backup: bool = False,
    ) -> Purged:
        """Change settings and purge what they no longer keep, after the safety chain.

        One lock from the safety chain to the end of the purge: no other run
        deletes in between. ``apply`` saves the settings only once the chain
        passed; when it stops, nothing is changed. The activity gets the entry
        also when the purge fails, and a restart in the middle keeps the Undo
        (it is in the running note).
        """
        by_tier = {k: sorted(set(v)) for k, v in by_tier.items() if v}
        result: Purged = {"blocked": None, "backup": None, "undo": None, "estimate": 0}
        if not by_tier:
            apply()
            return result
        raise_if_busy(self._c.lock)
        expected = self._estimate_purge(by_tier)
        result["estimate"] = expected
        async with self._c.lock:
            try:
                planned = undo.AVAILABLE and bool(self._c.options[CONF_TARGETED_BACKUP])
                chain = await self._c.async_safety(
                    skip_backup=skip_backup or planned, delete_bytes=expected
                )
                if planned:
                    spec = undo.Spec()
                    cutoff = time.time() + UNDO_CUTOFF_MARGIN
                    # the shortest keep wins when an entity is named twice
                    for keep_days, ids in sorted(by_tier.items(), reverse=True):
                        before = None if keep_days == 0 else cutoff - keep_days * 86400
                        spec.states.update(dict.fromkeys(ids, before))
                    result["undo"] = await self._c.undo.async_protect(
                        spec, expected, skip_backup, chain
                    )
                result["backup"] = chain["backup"]
            except safety.SafetyError as err:
                result["blocked"] = {"reason": err.reason, "detail": err.detail}
                return result
            finally:
                self._c.set_busy(None)
            # what waited for its notice until this change: Undo puts the notice back
            cut = {e for ids in by_tier.values() for e in ids}
            waited = {e: seen for e, seen in self._c.keep_longer.waiting().items() if e in cut}
            apply()
            self._c.store.schedule_save()
            info: dict[str, Any] = {
                **details,
                "entities": sum(len(v) for v in by_tier.values()),
                "deleted": {str(k): v[:LOG_IDS_MAX] for k, v in sorted(by_tier.items())},
            }
            if result["backup"]:
                info["backup"] = result["backup"]["name"]
            if result["undo"]:
                info["undo"] = result["undo"]
                if revert:
                    info["revert"] = {**revert, "held": waited} if waited else revert
            await self._c.store.async_mark_running(action, info)
            failure: BaseException | None = None
            try:
                left = 0
                for keep_days, entity_ids in by_tier.items():
                    left += await database.async_purge_entities(self._c.hass, entity_ids, keep_days)
                if left:
                    # Home Assistant goes on by itself: noted, not shown as done
                    info["rows_left"] = left
                    result["rows_left"] = left
                # previewed and cut: a rule that keeps them so needs no notice later
                self._c.group_rules.mark_cut(by_tier)
            except BaseException as err:
                failure = err
                raise
            finally:
                if failure is not None:
                    info["failed"] = str(failure)[:200] or type(failure).__name__
                # note cleared and entry logged together (one with an Undo is
                # written at once); also a purge that failed half way: its Undo
                # must stay reachable
                self._c.store.data.running = None
                self._c.store.log(action, expected, info)
        self._c.adjust_analysis(by_tier)
        self._c.schedule_reanalysis()
        return result

    async def async_apply_preview(
        self, *, retention: dict[str, str], excluded: dict[str, bool]
    ) -> DraftPreview:
        """What applying a draft deletes right away, and the safety chain before it."""
        await self._check_tiers(retention.values())
        rules = self._c.group_rules
        by_tier, archived = await rules.async_shortened_split(
            rules.settings().with_entities(retention, excluded), {*retention, *excluded}
        )
        expected = self._estimate_purge(by_tier)
        entities = sorted({e for ids in by_tier.values() for e in ids})
        planned = undo.AVAILABLE and bool(self._c.options[CONF_TARGETED_BACKUP])
        # an own setting comes before every rule per device or integration
        # (also "Don't record"): the dialog says which ones it sets aside
        reached = self._c.group_rules.resolve(own_too=True)
        own = {
            **{e: t for e, t in retention.items() if t not in (TIER_DEFAULT, TIER_STANDARD)},
            **{e: TIER_EXCLUDED for e, flag in excluded.items() if flag},
        }
        overrides = sorted(e for e, t in own.items() if e in reached and reached[e]["tier"] != t)
        return {
            "overrides": overrides,
            "entities": len(entities),
            "entity_ids": entities,
            "bytes": expected,
            "archived": self._c.influx.archive.later(archived),
            "grows": self._estimate_growth(retention),
            "safety": (
                await self._c.async_safety_plan(delete_bytes=expected, undo=planned)
                if entities
                else None
            ),
        }

    def _estimate_purge(self, by_tier: dict[int, list[str]]) -> int:
        """Rough bytes freed when purging entities down to keep_days."""
        analysis = self._c.store.data.analysis or {}
        entities = analysis.get("entities") or {}
        total = 0
        for keep_days, entity_ids in by_tier.items():
            for entity_id in entity_ids:
                # long-term statistics are not touched by purge_entities
                total += estimate.freed_bytes(entities.get(entity_id) or {}, keep_days)
        return total

    def _estimate_growth(self, retention: dict[str, str]) -> int:
        """Rough bytes that come on top once the longer times have passed."""
        entities = (self._c.store.data.analysis or {}).get("entities") or {}
        standard, now = self._c.standard_days(), self._c.keep_longer.days()
        added = {
            entity_id: long_days(tier) - max(standard, now.get(entity_id, 0))
            for entity_id, tier in retention.items()
        }
        return sum(
            estimate.grown_bytes(entities.get(entity_id) or {}, days)
            for entity_id, days in added.items()
            if days > 0
        )

    async def async_run_retention(self, *, include_drop: bool, include_daily: bool) -> int:
        """Enforce retention tiers (called by the scheduler); returns the entities purged.

        The nightly run also brings the exclusions of "don't record" rules up
        to date (a device's new entity), for the recorder's next restart.
        """
        data = self._c.store.data
        if include_daily and (data.group_rules or data.rule_excluded):
            try:
                await self._c.async_sync_package(automatic=True)
            except Exception:  # noqa: BLE001 - the retention still runs
                _LOGGER.warning("The package file could not be brought up to date", exc_info=True)
        return await self._async_run_retention(
            include_drop=include_drop, include_daily=include_daily
        )

    async def _async_run_retention(self, *, include_drop: bool, include_daily: bool) -> int:
        if is_damaged(self._c.store.data.integrity):
            _LOGGER.warning("Retention skipped: the database failed its integrity check")
            return 0
        # one deletion at a time: a cleanup that runs now finishes first; the
        # tiers are worked out once it is our turn (a rule removed meanwhile counts)
        async with self._c.lock:
            rules = self._c.store.data.group_rules.values()
            try:
                # rules per device and integration reach what has no rule of its own;
                # the hourly run needs them only for "last hour only" (no usage scan else)
                enforced = (
                    await self._c.group_rules.async_due()
                    if (include_daily or TIER_DROP in rules) and self._c.rules_ready()
                    else {}
                )
            except Exception:  # noqa: BLE001 - the own tiers still apply
                _LOGGER.warning(
                    "Rules per device and integration skipped: their usage could not be read",
                    exc_info=True,
                )
                enforced = {}
            groups: dict[int, list[str]] = {}
            for entity_id, tier in {**enforced, **self._c.store.data.retention}.items():
                keep = tier_days(tier)
                if keep is None:
                    continue
                if tier == TIER_DROP and not include_drop:
                    continue
                if tier != TIER_DROP and not include_daily:
                    continue
                groups.setdefault(keep, []).append(entity_id)
            # archived ones only once InfluxDB has every value (influx_archive.py)
            groups = self._c.influx.archive.hold_back(groups)
            count = sum(len(ids) for ids in groups.values())
            if not count:
                return 0
            details: dict[str, Any] = {"entities": count}

            def write(failed: dict[str, Any]) -> None:
                if include_daily:
                    told = {**details, "by_rule": len(enforced), **failed}
                    self._c.store.log("retention_run", 0, told)
                else:
                    # every hour: one entry a day, with the numbers of the last run
                    self._c.store.log_daily("retention_hourly", 0, 1, last={**details, **failed})

            async with self._c.store.async_scheduled("retention", {"entities": count}, write):
                left = 0
                for keep_days, entity_ids in groups.items():
                    left += await database.async_purge_entities(self._c.hass, entity_ids, keep_days)
                if left:
                    details["rows_left"] = left
        return count
