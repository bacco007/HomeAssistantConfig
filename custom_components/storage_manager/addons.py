"""Add-on sizes, one add-on at a time.

The Supervisor's disk usage tree lists one folder per add-on under the
add-on data and the add-on configuration. This module matches those folders
to the installed add-ons, so each add-on shows its own size, and lists the
folders that belong to no installed add-on. Read-only: nothing here deletes.
"""

from __future__ import annotations

import logging
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers.hassio import is_hassio

_LOGGER = logging.getLogger(__name__)

DATA = "apps_data"
CONFIG = "apps_config"


async def async_installed(hass: HomeAssistant) -> list[dict[str, Any]] | None:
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


def names(installed: list[dict[str, Any]] | None) -> dict[str, str]:
    """Map add-on slug -> name."""
    return {a["slug"]: a["name"] for a in installed or []}


def _folders(breakdown: dict[str, Any] | None, category: str) -> dict[str, int]:
    for child in (breakdown or {}).get("children") or []:
        if child.get("id") == category:
            return {
                str(c["id"]): int(c.get("used_bytes") or 0) for c in child.get("children") or []
            }
    return {}


def sizes(
    breakdown: dict[str, Any] | None, installed: list[dict[str, Any]] | None
) -> dict[str, Any] | None:
    """Size of each installed add-on and the folders no installed add-on owns.

    None when the Supervisor gave neither a disk usage tree with add-on
    folders nor a list of add-ons (not a Supervisor installation).
    """
    data = _folders(breakdown, DATA)
    config = _folders(breakdown, CONFIG)
    if installed is None and not data and not config:
        return None
    measured = bool(data or config)
    items: list[dict[str, Any]] = []
    for addon in installed or []:
        slug = addon["slug"]
        d, c = data.get(slug, 0), config.get(slug, 0)
        items.append({**addon, "data": d, "config": c, "total": d + c})
    items.sort(key=lambda a: (-a["total"], a["name"].lower()))
    known = {a["slug"] for a in installed or []}
    leftovers: list[dict[str, Any]] = []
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
        # only add-ons the user stopped: one in "error" or "unknown" is not a candidate to remove
        "stopped_bytes": sum(a["total"] for a in items if a["state"] == "stopped"),
    }
