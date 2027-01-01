"""Safety chain before anything is deleted from the database.

1. Enough free space for the work and for a backup.
2. A full SQLite ``PRAGMA integrity_check``; a clean result is reused
   for three days, a damaged database stops the deletion.
3. A verified backup of Home Assistant including the database. A backup
   with the database that is at most ten minutes old is reused.

The chain follows ideas from HA Housekeeper (MIT licence).
"""

from __future__ import annotations

from collections.abc import Callable
from datetime import datetime, timedelta
import logging
from pathlib import Path
import sqlite3
import time
from typing import Any, NotRequired, TypedDict

from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.util import dt as dt_util

from . import backups as backup_mod
from .const import LOCAL_BACKUP_AGENTS
from .store import Integrity, ManagerStore

_LOGGER = logging.getLogger(__name__)

MIB = 1024 * 1024
MIN_FREE = 512 * MIB
# below this much free space the emergency path offers deletions in small
# steps without a backup (after an explicit confirmation)
EMERGENCY_BELOW = 2 * MIN_FREE
# the floor for one small step of the emergency path
EMERGENCY_MIN_FREE = 64 * MIB
# the most one step writes at a time: the recorder's purge and the event
# deletion work in batches, so even a large entity is many small steps
EMERGENCY_STEP_BYTES = 16 * MIB
INTEGRITY_MAX_AGE = 3 * 86400
INTEGRITY_TIMEOUT = 15 * 60
INTEGRITY_MAX_ERRORS = 10
# a backup this fresh stands in for a new one (two cleanups in a row); an
# older one would miss the rows written since, which may be among those deleted
BACKUP_REUSE_AGE = timedelta(minutes=10)
BACKUP_META_KEY = "storage_manager"
BACKUP_META_VALUE = backup_mod.BEFORE_CLEANUP

RESULT_OK = "ok"
RESULT_CORRUPT = "corrupt"
RESULT_TIMEOUT = "timeout"
RESULT_ERROR = "error"
RESULT_UNSUPPORTED = "unsupported"


class Checked(Integrity):
    """The result of an integrity check, just now or a recent one."""

    # a result from before; left out when there is no file to check
    cached: NotRequired[bool]


class Copy(TypedDict):
    """A backup that holds the database."""

    backup_id: str
    name: str
    date: str
    # where it is stored
    agents: list[str]
    # made now, not reused
    created: bool


class Space(TypedDict):
    """The free space the deletion needs, in bytes."""

    need: int
    free: int
    ok: bool
    work: int
    backup: int
    # what the size of the backup is taken from: "previous" or "file"; None without one
    backup_source: str | None
    # the database is on a server: its own disk cannot be seen
    server: bool
    # room for the undo file (safety_service.py)
    undo: NotRequired[int]


class PlannedBackup(TypedDict):
    """What the chain would do about a backup."""

    # "not_needed", "disabled", "reuse", "create" or "unavailable"; of
    # safety_service.py also "undo", "stop_no_copy" and "without_database"
    action: str
    # the one it reuses
    name: NotRequired[str]
    date: NotRequired[str]
    # where a new one goes
    agents: NotRequired[list[str]]
    # a full backup is made when the undo file is not possible
    fallback: NotRequired[bool]


class ChainPlan(TypedDict):
    """What the chain would do, for the preview."""

    space: Space
    # "cached", "run" or RESULT_UNSUPPORTED
    integrity: str
    backup: PlannedBackup


class SpaceStep(TypedDict):
    """There is enough room."""

    step: str
    result: str
    need: int
    free: int
    server: bool
    emergency: bool


class IntegrityStep(Checked):
    """The database is not known to be damaged."""

    step: str


class BackupStep(Copy):
    """There is a backup with the database."""

    step: str
    result: str


class Blocked(TypedDict):
    """Why a deletion did not run."""

    # the reason of a SafetyError: a translation key
    reason: str
    detail: str


class Chain(TypedDict):
    """The steps the chain went through."""

    steps: list[SpaceStep | IntegrityStep | BackupStep]
    # None: none was wanted
    backup: Copy | None


class SafetyError(HomeAssistantError):
    """A step of the safety chain failed; ``reason`` is a translation key."""

    def __init__(self, reason: str, detail: str = "") -> None:
        """Initialize."""
        super().__init__(f"{reason}: {detail}" if detail else reason)
        self.reason = reason
        self.detail = detail


# ----------------------------------------------------------------------
# free space
# ----------------------------------------------------------------------


WORK_FACTOR = 3
BACKUP_MARGIN = 1.1


def work_space(live_bytes: int, delete_bytes: int, floor: int = MIN_FREE) -> int:
    """Room the deletion itself needs.

    Deleting rows writes the touched pages to the write-ahead log and frees
    pages inside the file; the file does not grow. A few times the deleted
    bytes is plenty, half of the data is the upper bound (HA Housekeeper's
    rule) and 512 MB the floor.
    """
    return max(floor, min(live_bytes // 2, delete_bytes * WORK_FACTOR))


def space_needed(*, live_bytes: int, delete_bytes: int, backup_bytes: int) -> int:
    """Free space the deletion needs: work space plus room for a new backup."""
    return work_space(live_bytes, delete_bytes) + backup_bytes


# ----------------------------------------------------------------------
# integrity
# ----------------------------------------------------------------------


def integrity_check(path: Path, timeout: float = INTEGRITY_TIMEOUT) -> Integrity:
    """Full integrity check on a read-only connection (blocking).

    A database too large for the full check in ``timeout`` gets SQLite's
    quick check instead (it skips the index cross-checks, but finds damaged
    pages and broken records); only when that runs out of time as well the
    result is a timeout, and a deletion stops (outside the emergency path).
    """
    first = _pragma(path, "integrity_check", timeout)
    if first["result"] != RESULT_TIMEOUT:
        return first
    quick = _pragma(path, "quick_check", timeout)
    if quick["result"] == RESULT_OK:
        return {"result": RESULT_OK, "details": [], "quick": True}
    return quick


def _pragma(path: Path, pragma: str, timeout: float) -> Integrity:
    deadline = time.monotonic() + timeout
    try:
        conn = sqlite3.connect(f"file:{path}?mode=ro", uri=True, timeout=30)
    except sqlite3.Error as err:
        return {"result": RESULT_ERROR, "details": [str(err)]}
    conn.set_progress_handler(lambda: int(time.monotonic() > deadline), 1000)
    try:
        rows = conn.execute(f"PRAGMA {pragma}({INTEGRITY_MAX_ERRORS})").fetchall()
    except sqlite3.OperationalError as err:
        if "interrupt" in str(err):
            return {"result": RESULT_TIMEOUT, "details": []}
        return {"result": RESULT_ERROR, "details": [str(err)]}
    except sqlite3.DatabaseError as err:
        # "database disk image is malformed" and friends
        return {"result": RESULT_CORRUPT, "details": [str(err)]}
    finally:
        conn.close()
    lines = [str(row[0]) for row in rows]
    if lines == ["ok"]:
        return {"result": RESULT_OK, "details": []}
    return {"result": RESULT_CORRUPT, "details": lines[:INTEGRITY_MAX_ERRORS]}


def integrity_fresh(cached: Integrity | None, now: float) -> bool:
    """A clean result that is recent enough to skip the check."""
    return bool(
        cached
        and cached.get("result") == RESULT_OK
        and now - float(cached.get("at") or 0) < INTEGRITY_MAX_AGE
    )


async def async_integrity(
    hass: HomeAssistant, path: Path | None, store: ManagerStore, *, force: bool = False
) -> Checked:
    """Integrity of the recorder file, reusing a recent clean result.

    A file known to be damaged stays so until a check says it is healthy:
    one that ran out of time or could not run settles nothing.
    """
    if path is None:
        return {"result": RESULT_UNSUPPORTED, "details": []}
    cached = store.data.integrity
    if cached and not force and integrity_fresh(cached, time.time()):
        return {**cached, "cached": True}
    result = await hass.async_add_executor_job(integrity_check, path)
    if (
        cached
        and cached.get("result") == RESULT_CORRUPT
        and result["result"] in (RESULT_TIMEOUT, RESULT_ERROR)
    ):
        _LOGGER.warning(
            "The integrity check of the damaged database did not finish (%s): it still counts "
            "as damaged",
            result["result"],
        )
        return {**cached, "cached": True}
    result["at"] = time.time()
    store.data.integrity = result
    store.schedule_save()
    return {**result, "cached": False}


# ----------------------------------------------------------------------
# backup
# ----------------------------------------------------------------------


def backup_targets(manager: Any) -> tuple[list[str], str | None]:
    """Where the safety backup goes: the automatic-backup locations, else local."""
    available = set(getattr(manager, "backup_agents", {}) or {})
    config = getattr(getattr(manager, "config", None), "data", None)
    create = getattr(config, "create_backup", None)
    configured = [a for a in (getattr(create, "agent_ids", None) or []) if a in available]
    if configured:
        return configured, getattr(create, "password", None)
    local = [a for a in (getattr(manager, "local_backup_agents", {}) or {}) if a in available]
    local += [a for a in LOCAL_BACKUP_AGENTS if a in available and a not in local]
    return local[:1], None


def backup_locations(manager: Any) -> set[str]:
    """Where the automatic backups go, whether these places are there now or not."""
    config = getattr(getattr(manager, "config", None), "data", None)
    return set(getattr(getattr(config, "create_backup", None), "agent_ids", None) or [])


def backup_password(manager: Any) -> str | None:
    """The key of the automatic backups, also while none of their locations is there.

    Home Assistant uploads a backup without a password as it is, so a missing
    location must not decide whether a copy elsewhere is encrypted.
    """
    config = getattr(getattr(manager, "config", None), "data", None)
    return getattr(getattr(config, "create_backup", None), "password", None)


def _usable(backup: Any, addon: str | None = None) -> bool:
    agents = set(getattr(backup, "agents", {}) or {})
    failed = set(getattr(backup, "failed_agent_ids", []) or [])
    addons = {getattr(a, "slug", None) for a in getattr(backup, "addons", []) or []}
    return bool(
        getattr(backup, "database_included", False)
        and getattr(backup, "homeassistant_included", False)
        and agents - failed
        and (addon is None or addon in addons)
    )


def _small(backup: Any) -> bool:
    meta = getattr(backup, "extra_metadata", None) or {}
    return bool(meta.get(BACKUP_META_KEY) == backup_mod.SMALL)


def _series(backup: Any) -> bool:
    meta = getattr(backup, "extra_metadata", None) or {}
    return bool(meta.get(backup_mod.META_SERIES))


def _when(backup: Any) -> datetime | None:
    return dt_util.parse_datetime(str(getattr(backup, "date", "")))


def _describe(backup: Any, *, created: bool) -> Copy:
    agents = set(getattr(backup, "agents", {}) or {})
    failed = set(getattr(backup, "failed_agent_ids", []) or [])
    return {
        "backup_id": backup.backup_id,
        "name": backup.name,
        "date": backup.date,
        "agents": sorted(agents - failed),
        "created": created,
    }


async def async_recent_backup(
    hass: HomeAssistant, max_age: timedelta = BACKUP_REUSE_AGE, addon: str | None = None
) -> Copy | None:
    """Newest usable backup with the database (and ``addon``) that is recent enough."""
    manager = backup_mod.backup_manager(hass)
    if manager is None:
        return None
    backups, _errors = await manager.async_get_backups()
    limit = dt_util.utcnow() - max_age
    ours = await backup_mod.async_own(hass, certain=True)
    best: tuple[datetime, Any] | None = None
    for backup in backups.values():
        when = _when(backup)
        # one of the small schedule, or of a series that keeps a number, may be
        # deleted by its next one; another installation's holds nothing of this
        if when is None or when < limit or not _usable(backup, addon):
            continue
        if _small(backup) or _series(backup) or not ours(backup):
            continue
        if best is None or when > best[0]:
            best = (when, backup)
    return _describe(best[1], created=False) if best else None


async def async_backup_size(hass: HomeAssistant, fallback: int) -> tuple[int, str]:
    """Expected size of a new backup: the newest one with the database, else the file."""
    manager = backup_mod.backup_manager(hass)
    if manager is not None:
        backups, _errors = await manager.async_get_backups()
        ours = await backup_mod.async_own(hass)
        dated = [
            (when, b)
            for b in backups.values()
            if getattr(b, "database_included", False)
            and ours(b)
            and not _small(b)
            and (when := _when(b)) is not None
        ]
        if dated:
            newest = max(dated, key=lambda item: item[0])[1]
            size = max((s.size for s in newest.agents.values()), default=0)
            if size:
                return int(size * BACKUP_MARGIN), "previous"
    return fallback, "file"


async def async_create_backup(hass: HomeAssistant, addon: str | None = None) -> Copy:
    """Create a backup of Home Assistant with the database and verify it.

    ``addon``: the add-on that runs the database (MariaDB add-on); its data
    is the database, so the backup includes it.
    """
    manager = backup_mod.backup_manager(hass)
    if manager is None:
        raise SafetyError("backup_unavailable")
    agent_ids, password = backup_targets(manager)
    if not agent_ids:
        raise SafetyError("backup_no_location")
    started = dt_util.utcnow() - timedelta(minutes=1)
    name = f"Storage Manager {dt_util.now().strftime('%Y-%m-%d %H:%M')}"
    try:
        await manager.async_create_backup(
            agent_ids=agent_ids,
            extra_metadata={BACKUP_META_KEY: BACKUP_META_VALUE},
            include_addons=[addon] if addon else None,
            include_all_addons=False,
            include_database=True,
            include_folders=None,
            include_homeassistant=True,
            name=name,
            password=password,
        )
    except Exception as err:  # noqa: BLE001 - any failure stops the deletion
        raise SafetyError("backup_failed", str(err)) from err

    backups, _errors = await manager.async_get_backups()
    for backup in backups.values():
        meta = getattr(backup, "extra_metadata", {}) or {}
        ours = meta.get(BACKUP_META_KEY) == BACKUP_META_VALUE or backup.name == name
        when = _when(backup)
        if ours and when is not None and when >= started and _usable(backup, addon):
            _LOGGER.info("Safety backup %s created", backup.name)
            return _describe(backup, created=True)
    raise SafetyError("backup_not_verified")


# ----------------------------------------------------------------------
# chain
# ----------------------------------------------------------------------


async def async_plan(
    hass: HomeAssistant,
    *,
    path: Path | None,
    store: ManagerStore,
    db_size: int,
    live_bytes: int,
    delete_bytes: int,
    disk_free: int,
    backup_enabled: bool,
    backup_needed: bool = True,
    server: bool = False,
    addon: str | None = None,
) -> ChainPlan:
    """What the chain would do, without doing it (for the preview).

    ``server``: MariaDB or PostgreSQL. Their deletions need room on the
    database server, which Storage Manager cannot see; only what is written
    here (the backup) is checked against this disk.
    """
    use_backup = backup_enabled and backup_needed
    recent = await async_recent_backup(hass, addon=addon) if use_backup else None
    backup_bytes, backup_source = (
        await async_backup_size(hass, db_size) if use_backup and recent is None else (0, None)
    )
    work = 0 if server else work_space(live_bytes, delete_bytes)
    need = work + backup_bytes
    manager = backup_mod.backup_manager(hass)
    agents = backup_targets(manager)[0] if manager is not None else []
    integrity = (
        RESULT_UNSUPPORTED
        if path is None
        else ("cached" if integrity_fresh(store.data.integrity, time.time()) else "run")
    )
    if not backup_needed:
        backup: PlannedBackup = {"action": "not_needed"}
    elif not backup_enabled:
        backup = {"action": "disabled"}
    elif recent is not None:
        backup = {"action": "reuse", "name": recent["name"], "date": recent["date"]}
    elif agents:
        backup = {"action": "create", "agents": agents}
    else:
        backup = {"action": "unavailable"}
    return {
        "space": {
            "need": need,
            "free": disk_free,
            "ok": disk_free >= need,
            "work": work,
            "backup": backup_bytes,
            "backup_source": backup_source,
            "server": server,
        },
        "integrity": integrity,
        "backup": backup,
    }


async def async_run(
    hass: HomeAssistant,
    *,
    path: Path | None,
    store: ManagerStore,
    db_size: int,
    live_bytes: int,
    delete_bytes: int,
    disk_free: int,
    backup: bool,
    on_step: Callable[[str], None] | None = None,
    server: bool = False,
    emergency: bool = False,
    addon: str | None = None,
    in_backup: bool = True,
) -> Chain:
    """Run the chain. Raises SafetyError when the deletion must not run.

    ``server`` as in ``async_plan``: no work space on this disk.
    ``in_backup``: a backup of Home Assistant holds the database. When it
    does not (a database server elsewhere), a backup would protect nothing:
    the deletion stops instead of reporting a backup that has no copy.
    ``emergency``: one small step of the emergency path; ``delete_bytes`` is
    the largest step and the floor is EMERGENCY_MIN_FREE instead of MIN_FREE.
    """
    steps: list[SpaceStep | IntegrityStep | BackupStep] = []
    if backup and not in_backup:
        raise SafetyError("backup_without_database", "")

    def step(key: str) -> None:
        if on_step is not None:
            on_step(key)

    recent = await async_recent_backup(hass, addon=addon) if backup else None
    backup_bytes = (await async_backup_size(hass, db_size))[0] if backup and recent is None else 0
    floor = EMERGENCY_MIN_FREE if emergency else MIN_FREE
    need = backup_bytes if server else work_space(live_bytes, delete_bytes, floor) + backup_bytes
    if disk_free < need:
        raise SafetyError("no_space", f"{need}")
    steps.append(
        {
            "step": "space",
            "result": RESULT_OK,
            "need": need,
            "free": disk_free,
            "server": server,
            "emergency": emergency,
        }
    )

    step("integrity")
    integrity = await async_integrity(hass, path, store)
    if integrity["result"] == RESULT_CORRUPT:
        raise SafetyError("corrupt", "; ".join(integrity.get("details") or []))
    if integrity["result"] == RESULT_ERROR:
        # the file could not be checked (locked, unreadable): no deletion on a guess
        raise SafetyError("integrity_error", "; ".join(integrity.get("details") or []))
    if integrity["result"] == RESULT_TIMEOUT and not emergency:
        # not even the quick check finished: no deletion on a guess (the emergency
        # path goes on: with the disk full, the database is at risk anyway)
        raise SafetyError("integrity_timeout", "")
    steps.append({"step": "integrity", **integrity})

    backup_info: Copy | None = None
    if backup:
        step("backup")
        backup_info = recent or await async_create_backup(hass, addon)
        steps.append({"step": "backup", "result": RESULT_OK, **backup_info})
    return {"steps": steps, "backup": backup_info}
