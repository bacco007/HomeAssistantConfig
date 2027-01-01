"""What Home Assistant sends to InfluxDB, and how: a package file of its own.

Home Assistant reads this from YAML only. A package file works for that too,
and takes effect when the integration is reloaded, without a restart. It is a
file beside the recorder's, so that neither can break the other. Someone with a
filter of their own keeps it: what is switched on or off in the panel
(influx_pick.py) stands beside it, and Home Assistant adds both up.
"""

from __future__ import annotations

from collections.abc import Collection, Mapping
from fnmatch import fnmatchcase
import logging
from pathlib import Path
import secrets
from typing import Any

from homeassistant.core import valid_entity_id
import yaml

from .influx_client import INFLUX_DOMAIN
from .recorder_config import PackagesInfo

_LOGGER = logging.getLogger(__name__)

PACKAGE = "storage_manager_influxdb"
FIRST_LINE = "# Managed by Storage Manager: which entities Home Assistant sends to InfluxDB."
GLOB_MARKS = frozenset("*?[")
HEADER = f"{FIRST_LINE}\n# Chosen in the Storage Manager panel, changes here are overwritten.\n"


def is_glob(name: str) -> bool:
    """Whether a name left out stands for several entities."""
    return bool(GLOB_MARKS & set(name))


def lines(
    entities: Collection[str] | None,
    left_out: Collection[str] = (),
    more: Mapping[str, Any] | None = None,
    *,
    added: Collection[str] = (),
    rest: bool = False,
) -> dict[str, Any] | None:
    """What goes below ``influxdb:``; None: nothing is wanted.

    ``entities``: only these (None: no choice). ``left_out``: names and globs
    not to send. ``more``: lines that are no filter. ``added``: sent whatever
    else is said. ``rest``: everything not left out goes on being sent beside them.
    """
    found: dict[str, Any] = dict(more or {})
    globs = sorted(name for name in left_out if is_glob(name))
    single = sorted(name for name in left_out if not is_glob(name) and valid_entity_id(name))
    if entities is not None:
        named = sorted(
            e
            for e in {*entities, *added}
            if valid_entity_id(e)
            and (
                e in added or (e not in single and not any(fnmatchcase(e, glob) for glob in globs))
            )
        )
        # Home Assistant takes an empty list for "no filter" and would send everything
        found |= {"include": {"entities": named}} if named else {"exclude": {"entity_globs": ["*"]}}
        return found
    if single or globs:
        found["exclude"] = {
            **({"entities": single} if single else {}),
            **({"entity_globs": globs} if globs else {}),
        }
    if more_of := sorted(e for e in added if valid_entity_id(e)):
        found["include"] = {"entities": more_of, **({"entity_globs": ["*"]} if rest else {})}
    return found or None


def snippet(wanted: Mapping[str, Any]) -> str:
    """The lines as text for the user's own configuration."""
    return yaml.safe_dump({INFLUX_DOMAIN: dict(wanted)}, sort_keys=True, allow_unicode=True)


def _file(info: PackagesInfo) -> Path | None:
    return info.directory / f"{PACKAGE}.yaml" if info.directory is not None else None


def _ours(file: Path) -> bool:
    return file.read_text(encoding="utf-8").startswith(FIRST_LINE)


def free(info: PackagesInfo) -> bool:
    """Whether our file can be written: there is none of this name by someone else (blocking)."""
    file = _file(info)
    return file is not None and (not file.exists() or _ours(file))


def read_yaml(config_dir: str) -> tuple[dict[str, Any] | None, bool]:
    """The user's own ``influxdb:`` lines merged, and whether they filter (blocking).

    (None, False): there are none. A configuration that cannot be read counts
    as one with a filter: nothing is written beside what is not known.
    """
    try:
        from homeassistant.util.yaml import Secrets, load_yaml_dict  # noqa: PLC0415

        config = load_yaml_dict(Path(config_dir) / "configuration.yaml", Secrets(Path(config_dir)))
    except FileNotFoundError:
        return None, False
    except Exception as err:  # noqa: BLE001 - broken YAML: Home Assistant complains itself
        _LOGGER.debug("Could not read configuration.yaml: %s", err)
        return None, True
    core = config.get("homeassistant")
    packages = core.get("packages") if isinstance(core, dict) else None
    holders = [config]
    if isinstance(packages, dict):
        holders += [
            package
            for name, package in packages.items()
            if name != PACKAGE and isinstance(package, dict)
        ]
    # "influxdb:" with nothing below it is a setup too: Home Assistant's defaults
    found = [holder[INFLUX_DOMAIN] or {} for holder in holders if INFLUX_DOMAIN in holder]
    found = [part for part in found if isinstance(part, dict)]
    if not found:
        return None, False
    merged: dict[str, Any] = {}
    for part in found:
        merge(merged, part)
    return merged, any(
        isinstance(names, dict) and any(names.values())
        for names in (merged.get("include"), merged.get("exclude"))
    )


def merge(into: dict[str, Any], part: Mapping[str, Any]) -> None:
    """Add the lines of a package as Home Assistant does: lists add up, the first value stays."""
    for key, value in part.items():
        if isinstance(value, dict) and isinstance(into.get(key), dict | None):
            into[key] = into.get(key) or {}
            merge(into[key], value)
        elif isinstance(value, list) or isinstance(into.get(key), list):
            before = into.get(key)
            into[key] = [
                item
                for some in (before, value)
                for item in (some if isinstance(some, list) else [some])
                if item
            ]
        elif into.get(key) is None:
            into[key] = value


def fits(own: Mapping[str, Any], ours: Mapping[str, Any]) -> bool:
    """Whether Home Assistant can add ours to the user's lines, whichever comes first.

    A single value of theirs where we have a list is refused when their package
    is read after ours, and the rest of that package with it.
    """
    for key, value in ours.items():
        if key not in own:
            continue
        there = own[key]  # a key with nothing behind it is a single value too
        if isinstance(value, dict):
            if not (isinstance(there, dict) and fits(there, value)):
                return False
        elif isinstance(value, list) and not isinstance(there, list):
            return False
    return True


def write(info: PackagesInfo, wanted: Mapping[str, Any] | None) -> str | None:
    """Write what ``lines`` made, or take the file out with None (blocking).

    Returns what the file held before when it changed ("": there was none),
    None when it is as it should be. A file of this name someone else wrote
    stays untouched (FileExistsError).
    """
    file = _file(info)
    if file is None:
        if wanted is None:
            return None
        raise FileNotFoundError("Packages directory not configured")
    before = file.read_text(encoding="utf-8") if file.exists() else ""
    if before and not _ours(file):
        if wanted is None:
            return None
        raise FileExistsError(file.name)
    content = ""
    if wanted is not None:
        body: dict[str, Any] = {INFLUX_DOMAIN: dict(wanted)}
        if info.mode == "include_dir_merge_named":
            body = {PACKAGE: body}
        content = HEADER + yaml.safe_dump(body, sort_keys=True, allow_unicode=True)
    if content == before:
        return None
    put(info, content)
    return before


def put(info: PackagesInfo, content: str) -> None:
    """Put this text into the file; "" deletes it (blocking)."""
    file = _file(info)
    if file is None:
        return
    if not content:
        file.unlink(missing_ok=True)
        return
    file.parent.mkdir(parents=True, exist_ok=True)
    tmp = file.with_suffix(f".{secrets.token_hex(4)}.tmp")
    try:
        tmp.write_text(content, encoding="utf-8")
        tmp.replace(file)
    finally:
        tmp.unlink(missing_ok=True)
