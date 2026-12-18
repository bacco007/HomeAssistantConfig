"""Takes dashboard resources out of Home Assistant that load nothing any more.

Only the entry goes, never a file. An entry can go when its file is gone, when a later entry loads
the same file again, or when no dashboard uses a card of its file. Resources kept in YAML, outside
addresses and files of the Marketplace that are still there are only shown.
"""

from __future__ import annotations

import hashlib
import json
import os
from collections.abc import Mapping
from typing import Any
from urllib.parse import unquote

from homeassistant.core import HomeAssistant

from .system_usage import card_path, card_status, element_names, read_resources

MARKETPLACE = "/local/community/"
RULE = "resource_dead"  # the rule under "Rules & goals"


def _collection(hass: HomeAssistant) -> Any:
    """The resources Home Assistant keeps in its storage; None for YAML or when there are none."""
    lovelace = hass.data.get("lovelace")
    resources = getattr(lovelace, "resources", None)
    return resources if hasattr(resources, "async_delete_item") else None


def _file(url: str) -> str:
    """The address without version, the same for both ways to a file of the Marketplace."""
    clean = unquote(str(url).split("?", 1)[0].split("#", 1)[0])
    return MARKETPLACE + clean[len("/hacsfiles/") :] if clean.startswith("/hacsfiles/") else clean


def _dashboards(snapshot: Mapping[str, Any] | None) -> list[dict[str, Any]]:
    objects = (snapshot or {}).get("objects", [])
    return [item for item in objects if item["object_type"] == "dashboard"]


def used_card_types(snapshot: Mapping[str, Any] | None) -> set[str] | None:
    """The ``custom:`` card types of all dashboards read in the last scan; None without a scan."""
    if snapshot is None:
        return None
    return {
        card_type
        for item in _dashboards(snapshot)
        for card_type in (item.get("health") or {}).get("custom_types", [])
    }


def _all_read(snapshot: Mapping[str, Any] | None) -> bool:
    coverage = ((snapshot or {}).get("meta") or {}).get("coverage") or []
    return any(c["source"] == "dashboards" and c["state"] == "checked" for c in coverage)


def mark(
    rows: list[dict[str, Any]], snapshot: Mapping[str, Any] | None, editable: bool
) -> list[dict[str, Any]]:
    """Add to each resource whether its entry can go: ``stays``, ``reasons`` and ``used_by``.

    ``rows`` carry ``url``, ``type`` and the ``status`` of ``card_status``. ``stays`` is the
    address of the later entry that loads the same file.
    """
    users: dict[str, list[str]] = {}
    for item in _dashboards(snapshot):
        for file in {_file(c["source"]) for c in item.get("card_sources") or [] if c.get("source")}:
            users.setdefault(file, []).append(f"dashboard:{item['object_id']}")
    last = {(_file(row["url"]), row["type"]): row["url"] for row in rows}
    latest = {(_file(row["url"]), row["type"]): index for index, row in enumerate(rows)}
    unread = [] if _all_read(snapshot) else ["resource_dashboards_unread"]
    # A card whose file was not found for certain may come from any of the scripts.
    open_cards = any(
        card.get("state") == "unknown"
        for item in _dashboards(snapshot)
        for card in item.get("card_sources") or []
    )
    for index, row in enumerate(rows):
        used_by = users.get(_file(row["url"]), [])
        # The scan reads a script more closely than the list of its elements.
        if used_by and row["status"] in ("unused", "unknown"):
            row["status"] = "used"
        elif open_cards and row["status"] == "unused":
            row["status"] = "unknown"
        status, same = row["status"], (_file(row["url"]), row["type"])
        double = status not in ("missing", "external") and latest[same] != index
        row["stays"] = last[same] if double else None
        if not editable:
            reasons = ["resource_yaml"]
        elif status == "external":
            reasons = ["resource_external"]
        elif double:
            reasons, used_by = [], []
        elif status == "missing":
            reasons = [*(["resource_in_use"] if used_by else []), *unread]
        elif status == "unused":
            from_store = same[0].startswith(MARKETPLACE)
            reasons = ["resource_marketplace"] if from_store else ["resource_unused", *unread]
        else:
            reasons = ["resource_used" if status == "used" else "resource_unknown"]
        row["reasons"], row["used_by"] = reasons, used_by
    return rows


def is_editable(hass: HomeAssistant) -> bool:
    return _collection(hass) is not None


async def _marked(hass: HomeAssistant, snapshot: Mapping[str, Any]) -> list[dict[str, Any]]:
    """Every resource as it is now, marked."""
    resources = await read_resources(hass) or []
    used = used_card_types(snapshot)

    def read() -> list[dict[str, Any]]:
        rows = []
        for resource in resources:
            path = card_path(hass.config.config_dir, resource["url"])
            card = {
                "local": path is not None,
                "exists": path is not None and os.path.exists(path),
                "elements": element_names(path) if path and path.endswith((".js", ".mjs")) else [],
            }
            rows.append({**resource, "status": card_status(card, used)})
        return rows

    return mark(await hass.async_add_executor_job(read), snapshot, is_editable(hass))


def dead_items(
    rows: list[dict[str, Any]], snapshot: Mapping[str, Any] | None
) -> list[dict[str, Any]]:
    """The marked resources that load nothing, for the rule ``resource_dead``.

    Left out: a missing file a dashboard still needs (that is a finding), an unused one while a
    dashboard could not be read, and an unused card of the Marketplace.
    """
    items = []
    for row in rows:
        if row["stays"]:
            dead = "double"
        elif row["status"] == "missing" and not row["used_by"]:
            dead = "missing"
        elif (
            row["status"] == "unused"
            and _all_read(snapshot)
            and not _file(row["url"]).startswith(MARKETPLACE)
        ):
            dead = "unused"
        else:
            continue
        items.append(
            {
                "object_type": "resource",
                "object_id": row["id"] or row["url"],  # one from YAML has no ID
                "name": _file(row["url"]).rstrip("/").rsplit("/", 1)[-1] or row["url"],
                "url": row["url"],
                "dead": dead,
                "stays": row["stays"],
            }
        )
    return items


async def resource_facts(
    hass: HomeAssistant, enabled: Any, snapshot: Mapping[str, Any]
) -> list[dict[str, Any]] | None:
    """What the rule ``resource_dead`` reads; the files are only looked at while it is on.

    ``None`` when Home Assistant does not give the list.
    """
    if RULE not in enabled:
        return []
    if await read_resources(hass) is None:
        return None
    return dead_items(await _marked(hass, snapshot), snapshot)


async def prepare(hass: HomeAssistant, snapshot: Mapping[str, Any]) -> dict[str, dict[str, Any]]:
    """Every resource by its ID, with a fingerprint of all that speaks for removing it."""
    rows = await _marked(hass, snapshot)
    for row in rows:
        facts = [row[key] for key in ("url", "type", "status", "stays", "reasons")]
        row["fingerprint"] = hashlib.sha256(json.dumps(facts).encode()).hexdigest()[:16]
    return {row["id"]: row for row in rows if row["id"]}


async def listed(hass: HomeAssistant, resource_id: str) -> bool:
    return any(item["id"] == resource_id for item in await read_resources(hass) or [])


async def restore_data(hass: HomeAssistant, info: Mapping[str, Any]) -> dict[str, Any]:
    """What undo needs, read while the entry is still there: ``same`` counts the others like it."""
    resource = {"url": info["url"], "type": info["res_type"]}
    return {"resource": resource, "same": max(0, await _same(hass, resource) - 1)}


async def remove(hass: HomeAssistant, resource_id: str, info: Mapping[str, Any]) -> dict[str, Any]:
    """Take one entry out; returns what undo needs."""
    restore = await restore_data(hass, info)
    await _collection(hass).async_delete_item(resource_id)
    return restore


async def _same(hass: HomeAssistant, resource: Mapping[str, Any]) -> int:
    """How many entries have exactly this address and type."""
    rows = await read_resources(hass) or []
    return sum((r["url"], r["type"]) == (resource["url"], resource["type"]) for r in rows)


async def undo(hass: HomeAssistant, result: Mapping[str, Any]) -> str:
    """Add the entry again, at the end and with a new ID; one that is back already stays as it is."""
    collection, resource = _collection(hass), result["resource"]
    if collection is None:
        return "conflict_gone"
    # An exact double was left over on purpose: it is not the entry that was taken out.
    if await _same(hass, resource) <= result.get("same", 0):
        await collection.async_create_item({"res_type": resource["type"], "url": resource["url"]})
    return "undone"
