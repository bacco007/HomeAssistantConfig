"""Which file brings each custom card of the dashboards, and which cards nothing brings.

A dashboard names a card as ``custom:some-card``; the browser shows an error in its place unless a
script defines an element of that name. Scripts come from the dashboard resources, from modules
integrations add to the frontend, and from the files integrations ship. Housekeeper looks for the
name as a quoted text in those files. That proves nothing about what the script does with it, so a
name that is found ends the search, and a name that is not found counts only when every source
could be read: a script from the internet or one that is too large leaves the answer open.
"""

from __future__ import annotations

import os
import re
from collections.abc import Iterable, Mapping
from difflib import get_close_matches
from typing import Any
from urllib.parse import unquote

from .dashboard_analysis import describe_location
from .system_usage import ELEMENT_NAME, card_path

MAX_SOURCE_BYTES = 12 * 1024 * 1024  # the largest card bundles are a few MB
MAX_LOOSE_FILES = 3000  # scripts below www that no resource names
PLACES = 20
SCRIPTS = (".js", ".mjs")
SIMILAR = 0.7
# ``import "./a.js"``, ``from "./a.js"`` and ``import("./a.js")``; a path put together at run time keeps its ``${``.
IMPORT = re.compile(r"""\b(?:import|from)\s*\(?\s*["'`]([^"'`\s]+)["'`]""")
PLACEHOLDER = re.compile(
    r"\[\[|\{\{|\$\{"
)  # of a template: the name is only known once it is filled in
OWN_PANEL = "ha-housekeeper-panel.js"  # names cards in its texts, defines none


def custom_cards(config: Any) -> dict[str, list[str]]:
    """The paths at which a dashboard names each ``custom:`` type, without the prefix."""
    found: dict[str, list[str]] = {}

    def walk(value: Any, path: str) -> None:
        if isinstance(value, Mapping):
            kind = value.get("type")
            if (
                isinstance(kind, str)
                and kind.startswith("custom:")
                and kind[7:].strip()
                and not PLACEHOLDER.search(kind)
            ):
                found.setdefault(kind[7:].strip(), []).append(path)
            for key, child in value.items():
                walk(child, f"{path}/{key}" if path else str(key))
        elif isinstance(value, list):
            for index, child in enumerate(value):
                walk(child, f"{path}/{index}")

    walk(config, "")
    return found


class _Scripts:
    """Reads scripts once per version: what is known of a file stays until the file changes."""

    def __init__(self) -> None:
        self._known: dict[
            str, tuple[tuple[int, int], dict[str, bool], frozenset[str], tuple[str, ...]]
        ] = {}
        self._seen: set[str] = set()

    def look(self, path: str, names: Iterable[str]) -> tuple[set[str], frozenset[str]] | None:
        """The asked names a script holds and the elements it plainly defines; None if unreadable."""
        wanted = list(names)
        try:
            stat = os.stat(path)
            stamp = (stat.st_mtime_ns, stat.st_size)
            known = self._known.get(path)
            if known is None or known[0] != stamp:
                known = None
            if known is None or any(name not in known[1] for name in wanted):
                if stat.st_size > MAX_SOURCE_BYTES:
                    return None
                with open(path, encoding="utf-8", errors="ignore") as file:
                    text = file.read()
                answers = {name: holds(text, name) for name in wanted}
                known = (
                    stamp,
                    answers,
                    frozenset(ELEMENT_NAME.findall(text)),
                    tuple(dict.fromkeys(IMPORT.findall(text))),
                )
                self._known[path] = known
        except OSError:
            return None
        self._seen.add(path)
        return {name for name in wanted if known[1][name]}, known[2]

    def imports(self, path: str) -> tuple[str, ...]:
        """What a script that was looked at loads by itself, as it is written there."""
        known = self._known.get(path)
        return known[3] if known else ()

    def forget_unseen(self) -> None:
        self._known = {path: known for path, known in self._known.items() if path in self._seen}
        self._seen = set()


def holds(text: str, name: str) -> bool:
    """Whether a script holds the name of a card as a text of its own.

    ``"custom:name"`` is a card that uses another one and does not count. Some bundles put the
    name together from a common first part (``${prefix}-light-card``): the first part as a text and
    the rest at the end of one count as well, as a missed card is better than a false alarm.
    """
    if name not in text:
        head, _, _ = name.partition("-")
        rest = name[len(head) :]
        return (
            bool(rest)
            and re.search(rf"[\"'`]{re.escape(head)}-?[\"'`]", text) is not None
            and re.search(rf"[}}\"'`]{re.escape(rest)}[\"'`]", text) is not None
        ) or (
            bool(rest)
            and re.search(rf"[\"'`]{re.escape(head)}-[\"'`]", text) is not None
            and re.search(rf"[\"'`]{re.escape(rest[1:])}[\"'`]", text) is not None
        )
    strategy = r"(?:ll-strategy-(?:dashboard-|view-)?)?"
    return re.search(rf"[\"'`]{strategy}{re.escape(name)}[\"'`]", text) is not None


def _scripts_below(folder: str, limit: int | None = None) -> list[str]:
    found: list[str] = []
    for root, dirs, files in os.walk(folder):
        dirs[:] = sorted(d for d in dirs if not d.startswith(".") and d != "node_modules")
        for file in sorted(files):
            if file.endswith(SCRIPTS) and file != OWN_PANEL:
                found.append(os.path.join(root, file))
                if limit is not None and len(found) >= limit:
                    return found
    return found


def _imported(config_dir: str, path: str, address: str) -> str | None:
    """The local file an import leads to; None for a package, an address elsewhere or no script."""
    if address.startswith(("./", "../")):
        clean = os.path.normpath(os.path.join(os.path.dirname(path), _clean(address)))
        www = os.path.realpath(os.path.join(config_dir, "www"))
        found = os.path.realpath(clean) if clean.startswith(www + os.sep) else None
    else:
        found = card_path(config_dir, address)
    return found if found and found.endswith(SCRIPTS) and os.path.isfile(found) else None


def _clean(url: str) -> str:
    return unquote(str(url).split("?", 1)[0].split("#", 1)[0])


def _plain(name: str) -> str:
    """A repository, file or card name reduced to what they have in common."""
    name = re.sub(r"\.(?:m?js)$", "", name.lower()).replace("_", "-")
    name = re.sub(r"^(?:lovelace|ha|hass)-", "", name)
    return re.sub(r"[-.](?:bundle|min|card)$", "", re.sub(r"[-.](?:bundle|min)$", "", name))


def _belongs(url: str, name: str) -> bool:
    """Whether a resource address is called like the card (its file or its folder)."""
    parts = [part for part in _clean(url).split("/") if part][-2:]
    return _plain(name) in {_plain(part) for part in parts}


def _local_url(config_dir: str, path: str) -> str:
    rel = os.path.relpath(path, os.path.join(os.path.realpath(config_dir), "www"))
    rel = rel.replace(os.sep, "/")
    community = "community/"
    return f"/hacsfiles/{rel[len(community) :]}" if rel.startswith(community) else f"/local/{rel}"


class CardSources:
    """Finds the source of each custom card; keeps what it read of the scripts between scans."""

    def __init__(self) -> None:
        self._scripts = _Scripts()

    def find(
        self, config_dir: str, resources: list[str], modules: list[str], names: set[str]
    ) -> dict[str, dict[str, Any]]:
        """Where each card comes from. Reads files: run it in the executor.

        ``state`` is ``resource`` or ``integration`` (with ``source``), ``missing_file`` (a
        resource called like the card has no file), ``unregistered`` (a file below www has the
        card, but no resource loads it), ``none``, or ``unknown`` when a source cannot be read.
        """
        if not names:
            return {}
        result: dict[str, dict[str, Any]] = {}
        defined: set[str] = set()
        www = os.path.realpath(os.path.join(config_dir, "www"))
        shipped = _scripts_below(os.path.join(config_dir, "custom_components"))
        shipped_files = {os.path.basename(path) for path in shipped}
        loaded: list[tuple[str, str]] = []  # (script, resource address)
        gone: list[str] = []
        unread: list[str] = []
        for url in dict.fromkeys([*resources, *modules]):
            clean = _clean(url)
            path = card_path(config_dir, clean)
            if path is None:
                # An address of an integration is read with the files it ships; anything else is out of reach.
                known = "://" not in clean and clean.rsplit("/", 1)[-1] in shipped_files
                if not known and not clean.endswith(".css"):
                    unread.append(url)
                continue
            if not os.path.isfile(path):
                gone.append(url)
                continue
            if not path.endswith(SCRIPTS):
                continue
            loaded.append((path, url))
            # A card in a folder of its own may load further parts from it.
            parent = os.path.dirname(path)
            if parent not in (www, os.path.join(www, "community")) and parent.startswith(www):
                loaded += [(part, url) for part in _scripts_below(parent) if part != path]

        def search(paths: Iterable[tuple[str, dict[str, Any]]], strict: bool = True) -> None:
            for path, answer in paths:
                open_names = names - result.keys()
                if not open_names and not strict:
                    return
                looked = self._scripts.look(path, names)
                if looked is None:
                    if strict:
                        unread.append(path)
                    continue
                if strict:
                    defined.update(looked[1])
                for name in looked[0] & open_names:
                    result[name] = dict(answer)

        first: dict[str, str] = {}
        for path, url in loaded:
            first.setdefault(path, url)
        # A script may load the cards from other files: they are there through the same resource.
        queue = list(first)
        while queue:
            path = queue.pop()
            self._scripts.look(path, names)
            for address in self._scripts.imports(path):
                if "${" in address and os.path.dirname(path) == www:
                    unread.append(address)  # which file that is shows only in the browser
                elif (part := _imported(config_dir, path, address)) and part not in first:
                    first[part] = first[path]
                    queue.append(part)
        search((p, {"state": "resource", "source": u}) for p, u in first.items())
        root = os.path.join(config_dir, "custom_components")
        search(
            (p, {"state": "integration", "source": os.path.relpath(p, root).split(os.sep)[0]})
            for p in shipped
        )
        for name in names - result.keys():
            lost = next((u for u in gone if _belongs(u, name)), None)
            if lost is not None:
                result[name] = {"state": "missing_file", "source": lost}
        if unread:
            result.update({name: {"state": "unknown"} for name in names - result.keys()})
        elif names - result.keys():
            loose = (p for p in _scripts_below(www, MAX_LOOSE_FILES) if p not in first)
            search(
                (
                    (p, {"state": "unregistered", "source": _local_url(config_dir, p)})
                    for p in map(os.path.realpath, loose)
                ),
                strict=False,
            )
        for name in names - result.keys():
            close = get_close_matches(name, sorted(defined - {name}), 1, SIMILAR)
            result[name] = {"state": "none", **({"similar": close[0]} if close else {})}
        self._scripts.forget_unseen()
        return result


BROKEN_STATES = ("missing_file", "unregistered", "none")


def _place(config: Any, path: str) -> dict[str, Any]:
    """Tab and section of a card, and the type of the card it lies in."""
    place = describe_location(config, path)
    around = describe_location(config, path.rpartition("/")[0])
    found: dict[str, Any] = {
        key: value for key, value in place.items() if key in ("view", "view_index", "section")
    }
    if around.get("card"):
        found["inside"] = around["card"]
    return found


def missing_card_findings(
    dashboards: Mapping[str, Any], sources: Mapping[str, dict[str, Any]], store: bool
) -> list[dict[str, Any]]:
    """One finding for each dashboard and card without a source, however often the card is there.

    ``store`` says whether HACS or the Marketplace is there to look for the card.
    """
    findings = []
    for ident, config in dashboards.items():
        for name, paths in custom_cards(config).items():
            source = sources.get(name) or {}
            if source.get("state") not in BROKEN_STATES:
                continue
            findings.append(
                {
                    "rule_id": "dashboard.missing_card",
                    "object_id": ident,
                    "classification": "broken_reference",
                    "confidence": 0.9,
                    "first_detected_at": None,
                    "affected_object": f"custom:{name}",
                    "evidence": [
                        {
                            "kind": "missing_card",
                            "location": paths[0],
                            "reason": source["state"],
                            "file": source.get("source"),
                            "similar": source.get("similar"),
                            "count": len(paths),
                            "places": [_place(config, path) for path in paths[:PLACES]],
                            "store": store,
                            "source": "dashboard_resources",
                        }
                    ],
                }
            )
    return findings
