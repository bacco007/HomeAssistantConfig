"""Scanner for known space hogs inside the configuration directory.

Only paths from a fixed catalogue can ever be deleted, and only after
resolving them and checking that they stay inside the config directory.
"""

from __future__ import annotations

from collections.abc import Callable, Collection
from dataclasses import dataclass
import logging
import os
from pathlib import Path
import shutil
import time
from typing import NotRequired, TypedDict

from homeassistant.core import HomeAssistant

_LOGGER = logging.getLogger(__name__)

LARGE_FILE_MIN = 50 * 1024 * 1024
LARGE_FILE_LIMIT = 10
SKIP_DIRS = {".storage", "custom_components", ".git", "deps", "backups", "tts"}


@dataclass(frozen=True, kw_only=True)
class HogDefinition:
    """A known category of reclaimable files."""

    key: str
    # glob patterns relative to the config dir
    patterns: tuple[str, ...]
    # "safe": regenerated automatically; "review": the user should look first
    safety: str
    # delete the matched directory itself (True) or only its contents (False)
    remove_dir: bool = False
    # use a Home Assistant action instead of deleting files
    via_action: tuple[str, str] | None = None
    # every match must pass this check (a name alone can be someone's own file)
    accept: Callable[[Path], bool] | None = None


ELF_MAGIC = b"\x7fELF"


def is_core_dump(path: Path) -> bool:
    """A real crash dump: a regular file that starts like an ELF core file."""
    try:
        if not path.is_file():
            return False
        with path.open("rb") as handle:
            return handle.read(4) == ELF_MAGIC
    except OSError:
        return False


HOG_DEFINITIONS: tuple[HogDefinition, ...] = (
    HogDefinition(
        key="esphome_build",
        patterns=("esphome/.esphome/build", "esphome/.esphome/platformio"),
        safety="safe",
        remove_dir=True,
    ),
    HogDefinition(
        key="tts_cache",
        patterns=("tts",),
        safety="safe",
        via_action=("tts", "clear_cache"),
    ),
    HogDefinition(
        key="rotated_logs",
        patterns=(
            "home-assistant.log.[0-9]*",
            "home-assistant.log.old",
            "home-assistant.log.fault",
        ),
        # the previous run's log is often needed to debug a crash
        safety="review",
    ),
    HogDefinition(
        key="corrupt_databases",
        patterns=("home-assistant_v2.db.corrupt.*",),
        safety="review",
    ),
    HogDefinition(
        key="zigbee2mqtt_logs",
        patterns=("zigbee2mqtt/log",),
        safety="safe",
    ),
    # the Undo files are not offered: deleting them takes away Undo, and they go
    # by themselves after 14 days or beyond 1 GB (undo.prune)
    HogDefinition(
        key="core_dumps",
        patterns=("core", "core.[0-9]*"),
        safety="safe",
        # "core.1.yaml" is a name people use; only real ELF core files count
        accept=is_core_dump,
    ),
)
HOGS_BY_KEY = {h.key: h for h in HOG_DEFINITIONS}
# what the cleanup takes without a look at it, and a person can keep instead
KEEPABLE = tuple(h.key for h in HOG_DEFINITIONS if h.safety == "safe")


def _stats(path: Path) -> list[os.stat_result]:
    """The regular files of a file or a folder tree, not following symlinks."""
    try:
        if path.is_symlink():
            return []
        if path.is_file():
            return [path.stat()]
        out = []
        for root, dirs, files in os.walk(path, followlinks=False):
            dirs[:] = [d for d in dirs if not (Path(root) / d).is_symlink()]
            for name in files:
                fp = Path(root) / name
                try:
                    if not fp.is_symlink():
                        out.append(fp.stat())
                except OSError:
                    continue
        return out
    except OSError:
        return []


def _size(path: Path) -> int:
    """Size of a file or directory tree, not following symlinks."""
    return sum(st.st_size for st in _stats(path))


def _files(path: Path) -> tuple[int, float | None]:
    """How many files and when the oldest last changed, of a file or a folder tree.

    A folder's own time moves whenever a file in it comes or goes, so the
    files inside count.
    """
    stats = _stats(path)
    return len(stats), min((st.st_mtime for st in stats), default=None)


def _inside(base: Path, candidate: Path) -> bool:
    try:
        candidate.resolve().relative_to(base.resolve())
    except (ValueError, OSError):
        return False
    return candidate.resolve() != base.resolve()


def _matches(config_dir: Path, hog: HogDefinition) -> list[Path]:
    found: list[Path] = []
    for pattern in hog.patterns:
        for match in config_dir.glob(pattern):
            if match.exists() and not match.is_symlink() and _inside(config_dir, match):
                if hog.accept is not None and not hog.accept(match):
                    continue
                found.append(match)
    return found


def matches(config_dir: str, key: str) -> list[Path]:
    """What a catalogued category holds now (blocking)."""
    return _matches(Path(config_dir), HOGS_BY_KEY[key])


class Hog(TypedDict):
    """What a known category of files takes now."""

    key: str
    safety: str
    size_bytes: int
    # the panel says how many and how old; names only unfolded
    count: int
    oldest: float | None
    # the first matches, and how many there are: the panel says how many are not listed
    paths: list[str]
    path_count: int
    # a person keeps it (with_kept)
    kept: NotRequired[bool]


class LargeFile(TypedDict):
    """A large file no category knows."""

    path: str
    size_bytes: int


class Scan(TypedDict):
    """What a walk through the configuration folder found."""

    scanned_at: float
    hogs: list[Hog]
    large_files: list[LargeFile]
    # what the cleanup takes when no category is named
    reclaimable_safe: int
    config_dir_bytes: int


def scan(config_dir: str) -> Scan:
    """Scan the config dir (blocking)."""
    base = Path(config_dir)
    hogs: list[Hog] = []
    for hog in HOG_DEFINITIONS:
        paths = _matches(base, hog)
        size = sum(_size(p) for p in paths)
        if size <= 0:
            continue
        counted = [_files(p) for p in paths]
        times = [t for _n, t in counted if t is not None]
        hogs.append(
            {
                "key": hog.key,
                "safety": hog.safety,
                "size_bytes": size,
                "count": sum(n for n, _t in counted),
                "oldest": min(times) if times else None,
                "paths": [str(p.relative_to(base)) for p in paths][:20],
                "path_count": len(paths),
            }
        )
    hogs.sort(key=lambda h: h["size_bytes"], reverse=True)

    known = {p.resolve() for h in HOG_DEFINITIONS for p in _matches(base, h)}
    large: list[LargeFile] = []
    for root, dirs, files in os.walk(base, followlinks=False):
        rel_root = Path(root).relative_to(base)
        if rel_root.parts and rel_root.parts[0] in SKIP_DIRS:
            dirs[:] = []
            continue
        dirs[:] = [d for d in dirs if not d.startswith(".") or d == ".esphome"]
        for name in files:
            fp = Path(root) / name
            if name.startswith("home-assistant_v2.db"):
                continue
            try:
                if fp.is_symlink():
                    continue
                size = fp.stat().st_size
            except OSError:
                continue
            if size < LARGE_FILE_MIN:
                continue
            if any(parent in known for parent in (fp.resolve(), *fp.resolve().parents)):
                continue
            large.append({"path": str(fp.relative_to(base)), "size_bytes": size})
    large.sort(key=lambda f: f["size_bytes"], reverse=True)

    return {
        "scanned_at": time.time(),
        "hogs": hogs,
        "large_files": large[:LARGE_FILE_LIMIT],
        "reclaimable_safe": sum(h["size_bytes"] for h in hogs if h["safety"] == "safe"),
        "config_dir_bytes": _size(base),
    }


def with_kept(result: Scan, kept: Collection[str]) -> Scan:
    """A scan with the categories a person keeps marked and out of the reclaimable sum.

    A copy: the scan itself is cached and outlives the choice.
    """
    hogs: list[Hog] = [{**h, "kept": h["key"] in kept} for h in result["hogs"]]
    return {
        **result,
        "hogs": hogs,
        "reclaimable_safe": sum(h["size_bytes"] for h in recommended(hogs)),
    }


def recommended(hogs: list[Hog]) -> list[Hog]:
    """The categories the cleanup takes when none is named: safe and not kept."""
    return [h for h in hogs if h["safety"] == "safe" and not h.get("kept")]


def _delete_paths(config_dir: str, hog: HogDefinition, seen_at: float | None = None) -> int:
    """Delete matched paths of a hog (blocking). Returns freed bytes.

    ``seen_at``: the scan the person confirmed. A file to review (an old log,
    a damaged database copy) written after it was not shown, so it stays.
    """
    base = Path(config_dir)
    freed = 0
    for path in _matches(base, hog):
        if seen_at is not None and hog.safety != "safe":
            try:
                if path.lstat().st_mtime > seen_at:
                    continue
            except OSError:
                continue
        size = _size(path)
        try:
            if path.is_dir():
                if hog.remove_dir:
                    shutil.rmtree(path)
                else:
                    for child in path.iterdir():
                        if child.is_symlink() or child.is_file():
                            child.unlink()
                        else:
                            shutil.rmtree(child)
            else:
                path.unlink()
            freed += size
        except OSError as err:
            _LOGGER.warning("Could not delete %s: %s", path, err)
    return freed


async def async_clean_hog(hass: HomeAssistant, key: str, seen_at: float | None = None) -> int:
    """Clean one hog category. Returns freed bytes (best effort)."""
    hog = HOGS_BY_KEY[key]
    config_dir = hass.config.config_dir
    if hog.via_action and hass.services.has_service(*hog.via_action):
        before = await hass.async_add_executor_job(
            lambda: sum(_size(p) for p in _matches(Path(config_dir), hog))
        )
        await hass.services.async_call(*hog.via_action, {}, blocking=True)
        after = await hass.async_add_executor_job(
            lambda: sum(_size(p) for p in _matches(Path(config_dir), hog))
        )
        return max(before - after, 0)
    return await hass.async_add_executor_job(_delete_paths, config_dir, hog, seen_at)
