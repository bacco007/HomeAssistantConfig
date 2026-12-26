"""WebSocket API used by the Storage Manager panel."""

from __future__ import annotations

from collections.abc import Awaitable, Callable
import logging
from typing import Any, cast

from homeassistant.components.websocket_api import async_register_command
from homeassistant.components.websocket_api.connection import ActiveConnection
from homeassistant.components.websocket_api.decorators import (
    async_response,
    require_admin,
    websocket_command,
)
from homeassistant.components.websocket_api.messages import (
    BASE_COMMAND_MESSAGE_SCHEMA,
    event_message,
)
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.dispatcher import async_dispatcher_connect
import probatio as vol
from sqlalchemy.exc import (
    DBAPIError,
    DisconnectionError,
    InterfaceError,
    OperationalError,
    SQLAlchemyError,
)
from sqlalchemy.exc import TimeoutError as PoolTimeoutError

from . import advisor, database, files, include_assistant
from .const import ALL_TIERS, DOMAIN, RULE_TIERS, SIGNAL_UPDATED
from .coordinator import StorageCoordinator
from .errors import KNOWN
from .health import ATTESTATIONS
from .repack import REPACK_METHODS
from .store import REQUEST_ID
from .targets import ALL_CLEAN_TARGETS

_LOGGER = logging.getLogger(__name__)

ENTITY_ID = vol.All(str, vol.Match(r"^[a-z0-9_]+\.[a-z0-9_]+$"))

type Msg = dict[str, Any]
type Command = Callable[[HomeAssistant, StorageCoordinator, Msg], Awaitable[Any]]


# what a database says when it is away, not when a query is wrong
_AWAY_CODES = {2002, 2003, 2006, 2013}  # MySQL/MariaDB: cannot connect, gone, lost
_AWAY_TEXT = (
    "unable to open",
    "database is locked",
    "disk i/o",
    "can't connect",
    "could not connect",
    "connection refused",
    "server has gone away",
    "lost connection",
    "connection already closed",
    "server closed the connection",
    "terminating connection",
    "timeout",
)


def _unreachable(err: Exception) -> bool:
    """Whether a database error means the database is away, not a bad query."""
    if isinstance(err, DisconnectionError | InterfaceError | PoolTimeoutError):
        return True
    if isinstance(err, DBAPIError) and err.connection_invalidated:
        return True  # the driver found the connection dropped
    if isinstance(err, OperationalError):
        # SQLite and MySQL also report "no such column" as operational: only
        # what names a lost or missing connection counts
        orig = err.orig
        args = getattr(orig, "args", ()) or ()
        if args and isinstance(args[0], int) and args[0] in _AWAY_CODES:
            return True
        if str(getattr(orig, "pgcode", "") or "").startswith("08"):
            return True  # PostgreSQL: connection exception
        text = str(orig).lower()
        return any(part in text for part in _AWAY_TEXT)
    return False


def _coordinator(hass: HomeAssistant) -> StorageCoordinator:
    entries = hass.config_entries.async_loaded_entries(DOMAIN)
    if not entries:
        # starting, or a reload between its unload and its setup: the panel
        # retries reads and says it in its own language for actions
        raise HomeAssistantError("not_loaded")
    return cast(StorageCoordinator, entries[0].runtime_data)


def _short(err: HomeAssistantError) -> str:
    """The panel's key for errors it says in its own language, else the message."""
    if err.translation_key == "not_loaded":
        return "not_loaded"  # a reload is closing this instance
    if KNOWN.get(str(err)) == "busy":
        return "busy"
    return str(err)


def _wrap(
    func: Command,
) -> Callable[[HomeAssistant, ActiveConnection, Msg], Awaitable[None]]:
    """Translate errors into websocket errors."""

    async def handler(hass: HomeAssistant, connection: ActiveConnection, msg: Msg) -> None:
        # history entries written while this command runs carry the panel's id
        token = REQUEST_ID.set(msg.get("request_id"))
        try:
            result = await func(hass, _coordinator(hass), msg)
        except HomeAssistantError as err:
            connection.send_error(msg["id"], "storage_manager_error", _short(err))
            return
        except RuntimeError as err:
            # the recorder before its first connection (a database server
            # not up yet): the same short answer, nothing logged as an error
            if "connection has not been established" not in str(err):
                raise
            connection.send_error(msg["id"], "storage_manager_error", "database_unavailable")
            return
        except SQLAlchemyError as err:
            # the database is not reachable now (the recorder starting, a
            # database server restarting): a short answer, not an error log.
            # Other database errors (a bad query) are a bug: logged as such
            if not _unreachable(err):
                raise
            _LOGGER.debug("Database not available for %s", msg["type"], exc_info=True)
            connection.send_error(msg["id"], "storage_manager_error", "database_unavailable")
            return
        finally:
            REQUEST_ID.reset(token)
        connection.send_result(msg["id"], result)

    return handler


def _register(hass: HomeAssistant, schema: dict[Any, Any], func: Command) -> None:
    handler = require_admin(async_response(_wrap(func)))
    command = schema["type"]
    extra = {k: v for k, v in schema.items() if k != "type"}
    async_register_command(
        hass,
        command,
        handler,
        BASE_COMMAND_MESSAGE_SCHEMA.extend(
            {
                vol.Required("type"): command,
                # the panel's own id for the command (see store.REQUEST_ID)
                vol.Optional("request_id"): vol.All(str, vol.Length(min=1, max=64)),
                **extra,
            }
        ),
    )


async def _overview(hass: HomeAssistant, c: StorageCoordinator, msg: Msg) -> Msg:
    data = dict(c.data)
    # live state that changes between coordinator refreshes
    data["database"] = {
        **data["database"],
        "analysis_running": c.analysis_running,
        "analysis_progress": c.analysis_progress,
    }
    data["busy"] = c.busy
    undo_available = await c.async_undo_available()
    return {
        "data": data,
        "recommendations": c.recommendations(),
        "history": c.store.recent(20, undo_available),
        "undo_available": undo_available,
        "options": c.options,
        "gui_recorder": bool(hass.config_entries.async_entries("gui_recorder")),
        "gui_recorder_imported": "gui_recorder" in c.store.data.migrated_from,
        # switching over from other integrations (a notice or an import, once)
        "db_storage_manager": c.db_storage_import.installed(),
        "db_storage_imported": "db_storage_manager" in c.store.data.migrated_from,
        "rs_db_hygiene": bool(hass.config_entries.async_entries("rs_db_hygiene")),
        "rs_db_hygiene_seen": "rs_db_hygiene" in c.store.data.migrated_from,
    }


async def _history(hass: HomeAssistant, c: StorageCoordinator, msg: Msg) -> Msg:
    undo_available = await c.async_undo_available()
    return {"history": c.store.recent(None, undo_available), "undo_available": undo_available}


async def _lean_template_setup(hass: HomeAssistant, c: StorageCoordinator, msg: Msg) -> Msg:
    return await c.async_lean_template_setup(
        msg["entity_id"], msg.get("attributes") or [], msg.get("language")
    )


async def _lean_template_remove(hass: HomeAssistant, c: StorageCoordinator, msg: Msg) -> Msg:
    return await c.async_lean_template_remove(msg["entity_id"])


async def _include_plan(hass: HomeAssistant, c: StorageCoordinator, msg: Msg) -> Msg:
    return await include_assistant.async_plan(hass, c, keep_statistics=msg["keep_statistics"])


async def _entities(hass: HomeAssistant, c: StorageCoordinator, msg: Msg) -> Msg:
    return await c.async_entity_rows()


async def _entity_detail(hass: HomeAssistant, c: StorageCoordinator, msg: Msg) -> Msg:
    return await c.async_entity_detail(msg["entity_id"])


async def _settings(hass: HomeAssistant, c: StorageCoordinator, msg: Msg) -> Msg:
    return await c.async_apply_settings(filters=msg.get("filters"), settings=msg.get("settings"))


async def _remove_exclusion_orphans(hass: HomeAssistant, c: StorageCoordinator, msg: Msg) -> Msg:
    return await c.async_remove_exclusion_orphans()


async def _dismiss(hass: HomeAssistant, c: StorageCoordinator, msg: Msg) -> Msg:
    if not msg.get("undo"):
        await c.async_advice()
    c.dismiss(msg.get("entity_ids") or [], undo=msg.get("undo", False))
    return {"dismissed": len(c.store.data.dismissed)}


async def _kind_rules(hass: HomeAssistant, c: StorageCoordinator, msg: Msg) -> Msg:
    rules = c.set_kind_rules(msg.get("rules") or {})
    auto = c.set_kind_auto(msg.get("auto") or {})
    await c.async_refresh()
    return {"kind_rules": rules, "kind_auto": auto}


async def _event_retention(hass: HomeAssistant, c: StorageCoordinator, msg: Msg) -> Msg:
    return await c.async_set_event_retention(
        msg["event_type"], msg.get("days"), dry_run=msg["dry_run"]
    )


async def _write_heatmap(hass: HomeAssistant, c: StorageCoordinator, msg: Msg) -> Msg:
    return await c.async_write_heatmap()


async def _statistic_successors(hass: HomeAssistant, c: StorageCoordinator, msg: Msg) -> Msg:
    return await c.async_statistic_successors(msg["statistic_id"])


async def _move_statistic(hass: HomeAssistant, c: StorageCoordinator, msg: Msg) -> Msg:
    return await c.async_move_statistic(
        msg["statistic_id"], msg["target"], dry_run=msg["dry_run"], expect=msg.get("expect")
    )


async def _group_rule(hass: HomeAssistant, c: StorageCoordinator, msg: Msg) -> Msg:
    return await c.async_group_rule(
        msg["key"], msg.get("tier"), dry_run=msg["dry_run"], expect=msg.get("expect")
    )


async def _whatif(hass: HomeAssistant, c: StorageCoordinator, msg: Msg) -> Msg:
    return {"results": c.retention_whatif(msg["days"])}


async def _ack_writers(hass: HomeAssistant, c: StorageCoordinator, msg: Msg) -> Msg:
    count = c.acknowledge_writers()
    await c.async_refresh()
    return {"acknowledged": count}


async def _apply(hass: HomeAssistant, c: StorageCoordinator, msg: Msg) -> Msg:
    return await c.async_apply_recorder_changes(
        retention=msg.get("retention") or {},
        excluded=msg.get("excluded") or {},
        purge_now=msg.get("purge_now", True),
        skip_backup=msg.get("skip_backup", False),
        expect=msg.get("expect"),
    )


async def _apply_preview(hass: HomeAssistant, c: StorageCoordinator, msg: Msg) -> Msg:
    return await c.async_apply_preview(
        retention=msg.get("retention") or {}, excluded=msg.get("excluded") or {}
    )


async def _analyze(hass: HomeAssistant, c: StorageCoordinator, msg: Msg) -> Msg:
    try:
        result = await c.async_run_analysis(force_sizes=msg.get("force_sizes", False))
    except database.AnalysisCancelled:
        return {"cancelled": True}
    return {
        "generated_at": result["generated_at"],
        "duration_s": result["duration_s"],
        "cancelled": False,
    }


async def _stop_analysis(hass: HomeAssistant, c: StorageCoordinator, msg: Msg) -> Msg:
    return {"stopping": c.stop_analysis()}


async def _preview(hass: HomeAssistant, c: StorageCoordinator, msg: Msg) -> Msg:
    return await c.async_preview(
        msg["targets"],
        statistic_ids=msg.get("statistic_ids"),
        event_types=msg.get("event_types"),
        entity_ids=msg.get("entity_ids"),
    )


async def _raw_rows(hass: HomeAssistant, c: StorageCoordinator, msg: Msg) -> Msg:
    return await c.async_raw_rows(msg["entity_id"], msg["kind"], msg.get("before"), msg["limit"])


async def _writers(hass: HomeAssistant, c: StorageCoordinator, msg: Msg) -> Msg:
    return await c.async_writers(msg["start"], msg["end"])


async def _folder_roots(hass: HomeAssistant, c: StorageCoordinator, msg: Msg) -> Msg:
    return await c.async_folder_roots()


async def _folder_scan(hass: HomeAssistant, c: StorageCoordinator, msg: Msg) -> Msg:
    return await c.async_folder_scan(msg["root"])


async def _folder_browse(hass: HomeAssistant, c: StorageCoordinator, msg: Msg) -> Msg:
    return await c.async_folder_browse(msg["root"], msg["path"])


async def _folder_scan_cancel(hass: HomeAssistant, c: StorageCoordinator, msg: Msg) -> Msg:
    return c.cancel_folder_scan()


async def _statistics_retention(hass: HomeAssistant, c: StorageCoordinator, msg: Msg) -> Msg:
    if "stats_months" in msg or "energy_months" in msg:
        data = c.store.data
        return c.set_statistics_retention(
            msg.get("stats_months", data.stats_keep_months),
            msg.get("energy_months", data.energy_stats_keep_months),
        )
    return c.statistics_retention()


async def _statistics_age_plan(hass: HomeAssistant, c: StorageCoordinator, msg: Msg) -> Msg:
    plan = await c.async_statistics_age_plan(msg.get("stats_months"), msg.get("energy_months"))
    return {k: v for k, v in plan.items() if k != "items"}


async def _undo_preview(hass: HomeAssistant, c: StorageCoordinator, msg: Msg) -> Msg:
    return await c.async_undo_preview(msg["undo_id"])


async def _undo(hass: HomeAssistant, c: StorageCoordinator, msg: Msg) -> Msg:
    return await c.async_undo(msg["undo_id"])


async def _dead_entities(hass: HomeAssistant, c: StorageCoordinator, msg: Msg) -> Msg:
    return await c.async_dead_entities()


async def _disable_dead(hass: HomeAssistant, c: StorageCoordinator, msg: Msg) -> Msg:
    return await c.async_disable_dead(msg["entity_ids"])


async def _enable_dead(hass: HomeAssistant, c: StorageCoordinator, msg: Msg) -> Msg:
    return await c.async_enable_dead(msg["entity_ids"])


async def _switched_off(hass: HomeAssistant, c: StorageCoordinator, msg: Msg) -> Msg:
    return await c.async_switched_off()


async def _watch_enable(hass: HomeAssistant, c: StorageCoordinator, msg: Msg) -> Msg:
    return await c.async_watch_enable(msg["watch_id"])


async def _watch_dismiss(hass: HomeAssistant, c: StorageCoordinator, msg: Msg) -> Msg:
    return {"dismissed": await c.async_watch_dismiss(msg["watch_id"])}


async def _attribute_template(hass: HomeAssistant, c: StorageCoordinator, msg: Msg) -> Msg:
    return await c.async_attribute_template(
        msg["entity_id"], msg.get("attributes") or [], msg.get("language")
    )


async def _unused_statistics(hass: HomeAssistant, c: StorageCoordinator, msg: Msg) -> Msg:
    return await c.async_unused_statistics()


async def _statistics_on(hass: HomeAssistant, c: StorageCoordinator, msg: Msg) -> Msg:
    return await c.async_statistics_on(msg["entity_ids"])


async def _clean(hass: HomeAssistant, c: StorageCoordinator, msg: Msg) -> Msg:
    return await c.async_clean(
        msg["targets"],
        hog_keys=msg.get("hog_keys"),
        statistic_ids=msg.get("statistic_ids"),
        entity_ids=msg.get("entity_ids"),
        skip_backup=msg.get("skip_backup", False),
        repack_method=msg.get("repack_method"),
        convert=msg.get("convert", True),
        event_types=msg.get("event_types"),
        plan_id=msg.get("plan_id"),
        seen_at=msg.get("seen_at"),
        emergency=msg.get("emergency", False),
    )


async def _health(hass: HomeAssistant, c: StorageCoordinator, msg: Msg) -> Msg:
    return await c.async_health(force=msg.get("force", False))


async def _attest(hass: HomeAssistant, c: StorageCoordinator, msg: Msg) -> Msg:
    c.attest(msg["key"], msg["done"])
    return await c.async_health()


async def _emergency_plan(hass: HomeAssistant, c: StorageCoordinator, msg: Msg) -> Msg:
    return await c.async_emergency_plan()


async def _check_integrity(hass: HomeAssistant, c: StorageCoordinator, msg: Msg) -> Msg:
    return await c.async_check_integrity()


async def _backups(hass: HomeAssistant, c: StorageCoordinator, msg: Msg) -> Msg:
    c.invalidate("backups")
    await c.async_refresh()
    return {"plan": c.backup_plan(), "summary": c.data["backups"]}


async def _orphans(hass: HomeAssistant, c: StorageCoordinator, msg: Msg) -> Msg:
    return c.orphans()


async def _refresh(hass: HomeAssistant, c: StorageCoordinator, msg: Msg) -> Msg:
    c.invalidate()
    await c.async_refresh()
    return {"ok": True}


async def _gui_recorder_preview(hass: HomeAssistant, c: StorageCoordinator, msg: Msg) -> Msg:
    return await c.async_gui_recorder_preview()


async def _import_gui_recorder(hass: HomeAssistant, c: StorageCoordinator, msg: Msg) -> Msg:
    return await c.async_import_gui_recorder(msg["entity_ids"])


async def _db_storage_preview(hass: HomeAssistant, c: StorageCoordinator, msg: Msg) -> Msg:
    return await c.async_db_storage_preview()


async def _import_db_storage(hass: HomeAssistant, c: StorageCoordinator, msg: Msg) -> Msg:
    return await c.async_import_db_storage(msg["entity_ids"], msg["statistics"])


async def _migration_seen(hass: HomeAssistant, c: StorageCoordinator, msg: Msg) -> Msg:
    c.mark_migration_seen(msg["source"])
    return {"ok": True}


@require_admin
@websocket_command({vol.Required("type"): f"{DOMAIN}/subscribe"})
@callback
def _subscribe(hass: HomeAssistant, connection: ActiveConnection, msg: Msg) -> None:
    """Push a message whenever data or busy state changes."""

    @callback
    def _forward() -> None:
        connection.send_message(event_message(msg["id"], {"updated": True}))

    # Only the signal: the coordinator sends it with every update. A panel
    # that subscribes while Home Assistant starts, before the entry is
    # loaded, then still hears of the updates that follow.
    connection.subscriptions[msg["id"]] = async_dispatcher_connect(hass, SIGNAL_UPDATED, _forward)
    connection.send_result(msg["id"])


@callback
def async_setup(hass: HomeAssistant) -> None:
    """Register commands."""
    _register(hass, {"type": f"{DOMAIN}/overview"}, _overview)
    _register(hass, {"type": f"{DOMAIN}/history"}, _history)
    _register(hass, {"type": f"{DOMAIN}/entities"}, _entities)
    _register(
        hass,
        {
            "type": f"{DOMAIN}/apply",
            vol.Optional("retention"): {ENTITY_ID: vol.In(ALL_TIERS)},
            vol.Optional("excluded"): {ENTITY_ID: bool},
            vol.Optional("purge_now", default=True): bool,
            vol.Optional("skip_backup", default=False): bool,
            # the entities the confirmed preview named: no other is purged at once
            vol.Optional("expect"): [ENTITY_ID],
        },
        _apply,
    )
    _register(
        hass,
        {
            "type": f"{DOMAIN}/apply_preview",
            vol.Optional("retention"): {ENTITY_ID: vol.In(ALL_TIERS)},
            vol.Optional("excluded"): {ENTITY_ID: bool},
        },
        _apply_preview,
    )
    _register(
        hass,
        {"type": f"{DOMAIN}/analyze", vol.Optional("force_sizes", default=False): bool},
        _analyze,
    )
    _register(hass, {"type": f"{DOMAIN}/stop_analysis"}, _stop_analysis)
    _register(
        hass,
        {"type": f"{DOMAIN}/entity_detail", vol.Required("entity_id"): ENTITY_ID},
        _entity_detail,
    )
    _register(
        hass,
        {
            "type": f"{DOMAIN}/settings",
            vol.Optional("filters"): {
                vol.In(["domains", "entity_globs", "event_types"]): [
                    vol.All(str, vol.Length(min=1, max=255))
                ]
            },
            vol.Optional("settings"): {str: vol.Any(None, bool, int, float)},
        },
        _settings,
    )
    _register(hass, {"type": f"{DOMAIN}/remove_exclusion_orphans"}, _remove_exclusion_orphans)
    _register(
        hass,
        {
            "type": f"{DOMAIN}/dismiss",
            vol.Optional("entity_ids"): [ENTITY_ID],
            vol.Optional("undo", default=False): bool,
        },
        _dismiss,
    )
    _register(
        hass,
        {
            "type": f"{DOMAIN}/retention_whatif",
            vol.Required("days"): vol.All(
                [vol.All(vol.Coerce(int), vol.Range(min=1, max=3650))], vol.Length(min=1, max=20)
            ),
        },
        _whatif,
    )
    _register(hass, {"type": f"{DOMAIN}/ack_writers"}, _ack_writers)
    _register(
        hass,
        {
            "type": f"{DOMAIN}/event_retention",
            vol.Required("event_type"): vol.All(str, vol.Length(min=1, max=64)),
            vol.Optional("days"): vol.Any(None, vol.In([1, 3, 7])),
            vol.Optional("dry_run", default=False): bool,
        },
        _event_retention,
    )
    _register(hass, {"type": f"{DOMAIN}/write_heatmap"}, _write_heatmap)
    _register(
        hass,
        {"type": f"{DOMAIN}/statistic_successors", vol.Required("statistic_id"): ENTITY_ID},
        _statistic_successors,
    )
    _register(
        hass,
        {
            "type": f"{DOMAIN}/move_statistic",
            vol.Required("statistic_id"): ENTITY_ID,
            vol.Required("target"): ENTITY_ID,
            vol.Optional("dry_run", default=False): bool,
            # what the panel showed: refused when the move would now do something else
            vol.Optional("expect"): {
                vol.Required("mode"): vol.In(["rename", "merge"]),
                vol.Required("adjustment"): vol.Coerce(float),
            },
        },
        _move_statistic,
    )
    _register(
        hass,
        {
            "type": f"{DOMAIN}/group_rule",
            vol.Required("key"): vol.All(
                str, vol.Match(r"^(device|integration):[A-Za-z0-9_.-]{1,128}$")
            ),
            vol.Optional("tier"): vol.Any(None, vol.In(list(RULE_TIERS))),
            vol.Optional("dry_run", default=False): bool,
            vol.Optional("expect"): [str],
        },
        _group_rule,
    )
    _register(
        hass,
        {
            "type": f"{DOMAIN}/kind_rules",
            vol.Optional("rules"): {
                vol.In(advisor.KINDS): vol.Any(None, vol.In(advisor.POLICY_VALUES))
            },
            vol.Optional("auto"): {vol.In(advisor.KINDS): bool},
        },
        _kind_rules,
    )
    _register(
        hass,
        {
            "type": f"{DOMAIN}/preview",
            vol.Required("targets"): [vol.In(ALL_CLEAN_TARGETS)],
            vol.Optional("statistic_ids"): [str],
            vol.Optional("event_types"): [str],
            vol.Optional("entity_ids"): [ENTITY_ID],
        },
        _preview,
    )
    _register(hass, {"type": f"{DOMAIN}/dead_entities"}, _dead_entities)
    _register(hass, {"type": f"{DOMAIN}/switched_off"}, _switched_off)
    watch_id = vol.All(str, vol.Length(min=1, max=128))
    _register(
        hass, {"type": f"{DOMAIN}/watch_enable", vol.Required("watch_id"): watch_id}, _watch_enable
    )
    _register(
        hass,
        {"type": f"{DOMAIN}/watch_dismiss", vol.Required("watch_id"): watch_id},
        _watch_dismiss,
    )
    _register(
        hass,
        {
            "type": f"{DOMAIN}/raw_rows",
            # statistic ids of imports (source:id) are allowed besides entity ids
            vol.Required("entity_id"): vol.All(str, vol.Length(min=3, max=255)),
            vol.Required("kind"): vol.In(("states", "statistics", "statistics_short_term")),
            vol.Optional("before"): vol.Coerce(float),
            vol.Optional("limit", default=50): vol.All(int, vol.Range(min=1, max=200)),
        },
        _raw_rows,
    )
    _register(
        hass,
        {
            "type": f"{DOMAIN}/writers",
            vol.Required("start"): vol.Coerce(float),
            vol.Required("end"): vol.Coerce(float),
        },
        _writers,
    )
    _register(hass, {"type": f"{DOMAIN}/folder_roots"}, _folder_roots)
    _register(hass, {"type": f"{DOMAIN}/folder_scan_cancel"}, _folder_scan_cancel)
    folder = vol.All(str, vol.Length(min=1, max=4096))
    _register(hass, {"type": f"{DOMAIN}/folder_scan", vol.Required("root"): folder}, _folder_scan)
    _register(
        hass,
        {
            "type": f"{DOMAIN}/folder_browse",
            vol.Required("root"): folder,
            vol.Required("path"): folder,
        },
        _folder_browse,
    )
    months = vol.Any(None, vol.All(int, vol.Range(min=1, max=120)))
    _register(
        hass,
        {
            "type": f"{DOMAIN}/statistics_retention",
            vol.Optional("stats_months"): months,
            vol.Optional("energy_months"): months,
        },
        _statistics_retention,
    )
    _register(
        hass,
        {
            "type": f"{DOMAIN}/statistics_age_plan",
            vol.Optional("stats_months"): months,
            vol.Optional("energy_months"): months,
        },
        _statistics_age_plan,
    )
    undo_id = vol.All(str, vol.Match(r"^[0-9a-f-]{1,40}$"))
    _register(
        hass, {"type": f"{DOMAIN}/undo_preview", vol.Required("undo_id"): undo_id}, _undo_preview
    )
    _register(hass, {"type": f"{DOMAIN}/undo", vol.Required("undo_id"): undo_id}, _undo)
    _register(
        hass,
        {
            "type": f"{DOMAIN}/disable_dead",
            vol.Required("entity_ids"): vol.All([ENTITY_ID], vol.Length(min=1)),
        },
        _disable_dead,
    )
    _register(
        hass,
        {
            "type": f"{DOMAIN}/enable_dead",
            vol.Required("entity_ids"): vol.All([ENTITY_ID], vol.Length(min=1)),
        },
        _enable_dead,
    )
    _register(
        hass,
        {
            "type": f"{DOMAIN}/attribute_template",
            vol.Required("entity_id"): ENTITY_ID,
            vol.Optional("attributes"): vol.All(
                [vol.All(str, vol.Length(min=1, max=255))], vol.Length(max=10)
            ),
            vol.Optional("language"): vol.All(str, vol.Length(max=20)),
        },
        _attribute_template,
    )
    _register(
        hass,
        {"type": f"{DOMAIN}/include_plan", vol.Optional("keep_statistics", default=True): bool},
        _include_plan,
    )
    _register(
        hass,
        {
            "type": f"{DOMAIN}/lean_template_setup",
            vol.Required("entity_id"): ENTITY_ID,
            vol.Optional("attributes"): vol.All(
                [vol.All(str, vol.Length(min=1, max=255))], vol.Length(max=10)
            ),
            vol.Optional("language"): vol.All(str, vol.Length(max=20)),
        },
        _lean_template_setup,
    )
    _register(
        hass,
        {"type": f"{DOMAIN}/lean_template_remove", vol.Required("entity_id"): ENTITY_ID},
        _lean_template_remove,
    )
    _register(hass, {"type": f"{DOMAIN}/unused_statistics"}, _unused_statistics)
    _register(
        hass,
        {"type": f"{DOMAIN}/statistics_on", vol.Required("entity_ids"): [ENTITY_ID]},
        _statistics_on,
    )
    _register(
        hass,
        {
            "type": f"{DOMAIN}/clean",
            vol.Required("targets"): [vol.In(ALL_CLEAN_TARGETS)],
            vol.Optional("hog_keys"): [vol.In(list(files.HOGS_BY_KEY))],
            vol.Optional("statistic_ids"): [str],
            vol.Optional("entity_ids"): [ENTITY_ID],
            vol.Optional("skip_backup", default=False): bool,
            vol.Optional("repack_method"): vol.In(list(REPACK_METHODS)),
            vol.Optional("convert", default=True): bool,
            vol.Optional("event_types"): [str],
            vol.Optional("plan_id"): vol.All(str, vol.Length(min=1, max=64)),
            vol.Optional("emergency", default=False): bool,
            vol.Optional("seen_at"): vol.Coerce(float),
        },
        _clean,
    )
    _register(hass, {"type": f"{DOMAIN}/check_integrity"}, _check_integrity)
    _register(hass, {"type": f"{DOMAIN}/emergency_plan"}, _emergency_plan)
    _register(
        hass,
        {"type": f"{DOMAIN}/health", vol.Optional("force", default=False): bool},
        _health,
    )
    _register(
        hass,
        {
            "type": f"{DOMAIN}/attest",
            vol.Required("key"): vol.In(list(ATTESTATIONS)),
            vol.Required("done"): bool,
        },
        _attest,
    )
    _register(hass, {"type": f"{DOMAIN}/backups"}, _backups)
    _register(hass, {"type": f"{DOMAIN}/orphans"}, _orphans)
    _register(hass, {"type": f"{DOMAIN}/refresh"}, _refresh)
    _register(hass, {"type": f"{DOMAIN}/gui_recorder_preview"}, _gui_recorder_preview)
    _register(hass, {"type": f"{DOMAIN}/db_storage_preview"}, _db_storage_preview)
    _register(
        hass,
        {
            "type": f"{DOMAIN}/import_db_storage",
            vol.Required("entity_ids"): [ENTITY_ID],
            vol.Required("statistics"): bool,
        },
        _import_db_storage,
    )
    _register(
        hass,
        {
            "type": f"{DOMAIN}/migration_seen",
            vol.Required("source"): vol.In(["rs_db_hygiene", "db_storage_manager"]),
        },
        _migration_seen,
    )
    _register(
        hass,
        {
            "type": f"{DOMAIN}/import_gui_recorder",
            vol.Required("entity_ids"): [ENTITY_ID],
        },
        _import_gui_recorder,
    )
    async_register_command(hass, _subscribe)
