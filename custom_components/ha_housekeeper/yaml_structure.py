"""Which files and folders the configuration includes, and which of them do not exist.

Home Assistant reads an ``!include`` of a missing file as an error: after the next start it only comes
up in recovery mode. A missing folder of an ``!include_dir_*`` is not reported at all, it just loads
nothing. Only the structure is read here: the tags, their paths, lines and keys. Values are never
kept, and ``secrets.yaml`` is never opened.
"""

from __future__ import annotations

import os
import threading
from collections.abc import Iterable
from difflib import get_close_matches
from typing import Any

import yaml

ROOT = "configuration.yaml"
SECRETS = "secrets.yaml"
MAX_FILES = 5000
SIMILAR = 0.8
PLACES = 10  # places a finding names
INCLUDE = "!include"
FOLDER_TAGS = (
    "!include_dir_list",
    "!include_dir_merge_list",
    "!include_dir_named",
    "!include_dir_merge_named",
)
# The configuration Home Assistant writes itself names a folder for themes that it does not create.
OPTIONAL_KEYS = ("themes",)
_LOADER: Any = getattr(yaml, "CSafeLoader", yaml.SafeLoader)


def _includes(text: str) -> list[dict[str, Any]]:
    """Every include of a file: tag, target, line and the key it stands under."""
    if INCLUDE not in text:
        return []
    found: list[dict[str, Any]] = []
    seen: set[int] = set()

    def walk(node: Any, key: str | None) -> None:
        if node is None or id(node) in seen:
            return
        seen.add(id(node))
        if isinstance(node, yaml.MappingNode):
            for name, value in node.value:
                walk(value, name.value if isinstance(name, yaml.ScalarNode) else key)
        elif isinstance(node, yaml.SequenceNode):
            for value in node.value:
                walk(value, key)
        elif node.value and (node.tag == INCLUDE or node.tag in FOLDER_TAGS):
            line = node.start_mark.line + 1
            found.append({"tag": node.tag, "target": node.value, "line": line, "key": key})

    walk(yaml.compose(text, Loader=_LOADER), None)
    return found


def _target(path: str, include: str) -> str:
    """Where an include leads. ``..`` after a linked folder leaves the folder it links to, not the link."""
    raw = os.path.join(os.path.dirname(path), include)
    plain = os.path.normpath(raw)
    same = os.path.realpath(os.path.dirname(plain)) == os.path.realpath(os.path.dirname(raw))
    return plain if same else os.path.realpath(raw)


def _files_below(folder: str) -> Iterable[str]:
    """The files Home Assistant loads from an included folder."""
    for root, dirs, files in os.walk(folder):
        dirs[:] = sorted(d for d in dirs if not d.startswith("."))
        for name in sorted(files):
            if name.endswith(".yaml") and not name.startswith(".") and name != SECRETS:
                yield os.path.join(root, name)


def _similar(path: str, folder: bool) -> str | None:
    """The neighbour with nearly the same name: another case, or a small difference."""
    parent, name = os.path.split(path)
    try:
        with os.scandir(parent) as entries:
            names = [e.name for e in entries if e.is_dir() == folder and e.name != SECRETS]
    except OSError:
        return None
    same = [n for n in names if n.lower() == name.lower()]
    close = same or get_close_matches(name, sorted(names), 1, SIMILAR)
    return os.path.join(parent, close[0]) if close else None


class YamlStructure:
    """Follows the includes; what a file includes stays known until the file changes."""

    def __init__(self) -> None:
        self._known: dict[str, tuple[tuple[int, int], list[dict[str, Any]]]] = {}
        self._lock = threading.Lock()  # a scan and the check before an update may ask at once

    def _read(self, path: str) -> list[dict[str, Any]]:
        stat = os.stat(path)
        version = (stat.st_mtime_ns, stat.st_size)
        known = self._known.get(path)
        if known is None or known[0] != version:
            with open(path, encoding="utf-8") as file:
                known = (version, _includes(file.read()))
            self._known[path] = known
        return known[1]

    def check(self, config_dir: str) -> dict[str, Any]:
        """The includes that lead nowhere; ``unreadable`` files may hide more of them."""
        with self._lock:
            return self._check(config_dir)

    def _check(self, config_dir: str) -> dict[str, Any]:
        def shown(path: str) -> str:
            relative = os.path.relpath(path, config_dir)
            return path if relative.startswith("..") else relative

        missing: dict[tuple[str, bool], dict[str, Any]] = {}
        unreadable: list[str] = []
        queue: list[tuple[str, list[dict[str, Any]]]] = []
        seen: set[str] = set()

        def follow(path: str, chain: list[dict[str, Any]]) -> None:
            real = os.path.realpath(path)
            if real not in seen and os.path.basename(path) != SECRETS:
                seen.add(real)
                queue.append((path, chain))

        root = os.path.join(config_dir, ROOT)
        if os.path.isfile(root):
            follow(root, [])
        done = 0
        while done < len(queue) and done < MAX_FILES:
            path, chain = queue[done]
            done += 1
            try:
                includes = self._read(path)
            except (OSError, UnicodeDecodeError, yaml.YAMLError):
                unreadable.append(shown(path))
                continue
            for include in includes:
                target = _target(path, include["target"])
                steps = [*chain, {"file": shown(path), **include}]
                folder = include["tag"] != INCLUDE
                if os.path.isdir(target) if folder else os.path.isfile(target):
                    for file in _files_below(target) if folder else (target,):
                        follow(file, steps)
                    continue
                if folder and include["key"] in OPTIONAL_KEYS:
                    continue
                item = missing.get((target, folder))
                if item is not None:
                    item["chains"].append(steps)
                    continue
                similar = _similar(target, folder)
                missing[target, folder] = {
                    "reason": "missing_folder" if folder else "missing_file",
                    "path": shown(target),
                    "full_path": target,
                    "chains": [steps],
                    "similar": shown(similar) if similar else None,
                }
        self._known = {path: self._known[path] for path, _ in queue[:done] if path in self._known}
        return {
            "missing": list(missing.values()),
            "unreadable": unreadable,
            "complete": not unreadable and done == len(queue),
        }


def structure_findings(
    missing: Iterable[dict[str, Any]],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """One object and one finding for each file or folder that is missing, however often it is included."""
    objects, findings = [], []
    for item in missing:
        last = item["chains"][0][-1]
        objects.append(
            {
                "object_type": "config_file",
                "object_id": item["path"],
                "name": item["path"],
                "status": "active",
            }
        )
        findings.append(
            {
                "rule_id": f"config_file.{item['reason']}",
                "object_id": item["path"],
                "classification": "broken_reference",
                "confidence": 0.98,
                "first_detected_at": None,
                "affected_object": item["path"],
                "evidence": [
                    {
                        "kind": "missing_reference",
                        "source": "configuration",
                        "location": f"{last['file']}:{last['line']}",
                        "full_path": item["full_path"],
                        "chains": item["chains"][:PLACES],
                        "similar": item["similar"],
                    }
                ],
            }
        )
    return objects, findings
