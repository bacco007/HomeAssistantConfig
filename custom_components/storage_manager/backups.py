"""Grandfather-father-son rotation of *local* backup copies.

Only the copy on the Home Assistant data disk is deleted. With
``require_offsite`` a local copy is kept unless at least one other
backup location (NAS, cloud, ...) holds the same backup.
"""

from __future__ import annotations

from collections.abc import Callable, Hashable
from datetime import datetime
import logging
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.util import dt as dt_util

from .const import LOCAL_BACKUP_AGENTS

_LOGGER = logging.getLogger(__name__)


def backup_manager(hass: HomeAssistant) -> Any | None:
    """The backup manager, None without the backup integration."""
    try:
        from homeassistant.components.backup import (  # noqa: PLC0415
            async_get_manager,
        )

        return async_get_manager(hass)
    except Exception as err:  # noqa: BLE001 - backup integration not loaded
        _LOGGER.debug("Backup manager not available: %s", err)
        return None


def local_agent_ids(manager: Any) -> set[str]:
    """Agents that store backups on this machine."""
    ids = set(LOCAL_BACKUP_AGENTS)
    ids.update(getattr(manager, "local_backup_agents", {}) or {})
    return ids


async def async_list(hass: HomeAssistant) -> dict[str, Any] | None:
    """All backups with location info, newest first. None without backup integration."""
    manager = backup_manager(hass)
    if manager is None:
        return None
    backups, errors = await manager.async_get_backups()
    local_ids = local_agent_ids(manager)
    items: list[dict[str, Any]] = []
    for backup in backups.values():
        agents = dict(backup.agents)
        local = [a for a in agents if a in local_ids]
        remote = [a for a in agents if a not in local_ids]
        local_size = sum(agents[a].size for a in local)
        items.append(
            {
                "backup_id": backup.backup_id,
                "name": backup.name,
                "date": backup.date,
                "automatic": bool(backup.with_automatic_settings),
                "local_agents": local,
                "remote_agents": remote,
                "local_size": int(local_size),
                "size": int(max((s.size for s in agents.values()), default=0)),
                # Home Assistant with its database (not an add-on update backup)
                "full": bool(
                    getattr(backup, "homeassistant_included", True)
                    and getattr(backup, "database_included", True)
                ),
            }
        )
    items.sort(key=_newest_first)
    return {
        "backups": items,
        "local_total": sum(b["local_size"] for b in items),
        "agent_errors": sorted(errors),
    }


def plan_rotation(
    backups: list[dict[str, Any]],
    *,
    keep_daily: int,
    keep_weekly: int,
    keep_monthly: int,
    require_offsite: bool,
    hold: str | None = None,
    recent: frozenset[str] = frozenset(),
) -> list[dict[str, Any]]:
    """Decide for each local copy whether it stays and why (pure function).

    ``hold`` keeps every copy the schedule would delete, with that reason
    (``db_damaged``: an older backup may hold the last healthy database).
    ``recent`` names backups made before a change of the last days: such a
    copy may be the only way back from it, so it stays (``before_change``).
    """
    local = [b for b in backups if b["local_agents"]]
    local.sort(key=_newest_first)
    # full backups and partial ones (an add-on update) each keep their own
    # schedule: a partial backup never takes the day of a full one
    groups = [
        [b for b in local if b.get("full", True)],
        [b for b in local if not b.get("full", True)],
    ]

    keep_reason: dict[str, str] = {}
    for group in groups:
        if group:
            keep_reason[group[0]["backup_id"]] = "newest"

    def bucket_keep(key_fn: Callable[[datetime], Hashable], limit: int, label: str) -> None:
        for group in groups:
            _bucket(group, key_fn, limit, label)

    def _bucket(
        group: list[dict[str, Any]],
        key_fn: Callable[[datetime], Hashable],
        limit: int,
        label: str,
    ) -> None:
        seen: list[Hashable] = []
        for item in group:
            when = _parse(item["date"])
            if when is None:
                keep_reason.setdefault(item["backup_id"], "unknown_date")
                continue
            key = key_fn(when)
            if key in seen:
                continue
            if len(seen) >= limit:
                break
            seen.append(key)
            keep_reason.setdefault(item["backup_id"], label)

    bucket_keep(lambda d: d.date(), keep_daily, "daily")
    bucket_keep(lambda d: tuple(d.isocalendar())[:2], keep_weekly, "weekly")
    bucket_keep(lambda d: (d.year, d.month), keep_monthly, "monthly")

    plan: list[dict[str, Any]] = []
    for item in local:
        reason = keep_reason.get(item["backup_id"])
        action = "keep"
        if reason is None and item["name"] in recent:
            reason = "before_change"
        if reason is None:
            if hold is not None:
                reason = hold
            elif require_offsite and not item["remote_agents"]:
                reason = "only_local"
            else:
                action = "delete_local"
                reason = "rotated"
        plan.append({**item, "action": action, "reason": reason})
    return plan


def _newest_first(item: dict[str, Any]) -> tuple[float, str]:
    """Sort key: by the moment, not the text (dates carry different UTC offsets
    across a daylight saving change); an unreadable date last."""
    when = _parse(item["date"])
    return (-(when.timestamp() if when is not None else float("-inf")), item["date"])


def _parse(value: str) -> datetime | None:
    parsed = dt_util.parse_datetime(value)
    return dt_util.as_local(parsed) if parsed else None


async def async_apply_rotation(
    hass: HomeAssistant, plan: list[dict[str, Any]]
) -> tuple[int, list[str]]:
    """Delete the local copies marked in plan. Returns (freed bytes, errors)."""
    manager = backup_manager(hass)
    if manager is None:
        return 0, ["backup integration not available"]
    freed = 0
    errors: list[str] = []
    for item in plan:
        if item["action"] != "delete_local":
            continue
        agent_errors = await manager.async_delete_backup(
            item["backup_id"], agent_ids=list(item["local_agents"])
        )
        if agent_errors:
            errors.extend(f"{item['name']}: {err}" for err in agent_errors.values())
            continue
        freed += item["local_size"]
        _LOGGER.info("Deleted local copy of backup %s", item["name"])
    return freed, errors
