"""Recorder exclusions through a Home Assistant package file.

Home Assistant only reads recorder include/exclude filters from YAML at
startup. Packages are merged into the main configuration and list values
are concatenated, so a package that only contributes ``exclude.entities``
coexists with any recorder block the user already has.
"""

from __future__ import annotations

from dataclasses import dataclass
import logging
from pathlib import Path
import re
import secrets
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers.recorder import get_instance
import yaml

from .const import PACKAGE_FILE, PACKAGE_NAME

_LOGGER = logging.getLogger(__name__)

PACKAGES_RE = re.compile(
    r"^\s*packages\s*:\s*!(include_dir_named|include_dir_merge_named)\s+['\"]?([^'\"\s#]+)",
    re.MULTILINE,
)
HEADER = (
    "# Managed by Storage Manager - do not edit, changes are overwritten.\n"
    "# Recorder exclusions, settings and lean template copies chosen in the Storage Manager panel.\n"
)


@dataclass(frozen=True, kw_only=True)
class PackagesInfo:
    """Where (and how) the user's packages are included."""

    mode: str | None  # include_dir_named / include_dir_merge_named / None
    directory: Path | None
    file: Path | None

    @property
    def available(self) -> bool:
        return self.directory is not None

    def as_dict(self) -> dict[str, Any]:
        return {
            "available": self.available,
            "mode": self.mode,
            "directory": str(self.directory) if self.directory else None,
            "file": str(self.file) if self.file else None,
        }


def detect_packages(config_dir: str) -> PackagesInfo:
    """Find a directory based packages include in configuration.yaml (blocking)."""
    config_file = Path(config_dir) / "configuration.yaml"
    try:
        content = config_file.read_text(encoding="utf-8")
    except OSError:
        return PackagesInfo(mode=None, directory=None, file=None)
    match = PACKAGES_RE.search(content)
    if not match:
        return PackagesInfo(mode=None, directory=None, file=None)
    mode, rel_dir = match.group(1), match.group(2)
    directory = (Path(config_dir) / rel_dir).resolve()
    try:
        directory.relative_to(Path(config_dir).resolve())
    except ValueError:
        return PackagesInfo(mode=None, directory=None, file=None)
    return PackagesInfo(mode=mode, directory=directory, file=directory / PACKAGE_FILE)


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
    if stats_off:
        block[CUSTOMIZE_KEY] = sorted(set(stats_off))
    exclude: dict[str, list[str]] = {}
    if entities:
        exclude["entities"] = sorted(set(entities))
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
    # a name of its own per write: a second writer never finds its file taken away
    tmp = info.file.with_suffix(f".{secrets.token_hex(4)}.tmp")
    try:
        tmp.write_text(render_package(block, info.mode), encoding="utf-8")
        tmp.replace(info.file)
    finally:
        tmp.unlink(missing_ok=True)


def package_readable(info: PackagesInfo) -> bool:
    """Whether the managed package file is missing or valid YAML (blocking)."""
    if info.file is None or not info.file.exists():
        return True
    try:
        yaml.safe_load(info.file.read_text(encoding="utf-8"))
    except OSError, yaml.YAMLError:
        return False
    return True


def read_package(info: PackagesInfo) -> dict[str, Any]:
    """The recorder block currently in the managed package file (blocking)."""
    if info.file is None or not info.file.exists():
        return {}
    try:
        data = yaml.safe_load(info.file.read_text(encoding="utf-8")) or {}
    except OSError, yaml.YAMLError:
        return {}
    if isinstance(data, dict) and PACKAGE_NAME in data:
        data = data[PACKAGE_NAME] or {}
    if not isinstance(data, dict):
        return {}  # edited by hand into something else: nothing of ours to read
    recorder = data.get("recorder") or {}
    block = dict(recorder) if isinstance(recorder, dict) else {}
    templates = data.get("template")
    if isinstance(templates, list) and templates:
        block[TEMPLATE_KEY] = templates
    customize = (data.get("homeassistant") or {}).get("customize") or {}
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


def user_locked_settings(config_dir: str) -> dict[str, Any]:
    """Recorder settings the user defines in YAML outside our package (blocking).

    These must not be written by Storage Manager: a duplicate key makes Home
    Assistant reject the whole package.
    """
    try:
        from homeassistant.util.yaml import Secrets, load_yaml_dict  # noqa: PLC0415

        config = load_yaml_dict(Path(config_dir) / "configuration.yaml", Secrets(Path(config_dir)))
    except Exception as err:  # noqa: BLE001 - broken YAML: lock nothing, HA will complain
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


def summarize_filters(recorder_conf: dict[str, Any]) -> dict[str, Any]:
    """Short description of include/exclude filters for the UI."""
    out: dict[str, Any] = {}
    for section in ("include", "exclude"):
        block = recorder_conf.get(section) or {}
        if not isinstance(block, dict):
            continue
        filters = {
            key: sorted(str(v) for v in (block.get(key) or []))
            for key in ("domains", "entity_globs", "entities", "event_types")
            if block.get(key)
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
