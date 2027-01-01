"""Programs outside Home Assistant that use an entity, and whether they read its history.

Three sources, all read-only:

- Code and flows in folders Home Assistant can see (its config folder and
  /share): AppDaemon, pyscript, python_scripts, Node-RED, NetDaemon, and the
  settings files of Predbat and EMHASS. A call that reads history or
  statistics marks the entities of its file, or of the Node-RED node or tab,
  as read; anything else names them without needing their history.
- The settings of installed apps (add-ons), as the Supervisor gives them. They
  can hold passwords: only the ids of entities Home Assistant knows are kept,
  never another value, and nothing of them is logged.
- What cannot be read is named. On Home Assistant OS an app's own folder
  (/addon_configs) is not visible to Home Assistant, so the flows of the
  Node-RED app usually are not. Storage Manager says so instead of claiming
  that an entity is unused.

When in doubt an entity counts as read: one kept too long costs some space,
one cut too early costs history.
"""

from __future__ import annotations

import asyncio
from collections.abc import Iterable
from dataclasses import dataclass, field
import json
import logging
import os
import re
import time
from typing import Any, TypedDict

from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.hassio import is_hassio

from . import addons
from .const import DOMAIN, USAGE_MAX_AGE

_LOGGER = logging.getLogger(__name__)

SHARE = "/share"
APP_CONFIGS = "/addon_configs"

# how an entity is read, weakest first. SETTINGS: named in an app's settings;
# whether the app reads its history cannot be told, so it is protected, but a
# shorter retention you set is not called a mistake.
VALUE, STATISTICS, SETTINGS, HISTORY = "value", "statistics", "settings", "history"
_ORDER = (VALUE, STATISTICS, SETTINGS, HISTORY)

TOKEN_RE = re.compile(r"(?<![\w.])([a-z_]+\.[a-z0-9_]+)(?!\w)")
HISTORY_RE = re.compile(
    r"get_?history|get_?logbook|history/(?:period|stream|history_during_period)|api/logbook|"
    r"logbook/get_events|state_changes_during_period|get_significant_states|"
    r"get_last_state_changes|home-assistant_v2\.db|\bfrom\s+states\b|\bstates_meta\b",
    re.IGNORECASE,
)
STATISTICS_RE = re.compile(
    r"statistics?_during_period|get_last_(?:short_term_)?statistics|recorder[./]get_statistics|"
    r"\bstatistics_meta\b|\bfrom\s+statistics(?:_short_term)?\b",
    re.IGNORECASE,
)
IMPORT_RE = re.compile(r"^\s*(?:from\s+([\w.]+)\s+import\s+(.+)|import\s+(.+))$", re.MULTILINE)
MODULE_RE = re.compile(r"^\s+module\s*:\s*[\"']?([\w.]+)", re.MULTILINE)
# an AppDaemon app that calls another one, by the name it has in apps.yaml
GET_APP_RE = re.compile(r"\bget_app\(\s*(?:[\"'](\w+)[\"']\s*\))?")
BLOCK_NAME_RE = re.compile(r"[\"']?(\w+)[\"']?\s*:")
BLOCK_RE = re.compile(r"^(?=[^\s#])", re.MULTILINE)

SKIP_DIRS = frozenset({"node_modules", "__pycache__", "site-packages", "venv", "logs", "backups"})
SKIP_FILES = frozenset({"secrets.yaml", "package.json", "package-lock.json"})
MAX_FILES = 2000
MAX_BYTES = 2_000_000
MAX_FLOW_BYTES = 30_000_000
REFS_MAX = 10

# how long a program's folder that vanished keeps the use unknown (a share that
# is not mounted); gone for longer, the program counts as removed
GONE_SECONDS = 24 * 3600

HISTORY_NODE = "api-get-history"


@dataclass(frozen=True)
class Kind:
    """A program whose files name entities."""

    key: str  # its folder's name and part of its app slug, without - and _
    name: str
    suffixes: tuple[str, ...]
    # a file of this kind shows that its folder is the one in use (empty: never certain)
    proof: tuple[str, ...]
    app: bool = True  # exists as an app (add-on)
    settings: bool = False  # its files are settings, not code


KINDS = (
    Kind("appdaemon", "AppDaemon", (".py", ".yaml", ".yml", ".toml"), (".py",)),
    Kind("nodered", "Node-RED", (".json",), (".json",)),
    # most NetDaemon apps use generated classes instead of entity ids: never read completely
    Kind("netdaemon", "NetDaemon", (".cs", ".yaml", ".yml"), ()),
    Kind("predbat", "Predbat", (".yaml", ".yml"), (".yaml",), settings=True),
    Kind("emhass", "EMHASS", (".json", ".yaml", ".yml"), (".json",), settings=True),
    Kind("pyscript", "pyscript", (".py", ".yaml", ".yml"), (), app=False),
    Kind("pythonscripts", "python_scripts", (".py",), (), app=False),
)


class Reader(TypedDict):
    """A program outside Home Assistant that names an entity."""

    app: str
    # the file, dashboard or setting
    where: str
    # HISTORY, SETTINGS or VALUE
    reads: str


@dataclass
class Outside:
    """What was found: entity -> uses, and the programs that could not be read completely.

    ``unknown``: reading failed (a file or folder refused, no answer from the
    Supervisor). What was protected yesterday may be missing: nothing is cut.
    """

    refs: dict[str, list[Reader]] = field(default_factory=dict)
    unseen: list[str] = field(default_factory=list)
    unknown: bool = False
    # the programs' folders that hold files of theirs
    folders: set[str] = field(default_factory=set)

    def add(self, entity_ids: Iterable[str], app: str, where: str, reads: str) -> None:
        """Note a use; the same place counts once, with the strongest way it reads."""
        for entity_id in sorted(entity_ids):
            found = self.refs.setdefault(entity_id, [])
            same = next((r for r in found if (r["app"], r["where"]) == (app, where)), None)
            if same is not None:
                same["reads"] = _stronger(same["reads"], reads)
            elif len(found) < REFS_MAX:
                found.append({"app": app, "where": where, "reads": reads})
            else:
                # no more places are listed, but how it is read must not get lost
                found[-1]["reads"] = _stronger(found[-1]["reads"], reads)


@dataclass
class _Apps:
    """The installed apps and the entity ids in their settings, as last read."""

    at: float
    installed: list[addons.Installed]
    # slug -> entity ids; an app whose settings were never readable is missing
    named: dict[str, frozenset[str]]


def _stronger(one: str, other: str) -> str:
    return max(one, other, key=_ORDER.index)


def _plain(name: str) -> str:
    return name.lower().replace("-", "").replace("_", "")


def _strings(value: Any) -> Iterable[str]:
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for key, item in value.items():
            yield str(key)
            yield from _strings(item)
    elif isinstance(value, list | tuple):
        for item in value:
            yield from _strings(item)


def _named(text: str, wanted: set[str]) -> set[str]:
    return set(TOKEN_RE.findall(text)) & wanted


def _reads(text: str) -> str:
    if HISTORY_RE.search(text):
        return HISTORY
    return STATISTICS if STATISTICS_RE.search(text) else VALUE


def _uncommented(text: str) -> str:
    return "\n".join(
        line for line in text.splitlines() if not line.lstrip().startswith(("#", "//"))
    )


# ------------------------------------------------------------------ code


def _module(rel: str) -> str:
    """The name other files import a Python file by (a package by its folder)."""
    stem = os.path.splitext(os.path.basename(rel))[0]
    return os.path.basename(os.path.dirname(rel)) if stem == "__init__" else stem


def _imports(text: str) -> set[str]:
    found: set[str] = set()
    for source, names, plain in IMPORT_RE.findall(text):
        for part in (source, names, plain):
            found.update(re.findall(r"\w+", part))
    return found


def _app_modules(texts: dict[str, str]) -> dict[str, str]:
    """AppDaemon app -> the module it runs, from its settings files."""
    found: dict[str, str] = {}
    for rel, text in texts.items():
        if rel.endswith((".yaml", ".yml")):
            for block in BLOCK_RE.split(text):
                name, module = BLOCK_NAME_RE.match(block), MODULE_RE.search(block)
                if name and module:
                    found[name[1]] = module[1].rsplit(".", 1)[-1]
    return found


def _module_reads(texts: dict[str, str], apps: dict[str, str], strongest: str) -> dict[str, str]:
    """Python module -> how it reads, including the modules it imports and the apps it calls."""
    reads: dict[str, str] = {}
    imports: dict[str, set[str]] = {}
    for rel, text in texts.items():
        if rel.endswith(".py"):
            module = _module(rel)
            reads[module] = _stronger(reads.get(module, VALUE), _reads(text))
            imports.setdefault(module, set()).update(_imports(text))
            for name in GET_APP_RE.findall(text):
                if apps.get(name) is None:
                    # which app is called cannot be told: it may be the one that reads
                    reads[module] = _stronger(reads[module], strongest)
                else:
                    imports[module].add(apps[name])
    changed = True
    while changed:
        changed = False
        for module, others in imports.items():
            for other in others & reads.keys():
                level = _stronger(reads[module], reads[other])
                if level != reads[module]:
                    reads[module], changed = level, True
    return reads


def scan_code(texts: dict[str, str], wanted: set[str], app: str, out: Outside) -> None:
    """Code and its settings: relative path -> text.

    A file with a call that reads history marks every entity it names. The
    entities usually stand in a settings file instead (AppDaemon's apps.yaml):
    a block there is judged by the module it names and by the apps it names
    (its dependencies), one without a module by the strongest call anywhere.
    """
    strongest = VALUE
    for text in texts.values():
        strongest = _stronger(strongest, _reads(text))
    apps = _app_modules(texts)
    modules = _module_reads(texts, apps, strongest)
    for rel, text in texts.items():
        if rel.endswith(".py"):
            out.add(_named(text, wanted), app, rel, modules[_module(rel)])
        elif rel.endswith(".cs"):
            out.add(_named(text, wanted), app, rel, _reads(text))
        else:
            for block in BLOCK_RE.split(text):
                names = MODULE_RE.findall(block)
                if names:
                    names += [apps[w] for w in set(re.findall(r"\w+", block)) & apps.keys()]
                level = strongest
                if names and all(n.rsplit(".", 1)[-1] in modules for n in names):
                    level = VALUE
                    for name in names:
                        level = _stronger(level, modules[name.rsplit(".", 1)[-1]])
                out.add(_named(block, wanted), app, rel, level)


# -------------------------------------------------------------- Node-RED


def _pattern_ids(node: dict[str, Any], wanted: set[str]) -> set[str]:
    """Entities a history node picks by pattern ("regex", "includes" in old versions)."""
    kind = node.get("entityIdType", node.get("entityidtype"))
    pattern = node.get("entityId", node.get("entityid"))
    if kind not in ("regex", "includes") or not isinstance(pattern, str) or not pattern:
        return set()
    try:
        found = re.compile(pattern)
    except re.error:
        return set()  # not readable here: the whole tab counts, see scan_flows
    return {e for e in wanted if found.search(e)}


def _connections(nodes: list[dict[str, Any]]) -> dict[str, set[str]]:
    """Tab -> the tabs messages can reach it from or go to: link nodes and subflows."""
    tab_of = {str(n.get("id")): str(n.get("z") or "") for n in nodes}
    found: dict[str, set[str]] = {}
    for node in nodes:
        tab, kind = str(node.get("z") or ""), str(node.get("type"))
        others: set[str] = set()
        if kind.startswith("subflow:"):
            others = {kind.removeprefix("subflow:")}
        elif kind == "link call" and node.get("linkType") == "dynamic":
            others = set(tab_of.values())  # the message names the target: any tab
        elif kind.startswith("link ") and isinstance(node.get("links"), list):
            others = {tab_of[str(link)] for link in node["links"] if str(link) in tab_of}
        for other in others:
            found.setdefault(tab, set()).add(other)
            found.setdefault(other, set()).add(tab)
    return found


def _connected(tab: str, connections: dict[str, set[str]]) -> set[str]:
    """A tab and every tab connected to it, also through others."""
    found: set[str] = set()
    todo = [tab]
    while todo:
        current = todo.pop()
        if current not in found:
            found.add(current)
            todo += connections.get(current, ())
    return found


def scan_flows(text: str, rel: str, wanted: set[str], out: Outside) -> bool:
    """A Node-RED flow file; False when the file holds no flows.

    A node that reads history marks the entities it names. When it gets them
    from the message before it, every entity of its tab and of the tabs
    connected to it counts, and when these name none, every entity of the file.
    """
    app = "Node-RED"
    try:
        data = json.loads(text)
    except ValueError:
        # being written right now, or damaged: judged as plain text
        out.add(_named(text.replace("\\n", " "), wanted), app, rel, _flow_text_reads(text))
        return True
    if isinstance(data, dict):
        data = data.get("flows")
    nodes = [n for n in data if isinstance(n, dict)] if isinstance(data, list) else []
    if not any("type" in n for n in nodes):
        return False
    labels = {
        str(n.get("id")): str(n.get("label") or n.get("name") or "")
        for n in nodes
        if n.get("type") in ("tab", "subflow")
    }
    by_tab: dict[str, set[str]] = {}
    open_reads: list[tuple[str, str]] = []
    for node in nodes:
        tab = str(node.get("z") or "")
        node_text = "\n".join(_strings(node))
        level = HISTORY if node.get("type") == HISTORY_NODE else _reads(node_text)
        named = _named(node_text, wanted) | _pattern_ids(node, wanted)
        by_tab.setdefault(tab, set()).update(named)
        out.add(named, app, labels.get(tab) or rel, level)
        if level != VALUE and not named:
            open_reads.append((tab, level))
    connections = _connections(nodes) if open_reads else {}
    for tab, level in open_reads:
        tabs = {t for t in _connected(tab, connections) if by_tab.get(t)}
        for used in tabs or by_tab:
            out.add(by_tab[used], app, labels.get(used) or rel, level)
    return True


def _flow_text_reads(text: str) -> str:
    return HISTORY if HISTORY_NODE in text else _reads(text)


# --------------------------------------------------------------- folders


def _failed(err: OSError, out: Outside) -> None:
    """A file or folder that is there but cannot be read; one that is gone is no failure."""
    if not isinstance(err, FileNotFoundError | NotADirectoryError):
        _LOGGER.warning("Not readable, rules wait until it is: %s", err)
        out.unknown = True


def _files(
    root: str, suffixes: tuple[str, ...], limit: int, out: Outside
) -> tuple[dict[str, str], bool]:
    """Relative path (with the folder's name) -> text, and whether nothing was too large."""
    texts: dict[str, str] = {}
    complete = True

    parent = os.path.dirname(root)
    for folder, dirs, names in os.walk(root, onerror=lambda err: _failed(err, out)):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS and not d.startswith("."))
        for name in sorted(names):
            if (
                not name.endswith(suffixes)
                or name in SKIP_FILES
                or name.startswith(".")
                # Node-RED's passwords, and NetDaemon's list of every entity there is
                or name.endswith("_cred.json")
                or "generated" in name.lower()
            ):
                continue
            if len(texts) >= MAX_FILES:
                return texts, False
            path = os.path.join(folder, name)
            try:
                if os.path.getsize(path) > limit:
                    complete = False
                    continue
                with open(path, encoding="utf-8", errors="replace") as handle:
                    texts[os.path.relpath(path, parent)] = handle.read()
            except OSError as err:
                _failed(err, out)
    return texts, complete


def _subfolders(parent: str, out: Outside) -> list[str]:
    try:
        with os.scandir(parent) as entries:
            return sorted(e.name for e in entries if e.is_dir())
    except OSError as err:
        _failed(err, out)
        return []


def kind_of(name: str) -> Kind | None:
    """The program a folder belongs to: its name, with a version at most (netdaemon5)."""
    plain = _plain(name).rstrip("0123456789")
    return next((k for k in KINDS if plain == k.key), None)


def _scan_folder(root: str, kind: Kind, wanted: set[str], out: Outside) -> bool:
    """Read one program's folder; True when its files are there and all could be read.

    A program whose files are there but not understood completely is named.
    """
    flows = kind.key == "nodered"
    texts, complete = _files(root, kind.suffixes, MAX_FLOW_BYTES if flows else MAX_BYTES, out)
    if texts:
        out.folders.add(root)
    if kind.app and (not complete or (texts and not kind.proof)):
        out.unseen.append(kind.name)
    if flows:
        found = [scan_flows(text, rel, wanted, out) for rel, text in texts.items()]
        return complete and any(found)
    texts = {rel: _uncommented(text) for rel, text in texts.items()}
    if kind.settings:
        for rel, text in texts.items():
            out.add(_named(text, wanted), kind.name, rel, SETTINGS)
    else:
        scan_code(texts, wanted, kind.name, out)
    return complete and bool(kind.proof) and any(rel.endswith(kind.proof) for rel in texts)


def scan_folders(config_dir: str, wanted: set[str]) -> tuple[Outside, set[str]]:
    """Every program folder Home Assistant can see (blocking), and the kinds read completely."""
    out = Outside()
    read: dict[str, bool] = {}
    for parent in (config_dir, SHARE, APP_CONFIGS):
        for name in _subfolders(parent, out):
            # an app's own folder starts with the id of its repository: a0d7b954_nodered
            kind = kind_of(name.split("_", 1)[-1] if parent == APP_CONFIGS else name)
            if kind is None:
                continue
            complete = _scan_folder(os.path.join(parent, name), kind, wanted, out)
            # one folder that could not be read is enough to say so
            read[kind.key] = read.get(kind.key, True) and complete
    out.unseen = sorted(set(out.unseen))
    return out, {key for key, complete in read.items() if complete}


def check_folders(state: dict[str, float | None], out: Outside, now: float) -> None:
    """Make the use unknown for a day after a program's folder vanished.

    ``state``: folder -> when it was first missing (None: it is there), updated
    in place. What the program read cannot be told from a folder that is not
    there, and a share that is not mounted looks the same as a program removed.
    """
    for folder in out.folders:
        state[folder] = None
    if out.unknown:
        return  # a folder may only have refused to be read
    for folder in sorted(state.keys() - out.folders):
        since = state[folder]
        if since is None or now < since:
            # a clock set back counts the day afresh
            _LOGGER.warning("%s is gone or empty: rules wait for a day", folder)
            state[folder] = since = now
        if now - since >= GONE_SECONDS:
            del state[folder]
        else:
            out.unknown = True


# ------------------------------------------------------ settings of apps


async def _async_apps(hass: HomeAssistant, wanted: set[str]) -> _Apps | None:
    """The installed apps and the entities their settings name; None when unknown.

    The last answer is used again for ten minutes, and as long as the
    Supervisor does not answer (it is busy during a backup or an update).
    """
    key = f"{DOMAIN}_outside_apps"
    last: _Apps | None = hass.data.get(key)
    if last is not None and time.time() - last.at < USAGE_MAX_AGE:
        return last
    installed = await addons.async_installed(hass)
    if installed is None:
        return last
    registry = er.async_get(hass)

    def known(entity_id: str) -> bool:
        return (
            entity_id in wanted
            or hass.states.get(entity_id) is not None
            or registry.async_get(entity_id) is not None
        )

    options = await asyncio.gather(*(addons.async_options(hass, a["slug"]) for a in installed))
    named: dict[str, frozenset[str]] = {}
    for app, values in zip(installed, options, strict=True):
        slug = app["slug"]
        if values is not None:
            tokens = {t for text in _strings(values) for t in TOKEN_RE.findall(text)}
            named[slug] = frozenset(t for t in tokens if known(t))
        elif last is not None and slug in last.named:
            named[slug] = last.named[slug]
    apps = _Apps(time.time(), installed, named)
    hass.data[key] = apps
    return apps


async def async_collect(
    hass: HomeAssistant,
    wanted: set[str],
    folders: dict[str, float | None] | None = None,
    now: float = 0.0,
) -> Outside:
    """Uses outside Home Assistant of the wanted entities.

    ``folders``: the state of check_folders, updated in place.
    """
    try:
        out, read = await hass.async_add_executor_job(scan_folders, hass.config.config_dir, wanted)
    except Exception:  # noqa: BLE001 - what these programs read is unknown: nothing is cut
        _LOGGER.warning("Files of AppDaemon, Node-RED and others not readable", exc_info=True)
        return Outside(unknown=True)
    if folders is not None:
        check_folders(folders, out, now)
    if not is_hassio(hass):
        return out
    apps = await _async_apps(hass, wanted)
    if apps is None:
        out.unknown = True
        return out
    unseen = set(out.unseen)
    for app in apps.installed:
        slug, name = app["slug"], app["name"]
        if slug in apps.named:
            out.add(apps.named[slug] & wanted, name, "", SETTINGS)
        elif app["state"] != "stopped":
            unseen.add(name)
        kind = next((k for k in KINDS if k.app and k.key in _plain(slug)), None)
        if kind is not None and kind.key not in read and app["state"] != "stopped":
            unseen.add(name)
    out.unseen = sorted(unseen)
    return out
