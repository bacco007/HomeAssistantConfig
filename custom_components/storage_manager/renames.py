"""Rules follow an entity that is renamed.

Everything Storage Manager keeps per entity is keyed by its entity id. When
someone renames an entity in Home Assistant, the old key would turn into an
orphan and the renamed entity would lose its tier, its exclusion or its
switched-off statistics. This module moves those keys to the new id.
"""

from __future__ import annotations

from datetime import timedelta
import logging
import time
from typing import TYPE_CHECKING, Any

from homeassistant.helpers import entity_registry as er

from .const import long_days, tier_days

if TYPE_CHECKING:
    from .coordinator import StorageCoordinator

_LOGGER = logging.getLogger(__name__)

RENAMES_KEPT = 500

# the registry stamps both times of a new entity one after the other
_UNCHANGED = timedelta(milliseconds=5)

# stored data that ends up in the package file Storage Manager writes
_IN_PACKAGE = frozenset({"excluded", "rule_excluded", "stats_off", "lean_templates"})


class Renames:
    """Move stored rules from an old entity id to its new one."""

    def __init__(self, coordinator: StorageCoordinator) -> None:
        """Keep the coordinator: data and store come from it."""
        self._c = coordinator
        # until the start looked for renames, the notes of the last run count:
        # an interrupted Undo puts its settings back before that
        self._caught_up = False
        # renames the start could not follow: the next one tries them again
        self._failed: dict[str, str] = {}

    def _shortens(self, tier: Any) -> bool:
        """Whether a tier keeps no more than the standard: it can only cost history."""
        days = tier_days(tier)
        return days is not None and days <= self._c.standard_days()

    async def async_follow(self, old: str, new: str) -> list[str]:
        """Move everything kept for old to new. Returns what moved."""
        data = self._c.store.data
        moved: list[str] = []

        def move_key(store: dict[str, Any], name: str) -> None:
            # a rule the new id already has wins; the old one stays an orphan
            if old in store and new not in store:
                store[new] = store.pop(old)
                moved.append(name)

        def move_item(items: list[str], name: str) -> None:
            if old in items:
                items[:] = list(dict.fromkeys(new if item == old else item for item in items))
                moved.append(name)

        # Home Assistant gives no id twice: what the new one already has was set
        # for an entity that is gone. A shorter time would delete this entity's
        # history with the next run, without a preview: it goes. What only stops
        # new rows stays, as after swapping a device, and the activity says so
        leftover = data.retention.get(new)
        if leftover is not None and self._shortens(leftover):
            del data.retention[new]
            if new in data.auto_applied:
                data.auto_applied.remove(new)
        else:
            leftover = None
        still = [
            name
            for name, items in (("excluded", data.excluded), ("stats_off", data.stats_off))
            if new in items and old not in items
        ]

        longer = long_days(data.retention.get(old))
        if not self._c.keep_longer.is_longer(data.retention.get(old)):
            longer = 0
        if longer > long_days(data.retention.get(new)):
            # kept longer: that wins over a tier the new id still has. The old id
            # keeps it too: its rows stay there when the new id has rows already.
            # The daily run forgets it once nothing is left (keep_longer.py)
            data.retention[new] = data.retention[old]
            moved.append("retention")
        elif not longer:
            move_key(data.retention, "retention")
        move_key(data.dismissed, "dismissed")
        move_key(data.rate_baselines, "rate_baselines")
        move_key(data.disabled_dead, "disabled_dead")
        move_key(data.seen_off, "seen_off")
        move_key(data.lean_templates, "lean_templates")
        move_item(data.excluded, "excluded")
        move_item(data.group_optout, "group_optout")
        move_item(data.rule_excluded, "rule_excluded")
        # Undo files name the id at their time: rows of a file older than this
        # rename come back under the new id (undo.follow)
        data.renamed.append([old, new, time.time()])
        del data.renamed[:-RENAMES_KEPT]
        self._c.store.schedule_save()
        move_item(data.stats_off, "stats_off")
        # the statistic under the new id may be another sensor's: never swept
        for entity_id in (old, new):
            data.stats_off_sweep.pop(entity_id, None)
        if old in data.stats_forever and new not in data.stats_forever:
            # the old id stays too: its rows do when the new one has statistics
            # already. Forgotten once nothing is left (statistics_age.forget_gone)
            data.stats_forever.append(new)
            moved.append("stats_forever")
        move_item(data.auto_applied, "auto_applied")
        if self._c.influx.follow_rename(old, new):
            moved.append("influx")
        if self._c.keep_longer.follow_rename(old, new):
            moved.append("keep_watch")
        for copy in data.lean_templates.values():
            ids = copy.get("entity_ids") or []
            if old in ids:
                copy["entity_ids"] = [new if item == old else item for item in ids]
                moved.append("lean_copy")

        self.remember()
        if leftover is not None or still:
            details: dict[str, Any] = {"to": new, "still": still}
            if leftover is not None:
                details["dropped"] = leftover
            self._c.store.log("rename_leftover", 0, details)
        if not moved:
            if leftover is not None:
                self._c.invalidate_usage()
                await self._c.async_request_refresh()
            return []
        _LOGGER.info("Rules of %s moved to %s: %s", old, new, ", ".join(moved))
        self._c.store.log("rename_followed", 0, {"from": old, "to": new, "kept": moved})
        if _IN_PACKAGE & set(moved):
            # without packages the stored rule still moves; the repair issue
            # for missing packages tells the user, as for any other exclusion
            await self._c.async_sync_package(automatic=True)
        self._c.store.schedule_save()
        self._c.invalidate_usage()
        await self._c.async_request_refresh()
        return moved

    def remember(self) -> None:
        """Note the registry id of every entity with a rule on its history."""
        if not self._caught_up:
            return
        data = self._c.store.data
        registry = er.async_get(self._c.hass)
        kept = {
            *(e for e, tier in data.retention.items() if long_days(tier)),
            *data.stats_forever,
            *data.influx["entities"],
            *data.influx["added"],
            *data.influx["keep_own"],
            *data.influx["left_out"],
            *data.influx["archive"]["on"],
            *data.influx["archive"]["held"],
            *data.keep_watch["seen"],
        }
        refs = {
            entity_id: entry.id
            for entity_id in sorted(kept)
            if (entry := registry.async_get(entity_id)) is not None
        }
        refs |= {old: ref for old, ref in self._failed.items() if old in kept}
        if refs != data.entity_refs:
            data.entity_refs = refs
            self._c.store.schedule_save()
        # an entity that is gone keeps its registry id: it can come back
        short = {
            entity_id: entry.id
            if (entry := registry.async_get(entity_id)) is not None
            else data.short_refs.get(entity_id, "")
            for entity_id, tier in sorted(data.retention.items())
            if self._shortens(tier)
        }
        if short != data.short_refs:
            data.short_refs = short
            self._c.store.schedule_save()

    def _drop_leftovers(self) -> None:
        """Shorter times whose id another entity took while this was not loaded.

        As in async_follow. An entity unchanged since it was created is a new
        one, not a renamed one: the rule stays, as after swapping a device. When
        in doubt the rule goes: that costs space, never history.
        """
        registry = er.async_get(self._c.hass)
        data = self._c.store.data
        for entity_id, ref in list(data.short_refs.items()):
            entry = registry.async_get(entity_id)
            if (
                not self._shortens(data.retention.get(entity_id))
                or entry is None
                or entry.id == ref
                or entry.modified_at - entry.created_at < _UNCHANGED
            ):
                continue
            dropped = data.retention.pop(entity_id)
            if entity_id in data.auto_applied:
                data.auto_applied.remove(entity_id)
            still = [
                name
                for name, items in (("excluded", data.excluded), ("stats_off", data.stats_off))
                if entity_id in items
            ]
            self._c.store.log(
                "rename_leftover", 0, {"to": entity_id, "still": still, "dropped": dropped}
            )
            self._c.store.schedule_save()

    async def async_catch_up(self) -> None:
        """At the start, before any run: renames made while Storage Manager was not loaded."""
        registry = er.async_get(self._c.hass)
        data = self._c.store.data
        self._failed = {}
        self._drop_leftovers()  # first: a rule that moves here below stays
        for old, ref in list(data.entity_refs.items()):
            entry = registry.entities.get_entry(ref)
            if entry is None or entry.entity_id == old:
                continue
            try:
                await self.async_follow(old, entry.entity_id)
            except Exception:  # noqa: BLE001 - logged; the others are followed all the same
                _LOGGER.warning("The rename of %s was not followed", old, exc_info=True)
                self._failed[old] = ref
        for entity_id in list(data.influx["keep_own"]):
            # as in _drop_leftovers; after the renames, which may take the time along
            entry = registry.async_get(entity_id)
            if (
                entry is not None
                and entry.id != data.entity_refs.get(entity_id)
                and entry.modified_at - entry.created_at >= _UNCHANGED
                and (days := self._c.influx.keep.drop_leftover(entity_id)) is not None
            ):
                self._c.store.log(
                    "rename_leftover", 0, {"to": entity_id, "still": [], "influx": days}
                )
                self._c.store.schedule_save()
        self._caught_up = True
        self.remember()
