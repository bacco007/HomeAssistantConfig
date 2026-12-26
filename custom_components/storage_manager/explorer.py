"""Folder explorer: what takes the space below a folder, read-only.

Only a fixed list of roots can be scanned (the config folder and the
Supervisor's media, share and backup folders when they exist), plus folders
the user adds in the options. The scan never follows symbolic links, counts a
file with several hard links once, reports its progress, can be cancelled and
stops after MAX_ITEMS entries with a partial result. Nothing is changed or
deleted. A compact form of a result (the largest folders) is kept across
restarts.
"""

from __future__ import annotations

from collections.abc import Callable
import heapq
import os
from pathlib import Path
import threading
import time
from typing import Any

ROOT_CANDIDATES = ("/media", "/share", "/backup", "/addon_configs", "/ssl")
MAX_ITEMS = 200_000
TOP_FILES = 2000
CHILDREN_SHOWN = 40
LARGEST_SHOWN = 12


PROGRESS_EVERY = 2000  # entries between progress reports and cancel checks
KEEP_DIRS = 3000  # folders kept across a restart (the largest)
KEEP_LARGEST = 200  # largest files kept across a restart
# pseudo file systems: endless or meaningless to scan
FORBIDDEN = ("/proc", "/sys", "/dev", "/run")


def invalid_folder(path: str) -> str | None:
    """Why ``path`` can't be added as a folder to scan, or None (blocking).

    The path is checked as the file system resolves it: ``..``, ``//`` and
    links in any part of it lead to where they point, not past the check.
    """
    if not path.startswith("/"):
        return "not_absolute"
    resolved = Path(os.path.realpath(path))
    if resolved == Path("/") or any(
        resolved == Path(f) or Path(f) in resolved.parents for f in FORBIDDEN
    ):
        return "system"
    if str(resolved) != os.path.normpath(path).replace("//", "/"):
        return "symlink"
    if not resolved.is_dir():
        return "missing"
    return None


def resolve(path: str) -> str:
    """The folder as the file system resolves it (blocking)."""
    return os.path.realpath(path)


def roots(config_dir: str, extra: list[str] | tuple[str, ...] = ()) -> list[str]:
    """Folders that may be scanned (blocking).

    The config folder first, then the Supervisor's folders that exist, then
    the folders from the options that are (still) valid.
    """
    found = [str(Path(config_dir))]
    for candidate in ROOT_CANDIDATES:
        path = Path(candidate)
        if path.is_dir() and not path.is_symlink() and str(path) not in found:
            found.append(str(path))
    for folder in extra:
        if invalid_folder(folder) is None and resolve(folder) not in found:
            found.append(resolve(folder))
    return found


def scan(
    root: str,
    *,
    max_items: int = MAX_ITEMS,
    progress: Callable[[int], None] | None = None,
    cancel: threading.Event | None = None,
) -> dict[str, Any]:
    """Sizes of every folder below ``root`` and the largest files (blocking).

    ``progress`` is called with the number of entries seen so far every
    PROGRESS_EVERY entries; ``cancel`` stops the scan with a partial result.
    """
    started = time.time()
    cancelled = False
    dirs: dict[str, dict[str, Any]] = {}
    largest: list[tuple[int, str]] = []
    seen_links: set[tuple[int, int]] = set()
    warnings = 0
    items = 0
    partial = False
    order: list[str] = []
    stack = [root]
    while stack:
        current = stack.pop()
        node: dict[str, Any] = {"size": 0, "files": 0, "children": []}
        dirs[current] = node
        order.append(current)
        try:
            entries = list(os.scandir(current))
        except OSError:
            warnings += 1
            continue
        for entry in entries:
            items += 1
            if items > max_items:
                partial = True
                break
            if items % PROGRESS_EVERY == 0:
                if progress is not None:
                    progress(items)
                if cancel is not None and cancel.is_set():
                    partial = cancelled = True
                    break
            try:
                if entry.is_symlink():
                    continue
                if entry.is_dir(follow_symlinks=False):
                    node["children"].append(entry.path)
                    stack.append(entry.path)
                    continue
                if not entry.is_file(follow_symlinks=False):
                    continue
                stat = entry.stat(follow_symlinks=False)
            except OSError:
                warnings += 1
                continue
            if stat.st_nlink > 1:
                key = (stat.st_dev, stat.st_ino)
                if key in seen_links:
                    continue
                seen_links.add(key)
            node["size"] += stat.st_size
            node["files"] += 1
            if len(largest) < TOP_FILES:
                heapq.heappush(largest, (stat.st_size, entry.path))
            elif stat.st_size > largest[0][0]:
                heapq.heapreplace(largest, (stat.st_size, entry.path))
        if partial:
            break
    # folder totals: children were visited after their parents
    for path in reversed(order):
        node = dirs[path]
        node["own"] = node["size"]
        for child in node["children"]:
            if child in dirs:
                node["size"] += dirs[child]["size"]
                node["files"] += dirs[child]["files"]
    return {
        "root": root,
        "dirs": dirs,
        "largest": sorted(largest, reverse=True),
        "items": min(items, max_items),
        "partial": partial,
        "cancelled": cancelled,
        "warnings": warnings,
        "scanned_at": started,
        "seconds": round(time.time() - started, 1),
    }


def _depth(path: str) -> int:
    return path.rstrip("/").count("/")


def compact(
    result: dict[str, Any], *, max_dirs: int = KEEP_DIRS, max_largest: int = KEEP_LARGEST
) -> dict[str, Any]:
    """The largest folders of a scan, small enough to keep (pure function).

    A folder is at least as large as any folder below it, so the largest
    ``max_dirs`` (parents first on a tie) always include their parents. The
    folders left out are counted per parent as ``hidden``, so the sizes of
    every folder kept stay exact.
    """
    dirs: dict[str, dict[str, Any]] = result["dirs"]
    root = result["root"]
    ranked = sorted(dirs, key=lambda p: (-dirs[p]["size"], _depth(p), p))
    keep = set(ranked[:max_dirs]) | {root}
    out: dict[str, dict[str, Any]] = {}
    for path in keep:
        node = dirs[path]
        kept = [c for c in node["children"] if c in keep]
        left = [c for c in node["children"] if c in dirs and c not in keep]
        out[path] = {
            "size": node["size"],
            "files": node["files"],
            "own": node["own"],
            "children": kept,
            "hidden": {
                "count": len(left) + int((node.get("hidden") or {}).get("count", 0)),
                "size": sum(dirs[c]["size"] for c in left)
                + int((node.get("hidden") or {}).get("size", 0)),
            },
        }
    return {
        **{k: v for k, v in result.items() if k not in ("dirs", "largest")},
        "dirs": out,
        "largest": [list(x) for x in result["largest"][:max_largest]],
        "compact": True,
    }


def browse(result: dict[str, Any], path: str) -> dict[str, Any]:
    """One folder of a scan: its subfolders, its own files and the largest files below."""
    dirs: dict[str, dict[str, Any]] = result["dirs"]
    node = dirs.get(path)
    if node is None:
        raise KeyError(path)
    root = result["root"]
    children = sorted(
        (
            {
                "name": os.path.basename(c),
                "path": c,
                "size": dirs[c]["size"],
                "files": dirs[c]["files"],
            }
            for c in node["children"]
            if c in dirs
        ),
        key=lambda c: -c["size"],
    )
    prefix = path.rstrip("/") + "/"
    largest = [
        {"path": os.path.relpath(p, path), "size": size}
        for size, p in result["largest"]
        if p.startswith(prefix)
    ][:LARGEST_SHOWN]
    crumbs = []
    current = path
    while True:
        crumbs.append({"name": os.path.basename(current) or current, "path": current})
        if current == root or len(current) <= len(root):
            break
        current = os.path.dirname(current)
    return {
        "root": root,
        "path": path,
        "size": node["size"],
        "files": node["files"],
        "own": node["own"],
        "children": children[:CHILDREN_SHOWN],
        "rest": {
            "count": max(len(children) - CHILDREN_SHOWN, 0)
            + int((node.get("hidden") or {}).get("count", 0)),
            "size": sum(c["size"] for c in children[CHILDREN_SHOWN:])
            + int((node.get("hidden") or {}).get("size", 0)),
        },
        "largest": largest,
        "crumbs": list(reversed(crumbs)),
        "scanned_at": result["scanned_at"],
        "partial": result["partial"],
        "cancelled": bool(result.get("cancelled")),
        "warnings": result["warnings"],
        "items": result["items"],
    }
