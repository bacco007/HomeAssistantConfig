"""Health checks for the database and the backups.

The rules are pure functions over plain dicts so they are easy to test;
the ``async_*`` helpers collect those dicts from Home Assistant.
Several checks follow ideas from HA Housekeeper (MIT licence).
"""

from __future__ import annotations

from datetime import datetime, timedelta
import logging
from statistics import median
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.util import dt as dt_util

from . import backups as backup_mod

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

ATTESTATIONS = ("emergency_kit", "restore_test")


def _check(key: str, status: str, **values: Any) -> dict[str, Any]:
    return {"key": key, "status": status, "values": values}


# ----------------------------------------------------------------------
# database
# ----------------------------------------------------------------------


def growth(samples: list[list[float]], now: float) -> dict[str, Any] | None:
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
    integrity: dict[str, Any] | None,
    statistics_issues: dict[str, Any] | None,
    now: float,
    writers: list[dict[str, Any]] | None = None,
) -> list[dict[str, Any]]:
    """Checks for the recorder database."""
    checks: list[dict[str, Any]] = []
    sqlite = dialect in (None, "sqlite")

    if sqlite and wal_bytes is not None and file_bytes:
        main = max(file_bytes - wal_bytes, 1)
        large = wal_bytes >= WAL_ABSOLUTE or wal_bytes >= main * WAL_SHARE
        checks.append(
            _check(
                "wal", WARNING if large else OK, bytes=wal_bytes, share=round(wal_bytes / main, 3)
            )
        )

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
            )
        )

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
                result=(integrity or {}).get("result"),
                at=(integrity or {}).get("at"),
                details=list((integrity or {}).get("details") or [])[:3],
            )
        )

    checks.append(statistics_check_row(statistics_issues))
    checks.append(writers_check(writers))
    return checks


def statistics_check_row(report: dict[str, Any] | None) -> dict[str, Any]:
    """Health check row for the long-term statistics (statistics_check.async_report).

    A problem Home Assistant reports, or an hour a statistic has twice, needs
    a look. Hours without statistics are only information: Home Assistant did
    not run then, and nothing can fill them.
    """
    if report is None:
        return _check("statistics", UNKNOWN)
    types: dict[str, int] = dict(report.get("types") or {})
    count = sum(types.values())
    duplicates = int(report.get("duplicates") or 0)
    gaps = report.get("gaps") or {}
    if count or duplicates:
        status = WARNING
    elif gaps.get("hours"):
        status = INFO
    else:
        status = OK
    return _check(
        "statistics",
        status,
        count=count,
        types=types,
        items=list(report.get("items") or []),
        more=int(report.get("more") or 0),
        gaps=gaps or None,
        duplicates=report.get("duplicates"),
    )


def find_writers(
    baselines: dict[str, list[float]],
    rates: dict[str, int],
    skip: set[str] | frozenset[str] = frozenset(),
) -> list[dict[str, Any]]:
    """Entities that write far more rows per day than they usually do.

    ``baselines`` maps an entity to [usual rows per day, days seen, last seen].
    A new entity counts only when there is history for others already (so the
    first analysis after installing does not flag everything) and it writes
    very often.
    """
    out: list[dict[str, Any]] = []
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


def writers_check(writers: list[dict[str, Any]] | None) -> dict[str, Any]:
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


async def async_backup_info(hass: HomeAssistant) -> dict[str, Any] | None:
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
    return {
        "recurrence": str(getattr(config.schedule.recurrence, "value", config.schedule.recurrence)),
        "last_attempted": _iso(config.last_attempted_automatic_backup),
        "last_completed": _iso(config.last_completed_automatic_backup),
        "creating": _creating(manager),
        "include_database": bool(config.create_backup.include_database),
        "agent_ids": list(config.create_backup.agent_ids),
        "protected": {k: bool(v.protected) for k, v in (config.agents or {}).items()},
        "local_ids": sorted(local_ids),
        "agent_errors": sorted(errors),
        "backups": [
            {
                "date": b.date,
                "size": max((s.size for s in b.agents.values()), default=0),
                "database_included": bool(b.database_included),
                "agents": {k: bool(v.protected) for k, v in b.agents.items()},
                "failed_agent_ids": list(b.failed_agent_ids or []),
                "automatic": bool(b.with_automatic_settings),
            }
            for b in backups.values()
        ],
    }


def _parse(value: str | None) -> datetime | None:
    return dt_util.parse_datetime(value) if value else None


def backup_checks(
    info: dict[str, Any] | None,
    *,
    disk_free: int,
    attestations: dict[str, str],
    now: datetime,
) -> list[dict[str, Any]]:
    """Checks for the backup setup."""
    if info is None:
        return [_check("backup_integration", UNKNOWN)]
    checks: list[dict[str, Any]] = []
    recurrence = info["recurrence"]
    checks.append(
        _check("schedule", WARNING if recurrence == "never" else OK, recurrence=recurrence)
    )

    items = []
    for backup in info["backups"]:
        when = _parse(backup["date"])
        if when is not None:
            items.append((when, backup))
    items.sort(key=lambda item: item[0], reverse=True)
    with_db = [(w, b) for w, b in items if b["database_included"]]

    limit = BACKUP_MAX_AGE_DAILY if recurrence == "daily" else BACKUP_MAX_AGE_CUSTOM
    if not with_db:
        checks.append(_check("newest", ERROR))
    else:
        age = now - with_db[0][0]
        checks.append(
            _check(
                "newest",
                WARNING if age > limit else OK,
                date=with_db[0][1]["date"],
                hours=int(age.total_seconds() // 3600),
            )
        )

    attempted = _parse(info["last_attempted"])
    completed = _parse(info["last_completed"])
    # a backup that is running now is not a failed attempt
    failed = (
        attempted is not None
        and (completed is None or attempted - completed > ATTEMPT_GRACE)
        and not (info.get("creating") and now - attempted < CREATING_MAX)
    )
    checks.append(
        _check(
            "last_attempt",
            ERROR if failed else (OK if attempted else UNKNOWN),
            attempted=info["last_attempted"],
            completed=info["last_completed"],
        )
    )

    local_ids = set(info["local_ids"])
    offsite = [(w, b) for w, b in items if set(b["agents"]) - local_ids]
    if not offsite:
        checks.append(_check("offsite", WARNING))
    else:
        days = int((now - offsite[0][0]).total_seconds() // DAY)
        checks.append(
            _check(
                "offsite",
                WARNING if timedelta(days=days) > BACKUP_MAX_AGE_CUSTOM else OK,
                date=offsite[0][1]["date"],
                days=days,
            )
        )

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

    remote_agents = [a for a in info["agent_ids"] if a not in local_ids]
    unprotected = sorted(a for a in remote_agents if not info["protected"].get(a, True))
    if not remote_agents:
        checks.append(_check("encryption", UNKNOWN, agents=[]))
    else:
        checks.append(_check("encryption", WARNING if unprotected else OK, agents=unprotected))

    if recurrence == "never":
        # no automatic backups: the setting says nothing yet
        checks.append(_check("database_included", INFO, scheduled=False))
    else:
        checks.append(_check("database_included", OK if info["include_database"] else WARNING))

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


def summary(checks: list[dict[str, Any]]) -> str:
    """Worst status of a list of checks (unknown and info count as ok)."""
    statuses = {c["status"] for c in checks}
    if ERROR in statuses:
        return ERROR
    if WARNING in statuses:
        return WARNING
    return OK
