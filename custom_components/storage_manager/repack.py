"""Repack the SQLite database with as little extra disk space as possible.

Measured with SQLite in WAL mode, the way Home Assistant runs it:

* ``VACUUM`` needs about twice the *live* data (file minus free pages) as
  extra space: a temporary copy plus the WAL it is written through.
* With ``temp_store=MEMORY`` the temporary copy lives in RAM, so the disk
  only needs about the live data once, and RAM needs the same.
* With ``auto_vacuum=INCREMENTAL`` free pages are released in small steps
  (``incremental_vacuum``) and the extra space stays at a few megabytes.
  Switching to that mode needs one ordinary ``VACUUM``.

Every write runs on the recorder thread, like Home Assistant's own repack.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
import logging
from pathlib import Path
import sqlite3
from typing import Any, NotRequired, TypedDict

from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError

from .recorder_tasks import async_run_on_recorder

_LOGGER = logging.getLogger(__name__)

MIB = 1024 * 1024
STEP_BYTES = 64 * MIB
HEADROOM = 64 * MIB
AUTO_VACUUM_INCREMENTAL = 2

METHOD_INCREMENTAL = "incremental"
METHOD_VACUUM = "vacuum"
METHOD_MEMORY = "memory"
REPACK_METHODS = (METHOD_INCREMENTAL, METHOD_VACUUM, METHOD_MEMORY)


@dataclass(frozen=True, kw_only=True, slots=True)
class SqliteLayout:
    """Page layout of an SQLite file."""

    page_size: int
    page_count: int
    freelist_count: int
    auto_vacuum: int

    @property
    def file_bytes(self) -> int:
        """Size of the main file."""
        return self.page_size * self.page_count

    @property
    def free_bytes(self) -> int:
        """Bytes in free pages (what a repack gives back)."""
        return self.page_size * self.freelist_count

    @property
    def live_bytes(self) -> int:
        """Bytes in use (what a VACUUM has to copy)."""
        return self.file_bytes - self.free_bytes


def read_layout(path: Path) -> SqliteLayout | None:
    """Read page counts from a read-only connection (blocking)."""
    try:
        conn = sqlite3.connect(f"file:{path}?mode=ro", uri=True, timeout=5)
    except sqlite3.Error:
        return None
    try:
        values = [
            int(conn.execute(f"PRAGMA {name}").fetchone()[0])
            for name in ("page_size", "page_count", "freelist_count", "auto_vacuum")
        ]
    except sqlite3.Error:
        return None
    finally:
        conn.close()
    return SqliteLayout(
        page_size=values[0],
        page_count=values[1],
        freelist_count=values[2],
        auto_vacuum=values[3],
    )


def mem_available(meminfo: Path = Path("/proc/meminfo")) -> int | None:
    """Available RAM in bytes, None where unknown (blocking)."""
    try:
        for line in meminfo.read_text(encoding="ascii").splitlines():
            if line.startswith("MemAvailable:"):
                return int(line.split()[1]) * 1024
    except (OSError, ValueError, IndexError):
        return None
    return None


class Option(TypedDict):
    """What one method needs, in bytes."""

    need: int
    need_ram: NotRequired[int]
    possible: bool


class Plan(TypedDict):
    """How the file can be repacked now."""

    # None: no method fits
    method: str | None
    # what an ordinary repack lacks, and how much smaller the data would
    # have to get for it to fit into the space that is free now
    missing_bytes: int
    reduce_bytes: int
    live_bytes: int
    free_pages_bytes: int
    file_bytes: int
    disk_free: int
    ram_free: int | None
    incremental_ready: bool
    can_convert: bool
    # of the method, or of an ordinary repack when none fits
    need: int
    options: dict[str, Option]


def plan(layout: SqliteLayout, disk_free: int, ram_free: int | None) -> Plan:
    """Pick the repack method that fits (pure function).

    Order: incremental (needs the mode), ordinary VACUUM on disk, VACUUM
    with the temporary copy in RAM. ``convert`` says whether the chosen full
    VACUUM can switch the file to incremental mode on the way.
    """
    live = layout.live_bytes
    ready = layout.auto_vacuum == AUTO_VACUUM_INCREMENTAL
    options: dict[str, Option] = {
        METHOD_INCREMENTAL: {
            "need": min(STEP_BYTES, layout.free_bytes) + HEADROOM,
            "possible": ready,
        },
        METHOD_VACUUM: {"need": int(live * 2.2) + HEADROOM, "possible": True},
        METHOD_MEMORY: {
            "need": int(live * 1.1) + HEADROOM,
            "need_ram": int(live * 1.5),
            "possible": ram_free is not None and ram_free >= int(live * 1.5),
        },
    }
    method: str | None = None
    for name, option in options.items():
        option["possible"] = option["possible"] and disk_free >= option["need"]
        if method is None and option["possible"]:
            method = name
    vacuum_need = options[METHOD_VACUUM]["need"]
    return {
        "method": method,
        "missing_bytes": max(vacuum_need - disk_free, 0),
        "reduce_bytes": max(live - int(max(disk_free - HEADROOM, 0) / 2.2), 0),
        "live_bytes": live,
        "free_pages_bytes": layout.free_bytes,
        "file_bytes": layout.file_bytes,
        "disk_free": disk_free,
        "ram_free": ram_free,
        "incremental_ready": ready,
        "can_convert": not ready and method in (METHOD_VACUUM, METHOD_MEMORY),
        "need": options[method]["need"] if method else vacuum_need,
        "options": options,
    }


def _raw(instance: Any) -> Any:
    """A DBAPI connection from the recorder engine (recorder thread only)."""
    return instance.engine.raw_connection()


def vacuum_job(*, memory: bool, convert: bool) -> Callable[[Any], None]:
    """Full VACUUM, optionally in RAM and switching to incremental mode."""

    def _run(instance: Any) -> None:
        conn = _raw(instance)
        try:
            cursor = conn.cursor()
            if memory:
                cursor.execute("PRAGMA temp_store=MEMORY")
            try:
                if convert:
                    cursor.execute("PRAGMA auto_vacuum=INCREMENTAL")
                cursor.execute("VACUUM")
                conn.commit()
            finally:
                if memory:
                    cursor.execute("PRAGMA temp_store=DEFAULT")
            cursor.execute("PRAGMA wal_checkpoint(TRUNCATE)").fetchall()
        finally:
            conn.close()

    return _run


def incremental_job(pages: int) -> Callable[[Any], None]:
    """Release up to ``pages`` free pages, then shrink the WAL."""

    def _run(instance: Any) -> None:
        conn = _raw(instance)
        try:
            cursor = conn.cursor()
            # every step of the pragma frees one page, so read it to the end
            cursor.execute(f"PRAGMA incremental_vacuum({int(pages)})").fetchall()
            conn.commit()
            cursor.execute("PRAGMA wal_checkpoint(TRUNCATE)").fetchall()
        finally:
            conn.close()

    return _run


async def async_layout(hass: HomeAssistant, path: Path | None) -> SqliteLayout | None:
    """Layout of the recorder file, None for other engines."""
    if path is None:
        return None
    return await hass.async_add_executor_job(read_layout, path)


async def async_plan(hass: HomeAssistant, path: Path | None, disk_free: int) -> Plan | None:
    """Plan a repack for the recorder file, None for other engines."""
    layout = await async_layout(hass, path)
    if layout is None:
        return None
    ram = await hass.async_add_executor_job(mem_available)
    return plan(layout, disk_free, ram)


async def async_repack(
    hass: HomeAssistant,
    path: Path,
    *,
    method: str,
    convert: bool,
    on_progress: Callable[[float], None] | None = None,
) -> None:
    """Repack with the chosen method."""
    if method == METHOD_INCREMENTAL:
        start = await async_layout(hass, path)
        if start is None or not start.freelist_count:
            return
        pages = max(STEP_BYTES // start.page_size, 1)
        total = previous = start.freelist_count
        while True:
            await async_run_on_recorder(hass, incremental_job(pages))
            now = await async_layout(hass, path)
            if now is None or not now.freelist_count:
                break
            if on_progress is not None:
                on_progress(max(0.0, 1 - now.freelist_count / total))
            if now.freelist_count >= previous:  # nothing moved, avoid looping
                _LOGGER.warning("Incremental repack made no progress")
                break
            previous = now.freelist_count
        return
    if method not in (METHOD_VACUUM, METHOD_MEMORY):
        raise HomeAssistantError(f"Unknown repack method {method}")
    await async_run_on_recorder(hass, vacuum_job(memory=method == METHOD_MEMORY, convert=convert))
