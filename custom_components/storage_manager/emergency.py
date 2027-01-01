"""The emergency plan, orphans, events and the backup plan as the overview shows them."""

from __future__ import annotations

from collections.abc import Mapping
import time
from typing import TYPE_CHECKING, Any, TypedDict

from homeassistant.util import dt as dt_util

from . import backups as backup_mod
from . import (
    database,
    safety,
    undo,
)
from .analysis_types import EventInfo
from .const import (
    CONF_BACKUP_ROTATION,
    CONF_KEEP_DAILY,
    CONF_KEEP_MONTHLY,
    CONF_KEEP_WEEKLY,
    CONF_REQUIRE_OFFSITE,
    LOGBOOK_EVENT_TYPES,
    ORPHAN_QUIET_HOURS,
    SYSTEM_LOG_EVENT,
    SYSTEM_LOG_MIN_ROWS,
)
from .repack import Plan as RepackPlan
from .store import is_damaged

if TYPE_CHECKING:
    from .coordinator import StorageCoordinator


class Orphans(TypedDict):
    """Recorded entities and statistics whose entity no longer exists."""

    entities: list[str]
    entity_bytes: int
    statistics: list[str]
    statistic_bytes: int


class OrphanSize(TypedDict):
    """The history of an entity that no longer exists."""

    entity_id: str
    bytes: int


class EventSize(TypedDict):
    """The rows of an event type."""

    event_type: str
    rows: int
    bytes: int


class EventType(EventInfo):
    """A recorded event type, and what deleting it would mean."""

    # not recorded any more
    excluded: bool
    # the logbook shows it
    logbook: bool
    deletable: bool


class SystemLog(TypedDict):
    """The events system_log fires for each entry in the log."""

    fire_event: bool
    rows: int
    bytes: int


class Plan(TypedDict):
    """The emergency path (see Emergency.async_emergency_plan)."""

    active: bool
    free: int
    total: int
    # it starts with less free space than this
    below: int
    # and a step needs at least this
    step_floor: int
    files: int
    backups: int
    # what the rotation would free if it were on (it is off by default)
    backups_if_on: int
    rotation: bool
    docker: bool
    orphans: list[OrphanSize]
    orphan_bytes: int
    events: list[EventSize]
    event_bytes: int
    repack: RepackPlan | None
    repack_possible: bool
    # the database is on another machine: nothing here gets free
    server: bool


class Emergency:
    """The emergency plan, orphans, events and the backup plan as the overview shows them."""

    def __init__(self, coordinator: StorageCoordinator) -> None:
        """Keep the coordinator: hass, store and the shared data come from it."""
        self._c = coordinator

    async def async_emergency_plan(self) -> Plan:
        """The emergency path when the disk is nearly full, step by step.

        1. What frees disk space without touching the database: caches and
           logs, local backup copies the rotation may delete, Docker images.
        2. The biggest causes in the database that nothing needs (history of
           deleted entities, event types that are excluded), deleted in small
           steps without a backup. This makes room inside the database, so it
           stops growing; the file itself does not shrink yet.
        3. Repacking gives that room back to the disk, if a method fits.

        Built from the last refresh: the panel asks for it after every update,
        and a refresh here would trigger the next one.
        """
        data = self._c.data
        free = int(data["disk"]["free"])
        analysis = self._c.store.data.analysis or {}
        entities = analysis.get("entities") or {}
        orphans: list[OrphanSize] = [
            {
                "entity_id": e,
                "bytes": int(entities[e].get("est_state_bytes", entities[e].get("est_bytes", 0))),
            }
            for e in self.orphans()["entities"]
        ]
        orphans.sort(key=lambda i: i["bytes"], reverse=True)
        events: list[EventSize] = [
            {
                "event_type": e["event_type"],
                "rows": e["rows"],
                "bytes": int(e.get("est_bytes") or 0),
            }
            for e in self.events_overview()
            if e["excluded"] and e["deletable"]
        ]
        return {
            "active": free < safety.EMERGENCY_BELOW,
            "free": free,
            "total": int(data["disk"]["total"]),
            "below": safety.EMERGENCY_BELOW,
            "step_floor": safety.EMERGENCY_MIN_FREE,
            "files": int(data["reclaimable"]["files"]),
            "backups": int(data["reclaimable"]["backups"]),
            "backups_if_on": data["backups"]["deletable_bytes"],
            "rotation": bool(self._c.options[CONF_BACKUP_ROTATION]),
            "docker": bool(data["is_hassio"]),
            "orphans": orphans,
            "orphan_bytes": sum(i["bytes"] for i in orphans),
            "events": events,
            "event_bytes": sum(i["bytes"] for i in events),
            "repack": data["database"]["repack"],
            "repack_possible": self._c.repack_possible(),
            "server": not await database.async_frees_here(self._c.hass),
        }

    def orphans(self) -> Orphans:
        """Recorded entities / statistics whose entity no longer exists."""
        analysis = self._c.store.data.analysis or {}
        known = self._c.known_entities()
        # one that recorded lately is not taken for gone: an integration that
        # retries its setup (a device offline at the start) has no entity now.
        # Counted back from when the analysis looked, not from now: its
        # "newest" is only as new as the analysis, which may be a day old
        measured = analysis.get("generated_at")
        measured = float(measured) if isinstance(measured, int | float) else time.time()
        # its "newest" values were read from the start of the analysis on
        took = analysis.get("duration_s")
        measured -= float(took) if isinstance(took, int | float) else 0.0
        lately = min(measured, time.time()) - ORPHAN_QUIET_HOURS * 3600

        def quiet(last: Any) -> bool:
            return not isinstance(last, int | float) or last < lately

        # kept on purpose, also after the entity is gone: not offered
        longer = self._c.keep_longer.days()
        forever = set(self._c.store.data.stats_forever)
        entities = analysis.get("entities") or {}
        orphan_entities = sorted(
            e
            for e, info in entities.items()
            if e not in known and e not in longer and quiet(info.get("newest"))
        )
        stats = analysis.get("statistics") or {}
        orphan_stats = sorted(
            s
            for s, info in stats.items()
            if info.get("source") == "recorder"
            # imported under a sensor's id (a meter's old years): never had an entity
            and not info.get("imported")
            and s not in known
            and s not in forever
            and quiet(info.get("last"))
        )
        return {
            "entities": orphan_entities,
            "entity_bytes": sum(
                entities[e].get("est_state_bytes", entities[e].get("est_bytes", 0))
                for e in orphan_entities
            ),
            "statistics": orphan_stats,
            "statistic_bytes": sum(int(stats[s].get("est_bytes") or 0) for s in orphan_stats),
        }

    def backup_plan(
        self,
        backup_list: backup_mod.Listing | None = None,
        options: Mapping[str, Any] | None = None,
        small: Mapping[str, Any] | None = None,
    ) -> list[backup_mod.Planned]:
        """Rotation plan for local backup copies, with other ``options`` for a preview.

        ``small``: other settings of the small backups; switched off, theirs are thinned out too.
        """
        options = {**self._c.options, **(options or {})}
        small = {**self._c.small_backups.settings, **(small or {})}
        if backup_list is None:
            backup_list = self._c.cached_value("backups")
        if not backup_list:
            return []
        return backup_mod.plan_rotation(
            backup_list["backups"],
            keep_daily=int(options[CONF_KEEP_DAILY]),
            keep_weekly=int(options[CONF_KEEP_WEEKLY]),
            keep_monthly=int(options[CONF_KEEP_MONTHLY]),
            require_offsite=bool(options[CONF_REQUIRE_OFFSITE]),
            hold="db_damaged" if self._database_damaged() else None,
            recent=self._backups_before_changes(),
            small_on=bool(small["on"]),
            damaged=backup_list.get("damaged") or (),
            kept=self._c.store.data.kept_backups,
            small_keep=int(small["keep"]),
        )

    def _backups_before_changes(self) -> frozenset[str]:
        """Backups the safety chain made before a change within the Undo window."""
        since = dt_util.utcnow().timestamp() - undo.KEEP_DAYS * 86400
        return frozenset(
            name for name, when in self._c.store.data.change_backups.items() if when >= since
        )

    def _database_damaged(self) -> bool:
        """The last integrity check found damage: older backups may be the healthy copy."""
        return is_damaged(self._c.store.data.integrity)

    def events_overview(self) -> list[EventType]:
        """Recorded event types with what deleting them would mean."""
        events = (self._c.store.data.analysis or {}).get("events") or []
        excluded = set(self._c.store.data.filters.get("event_types", []))
        excluded |= set(((self._c.yaml_filters or {}).get("exclude") or {}).get("event_types", []))
        return [
            {
                **event,
                "excluded": event["event_type"] in excluded,
                "logbook": event["event_type"] in LOGBOOK_EVENT_TYPES,
                "deletable": event["event_type"] not in database.PROTECTED_EVENT_TYPES,
            }
            for event in events
        ]

    def system_log_events(self) -> SystemLog | None:
        """system_log_event rows pile up when system_log fires an event per log entry."""
        handler = self._c.hass.data.get("system_log")
        fire_event = bool(getattr(handler, "fire_event", False))
        events = (self._c.store.data.analysis or {}).get("events") or []
        row = next((e for e in events if e["event_type"] == SYSTEM_LOG_EVENT), None)
        rows = int(row["rows"]) if row else 0
        if not fire_event and rows < SYSTEM_LOG_MIN_ROWS:
            return None
        return {
            "fire_event": fire_event,
            "rows": rows,
            "bytes": int(row.get("est_bytes") or 0) if row else 0,
        }

    def events_selection(self, event_types: list[str] | None) -> list[EventType]:
        """Event types to delete: every excluded type for None, the given ones otherwise
        (an empty list names none)."""
        events = [e for e in self.events_overview() if e["deletable"]]
        if event_types is not None:
            wanted = set(event_types)
            return [e for e in events if e["event_type"] in wanted]
        return [e for e in events if e["excluded"]]
