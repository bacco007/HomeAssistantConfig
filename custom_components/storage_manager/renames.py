"""Rules follow an entity that is renamed.

Everything Storage Manager keeps per entity is keyed by its entity id. When
someone renames an entity in Home Assistant, the old key would turn into an
orphan and the renamed entity would lose its tier, its exclusion or its
switched-off statistics. This module moves those keys to the new id.
"""

from __future__ import annotations

import logging
import time
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from .coordinator import StorageCoordinator

_LOGGER = logging.getLogger(__name__)

RENAMES_KEPT = 500

# stored data that ends up in the package file Storage Manager writes
_IN_PACKAGE = frozenset({"excluded", "rule_excluded", "stats_off", "lean_templates"})


class Renames:
    """Move stored rules from an old entity id to its new one."""

    def __init__(self, coordinator: StorageCoordinator) -> None:
        """Keep the coordinator: data and store come from it."""
        self._c = coordinator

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
        move_item(data.auto_applied, "auto_applied")
        for copy in data.lean_templates.values():
            ids = copy.get("entity_ids") or []
            if old in ids:
                copy["entity_ids"] = [new if item == old else item for item in ids]
                moved.append("lean_copy")

        if not moved:
            return []
        _LOGGER.info("Rules of %s moved to %s: %s", old, new, ", ".join(moved))
        self._c.store.log("rename_followed", 0, {"from": old, "to": new, "kept": moved})
        if _IN_PACKAGE & set(moved):
            # without packages the stored rule still moves; the repair issue
            # for missing packages tells the user, as for any other exclusion
            await self._c.async_sync_package()
        self._c.store.schedule_save()
        self._c.invalidate_usage()
        await self._c.async_request_refresh()
        return moved
