"""WebSocket API for Armadarr companion card and dashboard integrations."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import probatio
from homeassistant.components.websocket_api import async_register_command
from homeassistant.components.websocket_api.decorators import (
    async_response,
    websocket_command,
)
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import config_validation as cv

from .const import CONF_APP_TYPE, DOMAIN
from .image_proxy import rewrite_media_image_urls
from .parsers import parse_event

if TYPE_CHECKING:
    from homeassistant.components.websocket_api.connection import ActiveConnection

    from .data import ArmadarrConfigEntry

WS_REGISTERED_KEY = "websocket_registered"
MEDIA_APPS = frozenset({"Sonarr", "Radarr", "Lidarr", "Readarr", "Whisparr"})
QUEUE_APPS = MEDIA_APPS
HEALTH_APPS = MEDIA_APPS


def _get_loaded_entries(
    hass: HomeAssistant,
    entry_ids: list[str] | None = None,
) -> list[ArmadarrConfigEntry]:
    """Return loaded Armadarr config entries, optionally filtered by ``entry_ids``."""
    entries: list[ArmadarrConfigEntry] = [
        entry
        for entry in hass.config_entries.async_entries(DOMAIN)
        if getattr(entry, "runtime_data", None) is not None
    ]
    if entry_ids:
        requested = set(entry_ids)
        return [entry for entry in entries if entry.entry_id in requested]
    return entries


def _serialize_instance(entry: ArmadarrConfigEntry) -> dict[str, Any]:
    """Return metadata and supported capabilities for a config entry."""
    app_type = str(entry.data[CONF_APP_TYPE])
    return {
        "entry_id": entry.entry_id,
        "title": entry.title,
        "app_type": app_type,
        "capabilities": {
            "media": app_type in MEDIA_APPS,
            "queue": app_type in QUEUE_APPS,
            "search_add": app_type in MEDIA_APPS,
            "health": app_type in HEALTH_APPS,
            "disk_space": app_type in HEALTH_APPS,
        },
    }


def _extract_status_messages(raw_messages: Any) -> list[str]:
    """Flatten *arr queue statusMessages into plain strings."""
    messages: list[str] = []
    if not isinstance(raw_messages, list):
        return messages
    for entry in raw_messages:
        if not isinstance(entry, dict):
            continue
        title = entry.get("title")
        nested = entry.get("messages")
        if isinstance(nested, list) and nested:
            messages.extend(str(msg) for msg in nested if msg)
        elif title:
            messages.append(str(title))
    return messages


def _serialize_queue_item(
    record: dict[str, Any],
    entry: ArmadarrConfigEntry,
) -> dict[str, Any]:
    """Normalize a single *arr queue record for frontend consumption."""
    size = float(record.get("size") or 0)
    size_left = float(record.get("sizeleft") or 0)
    progress = (
        round(max(0.0, min(100.0, ((size - size_left) / size) * 100.0)), 1)
        if size > 0
        else 0.0
    )
    quality_obj = record.get("quality")
    quality_name = ""
    if isinstance(quality_obj, dict):
        inner = quality_obj.get("quality")
        if isinstance(inner, dict):
            quality_name = str(inner.get("name") or "")

    return {
        "id": record.get("id"),
        "title": record.get("title") or "Unknown",
        "status": record.get("status") or "",
        "tracked_download_status": record.get("trackedDownloadStatus") or "",
        "tracked_download_state": record.get("trackedDownloadState") or "",
        "status_messages": _extract_status_messages(record.get("statusMessages")),
        "size": size,
        "size_left": size_left,
        "progress": progress,
        "timeleft": record.get("timeleft") or "",
        "protocol": record.get("protocol") or "",
        "download_client": record.get("downloadClient") or "",
        "quality": quality_name,
        "entry_id": entry.entry_id,
        "app_type": str(entry.data[CONF_APP_TYPE]),
        "instance_title": entry.title,
    }


def _serialize_history_item(
    record: dict[str, Any],
    entry: ArmadarrConfigEntry,
) -> dict[str, Any]:
    """Normalize a single *arr history record for frontend consumption."""
    quality_obj = record.get("quality")
    quality_name = ""
    if isinstance(quality_obj, dict):
        inner = quality_obj.get("quality")
        if isinstance(inner, dict):
            quality_name = str(inner.get("name") or "")

    return {
        "id": record.get("id"),
        "event_type": record.get("eventType") or "",
        "source_title": record.get("sourceTitle") or "",
        "date": record.get("date") or "",
        "quality": quality_name,
        "entry_id": entry.entry_id,
        "app_type": str(entry.data[CONF_APP_TYPE]),
        "instance_title": entry.title,
    }


def _serialize_status(entry: ArmadarrConfigEntry) -> dict[str, Any]:
    """Build status, health, disk space, and update summary for an instance."""
    std_data = entry.runtime_data.standard_coordinator.data or {}
    daily_data = entry.runtime_data.daily_coordinator.data or {}
    app_type = str(entry.data[CONF_APP_TYPE])

    system_status = std_data.get("system_status")
    version = (
        str(system_status.get("version"))
        if isinstance(system_status, dict) and system_status.get("version")
        else None
    )

    updates = std_data.get("update") or []
    latest_version: str | None = None
    update_available = False
    if isinstance(updates, list):
        for upd in updates:
            if isinstance(upd, dict) and upd.get("latest") and not upd.get("installed"):
                update_available = True
                if upd.get("version"):
                    latest_version = str(upd["version"])
                break

    queue_raw = std_data.get("queue")
    if isinstance(queue_raw, dict):
        queue_size = int(
            queue_raw.get("totalRecords", len(queue_raw.get("records", [])))
        )
    elif isinstance(queue_raw, list):
        queue_size = len(queue_raw)
    else:
        queue_size = 0

    health_items = [
        {
            "type": str(item.get("type") or "warning"),
            "source": str(item.get("source") or ""),
            "message": str(item.get("message") or ""),
            "wiki_url": str(item.get("wikiUrl") or ""),
        }
        for item in (std_data.get("health") or [])
        if isinstance(item, dict)
    ]

    disk_space = [
        {
            "path": str(folder.get("path") or ""),
            "free_gb": round((folder.get("freeSpace") or 0) / (1024**3), 2),
            "total_gb": round((folder.get("totalSpace") or 0) / (1024**3), 2),
        }
        for folder in (std_data.get("root_folder") or [])
        if isinstance(folder, dict) and folder.get("path")
    ]

    return {
        "entry_id": entry.entry_id,
        "title": entry.title,
        "app_type": app_type,
        "connected": system_status is not None,
        "version": version,
        "update_available": update_available,
        "latest_version": latest_version,
        "queue_size": queue_size,
        "missing_count": int(daily_data.get("missing_count", 0)),
        "unmonitored_count": int(daily_data.get("unmonitored_count", 0)),
        "health": health_items,
        "disk_space": disk_space,
    }


def _collect_media_items(
    raw_items: Any,
    entry: ArmadarrConfigEntry,
) -> list[dict[str, Any]]:
    """Parse raw calendar/wanted items and attach proxied artwork and metadata."""
    if not isinstance(raw_items, list):
        return []
    app_type = str(entry.data[CONF_APP_TYPE])
    image_secret = entry.runtime_data.image_secret
    parsed: list[dict[str, Any]] = []
    for raw in raw_items:
        if not isinstance(raw, dict):
            continue
        item = parse_event(raw, app_type)
        if not item:
            continue
        rewrite_media_image_urls(item, entry.entry_id, image_secret)
        item["entry_id"] = entry.entry_id
        item["app_type"] = app_type
        item["instance_title"] = entry.title
        parsed.append(item)
    return parsed


@websocket_command(
    {
        probatio.Required("type"): "armadarr/list_instances",
    }
)
@callback
def ws_list_instances(
    hass: HomeAssistant,
    connection: ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Handle armadarr/list_instances WebSocket command."""
    entries = _get_loaded_entries(hass)
    connection.send_result(
        msg["id"],
        {"instances": [_serialize_instance(entry) for entry in entries]},
    )


@websocket_command(
    {
        probatio.Required("type"): "armadarr/get_data",
        probatio.Optional("entry_id"): cv.string,
        probatio.Optional("entry_ids"): [cv.string],
    }
)
@callback
def ws_get_data(
    hass: HomeAssistant,
    connection: ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Handle armadarr/get_data WebSocket command."""
    requested_ids: list[str] | None = None
    if msg.get("entry_ids"):
        requested_ids = list(msg["entry_ids"])
    elif msg.get("entry_id"):
        requested_ids = [msg["entry_id"]]

    entries = _get_loaded_entries(hass, requested_ids)

    upcoming: list[dict[str, Any]] = []
    wanted: list[dict[str, Any]] = []
    queue: list[dict[str, Any]] = []
    history: list[dict[str, Any]] = []
    status: list[dict[str, Any]] = []

    for entry in entries:
        std_data = entry.runtime_data.standard_coordinator.data or {}
        daily_data = entry.runtime_data.daily_coordinator.data or {}

        upcoming.extend(_collect_media_items(std_data.get("calendar"), entry))
        wanted.extend(_collect_media_items(daily_data.get("wanted"), entry))

        queue_raw = std_data.get("queue")
        queue_records = (
            queue_raw.get("records", [])
            if isinstance(queue_raw, dict)
            else queue_raw
            if isinstance(queue_raw, list)
            else []
        )
        queue.extend(
            _serialize_queue_item(record, entry)
            for record in queue_records
            if isinstance(record, dict)
        )

        history_records = std_data.get("history") or []
        history.extend(
            _serialize_history_item(record, entry)
            for record in history_records
            if isinstance(record, dict)
        )

        status.append(_serialize_status(entry))

    upcoming.sort(key=lambda item: str(item.get("airdate") or ""))
    wanted.sort(key=lambda item: str(item.get("airdate") or ""), reverse=True)
    history.sort(key=lambda item: str(item.get("date") or ""), reverse=True)

    connection.send_result(
        msg["id"],
        {
            "instances": [_serialize_instance(entry) for entry in entries],
            "upcoming": upcoming,
            "wanted": wanted,
            "queue": queue,
            "history": history,
            "status": status,
        },
    )


async def async_refresh_entries(
    hass: HomeAssistant,
    requested_ids: list[str] | None,
    scope: str = "all",
) -> list[str]:
    """Refresh coordinators for the requested Armadarr entries."""
    entries = _get_loaded_entries(hass, requested_ids)
    refreshed: list[str] = []

    for entry in entries:
        if scope in {"standard", "all"}:
            await entry.runtime_data.standard_coordinator.async_request_refresh()
        if scope in {"daily", "all"}:
            await entry.runtime_data.daily_coordinator.async_request_refresh()
        refreshed.append(entry.entry_id)

    return refreshed


@websocket_command(
    {
        probatio.Required("type"): "armadarr/refresh",
        probatio.Optional("entry_id"): cv.string,
        probatio.Optional("entry_ids"): [cv.string],
        probatio.Optional("scope", default="all"): probatio.In(
            ["standard", "daily", "all"]
        ),
    }
)
@async_response
async def ws_refresh(
    hass: HomeAssistant,
    connection: ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Handle armadarr/refresh WebSocket command."""
    requested_ids: list[str] | None = None
    if msg.get("entry_ids"):
        requested_ids = list(msg["entry_ids"])
    elif msg.get("entry_id"):
        requested_ids = [msg["entry_id"]]

    scope: str = msg.get("scope", "all")
    refreshed = await async_refresh_entries(hass, requested_ids, scope)
    connection.send_result(msg["id"], {"refreshed": refreshed})


def async_register_websocket_api(hass: HomeAssistant) -> None:
    """Register Armadarr WebSocket commands once per Home Assistant instance."""
    domain_data = hass.data.setdefault(DOMAIN, {})
    if domain_data.get(WS_REGISTERED_KEY):
        return
    async_register_command(hass, ws_list_instances)
    async_register_command(hass, ws_get_data)
    async_register_command(hass, ws_refresh)
    domain_data[WS_REGISTERED_KEY] = True
