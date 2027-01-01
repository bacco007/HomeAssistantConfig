"""Grandfather-father-son rotation of *local* backup copies.

Only the copy on the Home Assistant data disk is deleted. With
``require_offsite`` a local copy is kept unless at least one other
backup location (NAS, cloud, ...) holds the same backup.
"""

from __future__ import annotations

from collections.abc import Callable, Container, Hashable, Iterable
import contextlib
from datetime import datetime, timedelta
import glob
import logging
from typing import Any, NotRequired, TypedDict

from homeassistant.core import HomeAssistant
from homeassistant.helpers import instance_id
from homeassistant.util import dt as dt_util

from . import database
from .const import DOMAIN, LOCAL_BACKUP_AGENTS

_LOGGER = logging.getLogger(__name__)

# marks a backup of the small schedule (small_backups.py) in its metadata
SMALL = "small"
# what Home Assistant writes into the backup before an app update (hassio/backup.py)
TAG_APP_UPDATE = "supervisor.addon_update"
# one of the safety steps before a deletion (without apps)
BEFORE_CLEANUP = "before_cleanup"
# and one of the action create_backup
CHOSEN = "action"
# the reason of a copy a person keeps
KEPT = "kept"


class Backup(TypedDict):
    """A backup, and where its copies are."""

    backup_id: str
    name: str
    date: str
    automatic: bool
    # made before an app update: Home Assistant keeps only its own number of these per app
    app_update: bool
    small: bool
    # made by the action create_backup: the kind, by what the caller chose
    chosen: str | None
    before_cleanup: bool
    # it holds an app; it holds the history
    apps: bool
    history: bool
    local_agents: list[str]
    remote_agents: list[str]
    local_size: int
    size: int
    # Home Assistant with its database (not an add-on update backup)
    full: bool


class Listing(TypedDict):
    """All backups, newest first."""

    backups: list[Backup]
    local_total: int
    agent_errors: list[str]
    # small ones of this installation at each location, whatever is on
    small: dict[str, int]
    damaged: list[datetime]


class Planned(Backup):
    """What the rotation does with a local copy, and why."""

    # "keep" or "delete_local"
    action: str
    reason: str
    # a person keeps it: whether it would go without that
    goes_unkept: NotRequired[bool]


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


# Home Assistant writes the id of the installation into every backup
META_INSTANCE = "instance_id"
# the name the action create_backup was given for a row of backups
META_SERIES = "storage_manager.series"
# and what that call wanted in it (small_backups._asked)
META_ASKED = "storage_manager.asked"
DAMAGE_STEPS = (timedelta(0), timedelta(days=1), timedelta(days=7))


async def async_own(hass: HomeAssistant, *, certain: bool = False) -> Callable[[Any], bool]:
    """Whether a backup may be this installation's: not one with another's id.

    Several Home Assistants may store on the same share. Another one's backup
    protects nothing here, and nothing here may be deleted for it. A backup
    without an id (made by the Supervisor itself, or before Home Assistant
    wrote one) may be anybody's: with ``certain`` it does not count.
    """
    own = await instance_id.async_get(hass)
    allowed = (own,) if certain else (own, None)
    return lambda backup: (
        (getattr(backup, "extra_metadata", None) or {}).get(META_INSTANCE) in allowed
    )


def local_agent_ids(manager: Any) -> set[str]:
    """Agents that store backups on this machine."""
    ids = set(LOCAL_BACKUP_AGENTS)
    ids.update(getattr(manager, "local_backup_agents", {}) or {})
    return ids


async def async_list(hass: HomeAssistant) -> Listing | None:
    """All backups with location info, newest first. None without backup integration."""
    manager = backup_manager(hass)
    if manager is None:
        return None
    backups, errors = await manager.async_get_backups()
    local_ids = local_agent_ids(manager)
    own = await instance_id.async_get(hass)
    damaged = await async_damage_times(hass)
    small: dict[str, int] = {}
    items: list[Backup] = []
    for backup in backups.values():
        agents = dict(backup.agents)
        local = [a for a in agents if a in local_ids]
        remote = [a for a in agents if a not in local_ids]
        local_size = sum(agents[a].size for a in local)
        meta = getattr(backup, "extra_metadata", None) or {}
        if meta.get(DOMAIN) == SMALL and meta.get(META_INSTANCE) == own:
            for agent_id in agents:
                small[agent_id] = small.get(agent_id, 0) + 1
        items.append(
            {
                "backup_id": backup.backup_id,
                "name": backup.name,
                "date": backup.date,
                "automatic": bool(backup.with_automatic_settings),
                "app_update": TAG_APP_UPDATE in meta,
                "small": meta.get(DOMAIN) == SMALL,
                "chosen": (
                    f"{meta.get(META_SERIES) or ''}|{meta.get(META_ASKED) or ''}"
                    if meta.get(DOMAIN) == CHOSEN
                    else None
                ),
                "before_cleanup": meta.get(DOMAIN) == BEFORE_CLEANUP,
                "apps": bool(getattr(backup, "addons", None)),
                "history": bool(getattr(backup, "database_included", False)),
                "local_agents": local,
                "remote_agents": remote,
                "local_size": int(local_size),
                "size": int(max((s.size for s in agents.values()), default=0)),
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
        "small": small,
        "damaged": damaged,
    }


async def async_damage_times(hass: HomeAssistant) -> list[datetime]:
    """When Home Assistant put a damaged database aside: its copies still lie there."""
    path = database.sqlite_path(hass)
    if path is None:
        return []
    marker = f"{path.name}.corrupt."

    def look() -> list[datetime]:
        times = []
        for copy in path.parent.glob(f"{glob.escape(marker)}*"):
            when = None
            with contextlib.suppress(ValueError):  # looks like a date, but is none
                when = dt_util.parse_datetime(copy.name.removeprefix(marker))
            # a file gone meanwhile, or a dead link: the others still count
            with contextlib.suppress(OSError):
                when = when or dt_util.utc_from_timestamp(copy.stat().st_mtime)
            if when is not None:
                times.append(dt_util.as_utc(when))
        return times

    try:
        return sorted(await hass.async_add_executor_job(look))
    except OSError:
        return []


def before_damage(
    dated: Iterable[tuple[datetime | None, str]], damaged: Iterable[datetime]
) -> set[str]:
    """Backups with the history from before a damage: they may hold the last healthy one.

    The new database is healthy and says nothing about them. The damage may
    be older than its discovery, so the newest from right before, from a day
    and from a week before stay, until the damaged copy is deleted.
    """
    known = sorted(((w, i) for w, i in dated if w is not None), reverse=True)
    stays: set[str] = set()
    for moment in damaged:
        for back in DAMAGE_STEPS:
            stays.update(next(([i] for w, i in known if w <= moment - back), []))
    return stays


def plan_rotation(
    backups: list[Backup],
    *,
    keep_daily: int,
    keep_weekly: int,
    keep_monthly: int,
    require_offsite: bool,
    hold: str | None = None,
    recent: frozenset[str] = frozenset(),
    small_on: bool = False,
    damaged: Iterable[datetime] = (),
    kept: Container[str] = (),
    small_keep: int = 0,
) -> list[Planned]:
    """Decide for each local copy whether it stays and why (pure function).

    ``hold`` keeps every copy the schedule would delete, with that reason
    (``db_damaged``: an older backup may hold the last healthy database).
    ``recent`` names backups made before a change of the last days: such a
    copy may be the only way back from it, so it stays (``before_change``).
    With the small schedule on, its backups follow their own number and take
    no place here; switched off, what is left of them is thinned out too.
    ``damaged``: when a damaged database was put aside (``before_damage``).
    ``kept`` names backups a person keeps: they stay whatever the schedule
    says and change nothing for the others. ``goes_unkept`` tells whether such
    a copy would go without that (a small one: beyond ``small_keep``).
    """
    local = [b for b in backups if b["local_agents"]]
    local.sort(key=_newest_first)
    planned = [b for b in local if not b.get("small")]
    # full backups, partial ones (an add-on update), every kind the action makes
    # (by series and by what its call asked for) and small ones each keep
    # their own schedule: none of the lesser ones takes the day of a full one
    kinds: dict[Hashable, list[Backup]] = {}
    for item in planned:
        if item.get("before_cleanup"):
            key: Hashable = BEFORE_CLEANUP
        else:
            key = (item.get("chosen"), item.get("full", True), item.get("apps", False))
        kinds.setdefault(key, []).append(item)
    # full ones without any app, and those before a deletion, stand beside the
    # complete ones: kept for the same days, so that they do not pile up
    complete = kinds.get((None, True, True)) or kinds.get((None, True, False)) or []
    beside = [kinds.get((None, True, False)) or [], kinds.get(BEFORE_CLEANUP) or []]
    groups = [*kinds.values(), [] if small_on else [b for b in local if b.get("small")]]

    keep_reason: dict[str, str] = {}
    for group in groups:
        if group:
            keep_reason[group[0]["backup_id"]] = "newest"

    def bucket_keep(key_fn: Callable[[datetime], Hashable], limit: int, label: str) -> None:
        for group in groups:
            shared = complete if group is not complete and group in beside else []
            _bucket(group, shared, key_fn, limit, label)

    def _bucket(
        group: list[Backup],
        shared: list[Backup],
        key_fn: Callable[[datetime], Hashable],
        limit: int,
        label: str,
    ) -> None:
        # the newest days, weeks or months there are, of this kind and of the
        # one it stands beside; of each the newest backup of this kind
        dated = {
            key_fn(when): when
            for item in sorted([*group, *shared], key=_newest_first, reverse=True)
            if (when := _parse(item["date"])) is not None
        }
        allowed = set(sorted(dated, key=lambda k: dated[k], reverse=True)[:limit])
        seen: set[Hashable] = set()
        for item in group:
            when = _parse(item["date"])
            if when is None:
                keep_reason.setdefault(item["backup_id"], "unknown_date")
                continue
            key = key_fn(when)
            if key in allowed and key not in seen:
                seen.add(key)
                keep_reason.setdefault(item["backup_id"], label)

    bucket_keep(lambda d: d.date(), keep_daily, "daily")
    bucket_keep(lambda d: tuple(d.isocalendar())[:2], keep_weekly, "weekly")
    bucket_keep(lambda d: (d.year, d.month), keep_monthly, "monthly")

    healthy = before_damage(
        ((_parse(b["date"]), b["backup_id"]) for b in local if b.get("history")), damaged
    )

    small_beyond = {b["backup_id"] for b in [b for b in local if b.get("small")][small_keep:]}

    plan: list[Planned] = []
    for item in local:
        reason = keep_reason.get(item["backup_id"])
        action = "keep"
        if small_on and item.get("small"):
            reason = SMALL
        if reason is None and item["name"] in recent:
            reason = "before_change"
        if reason is None:
            if hold is not None:
                reason = hold
            elif item["backup_id"] in healthy:
                reason = "before_damage"
            elif require_offsite and not item["remote_agents"]:
                reason = "only_local"
            else:
                action = "delete_local"
                reason = "rotated"
        # Any: mypy wants the optional key of Planned in a spread
        entry: Any = {**item, "action": action, "reason": reason}
        if item["backup_id"] in kept:
            goes = item["backup_id"] in small_beyond if reason == SMALL else action != "keep"
            entry.update({"action": "keep", "reason": KEPT, "goes_unkept": goes})
        plan.append(entry)
    return plan


def _newest_first(item: Backup) -> tuple[float, str]:
    """Sort key: by the moment, not the text (dates carry different UTC offsets
    across a daylight saving change); an unreadable date last."""
    when = _parse(item["date"])
    return (-(when.timestamp() if when is not None else float("-inf")), item["date"])


def _parse(value: str) -> datetime | None:
    parsed = dt_util.parse_datetime(value)
    return dt_util.as_local(parsed) if parsed else None


async def async_apply_rotation(
    hass: HomeAssistant,
    plan: list[Planned],
    gone: list[str] | None = None,
    *,
    is_kept: Callable[[str], bool] = lambda _backup_id: False,
) -> tuple[int, list[str]]:
    """Delete the local copies marked in plan. Returns (freed bytes, errors).

    The names of the deleted ones go into ``gone``. ``is_kept`` is asked right
    before each: a person may have kept one since the plan was made.
    """
    manager = backup_manager(hass)
    if manager is None:
        return 0, ["backup integration not available"]
    freed = 0
    errors: list[str] = []
    for item in plan:
        if item["action"] != "delete_local" or is_kept(item["backup_id"]):
            continue
        agent_errors = await manager.async_delete_backup(
            item["backup_id"], agent_ids=list(item["local_agents"])
        )
        if agent_errors:
            errors.extend(f"{item['name']}: {err}" for err in agent_errors.values())
            continue
        freed += item["local_size"]
        if gone is not None:
            gone.append(item["name"])
        _LOGGER.info("Deleted local copy of backup %s", item["name"])
    return freed, errors
