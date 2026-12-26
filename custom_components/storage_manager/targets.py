"""Cleanup targets and the small rules shared by the coordinator and its services."""

from __future__ import annotations

from enum import StrEnum
from typing import Any


class Target(StrEnum):
    """What a cleanup can do. Values are the names used by actions and the panel."""

    BACKUPS = "backups"
    FILES = "files"
    ORPHANS = "orphans"
    STATISTICS = "statistics"
    PURGE = "purge"
    REPACK = "repack"
    DOCKER = "docker"
    UNUSED_STATISTICS = "unused_statistics"
    EVENTS = "events"
    DEAD = "dead"
    STATISTICS_AGE = "statistics_age"
    UNUSED_ATTRIBUTES = "unused_attributes"


SAFE_CLEAN_TARGETS = (Target.BACKUPS, Target.FILES)
ALL_CLEAN_TARGETS = tuple(Target)
# targets that delete rows from the database and run the safety chain first
DB_DELETE_TARGETS = (
    Target.ORPHANS,
    Target.STATISTICS,
    Target.UNUSED_STATISTICS,
    Target.EVENTS,
    Target.DEAD,
    Target.STATISTICS_AGE,
    Target.PURGE,
    Target.UNUSED_ATTRIBUTES,
)

LOG_IDS_MAX = 200
UNDO_SPACE_MARGIN = 64 * 1024 * 1024
# purge_entities is queued: keep some rows more in the undo file than it deletes
UNDO_CUTOFF_MARGIN = 3600


def chosen(given: list[str] | None, valid: list[str]) -> list[str]:
    """The given ids that are valid, or all valid ones when none are given."""
    if given is None:  # none named: all; an empty list names none
        return list(valid)
    allowed = set(valid)
    return [i for i in given if i in allowed]


def needs_backup(db_targets: list[str], *, purges_nightly: bool = True) -> bool:
    """Outdated rows go anyway in Home Assistant's nightly purge: no backup for
    those. With that purge off they would stay, so they get one too. Attribute
    rows no state uses hold nobody's history: nothing to save."""
    return any(
        t != Target.UNUSED_ATTRIBUTES and (t != Target.PURGE or not purges_nightly)
        for t in db_targets
    )


CHANGE_ACTIONS = (
    "purge_entities",
    "recorder_changes",
    "auto_rules",
    "statistics_on",
)


def changes_database(entry: dict[str, Any]) -> bool:
    """History entries that change what the database holds (markers in the chart)."""
    if entry.get("action") in CHANGE_ACTIONS:
        return True
    if entry.get("action") != "cleanup":
        return False
    targets = set((entry.get("details") or {}).get("targets") or [])
    return bool(targets & {*DB_DELETE_TARGETS, "repack"}) and not (
        (entry.get("details") or {}).get("blocked")
    )
