"""Backups Home Assistant's own schedule does not make.

Two ways to see them:

- **By their result.** Nearly every tool (apps, integrations, automations)
  creates ordinary Home Assistant backups. When those arrive in a rhythm,
  something makes them regularly, whatever it is (``rhythm``).
- **By what a tool reports.** Three apps copy the backups off the device past
  Home Assistant and post a sensor about it. Home Assistant does not know
  those copies, so only the sensor tells of them (``READERS``).

A sensor posted by an app is gone after a restart of Home Assistant until the
app posts it again, so what it said last is kept in the store. Its dates age
like all others: when the tool stops, the checks warn again.

Auto Backup is a case of its own (``auto_backup``): an integration whose
actions make ordinary Home Assistant backups, so their dates are known. Its
sensors add who made them, and the reason when one failed. They survive a
restart, so nothing is stored.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from datetime import datetime, timedelta
from statistics import median_low
import time
from typing import TYPE_CHECKING, Any, TypedDict

from homeassistant.const import STATE_UNAVAILABLE, STATE_UNKNOWN
from homeassistant.core import HomeAssistant, State
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.hassio import is_hassio
from homeassistant.util import dt as dt_util

from . import addons
from .store import KnownTool, ToolReport

if TYPE_CHECKING:
    from .store import ManagerData

# a sensor that did not come back for this long: the app was removed
FORGET_AFTER = 30 * 86400
# "still there" is written at most this often
SEEN_EVERY = 86400

# a rhythm needs this many backups; a week and a day is the longest gap in it
RHYTHM_MIN = 3
RHYTHM_NEWEST = 5
RHYTHM_MAX_GAP = timedelta(days=8)
RHYTHM_SPREAD = 2.5
# several backups within this time are one (a full one and a partial one, say)
RHYTHM_SAME = timedelta(hours=3)
RHYTHM_GRACE = timedelta(hours=12)

AUTO_BACKUP = "auto_backup"
# the Supervisor puts the id of the app's repository in front
GOOGLE_DRIVE_SLUG = "_hassio_google_drive_backup"
ERROR_LENGTH = 200


class Tool(KnownTool):
    """A tool with a known backup."""

    tool: str


class AutoBackup(TypedDict):
    """What Auto Backup reports."""

    last: str | None
    # its last failure and why, when no backup worked since
    failed: str | None
    error: str | None
    # backups it will delete on their date
    expiring: int


class CountedBy(TypedDict):
    """The app that counts backups it did not make among its own."""

    # None: the Supervisor did not say which apps are there
    slug: str | None
    # its settings could be read
    read: bool


def _date(value: Any) -> str | None:
    """A sensor's date as ISO text with a time zone; None for "never" and the like."""
    if not isinstance(value, str):
        return None
    try:
        parsed = dt_util.parse_datetime(value)
    except ValueError:  # looks like a date, but is none ("0000-00-00 00:00")
        return None
    if parsed is None:
        return None
    if parsed.tzinfo is None:
        # the apps write the local time of the installation
        parsed = parsed.replace(tzinfo=dt_util.DEFAULT_TIME_ZONE)
    return parsed.isoformat()


def _count(value: Any) -> int:
    try:
        return int(value)
    except (TypeError, ValueError):
        return 0


def _google_drive(state: str, attrs: Mapping[str, Any]) -> ToolReport | None:
    """Google Drive Backup (sabeechen/hassio-google-drive-backup)."""
    if "backups_in_google_drive" in attrs:
        copies, last = attrs["backups_in_google_drive"], attrs.get("last_backup")
        uploaded = attrs.get("last_uploaded")
    elif "snapshots_in_google_drive" in attrs:
        # its older sensor has no date of the last upload
        copies, last = attrs["snapshots_in_google_drive"], attrs.get("last_snapshot")
        uploaded = None
    else:
        return None
    return {
        "last": _date(last),
        "offsite": _date(uploaded) if _count(copies) else None,
        "problem": state == "error",
    }


def _samba(state: str, attrs: Mapping[str, Any]) -> ToolReport | None:
    """Samba Backup (thomasmauerer/hassio-addons)."""
    if "backups_remote" not in attrs:
        return None
    last = _date(attrs.get("last_backup"))
    return {
        "last": last,
        # it notes the date only after the copy arrived on the share
        "offsite": last if _count(attrs["backups_remote"]) else None,
        "problem": state == "FAILED",
    }


def _onedrive(state: str, attrs: Mapping[str, Any]) -> ToolReport | None:
    """OneDrive Backup (lavinir/hassio-onedrive-backup)."""
    if "Last OneDrive backup date" not in attrs and "Backups in OneDrive" not in attrs:
        return None
    local = _date(attrs.get("Last Local backup date"))
    offsite = _date(attrs.get("Last OneDrive backup date"))
    return {
        "last": max((d for d in (local, offsite) if d), key=_when, default=None),
        "offsite": offsite,
        "problem": state.lower() in ("stale", "recoverymode", "recovery_mode"),
    }


Reader = Callable[[str, Mapping[str, Any]], ToolReport | None]

# tool -> (its sensors, how to read them)
READERS: dict[str, tuple[tuple[str, ...], Reader]] = {
    "google_drive_backup": (("sensor.backup_state", "sensor.snapshot_backup"), _google_drive),
    "samba_backup": (("sensor.samba_backup",), _samba),
    "onedrive_backup": (("sensor.onedrivebackup",), _onedrive),
}


def _when(value: str) -> datetime:
    return dt_util.parse_datetime(value, raise_on_error=True)


def read(hass: HomeAssistant) -> dict[str, ToolReport]:
    """What the tools' sensors say now: tool -> last backup, copy elsewhere, problem."""
    found: dict[str, ToolReport] = {}
    for tool, (entity_ids, reader) in READERS.items():
        for entity_id in entity_ids:
            state = hass.states.get(entity_id)
            if state is None or state.state in (STATE_UNAVAILABLE, STATE_UNKNOWN):
                continue
            if (report := reader(state.state, state.attributes)) is not None:
                found[tool] = report
                break
    return found


def current(hass: HomeAssistant, data: ManagerData) -> tuple[list[Tool], bool]:
    """The tools with a known backup, newest first, and whether the store changed."""
    now = time.time()
    known = data.external_backups
    changed = False
    for tool, report in read(hass).items():
        before = known.get(tool)
        same = before is not None and {k: before.get(k) for k in report} == report
        if not same or now - float(before.get("seen") or 0 if before else 0) > SEEN_EVERY:
            known[tool] = {**report, "seen": now}
            changed = True
    for tool in [t for t, r in known.items() if now - float(r.get("seen") or 0) > FORGET_AFTER]:
        del known[tool]
        changed = True
    dated: list[tuple[str, Tool]] = [
        (last, {"tool": t, **r})
        for t, r in known.items()
        if t in READERS and (last := _date(r.get("last")))
    ]
    dated.sort(key=lambda item: _when(item[0]), reverse=True)
    return [tool for _last, tool in dated], changed


def auto_backup(hass: HomeAssistant) -> AutoBackup | None:
    """What Auto Backup (jcwillox/hass-auto-backup) reports; None without it.

    ``last`` is its last backup, ``failed`` and ``error`` its last failure when
    no backup worked since, ``expiring`` how many backups it will delete on
    their date (0 when that is switched off in its options).
    """
    entries = hass.config_entries.async_loaded_entries(AUTO_BACKUP)
    if not entries:
        return None
    registry = er.async_get(hass)

    def sensor(key: str) -> State | None:
        entity_id = registry.async_get_entity_id("sensor", AUTO_BACKUP, key)
        return hass.states.get(entity_id) if entity_id else None

    success, failure, monitored = (
        sensor(key) for key in ("last-success", "last-failure", "monitored")
    )
    last = _date(success.state) if success else None
    failed = _date(failure.state) if failure else None
    if failed and last and _when(failed) <= _when(last):
        failed = None
    error = failure.attributes.get("error") if failure and failed else None
    purges = entries[0].options.get("auto_purge", True)
    return {
        "last": last,
        "failed": failed,
        "error": str(error)[:ERROR_LENGTH] if error else None,
        "expiring": _count(monitored.state) if monitored and purges else 0,
    }


async def async_counts_ours(hass: HomeAssistant) -> CountedBy | None:
    """Google Drive Backup when it counts backups it did not make; None when not.

    Read in its code (0.112.1): unless ``ignore_other_backups`` is on, every
    backup on this device takes one of its places (4 here and 4 in Google
    Drive by default), and it deletes the oldest beyond them, full ones too.
    ``read`` is False when the Supervisor did not give its settings, and
    ``slug`` None when it did not even say which apps are there.
    """
    installed = await addons.async_installed(hass)
    if installed is None and is_hassio(hass):
        return {"slug": None, "read": False}
    app = next(
        (
            a
            for a in installed or []
            if a["slug"].endswith(GOOGLE_DRIVE_SLUG) and a["state"] != "stopped"
        ),
        None,
    )
    if app is None:
        return None
    options = await addons.async_options(hass, app["slug"])
    if options is None:
        return {"slug": app["slug"], "read": False}
    # its older names still count when they are set
    # (with delete_ignored_after_days it still deletes them by age: the user's own choice)
    if options.get("ignore_other_backups", options.get("ignore_other_snapshots")):
        return None
    here = options.get("max_backups_in_ha", options.get("max_snapshots_in_hassio", 4))
    there = options.get(
        "max_backups_in_google_drive", options.get("max_snapshots_in_google_drive", 4)
    )
    if not here and not there and not options.get("delete_after_upload"):
        # 0: it keeps every backup
        return None
    return {"slug": app["slug"], "read": True}


def rhythm(dates: list[datetime]) -> timedelta | None:
    """The usual time between these backups; None when they follow no rhythm.

    ``dates`` are newest first. Whether the newest is recent is not looked at.
    """
    apart: list[datetime] = []
    for when in dates:
        if not apart or apart[-1] - when > RHYTHM_SAME:
            apart.append(when)
        if len(apart) == RHYTHM_NEWEST:
            break
    if len(apart) < RHYTHM_MIN:
        return None
    gaps = [newer - older for newer, older in zip(apart, apart[1:], strict=False)]
    usual = timedelta(seconds=median_low(g.total_seconds() for g in gaps))
    if max(gaps) > min(RHYTHM_MAX_GAP, usual * RHYTHM_SPREAD):
        return None
    return usual


def due_after(usual: timedelta) -> timedelta:
    """How old the newest backup of such a rhythm may get."""
    return usual * 1.5 + RHYTHM_GRACE
