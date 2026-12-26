"""The emergency plan, orphans, events and the backup plan as the overview shows them."""

from __future__ import annotations

import time
from typing import TYPE_CHECKING, Any

from homeassistant.util import dt as dt_util

from . import backups as backup_mod
from . import (
    database,
    safety,
    undo,
)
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

if TYPE_CHECKING:
    from .coordinator import StorageCoordinator


class Emergency:
    """The emergency plan, orphans, events and the backup plan as the overview shows them."""

    def __init__(self, coordinator: StorageCoordinator) -> None:
        """Keep the coordinator: hass, store and the shared data come from it."""
        self._c = coordinator

    async def async_emergency_plan(self) -> dict[str, Any]:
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
        orphans = [
            {
                "entity_id": e,
                "bytes": int(entities[e].get("est_state_bytes", entities[e].get("est_bytes", 0))),
            }
            for e in self.orphans()["entities"]
        ]
        orphans.sort(key=lambda i: i["bytes"], reverse=True)
        events = [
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
            # what the rotation would free if it were on (it is off by default)
            "backups_if_on": int((data.get("backups") or {}).get("deletable_bytes") or 0),
            "rotation": bool(self._c.options[CONF_BACKUP_ROTATION]),
            "docker": bool(data["is_hassio"]),
            "orphans": orphans,
            "orphan_bytes": sum(i["bytes"] for i in orphans),
            "events": events,
            "event_bytes": sum(i["bytes"] for i in events),
            "repack": data["database"].get("repack"),
            "repack_possible": self._c.repack_possible(),
            "server": not await database.async_frees_here(self._c.hass),
        }

    def orphans(self) -> dict[str, Any]:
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

        entities = analysis.get("entities") or {}
        orphan_entities = sorted(
            e for e, info in entities.items() if e not in known and quiet(info.get("newest"))
        )
        stats = analysis.get("statistics") or {}
        orphan_stats = sorted(
            s
            for s, info in stats.items()
            if info.get("source") == "recorder" and s not in known and quiet(info.get("last"))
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

    def backup_plan(self, backup_list: dict[str, Any] | None = None) -> list[dict[str, Any]]:
        """Rotation plan for local backup copies."""
        backup_list = backup_list if backup_list is not None else self._c.cached_value("backups")
        if not backup_list:
            return []
        return backup_mod.plan_rotation(
            backup_list["backups"],
            keep_daily=int(self._c.options[CONF_KEEP_DAILY]),
            keep_weekly=int(self._c.options[CONF_KEEP_WEEKLY]),
            keep_monthly=int(self._c.options[CONF_KEEP_MONTHLY]),
            require_offsite=bool(self._c.options[CONF_REQUIRE_OFFSITE]),
            hold="db_damaged" if self._database_damaged() else None,
            recent=self._backups_before_changes(),
        )

    def _backups_before_changes(self) -> frozenset[str]:
        """Backups the safety chain made before a change within the Undo window."""
        since = dt_util.utcnow().timestamp() - undo.KEEP_DAYS * 86400
        return frozenset(
            name for name, when in self._c.store.data.change_backups.items() if when >= since
        )

    def _database_damaged(self) -> bool:
        """The last integrity check found damage: older backups may be the healthy copy."""
        return (self._c.store.data.integrity or {}).get("result") == safety.RESULT_CORRUPT

    def events_overview(self) -> list[dict[str, Any]]:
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

    def system_log_events(self) -> dict[str, Any] | None:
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

    def events_selection(self, event_types: list[str] | None) -> list[dict[str, Any]]:
        """Event types to delete: every excluded type for None, the given ones otherwise
        (an empty list names none)."""
        events = [e for e in self.events_overview() if e["deletable"]]
        if event_types is not None:
            wanted = set(event_types)
            return [e for e in events if e["event_type"] in wanted]
        return [e for e in events if e["excluded"]]
