"""WebSocket commands for storage and system, and for system access and data flow. Read-only, but for
the notes that an access, or the empty fields of an integration, are meant to be so, which Housekeeper
keeps in its own storage."""

from __future__ import annotations

import asyncio
from datetime import UTC, datetime
from typing import Any

import voluptuous as vol
from homeassistant.components import websocket_api
from homeassistant.core import HomeAssistant, callback

from .access import access_report, entry_reports
from .access_state import REASON_LIMIT
from .archived import mark as mark_archived
from .card_resources import is_editable, mark, used_card_types
from .const import DOMAIN
from .hacs import hacs_repositories
from .inventory import InventoryScanner
from .open_flows import open_flows
from .sensitive_fields import sensitive_fields
from .system_usage import system_light, system_usage
from .ws_common import _versioned, with_scanner

SYSTEM_TIMEOUT = 90  # seconds; the Supervisor's disk walk and the size of www can take a while
LIGHT_TIMEOUT = 20  # the Supervisor's host info and a short CPU sample
ACCESS_TIMEOUT = 45  # the Supervisor answers for every app


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/system_usage",
        vol.Optional("fresh", default=False): bool,
        vol.Optional("quick", default=False): bool,
    }
)
@websocket_api.async_response
@with_scanner
async def websocket_system_usage(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
    scanner: InventoryScanner,
) -> None:
    """Disk, memory, CPU and the largest consumers of space. Read-only."""
    try:
        async with asyncio.timeout(SYSTEM_TIMEOUT):
            result = await system_usage(
                hass, used_card_types(scanner.snapshot), msg["fresh"], msg["quick"]
            )
        result["history"] = scanner.load.series()
        result["cards_editable"] = is_editable(hass)
        mark(result["cards"], scanner.snapshot, result["cards_editable"])
    except Exception as err:
        connection.send_error(msg["id"], "system_failed", f"{type(err).__name__}: {err}")
        return
    connection.send_result(msg["id"], _versioned(result))


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/system_light"})
@websocket_api.async_response
@with_scanner
async def websocket_system_light(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
    scanner: InventoryScanner,
) -> None:
    """Disk, memory and CPU for the overview, without the slow folder walk. Read-only."""
    try:
        async with asyncio.timeout(LIGHT_TIMEOUT):
            result = await system_light(hass)
    except Exception as err:
        connection.send_error(msg["id"], "system_failed", f"{type(err).__name__}: {err}")
        return
    connection.send_result(msg["id"], _versioned(result))


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/starts"})
@websocket_api.async_response
@with_scanner
async def websocket_starts(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
    scanner: InventoryScanner,
) -> None:
    """How long the last starts of Home Assistant took, and each integration's set-up time. Read-only."""
    connection.send_result(msg["id"], _versioned(scanner.starts.report()))


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/access"})
@websocket_api.async_response
@with_scanner
async def websocket_access(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
    scanner: InventoryScanner,
) -> None:
    """System access and data flow of the integrations, rights of the apps. Read-only."""
    try:
        async with asyncio.timeout(ACCESS_TIMEOUT):
            result = await access_report(
                hass,
                scanner.ignored,
                [
                    {**item, **(scanner.get_details("automation", item["object_id"]) or {})}
                    for item in (scanner.snapshot or {}).get("objects", [])
                    if item["object_type"] == "automation"
                ],
            )
    except Exception as err:
        connection.send_error(msg["id"], "access_failed", f"{type(err).__name__}: {err}")
        return
    scanner.access_state.annotate(result.get("entries", []), datetime.now(UTC))
    connection.send_result(msg["id"], _versioned(result))


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/access_known",
        vol.Required("entry_id"): str,
        vol.Required("known"): bool,
        vol.Optional("reason", default=""): vol.All(str, vol.Length(max=REASON_LIMIT)),
    }
)
@callback
@with_scanner
def websocket_access_known(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
    scanner: InventoryScanner,
) -> None:
    """Say that the access of an integration is meant to be so, or take that back. Housekeeper's own data only."""
    if not scanner.access_state.set_known(
        msg["entry_id"], msg["known"], msg["reason"], datetime.now(UTC)
    ):
        connection.send_error(msg["id"], "not_found", "Unknown integration entry")
        return
    connection.send_result(msg["id"], {"entry_id": msg["entry_id"], "known": msg["known"]})


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/sensitive_fields"})
@websocket_api.async_response
@with_scanner
async def websocket_sensitive_fields(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
    scanner: InventoryScanner,
) -> None:
    """Which config entries hold credentials, of what kind and whether set. Never a value."""
    result = await sensitive_fields(hass)
    scanner.access_state.annotate_secrets(result.get("entries", []), datetime.now(UTC))
    try:
        reach = {item["entry_id"]: item for item in await entry_reports(hass)}
    except Exception:  # noqa: BLE001 - the credentials stay readable without the cross reference
        reach = {}
    for item in result.get("entries", []):
        found = reach.get(item["entry_id"])
        item["reach"] = (
            {
                "cloud": bool(found["external"]),
                "system": bool(found["access"] or found["gps"] or found["camera"]),
            }
            if found
            else None
        )
    connection.send_result(msg["id"], _versioned(result))


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/secret_known",
        vol.Required("entry_id"): str,
        vol.Required("known"): bool,
    }
)
@callback
@with_scanner
def websocket_secret_known(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
    scanner: InventoryScanner,
) -> None:
    """Say that the empty credential fields of an integration are meant so, or take that back.
    Housekeeper's own data only."""
    if not scanner.access_state.set_secret_known(msg["entry_id"], msg["known"], datetime.now(UTC)):
        connection.send_error(msg["id"], "not_found", "Unknown integration entry")
        return
    connection.send_result(msg["id"], {"entry_id": msg["entry_id"], "known": msg["known"]})


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/persons"})
@websocket_api.async_response
@with_scanner
async def websocket_persons(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
    scanner: InventoryScanner,
) -> None:
    """Persons with their account, phones and trackers, the accounts and the tokens. Read-only,
    and never where somebody is."""
    connection.send_result(msg["id"], _versioned(await scanner.persons_report()))


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/open_flows"})
@callback
def websocket_open_flows(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    """The discoveries and set-up requests that wait in Home Assistant. Read-only."""
    connection.send_result(msg["id"], _versioned({"flows": open_flows(hass)}))


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/hacs_repositories"})
@callback
@with_scanner
def websocket_hacs_repositories(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
    scanner: InventoryScanner,
) -> None:
    """Every installed HACS repository, whether HACS removed it, and who uses an archived one. Read-only."""
    rows = hacs_repositories(hass)
    mark_archived(rows or [], scanner.snapshot, scanner.ignored)
    connection.send_result(
        msg["id"], _versioned({"available": rows is not None, "repositories": rows or []})
    )


@callback
def async_register(hass: HomeAssistant) -> None:
    """Register the storage, access and credential-overview commands."""
    websocket_api.async_register_command(hass, websocket_system_usage)
    websocket_api.async_register_command(hass, websocket_system_light)
    websocket_api.async_register_command(hass, websocket_starts)
    websocket_api.async_register_command(hass, websocket_access)
    websocket_api.async_register_command(hass, websocket_access_known)
    websocket_api.async_register_command(hass, websocket_secret_known)
    websocket_api.async_register_command(hass, websocket_sensitive_fields)
    websocket_api.async_register_command(hass, websocket_persons)
    websocket_api.async_register_command(hass, websocket_open_flows)
    websocket_api.async_register_command(hass, websocket_hacs_repositories)
