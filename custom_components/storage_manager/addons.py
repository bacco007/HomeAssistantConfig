"""Add-on sizes, one add-on at a time.

The Supervisor's disk usage tree lists one folder per add-on under the
add-on data and the add-on configuration. This module matches those folders
to the installed add-ons, so each add-on shows its own size, and lists the
folders that belong to no installed add-on. Read-only: nothing here deletes.
"""

from __future__ import annotations

import logging
from typing import Any, TypedDict

from homeassistant.core import HomeAssistant
from homeassistant.helpers.hassio import is_hassio

from .disk import Node

_LOGGER = logging.getLogger(__name__)

DATA = "apps_data"
CONFIG = "apps_config"


class Installed(TypedDict):
    """An installed add-on, as the Supervisor lists it."""

    slug: str
    name: str
    state: str
    version: str | None
    update_available: bool


async def async_installed(hass: HomeAssistant) -> list[Installed] | None:
    """Installed add-ons with name, state and version, or None when unknown."""
    if not is_hassio(hass):
        return None
    try:
        # Imported lazily: hassio is only an after_dependency.
        from homeassistant.components.hassio import (  # noqa: PLC0415
            get_supervisor_client,
        )

        addons = await get_supervisor_client(hass).addons.list()
    except Exception as err:  # noqa: BLE001 - Supervisor may be busy or older
        _LOGGER.debug("Add-on list not available: %s", err)
        return None
    return [
        {
            "slug": str(a.slug),
            "name": str(getattr(a, "name", None) or a.slug),
            "state": str(getattr(a, "state", "") or "unknown"),
            "version": getattr(a, "version", None),
            "update_available": bool(getattr(a, "update_available", False)),
        }
        for a in addons
    ]


async def async_options(hass: HomeAssistant, slug: str) -> dict[str, Any] | None:
    """The settings of one add-on, or None when they cannot be read.

    They can hold passwords: the caller keeps only what it needs, and neither
    the settings nor an error text that could repeat them is logged.
    """
    try:
        # Imported lazily: hassio is only an after_dependency.
        from homeassistant.components.hassio import (  # noqa: PLC0415
            get_supervisor_client,
        )

        info = await get_supervisor_client(hass).addons.addon_info(slug)
    except Exception as err:  # noqa: BLE001 - Supervisor may be busy or older
        _LOGGER.debug("Settings of add-on %s not available: %s", slug, type(err).__name__)
        return None
    return dict(info.options or {})


def names(installed: list[Installed] | None) -> dict[str, str]:
    """Map add-on slug -> name."""
    return {a["slug"]: a["name"] for a in installed or []}


def _folders(breakdown: Node | None, category: str) -> dict[str, int]:
    for child in breakdown["children"] if breakdown is not None else []:
        if child["id"] == category:
            return {c["id"]: c["used_bytes"] for c in child["children"]}
    return {}


class Sized(Installed):
    """An installed add-on and what its folders take."""

    data: int
    config: int
    total: int


class Leftover(TypedDict):
    """The folders of an add-on that is not installed."""

    slug: str
    data: int
    config: int
    total: int


class Sizes(TypedDict):
    """The add-ons, the largest first."""

    # the Supervisor gave the folders' sizes
    measured: bool
    items: list[Sized]
    leftovers: list[Leftover]
    total: int
    leftover_bytes: int
    # only add-ons the user stopped: one in "error" or "unknown" is not a candidate to remove
    stopped_bytes: int


def sizes(breakdown: Node | None, installed: list[Installed] | None) -> Sizes | None:
    """Size of each installed add-on and the folders no installed add-on owns.

    None when the Supervisor gave neither a disk usage tree with add-on
    folders nor a list of add-ons (not a Supervisor installation).
    """
    data = _folders(breakdown, DATA)
    config = _folders(breakdown, CONFIG)
    if installed is None and not data and not config:
        return None
    measured = bool(data or config)
    items: list[Sized] = []
    for addon in installed or []:
        slug = addon["slug"]
        d, c = data.get(slug, 0), config.get(slug, 0)
        items.append({**addon, "data": d, "config": c, "total": d + c})
    items.sort(key=lambda a: (-a["total"], a["name"].lower()))
    known = {a["slug"] for a in installed or []}
    leftovers: list[Leftover] = []
    if installed is not None:
        for slug in sorted((set(data) | set(config)) - known):
            d, c = data.get(slug, 0), config.get(slug, 0)
            if d + c:
                leftovers.append({"slug": slug, "data": d, "config": c, "total": d + c})
        leftovers.sort(key=lambda a: -a["total"])
    return {
        "measured": measured,
        "items": items,
        "leftovers": leftovers,
        "total": sum(a["total"] for a in items),
        "leftover_bytes": sum(a["total"] for a in leftovers),
        "stopped_bytes": sum(a["total"] for a in items if a["state"] == "stopped"),
    }
