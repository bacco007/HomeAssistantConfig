"""Health checks for the database and the backups.

The rules are pure functions over plain data so they are easy to test;
the ``async_*`` helpers collect that data from Home Assistant.
Several checks follow ideas from HA Housekeeper (MIT licence).
"""

from __future__ import annotations

from datetime import datetime, timedelta
import logging
from statistics import median
from typing import Any, NotRequired, TypedDict, Unpack

from homeassistant.core import HomeAssistant
from homeassistant.util import dt as dt_util

from . import backups as backup_mod
from . import database, external_backups, purge_watch, small_backups, statistics_check
from .const import DOMAIN, NAME
from .store import Integrity, Writer

_LOGGER = logging.getLogger(__name__)

GIB = 1024**3
MIB = 1024**2
DAY = 86400

OK = "ok"
WARNING = "warning"
ERROR = "error"
INFO = "info"
UNKNOWN = "unknown"

WAL_ABSOLUTE = 1 * GIB
WAL_SHARE = 0.25
WAL_SHARE_MIN = 100 * MIB  # below this the share says nothing: a small database
GROWTH_FACTOR = 2.0
GROWTH_MIN_BYTES = 100 * MIB
INTEGRITY_STALE = 30 * DAY

# entities that suddenly write far more rows than they used to
WRITER_FACTOR = 10  # times the usual rows per day
WRITER_MIN_PER_DAY = 2880  # ... and at least every 30 seconds
WRITER_NEW_PER_DAY = 17280  # a new entity: every 5 seconds or more often
WRITER_MIN_SAMPLES = 3  # days of history before an entity has a usual rate
BASELINE_INTERVAL = 20 * 3600  # one baseline update per day
BASELINE_WEIGHT = 0.3  # weight of the newest day in the moving average
BASELINE_MAX_AGE = 30 * DAY  # forget entities that stopped reporting
WRITERS_SHOWN = 10

BACKUP_MAX_AGE_DAILY = timedelta(hours=36)
BACKUP_MAX_AGE_CUSTOM = timedelta(days=8)
ATTEMPT_GRACE = timedelta(hours=1)
# a backup that runs longer than this is not "running" any more but stuck
# (an upload that never returns): its attempt counts as failed again
CREATING_MAX = timedelta(hours=6)
SIZE_LOW = 0.5
SIZE_HIGH = 2.0
SIZE_HISTORY = 5
SPACE_FACTOR = 1.5
RESTORE_TEST_MAX_AGE = timedelta(days=180)
# the small schedule waits for other backups and changes: late only after that
SMALL_GRACE = timedelta(hours=3)
# a listed backup this close to the time a tool reports is the same one
TOOL_SAME_BACKUP = timedelta(hours=3)

ATTESTATIONS = ("emergency_kit", "restore_test")

# warnings a person can answer with "I know, and it is fine": decisions, or
# things Storage Manager cannot see. Never a missing or failed backup.
HIDEABLE = (
    "schedule",
    "offsite",
    "encryption",
    "database_included",
    "apps_included",
    "restore_test",
    "cleaners",
    "small_counted",
)


class CopyPlace(TypedDict):
    """The newest copy at a place off this device."""

    # a location of Home Assistant, or a tool that reports its copies
    agent: NotRequired[str]
    tool: NotRequired[str]
    date: str | None
    old: NotRequired[bool]
    # the schedule does not use it
    unused: NotRequired[bool]
    unreachable: NotRequired[bool]


class Values(TypedDict, total=False):
    """The figures of a check: each fills only its own (the panel's texts name them)."""

    # sizes and growth, in bytes
    bytes: int
    share: float
    typical: int
    ratio: float
    need: int
    free: int
    per_day: int
    before_per_day: int | None
    stuck: bool
    # the nightly purge, as in purge_watch.PurgeStatus
    state: str
    cause: str | None
    keep_days: int
    rows: int
    # the integrity check
    result: str | None
    at: float | None
    details: list[str]
    # the statistics, as in statistics_check.Report
    types: dict[str, int]
    items: list[statistics_check.Issue]
    more: int
    gaps: statistics_check.Gaps | None
    duplicates: int | None
    writers: list[Writer]
    # how many, how old, and when
    count: int
    days: int
    hours: int
    date: str | None
    attempted: str | None
    completed: str | None
    # the schedule: Home Assistant's, or who makes the backups instead
    recurrence: str
    unscheduled: bool
    scheduled: bool
    regular: bool
    tool: str
    failed: bool
    error: str | None
    # the database is in no backup of Home Assistant; it is in this add-on
    elsewhere: bool
    addon: str
    # there are only backups of single apps
    partial: bool
    # the newest backup was looked at, not the schedule
    newest: bool
    apps: list[str]
    folders: list[str]
    agents: list[str]
    # places whose copy is too old
    stale: list[str]
    places: list[CopyPlace]
    # the small schedule
    every: int
    reason: str
    detail: str | None
    slug: str | None
    read: bool


class Check(TypedDict):
    """One line of the health page."""

    key: str
    status: str
    values: Values
    # a person hid the warning
    hidden: NotRequired[bool]


class Part(TypedDict):
    """The checks of the database or of the backups, and the worst of them."""

    status: str
    checks: list[Check]


class Health(TypedDict):
    """The health page."""

    database: Part
    backups: Part
    checked_at: str


class Growth(TypedDict):
    """How the stored data grew: in the last 7 days, and per day before."""

    recent_bytes: int
    recent_rate: float
    before_rate: float | None


class Holds(TypedDict):
    """What a backup really holds."""

    date: str
    apps: list[str]
    folders: list[str]


class BackupFacts(TypedDict):
    """A backup, as far as the checks look at it."""

    date: str
    size: int
    homeassistant_included: bool
    apps: list[str]
    failed_apps: list[str]
    failed_folders: list[str]
    # Home Assistant knows what failed only in the backups it made
    made_here: bool
    database_included: bool
    # location -> encrypted there
    agents: dict[str, bool]
    failed_agent_ids: list[str]
    automatic: bool
    # not made for an occasion (_routine)
    routine: bool


class BackupInfo(TypedDict):
    """How the backups are set up, and which there are."""

    recurrence: str
    last_attempted: str | None
    last_completed: str | None
    creating: bool
    include_database: bool
    # an add-on's slug, or None
    database_addon: str | None
    # False: no backup of Home Assistant holds it
    database_possible: bool
    # the add-ons of the automatic backup; None: every one
    apps: list[str] | None
    agent_ids: list[str]
    protected: dict[str, bool]
    local_ids: list[str]
    agent_errors: list[str]
    # what every backup here really holds, also a small one or one of a single app
    holds: list[Holds]
    # without the small ones
    backups: list[BackupFacts]


def _check(key: str, status: str, **values: Unpack[Values]) -> Check:
    return {"key": key, "status": status, "values": values}


# ----------------------------------------------------------------------
# database
# ----------------------------------------------------------------------


def growth(samples: list[list[float]], now: float) -> Growth | None:
    """Growth of the stored data in the last 7 days vs the 28 days before.

    ``samples`` are ``[timestamp, file_bytes, data_bytes]`` after each analysis,
    with a fourth element when ``data_bytes`` was measured fresh (SQLite). The
    two kinds mean different things, so they are never mixed: the fresh ones
    once they reach back a week, the older kind until then.
    """
    fresh = sorted((s[0], s[2]) for s in samples if len(s) == 4)
    older = sorted((s[0], s[2]) for s in samples if len(s) == 3)
    points = fresh if fresh and fresh[0][0] <= now - 7 * DAY else older
    if len(points) < 2:
        return None
    last_ts, last = points[-1]
    week = [p for p in points if p[0] <= now - 7 * DAY]
    if not week:
        return None
    week_ts, week_value = week[-1]
    recent = last - week_value
    recent_rate = recent / max((last_ts - week_ts) / DAY, 1)
    before = [p for p in points if p[0] <= week_ts - 14 * DAY]
    before_rate: float | None = None
    if before:
        start_ts, start_value = max(
            (p for p in before if p[0] >= week_ts - 28 * DAY), default=before[-1]
        )
        before_rate = (week_value - start_value) / max((week_ts - start_ts) / DAY, 1)
    return {"recent_bytes": int(recent), "recent_rate": recent_rate, "before_rate": before_rate}


def database_checks(
    *,
    dialect: str | None,
    file_bytes: int | None,
    wal_bytes: int | None,
    samples: list[list[float]],
    integrity: Integrity | None,
    statistics_issues: statistics_check.Report | None,
    now: float,
    writers: list[Writer] | None = None,
    purge: purge_watch.PurgeStatus | None = None,
) -> list[Check]:
    """Checks for the recorder database.

    ``purge`` is what purge_watch.PurgeWatch.status says about the nightly purge.
    """
    checks: list[Check] = []
    sqlite = dialect in (None, "sqlite")

    if sqlite and wal_bytes is not None and file_bytes:
        main = max(file_bytes - wal_bytes, 1)
        large = wal_bytes >= WAL_ABSOLUTE or wal_bytes >= max(main * WAL_SHARE, WAL_SHARE_MIN)
        checks.append(
            _check(
                "wal", WARNING if large else OK, bytes=wal_bytes, share=round(wal_bytes / main, 3)
            )
        )

    night = purge["state"] if purge else None
    stuck = night == purge_watch.STUCK
    trend = growth(samples, now)
    if trend is None:
        checks.append(_check("growth", UNKNOWN))
    else:
        before = trend["before_rate"]
        fast = trend["recent_bytes"] >= GROWTH_MIN_BYTES and (
            before is None or before <= 0 or trend["recent_rate"] >= before * GROWTH_FACTOR
        )
        checks.append(
            _check(
                "growth",
                WARNING if fast else OK,
                bytes=trend["recent_bytes"],
                per_day=int(trend["recent_rate"]),
                before_per_day=int(before) if before is not None else None,
                # then nothing needs to record more for it to grow
                stuck=stuck,
            )
        )
    if night != purge_watch.OFF:
        checks.append(purge_check(purge))

    if sqlite:
        if not integrity or integrity.get("result") in (None, "timeout", "error"):
            status = UNKNOWN
        elif integrity["result"] == "corrupt":
            status = ERROR
        elif now - float(integrity.get("at") or 0) > INTEGRITY_STALE:
            status = INFO
        else:
            status = OK
        checks.append(
            _check(
                "integrity",
                status,
                result=integrity.get("result") if integrity else None,
                at=integrity.get("at") if integrity else None,
                details=list((integrity.get("details") if integrity else None) or [])[:3],
            )
        )

    checks.append(statistics_check_row(statistics_issues))
    checks.append(writers_check(writers))
    return checks


def purge_check(purge: purge_watch.PurgeStatus | None) -> Check:
    """Health check row for Home Assistant's nightly purge."""
    if purge is None:
        return _check("purge", UNKNOWN)
    status = {purge_watch.KEEPS_UP: OK, purge_watch.STUCK: WARNING}.get(purge["state"], INFO)
    return _check("purge", status, **purge)


def statistics_check_row(report: statistics_check.Report | None) -> Check:
    """Health check row for the long-term statistics (statistics_check.async_report).

    A problem Home Assistant reports, or an hour a statistic has twice, needs
    a look. Hours without statistics are only information: Home Assistant did
    not run then, and nothing can fill them.
    """
    if report is None:
        return _check("statistics", UNKNOWN)
    types = dict(report["types"])
    count = sum(types.values())
    duplicates = int(report["duplicates"] or 0)
    gaps = report["gaps"]
    if count or duplicates:
        status = WARNING
    elif gaps and gaps["hours"]:
        status = INFO
    else:
        status = OK
    return _check(
        "statistics",
        status,
        count=count,
        types=types,
        items=list(report["items"]),
        more=report["more"],
        gaps=gaps,
        duplicates=report["duplicates"],
    )


def find_writers(
    baselines: dict[str, list[float]],
    rates: dict[str, int],
    skip: set[str] | frozenset[str] = frozenset(),
) -> list[Writer]:
    """Entities that write far more rows per day than they usually do.

    ``baselines`` maps an entity to [usual rows per day, days seen, last seen].
    A new entity counts only when there is history for others already (so the
    first analysis after installing does not flag everything) and it writes
    very often.
    """
    out: list[Writer] = []
    for entity_id, rate in rates.items():
        if entity_id in skip or rate < WRITER_MIN_PER_DAY:
            continue
        base = baselines.get(entity_id)
        if base is None:
            if baselines and rate >= WRITER_NEW_PER_DAY:
                out.append({"entity_id": entity_id, "per_day": rate, "before": None})
            continue
        usual, seen = base[0], base[1]
        if seen >= WRITER_MIN_SAMPLES and rate >= max(usual, 1) * WRITER_FACTOR:
            out.append({"entity_id": entity_id, "per_day": rate, "before": int(usual)})
    out.sort(key=lambda w: w["per_day"], reverse=True)
    return out


def update_baselines(
    baselines: dict[str, list[float]], rates: dict[str, int], now: float
) -> dict[str, list[float]]:
    """Fold one day of rows per entity into the usual rate (moving average)."""
    updated: dict[str, list[float]] = {}
    for entity_id, base in baselines.items():
        if entity_id not in rates and now - base[2] <= BASELINE_MAX_AGE:
            updated[entity_id] = base
    for entity_id, rate in rates.items():
        known = baselines.get(entity_id)
        if known is None:
            updated[entity_id] = [float(rate), 1, now]
        else:
            usual = known[0] * (1 - BASELINE_WEIGHT) + rate * BASELINE_WEIGHT
            updated[entity_id] = [round(usual, 1), known[1] + 1, now]
    return updated


def writers_check(writers: list[Writer] | None) -> Check:
    """Health check row for sudden heavy writers."""
    if writers is None:
        return _check("writers", UNKNOWN)
    if not writers:
        return _check("writers", OK)
    return _check("writers", WARNING, count=len(writers), writers=writers[:WRITERS_SHOWN])


# ----------------------------------------------------------------------
# backups
# ----------------------------------------------------------------------


def _iso(value: datetime | None) -> str | None:
    return value.isoformat() if value is not None else None


def _creating(manager: Any) -> bool:
    """True while the backup manager creates a backup that has not failed.

    An automatic backup notes its attempt when it starts and its completion
    when it ends: while it runs, the attempt is newer than the completion
    without having failed. The states are StrEnums ("create_backup",
    "failed"); a manager without them keeps the attempt/completion rule.
    """
    if str(getattr(manager, "state", "")) != "create_backup":
        return False
    return str(getattr(getattr(manager, "last_event", None), "state", "")) != "failed"


def _routine(backup: Any) -> bool:
    """False for backups made for an occasion: before an update or a cleanup here."""
    if str(getattr(backup, "name", "") or "").startswith(f"{NAME} "):
        return False
    # Home Assistant marks the ones before an app update ("supervisor.addon_update")
    return not any("update" in str(k) for k in getattr(backup, "extra_metadata", None) or {})


async def async_backup_info(hass: HomeAssistant) -> BackupInfo | None:
    """Plain facts about the backup setup; None without the backup integration."""
    manager = backup_mod.backup_manager(hass)
    if manager is None:
        return None
    try:
        backups, errors = await manager.async_get_backups()
    except Exception as err:  # noqa: BLE001 - an agent may be down
        _LOGGER.debug("Listing backups failed: %s", err)
        return None
    config = manager.config.data
    local_ids = backup_mod.local_agent_ids(manager)
    ours = await backup_mod.async_own(hass)
    made_here = await backup_mod.async_own(hass, certain=True)
    # the history as this installation records it: a file, an add-on, or in no backup
    addon = database.database_addon(hass)
    apps = getattr(config.create_backup, "include_addons", None) or []
    all_apps = bool(getattr(config.create_backup, "include_all_addons", False))
    return {
        "recurrence": str(getattr(config.schedule.recurrence, "value", config.schedule.recurrence)),
        "last_attempted": _iso(config.last_attempted_automatic_backup),
        "last_completed": _iso(config.last_completed_automatic_backup),
        "creating": _creating(manager),
        "include_database": all_apps or addon in apps
        if addon
        else bool(config.create_backup.include_database),
        "database_addon": addon,
        "database_possible": database.in_backup(hass),
        "apps": None if all_apps else sorted(apps),
        "agent_ids": list(config.create_backup.agent_ids),
        "protected": {k: bool(v.protected) for k, v in (config.agents or {}).items()},
        "local_ids": sorted(local_ids),
        "agent_errors": sorted(errors),
        "holds": [
            {
                "date": b.date,
                "apps": sorted(_slugs(b, "addons") - _slugs(b, "failed_addons")),
                "folders": sorted(_folders(b, "folders") - _folders(b, "failed_folders")),
            }
            for b in backups.values()
            if ours(b)
        ],
        "backups": [
            {
                "date": b.date,
                "size": max((s.size for s in b.agents.values()), default=0),
                "homeassistant_included": bool(b.homeassistant_included),
                "apps": sorted(_slugs(b, "addons")),
                "failed_apps": sorted(_slugs(b, "failed_addons")),
                "failed_folders": sorted(_folders(b, "failed_folders")),
                "made_here": made_here(b),
                "database_included": addon in {getattr(a, "slug", None) for a in b.addons or []}
                if addon
                else bool(b.database_included),
                "agents": {k: bool(v.protected) for k, v in b.agents.items()},
                "failed_agent_ids": list(b.failed_agent_ids or []),
                "automatic": bool(b.with_automatic_settings),
                "routine": _routine(b),
            }
            for b in backups.values()
            # the small schedule has a check of its own: they say nothing
            # about the full ones (size, copy elsewhere, database)
            if (getattr(b, "extra_metadata", None) or {}).get(DOMAIN) != backup_mod.SMALL
            and ours(b)
        ],
    }


def _slugs(backup: Any, key: str) -> set[str]:
    return {str(getattr(a, "slug", "")) for a in getattr(backup, key, None) or []}


def _folders(backup: Any, key: str) -> set[str]:
    return {str(getattr(f, "value", f)) for f in getattr(backup, key, None) or []}


def _parse(value: str | None) -> datetime | None:
    return dt_util.parse_datetime(value) if value else None


def backup_checks(
    info: BackupInfo | None,
    *,
    disk_free: int,
    attestations: dict[str, str],
    now: datetime,
    external: list[external_backups.Tool] | None = None,
    auto: external_backups.AutoBackup | None = None,
    rotation: bool = False,
    small: small_backups.CountedStatus | None = None,
    installed: list[str] | None = None,
) -> list[Check]:
    """Checks for the backup setup.

    ``external`` are the tools that make backups past Home Assistant's own
    schedule and report it (external_backups.current), newest first. ``auto``
    is what Auto Backup reports (external_backups.auto_backup), ``rotation``
    whether Storage Manager thins out the local backups every night, ``small``
    the state of the small schedule when it is on (small_backups.status),
    ``installed`` the add-ons on this machine (None: no Supervisor).
    """
    if info is None:
        return [_check("backup_integration", UNKNOWN)]
    checks: list[Check] = []
    recurrence = info["recurrence"]
    unscheduled = recurrence == "never"

    # only what holds Home Assistant's configuration brings it back: a backup
    # of single add-ons proves nothing here, wherever it is
    items = []
    partial = False
    for backup in info["backups"]:
        if not backup.get("homeassistant_included", True):
            partial = True
            continue
        when = _parse(backup["date"])
        if when is not None:
            items.append((when, backup))
    items.sort(key=lambda item: item[0], reverse=True)
    # a database elsewhere is in no backup: the newest of all counts then, and
    # "database_included" says what is missing
    elsewhere = info.get("database_possible") is False
    with_db = [(w, b) for w, b in items if elsewhere or b["database_included"]]

    limit = BACKUP_MAX_AGE_DAILY if recurrence == "daily" else BACKUP_MAX_AGE_CUSTOM
    # who makes the backups when Home Assistant's schedule is off
    tool = external[0] if unscheduled and external else None
    tool_last = _parse(tool["last"]) if tool else None
    regular = False
    by_auto = False
    if unscheduled:
        others = [w for w, b in with_db if not b["automatic"] and b.get("routine", True)]
        usual = external_backups.rhythm(others)
        if usual is not None:
            limit = min(max(external_backups.due_after(usual), BACKUP_MAX_AGE_DAILY), limit)
            regular = now - others[0] <= limit
            auto_last = _parse(auto["last"]) if auto else None
            by_auto = (
                regular and auto_last is not None and abs(auto_last - others[0]) < TOOL_SAME_BACKUP
            )
    if not unscheduled:
        checks.append(_check("schedule", OK, recurrence=recurrence))
    elif tool is not None:
        stopped = tool_last is None or now - tool_last > BACKUP_MAX_AGE_CUSTOM
        checks.append(
            _check(
                "schedule",
                WARNING if stopped else OK,
                recurrence=recurrence,
                tool=tool["tool"],
                date=tool["last"],
            )
        )
    elif regular:
        found: Values = {
            "recurrence": recurrence,
            "regular": True,
            "date": others[0].isoformat(),
        }
        if by_auto:
            found["tool"] = external_backups.AUTO_BACKUP
        checks.append(_check("schedule", OK, **found))
    else:
        checks.append(_check("schedule", WARNING, recurrence=recurrence))

    # the tool deletes its copy here after the upload: Home Assistant lists
    # nothing from that time, so what is in it cannot be seen
    unseen = (
        tool is not None
        and tool_last is not None
        and now - tool_last <= BACKUP_MAX_AGE_CUSTOM
        and not any(abs(when - tool_last) < TOOL_SAME_BACKUP for when, _ in items)
        and (not with_db or now - with_db[0][0] > limit)
    )
    if unseen and tool is not None:
        checks.append(_check("newest", INFO, date=tool["last"], tool=tool["tool"]))
    elif not with_db:
        found = {}
        if elsewhere:
            found["elsewhere"] = True
        if partial and not items:
            found["partial"] = True
        checks.append(_check("newest", ERROR, **found))
    else:
        age = now - with_db[0][0]
        found = {"date": with_db[0][1]["date"], "hours": int(age.total_seconds() // 3600)}
        if elsewhere:
            found["elsewhere"] = True
        checks.append(_check("newest", WARNING if age > limit else OK, **found))

    attempted = _parse(info["last_attempted"])
    completed = _parse(info["last_completed"])
    # a backup that is running now is not a failed attempt
    failed = (
        attempted is not None
        and (completed is None or attempted - completed > ATTEMPT_GRACE)
        and not (info.get("creating") and now - attempted < CREATING_MAX)
    )
    if failed and unscheduled and attempted is not None:
        # the schedule was turned off since, and another tool took over
        later = with_db[0][0] if with_db else tool_last
        failed = later is None or later <= attempted
    auto_failed = _parse(auto["failed"]) if auto else None
    if auto is not None and auto_failed is not None and now - auto_failed > BACKUP_MAX_AGE_CUSTOM:
        # not used any more: the age of the backups says the rest
        auto_failed = None
    if not failed and auto is not None and auto_failed is not None:
        checks.append(
            _check(
                "last_attempt",
                WARNING,
                tool=external_backups.AUTO_BACKUP,
                failed=True,
                date=auto["failed"],
                error=auto["error"],
            )
        )
    elif by_auto and auto is not None and tool is None and not failed:
        checks.append(
            _check("last_attempt", OK, tool=external_backups.AUTO_BACKUP, date=auto["last"])
        )
    elif tool is not None and not failed:
        checks.append(
            _check(
                "last_attempt",
                WARNING if tool["problem"] else OK,
                tool=tool["tool"],
                date=tool["last"],
            )
        )
    else:
        checks.append(
            _check(
                "last_attempt",
                ERROR if failed else (OK if attempted else UNKNOWN),
                attempted=info["last_attempted"],
                completed=info["last_completed"],
            )
        )

    # a tool made a newer one that Home Assistant does not list: what is listed
    # is no longer the state of the backups
    passed = tool_last is not None and not any(w > tool_last - TOOL_SAME_BACKUP for w, _ in items)
    if not passed:
        parts = _parts_check(items, info.get("holds") or [], unscheduled, installed)
        if parts is not None:
            checks.append(parts)

    local_ids = set(info["local_ids"])
    offsite = [(w, b) for w, b in items if set(b["agents"]) - local_ids]
    # copies elsewhere: those Home Assistant knows, and those a tool reports
    # (also next to Home Assistant's own schedule)
    copies: list[tuple[datetime, str | None]] = [(offsite[0][0], None)] if offsite else []
    for report in external or []:
        if (uploaded := _parse(report["offsite"])) is not None:
            copies.append((uploaded, report["tool"]))
    if not copies:
        checks.append(_check("offsite", WARNING))
    else:
        when, by = max(copies, key=lambda c: c[0])
        days = int((now - when).total_seconds() // DAY)
        old = _outdated(when, now)
        places = _places(info, offsite, now)
        # a fresh copy at one place hides an outdated one at another
        stale = [] if old else [p["agent"] for p in places if p["old"]]
        places += [
            {"tool": tool_name, "date": uploaded.isoformat()}
            for uploaded, tool_name in copies
            if tool_name
        ]
        found = {"date": when.isoformat(), "days": days}
        if by:
            found["tool"] = by
        if stale:
            found["stale"] = stale
        if len(places) > 1:
            found["places"] = places
        checks.append(_check("offsite", WARNING if old or stale else OK, **found))

    sizes = [b["size"] for _, b in items[1 : SIZE_HISTORY + 1] if b["size"]]
    if items and items[0][1]["size"] and len(sizes) >= 3:
        typical = median(sizes)
        ratio = items[0][1]["size"] / typical
        odd = ratio < SIZE_LOW or ratio > SIZE_HIGH
        checks.append(
            _check(
                "size",
                WARNING if odd else OK,
                bytes=items[0][1]["size"],
                typical=int(typical),
                ratio=round(ratio, 2),
            )
        )
    else:
        checks.append(_check("size", UNKNOWN))

    if unscheduled:
        # the settings of a schedule that is off say nothing: look at the
        # newest copy elsewhere instead
        copy = offsite[0][1]["agents"] if offsite else {}
        remote_agents = [a for a in copy if a not in local_ids]
        unprotected = sorted(a for a in remote_agents if not copy[a])
    else:
        remote_agents = [a for a in info["agent_ids"] if a not in local_ids]
        unprotected = sorted(a for a in remote_agents if not info["protected"].get(a, True))
    if not remote_agents:
        checks.append(_check("encryption", UNKNOWN, agents=[], unscheduled=unscheduled))
    else:
        checks.append(_check("encryption", WARNING if unprotected else OK, agents=unprotected))

    if elsewhere:
        checks.append(_check("database_included", WARNING, elsewhere=True))
    elif unscheduled:
        # no automatic backups: the setting says nothing yet, and nothing at
        # all when another tool makes them
        if tool is None and not regular:
            checks.append(_check("database_included", INFO, scheduled=False))
    else:
        addon = info.get("database_addon")
        found = {"addon": addon} if addon else {}
        checks.append(
            _check("database_included", OK if info["include_database"] else WARNING, **found)
        )

    # what the schedule puts in; without one, what the newest backup holds
    # (one made for an occasion, before an update or a cleanup, says nothing)
    usual_ones = [b for _, b in with_db if b.get("routine", True)]
    by_other = unscheduled and bool(usual_ones) and not unseen
    chosen = usual_ones[0].get("apps") if by_other else None if unscheduled else info.get("apps")
    if installed and chosen is not None:
        # one that holds the database has its own check
        missing = sorted(set(installed) - {*chosen, info.get("database_addon")})
        # one that could not be saved was not left out: "parts" names it
        failed_apps = set(usual_ones[0].get("failed_apps") or []) if by_other else set()
        left_out = [slug for slug in missing if slug not in failed_apps]
        if left_out or not missing:
            found = {"count": len(left_out), "apps": left_out} if left_out else {}
            if by_other:
                found["newest"] = True
            checks.append(_check("apps_included", WARNING if left_out else OK, **found))

    last_size = items[0][1]["size"] if items else 0
    need = int(last_size * SPACE_FACTOR)
    checks.append(
        _check(
            "space",
            (WARNING if disk_free < need else OK) if last_size else UNKNOWN,
            need=need,
            free=disk_free,
        )
    )

    failed_agents = sorted(
        set(info["agent_errors"]) | set(items[0][1]["failed_agent_ids"] if items else [])
    )
    checks.append(_check("agents", WARNING if failed_agents else OK, agents=failed_agents))

    if rotation and auto is not None and auto["expiring"]:
        # each deletes copies the other would keep
        checks.append(
            _check(
                "cleaners",
                WARNING,
                tool=external_backups.AUTO_BACKUP,
                count=auto["expiring"],
            )
        )

    if small is not None:
        checks.append(_small_check(small, now))
        counted_by = small.get("counted_by")
        # the app sees only what the Supervisor stores: this device and its network storage
        # an app list that could not be read is no finding: only the dialog asks then
        if (
            counted_by
            and counted_by["slug"]
            and any(str(a).startswith("hassio.") for a in small.get("agents") or [])
        ):
            checks.append(_check("small_counted", WARNING, **counted_by))

    kit = attestations.get("emergency_kit")
    checks.append(_check("emergency_kit", OK if kit else INFO, date=kit))
    tested = _parse(attestations.get("restore_test"))
    if tested is None:
        status = INFO
    elif now - tested > RESTORE_TEST_MAX_AGE:
        status = WARNING
    else:
        status = OK
    checks.append(_check("restore_test", status, date=attestations.get("restore_test")))
    return checks


def _parts_check(
    items: list[tuple[datetime, BackupFacts]],
    holds: list[Holds],
    unscheduled: bool,
    installed: list[str] | None,
) -> Check | None:
    """Apps and folders that a backup should hold but that could not be saved.

    Home Assistant finishes such a backup and calls it successful. It looks at
    the newest usual backup and at the newest one of the schedule: one made by
    hand without apps says nothing about them. What a newer backup of any kind
    holds (``holds``) is no longer missing. None when nothing is known: Home
    Assistant does not hear what failed in a backup another tool had the
    Supervisor make.
    """
    usual = [(w, b) for w, b in items if b.get("routine", True)]
    looked_at = usual[:1]
    if not unscheduled and usual and not usual[0][1]["automatic"]:
        looked_at += [(w, b) for w, b in usual if b["automatic"]][:1]
    known = [(w, b) for w, b in looked_at if b.get("made_here")]
    if not known:
        return None
    apps: set[str] = set()
    folders: set[str] = set()
    date: str | None = None
    for when, backup in known:
        lost_apps = set(backup.get("failed_apps") or [])
        lost_folders = set(backup.get("failed_folders") or [])
        for other in holds:
            if (made := _parse(other["date"])) is not None and made > when:
                lost_apps -= set(other["apps"])
                lost_folders -= set(other["folders"])
        if installed:
            # uninstalled since: nothing to save any more
            lost_apps &= set(installed)
        if lost_apps or lost_folders:
            date = date or backup["date"]
            apps |= lost_apps
            folders |= lost_folders
    if date is not None:
        return _check("parts", WARNING, date=date, apps=sorted(apps), folders=sorted(folders))
    # without apps there is nothing to confirm
    return _check("parts", OK, date=known[0][1]["date"]) if installed else None


def _outdated(when: datetime, now: datetime) -> bool:
    """Whether a copy off this device is too old, in full days."""
    return timedelta(days=(now - when).days) > BACKUP_MAX_AGE_CUSTOM


def _places(
    info: BackupInfo, offsite: list[tuple[datetime, BackupFacts]], now: datetime
) -> list[CopyPlace]:
    """The newest copy at each place off this device, newest first.

    Only a place the schedule uses can be ``old``: at any other, nobody says
    that copies should still arrive. One without any copy is not old either:
    it may be new, and an upload that fails is said by "agents".
    """
    local_ids = set(info["local_ids"])
    used = set(info["agent_ids"]) - local_ids if info["recurrence"] != "never" else None
    newest: dict[str, datetime] = {}
    for when, backup in offsite:
        for agent_id in set(backup["agents"]) - local_ids - set(backup["failed_agent_ids"]):
            newest.setdefault(agent_id, when)
    places: list[CopyPlace] = []
    for agent_id, when in sorted(newest.items(), key=lambda i: (-i[1].timestamp(), i[0])):
        old = used is not None and agent_id in used and _outdated(when, now)
        place: CopyPlace = {"agent": agent_id, "date": when.isoformat(), "old": old}
        if used is not None and agent_id not in used:
            place["unused"] = True
        places.append(place)
    for agent_id in sorted((used or set()) - set(newest)):
        place = {"agent": agent_id, "date": None, "old": False}
        if agent_id in info["agent_errors"]:
            place["unreachable"] = True
        places.append(place)
    return places


def _small_check(small: small_backups.CountedStatus, now: datetime) -> Check:
    """The backups between the daily ones: made in time, or why not."""
    last = _parse(small["last"])
    if small["error"]:
        reason = str(small["error"])
        detail = small["detail"]
        return _check("small", WARNING, reason=reason, detail=detail, date=small["failed_at"])
    if last is None:
        return _check("small", INFO, every=small["every"])
    late = now - last > timedelta(hours=2 * small["every"]) + SMALL_GRACE
    return _check("small", WARNING if late else OK, date=small["last"], every=small["every"])


def _situation(check: Check) -> str:
    """What a hidden warning was about; another situation shows it again."""
    values = check["values"]
    if check["key"] == "encryption":
        return ",".join(values.get("agents") or [])
    if check["key"] == "offsite":
        if stale := values.get("stale"):
            return ",".join(stale)
        return "old" if values.get("date") else "none"
    if check["key"] == "restore_test":
        return str(values.get("date") or "")
    if check["key"] == "apps_included":
        return ",".join(values.get("apps") or [])
    if check["key"] == "database_included":
        return "elsewhere" if values.get("elsewhere") else "on"
    if check["key"] == "small_counted":
        return "read" if values.get("read") else "unread"
    # a tool that stopped is not the same as no schedule at all
    return str(values.get("tool") or "on")


def _known(check: Check, hidden: str) -> bool:
    """Whether the hidden warning was about this; fewer apps or places are nothing new."""
    now = _situation(check)
    if check["key"] == "small_counted":
        # "it may count them" was hidden, now it is certain; not the other way round
        return now == hidden or now == "unread"
    if check["key"] in ("apps_included", "offsite"):
        return set(now.split(",")) <= set(hidden.split(","))
    return now == hidden


def mark_hidden(checks: list[Check], hidden: dict[str, str]) -> bool:
    """Mark the warnings a person hid; True when ``hidden`` changed.

    A warning that went away or is about something else now is no longer
    hidden, so the next one is seen.
    """
    changed = False
    for check in checks:
        key = check["key"]
        if key not in hidden:
            continue
        if check["status"] == WARNING and _known(check, hidden[key]):
            check["hidden"] = True
        elif check["status"] != UNKNOWN:
            del hidden[key]
            changed = True
    return changed


def hide(checks: list[Check], key: str, hidden: dict[str, str]) -> bool:
    """Hide a warning. False when it is not one that can be hidden now."""
    check = next((c for c in checks if c["key"] == key), None)
    if key not in HIDEABLE or check is None or check["status"] != WARNING:
        return False
    hidden[key] = _situation(check)
    return True


def summary(checks: list[Check]) -> str:
    """Worst status of a list of checks (unknown, info and hidden ones count as ok)."""
    statuses = {c["status"] for c in checks if not c.get("hidden")}
    if ERROR in statuses:
        return ERROR
    if WARNING in statuses:
        return WARNING
    return OK
