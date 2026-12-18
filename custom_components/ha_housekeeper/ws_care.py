"""WebSocket commands for care and settings: rules, batteries, marks, notes, goals, backups, preflight."""

from __future__ import annotations

import asyncio
from datetime import UTC, date, datetime
from typing import Any, cast

import voluptuous as vol
from homeassistant.components import websocket_api
from homeassistant.core import HomeAssistant, callback

from .auto_pause import AutoPauseError
from .backup_health import ATTEST_KINDS, backup_health
from .battery_care import BatteryError, merged_types
from .battery_forecast import battery_forecast
from .const import DOMAIN
from .events import DISMISS_REASONS
from .exceptions import ACTIONS as EXCEPTION_ACTIONS
from .exceptions import DAYS_MAX as EXCEPTION_DAYS_MAX
from .exceptions import GRACE_MAX as VACATION_GRACE_MAX
from .exceptions import KEYWORD_MAX as VACATION_KEYWORD_MAX
from .exceptions import KINDS as EXCEPTION_KINDS
from .exceptions import NOTE_MAX as EXCEPTION_NOTE_MAX
from .exceptions import PATTERN_ON as EXCEPTION_PATTERN_ON
from .exceptions import REVIEW_CHOICES as EXCEPTION_REVIEW_CHOICES
from .exceptions import SCOPES as EXCEPTION_SCOPES
from .exceptions import clean_rule, preview
from .exposure import exposure
from .goals import CATALOG as GOAL_CATALOG
from .goals import GOAL_RULES, RULE_PREFIX
from .goals import stand as goal_stand
from .ignored import REASON_LIMIT as IGNORE_REASON_LIMIT
from .inventory import InventoryScanner
from .issues import async_sync_flapping_issue
from .lifecycle import timeline
from .maintenance import check_configuration, preflight_report
from .marks import GRACE_DEFAULT, GRACE_MAX, NOT_SEEN_MAX
from .marks import KINDS as MARK_KINDS
from .marks import OBJECT_TYPES as MARK_TYPES
from .notes import NoteError
from .policies import RULES as POLICY_RULES
from .policies import evaluated
from .policies import preview as policy_preview
from .protection import MODES as PROTECTION_MODES
from .reminders import ReminderError
from .ws_common import (
    BACKUP_HEALTH_TIMEOUT,
    EXPOSURE_TIMEOUT,
    RELIABILITY_TIMEOUT,
    _versioned,
    panel_session_only,
    with_scanner,
)

GOAL_IDS = (*GOAL_CATALOG, *(RULE_PREFIX + rule for rule in GOAL_RULES))


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/preflight"})
@websocket_api.async_response
@with_scanner
async def websocket_preflight(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
    scanner: InventoryScanner,
) -> None:
    """The updates that are open and what to check before them: backup, space, repairs, integrations."""
    try:
        snapshot = await scanner.async_get_snapshot()
        try:
            async with asyncio.timeout(BACKUP_HEALTH_TIMEOUT):
                backup = await backup_health(
                    hass, scanner.attest, scanner.journal.plans, scanner.events
                )
        except Exception:  # noqa: BLE001 - without the report the backup line only says "unknown"
            backup = None
        result = await preflight_report(hass, snapshot, backup, await scanner.yaml_structure())
        # What follows an update: whether the watch is on, and the one that runs now.
        result["watch"] = {"hours": scanner.watch_hours, "active": scanner.watch_summary()}
    except Exception as err:
        connection.send_error(msg["id"], "scan_failed", f"{type(err).__name__}: {err}")
        return
    connection.send_result(msg["id"], result)


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/check_config"})
@websocket_api.async_response
async def websocket_check_config(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    """Run Home Assistant's configuration check on request; it changes nothing."""
    try:
        result = await check_configuration(hass)
    except Exception as err:  # noqa: BLE001 - the panel shows the reason
        connection.send_error(msg["id"], "check_config_failed", f"{type(err).__name__}: {err}")
        return
    connection.send_result(msg["id"], result)


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/policies"})
@websocket_api.async_response
@with_scanner
async def websocket_policies(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
    scanner: InventoryScanner,
) -> None:
    """Which quality rules are on and which objects break them. Read-only."""
    try:
        snapshot = await scanner.async_get_snapshot()
        result = await evaluated(hass, snapshot, scanner)
        scanner.policy_watch.annotate(result["rules"], datetime.now(UTC))
    except Exception as err:
        connection.send_error(msg["id"], "policies_failed", f"{type(err).__name__}: {err}")
        return
    connection.send_result(msg["id"], _versioned(result))


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/set_policy",
        vol.Required("rule"): vol.In(POLICY_RULES),
        vol.Required("enabled"): bool,
    }
)
@callback
@with_scanner
def websocket_set_policy(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
    scanner: InventoryScanner,
) -> None:
    """Switch one quality rule on or off. Only Housekeeper's own setting changes."""
    scanner.policies.set_enabled(msg["rule"], msg["enabled"])
    connection.send_result(msg["id"], {"enabled": sorted(scanner.policies.enabled)})


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/policy_preview"})
@websocket_api.async_response
@with_scanner
async def websocket_policy_preview(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
    scanner: InventoryScanner,
) -> None:
    """What the rules that are off would report. Read-only."""
    try:
        rules = await policy_preview(
            hass,
            await scanner.async_get_snapshot(),
            scanner.policies,
            scanner.ignored,
            scanner.replies,
            scanner.low_battery_percent,
            scanner.get_details,
        )
    except Exception as err:
        connection.send_error(msg["id"], "policies_failed", f"{type(err).__name__}: {err}")
        return
    connection.send_result(msg["id"], {"rules": rules})


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/set_policies",
        vol.Required("rules"): vol.All([vol.In(POLICY_RULES)], vol.Length(min=1)),
        vol.Required("enabled"): bool,
    }
)
@callback
@with_scanner
def websocket_set_policies(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
    scanner: InventoryScanner,
) -> None:
    """Switch several quality rules at once. Only Housekeeper's own setting changes."""
    changed = scanner.policies.set_many(msg["rules"], msg["enabled"])
    connection.send_result(msg["id"], {"changed": changed})


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/set_policy_limit",
        vol.Required("limit"): int,
        vol.Optional("rule", default="state_rate"): str,
    }
)
@callback
@with_scanner
def websocket_set_policy_limit(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
    scanner: InventoryScanner,
) -> None:
    """Set the limit of a rule. Only Housekeeper's own setting changes."""
    try:
        scanner.policies.set_limit(msg["limit"], msg["rule"])
    except ValueError as err:
        connection.send_error(msg["id"], "invalid_format", f"Not accepted: {err}")
        return
    connection.send_result(msg["id"], {"limit": scanner.policies.limits[msg["rule"]]})


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/set_policy_prefix",
        vol.Required("domain"): str,
        vol.Required("prefix"): str,
    }
)
@callback
@with_scanner
def websocket_set_policy_prefix(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
    scanner: InventoryScanner,
) -> None:
    """Set or remove the naming prefix of one domain (an empty prefix removes it)."""
    try:
        scanner.policies.set_prefix(msg["domain"].strip().lower(), msg["prefix"].strip().lower())
    except ValueError as err:
        connection.send_error(msg["id"], "invalid_format", f"Not accepted: {err}")
        return
    connection.send_result(msg["id"], {"prefixes": dict(scanner.policies.prefixes)})


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/exposure"})
@websocket_api.async_response
@with_scanner
async def websocket_exposure(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
    scanner: InventoryScanner,
) -> None:
    """Which entities assistants and bridges can reach. Read-only; only metadata, no secrets."""
    try:
        snapshot = await scanner.async_get_snapshot()
        async with asyncio.timeout(EXPOSURE_TIMEOUT):
            result = exposure(hass, snapshot)
    except Exception as err:
        connection.send_error(msg["id"], "exposure_failed", f"{type(err).__name__}: {err}")
        return
    connection.send_result(msg["id"], _versioned(result))


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/check_log",
        vol.Optional("days", default=7): vol.In((7, 30, 90)),
        vol.Optional("limit", default=200): vol.All(int, vol.Range(min=1, max=5000)),
    }
)
@websocket_api.async_response
@with_scanner
async def websocket_check_log(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
    scanner: InventoryScanner,
) -> None:
    """The changes of the checks over time; reads Housekeeper's own record only."""
    result = scanner.events.check_log(
        datetime.now(UTC), msg["days"], msg["limit"], scanner.config_changes.items
    )
    connection.send_result(msg["id"], _versioned(result))


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/check_log_mark",
        vol.Required("change"): vol.All(str, vol.Length(max=200)),
        vol.Required("reason"): vol.Any(None, vol.In(DISMISS_REASONS)),
    }
)
@websocket_api.async_response
@with_scanner
async def websocket_check_log_mark(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
    scanner: InventoryScanner,
) -> None:
    """Mark a change in the log as a false alarm, or take the mark away."""
    if not scanner.events.mark(msg["change"], msg["reason"]):
        connection.send_error(msg["id"], "check_log_unknown", "That change is no longer in the log")
        return
    async_sync_flapping_issue(hass, scanner.events.flapping(datetime.now(UTC)))
    connection.send_result(msg["id"], _versioned({"ok": True}))


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/backup_health"})
@websocket_api.async_response
@with_scanner
async def websocket_backup_health(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
    scanner: InventoryScanner,
) -> None:
    """Judge the backup strategy; reads the backup manager only."""
    try:
        async with asyncio.timeout(BACKUP_HEALTH_TIMEOUT):
            result = await backup_health(
                hass, scanner.attest, scanner.journal.plans, scanner.events
            )
    except Exception as err:
        connection.send_error(msg["id"], "backup_health_failed", f"{type(err).__name__}: {err}")
        return
    connection.send_result(msg["id"], _versioned(result))


@websocket_api.require_admin
@websocket_api.websocket_command(
    {vol.Required("type"): f"{DOMAIN}/battery_trend", vol.Optional("refresh", default=False): bool}
)
@websocket_api.async_response
@with_scanner
async def websocket_battery_trend(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
    scanner: InventoryScanner,
) -> None:
    """When working batteries will probably reach the limit. Reads daily statistics only."""
    snapshot = await scanner.async_get_snapshot()
    try:
        result = await battery_forecast(
            hass, scanner, snapshot, refresh=msg["refresh"], timeout=RELIABILITY_TIMEOUT
        )
    except Exception as err:
        connection.send_error(msg["id"], "battery_trend_failed", f"{type(err).__name__}: {err}")
        return
    scanner.adopt_battery_forecast(result)  # the card shows what the panel shows
    connection.send_result(msg["id"], _versioned(result))


def _battery_types_reply(scanner: InventoryScanner) -> dict[str, Any]:
    """The types the panel takes over as they are: those of Battery Notes must stay in."""
    objects = (scanner.snapshot or {}).get("objects", [])
    ids = [
        o["object_id"]
        for o in objects
        if o["object_type"] == "entity" and o.get("device_class") == "battery"
    ]
    return {
        "types": merged_types(objects, ids, scanner.batteries.types),
        "custom_types": scanner.batteries.custom_types,
    }


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/battery_type_set",
        vol.Required("entity_id"): str,
        vol.Required("battery_type"): str,
    }
)
@callback
@with_scanner
def websocket_battery_type_set(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
    scanner: InventoryScanner,
) -> None:
    """Set the battery type of one sensor (empty = take it back). Only Housekeeper's list changes."""
    try:
        scanner.batteries.set_type(msg["entity_id"], msg["battery_type"])
    except BatteryError as err:
        connection.send_error(msg["id"], "invalid_format", f"Not accepted: {err}")
        return
    scanner.announce_changes()  # the card's shopping list follows the type
    connection.send_result(msg["id"], _versioned(_battery_types_reply(scanner)))


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/battery_class_set",
        vol.Required("entity_id"): str,
        vol.Required("volt_class"): str,
    }
)
@callback
@with_scanner
def websocket_battery_class_set(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
    scanner: InventoryScanner,
) -> None:
    """Set the class of a battery in volts (empty = back to the guess). Only Housekeeper's list changes."""
    try:
        scanner.batteries.set_volt_class(msg["entity_id"], msg["volt_class"])
    except BatteryError as err:
        connection.send_error(msg["id"], "invalid_format", f"Not accepted: {err}")
        return
    scanner.announce_changes()  # the card follows the new limit
    connection.send_result(msg["id"], _versioned({"volt_classes": scanner.batteries.volt_classes}))


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/battery_custom_type",
        vol.Required("action"): vol.In(["add", "rename", "delete"]),
        vol.Required("name"): str,
        vol.Optional("new_name", default=""): str,
    }
)
@callback
@with_scanner
def websocket_battery_custom_type(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
    scanner: InventoryScanner,
) -> None:
    """Add, rename or delete an own battery type; built-in and used types stay."""
    try:
        scanner.batteries.edit_custom(msg["action"], msg["name"], msg["new_name"])
    except BatteryError as err:
        connection.send_error(msg["id"], "invalid_format", f"Not accepted: {err}")
        return
    scanner.announce_changes()  # a renamed type changes the types of the batteries that use it
    connection.send_result(msg["id"], _versioned(_battery_types_reply(scanner)))


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/battery_kind_set",
        vol.Required("items"): vol.All(
            [{vol.Required("entity_id"): str, vol.Required("kind"): str}], vol.Length(max=200)
        ),
    }
)
@callback
@with_scanner
def websocket_battery_kind_set(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
    scanner: InventoryScanner,
) -> None:
    """Say which battery sensors are no replaceable battery (empty kind = take it back)."""
    try:
        scanner.set_battery_kinds([(i["entity_id"], i["kind"]) for i in msg["items"]])
    except BatteryError as err:
        connection.send_error(msg["id"], "invalid_format", f"Not accepted: {err}")
        return
    connection.send_result(msg["id"], _versioned({"kinds": scanner.batteries.kinds}))


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/battery_replaced",
        vol.Required("entity_id"): str,
        vol.Required("day"): str,
        vol.Required("action"): vol.In(["enter", "dismiss"]),
        vol.Optional("name", default=""): vol.All(str, vol.Length(max=80)),
        vol.Optional("title", default=""): vol.All(str, vol.Length(max=80)),
        vol.Optional("note", default=""): vol.All(str, vol.Length(max=200)),
    }
)
@callback
@with_scanner
def websocket_battery_replaced(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
    scanner: InventoryScanner,
) -> None:
    """Settle a detected battery replacement: enter it in the history, or say it was none."""
    now = datetime.now(UTC)
    updated = 0
    try:
        scanner.batteries.handle(msg["entity_id"], msg["day"], now.date())
        if msg["action"] == "enter":
            name = msg["name"] or msg["entity_id"]
            scanner.notes.upsert(
                None,
                msg["title"] or f"Battery replaced: {name}"[:80],
                f"{msg['day']}T12:00:00+00:00",
                f"entity:{msg['entity_id']}",
                msg["note"],
                now,
            )
            scanner.activity.record(
                "note",
                "save",
                now,
                key=f"entity:{msg['entity_id']}",
                name=f"Battery replaced: {name}"[:80],
                by=connection.user.id if connection.user else None,
            )
            updated = scanner.reminders.done_matching(
                [name, msg["entity_id"].split(".", 1)[1].replace("_", " ")],
                msg["day"],
                now.date(),
            )
    except (BatteryError, NoteError) as err:
        connection.send_error(msg["id"], "invalid_format", f"Not accepted: {err}")
        return
    scanner.patch_snapshot(notes=scanner.notes.view(), reminders=scanner.reminders.view(now.date()))
    connection.send_result(
        msg["id"],
        _versioned(
            {
                "reminders_updated": updated,
                "handled": scanner.batteries.handled,
                "notes": scanner.notes.view(),
                "reminders": scanner.reminders.view(now.date()),
            }
        ),
    )


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/note_set",
        vol.Required("action"): vol.In(["save", "delete"]),
        vol.Optional("note_id"): str,
        vol.Optional("title"): str,
        vol.Optional("at"): str,
        vol.Optional("target", default=""): str,
        vol.Optional("note", default=""): str,
        vol.Optional("source"): vol.In(["me", "housekeeper"]),
        vol.Optional("ref", default=""): str,
    }
)
@callback
@with_scanner
def websocket_note_set(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
    scanner: InventoryScanner,
) -> None:
    """Save or delete an entry of the logbook. Only Housekeeper's own list changes."""
    if panel_session_only(hass, connection, msg):
        return
    try:
        user = connection.user.id if connection.user else None
        if msg["action"] == "save":
            scanner.notes.upsert(
                msg.get("note_id"),
                msg.get("title", ""),
                msg.get("at", ""),
                msg["target"],
                msg["note"],
                datetime.now(UTC),
                msg.get("source"),
                msg["ref"],
            )
            scanner.activity.record(
                "note",
                "save",
                datetime.now(UTC),
                key=msg["target"] or None,
                name=msg.get("title"),
                by=user,
            )
        else:
            scanner.notes.delete(msg.get("note_id", ""))
            scanner.activity.record("note", "delete", datetime.now(UTC), by=user)
    except NoteError as err:
        connection.send_error(msg["id"], "invalid_format", f"Not accepted: {err}")
        return
    view = scanner.notes.view()
    scanner.patch_snapshot(notes=view)
    connection.send_result(msg["id"], _versioned({"notes": view}))


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/reminder_set",
        vol.Required("action"): vol.In(["save", "done", "delete", "history_delete"]),
        vol.Optional("reminder_id"): str,
        vol.Optional("name"): str,
        vol.Optional("interval_days"): int,
        vol.Optional("due"): str,
        vol.Optional("day"): str,
        vol.Optional("note", default=""): str,
    }
)
@callback
@with_scanner
def websocket_reminder_set(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
    scanner: InventoryScanner,
) -> None:
    """Save, finish or delete a maintenance reminder. Only Housekeeper's own list changes."""
    today = datetime.now(UTC).date()
    try:
        if msg["action"] == "save":
            scanner.reminders.upsert(
                msg.get("reminder_id"),
                msg.get("name", ""),
                msg.get("interval_days", 0),
                msg.get("due", ""),
                msg["note"],
            )
        elif msg["action"] == "done":
            scanner.reminders.done(msg.get("reminder_id", ""), today)
        elif msg["action"] == "history_delete":
            scanner.reminders.delete_history(msg.get("reminder_id", ""), msg.get("day", ""))
        else:
            scanner.reminders.delete(msg.get("reminder_id", ""))
    except ReminderError as err:
        connection.send_error(msg["id"], "invalid_format", f"Not accepted: {err}")
        return
    view = scanner.reminders.view(today)
    scanner.patch_snapshot(reminders=view)
    connection.send_result(msg["id"], _versioned({"reminders": view}))


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/protection_set",
        vol.Required("mode"): vol.In(PROTECTION_MODES),
    }
)
@callback
@with_scanner
def websocket_protection_set(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
    scanner: InventoryScanner,
) -> None:
    """Set the protection mode: what plans may change, checked on the server."""
    if panel_session_only(hass, connection, msg):
        return
    scanner.protection.set_mode(msg["mode"])
    scanner.patch_meta(protection=scanner.protection.mode, protection_migrated=None)
    connection.send_result(msg["id"], {"mode": scanner.protection.mode})


@websocket_api.require_admin
@websocket_api.websocket_command(
    {vol.Required("type"): f"{DOMAIN}/lifecycle", vol.Required("device_id"): str}
)
@websocket_api.async_response
@with_scanner
async def websocket_lifecycle(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
    scanner: InventoryScanner,
) -> None:
    """The life of one device: its steps and its state."""
    plans = scanner.journal.plans
    snapshot = await scanner.async_get_snapshot()
    device = next(
        (
            i
            for i in snapshot["objects"]
            if i["object_type"] == "device" and i["object_id"] == msg["device_id"]
        ),
        None,
    )
    if device is None:
        connection.send_error(msg["id"], "not_found", "Unknown device")
        return
    result = timeline(device, snapshot, plans, scanner.replies)
    connection.send_result(msg["id"], _versioned(result))


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/mark_set",
        vol.Optional("source"): vol.In(("cleanup", "list")),
        vol.Required("object_type"): vol.In(MARK_TYPES),
        vol.Required("object_id"): str,
        vol.Required("kind"): vol.In(MARK_KINDS),
        vol.Optional("reason", default=""): vol.All(str, vol.Length(max=IGNORE_REASON_LIMIT)),
        vol.Optional("days"): vol.All(int, vol.Range(min=1, max=3650)),
        vol.Optional("target"): vol.All(str, vol.Length(max=255)),
        vol.Optional("window"): vol.Any(
            None,
            vol.Schema({vol.Required("mode"): "sun"}),
            vol.Schema(
                {
                    vol.Required("mode"): "time",
                    vol.Required("from"): vol.Match(r"^([01]\d|2[0-3]):[0-5]\d$"),
                    vol.Required("to"): vol.Match(r"^([01]\d|2[0-3]):[0-5]\d$"),
                }
            ),
        ),
        vol.Optional("grace_minutes", default=GRACE_DEFAULT): vol.All(
            int, vol.Range(min=0, max=GRACE_MAX)
        ),
        vol.Optional("auto_clear", default=False): bool,
        vol.Optional("restart_wait", default=False): bool,
        vol.Optional("unseen_days"): vol.All(int, vol.Range(min=0, max=NOT_SEEN_MAX)),
    }
)
@callback
@with_scanner
def websocket_mark_set(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
    scanner: InventoryScanner,
) -> None:
    """Tell Housekeeper what to expect of an entity or device. Only its own list changes."""
    if panel_session_only(hass, connection, msg):
        return
    error = scanner.set_mark(
        msg["object_type"],
        msg["object_id"],
        msg["kind"],
        reason=msg["reason"],
        days=msg.get("days"),
        target=msg.get("target"),
        by=connection.user.id if connection.user else None,
        window=msg.get("window"),
        grace=msg["grace_minutes"],
        source=msg.get("source"),
        auto_clear=msg["auto_clear"],
        restart=msg["restart_wait"],
        unseen_days=msg.get("unseen_days"),
    )
    if error:
        connection.send_error(msg["id"], error, f"Mark not set: {error}")
        return
    connection.send_result(msg["id"], {"marked": True})


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/set_stale_limit",
        vol.Exclusive("entity_id", "target"): str,
        vol.Exclusive("entity_ids", "target"): vol.All([str], vol.Length(min=1, max=200)),
        vol.Required("hours"): vol.Any(None, vol.All(int, vol.Range(min=0, max=8760))),
    }
)
@websocket_api.async_response
@with_scanner
async def websocket_set_stale_limit(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
    scanner: InventoryScanner,
) -> None:
    """Set after how many hours without a new report one sensor counts as silent (0 = never)."""
    ids = msg.get("entity_ids") or ([msg["entity_id"]] if "entity_id" in msg else [])
    error = await scanner.set_stale_limits(ids, msg["hours"])
    if error:
        connection.send_error(msg["id"], error, f"Limit not set: {error}")
        return
    connection.send_result(msg["id"], {"set": True})


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/goals"})
@websocket_api.async_response
@with_scanner
async def websocket_goals(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
    scanner: InventoryScanner,
) -> None:
    """Each maintenance goal with its limit, the current value and whether it is met. Read-only."""
    try:
        snapshot = await scanner.async_get_snapshot()
        try:  # a missing source makes its goals unknown, it never fails the answer
            async with asyncio.timeout(BACKUP_HEALTH_TIMEOUT):
                backup = await backup_health(
                    hass, scanner.attest, scanner.journal.plans, scanner.events
                )
        except Exception:  # noqa: BLE001
            backup = None
        result = await goal_stand(hass, scanner, snapshot, backup, datetime.now(UTC))
    except Exception as err:
        connection.send_error(msg["id"], "goals_failed", f"{type(err).__name__}: {err}")
        return
    connection.send_result(msg["id"], _versioned(result))


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/goal_set",
        vol.Required("goal"): vol.In(GOAL_IDS),
        vol.Optional("enabled"): bool,
        vol.Optional("limit"): vol.All(int, vol.Range(min=0, max=1_000_000)),
    }
)
@callback
@with_scanner
def websocket_goal_set(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
    scanner: InventoryScanner,
) -> None:
    """Switch a goal on or off or change its limit; a goal from a rule is made by its first limit.

    Only Housekeeper's own list changes.
    """
    if not scanner.goals.set(msg["goal"], enabled=msg.get("enabled"), limit=msg.get("limit")):
        connection.send_error(msg["id"], "invalid_limit", "The limit is outside the allowed range")
        return
    connection.send_result(msg["id"], {"saved": True})


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/goal_remove",
        vol.Required("goal"): vol.In(GOAL_IDS[len(GOAL_CATALOG) :]),
    }
)
@callback
@with_scanner
def websocket_goal_remove(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
    scanner: InventoryScanner,
) -> None:
    """Take away a goal made from a rule. Only Housekeeper's own list changes."""
    connection.send_result(msg["id"], {"removed": scanner.goals.remove(msg["goal"])})


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/exceptions"})
@websocket_api.async_response
@with_scanner
async def websocket_exceptions(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
    scanner: InventoryScanner,
) -> None:
    """The exception rules with what each does, and the areas and labels to choose from."""
    snapshot = await scanner.async_get_snapshot()
    now = datetime.now(UTC)
    pick = lambda kind: sorted(  # noqa: E731
        (
            {"id": i["object_id"], "name": i["name"]}
            for i in snapshot.get("objects", [])
            if i["object_type"] == kind
        ),
        key=lambda i: str(i["name"]).casefold(),
    )
    entities = [i for i in snapshot.get("objects", []) if i["object_type"] == "entity"]

    def distinct(field: str) -> list[dict[str, str]]:
        values = {
            (i["object_id"].partition(".")[0] if field == "domain" else i.get(field))
            for i in entities
        }
        return [{"id": v, "name": v} for v in sorted(v for v in values if v)]

    def integrations() -> list[dict[str, str]]:
        """Every integration an entity or a config entry belongs to, with its name where one is known."""
        names: dict[str, str] = {}
        for item in snapshot.get("objects", []):
            if item["object_type"] == "config_entry" and item.get("domain"):
                names.setdefault(item["domain"], item.get("integration_name") or item["name"] or "")
        ids = {i["platform"] for i in entities if i.get("platform")} | set(names)
        return [
            {"id": i, "name": f"{names[i]} ({i})" if names.get(i) and names[i] != i else i}
            for i in sorted(ids, key=str.casefold)
        ]

    store = scanner.exceptions
    connection.send_result(
        msg["id"],
        {
            "rules": [
                {
                    **rule,
                    "effect": preview(hass, rule, snapshot, now, store.vacation(), store.rules),
                }
                for rule in store.rules
            ],
            "vacation": {
                "entity": store.entity,
                "suggestion": store.suggestion(),
                "keyword": store.keyword,
                "grace_hours": store.grace_hours,
                "grace_max": VACATION_GRACE_MAX,
                "active": store.active(),
                "state": store.switch_state(),
                "ended_at": store.ended_at.isoformat() if store.ended_at else None,
            },
            "devices": pick("device"),
            "entities": [
                {"id": i["object_id"], "name": f"{i['name']} ({i['object_id']})"} for i in entities
            ],
            "areas": pick("area"),
            "labels": pick("label"),
            "integrations": integrations(),
            "domains": distinct("domain"),
            "days_max": EXCEPTION_DAYS_MAX,
        },
    )


_RULE_SCHEMA = {
    vol.Optional("id"): str,
    vol.Required("kind"): vol.In(EXCEPTION_KINDS),
    vol.Optional("on"): vol.Any(None, vol.In(EXCEPTION_PATTERN_ON)),
    vol.Optional("targets", default=list): [str],
    vol.Optional("action", default="hide"): vol.In(EXCEPTION_ACTIONS),
    vol.Optional("days"): vol.Any(None, vol.All(int, vol.Range(min=1, max=EXCEPTION_DAYS_MAX))),
    vol.Optional("scope", default="always"): vol.In(EXCEPTION_SCOPES),
    vol.Optional("enabled", default=True): bool,
    vol.Optional("note", default=""): vol.All(str, vol.Length(max=EXCEPTION_NOTE_MAX)),
    vol.Optional("review_days", default=0): vol.In((0, *EXCEPTION_REVIEW_CHOICES)),
    vol.Optional("review_at"): vol.Any(None, str),
    vol.Optional("only"): vol.Any(None, "unknown"),
}


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/exceptions_preview",
        vol.Required("rules"): vol.All([_RULE_SCHEMA], vol.Length(min=1, max=20)),
    }
)
@websocket_api.async_response
@with_scanner
async def websocket_exceptions_preview(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
    scanner: InventoryScanner,
) -> None:
    """What a rule that is not saved yet would do to the findings of the last scan."""
    rules = [clean_rule(raw) for raw in msg["rules"]]
    if any(rule is None for rule in rules):
        connection.send_error(msg["id"], "invalid", "The rule is not valid")
        return
    snapshot = await scanner.async_get_snapshot()
    store = scanner.exceptions
    connection.send_result(
        msg["id"],
        preview(
            hass,
            cast(list[dict[str, Any]], rules),
            snapshot,
            datetime.now(UTC),
            store.vacation(),
            store.rules,
        ),
    )


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/vacation_set",
        vol.Required("entity"): vol.Any(None, "", vol.All(str, vol.Length(max=255))),
        vol.Required("grace_hours"): vol.All(int, vol.Range(min=0, max=VACATION_GRACE_MAX)),
        vol.Optional("keyword", default=""): vol.All(str, vol.Length(max=VACATION_KEYWORD_MAX)),
    }
)
@callback
@with_scanner
def websocket_vacation_set(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
    scanner: InventoryScanner,
) -> None:
    """Choose the entity that switches the vacation mode on, and the grace period after it."""
    error = scanner.set_vacation(msg["entity"] or None, msg["grace_hours"], msg["keyword"])
    if error:
        connection.send_error(msg["id"], error, f"Vacation not saved: {error}")
        return
    connection.send_result(msg["id"], {"saved": True})


@websocket_api.require_admin
@websocket_api.websocket_command(
    {vol.Required("type"): f"{DOMAIN}/exceptions_set", vol.Required("rules"): [_RULE_SCHEMA]}
)
@callback
@with_scanner
def websocket_exceptions_set(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
    scanner: InventoryScanner,
) -> None:
    """Replace the exception rules. Only Housekeeper's own list changes."""
    if panel_session_only(hass, connection, msg):
        return
    error = scanner.set_exceptions(msg["rules"])
    if error:
        connection.send_error(msg["id"], error, f"Rules not saved: {error}")
        return
    connection.send_result(msg["id"], {"saved": True})


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/mark_clear",
        vol.Optional("source"): vol.In(("cleanup", "list")),
        vol.Required("object_type"): vol.In(MARK_TYPES),
        vol.Required("object_id"): str,
    }
)
@callback
@with_scanner
def websocket_mark_clear(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
    scanner: InventoryScanner,
) -> None:
    """Take a mark away again."""
    if panel_session_only(hass, connection, msg):
        return
    scanner.clear_mark(
        msg["object_type"],
        msg["object_id"],
        by=connection.user.id if connection.user else None,
        source=msg.get("source"),
    )
    connection.send_result(msg["id"], {"marked": False})


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/notify_set",
        vol.Required("enabled"): bool,
        vol.Optional("about", default="references"): vol.In(("references", "policies")),
    }
)
@callback
@with_scanner
def websocket_notify_set(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
    scanner: InventoryScanner,
) -> None:
    """Switch the message about new broken references or new violations; nothing old is announced."""
    if msg["about"] == "policies":
        scanner.policy_watch.set_notify(msg["enabled"])
        if scanner.snapshot:
            scanner.snapshot["meta"]["notify_policies"] = scanner.policy_watch.notify
        connection.send_result(msg["id"], {"enabled": scanner.policy_watch.notify})
        return
    findings = (scanner.snapshot or {}).get("findings", [])
    scanner.notify.set_enabled(msg["enabled"], findings)
    if scanner.snapshot:
        scanner.snapshot["meta"]["notify"] = scanner.notify.enabled
    connection.send_result(msg["id"], {"enabled": scanner.notify.enabled})


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/backup_attest",
        vol.Required("kind"): vol.In(ATTEST_KINDS),
        vol.Optional("date"): vol.Match(r"^\d{4}-\d{2}-\d{2}$"),
        vol.Optional("clear", default=False): bool,
    }
)
@websocket_api.async_response
@with_scanner
async def websocket_backup_attest(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
    scanner: InventoryScanner,
) -> None:
    """Record, or clear, a fact only the person can confirm (emergency kit stored, restore tried)."""
    if msg["clear"]:
        scanner.attest.clear(msg["kind"])
    else:
        day = None
        if "date" in msg:
            try:
                day = date.fromisoformat(msg["date"])
            except ValueError:
                connection.send_error(msg["id"], "invalid_date", "The date does not exist")
                return
            if day > datetime.now(UTC).date():
                connection.send_error(msg["id"], "invalid_date", "The date lies in the future")
                return
        scanner.attest.set(msg["kind"], day)
    try:
        async with asyncio.timeout(BACKUP_HEALTH_TIMEOUT):
            result = await backup_health(
                hass, scanner.attest, scanner.journal.plans, scanner.events
            )
    except Exception as err:
        connection.send_error(msg["id"], "backup_health_failed", f"{type(err).__name__}: {err}")
        return
    connection.send_result(msg["id"], _versioned(result))


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/auto_pause"})
@websocket_api.async_response
@with_scanner
async def websocket_auto_pause(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
    scanner: InventoryScanner,
) -> None:
    """The settings, the paused integrations and the candidates of auto-pause. Read-only."""
    connection.send_result(msg["id"], _versioned(await scanner.auto_pause.report()))


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/auto_pause_set",
        vol.Required("action"): vol.In(["settings", "never", "pause", "resume", "try"]),
        vol.Optional("entry_id"): str,
        vol.Optional("on"): bool,
        vol.Optional("confirm", default=False): bool,
        vol.Optional("values"): dict,
    }
)
@websocket_api.async_response
@with_scanner
async def websocket_auto_pause_set(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
    scanner: InventoryScanner,
) -> None:
    """Change the settings, exclude an integration, pause, resume or try one now."""
    pause = scanner.auto_pause
    action, entry_id = msg["action"], msg.get("entry_id", "")
    try:
        if action == "settings":
            pause.set_settings(msg.get("values") or {})
        elif action == "never":
            pause.never(entry_id, msg.get("on", True))
        elif action == "pause":
            await pause.pause(entry_id, reason="manual", confirm=msg["confirm"])
        elif action == "resume":
            await pause.resume(entry_id)
        else:
            pause.try_now(entry_id)
    except AutoPauseError as err:
        connection.send_error(msg["id"], f"auto_pause_{err}", f"Not accepted: {err}")
        return
    connection.send_result(msg["id"], _versioned(await pause.report()))


def async_register(hass: HomeAssistant) -> None:
    """Register the commands of this part."""
    websocket_api.async_register_command(hass, websocket_preflight)
    websocket_api.async_register_command(hass, websocket_auto_pause)
    websocket_api.async_register_command(hass, websocket_auto_pause_set)
    websocket_api.async_register_command(hass, websocket_check_config)
    websocket_api.async_register_command(hass, websocket_backup_health)
    websocket_api.async_register_command(hass, websocket_check_log)
    websocket_api.async_register_command(hass, websocket_check_log_mark)
    websocket_api.async_register_command(hass, websocket_policies)
    websocket_api.async_register_command(hass, websocket_set_policy)
    websocket_api.async_register_command(hass, websocket_set_policy_prefix)
    websocket_api.async_register_command(hass, websocket_policy_preview)
    websocket_api.async_register_command(hass, websocket_set_policies)
    websocket_api.async_register_command(hass, websocket_set_policy_limit)
    websocket_api.async_register_command(hass, websocket_exposure)
    websocket_api.async_register_command(hass, websocket_backup_attest)
    websocket_api.async_register_command(hass, websocket_notify_set)
    websocket_api.async_register_command(hass, websocket_battery_type_set)
    websocket_api.async_register_command(hass, websocket_battery_custom_type)
    websocket_api.async_register_command(hass, websocket_battery_class_set)
    websocket_api.async_register_command(hass, websocket_battery_kind_set)
    websocket_api.async_register_command(hass, websocket_battery_replaced)
    websocket_api.async_register_command(hass, websocket_lifecycle)
    websocket_api.async_register_command(hass, websocket_mark_set)
    websocket_api.async_register_command(hass, websocket_mark_clear)
    websocket_api.async_register_command(hass, websocket_exceptions)
    websocket_api.async_register_command(hass, websocket_exceptions_preview)
    websocket_api.async_register_command(hass, websocket_exceptions_set)
    websocket_api.async_register_command(hass, websocket_vacation_set)
    websocket_api.async_register_command(hass, websocket_set_stale_limit)
    websocket_api.async_register_command(hass, websocket_goals)
    websocket_api.async_register_command(hass, websocket_goal_set)
    websocket_api.async_register_command(hass, websocket_goal_remove)
    websocket_api.async_register_command(hass, websocket_protection_set)
    websocket_api.async_register_command(hass, websocket_battery_trend)
    websocket_api.async_register_command(hass, websocket_reminder_set)
    websocket_api.async_register_command(hass, websocket_note_set)
