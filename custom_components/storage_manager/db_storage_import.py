"""Taking over DB Storage Manager's rules, each judged first.

DB Storage Manager keeps a retention in days per entity and limits for
long-term statistics in months, in Home Assistant's storage folder. Storage
Manager knows the tiers 1, 3 and 7 days: a rule is rounded up to the next
tier, so never less stays than before. A rule longer than 7 days, or one that
keeps at least as long as the standard, has no tier and is left out.

The import itself deletes nothing and sets no tier: it hands the chosen tiers
to the panel, which puts them into its draft and shows the usual preview of
what goes (count, size, backup, Undo) before anything is applied. The
statistics limits are stored and apply only once confirmed on the Rules page.
The foreign files are read as plain JSON: only values DB Storage Manager
itself writes are taken (days 1 to 3650, months above 0), anything else is
left out.
"""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import TYPE_CHECKING, Any, TypedDict

from .const import RETENTION_TIERS, TIER_DEFAULT
from .statistics_age import STATS_KEEP_MONTHS

if TYPE_CHECKING:
    from .coordinator import StorageCoordinator
    from .usage import EntityUsage

SOURCE = "db_storage_manager"
RETENTION_STORE = "db_storage_manager.retention"
SETTINGS_STORE = "db_storage_manager.settings"
# the tiers a rule in days can go to, shortest first
DAY_TIERS = sorted((days, tier) for tier, days in RETENTION_TIERS.items() if days > 0)
# what DB Storage Manager itself accepts
MAX_DAYS = 3650

_LOGGER = logging.getLogger(__name__)


class Rule(TypedDict):
    """A rule of DB Storage Manager and the tier it would get (see async_preview)."""

    entity_id: str
    days: int
    tier: str | None
    # take, keep, unknown, longer, own or gone
    group: str
    reasons: list[str]


class Limits(TypedDict):
    """Its limits for long-term statistics."""

    stats_months: int | None
    energy_months: int | None
    # Storage Manager's own limits are not overwritten
    own: bool


class Preview(TypedDict):
    """The rules and limits found."""

    items: list[Rule]
    statistics: Limits
    keep_days: int


class Imported(TypedDict):
    """The tiers for the panel's draft."""

    # entity -> tier
    retention: dict[str, str]
    imported: int
    # the limits were stored
    statistics: bool


def _whole(value: Any) -> int | None:
    """A whole number as DB Storage Manager writes it (not a bool, not text)."""
    return value if isinstance(value, int) and not isinstance(value, bool) else None


def read_store(config_dir: str, key: str) -> dict[str, Any]:
    """The data of a file in Home Assistant's storage folder; {} when missing or unreadable (blocking)."""
    path = Path(config_dir) / ".storage" / key
    try:
        stored = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {}
    except (OSError, ValueError) as err:
        _LOGGER.debug("Could not read %s: %s", path, err)
        return {}
    data = stored.get("data") if isinstance(stored, dict) else None
    return data if isinstance(data, dict) else {}


def tier_for(days: int) -> str | None:
    """The shortest tier that keeps at least ``days`` (None: no tier is that long)."""
    return next((tier for limit, tier in DAY_TIERS if limit >= days), None)


def months_for(months: Any) -> int | None:
    """The shortest statistics limit that keeps at least ``months`` (None: no limit)."""
    months = _whole(months)
    if months is None or months <= 0:
        return None
    return next((m for m in STATS_KEEP_MONTHS if m >= months), None)


class DbStorageImport:
    """Preview and import of DB Storage Manager's rules."""

    def __init__(self, coordinator: StorageCoordinator) -> None:
        """Keep the coordinator: data, store and hass come from it."""
        self._c = coordinator

    def installed(self) -> bool:
        """Whether DB Storage Manager is set up (the banner shows then)."""
        return bool(self._c.hass.config_entries.async_entries(SOURCE))

    async def _stored(self) -> tuple[dict[str, int], dict[str, Any]]:
        hass = self._c.hass
        retention = await hass.async_add_executor_job(
            read_store, hass.config.config_dir, RETENTION_STORE
        )
        settings = await hass.async_add_executor_job(
            read_store, hass.config.config_dir, SETTINGS_STORE
        )
        found = retention.get("rules")
        rules: dict[str, int] = {}
        for entity_id, value in (found if isinstance(found, dict) else {}).items():
            days = _whole(value)
            if isinstance(entity_id, str) and days is not None and 0 < days <= MAX_DAYS:
                rules[entity_id] = days
        return rules, settings

    @staticmethod
    def _reasons(used: EntityUsage, tier: str) -> list[str]:
        """Why this tier is too short: what reads the history longer (known use only).

        The same use that keeps a rule per device or integration away
        (group_rules.protects): a card showing more days, a history helper.
        """
        return [
            reason
            for reason, applies in (
                ("history", used.min_days > RETENTION_TIERS[tier]),
                ("helper", bool(used.history_readers)),
                ("outside", used.outside_history),
            )
            if applies
        ]

    async def async_preview(self) -> Preview:
        """DB Storage Manager's rules, each with the tier it would get and a group.

        ``take``: nothing speaks against it (ticked). ``keep``: something reads
        the history longer than the tier keeps (unticked, with the reasons).
        ``unknown``: the use cannot be read now (ticked, no recommendation).
        ``longer``: no tier keeps this long, or the standard keeps no longer;
        left out. ``own``: Storage Manager has a setting of its own for it;
        left out. ``gone``: no such entity any more.
        """
        rules, settings = await self._stored()
        known = self._c.known_entities()
        keep_days = self._c.standard_days()
        data = self._c.store.data
        candidates = {
            e
            for e, days in rules.items()
            if e in known and self._c.tier_of(e) == TIER_DEFAULT and e not in data.excluded
        }
        usage = await self._c.async_usage(candidates) if candidates else {}
        items: list[Rule] = []
        for entity_id, days in sorted(rules.items()):
            tier = tier_for(days)
            reasons: list[str] = []
            if entity_id not in known:
                group = "gone"
            elif self._c.tier_of(entity_id) != TIER_DEFAULT or entity_id in data.excluded:
                group = "own"
            elif tier is None or RETENTION_TIERS[tier] >= keep_days:
                group, tier = "longer", None
            elif (used := usage.get(entity_id)) is not None and (
                reasons := self._reasons(used, tier)
            ):
                group = "keep"
            elif used is not None and used.unknown:
                group = "unknown"
            else:
                group = "take"
            items.append(
                {
                    "entity_id": entity_id,
                    "days": days,
                    "tier": tier,
                    "group": group,
                    "reasons": reasons,
                }
            )
        stats: Limits = {
            "stats_months": months_for(settings.get("stats_keep_months")),
            "energy_months": months_for(settings.get("energy_stats_keep_months")),
            "own": data.stats_keep_months is not None or data.energy_stats_keep_months is not None,
        }
        return {"items": items, "statistics": stats, "keep_days": keep_days}

    async def async_import(self, entity_ids: list[str], statistics: bool) -> Imported:
        """The chosen rules as tiers for the panel's draft, and the statistics limits stored.

        No tier is set here and nothing is deleted: the panel applies the tiers
        through its usual preview (count, backup, Undo). The notice goes when
        that apply has run (migration_seen), or here when no tier was chosen.
        """
        preview = await self.async_preview()
        wanted = set(entity_ids)
        retention = {
            i["entity_id"]: i["tier"]
            for i in preview["items"]
            if i["entity_id"] in wanted and i["group"] in ("take", "keep", "unknown") and i["tier"]
        }
        stats = preview["statistics"]
        limits = (
            statistics
            and not stats["own"]
            and (stats["stats_months"] is not None or stats["energy_months"] is not None)
        )
        data = self._c.store.data
        if limits:
            self._c.set_statistics_retention(stats["stats_months"], stats["energy_months"])
            # limits applied once and switched off later would count as confirmed
            # again: imported ones wait for their own confirmation
            data.stats_limits_applied = None
        if not retention:
            self._c.mark_migration_seen(SOURCE)
        self._c.store.schedule_save()
        return {"retention": retention, "imported": len(retention), "statistics": bool(limits)}
