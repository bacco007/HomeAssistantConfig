"""Recorder exclusions through a Home Assistant package file.

Home Assistant only reads recorder include/exclude filters from YAML at
startup. Packages are merged into the main configuration and list values
are concatenated, so a package that only contributes ``exclude.entities``
coexists with any recorder block the user already has.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
import logging
from pathlib import Path
import secrets
import shutil
from typing import Any, Literal, TypedDict

from homeassistant.core import HomeAssistant, valid_entity_id
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.recorder import get_instance
import yaml

from .compat import vol
from .const import PACKAGE_FILE, PACKAGE_NAME

_LOGGER = logging.getLogger(__name__)

INCLUDE_TAG = "!include"
PACKAGE_TAGS = ("!include_dir_named", "!include_dir_merge_named")
MERGE_TAG = "tag:yaml.org,2002:merge"
# the order Home Assistant reads in: libyaml takes some files the Python loader refuses
LOADERS = (getattr(yaml, "CSafeLoader", yaml.SafeLoader), yaml.SafeLoader)
HEADER = (
    "# Managed by Storage Manager - do not edit, changes are overwritten.\n"
    "# Recorder exclusions, settings and lean template copies chosen in the Storage Manager panel.\n"
)


class PackagesStatus(TypedDict):
    """Whether Storage Manager can write a package file, and where."""

    available: bool
    mode: str | None
    directory: str | None
    file: str | None


@dataclass(frozen=True, kw_only=True)
class PackagesInfo:
    """Where (and how) the user's packages are included."""

    mode: str | None  # include_dir_named / include_dir_merge_named / None
    directory: Path | None
    file: Path | None

    @property
    def available(self) -> bool:
        return self.directory is not None

    def as_dict(self) -> PackagesStatus:
        return {
            "available": self.available,
            "mode": self.mode,
            "directory": str(self.directory) if self.directory else None,
            "file": str(self.file) if self.file else None,
        }


def _read(read: Callable[..., Any], text: str, loaders: tuple[Any, ...] = LOADERS) -> Any:
    """``yaml.load`` or ``yaml.compose``, with the second loader where the first refuses."""
    try:
        return read(text, Loader=loaders[0])
    except yaml.YAMLError:
        return read(text, Loader=loaders[1])


def _compose(text: str) -> yaml.Node | None:
    """The nodes only: tags such as !secret are not followed."""
    node: yaml.Node | None = _read(yaml.compose, text)
    return node


def _entry(node: yaml.Node | None, key: str) -> yaml.Node | None:
    """The value of ``key`` as Home Assistant reads it: the last one, before what ``<<`` brings."""
    if not isinstance(node, yaml.MappingNode):
        return None
    own = merged = None
    for name, value in node.value:
        if name.tag == MERGE_TAG:
            sources = value.value if isinstance(value, yaml.SequenceNode) else [value]
            found = (_entry(source, key) for source in sources)
            merged = next((entry for entry in found if entry is not None), merged)
        elif isinstance(name, yaml.ScalarNode) and name.value == key:
            own = value
    return own if own is not None else merged


def _follow(node: yaml.Node | None, folder: Path) -> tuple[yaml.Node | None, Path]:
    """The content of an ``!include``, and the folder its own includes count from."""
    if not isinstance(node, yaml.ScalarNode) or node.tag != INCLUDE_TAG:
        return node, folder
    file = folder / node.value
    return _compose(file.read_text(encoding="utf-8-sig")), file.parent


def detect_packages(config_dir: str, known: PackagesInfo | None = None) -> PackagesInfo:
    """Find a directory based packages include in configuration.yaml (blocking).

    Only under ``homeassistant:``: at the left edge Home Assistant takes it for
    an integration and reads no package. A split configuration may keep that
    section in a file of its own (``homeassistant: !include ...``); the packages
    folder then counts from that file. ``known`` holds while the file is not
    valid YAML, being edited for example.
    """
    missing = PackagesInfo(mode=None, directory=None, file=None)
    config_file = Path(config_dir) / "configuration.yaml"
    try:
        root = _compose(config_file.read_text(encoding="utf-8-sig"))
        core, folder = _follow(_entry(root, "homeassistant"), Path(config_dir))
        line = _entry(core, "packages")
    except OSError:
        return missing
    except (UnicodeDecodeError, yaml.YAMLError, RecursionError):
        _LOGGER.debug("configuration.yaml not readable now", exc_info=True)
        return known or missing
    if not isinstance(line, yaml.ScalarNode) or line.tag not in PACKAGE_TAGS or not line.value:
        return missing
    directory = (folder / line.value).resolve()
    try:
        directory.relative_to(Path(config_dir).resolve())
    except ValueError:
        return missing
    return PackagesInfo(
        mode=line.tag.removeprefix("!"), directory=directory, file=directory / PACKAGE_FILE
    )


def packages_snippet() -> str:
    """The lines a user needs to add when packages are not set up yet."""
    return "homeassistant:\n  packages: !include_dir_named packages\n"


FILTER_KEYS = ("domains", "entity_globs", "event_types")
# managed global settings: key -> (type, min, max)
SETTING_KEYS: dict[str, tuple[type, int, int]] = {
    "purge_keep_days": (int, 1, 3650),
    "commit_interval": (int, 0, 30),
    "auto_purge": (bool, 0, 1),
    "auto_repack": (bool, 0, 1),
}


CUSTOMIZE_KEY = "customize"  # in a block: entities whose statistics are switched off
TEMPLATE_KEY = "template"  # in a block: lean template copies set up from the panel


def build_block(
    entities: list[str],
    filters: dict[str, list[str]],
    settings: dict[str, Any],
    stats_off: list[str] | None = None,
    templates: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """What Storage Manager contributes to the package (empty dict = nothing).

    The recorder block, plus under ``customize`` the entities whose
    ``state_class`` is removed so that no long-term statistics are compiled,
    and under ``template`` the lean copies set up from the panel.
    """
    block: dict[str, Any] = {}
    if templates:
        block[TEMPLATE_KEY] = [dict(t) for t in templates]
    # an id Home Assistant does not accept (from an old database) would make the
    # whole recorder configuration invalid, and nothing would be recorded
    if off := sorted({e for e in stats_off or [] if valid_entity_id(e)}):
        block[CUSTOMIZE_KEY] = off
    exclude: dict[str, list[str]] = {}
    if named := sorted({e for e in entities if valid_entity_id(e)}):
        exclude["entities"] = named
    for key in FILTER_KEYS:
        values = sorted({str(v) for v in filters.get(key) or [] if str(v).strip()})
        if values:
            exclude[key] = values
    if exclude:
        block["exclude"] = exclude
    for key in SETTING_KEYS:
        if key in settings and settings[key] is not None:
            block[key] = settings[key]
    return block


def block_items(block: dict[str, Any]) -> set[str]:
    """Flat, comparable representation of a block (for change detection).

    Lean template copies are left out: a reload of the template integration
    takes them in, they never need a restart.
    """
    items: set[str] = set()
    for key, values in (block.get("exclude") or {}).items():
        for value in values or []:
            items.add(value if key == "entities" else f"{key}:{value}")
    for key in SETTING_KEYS:
        if key in block:
            items.add(f"{key}={block[key]}")
    for entity_id in block.get(CUSTOMIZE_KEY) or []:
        items.add(f"statistics_off:{entity_id}")
    return items


def change_count(items: list[str] | set[str]) -> int:
    """How many things changed: a setting counts once, not as its old and new value."""
    return len({item.split("=", 1)[0] for item in items})


def render_package(block: dict[str, Any], mode: str | None) -> str:
    """YAML content of the managed package file."""
    recorder = {k: v for k, v in block.items() if k not in (CUSTOMIZE_KEY, TEMPLATE_KEY)}
    body: dict[str, Any] = {"recorder": recorder} if recorder else {}
    if block.get(TEMPLATE_KEY):
        body["template"] = block[TEMPLATE_KEY]
    if block.get(CUSTOMIZE_KEY):
        body["homeassistant"] = {
            "customize": {entity_id: {"state_class": None} for entity_id in block[CUSTOMIZE_KEY]}
        }
    if mode == "include_dir_merge_named" and body:
        body = {PACKAGE_NAME: body}
    text = yaml.safe_dump(body, sort_keys=True, allow_unicode=True) if body else "{}\n"
    return HEADER + text


def write_package(info: PackagesInfo, block: dict[str, Any]) -> None:
    """Write (or remove) the managed package file (blocking)."""
    if info.file is None or info.directory is None:
        raise FileNotFoundError("Packages directory not configured")
    if not block:
        if info.file.exists():
            info.file.unlink()
        return
    info.directory.mkdir(parents=True, exist_ok=True)
    _write(info.file, render_package(block, info.mode))


def _write(file: Path, text: str) -> None:
    # a name of its own per write: a second writer never finds its file taken away
    tmp = file.with_suffix(f".{secrets.token_hex(4)}.tmp")
    try:
        tmp.write_text(text, encoding="utf-8")
        tmp.replace(file)
    finally:
        tmp.unlink(missing_ok=True)


def package_readable(info: PackagesInfo) -> bool:
    """Whether the managed package file is missing or valid YAML (blocking)."""
    if info.file is None or not info.file.exists():
        return True
    try:
        yaml.safe_load(info.file.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, yaml.YAMLError):
        return False
    return True


# comment lines earlier versions wrote; none of them is an edit
OLD_HEADERS = (
    "# Entities listed here are not written to the recorder database.",
    "# Recorder exclusions and settings chosen in the Storage Manager panel.",
)


def holds_only(info: PackagesInfo, block: dict[str, Any], *, comments: bool = False) -> bool:
    """Whether the file holds what writing ``block`` puts there and nothing else (blocking).

    A missing file holds nothing that could be lost. ``comments``: a comment
    added by hand counts as something else.
    """
    if info.file is None or not info.file.exists():
        return True
    try:
        text = info.file.read_text(encoding="utf-8")
        found = yaml.safe_load(text) or {}
    except (UnicodeDecodeError, yaml.YAMLError):
        return False  # not readable here: certainly not what was written
    if found != (yaml.safe_load(render_package(block, info.mode)) or {}):
        return False
    own = {*HEADER.splitlines(), *OLD_HEADERS}
    lines = (line for line in text.splitlines() if line.lstrip().startswith("#"))
    return not comments or all(line in own for line in lines)


def keep_edited(info: PackagesInfo, block: dict[str, Any]) -> Path | None:
    """Copy the package file aside when it is not what ``block`` wrote (blocking).

    Something added by hand (a ``db_url``, a sensor, a comment) would be gone
    with the next write. Home Assistant does not read the copy, and a copy
    already there is never written over.
    """
    if info.file is None or holds_only(info, block, comments=True):
        return None
    raw = info.file.read_bytes()
    number = 0
    while True:
        copy = info.file.with_name(f"{info.file.name}.bak{number or ''}")
        if not copy.exists():
            shutil.copy2(info.file, copy)
            return copy
        if copy.is_file() and copy.read_bytes() == raw:
            return copy
        number += 1


@dataclass(frozen=True)
class _Tagged:
    """A value behind a tag: known to be there, not what it is."""


def _tag(_loader: yaml.SafeLoader, _suffix: str, _node: yaml.Node) -> _Tagged:
    return _Tagged()


# read past ``!secret`` and other tags of Home Assistant: what they stand for is not ours
TOLERANT: tuple[Any, ...] = tuple(type("TolerantLoader", (base,), {}) for base in LOADERS)
for _loader in TOLERANT:
    _loader.add_multi_constructor("!", _tag)


def _setting(key: str, value: Any) -> int | bool | None:
    """A setting as Home Assistant reads it (``"365"``, ``"off"``); None: not known here."""
    try:
        if SETTING_KEYS[key][0] is bool:
            return cv.boolean(value)
        return None if isinstance(value, bool) else int(value)
    except (TypeError, ValueError, OverflowError, vol.Invalid):
        return None


def package_exists(info: PackagesInfo) -> bool:
    """Whether the managed package file is there (blocking)."""
    return info.file is not None and info.file.exists()


def _parse(text: str) -> Any:
    """The content with tags skipped, by safe loaders only."""
    return _read(yaml.load, text, TOLERANT)


def _load_package(info: PackagesInfo) -> dict[str, Any]:
    """The content of the managed package file, tags skipped (blocking)."""
    if info.file is None or not info.file.exists():
        return {}
    try:
        data = _parse(info.file.read_text(encoding="utf-8")) or {}
    except (OSError, UnicodeDecodeError, yaml.YAMLError):
        return {}
    if isinstance(data, dict) and PACKAGE_NAME in data:
        data = data[PACKAGE_NAME] or {}
    # edited by hand into something else: nothing of ours to read
    return data if isinstance(data, dict) else {}


def settles_days(info: PackagesInfo) -> bool:
    """Whether the file sets how long history is kept, or may set it (blocking).

    By a number, or with ``auto_purge`` off, which keeps everything. It may when
    one of them, the block or the whole file is behind a tag (``recorder:
    !include ...``), and when the file cannot be read.
    """
    if info.file is None or not info.file.exists():
        return False
    try:
        data = _parse(info.file.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, yaml.YAMLError):
        return True
    if isinstance(data, dict) and info.mode == "include_dir_merge_named":
        data = data.get(PACKAGE_NAME)  # at the top nothing is read
    recorder = data.get("recorder") if isinstance(data, dict) else data
    if isinstance(recorder, dict):
        purges = _setting("auto_purge", recorder.get("auto_purge", True))
        return "purge_keep_days" in recorder or not purges
    return isinstance(recorder, _Tagged)


def add_days(info: PackagesInfo, days: int) -> bool:
    """Put the number of days into a file edited by hand, all else as it is (blocking).

    False when it cannot be placed safely; nothing is written then.
    """
    if info.file is None or not info.file.exists():
        return False
    line = f"purge_keep_days: {days}"
    try:
        text = info.file.read_text(encoding="utf-8")
        root, before = _compose(text), _parse(text)
        named = _entry(root, PACKAGE_NAME)
        if (named is not None) is not (info.mode == "include_dir_merge_named"):
            return False  # written for the other kind of include: not read there
        package = named or root
        recorder = _entry(package, "recorder")
        if isinstance(recorder, yaml.MappingNode) and recorder.value:
            first = recorder.value[0][0].start_mark
            lines = text.splitlines(keepends=True)
            lines.insert(first.line, f"{' ' * first.column}{line}\n")
            new = "".join(lines)
        elif recorder is None and package is root:
            new = f"{text.rstrip()}\nrecorder:\n  {line}\n"
        else:
            return False
        after = _parse(new)
    except (OSError, UnicodeDecodeError, yaml.YAMLError):
        return False
    # read again: the number is in, and nothing else changed
    block = after.get(PACKAGE_NAME, after) if isinstance(after, dict) else None
    settings = block.get("recorder") if isinstance(block, dict) else None
    if not isinstance(block, dict) or not isinstance(settings, dict):
        return False
    if settings.get("purge_keep_days") != days:
        return False
    # a block of its own: what an alias (``*name``) repeats elsewhere keeps the number
    block["recorder"] = {k: v for k, v in settings.items() if k != "purge_keep_days"}
    if recorder is None:
        del after["recorder"]
    if after != (before or {}):
        return False
    _write(info.file, new)
    return True


def read_package(info: PackagesInfo) -> dict[str, Any]:
    """The recorder block currently in the managed package file (blocking)."""
    data = _load_package(info)
    recorder = data.get("recorder") or {}
    recorder = recorder if isinstance(recorder, dict) else {}
    # only what is ours: a db_url or an include added by hand is the user's
    block: dict[str, Any] = {
        key: value
        for key in SETTING_KEYS
        if (value := _setting(key, recorder.get(key))) is not None
    }
    exclude = recorder.get("exclude")
    if isinstance(exclude, dict):
        lists = {
            # by hand one value, or several with commas, may stand without a list
            key: [v.strip() for v in values.split(",")] if isinstance(values, str) else values
            for key in ("entities", *FILTER_KEYS)
            if isinstance(values := exclude.get(key), str | list)
        }
        block["exclude"] = {
            key: [value for value in values if isinstance(value, str)]
            for key, values in lists.items()
        }
    templates = data.get("template")
    if isinstance(templates, list) and templates:
        block[TEMPLATE_KEY] = templates
    core = data.get("homeassistant") or {}
    customize = core.get("customize") if isinstance(core, dict) else None
    if isinstance(customize, dict):
        off = sorted(
            e
            for e, v in customize.items()
            if isinstance(v, dict) and v.get("state_class", 0) is None
        )
        if off:
            block[CUSTOMIZE_KEY] = off
    return block


def block_entities(block: dict[str, Any]) -> list[str]:
    """Excluded entity ids of a block."""
    return sorted({str(e) for e in (block.get("exclude") or {}).get("entities") or []})


def block_filters(block: dict[str, Any]) -> dict[str, list[str]]:
    """Excluded domains, globs and event types of a block."""
    exclude = block.get("exclude") or {}
    return {key: sorted({str(v) for v in exclude.get(key) or []}) for key in FILTER_KEYS}


def block_settings(block: dict[str, Any]) -> dict[str, Any]:
    """Global settings of a block."""
    return {key: block[key] for key in SETTING_KEYS if key in block}


def validate_settings(settings: dict[str, Any], locked: set[str]) -> dict[str, Any]:
    """Check types and ranges; refuse keys the user sets in YAML."""
    clean: dict[str, Any] = {}
    for key, value in settings.items():
        if key not in SETTING_KEYS:
            raise ValueError(f"unknown setting {key}")
        if key in locked:
            raise ValueError(f"{key} is set in your own YAML configuration")
        if value is None:
            continue
        kind, low, high = SETTING_KEYS[key]
        if kind is bool:
            if not isinstance(value, bool):
                raise ValueError(f"{key} must be true or false")
            clean[key] = value
            continue
        if isinstance(value, bool) or not isinstance(value, int | float) or int(value) != value:
            raise ValueError(f"{key} must be a whole number")
        if not low <= int(value) <= high:
            raise ValueError(f"{key} must be between {low} and {high}")
        clean[key] = int(value)
    return clean


def user_locked_settings(config_dir: str, *, strict: bool = False) -> dict[str, Any]:
    """Recorder settings the user defines in YAML outside our package (blocking).

    These must not be written by Storage Manager: a duplicate key makes Home
    Assistant reject the whole package. ``strict`` raises when the file cannot
    be read, instead of locking nothing.
    """
    try:
        from homeassistant.util.yaml import Secrets, load_yaml_dict  # noqa: PLC0415

        config = load_yaml_dict(Path(config_dir) / "configuration.yaml", Secrets(Path(config_dir)))
    except Exception as err:  # noqa: BLE001 - broken YAML: lock nothing, HA will complain
        if strict:
            raise
        _LOGGER.debug("Could not read configuration.yaml: %s", err)
        return {}
    blocks: list[Any] = [config.get("recorder")]
    packages = (config.get("homeassistant") or {}).get("packages") or {}
    if isinstance(packages, dict):
        blocks += [
            (pkg or {}).get("recorder")
            for name, pkg in packages.items()
            if name != PACKAGE_NAME and isinstance(pkg, dict)
        ]
    locked: dict[str, Any] = {}
    for block in blocks:
        if isinstance(block, dict):
            for key in SETTING_KEYS:
                if key in block:
                    locked[key] = block[key]
    return locked


def is_recorded(hass: HomeAssistant, entity_id: str) -> bool:
    """Whether the running recorder writes this entity."""
    entity_filter = get_instance(hass).entity_filter
    return entity_filter is None or bool(entity_filter(entity_id))


async def async_yaml_recorder_config(hass: HomeAssistant) -> dict[str, Any]:
    """The effective recorder YAML (main config + packages), best effort."""
    try:
        from homeassistant.config import async_hass_config_yaml  # noqa: PLC0415

        conf = await async_hass_config_yaml(hass)
    except Exception as err:  # noqa: BLE001 - invalid YAML etc.
        _LOGGER.debug("Could not read configuration: %s", err)
        return {}
    recorder = conf.get("recorder") or {}
    return recorder if isinstance(recorder, dict) else {}


class YamlFilters(TypedDict, total=False):
    """What the user's own ``recorder:`` lines filter; empty before they are read."""

    # domains, entity_globs, entities, event_types -> values
    include: dict[str, list[str]]
    exclude: dict[str, list[str]]
    purge_keep_days: int | None
    # only what is named is recorded: excluding more has no effect
    uses_include: bool


def summarize_filters(recorder_conf: dict[str, Any]) -> YamlFilters:
    """Short description of include/exclude filters for the UI."""
    out: YamlFilters = {}
    sections: tuple[Literal["include", "exclude"], ...] = ("include", "exclude")
    for section in sections:
        block = recorder_conf.get(section) or {}
        if not isinstance(block, dict):
            continue
        filters = {
            # one value may stand without a list, as Home Assistant takes it too
            key: sorted(
                str(v) for v in ([block[key]] if isinstance(block[key], str) else block[key])
            )
            for key in ("domains", "entity_globs", "entities", "event_types")
            if isinstance(block.get(key), str | list) and block[key]
        }
        if filters:
            out[section] = filters
    out["purge_keep_days"] = recorder_conf.get("purge_keep_days")
    out["uses_include"] = bool(out.get("include"))
    return out


def _entity_options_module() -> Any:
    try:
        from homeassistant.components.recorder import entity_options  # noqa: PLC0415
    except ImportError:  # pragma: no cover - before Home Assistant 2026.10
        return None
    return entity_options


def core_entity_options(module: Any = None) -> str | None:
    """How far Home Assistant's own per-entity recorder options have come.

    ``None``: not present. ``read_only``: entities can be asked whether they
    are recorded (2026.10). ``writable``: the recorder offers a way to change
    it, which Storage Manager will use instead of the package file.
    """
    if module is None:
        module = _entity_options_module()
        if module is None:
            return None
    names = [n for n in dir(module) if not n.startswith("_")]
    if any(("update" in n or "set" in n) and n != "async_setup" for n in names):
        return "writable"
    return "read_only"
