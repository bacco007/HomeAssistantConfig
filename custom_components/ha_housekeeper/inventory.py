"""Read-only Home Assistant inventory scanner."""

from __future__ import annotations

import asyncio
import contextlib
import logging
import time
from collections import Counter
from collections.abc import Callable, Iterable
from copy import deepcopy
from datetime import UTC, datetime, timedelta
from functools import partial
from itertools import chain
from pathlib import Path
from typing import Any, Final, cast

from homeassistant.config_entries import SOURCE_IGNORE, ConfigEntryState
from homeassistant.const import __version__ as HA_VERSION
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import UnsupportedStorageVersionError
from homeassistant.helpers import area_registry as ar
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers import floor_registry as fr
from homeassistant.helpers import label_registry as lr
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.helpers.storage import Store
from homeassistant.loader import IntegrationNotFound, async_get_integration, async_get_integrations
from homeassistant.util import dt as dt_util

from . import followup
from .access_state import AccessState
from .activity import ActivityStore
from .app_links import app_edges, app_ports, stopped_app_findings
from .assist_check import assistant_findings, assistants, intent_entities, intent_findings
from .auto_pause import AutoPause
from .automation_analysis import (
    is_concrete_id,
    missing_references,
    summarize_automation_config,
    summarize_script_config,
)
from .automation_blocked import (
    blocked_automation_findings,
    dead_effect_findings,
    stuck_by_outage,
)
from .automation_delete import deletable_ids
from .backup_auto import BackupAutoStore
from .backup_health import AttestStore, backup_health
from .battery_care import BatteryStore
from .battery_forecast import battery_forecast
from .battery_hint import apply_battery_hints, battery_levels
from .battery_kind import apply_battery_kinds
from .battery_kind import excluded as battery_excluded
from .blueprints import async_available, blueprint_path, missing_blueprint_findings
from .card_sources import CardSources, custom_cards, missing_card_findings
from .causes import apply_causes, counts, device_down_findings
from .certainty import DEFAULT_WAIT, apply_certainty
from .cleanup import (
    JournalStore,
    device_support,
    is_child_device,
    quarantine_entries,
    recurring_devices,
)
from .cleanup_exec import CleanupRunner
from .config_changes import ChangeStore, fingerprint
from .conflicts import KEY_PREFIX as CONFLICT_KEY_PREFIX
from .const import (
    DEFAULT_COMES_GOES,
    DEFAULT_LOW_BATTERY_PERCENT,
    DEFAULT_MQTT_SILENT_DAYS,
    DEFAULT_OUTAGE_HIGH_HOURS,
    DEFAULT_OUTAGE_INFO_MINUTES,
    DEFAULT_OUTAGE_LOW_HOURS,
    DEFAULT_OUTAGE_MEDIUM_HOURS,
    DEFAULT_OUTAGE_SCANS,
    DEFAULT_REFRESH_VIEWS,
    DEFAULT_SCAN_INTERVAL_HOURS,
    DEFAULT_STALE_HOURS,
    DEFAULT_UNUSED_AUTOMATION_DAYS,
    DEFAULT_WATCH_HOURS,
    DOMAIN,
    IGNORE_LABEL,
    LOOSE_TYPES,
    NO_VALUE_DOMAINS,
    PREFLIGHT_STORAGE_KEY,
    QUARANTINE_DAYS,
    SIGNAL_SCAN_COMPLETE,
    SIGNAL_SCAN_STARTED,
    STORAGE_VERSION,
    WARMUP_BLIP_SECONDS,
    WARMUP_NAMES,
    WARMUP_SECONDS,
    WARMUP_SETTLE_SECONDS,
    WINDOW_STORAGE_KEY,
)
from .coverage import CoverageStore
from .criteria import CriteriaStore
from .custom_installed import custom_installed
from .dashboard_analysis import (
    HELPER_DOMAINS,
    annotate_findings,
    dashboard_health,
    entry_list_name,
    extract_dashboard_references,
    extract_entity_references,
    extract_entry_references,
    extract_helper_references,
    suggest_replacements,
    template_references,
)
from .db_health import database_summary
from .dead_choices import (
    OLDER_RULES,
    missing_option_findings,
    missing_view_findings,
    older_decision,
)
from .entry_states import EntryStateHistory
from .events import EventLog
from .exceptions import ExceptionStore, entry_traits, traits, verdict
from .exceptions import matches as _hits
from .exposure import voice_reach
from .finding_topics import apply_topics
from .first_cleanup import FirstCleanupStore
from .fix_ways import mark_deletions, mark_quiet_outages
from .goals import GoalStore
from .goals import stand as goal_stand
from .hacs import hacs_by_domain, removed_issues, store_kind
from .hints import HintStore
from .history import ScanHistory
from .http_access import http_facts, settle_exceptions
from .hygiene import (
    automation_hygiene_findings,
    duplicate_findings,
    finding_key,
    low_battery_ids,
    mark_duplicates,
    orphan_statistics,
    statistic_continuity,
)
from .ignored import KEEP_REVIEW_DAYS, IgnoreStore, due
from .impact import apply_impact
from .issues import (
    async_sync_backup_issue,
    async_sync_database_issue,
    async_sync_issues,
    async_sync_scan_issue,
    async_sync_statistics_issue,
)
from .load_history import LoadStore
from .log_facts import log_facts
from .maintenance import repair_keys
from .marks import (
    GRACE_DEFAULT,
    HIDING_KINDS,
    KINDS,
    KINDS_OF,
    NOT_SEEN_RULE,
    MarkStore,
    apply_marks,
    clean_window,
    counts_from,
    mark_key,
    not_seen_findings,
    watched,
    window_active,
)
from .mcp_access import McpStore
from .monitor import MonitorStore
from .moved_entities import MovedEntities, mark_moved
from .mqtt_silent import MqttSilentStore, read_mqtt
from .notes import NoteStore
from .notify import NotifyStore, async_announce
from .observations import PERSON_GONE_KEY, PERSON_REFS_KEY, ObservationStore
from .often import OftenStore
from .outage_levels import DIRECT_ENTRY_STATES, Levels, outage_level
from .outage_scan import OutageScans, outage_start
from .persons import persons_report, viewer_groups
from .policies import KEY_PREFIX as POLICY_KEY_PREFIX
from .policies import (
    REMOVED_KEYS,
    PolicyStore,
    _template_strings,
    evaluated,
    object_known,
)
from .policy_rules import ATTRIBUTE_GUARDS, ATTRIBUTE_SKIP_DOMAINS, attribute_refs
from .policy_watch import PolicyWatch
from .policy_watch import async_announce as announce_violations
from .protection import ProtectionStore, protection_rules
from .queries import ReplyStore, kept_reply
from .refactor import RefactorStore
from .reliability import CACHE_SECONDS, reply_key
from .reminders import ReminderStore
from .run_health import run_findings
from .runs import RunStore
from .scan_coverage import (
    RETRY_LIMIT,
    RETRY_MINUTES,
    ScanCoverage,
    not_looked,
    picture_complete,
    retryable_gaps,
)
from .scan_health import ScanHealth
from .scan_trigger import ScanRefused, scan_request
from .seen import FirstSeenStore
from .sensitive_fields import reauth_entry_ids
from .service_check import action_callers, missing_dashboard_findings, missing_service_findings
from .signals import SignalStore, situations
from .signals import fire as signal_fire
from .stale import StaleStore
from .start_times import StartStore
from .state_returns import read_returns
from .system_checks import goal_checks, goals_in_use, service_checks
from .system_usage import has_supervisor, read_resources, supervisor_get
from .urgency import apply_urgency, chain_keys, linked_devices
from .view_counts import view_counts
from .visits import VisitStore
from .watch import WATCH_KINDS, WatchStore, evaluate, make_before, next_due
from .work import WorkStore
from .yaml_structure import YamlStructure, structure_findings

_LOGGER = logging.getLogger(__name__)

BATTERY_FORECAST_EVERY = timedelta(
    hours=20
)  # the forecast rests on daily means: a new reading each day is enough
SUGGEST_LIMIT = 200
# An entity not provided for this long may be removed without quarantine: one that stays so for a
# day of scans, restarts included, is no integration still waiting for its first data.
NOT_PROVIDED_SETTLED = timedelta(hours=24)
ORPHAN_STAT_GRACE = timedelta(
    days=2
)  # a statistic without an entity counts as orphaned after this long
ORPHAN_STAT_KEY = "orphan_stat:"
TRACKER_GONE_AFTER = timedelta(hours=24)  # a tracker without a registry entry may only be late
NOT_PROVIDED_KEY = "not_provided:"  # observation key of that period, next to "entity:<id>"

# Keys of the Energy dashboard preferences that name statistics, which are entity IDs.
ENERGY_KEYS = frozenset(
    {
        "stat_energy_from",
        "stat_energy_to",
        "stat_cost",
        "stat_compensation",
        "stat_consumption",
        "stat_rate",
        "included_in_stat",
        "entity_energy_price",
        "entity_energy_price_export",
    }
)


def _iso(value: Any) -> str | None:
    """Serialize a datetime when the registry provides one."""
    return value.isoformat() if hasattr(value, "isoformat") else None


def _edge(source: str, target: str, relation: str) -> dict[str, str]:
    """Build a registry-derived dependency edge."""
    return {"source": source, "target": target, "relation": relation, "confidence": "certain"}


def _enum(value: Any) -> str | None:
    """Serialize an enum-like registry value."""
    if value is None:
        return None
    return str(getattr(value, "value", value))


def marked_keys(objects: list[dict[str, Any]]) -> frozenset[str]:
    """Keys of the objects a hiding mark covers, with the entities of a marked device."""

    def hides(item: dict[str, Any]) -> bool:
        mark = item.get("mark")
        return bool(mark and mark.get("kind") in HIDING_KINDS and not item.get("mark_due"))

    devices = {i["object_id"] for i in objects if i["object_type"] == "device" and hides(i)}
    return frozenset(
        f"{i['object_type']}:{i['object_id']}"
        for i in objects
        if hides(i) or (i["object_type"] == "entity" and i.get("device_id") in devices)
    )


def listed_objects(objects: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """The objects the inventory lists: an automation, script or scene, not also its entity.

    What exists only to carry a finding (a missing file, a voice assistant) is not listed.
    """
    own = {i["object_id"] for i in objects if i["object_type"] in ("automation", "script", "scene")}
    return [
        i
        for i in objects
        if i["object_type"] not in LOOSE_TYPES
        and not (i["object_type"] == "entity" and i["object_id"] in own)
    ]


def marked_status_counts(objects: list[dict[str, Any]]) -> dict[str, int]:
    """How many marked objects there are per status, for the inventory status card.

    Only listed objects count; a mark on the entity of an automation counts for the automation.
    """
    marked = marked_keys(objects)
    return dict(
        Counter(
            i["status"]
            for i in listed_objects(objects)
            if f"{i['object_type']}:{i['object_id']}" in marked
            or f"entity:{i['object_id']}" in marked
        )
    )


class _DeviceIds(set):
    """The IDs of all devices; an ID Home Assistant still resolves (composite) counts as well."""

    def __init__(self, registry: Any) -> None:
        super().__init__(
            entry.id
            for collection in (registry.devices, getattr(registry, "child_devices", ()))
            for entry in _registry_entries(collection)
        )
        self._registry = registry

    def __contains__(self, device_id: object) -> bool:
        return super().__contains__(device_id) or (
            isinstance(device_id, str) and self._registry.async_get(device_id) is not None
        )


def _registry_entries(collection: Any) -> list[Any]:
    """Return entries from legacy mappings and modern read-only collections."""
    return [collection[value] if isinstance(value, str) else value for value in collection]


def _device_config_entry_ids(device: Any) -> list[str]:
    """The config entry that owns a device (a device belongs to exactly one)."""
    return [device.config_entry_id] if getattr(device, "config_entry_id", None) else []


def _entity_status(
    entry: Any,
    state: Any,
    config_entries: dict[str, Any],
    devices: dict[str, Any],
    components: set[str] | frozenset[str] = frozenset(),
) -> tuple[str, str]:
    """Classify an entity conservatively and explain why.

    ``components`` is ``hass.config.components``; it names each platform set up successfully as
    ``<platform>.<domain>``, which tells for an entity without a config entry (YAML) that its
    platform runs.
    """
    if entry.disabled_by is not None:
        return "disabled", "entity_disabled"
    if entry.device_id and entry.device_id not in devices:
        return "orphaned", "device_missing"
    if entry.device_id and devices[entry.device_id].disabled_by is not None:
        return "disabled", "device_disabled"
    if entry.config_entry_id and entry.config_entry_id not in config_entries:
        return "orphaned", "config_entry_missing"
    if entry.config_entry_id and config_entries[entry.config_entry_id].disabled_by is not None:
        return "disabled", "integration_disabled"
    if state is None:
        return "orphaned", "state_missing"
    # Home Assistant keeps a "restored" placeholder for a registry entry its integration did not
    # add. Only while that integration (or YAML platform) runs does it mean "no longer provided";
    # during start-up or a failed setup all its entities carry the placeholder.
    if state.state == "unavailable" and getattr(state, "attributes", {}).get("restored"):
        if entry.config_entry_id:
            running = (
                getattr(config_entries[entry.config_entry_id], "state", None)
                is ConfigEntryState.LOADED
            )
        else:
            running = f"{entry.platform}.{entry.entity_id.partition('.')[0]}" in components
        if running:
            return "orphaned", "not_provided"
    if state.state == "unavailable":
        return "unavailable", "state_unavailable"
    if state.state == "unknown":
        # A button, scene or event has no value until it is pressed, activated or fired: unknown is how it works.
        if getattr(entry, "entity_id", "").partition(".")[0] in NO_VALUE_DOMAINS:
            return "active", "state_available"
        return "unknown", "state_unknown"
    return "active", "state_available"


def alias_texts(aliases: Any, computed_name: str | None = None) -> list[str]:
    """The aliases of a registry entry as sorted text.

    Newer Home Assistant versions mark "use the computed name" with a sentinel instead of text.
    That sentinel stands for the entity's own name, so it is replaced by it (or dropped without one).
    """
    texts = {alias for alias in aliases if isinstance(alias, str)}
    if computed_name and any(not isinstance(alias, str) for alias in aliases):
        texts.add(computed_name)
    return sorted(texts)


def _entity_item(
    entry: Any,
    state: Any,
    config_entries: dict[str, Any],
    devices: dict[str, Any],
    components: set[str] | frozenset[str] = frozenset(),
) -> dict[str, Any]:
    """Normalize one entity registry entry together with its live state."""
    status, reason = _entity_status(entry, state, config_entries, devices, components)
    return {
        "object_type": "entity",
        "object_id": entry.entity_id,
        "name": entry.name or entry.original_name or (state.name if state else entry.entity_id),
        "unique_id": entry.unique_id,
        "platform": entry.platform,
        "original_name": entry.original_name,
        "translation_key": getattr(entry, "translation_key", None),
        "icon": entry.icon or entry.original_icon,
        "aliases": alias_texts(
            entry.aliases,
            entry.name or entry.original_name or (state.name if state else None),
        ),
        "state_class": state.attributes.get("state_class") if state else None,
        "device_class": (state.attributes.get("device_class") if state else None)
        or getattr(entry, "device_class", None)
        or getattr(entry, "original_device_class", None),
        "unit": state.attributes.get("unit_of_measurement") if state else None,
        "entity_category": _enum(entry.entity_category),
        "config_entry_id": entry.config_entry_id,
        "device_id": entry.device_id,
        "area_id": entry.area_id,
        "labels": sorted(entry.labels),
        "disabled_by": _enum(entry.disabled_by),
        "hidden_by": _enum(entry.hidden_by),
        "status": status,
        "reason": reason,
        "status_since": None,
        "status_since_source": "first_housekeeper_observation",
        "state": state.state if state else None,
        "attributes": dict(state.attributes) if state else {},
        "last_changed": _iso(state.last_changed) if state else None,
        "last_updated": _iso(state.last_updated) if state else None,
        "last_reported": _iso(getattr(state, "last_reported", None)) if state else None,
        "created_at": _iso(getattr(entry, "created_at", None)),
        "modified_at": _iso(getattr(entry, "modified_at", None)),
    }


def _device_item(device: Any, entity_count: int) -> dict[str, Any]:
    """Normalize one device registry entry."""
    status = "disabled" if device.disabled_by is not None else "active" if entity_count else "empty"
    if is_child_device(device):
        # A child device has no manufacturer, connections or via device; reading them from
        # Home Assistant's entry would only report a deprecated access.
        return {
            "object_type": "device",
            "object_id": device.id,
            "name": device.name_by_user or device.name or device.id,
            "manufacturer": None,
            "model": None,
            "model_id": None,
            "serial_number": None,
            "original_name": device.name if device.name_by_user else None,
            "sw_version": None,
            "hw_version": None,
            "entry_type": None,
            "configuration_url": None,
            "identifiers": sorted(":".join(map(str, key)) for key in device.identifiers),
            "connections": [],
            "area_id": device.area_id,
            "config_entry_ids": _device_config_entry_ids(device),
            "device_kind": "child",
            "parent_device_id": device.parent_device_id,
            "via_device_id": None,
            "labels": sorted(device.labels),
            "disabled_by": _enum(device.disabled_by),
            "status": status,
            "entity_count": entity_count,
            "created_at": _iso(getattr(device, "created_at", None)),
            "modified_at": _iso(getattr(device, "modified_at", None)),
        }
    return {
        "object_type": "device",
        "object_id": device.id,
        "name": device.name_by_user or device.name or device.id,
        "manufacturer": device.manufacturer,
        "model": device.model,
        "model_id": getattr(device, "model_id", None),
        "serial_number": getattr(device, "serial_number", None),
        "original_name": device.name if device.name_by_user else None,
        "sw_version": getattr(device, "sw_version", None),
        "hw_version": getattr(device, "hw_version", None),
        "entry_type": _enum(getattr(device, "entry_type", None)),
        "configuration_url": str(device.configuration_url) if device.configuration_url else None,
        "identifiers": sorted(":".join(map(str, key)) for key in device.identifiers),
        "connections": sorted(":".join(map(str, key)) for key in device.connections),
        "area_id": device.area_id,
        "config_entry_ids": _device_config_entry_ids(device),
        "device_kind": "device",
        "parent_device_id": None,
        "via_device_id": device.via_device_id,
        "labels": sorted(device.labels),
        "disabled_by": _enum(device.disabled_by),
        "status": status,
        "entity_count": entity_count,
        "created_at": _iso(getattr(device, "created_at", None)),
        "modified_at": _iso(getattr(device, "modified_at", None)),
    }


def _area_item(area: Any) -> dict[str, Any]:
    return {
        "object_type": "area",
        "object_id": area.id,
        "name": area.name,
        "floor_id": area.floor_id,
        "labels": sorted(area.labels),
        "aliases": sorted(area.aliases),
        "status": "active",
    }


def _floor_item(floor: Any) -> dict[str, Any]:
    return {
        "object_type": "floor",
        "object_id": floor.floor_id,
        "name": floor.name,
        "level": floor.level,
        "aliases": sorted(floor.aliases),
        "status": "active",
    }


def _label_item(label: Any) -> dict[str, Any]:
    return {
        "object_type": "label",
        "object_id": label.label_id,
        "name": label.name,
        "description": label.description,
        "color": label.color,
        "status": "active",
    }


def _config_entry_item(
    entry: Any,
    integration: Any = None,
    entity_count: int = 0,
    device_count: int = 0,
    reauth: bool = False,
) -> dict[str, Any]:
    """Normalize one config entry; ``integration`` is the loader's description of its domain.

    ``reauth`` says that a reauth flow of the entry is open: it asks for a new login. Such an entry
    is a problem even while it is loaded, because its data stops coming.
    """
    state = _enum(entry.state)
    if entry.disabled_by:
        status = "disabled"
    elif entry.source == "ignore":
        status = "ignored"  # a discovery the user dismissed: never set up, so not a problem
    else:
        status = "active" if state == "loaded" and not reauth else "problem"
    reauth = reauth and status == "problem"
    custom = integration is not None and not getattr(integration, "is_built_in", True)
    return {
        "object_type": "config_entry",
        "object_id": entry.entry_id,
        # An entry may have an empty title; lists and its page still need a name.
        "name": entry.title or getattr(integration, "name", None) or entry.domain,
        "domain": entry.domain,
        "integration_name": getattr(integration, "name", None),
        "custom": custom,
        "integration_dir": f"custom_components/{entry.domain}" if custom else None,
        "integration_version": str(integration.version)
        if custom and getattr(integration, "version", None)
        else None,
        "documentation": getattr(integration, "documentation", None),
        "source": entry.source,
        "state": state,
        "error": getattr(entry, "reason", None),
        "reauth": reauth,
        "unique_id": entry.unique_id,
        "disabled_by": _enum(entry.disabled_by),
        "entity_count": entity_count,
        "device_count": device_count,
        "created_at": _iso(getattr(entry, "created_at", None)),
        "modified_at": _iso(getattr(entry, "modified_at", None)),
        "status": status,
    }


APP_TIMEOUT = 8  # seconds; the scan does not wait longer for the Supervisor's list of apps


def _app_item(app: dict[str, Any]) -> dict[str, Any]:
    """One installed app (add-on) from the Supervisor's list; a stopped app is not a problem."""
    slug = str(app["slug"])
    return {
        "object_type": "app",
        "object_id": slug,
        "name": str(app.get("name") or slug),
        "slug": slug,
        "version": app.get("version"),
        "version_latest": app.get("version_latest"),
        "update_available": bool(app.get("update_available")),
        "state": app.get("state"),
        "repository": app.get("repository"),
        "stage": app.get("stage"),
        "description": app.get("description"),
        "status": "active" if app.get("state") == "started" else "stopped",
    }


async def _app_inventory(
    hass: HomeAssistant, unchecked: set[str] | None = None
) -> list[dict[str, Any]]:
    """Installed apps; empty without a Supervisor or when it does not answer.

    A Supervisor that exists but does not answer is noted in ``unchecked``: the apps and what
    hangs on them were not looked at, which is not the same as "no problems".
    """
    if not has_supervisor(hass):
        return []
    listing = await supervisor_get(hass, "/addons", timeout=APP_TIMEOUT)
    if listing is None and unchecked is not None:
        unchecked.add("app")
    return [
        _app_item(app)
        for app in (listing or {}).get("addons") or []
        if isinstance(app, dict) and app.get("slug")
    ]


def _own_services(hass: HomeAssistant) -> tuple[dict[int, str], set[str]]:
    """The ports of the apps and the names and addresses of this host, for ``app_edges``.

    Read from what Home Assistant keeps in memory about the Supervisor; nothing is asked. Without
    it (no Supervisor, not ready yet, another shape) the links by port are left out.
    """
    if not has_supervisor(hass):
        return {}, set()
    own = {"localhost", "127.0.0.1", "homeassistant", "homeassistant.local", "172.30.32.1"}
    try:
        from homeassistant.components import hassio

        ports = app_ports(hassio.get_addons_info(hass))
        for interface in hassio.get_network_info(hass).get("interfaces") or []:
            for address in (interface.get("ipv4") or {}).get("address") or []:
                own.add(str(address).split("/")[0])
        if name := hassio.get_host_info(hass).get("hostname"):
            own |= {str(name).lower(), f"{str(name).lower()}.local"}
    except Exception as err:  # noqa: BLE001 - only an extra hint; never breaks a scan
        _LOGGER.debug("The ports of the apps cannot be read: %s", err)
        return {}, set()
    return ports, own


def _fallback_automation_item(state: Any) -> dict[str, Any]:
    """Describe an automation only known through its state object."""
    attrs = state.attributes
    return {
        "object_type": "automation",
        "object_id": state.entity_id,
        "name": attrs.get("friendly_name", state.entity_id),
        "automation_id": attrs.get("id"),
        "mode": attrs.get("mode"),
        "current": attrs.get("current", 0),
        "max": attrs.get("max"),
        "last_triggered": _iso(attrs.get("last_triggered")),
        "status": "active" if state.state == "on" else "disabled",
        "state": state.state,
        "source": "state_fallback",
        "description": "",
        "triggers": [],
        "conditions": [],
        "actions": [],
        "trigger_count": 0,
        "condition_count": 0,
        "action_count": 0,
        "references": [],
    }


def _runtime_references(entity: Any, attr: str) -> Any:
    """What Home Assistant extracts from an automation or script, or nothing where it fails on it."""
    try:
        return getattr(entity, attr, set())
    except Exception as err:
        # HA's extraction raises on a config it did not expect (a dict in an entity_id list).
        _LOGGER.warning(
            "Home Assistant could not read %s of %s (%s); only its configuration is used",
            attr,
            getattr(entity, "entity_id", "?"),
            type(err).__name__,
        )
        return set()


def _age(item: dict[str, Any], now: datetime) -> timedelta | None:
    since = item.get("counts_since") or item.get("status_since")
    return max(now - datetime.fromisoformat(since), timedelta(0)) if since else None


def _observed_as(item: dict[str, Any]) -> str:
    """The classification the observation period follows.

    An entity not provided is usually one that was unavailable before a restart: the period goes
    on, so "observed since" does not start again with the new classification.
    """
    return "unavailable" if item.get("reason") == "not_provided" else item["status"]


def _count_from_windows(entities: list[dict[str, Any]], windows: dict[str, datetime]) -> None:
    """An outage inside a mark window is expected: its age starts where the window ended."""
    for item in entities:
        item.pop("counts_since", None)
        keys = (
            f"entity:{item['object_id']}",
            f"device:{item.get('device_id')}",
            f"config_entry:{item.get('config_entry_id')}",
        )
        ends = [windows[key] for key in keys if key in windows]
        since = item.get("status_since")
        if ends and since and max(ends) > datetime.fromisoformat(since):
            item["counts_since"] = max(ends).isoformat()


def _not_provided_settled(since: str | None, now: datetime) -> bool:
    """Whether an entity has not been provided for a whole day of observation."""
    return since is not None and now - datetime.fromisoformat(since) >= NOT_PROVIDED_SETTLED


def _placeholder_age(item: dict[str, Any], now: datetime) -> timedelta | None:
    """How long Home Assistant has held the "restored" placeholder of an entity not provided."""
    since = item.get("last_changed")
    return max(now - datetime.fromisoformat(since), timedelta(0)) if since else None


def _reaches_info(item: dict[str, Any], now: datetime, levels: Levels | None) -> bool:
    """Whether an unavailable entity has been so long enough to be a finding.

    Orphaned entities always qualify; only an outage that is still younger than the first
    threshold is left out. An entity not provided waits as long: some integrations add their
    entities only when the first data arrives, after they count as loaded. Without ``levels``
    nothing is left out.
    """
    if levels is not None and item.get("reason") == "not_provided":
        age = _placeholder_age(item, now)
        return age is not None and outage_level(age, levels) is not None
    if levels is None or item["status"] not in ("unavailable", "unknown"):
        return True
    age = _age(item, now)
    return age is not None and outage_level(age, levels) is not None


# An entity that came back by itself after this many restarts is given more time after the next one.
START_RETURNS: Final = 2


def _down_at_start(entities: list[dict[str, Any]], loaded: set[str]) -> frozenset[str]:
    """The entities without a value although their integration runs; one still retrying is left out."""
    return frozenset(
        f"entity:{item['object_id']}"
        for item in entities
        if _observed_as(item) in ("unavailable", "unknown")
        and (not item.get("config_entry_id") or item["config_entry_id"] in loaded)
    )


# An entity that came back with a value this often after it had none is one that comes and goes: normal without one.
FOLLOW_RETURNS: Final = 2
# Unavailable while the rest of its device delivers: a restart leaves that state behind too, so it takes more returns
# (the program sensors of a washing machine, unavailable between two programs).
FOLLOW_RETURNS_UNAVAILABLE: Final = 3
# A measurement is expected to have a value, so it takes more returns to pass for one that has one only at times
# (the wind gusts of a weather service: no gusts, no value).
MEASUREMENT_RETURNS: Final = 4
HISTORY_RETURNS_WINDOW: Final = timedelta(days=14)
HISTORY_RETURNS_TTL: Final = timedelta(hours=24)


def _entity_findings(
    entities: list[dict[str, Any]],
    now: datetime | None = None,
    levels: Levels | None = None,
) -> list[dict[str, Any]]:
    """Create findings for entities that need attention; an outage is graded by how long it lasts."""
    now = now or datetime.now(UTC)
    # Devices on which something works right now.
    alive = {
        e["device_id"]
        for e in entities
        if e.get("device_id") and e["status"] == "active" and counts(e)
    }
    # Devices that are away: the router tracker of the device does not see it. A GPS tracker says where something
    # is, not that it is off: a car on the road keeps reporting.
    away = {
        e["device_id"]
        for e in entities
        if e.get("device_id")
        and e["object_id"].startswith("device_tracker.")
        and (e.get("attributes") or {}).get("source_type") == "router"
        and e.get("state") == "not_home"
    }
    findings = []
    for item in entities:
        # No value any more is a problem only for an entity that had one: some never report.
        if item["status"] == "unknown" and not item.get("had_value"):
            continue
        if item["status"] not in {"orphaned", "unavailable", "unknown"} or not _reaches_info(
            item, now, levels
        ):
            continue
        finding = {
            "rule_id": f"entity.{item['reason']}",
            "object_id": item["object_id"],
            "classification": item["status"],
            "confidence": 0.98
            if item["reason"] in ("config_entry_missing", "not_provided")
            else 0.75,
            "first_detected_at": item.get("counts_since") or item["status_since"],
            "evidence": [{"kind": item["reason"], "source": "entity_registry"}],
        }
        if levels is not None and item["status"] in ("unavailable", "unknown"):
            age = _age(item, now)
            if age is not None:
                finding["outage_level"] = outage_level(age, levels)
        # Unknown while the rest of the device delivers is mostly the normal state of that entity
        # ("last online" while online), so its age alone does not make it loud. A measurement is expected to have a
        # value, unless it came back with one often enough.
        if (
            item["status"] == "unknown"
            and item.get("device_id") in alive
            and (not item.get("state_class") or item.get("returns", 0) >= MEASUREMENT_RETURNS)
        ):
            finding["value_at_times"] = True
            if finding.get("outage_level") in ("medium", "high"):
                finding["outage_level"] = "low"
        # Without a value as it was every time before: "online since" and "last online" take turns, a sensor of a
        # device that is away has none. Unknown is "nothing to say" and counts always; unavailable while the
        # device is away, or while the rest of the device delivers and it came back often enough. A measurement is
        # expected to have a value, so it is never taken for one of these.
        returns = item.get("returns", 0)
        if (
            item.get("device_id")
            and not item.get("state_class")
            and item.get("had_value")
            and returns >= FOLLOW_RETURNS
            and (
                item["status"] == "unknown"
                or (
                    item["status"] == "unavailable"
                    and (
                        item["device_id"] in away
                        or (item["device_id"] in alive and returns >= FOLLOW_RETURNS_UNAVAILABLE)
                    )
                )
            )
        ):
            finding["follows_device"] = {"returns": item["returns"]}
        back = item.get("start_back") or []
        if item.get("down_since_start") and len(back) >= START_RETURNS:
            finding["after_start"] = {"returns": len(back), "longest": max(back), "last": back[-1]}
        findings.append(finding)
    return findings


FAILED_ENTRY_STATES = frozenset(
    {
        "setup_error",
        "setup_retry",
        "setup_in_progress",
        "not_loaded",
        "failed_unload",
        "migration_error",
    }
)


def _dashboard_failure(err: Exception) -> str:
    """Why a dashboard could not be read: a category only, never the error text."""
    if type(err).__name__ == "ConfigNotFound":
        return "auto_generated"
    if type(err).__name__ in ("HomeAssistantError", "JSONDecodeError", "ValueError"):
        return "invalid"
    return "error"


def _graded_outage(
    began: str,
    now: datetime,
    levels: Levels,
    counted_from: datetime | None,
    direct: bool = False,
) -> tuple[str, str | None]:
    """``(since, level)`` of an outage that began at ``began``; a mark window moves ``since`` later."""
    started = datetime.fromisoformat(began)
    if counted_from and counted_from > started:
        started = counted_from
    age = max(now - started, timedelta(0))
    return started.isoformat(), outage_level(age, levels, direct)


REAUTH_RULE = "config_entry.reauth"
REAUTH_SCAN_GAP = 60  # seconds between two scans that a changed login request asks for


def _config_entry_findings(
    integrations: list[dict[str, Any]],
    now: datetime,
    levels: Levels,
    counted_from: dict[str, datetime] | None = None,
    auto_paused: dict[str, str] | None = None,
) -> list[dict[str, Any]]:
    """Findings for active config entries that are not loaded, graded by how long that has lasted.

    ``counted_from`` holds, per entry with a mark window, when the window ended: what happened
    before is expected, the outage counts from then on. ``auto_paused`` holds, per entry that
    auto-pause disabled, where its outage began: the pause handles it, but it stays a finding.
    """
    findings = []
    for item in integrations:
        since = item.get("status_since")
        paused_since = (auto_paused or {}).get(item["object_id"])
        if paused_since and item["status"] == "disabled":
            counted, level = _graded_outage(
                paused_since, now, levels, (counted_from or {}).get(item["object_id"])
            )
            if level is not None:
                findings.append(
                    {
                        "rule_id": "config_entry.not_loaded",
                        "object_id": item["object_id"],
                        "classification": "problem",
                        "confidence": 0.75,
                        "first_detected_at": counted,
                        "outage_level": level,
                        "evidence": [{"kind": "paused", "source": "auto_pause"}],
                    }
                )
            continue
        if item.get("reauth"):
            findings.append(
                {
                    "rule_id": REAUTH_RULE,
                    "object_id": item["object_id"],
                    "classification": "problem",
                    "confidence": 0.95,
                    "first_detected_at": since or now.isoformat(),
                    "evidence": [{"kind": "reauth", "source": "config_entries"}],
                }
            )
            continue  # the new login is the news, not that the entry is not loaded
        if item["status"] != "problem" or item["state"] not in FAILED_ENTRY_STATES or not since:
            continue
        counted, level = _graded_outage(
            since,
            now,
            levels,
            (counted_from or {}).get(item["object_id"]),
            item["state"] in DIRECT_ENTRY_STATES,
        )
        if level is None:
            continue  # younger than the first threshold: no finding yet
        findings.append(
            {
                "rule_id": "config_entry.not_loaded",
                "object_id": item["object_id"],
                "classification": "problem",
                "confidence": 0.9 if item["state"] == "setup_error" else 0.75,
                "first_detected_at": counted,
                "outage_level": level,
                "evidence": [
                    {"kind": item["state"], "source": "config_entries", "reason": item.get("error")}
                ],
            }
        )
    return findings


def runtime_scene_ids(config: Any) -> set[str]:
    """Scene entity IDs that an automation or script creates itself with ``scene.create``.

    Such a scene does not exist until the action has run once (and again after each restart), so a
    reference to it is not necessarily broken. Only fixed IDs count; templates are skipped.
    """
    found: set[str] = set()
    stack = [config]
    while stack:
        node = stack.pop()
        if isinstance(node, dict):
            if "scene.create" in (node.get("action"), node.get("service")):
                data = node.get("data")
                scene_id = data.get("scene_id") if isinstance(data, dict) else None
                if isinstance(scene_id, str) and is_concrete_id(scene_id):
                    found.add(scene_id if scene_id.startswith("scene.") else f"scene.{scene_id}")
            stack.extend(node.values())
        elif isinstance(node, list):
            stack.extend(node)
    return found


def _missing_findings(
    domain: str,
    object_id: str,
    missing: list[dict[str, str]],
    known: set[str] | None = None,
) -> list[dict[str, Any]]:
    """Create one finding per reference whose target no longer exists.

    With ``known`` (the existing entity IDs) a missing entity also gets ``suggestions``: close
    names that do exist. The first ``SUGGEST_LIMIT`` findings get them, so a huge broken config
    cannot make a scan slow.
    """
    findings: list[dict[str, Any]] = [
        {
            "rule_id": f"{domain}.missing_{reference['kind']}",
            "object_id": object_id,
            "classification": "broken_reference",
            # A name found in the text of a template is less sure than a key of a configuration.
            "confidence": 0.98 if reference.get("confidence", "certain") == "certain" else 0.6,
            "first_detected_at": None,
            "affected_object": reference["object_id"],
            "evidence": [
                {
                    "kind": "missing_reference",
                    "source": f"{domain}_runtime_config",
                    "location": reference["location"],
                    **({"probable": True} if reference.get("confidence") == "probable" else {}),
                }
            ],
        }
        for reference in missing
    ]
    if known:
        cache: dict[str, tuple[str, ...]] = {}
        for finding in findings[:SUGGEST_LIMIT]:
            if finding["rule_id"].endswith("_entity"):
                found = suggest_replacements(finding["affected_object"], known, cache=cache)
                if found:
                    finding["suggestions"] = found
    return findings


def _deletion_facts(old: Any) -> dict[str, str]:
    """Where an entity the registry lists as deleted came from, and when it was deleted."""
    if old is None:
        return {}
    facts = {"platform": old.platform}
    at = getattr(old, "modified_at", None)
    if at is not None and at.timestamp() > 0:  # 1970: removed before this was recorded
        facts["deleted_at"] = at.isoformat()
    return facts


def _structure_edges(
    entities: list[dict[str, Any]],
    devices: list[dict[str, Any]],
    areas: list[dict[str, Any]],
) -> list[dict[str, str]]:
    """Create registry-derived dependency edges."""
    edges: list[dict[str, str]] = []
    for entity in entities:
        entity_key = f"entity:{entity['object_id']}"
        if entity["device_id"]:
            edges.append(_edge(f"device:{entity['device_id']}", entity_key, "PROVIDES"))
        if entity["config_entry_id"]:
            edges.append(_edge(f"config_entry:{entity['config_entry_id']}", entity_key, "PROVIDES"))
        if entity["area_id"]:
            edges.append(_edge(f"area:{entity['area_id']}", entity_key, "CONTAINS"))
    for device in devices:
        device_key = f"device:{device['object_id']}"
        edges.extend(
            _edge(f"config_entry:{entry_id}", device_key, "OWNS")
            for entry_id in device["config_entry_ids"]
        )
        if device["via_device_id"]:
            edges.append(_edge(f"device:{device['via_device_id']}", device_key, "VIA_DEVICE"))
        if device["area_id"]:
            edges.append(_edge(f"area:{device['area_id']}", device_key, "CONTAINS"))
    edges.extend(
        _edge(f"floor:{area['floor_id']}", f"area:{area['object_id']}", "CONTAINS")
        for area in areas
        if area["floor_id"]
    )
    return edges


DETAIL_FIELDS = ("attributes", "triggers", "conditions", "actions", "references")


def _split_details(objects: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    """Move bulky per-object fields out of the list payload into a detail index."""
    details: dict[str, dict[str, Any]] = {}
    for item in objects:
        bulky = {name: item.pop(name) for name in DETAIL_FIELDS if name in item}
        if bulky:
            details[f"{item['object_type']}:{item['object_id']}"] = bulky
    return details


def storage_sizes(hass: HomeAssistant) -> dict[str, dict[str, float]]:
    """Blocking: size in bytes and last change of each of Housekeeper's own files in ``.storage``."""
    base = Path(hass.config.path(".storage"))
    files: dict[str, dict[str, float]] = {}
    try:
        found = sorted(base.glob(f"{DOMAIN}.*"))
    except OSError:
        return files
    for path in found:
        try:
            info = path.stat()
        except OSError:
            continue
        files[path.name[len(DOMAIN) + 1 :]] = {"bytes": info.st_size, "changed": info.st_mtime}
    return files


STORE_NAMES = (
    "observations",
    "first_seen",
    "access_state",
    "visits",
    "work",
    "first_cleanup",
    "history",
    "ignored",
    "exceptions",
    "policies",
    "policy_watch",
    "replies",
    "journal",
    "attest",
    "events",
    "watch",
    "marks",
    "stale",
    "mqtt_silent",
    "load",
    "starts",
    "goals",
    "criteria",
    "coverage",
    "refactor",
    "protection",
    "signals",
    "entry_states",
    "health",
    "reminders",
    "notes",
    "batteries",
    "notify",
    "hints",
    "backup_auto",
    "mcp",
    "monitor",
    "runs",
    "config_changes",
    "activity",
    "often",
    "auto_pause",
)


# Objects handled between two looks of the event loop in a scan.
YIELD_EVERY = 200


class InventoryScanner:
    """Build and cache a normalized, read-only inventory."""

    def __init__(self, hass: HomeAssistant) -> None:
        self.hass = hass
        self.observations = ObservationStore(hass)
        self._history_returns: dict[str, tuple[datetime, int]] = {}
        self.first_seen = FirstSeenStore(hass)
        self.access_state = AccessState(hass)
        self.visits = VisitStore(hass)
        self.work = WorkStore(hass)
        self.first_cleanup = FirstCleanupStore(hass)
        self.history = ScanHistory(hass)
        self.ignored = IgnoreStore(hass)
        self.exceptions = ExceptionStore(hass)
        self.vacation_hook: Callable[[], None] | None = (
            None  # set by __init__.py: follow the switch
        )
        self.policies = PolicyStore(hass)
        self.policy_watch = PolicyWatch(hass)
        self.replies = ReplyStore(hass)
        self.journal = JournalStore(hass)
        self.attest = AttestStore(hass)
        self.events = EventLog(hass)
        self.watch = WatchStore(hass)
        self.marks = MarkStore(hass)
        self._window_seen: dict[str, bool] = {}  # which mark windows were open at the last apply
        self.stale = StaleStore(hass)
        self.mqtt_silent = MqttSilentStore(hass)
        self.load = LoadStore(hass)
        self.starts = StartStore(hass)
        self._started = datetime.now(UTC)
        self._reauth_seen: set[str] | None = (
            None  # the entries that asked for a login at the last scan
        )
        self._reauth_asked = float("-inf")
        self.goals = GoalStore(hass)
        self.criteria = CriteriaStore(hass)
        self.coverage = CoverageStore(hass)
        self.refactor = RefactorStore(hass)
        self.protection = ProtectionStore(hass)
        self.signals = SignalStore(hass)
        self.entry_states = EntryStateHistory(hass)
        self.health = ScanHealth(hass)
        self.reminders = ReminderStore(hass)
        self.notes = NoteStore(hass)
        self.activity = ActivityStore(hass)
        self.often = OftenStore(hass)
        self.batteries = BatteryStore(hass)
        self._card_sources = CardSources()
        self._yaml_structure = YamlStructure()
        self.notify = NotifyStore(hass)
        self.hints = HintStore(hass)
        self.backup_auto = BackupAutoStore(hass)
        hass.data.setdefault(DOMAIN, {})["hints"] = self.hints
        self.backup_report: dict[str, Any] | None = None  # the last one that could be read
        # The forecast of the batteries is read from the statistics about once a day, for the dashboard card.
        self.battery_forecast: dict[str, Any] | None = None
        self.battery_forecast_at: datetime | None = None
        self._low_volt_ids: list[str] = []  # batteries in volts the forecast calls low
        self._battery_forecast_running = False
        self._health_seen: tuple[Any, ...] | None = None  # what the last hourly check announced
        self.mcp = McpStore(hass)
        self.monitor = MonitorStore(hass)
        self.runs = RunStore(hass)
        self.config_changes = ChangeStore(hass)
        self.auto_pause = AutoPause(hass, self)
        self.cleanup = CleanupRunner(hass, self)
        self.paused = False
        self.retry_runs = 0  # Rescans after a gap in a row; set by the scheduler in __init__.py
        self._booting = False
        self._after_boot = False  # until the first full scan after Home Assistant started
        self.boot_anchor: float | None = (
            None  # epoch seconds the start counts from; set in __init__.py
        )
        self._warmup_until: float | None = None
        self._settled_at: float | None = None  # since when no integration has been loading
        self._pending_since: float | None = None  # since when an integration has been loading again
        self.integrations_pending = 0
        self.integrations_loading: list[
            str
        ] = []  # titles of the ones being set up, for the start notice
        self.integrations_done = (
            0  # of the enabled ones: not waiting to be set up and not being set up
        )
        self.integrations_total = 0
        self._recorder_available = False
        self._statistics_readable = True  # false when a scan could not read the list
        # What the scan in progress could not read: "dashboard", "dashboard:<id>" or "app".
        self._unchecked: set[str] = set()
        self._open_cards: set[str] | None = (
            None  # cards the scan could not judge; None: none of them
        )
        self.scan_coverage = ScanCoverage()
        self._lock = asyncio.Lock()
        self._marks_generation = 0  # counts the changes of decisions and notes
        self.orphan_grace = ORPHAN_STAT_GRACE
        self._values_generation = 0  # counts what the sensors have to read again
        self._first_scan_lock = asyncio.Lock()  # one first scan for all that wait for a snapshot
        self._scan_task: asyncio.Task[None] | None = None  # a scan the service or button started
        self._last_scan_end: float | None = None
        self._scan_reason = "other"  # what asked for the running scan (debug log only)
        self._snapshot: dict[str, Any] | None = None
        self._details: dict[str, dict[str, Any]] = {}
        # Per dashboard and view: the accounts it is limited to. Kept apart from the scan, as it holds their IDs.
        self._viewers: list[tuple[str, str, set[str]]] = []
        self.outage_info_minutes = DEFAULT_OUTAGE_INFO_MINUTES
        self.outage_low_hours = DEFAULT_OUTAGE_LOW_HOURS
        self.outage_medium_hours = DEFAULT_OUTAGE_MEDIUM_HOURS
        self.outage_high_hours = DEFAULT_OUTAGE_HIGH_HOURS
        self.last_scan_seconds = 0.0
        self.outage_scans = OutageScans(hass, self)
        self.unused_automation_days = DEFAULT_UNUSED_AUTOMATION_DAYS
        self.low_battery_percent = DEFAULT_LOW_BATTERY_PERCENT
        self.stale_hours = DEFAULT_STALE_HOURS
        self.mqtt_silent_days = DEFAULT_MQTT_SILENT_DAYS
        self.scan_interval_hours = DEFAULT_SCAN_INTERVAL_HOURS
        self.watch_hours = DEFAULT_WATCH_HOURS
        self.show_in_sidebar = True
        self.outage_scan_mode = DEFAULT_OUTAGE_SCANS  # auto, interval or off: scans after outages
        self.refresh_recorder_views = DEFAULT_REFRESH_VIEWS
        self.hide_comes_and_goes = DEFAULT_COMES_GOES  # a sensor that comes and goes is no finding
        self._links: dict[str, list[str]] = {}  # per device the others of the same hardware
        self.version: str | None = None
        self.load_failures: list[str] = []  # stores whose saved data could not be read
        self.status: dict[str, Any] = {
            "running": False,
            "phase": "idle",
            "progress": 0,
            "last_error": None,
        }

    @property
    def outage_levels(self) -> Levels:
        """The thresholds of the levels: info in minutes, low, medium and high in hours."""
        return (
            self.outage_info_minutes,
            self.outage_low_hours,
            self.outage_medium_hours,
            self.outage_high_hours,
        )

    def _mark_work(self, finding: dict[str, Any]) -> None:
        """``in_work`` for a finding someone has started to fix, ``work_expired`` for one left standing."""
        entry = self.work.get(finding["key"])
        if entry is None:
            return
        if entry["expired"]:
            finding["work_expired"] = {"started_at": entry["started_at"]}
        else:
            finding["in_work"] = {
                "started_at": entry["started_at"],
                "progress_at": entry["progress_at"],
            }

    async def async_initialize(self) -> None:
        """Load persisted observations and read the installed version."""
        try:
            self.version = str((await async_get_integration(self.hass, DOMAIN)).version)
        except IntegrationNotFound:
            self.version = None
        for name in STORE_NAMES:
            try:
                await getattr(self, name).async_load()
            except UnsupportedStorageVersionError:
                raise  # written by a newer version: running on would overwrite it
            except Exception:
                # One unreadable file must not take the whole integration down; that part starts empty.
                _LOGGER.exception("The saved data of %s could not be read, starting it empty", name)
                self.load_failures.append(name)
        try:
            self.activity.backfill(
                self.ignored.entries(), self.marks.items, self.notes.items, self.journal.plans
            )
        except Exception:
            _LOGGER.exception("The earlier decisions could not be put into the activity")
        # Features that were removed leave a file behind that is of no use any more.
        for key in (WINDOW_STORAGE_KEY, PREFLIGHT_STORAGE_KEY):
            try:
                await Store(self.hass, STORAGE_VERSION, key).async_remove()
            except Exception:  # noqa: BLE001 - a file that cannot be deleted is left alone
                _LOGGER.debug("The old file %s could not be removed", key, exc_info=True)

    def begin_boot(self) -> None:
        """Home Assistant is still booting: scans are preliminary until the warm-up is over."""
        self._booting = True
        self._after_boot = True

    def begin_warmup(self, seconds: float) -> None:
        """Home Assistant just started: scans stay preliminary for the next ``seconds``."""
        self._booting = False
        self._warmup_until = time.monotonic() + seconds
        self._settled_at = None
        self._pending_since = None
        self.check_warmup()

    def check_warmup(self) -> None:
        """Look at the integrations: the warm-up ends a minute after none of them is loading any more."""
        if self._booting or self._warmup_until is None:
            return
        entries = list(self.hass.config_entries.async_entries())
        # An entry that auto-pause switches on for a try is no part of the start.
        trying = {i for i, rec in self.auto_pause.paused.items() if rec.get("trying")}
        loading = [
            e
            for e in entries
            if e.state is ConfigEntryState.SETUP_IN_PROGRESS
            and getattr(e, "entry_id", None) not in trying
        ]
        # Ignored and disabled entries are never set up, so they are no part of the progress.
        enabled = [
            e
            for e in entries
            if getattr(e, "disabled_by", None) is None
            and getattr(e, "source", None) != SOURCE_IGNORE
            and getattr(e, "entry_id", None) not in trying
        ]
        self.integrations_pending = len(loading)
        self.integrations_loading = [str(getattr(e, "title", "") or e.domain) for e in loading][
            :WARMUP_NAMES
        ]
        self.integrations_total = len(enabled)
        self.integrations_done = sum(
            1
            for e in enabled
            if e.state not in (ConfigEntryState.SETUP_IN_PROGRESS, ConfigEntryState.NOT_LOADED)
        )
        now = time.monotonic()
        if self.integrations_pending:
            if self._pending_since is None:
                self._pending_since = now
            # A short blip after the integrations had settled does not start the buffer over.
            if self._settled_at is None or now - self._pending_since >= WARMUP_BLIP_SECONDS:
                self._settled_at = None
        else:
            self._pending_since = None
            if self._settled_at is None:
                self._settled_at = now

    @property
    def settled_at(self) -> float | None:
        """``time.monotonic()`` of the moment no integration was loading any more; None while some are."""
        return self._settled_at

    @property
    def boot_seconds(self) -> int | None:
        """How long Home Assistant has been loading, while it still is; None once it runs."""
        if not self._booting or self.boot_anchor is None:
            return None
        return max(0, round(time.time() - self.boot_anchor))

    @property
    def warmup_settling(self) -> bool:
        """Whether every integration has loaded and only the safety buffer is left."""
        return self._settled_at is not None and self.warmup_seconds_left > 0

    @property
    def booting(self) -> bool:
        """Whether Home Assistant has not reported "started" yet, so the warm-up has not begun."""
        return self._booting

    @property
    def warmup_seconds_left(self) -> int:
        """Seconds until scans count again, 0 when the warm-up is over."""
        if self._booting:
            return WARMUP_SECONDS
        if self._warmup_until is None:
            return 0
        now = time.monotonic()
        left = self._warmup_until - now
        if self._settled_at is not None:
            left = min(left, self._settled_at + WARMUP_SETTLE_SECONDS - now)
        return max(0, round(left))

    @property
    def warming_up(self) -> bool:
        """Whether entity states may still be missing because Home Assistant is starting."""
        return self._booting or self.warmup_seconds_left > 0

    async def async_scan(self, record: bool = True, reason: str = "other") -> dict[str, Any]:
        """Scan registries and states. Concurrent callers share serialized work.

        ``record`` False is a scan that follows an outage: it is no point of the history.
        ``reason`` says what asked for it; it only goes to the debug log.
        """
        async with self._lock:
            self._scan_reason = reason
            self.status.update(running=True, phase="registries", progress=5, last_error=None)
            async_dispatcher_send(self.hass, SIGNAL_SCAN_STARTED)
            began = time.monotonic()
            self.health.started(datetime.now(UTC))
            try:
                # Decided before the states are read: a scan that began during the warm-up stays
                # preliminary even if the warm-up ends while it runs.
                preliminary = self.warming_up
                decided = self._marks_generation
                snapshot = await self._async_build_snapshot(preliminary)
                self._details = _split_details(snapshot["objects"])
                self._snapshot = snapshot
                if self._marks_generation != decided:
                    # A decision or a note came in while the snapshot was built: the old snapshot
                    # took it, the new one was built from the lists as they were before.
                    self._refresh_marks()
                if not preliminary:
                    self._sync_issues(snapshot)
                    async_announce(self.hass, self.notify.new(snapshot["findings"]))
                    if record:
                        self.history.record(snapshot)
                    self.entry_states.record(
                        {
                            e.entry_id: getattr(e.state, "value", str(e.state))
                            for e in self.hass.config_entries.async_entries()
                        },
                        datetime.now(UTC),
                        cast(
                            dict[str, int],
                            {
                                e.entry_id: getattr(e, "_tries", None)
                                for e in self.hass.config_entries.async_entries()
                            },
                        ),
                    )
                    self.events.observe_checks(
                        "services",
                        service_checks(
                            {
                                e.entry_id: getattr(e.state, "value", str(e.state))
                                for e in self.hass.config_entries.async_entries()
                            }
                        ),
                        datetime.now(UTC),
                    )
                    if record:
                        await self._observe_policies(snapshot)
                    await self._observe_goals(snapshot)
                    try:
                        await self.auto_pause.check(datetime.now(UTC))
                    except Exception:  # a failing pause must not fail the scan
                        _LOGGER.warning("Auto-pause check failed", exc_info=True)
                    await self._observe_versions(snapshot)
                    self._observe_watch(snapshot)
                    snapshot["meta"]["view_counts"] = await view_counts(self, self.hass, snapshot)
                    if followup.check(
                        self.journal.plans, snapshot, datetime.now(UTC), self.runs.errors_since
                    ):
                        self.journal.save()
                    snapshot["regressions"] = followup.regressions(
                        self.journal.plans, datetime.now(UTC)
                    )
                    snapshot["criteria_alerts"] = self.criteria.alerts(dt_util.now().date())
                    self.hass.async_create_background_task(
                        self._announce(snapshot), "HA Housekeeper events"
                    )
                    if self._battery_forecast_due():
                        self.hass.async_create_background_task(
                            self.async_refresh_battery_forecast(snapshot),
                            "HA Housekeeper battery forecast",
                        )
                self.last_scan_seconds = time.monotonic() - began
                self.health.succeeded(datetime.now(UTC), self.last_scan_seconds, preliminary)
                if not preliminary:
                    self.outage_scans.after_scan(snapshot)
                self.monitor.refresh(snapshot, self.health_report(), new_scan=not preliminary)
                # Not running any more before the signal goes out: the button reads it then.
                self.status.update(running=False, phase="complete", progress=100)
                self.async_check_health()
                self._last_scan_end = time.monotonic()
                return snapshot
            except (Exception, asyncio.CancelledError) as err:
                # A scan cut off from outside (a command that timed out, an unload) ends like a failed
                # one, or "running" stays set and every later request is turned away as "join".
                # The traceback only at debug level: it names the line, which the error text lacks.
                _LOGGER.debug(
                    "The scan failed in phase %s", self.status.get("phase"), exc_info=True
                )
                self.health.failed(datetime.now(UTC), str(self.status.get("phase")), err)
                self.status.update(
                    running=False,
                    phase="failed",
                    last_error=f"{type(err).__name__}: {err}",
                )
                self.async_check_health()
                raise

    async def async_shutdown(self) -> None:
        """End a scan the service started and write what the stores still hold back.

        A reload makes a new scanner that reads the files again. The stores save with a delay of up
        to minutes, so without this the new one starts from the older file, and the old one's
        late write or the new one's next save puts the old state back (the AI access switched
        off a moment ago is on again).
        """
        task = self._scan_task
        if task is not None and not task.done():
            task.cancel()
            with contextlib.suppress(asyncio.CancelledError, Exception):
                await task
        for name in STORE_NAMES:
            owner = getattr(self, name, None)
            store = getattr(owner, "_store", None) or getattr(owner, "store", None)
            write = getattr(store, "_async_handle_write_data", None)  # writes only what is pending
            if write is None:
                continue
            try:
                await write()
            except Exception:
                _LOGGER.exception("The saved data of %s could not be written on unload", name)

    async def async_request_scan(
        self, wait: bool = False, record: bool = True, reason: str = "request"
    ) -> dict[str, Any]:
        """Start a scan for the service or the button; many requests make one scan.

        Returns how the request went (``start``, ``join``, ``recent``) and, once there is a
        snapshot, the counts of the latest one. Raises ``ScanRefused`` while a plan runs or Home
        Assistant boots. With ``wait`` it returns after the scan has ended.
        """
        task = self._scan_task if self._scan_task and not self._scan_task.done() else None
        decision = scan_request(
            running=bool(self.status["running"]) or task is not None,
            cleanup_busy=self.cleanup.running or self.paused,
            warming_up=self.warming_up,
            since_last=None
            if self._last_scan_end is None
            else time.monotonic() - self._last_scan_end,
        )
        if decision == "start":
            task = self._scan_task = self.hass.async_create_background_task(
                self._requested_scan(record, reason), "HA Housekeeper requested scan"
            )
        if wait and decision != "recent":
            if task is not None:
                await asyncio.shield(task)
            else:  # the panel's scan is running: wait for its lock
                async with self._lock:
                    pass
        return self.scan_summary(decision)

    async def _requested_scan(self, record: bool = True, reason: str = "request") -> None:
        try:
            await self.async_scan(record, reason)
        except Exception as err:  # the status and the scan health keep the reason
            _LOGGER.warning("The requested scan failed: %s", type(err).__name__)

    def scan_summary(self, decision: str) -> dict[str, Any]:
        """How a requested scan went and the counts of the latest snapshot; no names, no texts."""
        result: dict[str, Any] = {"status": decision}
        snapshot = self._snapshot
        if snapshot is not None:
            active = [f for f in snapshot["findings"] if not f.get("ignored")]
            result.update(
                findings=len(active),
                high=sum(1 for f in active if f.get("urgency") == "now" and not f.get("watching")),
                scanned_at=snapshot["meta"]["scanned_at"],
                preliminary=bool(snapshot["meta"].get("preliminary")),
            )
        return result

    async def _observe_policies(self, snapshot: dict[str, Any]) -> None:
        """Compare what the rules find with the last scan, and tell about new violations if wanted."""
        meta = snapshot["meta"]
        if not self.policies.enabled and not self.policy_watch.rules:
            return
        complete = picture_complete(set(meta["unchecked"]), meta["coverage"])
        now = datetime.now(UTC)
        try:
            rules = (await evaluated(self.hass, snapshot, self))["rules"]
            fresh = self.policy_watch.observe(
                rules, self.policies, self.low_battery_percent, self.version, now, complete
            )
            if self.policy_watch.notify:
                announce_violations(self.hass, fresh)
        except Exception:  # the rules must never fail a scan
            _LOGGER.warning("The rules could not be compared with the last scan", exc_info=True)

    async def _observe_goals(self, snapshot: dict[str, Any]) -> None:
        """Write down when a goal of the person is met or missed.

        The backup goals read the last report the central log made; a scan asks no backup target itself.
        """
        try:
            now = datetime.now(UTC)
            stand = await goal_stand(self.hass, self, snapshot, self.attest.recent_report(now), now)
            checks = goal_checks(stand)
            self.events.observe_checks("goals", checks, now)
            self.events.forget_checks("goals", goals_in_use(stand))
        except Exception:  # noqa: BLE001 - the log must never fail a scan
            _LOGGER.debug("The goals could not be written to the central log", exc_info=True)

    def health_report(self) -> dict[str, Any]:
        """The scan health as the panel and the sensor read it."""
        return self.health.report(datetime.now(UTC), self.scan_interval_hours)

    def _sync_issues(self, snapshot: dict[str, Any]) -> None:
        async_sync_issues(self.hass, snapshot["findings"])
        async_sync_statistics_issue(
            self.hass, sum(1 for o in snapshot.get("orphaned_statistics", []) if o.get("settled"))
        )

    @callback
    def sync_hints(self) -> None:
        """Bring every repair hint in line with the switches, without waiting for the next scan."""
        if self._snapshot is not None and not self.warming_up:
            self._sync_issues(self._snapshot)
        async_sync_scan_issue(self.hass, self.health_report())
        async_sync_database_issue(self.hass, self.events.integrity)
        async_sync_backup_issue(self.hass, self.backup_report)

    def async_check_health(self) -> None:
        """Raise or clear the repair hint for a scan that keeps failing, and tell the sensor."""
        report = self.health_report()
        async_sync_scan_issue(self.hass, report)
        async_sync_database_issue(self.hass, self.events.integrity)
        self.monitor.refresh(self._snapshot, report, new_scan=False)
        # The sensors read everything again on an announcement: only when this hour changed something.
        seen = (
            report["state"],
            report["last_success_at"],
            report["consecutive_failures"],
            repr(self.events.integrity),
            tuple((r["id"], r["state"]) for r in self.monitor.results),
        )
        if seen != self._health_seen:
            self._health_seen = seen
            self.announce_changes()

    def _battery_forecast_due(self) -> bool:
        """Whether the forecast is to be read again: never read yet, or the last reading is a day old."""
        at = self.battery_forecast_at
        return not self._battery_forecast_running and (
            at is None or datetime.now(UTC) - at >= BATTERY_FORECAST_EVERY
        )

    async def async_refresh_battery_forecast(self, snapshot: dict[str, Any]) -> None:
        """Read the battery forecast and tell the sensors. A failure or a busy recorder is tried again by the next scan."""
        self._battery_forecast_running = True
        try:
            result = await battery_forecast(self.hass, self, snapshot)
        except Exception:  # noqa: BLE001 - without a forecast the card shows the levels only
            _LOGGER.debug("The battery forecast could not be read", exc_info=True)
            return
        finally:
            self._battery_forecast_running = False
        self.adopt_battery_forecast(result)

    def _low_batteries(self, entities: list[dict[str, Any]]) -> dict[str, Any]:
        """The weak batteries: by percent or flag, and those in volts the forecast calls low (the panel counts the same)."""
        by_id = {o["object_id"]: o for o in entities}
        volts = [
            e
            for e in self._low_volt_ids
            if e in by_id and by_id[e].get("status") == "active" and not battery_excluded(by_id[e])
        ]
        weak = {*low_battery_ids(entities, self.low_battery_percent), *volts}
        return {"low_batteries": len(weak), "low_voltage_ids": sorted(volts)}

    def adopt_battery_forecast(self, result: dict[str, Any]) -> None:
        """Take a forecast that was read, by the daily run or by the panel, as the one the card shows.

        One that could not be read (busy, no recorder) is not taken: the stamp would hold the card
        back for a day. It is dated as it was read, which can be earlier than now.
        """
        if result.get("busy") or not result.get("available"):
            return
        read = result.get("computed_at")
        try:
            at = datetime.fromisoformat(read) if isinstance(read, str) else None
        except ValueError:
            at = None
        self.battery_forecast = result
        self.battery_forecast_at = at if at is not None and at.tzinfo else datetime.now(UTC)
        rows = (result.get("voltage") or {}).get("rows") or []
        self._low_volt_ids = [r["entity_id"] for r in rows if r.get("state") == "low"]
        snapshot = self._snapshot
        if snapshot:  # the count of weak batteries follows the forecast
            entities = [o for o in snapshot["objects"] if o["object_type"] == "entity"]
            snapshot["meta"].update(self._low_batteries(entities))
        self.announce_changes()

    def check_battery_forecast(self) -> None:
        """Read the forecast when it is a day old, whether or not a scan comes: scans can be far apart or off."""
        snapshot = self._snapshot
        if (
            snapshot is None
            or snapshot["meta"].get("preliminary")
            or not self._battery_forecast_due()
        ):
            return
        self.hass.async_create_background_task(
            self.async_refresh_battery_forecast(snapshot), "HA Housekeeper battery forecast"
        )

    async def _announce(self, snapshot: dict[str, Any]) -> None:
        """Fire the events for situations that are new since the last scan."""
        backup = None
        try:
            async with asyncio.timeout(20):
                backup = await backup_health(self.hass, self.attest, self.journal.plans)
        except Exception:  # noqa: BLE001 - without the backup report only that event is skipped
            backup = None
        if backup is not None:
            self.backup_report = backup
        async_sync_backup_issue(self.hass, self.backup_report)
        try:
            found = situations(
                snapshot,
                self.journal.plans,
                backup,
                datetime.now(UTC),
                snapshot.get("reminders"),
            )
            # Unknown is not "overdue", and a missing report must not end that situation either.
            unknown = ("backup:",) if backup is None else ()
            signal_fire(self.hass, self.signals.fresh(found, unknown))
        except Exception:  # noqa: BLE001 - events never break a scan
            _LOGGER.debug("Events failed", exc_info=True)

    async def _system_versions(self) -> dict[str, str]:
        """OS and Supervisor versions; empty where there is no Supervisor or it does not answer."""
        found: dict[str, str] = {}
        for key, path in (("os", "/os/info"), ("supervisor", "/supervisor/info")):
            info = await supervisor_get(self.hass, path, timeout=10)
            version = info.get("version") if isinstance(info, dict) else None
            if isinstance(version, str) and version:
                found[key] = version
        return found

    async def _observe_versions(self, snapshot: dict[str, Any]) -> None:
        custom = {
            item["domain"]: item["integration_version"]
            for item in snapshot["objects"]
            if item["object_type"] == "config_entry" and item.get("integration_version")
        }
        now = datetime.now(UTC)
        found = self.events.observe(HA_VERSION, custom, now, await self._system_versions())
        found = [
            e for e in found if e["kind"] in WATCH_KINDS
        ]  # integrations run on the usual findings
        if found and self.watch_hours > 0:
            # The restart is the moment of the update; the scan that notices it comes minutes later.
            # A Supervisor update does not restart Core: the last start says nothing about it.
            restarts = any(e["kind"] in ("ha_version", "os_version") for e in found)
            started = (
                self.events.last_start(now, timedelta(hours=24)) if restarts else None
            ) or now
            triggers = [{k: v for k, v in e.items() if k != "at"} for e in found]
            self.watch.start(
                started, now, self.watch_hours, triggers, make_before(self.history.previous)
            )

    def _observe_watch(self, snapshot: dict[str, Any]) -> None:
        """A scan after an update is a sample of the watch, once the restart has calmed down."""
        self.watch.sample(snapshot, datetime.now(UTC), self.watch_marked(snapshot))
        snapshot["meta"]["watch"] = self.watch_summary()

    def watch_marked(self, snapshot: dict[str, Any] | None = None) -> frozenset[str]:
        """Objects marked as expected (offline on purpose and the like); they do not count as new outages."""
        snapshot = snapshot or self._snapshot or {}
        return marked_keys(snapshot.get("objects") or [])

    def watch_summary(self) -> dict[str, Any] | None:
        """The open watch in short, for the band in the panel header; None when none is open."""
        watch = self.watch.active()
        if watch is None:
            return None
        result = evaluate(watch, self.watch_marked())
        return {
            "id": watch["id"],
            "started_at": watch["started_at"],
            "until": watch["until"],
            "triggers": watch["triggers"],
            "samples": len(watch["samples"]),
            "new": len(result["new"]) + len(result["new_findings"]) + len(result["new_repairs"]),
        }

    def end_watch(self) -> bool:
        """Close the open watch before its time; the band in the panel header goes with it."""
        ended = self.watch.end(datetime.now(UTC))
        if ended and self._snapshot is not None:
            self._snapshot["meta"]["watch"] = None
        if ended:
            self.announce_changes()  # the card after the update follows
        return ended

    async def async_update_changed(self, old: Any, new: Any) -> None:
        """An install of Home Assistant, the OS or the Supervisor began: scan now, so that the watch
        after it compares with the state of this moment and not with the last scheduled scan.

        When the scan is refused (a plan runs, the start is on) or comes too late, the last stored scan stays
        the state before the restart.
        """

        def installing(state: Any) -> bool:
            return state is not None and bool(state.attributes.get("in_progress"))

        if self.watch_hours <= 0 or not installing(new) or installing(old):
            return
        try:
            await self.async_request_scan(reason="update_watch")
        except ScanRefused:
            return

    async def async_check_reauth(self) -> None:
        """Ask for a scan when the entries that wait for a new login are not those of the last scan.

        Home Assistant has no hook for a flow that starts or ends, so this is a cheap look at its open
        flows. At most one scan a minute comes of it, and only when the set has changed.
        """
        if self._reauth_seen is None or reauth_entry_ids(self.hass) == self._reauth_seen:
            return
        if time.monotonic() - self._reauth_asked < REAUTH_SCAN_GAP:
            return
        self._reauth_asked = time.monotonic()
        try:
            await self.async_request_scan(reason="reauth")
        except ScanRefused:  # a plan or the start is in the way: the next look asks again
            return

    async def async_watch_tick(self) -> None:
        """Ask for the next scan of an open watch when it is due; it is judged at its end."""
        watch = self.watch.active()
        if watch is None or self.watch.expire(datetime.now(UTC)):
            return
        due = next_due(watch)
        if due is None or due > datetime.now(UTC) or self.watch_hours <= 0:
            return
        try:
            await self.async_request_scan(reason="watch")
        except ScanRefused:  # a plan or the start is in the way: the next tick asks again
            return

    @property
    def snapshot(self) -> dict[str, Any] | None:
        """Return the latest snapshot without triggering a scan."""
        return self._snapshot

    def patch_snapshot(self, **sections: Any) -> None:
        """Put fresh views (the notes, the reminders) into the cached snapshot, when there is one."""
        if self._snapshot is not None:
            self._snapshot.update(sections)

    def patch_meta(self, **fields: Any) -> None:
        """Put fresh facts (the protection mode) into the meta of the cached snapshot, when there is one."""
        if self._snapshot is not None:
            self._snapshot["meta"].update(fields)

    async def async_get_snapshot(self) -> dict[str, Any]:
        """Return the latest snapshot, scanning on first access.

        Callers that come while the first scan runs wait for it and take its snapshot, each one
        does not scan again (many panel commands ask at once when it opens during the start).
        """
        if self._snapshot is None:
            async with self._first_scan_lock:
                if self._snapshot is None:
                    return await self.async_scan()
        return cast(dict[str, Any], self._snapshot)

    async def persons_report(self, snapshot: dict[str, Any] | None = None) -> dict[str, Any]:
        """Persons with account, phones and trackers, judged with the limits of the rules for silent
        phones, accounts and tokens."""
        limits = self.policies.limits
        return await persons_report(
            self.hass,
            snapshot or self._snapshot,
            self._viewers,
            limits["companion_silent"],
            limits["user_inactive"],
            limits["user_old_tokens"],
        )

    def get_details(self, object_type: str, object_id: str) -> dict[str, Any] | None:
        """Return bulky fields of one object from the latest snapshot."""
        if self._snapshot is None:
            return None
        key = f"{object_type}:{object_id}"
        if key in self._details:
            return self._details[key]
        known = any(
            f"{item['object_type']}:{item['object_id']}" == key
            for item in self._snapshot["objects"]
        )
        return {} if known else None

    async def _mark_yaml_homes(
        self, findings: list[dict[str, Any]], automations: list[dict[str, Any]]
    ) -> None:
        """Say on each finding of a lone missing call whether its automation sits where a plan can delete it."""
        lone = [
            f
            for f in findings
            if f.get("rule_id") == "automation.missing_service"
            and (f.get("evidence") or [{}])[0].get("only_step")
        ]
        if not lone:
            return
        refs = {
            a["object_id"]: str(a["automation_id"]) for a in automations if a.get("automation_id")
        }
        found = await deletable_ids(self.hass, set(refs.values()))
        for finding in lone:
            finding["evidence"][0]["in_yaml"] = refs.get(finding["object_id"]) in found

    async def _async_build_snapshot(self, preliminary: bool = False) -> dict[str, Any]:
        # Seconds per phase, in the snapshot and the debug log: the scan runs in the event loop,
        # so a slow phase on a large installation shows here first.
        timing: dict[str, float] = {}
        detail: dict[str, float] = {}  # finer steps, for the debug log only
        self._unchecked = set()
        self.scan_coverage.reset()
        mark = time.monotonic()

        def lap(phase: str) -> None:
            nonlocal mark
            now = time.monotonic()
            timing[phase] = round(now - mark, 3)
            mark = now

        step_mark = time.monotonic()

        def step(name: str) -> None:
            nonlocal step_mark
            now = time.monotonic()
            detail[name] = round(now - step_mark, 3)
            step_mark = now

        entity_registry = er.async_get(self.hass)
        device_registry = dr.async_get(self.hass)
        area_registry = ar.async_get(self.hass)
        floor_registry = fr.async_get(self.hass)
        label_registry = lr.async_get(self.hass)
        config_entries = self.hass.config_entries.async_entries()
        config_entries_by_id = {entry.entry_id: entry for entry in config_entries}
        main_devices = _registry_entries(device_registry.devices)
        child_devices = _registry_entries(getattr(device_registry, "child_devices", ()))
        device_entries = [*main_devices, *child_devices]
        devices_by_id = {device.id: device for device in device_entries}
        # Entities may still name a pre-migration composite device ID that the registry resolves
        # on demand; such a device exists and must not make its entities look orphaned.
        for entry in _registry_entries(entity_registry.entities):
            if (
                entry.device_id
                and entry.device_id not in devices_by_id
                and (resolved := device_registry.async_get(entry.device_id)) is not None
            ):
                devices_by_id[entry.device_id] = resolved
        observed_at = datetime.now(UTC)

        entities = []
        for number, entry in enumerate(_registry_entries(entity_registry.entities)):
            entities.append(
                _entity_item(
                    entry,
                    self.hass.states.get(entry.entity_id),
                    config_entries_by_id,
                    devices_by_id,
                    self.hass.config.components,
                )
            )
            if number % YIELD_EVERY == YIELD_EVERY - 1:
                await asyncio.sleep(0)  # let the loop breathe on weak hardware
        lap("entities")
        self.status.update(phase="devices", progress=30)
        await asyncio.sleep(0)

        entity_counts = Counter(item["device_id"] for item in entities if item["device_id"])
        devices = [_device_item(device, entity_counts[device.id]) for device in device_entries]
        for number, (item, device) in enumerate(zip(devices, device_entries, strict=True)):
            # Tells the panel whether a removal asks the integration or has to be forced.
            item["removal_supported"] = device_support(self.hass, device)["removal_supported"]
            if number % YIELD_EVERY == YIELD_EVERY - 1:
                await asyncio.sleep(0)
        areas = [_area_item(area) for area in _registry_entries(area_registry.areas)]
        floors = [_floor_item(floor) for floor in _registry_entries(floor_registry.floors)]
        labels = [_label_item(label) for label in _registry_entries(label_registry.labels)]
        entities_per_entry = Counter(item["config_entry_id"] for item in entities)
        devices_per_entry = Counter(
            entry_id for device in device_entries for entry_id in _device_config_entry_ids(device)
        )
        described = await async_get_integrations(
            self.hass, {entry.domain for entry in config_entries}
        )
        reauth = reauth_entry_ids(self.hass)
        self._reauth_seen = reauth
        integrations = [
            _config_entry_item(
                entry,
                described.get(entry.domain)
                if not isinstance(described.get(entry.domain), BaseException)
                else None,
                entities_per_entry[entry.entry_id],
                devices_per_entry[entry.entry_id],
                entry.entry_id in reauth,
            )
            for entry in config_entries
        ]

        hacs = hacs_by_domain(self.hass)
        if hacs is not None:
            for item in integrations:
                if item["custom"] and item["domain"] in hacs:
                    item["hacs"] = hacs[item["domain"]]
        custom_found = await custom_installed(self.hass, hacs)
        apps = await _app_inventory(self.hass, self._unchecked)
        self.scan_coverage.checked("registry")
        if not has_supervisor(self.hass):
            self.scan_coverage.absent("apps", "no_supervisor")
        elif "app" in self._unchecked:
            self.scan_coverage.skipped("apps", "not_reachable")
        else:
            self.scan_coverage.checked("apps")

        lap("devices")
        self.status.update(phase="automations", progress=60)
        await asyncio.sleep(0)
        # One view of what exists for the whole reference analysis of this scan.
        existing_objects = self._existing_objects()
        automations, automation_edges, automation_findings = self._automation_inventory(
            existing_objects
        )
        lap("automations")
        self._dashboard_configs: dict[str, Any] = {}
        dashboards, dashboard_edges, dashboard_findings = await self._dashboard_inventory(
            existing_objects
        )
        self._viewers = [
            (ident, view, users)
            for ident, config in self._dashboard_configs.items()
            for view, users in viewer_groups(config)
        ]
        dashboard_count = len(dashboards)
        energy, energy_edges = await self._energy_inventory(existing_objects)
        self.scan_coverage.checked("automations")
        blueprint_files = await self._blueprint_files()
        dashboards.extend(energy)
        dashboard_edges.extend(energy_edges)
        lap("dashboards")
        step("read_sources")
        helper_edges, helper_findings = self._helper_inventory(
            existing_objects, observed_at, preliminary
        )
        if not preliminary:
            helper_findings.extend(await self._template_attribute_findings())
        group_edges, group_findings = self._group_inventory(existing_objects)
        person_edges, person_findings = await self._person_inventory(
            existing_objects["entity"], observed_at, preliminary
        )
        if not preliminary:
            mark_moved(
                chain(
                    automation_findings,
                    dashboard_findings,
                    helper_findings,
                    group_findings,
                    person_findings,
                ),
                MovedEntities(
                    er.async_get(self.hass).entities.values(), existing_objects["entity"]
                ),
                self._deleted_entities(),
            )
        step("helpers_groups")
        known_automation_ids = {item["object_id"] for item in automations}
        automations.extend(
            _fallback_automation_item(state)
            for state in self.hass.states.async_all("automation")
            if state.entity_id not in known_automation_ids
        )

        if not preliminary:
            self.config_changes.update(
                {
                    f"{item['object_type']}.{item['object_id']}": fingerprint(item)
                    for item in automations
                    if item["object_type"] in ("automation", "script")
                    and item.get("source") != "state_fallback"
                },
                observed_at,
            )
        # One update for everything: anything missing from it would be forgotten.
        tracked = (
            [("entity", item) for item in entities]
            + [("automation", item) for item in automations]
            + [("app", item) for item in apps]
            + [("config_entry", item) for item in integrations]
        )
        if not preliminary:
            at_start: frozenset[str] = frozenset()
            if self._after_boot:
                at_start = _down_at_start(
                    entities,
                    {
                        entry.entry_id
                        for entry in self.hass.config_entries.async_entries()
                        if entry.state is ConfigEntryState.LOADED
                    },
                )
            # An extra period per entity not provided: it survives restarts, which renew the
            # placeholder, and ends as soon as the integration provides the entity again.
            await self.observations.async_update(
                {f"{kind}:{item['object_id']}": _observed_as(item) for kind, item in tracked}
                | {
                    f"{NOT_PROVIDED_KEY}{item['object_id']}": "not_provided"
                    for item in entities
                    if item["reason"] == "not_provided"
                },
                observed_at,
                at_start,
            )
            self._after_boot = False
        step("observations_update")
        for kind, item in tracked:
            item["status_since"] = self.observations.since(
                f"{kind}:{item['object_id']}", _observed_as(item)
            )
            if kind == "config_entry":
                item["status_since"] = self.auto_pause.outage_start(
                    item["object_id"], item["status"], item["status_since"]
                )
            if kind == "entity" and item["status"] in ("unavailable", "unknown"):
                item["status_since"], item["status_since_source"] = outage_start(
                    item["status_since"], item.get("last_changed")
                )
                item["had_value"] = self.observations.had_value(f"{kind}:{item['object_id']}")
                item["returns"] = self.observations.returns(f"{kind}:{item['object_id']}")
            if kind == "entity" and _observed_as(item) in ("unavailable", "unknown"):
                key = f"{kind}:{item['object_id']}"
                item["down_since_start"] = self.observations.began_at_start(key)
                item["start_back"] = self.observations.start_back(key)
            if kind == "entity" and item["reason"] == "not_provided":
                item["not_provided_settled"] = _not_provided_settled(
                    self.observations.since(
                        f"{NOT_PROVIDED_KEY}{item['object_id']}", "not_provided"
                    ),
                    observed_at,
                )
        await self._add_history_returns(entities)
        step("history_returns")
        if not preliminary:
            self.stale.observe(
                entities,
                observed_at,
                self._started,
                self._started + timedelta(seconds=WARMUP_SECONDS),
                self.stale_hours,
            )
        self.stale.annotate(entities, observed_at, self.stale_hours)
        mqtt_heard = read_mqtt(self.hass, entities, observed_at)
        if not preliminary:
            self.mqtt_silent.observe(
                mqtt_heard, {d["object_id"] for d in devices}, observed_at, self._started
            )
        self.mqtt_silent.annotate(mqtt_heard, devices, observed_at, self.mqtt_silent_days)
        step("status_since_stale")
        statistics = await self._statistics()
        step("statistics_list")
        statistic_ids = {item["statistic_id"] for item in statistics}
        for item in entities:
            item["has_statistics"] = item["object_id"] in statistic_ids
        statistic_issues = statistic_continuity(statistics, entities)
        mark_duplicates(entities)
        step("statistics_continuity_duplicates")
        lap("tracking")

        app_links = app_edges(config_entries, apps, *_own_services(self.hass))
        edges = (
            _structure_edges(entities, devices, areas)
            + automation_edges
            + dashboard_edges
            + helper_edges
            + group_edges
            + person_edges
            + app_links
        )
        objects = (
            entities
            + devices
            + integrations
            + apps
            + areas
            + floors
            + labels
            + automations
            + dashboards
        )
        registry = er.async_get(self.hass)
        for (
            item
        ) in automations:  # automations, scripts and scenes carry their labels on their entity
            if item["object_type"] in ("automation", "script", "scene") and "labels" not in item:
                entry = registry.async_get(item["object_id"])
                item["labels"] = sorted(entry.labels) if entry is not None else []
        entity_by_id = {e["object_id"]: e for e in entities}
        for item in automations:  # what the registry knows of the entity behind it, to show as one
            twin = entity_by_id.get(item["object_id"])
            if twin is not None and item["object_type"] in ("automation", "script", "scene"):
                item["unique_id"] = twin["unique_id"]
                item["platform"] = twin["platform"]
                item["entity_status"] = twin["status"]
                item["entity_reason"] = twin["reason"]
        # An integration that is not loaded takes its actions with it: that outage is the cause.
        unloaded_domains = {
            entry.domain
            for entry in config_entries
            if entry.disabled_by is None
            and entry.source != "ignore"
            and _enum(entry.state) != "loaded"
        }
        action_findings = (
            []
            if preliminary
            else self._dashboard_action_findings(dashboards, dashboard_findings, unloaded_domains)
        )
        # While Home Assistant starts, integrations may still add their cards.
        card_findings = [] if preliminary else await self._card_findings(dashboards)
        # The helpers are there only once Home Assistant has started.
        choice_findings = (
            []
            if preliminary
            else missing_view_findings(self._dashboard_configs)
            + missing_option_findings(
                automations,
                {
                    state.entity_id: state.attributes["options"]
                    for state in self.hass.states.async_all("input_select")
                    if isinstance(state.attributes.get("options"), list)
                },
            )
        )
        loose_findings: list[dict[str, Any]] = []
        if not preliminary:
            found_objects, loose_findings = await self._loose_references(existing_objects["entity"])
            objects += found_objects
        windows = self._counts_from()
        _count_from_windows(entities, windows)
        findings = (
            _entity_findings(entities, observed_at, self.outage_levels)
            + duplicate_findings(
                entities,
                lambda item: _reaches_info(item, observed_at, self.outage_levels),
            )
            + ([] if preliminary else self.stale.findings(entities, observed_at, self.stale_hours))
            + automation_hygiene_findings(automations, observed_at, self.unused_automation_days)
            + automation_findings
            + (
                []
                if preliminary
                else self.criteria.findings(
                    observed_at.date(),
                    {a["object_id"] for a in automations},
                    self.config_changes.changed_days(),
                )
            )
            + (
                []
                if preliminary
                else run_findings(
                    self.runs.items,
                    automations,
                    observed_at,
                    self.config_changes.changed_days(),
                )
            )
            + dashboard_findings
            + helper_findings
            + group_findings
            + person_findings
            + stopped_app_findings(apps, integrations, app_links, observed_at, self.outage_levels)
            + ([] if preliminary else missing_blueprint_findings(automations, blueprint_files))
            + (
                []
                if preliminary
                else missing_service_findings(
                    automations,
                    self.hass.services.has_service,
                    unloaded_domains,
                    self._template_options(),
                )
            )
            + action_findings
            + card_findings
            + choice_findings
            + loose_findings
            + _config_entry_findings(
                integrations,
                observed_at,
                self.outage_levels,
                {
                    key.split(":", 1)[1]: counted
                    for key, counted in windows.items()
                    if key.startswith("config_entry:")
                },
                self.auto_pause.outage_starts(),
            )
        )
        findings += device_down_findings(
            entities, devices, findings, observed_at, self.outage_levels
        )
        if not preliminary:
            findings = self._with_silent_mqtt(findings, devices, entities, observed_at)
        for finding in findings:
            evidence = (finding.get("evidence") or [{}])[0]
            if evidence.get("kind") == "paused" and (
                self.auto_pause.paused.get(finding["object_id"]) or {}
            ).get("exhausted"):
                evidence["exhausted"] = True
        self._links = linked_devices(devices)
        for device in devices:
            device["linked"] = self._links.get(device["object_id"], [])
        self._note_present_devices()
        findings += not_seen_findings(devices, self.marks.items, observed_at)
        step("findings")

        quarantine = quarantine_entries(self.journal.plans, [*entities, *devices])
        recurring = recurring_devices(
            self.journal.plans,
            [
                (
                    device.id,
                    device.name_by_user or device.name or device.id,
                    {*map(tuple, device.identifiers), *map(tuple, device.connections)},
                )
                for device in main_devices
            ],
        )
        orphaned_statistics = orphan_statistics(
            statistics,
            existing_objects["entity"],
            {edge["target"][7:] for edge in energy_edges},
        )
        orphaned_statistics = await self._settled_orphan_statistics(
            orphaned_statistics, preliminary, observed_at
        )

        step("quarantine_orphans")
        entity_registry_entries = er.async_get(self.hass)
        for finding in findings:
            finding["key"] = finding_key(finding)
            self.ignored.carry_over(finding["key"])
            if older := older_decision(finding):
                self.ignored.take_over(finding["key"], older)
            self._mark_ignored(finding, entity_registry_entries)
        step("mark_ignored")
        covered = self._apply_marks(objects, findings)
        step("apply_marks")
        # A preliminary scan misses findings: a mark must not read that as "back".
        if "app" in self._unchecked:  # no answer from Supervisor is no sign of a running app
            covered |= {key for key in self.marks.items if key.startswith("app:")}
        ended = [] if preliminary else self.marks.settle(covered, datetime.now(UTC))
        if ended:
            for key in ended:  # a mark that ended by itself leaves a line, like one you took away
                self.activity.record("mark", "auto_cleared", datetime.now(UTC), key=key)
            self._apply_marks(objects, findings)
        step("marks_settle")
        await self._mark_yaml_homes(findings, automations)
        blocked = blocked_automation_findings(automations, findings)
        blocked += dead_effect_findings(automations, findings)
        idle = stuck_by_outage(automations, findings)
        findings[:] = [
            f
            for f in findings
            if f["rule_id"] not in ("automation.never_triggered", "automation.stale")
            or f["object_id"] not in idle
        ]
        step("blocked_dead_effect")
        for finding in blocked:
            finding["key"] = finding_key(finding)
            self._mark_ignored(finding, entity_registry_entries)
        findings.extend(blocked)
        step("mark_ignored_blocked")
        # A preliminary scan misses findings: it says nothing about what is away.
        if not preliminary:
            found, seen_at = {f["key"] for f in findings}, datetime.now(UTC)
            self.ignored.note_seen(found, seen_at)
            self.ignored.drop_spent(
                found,
                seen_at,
                partial(
                    not_looked,
                    unchecked=self._unchecked,
                    report=self.scan_coverage.report(),
                    idle=idle,
                    open_cards=self._open_cards,
                ),
            )
        # A blocked or dead automation may be switched off by a plan, though its entity is "working".
        stuck = {
            f["object_id"]
            for f in blocked
            if f["rule_id"]
            in ("automation.blocked", "automation.dead_condition", "automation.dead_actions")
            and not f.get("ignored")
        }
        # An automation nothing has triggered for long can be switched off by a plan too: the careful step before deleting it.
        unused = {
            f["object_id"]
            for f in findings
            if f["rule_id"] in ("automation.never_triggered", "automation.stale")
            and not f.get("ignored")
        }
        # So can an automation that calls an action that is gone: the careful step beside deleting it.
        broken = {
            f["object_id"]
            for f in findings
            if f["rule_id"] == "automation.missing_service" and not f.get("ignored")
        }
        for item in entities:
            if item["object_id"] in stuck:
                item["blocked_automation"] = True
            if item["object_id"] in unused:
                item["unused_automation"] = True
            if item["object_id"] in broken:
                item["broken_automation"] = True
        step("note_seen_stuck")
        apply_battery_kinds(objects, self.batteries.kinds)
        apply_topics(findings)
        # A voice assistant that may use an entity is a use of it: it counts as seen, like a dashboard.
        reach = voice_reach(self.hass, [o["object_id"] for o in entities])
        for item in entities:
            item.pop("exposed_to", None)
            if item["object_id"] in reach:
                item["exposed_to"] = reach[item["object_id"]]
        apply_impact(objects, edges, findings)
        apply_urgency(objects, findings, observed_at, self.outage_levels)
        levels, present = battery_levels(objects)
        if not preliminary:
            self.observations.remember_batteries(levels, present, observed_at)
        apply_battery_hints(
            objects, findings, self.observations.last_battery, self.low_battery_percent
        )
        step("impact")
        # When each finding was first seen; a preliminary scan misses findings and forgets none.
        # A source that could not be read leaves its findings out: what is missing then is not gone.
        complete = picture_complete(self._unchecked, self.scan_coverage.report())
        if not preliminary and complete:
            self.ignored.forget((*OLDER_RULES, *REMOVED_KEYS))
            settle_exceptions(http_facts(self.hass), self.ignored)
            there = {o["object_id"] for o in objects} | set(entity_registry_entries.entities)
            there |= set(self.hass.states.async_entity_ids())
            self.ignored.tidy_policies(partial(object_known, there), datetime.now(UTC))
        if not preliminary:
            self.first_seen.update(
                {f["key"] for f in findings}, datetime.now(UTC), complete=complete
            )
        if not preliminary:
            self.work.update({f["key"] for f in findings}, datetime.now(UTC), complete=complete)
        for finding in findings:
            finding["first_seen_at"] = self.first_seen.get(finding["key"])
            self._mark_work(finding)
        logged = log_facts(self.hass)
        for item in objects:
            if item["object_type"] == "config_entry" and item.get("domain") in logged:
                item["log"] = logged[item["domain"]]
        step("first_seen_log")
        causes = apply_causes(objects, edges, findings)
        step("causes")
        if not preliminary:
            causes = self._review_decisions(objects, edges, findings, causes)
        apply_certainty(
            findings,
            causes,
            now=observed_at,
            patterns=self._outage_patterns(),
        )
        step("decisions_certainty")
        # The same flag as after a decision: the card of the first cleanup reads it, so a scan has to set it too.
        mark_quiet_outages({"findings": findings, "causes": causes})

        lap("analysis")
        self.status.update(phase="finalizing", progress=90)

        storage = await self.hass.async_add_executor_job(storage_sizes, self.hass)
        try:
            database = await database_summary(self.hass, self.events)
        except Exception:  # noqa: BLE001 - the overview works without the size of the database
            database = None
            self.scan_coverage.skipped("database", "unreadable")
        else:
            if database is None:
                self.scan_coverage.absent("database", "no_recorder")
            else:
                self.scan_coverage.checked("database")

        kinds = Counter(item["object_type"] for item in automations)
        self.scan_coverage.counts(
            "registry", entities=len(entities), devices=len(devices), areas=len(areas)
        )
        self.scan_coverage.counts(
            "automations",
            automations=kinds["automation"],
            scripts=kinds["script"],
            scenes=kinds["scene"],
        )
        self.scan_coverage.counts("dashboards", dashboards=dashboard_count)
        self.scan_coverage.counts("apps", apps=len(apps))
        self.scan_coverage.counts("statistics", statistics=len(statistics))

        registered = {item["object_id"] for item in entities}
        lap("finalizing")
        _LOGGER.debug(
            "Scan (%s) took %.2f s: %s; steps: %s",
            self._scan_reason,
            sum(timing.values()),
            timing,
            detail,
        )
        return {
            "meta": {
                "scan_timing": timing,
                "unchecked": sorted(self._unchecked),
                "repairs": repair_keys(self.hass),
                "coverage": self.scan_coverage.report(),
                "coverage_retry_minutes": RETRY_MINUTES
                if self.retry_runs < RETRY_LIMIT and retryable_gaps(self.scan_coverage.report())
                else 0,
                "storage": storage,
                "database": database,
                "scanned_at": observed_at.isoformat(),
                "state_only_entities": sorted(
                    state.entity_id
                    for state in self.hass.states.async_all()
                    if state.entity_id not in registered
                ),
                "read_only": True,
                "preliminary": preliminary,
                "warmup_seconds_left": self.warmup_seconds_left,
                "warmup_booting": self.booting,
                "warmup_pending": self.integrations_pending,
                "warmup_names": self.integrations_loading,
                "warmup_done": self.integrations_done,
                "warmup_total": self.integrations_total,
                "warmup_settling": self.warmup_settling,
                "outage_info_minutes": self.outage_info_minutes,
                "outage_low_hours": self.outage_low_hours,
                "outage_medium_hours": self.outage_medium_hours,
                "outage_high_hours": self.outage_high_hours,
                "unused_automation_days": self.unused_automation_days,
                "ignore_label": IGNORE_LABEL,
                "version": self.version,
                "notify": self.notify.enabled,
                "notify_policies": self.policy_watch.notify,
                "mcp": self.mcp.meta(),
                "protection": self.protection.mode,
                "protection_migrated": self.protection.migrated_from,
                "protection_rules": protection_rules(),
                "recorder_available": self._recorder_available,
                "orphaned_statistics": sum(1 for o in orphaned_statistics if o["settled"]),
                "orphan_stat_days": self.orphan_grace.days,
                "quarantined": len(quarantine),
                "recurring_devices": len(recurring),
                "quarantine_days": QUARANTINE_DAYS,
                "helper_domains": sorted(HELPER_DOMAINS),
                "ha_version": HA_VERSION,
                "hacs_available": hacs is not None,
                "hacs_store": store_kind(self.hass),
                "custom_installed": custom_found,
                "hacs_housekeeper": hacs.get(DOMAIN) if hacs is not None else None,
                "hacs_removed": [
                    {"id": key, **value}
                    for key, value in sorted(removed_issues(self.hass).items())
                    if not value["ignored"]
                ],
                "scan_interval_hours": self.scan_interval_hours,
                "low_battery_percent": self.low_battery_percent,
                "stale_hours": self.stale_hours,
                "mqtt_silent_days": self.mqtt_silent_days,
                "history_days": self.history.retention_days,
                "watch_hours": self.watch_hours,
                "show_in_sidebar": self.show_in_sidebar,
                "outage_scan_mode": self.outage_scan_mode,
                "refresh_recorder_views": self.refresh_recorder_views,
                "hide_comes_and_goes": self.hide_comes_and_goes,
                "watch": self.watch_summary(),
                **self._low_batteries(entities),
                "object_count": len(listed_objects(objects)),
                "status_counts": dict(Counter(item["status"] for item in listed_objects(objects))),
                "marked_status_counts": marked_status_counts(objects),
                "type_counts": dict(
                    Counter(item["object_type"] for item in listed_objects(objects))
                ),
                "vacation": self.vacation_meta(findings),
                "exception_rules": len(self.exceptions.rules),
                "exception_rules_due": self.exceptions.due_rules(datetime.now(UTC)),
            },
            "objects": objects,
            "edges": edges,
            "action_calls": action_callers(
                automations, self._dashboard_configs, self._template_options()
            ),
            "findings": findings,
            "causes": causes,
            "reminders": self.reminders.view(
                dt_util.now().date()
            ),  # the day of the person, not UTC
            "notes": self.notes.view(),
            "regressions": [],
            "criteria_alerts": [],
            "orphaned_statistics": orphaned_statistics,
            "statistic_issues": statistic_issues,
            "quarantine": quarantine,
            "recurring_devices": recurring,
        }

    def _label_hides(self, finding: dict[str, Any], registry: Any) -> bool:
        """Whether the ignore label sits on the object or on its device."""
        entry = registry.async_get(finding["object_id"])
        if entry is not None and IGNORE_LABEL in entry.labels:
            return True
        # The label on a device also hides the device's own findings and those of its entities.
        device_id = entry.device_id if entry is not None else finding["object_id"]
        device = dr.async_get(self.hass).async_get(device_id) if device_id else None
        return device is not None and IGNORE_LABEL in device.labels

    async def _add_history_returns(self, entities: list[dict[str, Any]]) -> None:
        """Count from the recorder how often a sensor without a value had one again, so the answer is there at once.

        Only an unknown or unavailable entity that is a finding already (it had a value) is looked at, and a day-old
        answer is kept, so the history is read once a day per entity at most. The counts only add to what
        Housekeeper saw itself. For an unavailable one a stretch of unavailable counts as well.
        """
        if not self.hide_comes_and_goes:
            return
        now = datetime.now(UTC)
        for status, enough in (
            ("unknown", FOLLOW_RETURNS),
            ("unavailable", FOLLOW_RETURNS_UNAVAILABLE),
        ):
            # A measurement is read only for "unknown", where it can pass for one that has a value only at times.
            wanted = [
                e
                for e in entities
                if e["status"] == status
                and e.get("device_id")
                and e.get("had_value")
                and (not e.get("state_class") or status == "unknown")
                and e.get("returns", 0) < (MEASUREMENT_RETURNS if e.get("state_class") else enough)
            ]
            # The two answers count different things, so each keeps its own.
            key = (lambda oid: oid) if status == "unknown" else (lambda oid: f"unavailable:{oid}")
            stale = [
                e["object_id"]
                for e in wanted
                if (cached := self._history_returns.get(key(e["object_id"]))) is None
                or now - cached[0] >= HISTORY_RETURNS_TTL
            ]
            if stale:
                args = (
                    self.hass,
                    stale,
                    (now - HISTORY_RETURNS_WINDOW).timestamp(),
                    self.outage_info_minutes * 60,
                )
                found = await (
                    read_returns(*args)
                    if status == "unknown"
                    else read_returns(*args, unavailable=True)
                )
                if found is not None:
                    for entity_id in stale:
                        self._history_returns[key(entity_id)] = (now, found.get(entity_id, 0))
            for e in wanted:
                cached = self._history_returns.get(key(e["object_id"]))
                if cached:
                    e["returns"] = max(e.get("returns", 0), cached[1])

    def _ignored_by(self, finding: dict[str, Any], registry: Any) -> str | None:
        """Return why a finding is hidden: by the user, or by the ignore label."""
        if self.ignored.is_ignored(finding["key"]):
            return "user"
        return "label" if self._label_hides(finding, registry) else None

    def _mark_ignored(self, finding: dict[str, Any], registry: Any) -> None:
        """Set what hides a finding, the decision behind it and whether one ran out."""
        finding["ignored_by"] = self._ignored_by(finding, registry)
        finding["ignore_rule"] = None
        finding["rule_due"] = False
        # What would hide it as well, behind the way that wins; the notes add theirs later.
        finding["also"] = []
        if finding["ignored_by"] == "user" and self._label_hides(finding, registry):
            finding["also"].append({"by": "label"})
        if (
            finding["ignored_by"] is None
            and finding.get("follows_device")
            and self.hide_comes_and_goes
        ):
            finding["ignored_by"] = "pattern"
        if finding["ignored_by"] is None:
            self._apply_exception(finding)
        elif (result := self._exception_result(finding)) and result["state"] != "due":
            finding["also"].append({"by": "rule", "rule": result["rule"].get("id")})
        finding["ignored"] = finding["ignored_by"] is not None
        info = self.ignored.info(finding["key"])
        finding["ignore_info"] = info if finding["ignored_by"] == "user" else None
        finding["resurfaced"] = not finding["ignored"] and self.ignored.is_due(finding["key"])
        due_entry = self.ignored.entry(finding["key"]) if finding["resurfaced"] else None
        finding["due_info"] = due_entry

    def _outage_patterns(self) -> dict[str, int]:
        """The hour at which the outages of an entity recur, from the reliability analysis if it was calculated.

        Nothing is queried here: only a reply kept from before is read, so without one there is no pattern.
        """
        kept = kept_reply(self.replies, reply_key(7, False), time.time(), CACHE_SECONDS)
        entities = ((kept or {}).get("unstable") or {}).get("entities") or {}
        return {
            entity_id: item["pattern_hour"]
            for entity_id, item in entities.items()
            if isinstance(item, dict) and item.get("pattern_hour") is not None
        }

    def _review_decisions(
        self,
        objects: list[dict[str, Any]],
        edges: list[dict[str, Any]],
        findings: list[dict[str, Any]],
        causes: list[dict[str, Any]],
    ) -> list[dict[str, Any]]:
        """Lift a "later" whose finding got worse; the causes, recomputed when one was lifted.

        A hidden cause is no cause, so the follow-ups are counted in a copy in which the held ones are shown.
        """
        held = {
            f["key"]: f
            for f in findings
            if f.get("ignored_by") == "user"
            and (f.get("ignore_info") or {}).get("kind") == "snooze"
        }
        if not held:
            return causes
        probe = [dict(f, ignored=False) if f["key"] in held else dict(f) for f in findings]
        followers = {
            c["finding_key"]: c["total_followers"]
            for c in apply_causes(objects, edges, probe)
            if c.get("finding_key")
        }
        lifted = self.ignored.review(
            {
                key: (f.get("impact_steady", f.get("impact", "none")), followers.get(key, 0))
                for key, f in held.items()
            },
            datetime.now(UTC),
        )
        if not lifted:
            return causes
        registry = er.async_get(self.hass)
        now = datetime.now(UTC)
        for key in lifted:
            # A follow-up can be gone right now: its decision is lifted all the same, there is nothing to mark.
            if key not in held:
                continue
            self._mark_ignored(held[key], registry)
            self.activity.record(
                "auto",
                "lifted",
                now,
                key=key,
                name=held[key].get("title") or held[key].get("object_id"),
                source="system",
            )
        return apply_causes(objects, edges, findings)

    def _exception_result(self, finding: dict[str, Any]) -> dict[str, Any] | None:
        """What the exception rules say about a finding, or None if none applies."""
        if not self.exceptions.rules:
            return None
        if finding["rule_id"].startswith("config_entry."):
            found = entry_traits(self.hass, finding["object_id"])
        else:
            kind = "entity" if "." in finding["object_id"] else "device"
            found = traits(self.hass, kind, finding["object_id"])
        if found is None:
            return None
        return verdict(
            self.exceptions.rules, found, finding, datetime.now(UTC), self.exceptions.vacation()
        )

    def _apply_exception(self, finding: dict[str, Any]) -> None:
        """Let the exception rules hide or hold back a finding, or mark it as due after a delay."""
        result = self._exception_result(finding)
        if result is None:
            return
        finding["ignore_rule"] = {
            **result["rule"],
            "until": result["until"],
            "phase": result["phase"],
        }
        if result["state"] == "due":
            finding["rule_due"] = True
        else:
            finding["ignored_by"] = "rule"

    def _mark_excepted(self, objects: list[dict[str, Any]]) -> None:
        """Flag the objects a hiding rule covers, so lists and cleanup plans leave them out."""
        vacation = self.exceptions.active()
        hiding = [
            r
            for r in self.exceptions.rules
            if r["action"] == "hide"
            and (r["scope"] == "always" or vacation)
            and not r.get("only")  # only silences "unknown": the object stays like any other
        ]
        for item in objects:
            found = traits(self.hass, item["object_type"], item["object_id"]) if hiding else None
            item["excepted"] = bool(found and any(r["enabled"] and _hits(r, found) for r in hiding))

    def vacation_meta(self, findings: list[dict[str, Any]]) -> dict[str, Any] | None:
        """What the panel shows about the vacation mode; None while no switch is chosen."""
        store = self.exceptions
        if not store.entity:
            return None
        held = [
            f
            for f in findings
            if f.get("ignored_by") == "rule"
            and (f.get("ignore_rule") or {}).get("phase") in ("vacation", "after")
        ]
        state = store.switch_state()
        after = [f for f in held if f["ignore_rule"]["phase"] == "after"]
        return {
            "entity": store.entity,
            "keyword": store.keyword,
            "active": store.active(),
            "missing": state in (None, "unavailable", "unknown"),
            "ended_at": store.ended_at.isoformat() if store.ended_at else None,
            "grace_hours": store.grace_hours,
            "held": len(held),
            # Whether anything can be held back at all: the rules that apply only in the vacation mode.
            "rules": sum(
                1 for r in store.rules if r.get("scope") == "vacation" and r.get("enabled", True)
            ),
            "after_until": max((f["ignore_rule"]["until"] for f in after), default=None),
        }

    def set_vacation(self, entity: str | None, grace_hours: int, keyword: str = "") -> str | None:
        """Choose the vacation switch, its keyword and the grace period; the failure, or None."""
        if (
            error := self.exceptions.set_vacation(entity, grace_hours, datetime.now(UTC), keyword)
        ) is not None:
            return error
        self._refresh_marks()
        if self.vacation_hook is not None:
            self.vacation_hook()
        return None

    @callback
    def vacation_changed(self) -> None:
        """The vacation switch moved: look at every finding again, without a scan."""
        if self.exceptions.sync(datetime.now(UTC)) or self.exceptions.entity:
            self._refresh_marks()

    def set_exceptions(self, rules: list[Any]) -> str | None:
        """Replace the exception rules and bring the cached snapshot up to date; the failure, or None."""
        if (error := self.exceptions.set_rules(rules, datetime.now(UTC))) is not None:
            return error
        self._refresh_marks()
        return None

    def set_finding_ignored(
        self,
        key: str,
        ignored: bool,
        *,
        kind: str = "ignore",
        reason: str = "",
        days: int | None = None,
        by: str | None = None,
        via: str | None = None,
        source: str | None = None,
        followers_before: list[dict[str, Any]] | None = None,
    ) -> bool:
        """Hide or show one finding in the stored state and the cached snapshot.

        ``kind`` and ``reason`` say what was decided and why; ``days`` how long it holds.
        A policy violation (key ``policy.<rule>|...``) or a conflict (``conflict.<kind>|...``) is no finding: only the ignore list changes.
        """
        now = datetime.now(UTC)
        finding = next(
            (f for f in (self._snapshot or {}).get("findings", []) if f["key"] == key), None
        )
        previous = self.ignored.entry(key)

        def store() -> bool:
            if not ignored:
                self.ignored.set_ignored(key, False, now)
                return True
            until = now + timedelta(days=days) if days else None
            return self.ignored.decide(
                key,
                kind,
                now,
                reason=reason,
                until=until,
                by=by,
                via=via,
                impact=(finding.get("impact_steady") or finding.get("impact")) if finding else None,
                followers=self._followers_of(key),
                critical=self.finding_is_critical(key),
                along=self._kept_along(previous, kind, now),
            )

        # A decision whose finding is away right now (it rests) can be changed or taken away as well.
        if key.startswith((POLICY_KEY_PREFIX, CONFLICT_KEY_PREFIX)) or (
            self.ignored.entry(key) is not None
            and not any(f["key"] == key for f in (self._snapshot or {}).get("findings", []))
        ):
            if not store():
                return False
            self._record_decision(
                key,
                ignored,
                kind,
                reason,
                days,
                now,
                by,
                via or source,
                finding,
                previous,
                followers_before,
            )
            return True
        if finding is None:
            return False
        if not store():
            return False
        self._record_decision(
            key,
            ignored,
            kind,
            reason,
            days,
            now,
            by,
            via or source,
            finding,
            previous,
            followers_before,
        )
        self._refresh_finding(finding)
        return True

    def _record_decision(
        self,
        key: str,
        ignored: bool,
        kind: str,
        reason: str,
        days: int | None,
        now: datetime,
        by: str | None,
        source: str | None,
        finding: dict[str, Any] | None,
        previous: dict[str, Any] | None,
        followers_before: list[dict[str, Any]] | None = None,
    ) -> None:
        """Write a decision on a finding (or taking it back) into the activity."""
        self.activity.record(
            "decision",
            kind if ignored else "unignore",
            now,
            key=key,
            name=(finding or {}).get("title") or (finding or {}).get("object_id"),
            reason=reason or None,
            until=(now + timedelta(days=days)).isoformat() if ignored and days else None,
            by=by,
            source=source,
            undo={
                "type": "ignore",
                "key": key,
                "previous": previous,
                "after": now.isoformat(),
                "followers": followers_before or [],
            }
            if ignored
            else None,
        )

    def _kept_along(self, previous: dict[str, Any] | None, kind: str, now: datetime) -> str | None:
        """The outage a follow-up stays with when it is decided again: only while that one is decided alike."""
        if not (key := (previous or {}).get("along")):
            return None
        cause = self.ignored.entry(key)
        return key if cause and cause["kind"] == kind and not due(cause, now) else None

    def _followers_of(self, key: str) -> int:
        """How many follow-ups hang on the finding right now; 0 for something that is no cause."""
        causes = (self._snapshot or {}).get("causes", [])
        return next((c["total_followers"] for c in causes if c.get("finding_key") == key), 0)

    def decision_problem(self, key: str, kind: str, has_days: bool) -> str | None:
        """Why a decision cannot be taken without a time (the same rule for the panel and the service)."""
        if has_days:
            return None
        if kind == "snooze":
            return "days_required"
        if kind == "keep" and self.finding_is_critical(key):
            return "days_required_critical"
        return None

    def finding_is_critical(self, key: str) -> bool:
        """Whether the object of this finding is critical (label, lock, alarm, detector)."""
        finding = next(
            (f for f in (self._snapshot or {}).get("findings", []) if f["key"] == key), None
        )
        if finding is None:  # away right now: what was known when it was decided
            return bool((self.ignored.entry(key) or {}).get("critical"))
        return any(fact.get("fact") == "critical" for fact in finding.get("impact_facts", []))

    def stands_as_left(self, undo: dict[str, Any]) -> bool:
        """Whether the decision or mark of an undo is still the one its action left (older entries: yes)."""
        after = undo.get("after")
        if after is None:
            return True
        if undo["type"] == "ignore":
            current = self.ignored.entry(undo["key"])
        else:
            current = self.marks.items.get(undo["key"])
        return current is not None and current.get("at") == after

    def restore_decision(
        self, key: str, entry: dict[str, Any] | None, by: str | None = None
    ) -> None:
        """Put the decision about a finding back as it was (``None``: there was none)."""
        self.ignored.restore(key, entry)
        self.activity.record("decision", "undo", datetime.now(UTC), key=key, by=by)
        finding = next(
            (f for f in (self._snapshot or {}).get("findings", []) if f["key"] == key), None
        )
        if finding is not None:
            self._refresh_finding(finding)

    def _refresh_finding(self, finding: dict[str, Any]) -> None:
        assert self._snapshot is not None
        self._mark_ignored(finding, er.async_get(self.hass))
        self._after_decisions()

    def _rerate(self, snapshot: dict[str, Any]) -> None:
        """Rate the levels again after a decision: what is put aside lifts nothing; the time stays the scan's."""
        apply_urgency(
            snapshot["objects"],
            snapshot["findings"],
            datetime.fromisoformat(snapshot["meta"]["scanned_at"]),
            self.outage_levels,
        )

    def _after_decisions(self) -> None:
        """Count the causes anew and tell the others, once the findings carry their decisions."""
        assert self._snapshot is not None
        self._rerate(self._snapshot)
        self._snapshot["causes"] = apply_causes(
            self._snapshot["objects"], self._snapshot["edges"], self._snapshot["findings"]
        )
        mark_quiet_outages(self._snapshot)
        mark_deletions(self._snapshot)
        self._sync_issues(self._snapshot)
        self.announce_changes()

    def snooze_many(
        self, keys: list[str], days: int, reason: str, by: str | None, source: str | None = None
    ) -> int:
        """Put several findings off together, with one recount at the end; how many were put off."""
        return len(self.decide_many(keys, "snooze", days, reason, by, source))

    def decide_many(
        self,
        keys: list[str],
        kind: str,
        days: int | None,
        reason: str,
        by: str | None,
        source: str | None = None,
        along: dict[str, str] | None = None,
    ) -> list[str]:
        """The same decision ("snooze" or "keep") for several findings, with one recount at the end.

        Returns the keys decided; a finding that is gone is left. A critical one kept without a time
        gets the review date, also when it only comes along with an outage.
        """
        now = datetime.now(UTC)
        until = now + timedelta(days=days) if days else None
        found = {f["key"]: f for f in (self._snapshot or {}).get("findings", [])}
        registry = er.async_get(self.hass)
        put_off: list[tuple[str, dict[str, Any], dict[str, Any] | None, int | None]] = []
        for key in keys:
            finding = found.get(key)
            previous = self.ignored.entry(key)
            critical = self.finding_is_critical(key)
            span = KEEP_REVIEW_DAYS if kind == "keep" and not days and critical else days
            if finding is None or not self.ignored.decide(
                key,
                kind,
                now,
                reason=reason,
                until=now + timedelta(days=span) if span else None,
                by=by,
                impact=finding.get("impact_steady") or finding.get("impact"),
                followers=self._followers_of(key),
                critical=critical,
                along=(along or {}).get(key),
            ):
                continue
            self._mark_ignored(finding, registry)
            put_off.append((key, finding, previous, span))
        if len(put_off) == 1:
            key, finding, previous, span = put_off[0]
            self._record_decision(key, True, kind, reason, span, now, by, source, finding, previous)
        elif put_off:
            # One line for the whole action, so a bulk does not push the rest of the history out.
            self.activity.record(
                "decision",
                kind,
                now,
                reason=reason or None,
                until=until.isoformat() if until else None,
                by=by,
                source=source,
                count=len(put_off),
                undo={
                    "type": "ignore_many",
                    "key": "",
                    "previous": None,
                    "items": [
                        {"key": key, "previous": previous, "after": now.isoformat()}
                        for key, _, previous, _ in put_off
                    ],
                },
            )
        if put_off:
            self._after_decisions()
        return [entry[0] for entry in put_off]

    def follower_keys(self, key: str) -> list[str]:
        """The follow-ups of the outage behind this finding, and those that were given its decision before."""
        causes = (self._snapshot or {}).get("causes", [])
        by_id = {c["id"]: c for c in causes if "id" in c}
        keys = [k for c in causes if c.get("finding_key") == key for k in chain_keys(c, by_id)]
        return list(dict.fromkeys([*keys, *self.ignored.linked(key)]))

    def follow_decision(
        self,
        key: str,
        followers: list[str],
        ignored: bool,
        kind: str,
        reason: str,
        days: int | None,
        by: str | None,
        source: str | None = None,
    ) -> list[str]:
        """Give the follow-ups of an outage its decision, or take it back from them; the keys changed.

        "Later" and "intended" hold for what hangs on the outage, else it would come up on its own.
        "False alarm" and showing the outage again end what was given along with it.
        """
        if ignored and kind in ("snooze", "keep"):
            if not followers:
                return []
            return self.decide_many(
                followers, kind, days, reason, by, source, dict.fromkeys(followers, key)
            )
        return self.release_followers(key)

    def release_followers(self, key: str) -> list[str]:
        """Show the follow-ups again that were given the decision of this finding."""
        linked = self.ignored.linked(key)
        if not linked:
            return []
        now = datetime.now(UTC)
        found = {f["key"]: f for f in (self._snapshot or {}).get("findings", [])}
        registry = er.async_get(self.hass)
        for other in linked:
            self.ignored.set_ignored(other, False, now)
            if (finding := found.get(other)) is not None:
                self._mark_ignored(finding, registry)
        self._after_decisions()
        return linked

    def restore_followers(self, key: str, items: list[dict[str, Any]]) -> None:
        """After the decision on an outage was undone: its follow-ups as they were before it.

        One that was decided on its own since stays. Where the outage is no longer hidden by the
        decision its follow-ups were given, those still holding it are shown again.
        """
        now = datetime.now(UTC)
        changed: set[str] = set()
        for item in items:
            current = self.ignored.entry(item["key"])
            if current is None or current.get("along") == key:
                self.ignored.restore(item["key"], item["previous"])
                changed.add(item["key"])
        cause = self.ignored.entry(key)
        if cause is None or cause["kind"] == "ignore" or due(cause, now):
            for other in self.ignored.linked(key):
                # With an outage that ran out, what ran out with it stays due and says so.
                if cause is not None and cause["kind"] != "ignore" and self.ignored.is_due(other):
                    continue
                self.ignored.set_ignored(other, False, now)
                changed.add(other)
        if not changed:
            return
        registry = er.async_get(self.hass)
        for finding in (self._snapshot or {}).get("findings", []):
            if finding["key"] in changed:
                self._mark_ignored(finding, registry)
        self._after_decisions()

    def restore_decisions(self, items: list[dict[str, Any]], by: str | None = None) -> int:
        """Take back the decisions of a bulk action that are still as it left them; how many were."""
        found = {f["key"]: f for f in (self._snapshot or {}).get("findings", [])}
        registry = er.async_get(self.hass)
        done = 0
        for item in items:
            current = self.ignored.entry(item["key"])
            if item.get("after") is not None and (current or {}).get("at") != item["after"]:
                continue
            self.ignored.restore(item["key"], item["previous"])
            if (finding := found.get(item["key"])) is not None:
                self._mark_ignored(finding, registry)
            done += 1
        if done:
            self.activity.record("decision", "undo", datetime.now(UTC), count=done, by=by)
            self._after_decisions()
        return done

    def set_mark(
        self,
        object_type: str,
        object_id: str,
        kind: str,
        *,
        reason: str = "",
        days: int | None = None,
        target: str | None = None,
        by: str | None = None,
        window: dict[str, str] | None = None,
        grace: int = GRACE_DEFAULT,
        auto_clear: bool = False,
        via: str | None = None,
        source: str | None = None,
        restart: bool = False,
        unseen_days: int | None = None,
    ) -> str | None:
        """Mark an entity, device, integration or app; the reason it failed, or None."""
        if kind not in KINDS_OF.get(object_type, KINDS):
            return "kind_not_allowed"
        if auto_clear and (kind not in HIDING_KINDS or window is not None):
            return "auto_clear_invalid"
        if window is not None and (kind not in HIDING_KINDS or clean_window(window) is None):
            return "window_invalid"
        snapshot = self._snapshot or {}
        known = {(item["object_type"], item["object_id"]) for item in snapshot.get("objects", [])}
        if (object_type, object_id) not in known:
            return "not_found"
        if target and (object_type, target) not in known:
            return "target_unknown"
        now = datetime.now(UTC)
        until = now + timedelta(days=days) if days else None
        previous = deepcopy(self.marks.items.get(mark_key(object_type, object_id)))
        if not self.marks.set(
            mark_key(object_type, object_id),
            kind,
            now,
            reason=reason,
            until=until,
            target=target,
            by=by,
            window=window,
            grace=grace,
            auto_clear=auto_clear,
            via=via,
            restart=restart,
            unseen_days=unseen_days,
        ):
            return "too_many"
        self.activity.record(
            "mark",
            kind,
            now,
            key=mark_key(object_type, object_id),
            name=target,
            reason=reason or None,
            until=until.isoformat() if until else None,
            by=by,
            source=via or source,
            undo={
                "type": "mark",
                "key": mark_key(object_type, object_id),
                "previous": previous,
                "after": now.isoformat(),
            },
        )
        self._refresh_marks()
        return None

    def restore_mark(
        self, object_type: str, object_id: str, entry: dict[str, Any] | None, by: str | None = None
    ) -> None:
        """Put the mark of an object back as it was (``None``: there was none)."""
        self.marks.restore(mark_key(object_type, object_id), entry)
        self.activity.record(
            "mark", "undo", datetime.now(UTC), key=mark_key(object_type, object_id), by=by
        )
        self._refresh_marks()

    async def set_stale_limit(self, entity_id: str, hours: int | None) -> str | None:
        """Set the "no new report" limit of one sensor (0 = off, ``None`` = default); the failure, or None."""
        return await self.set_stale_limits([entity_id], hours)

    async def set_stale_limits(self, entity_ids: list[str], hours: int | None) -> str | None:
        """Set the limit of several sensors, then scan once; the failure, or None."""
        known = {
            item["object_id"]
            for item in (self._snapshot or {}).get("objects", [])
            if item["object_type"] == "entity"
        }
        if not entity_ids or any(entity_id not in known for entity_id in entity_ids):
            return "not_found"
        for entity_id in entity_ids:
            if not self.stale.set_limit(entity_id, hours):
                return "too_many"
        await self.async_scan(reason="stale_limit")
        return None

    def clear_mark(
        self,
        object_type: str,
        object_id: str,
        by: str | None = None,
        via: str | None = None,
        source: str | None = None,
    ) -> bool:
        """Take a mark away again."""
        if not self.marks.clear(mark_key(object_type, object_id)):
            return False
        self.activity.record(
            "mark",
            "clear",
            datetime.now(UTC),
            key=mark_key(object_type, object_id),
            by=by,
            source=via or source,
        )
        self._refresh_marks()
        return True

    def set_battery_kinds(self, items: list[tuple[str, str]]) -> None:
        """Store the kinds of battery sensors and bring the cached snapshot and its count up to date."""
        self.batteries.set_kinds(items)
        snapshot = self._snapshot
        if not snapshot:
            return
        apply_battery_kinds(snapshot["objects"], self.batteries.kinds)
        # The forecast was read for the sensors of the time before; the next one reads them anew.
        self.hass.data.get(DOMAIN, {}).get("query_cache", {}).pop("battery_trend", None)
        entities = [o for o in snapshot["objects"] if o["object_type"] == "entity"]
        snapshot["meta"].update(self._low_batteries(entities))
        self.announce_changes()

    def _sun(self) -> tuple[bool, datetime] | None:
        """``(below the horizon, since)`` from ``sun.sun``; None when it is missing or unknown."""
        state = self.hass.states.get("sun.sun")
        if state is None or state.state not in ("above_horizon", "below_horizon"):
            return None
        return state.state == "below_horizon", state.last_changed

    def _counts_from(self) -> dict[str, datetime]:
        """Per mark with a time window: when an outage it covers starts to count (see ``counts_from``)."""
        sun, local = self._sun(), dt_util.now()
        result = {}
        for key, mark in self.marks.items.items():
            if mark["kind"] in HIDING_KINDS and (counted := counts_from(mark, local, sun)):
                result[key] = counted
        return result

    def _window_states(self, sun: tuple[bool, datetime] | None) -> dict[str, bool]:
        local = dt_util.now()
        return {
            key: window_active(mark, local, sun)
            for key, mark in self.marks.items.items()
            if mark.get("window")
        }

    def _apply_marks(
        self, objects: list[dict[str, Any]], findings: list[dict[str, Any]]
    ) -> set[str]:
        began = time.monotonic()
        sun = self._sun()
        covered = apply_marks(objects, findings, self.marks.items, sun=sun)
        applied = time.monotonic()
        self._mark_excepted(objects)
        excepted = time.monotonic()
        self._window_seen = self._window_states(sun)
        _LOGGER.debug(
            "Marks: apply %.3f s, excepted %.3f s, windows %.3f s",
            applied - began,
            excepted - applied,
            time.monotonic() - excepted,
        )
        return covered

    def _states_of(self, device_id: str) -> list[tuple[Any, Any]]:
        return [
            (entry, state)
            for entry in er.async_entries_for_device(er.async_get(self.hass), device_id)
            if (state := self.hass.states.get(entry.entity_id)) is not None
        ]

    def _device_present(self, device_id: str) -> bool:
        """Whether a device is there now: the router sees it or a linked device of it, else an entity of it answers.

        A device with a router tracker of its own that sees nothing is gone: its other entities keep what the router
        remembers. A button or the like shows a value whether the device is there or not; diagnostic entities count
        only when there is nothing else.
        """
        states = self._states_of(device_id)

        def trackers(found: list[tuple[Any, Any]]) -> list[Any]:
            return [
                state
                for entry, state in found
                if entry.domain == "device_tracker"
                and state.attributes.get("source_type") == "router"
            ]

        own = trackers(states)
        linked = [s for twin in self._links.get(device_id, []) for s in self._states_of(twin)]
        if any(state.state == "home" for state in [*own, *trackers(linked)]):
            return True
        if own:
            return False
        telling = [(e, s) for e, s in states if e.domain not in NO_VALUE_DOMAINS]
        main = [(e, s) for e, s in telling if e.entity_category is None] or telling
        return any(state.state not in ("unavailable", "unknown") for _, state in main)

    def _note_present_devices(self) -> bool:
        """Write down which devices with a note "only on at times" are there; True when a day changed."""
        if not self.hass.is_running or self.warming_up:
            return False  # restored states say nothing yet
        now = datetime.now(UTC)
        present = {
            key
            for key, mark in self.marks.items.items()
            if watched(key, mark, now) and self._device_present(key.partition(":")[2])
        }
        return self.marks.see(present, now)

    @callback
    def check_noted_devices(self) -> None:
        """The five-minute look: a device that is back loses its "not seen" finding at once."""
        if self._note_present_devices() and any(
            f["rule_id"] == NOT_SEEN_RULE for f in (self._snapshot or {}).get("findings", [])
        ):
            self._refresh_marks()

    @callback
    def refresh_marks_on_window_change(self) -> bool:
        """Bring the findings up to date when a mark window opened or closed; no scan is needed.

        True when the window of an integration closed: its outage is graded at the scan, so the
        caller asks for one.
        """
        if not self._snapshot:
            return False
        states = self._window_states(self._sun())
        if states == self._window_seen:
            return False
        closed = any(
            key.startswith("config_entry:") and self._window_seen.get(key) and not active
            for key, active in states.items()
        )
        self._refresh_marks()
        return closed

    async def _settled_orphan_statistics(
        self, orphans: list[dict[str, Any]], preliminary: bool, observed_at: datetime
    ) -> list[dict[str, Any]]:
        """Every statistic without an entity, with since when and whether it has stood there for days.

        A platform that cannot load for a while (the device is off, the service is down) leaves its
        entities out of the registry and the states, and its history looks abandoned for that time.
        Such a statistic is listed at once but is not "settled": the counts, goals and hints leave
        it out, and deleting it carries a warning.
        """
        if preliminary:
            return []  # the states are not all there yet
        if not self._statistics_readable:
            # No list read is no list of orphans: the waiting times must not read it as "all back".
            return []
        await self.observations.async_track_group(
            ORPHAN_STAT_KEY, {orphan["statistic_id"] for orphan in orphans}, observed_at
        )
        dated = []
        for orphan in orphans:
            since = self.observations.since(f"{ORPHAN_STAT_KEY}{orphan['statistic_id']}", "seen")
            settled = (
                since is not None
                and observed_at - datetime.fromisoformat(since) >= self.orphan_grace
            )
            dated.append({**orphan, "since": since, "settled": settled})
        return dated

    def announce_changes(self) -> None:
        """Tell the sensors that what they read has changed: they work it out again, once for all."""
        self._values_generation += 1
        async_dispatcher_send(self.hass, SIGNAL_SCAN_COMPLETE)

    def _with_silent_mqtt(
        self,
        findings: list[dict[str, Any]],
        devices: list[dict[str, Any]],
        entities: list[dict[str, Any]],
        now: datetime,
    ) -> list[dict[str, Any]]:
        """Add the silent MQTT devices; what their sensors no longer report is part of that."""
        down = {f["object_id"] for f in findings if f["rule_id"] == "device.down"}
        silent = self.mqtt_silent.findings(devices, down, now)
        ids = {f["object_id"] for f in silent}
        covered = {e["object_id"] for e in entities if e.get("device_id") in ids}
        return [
            f for f in findings if f["rule_id"] != "entity.stale" or f["object_id"] not in covered
        ] + silent

    def _refresh_marks(self) -> None:
        """Bring the objects and findings of the cached snapshot up to date with the marks."""
        self._marks_generation += 1
        snapshot = self._snapshot
        if not snapshot:
            return
        registry = er.async_get(self.hass)
        # A note that was changed or removed, or a device that is back, takes its "not seen" finding along.
        still = {
            f["object_id"]
            for f in not_seen_findings(
                [o for o in snapshot["objects"] if o["object_type"] == "device"],
                self.marks.items,
                datetime.now(UTC),
            )
        }
        snapshot["findings"] = [
            f
            for f in snapshot["findings"]
            if f["rule_id"] != NOT_SEEN_RULE or f["object_id"] in still
        ]
        for finding in snapshot["findings"]:
            self._mark_ignored(finding, registry)
        self._apply_marks(snapshot["objects"], snapshot["findings"])
        snapshot["meta"]["vacation"] = self.vacation_meta(snapshot["findings"])
        snapshot["meta"]["marked_status_counts"] = marked_status_counts(snapshot["objects"])
        self._rerate(snapshot)
        snapshot["causes"] = apply_causes(
            snapshot["objects"], snapshot["edges"], snapshot["findings"]
        )
        mark_quiet_outages(snapshot)
        mark_deletions(snapshot)
        self._sync_issues(snapshot)
        self.announce_changes()

    def _existing_objects(self) -> dict[str, set[str]]:
        """Collect the IDs a reference may legitimately point to."""
        registries: dict[str, Any] = {
            "devices": dr.async_get(self.hass),
            "areas": ar.async_get(self.hass),
            "floors": fr.async_get(self.hass),
            "labels": lr.async_get(self.hass),
        }
        existing = {
            "entity": {
                entry.entity_id for entry in _registry_entries(er.async_get(self.hass).entities)
            }
            | {state.entity_id for state in self.hass.states.async_all()},
            "device": _DeviceIds(registries["devices"]),
            "area": {entry.id for entry in _registry_entries(registries["areas"].areas)},
            "floor": {entry.floor_id for entry in _registry_entries(registries["floors"].floors)},
            "label": {entry.label_id for entry in _registry_entries(registries["labels"].labels)},
        }
        # Without a readable tag store there is no "tag" key, so nothing is reported as missing.
        tags = getattr(self.hass.data.get("tag"), "data", None)
        if isinstance(tags, dict):
            existing["tag"] = {str(tag_id) for tag_id in tags}
        return existing

    async def _blueprint_files(self) -> dict[str, Iterable[str]] | None:
        """The paths of every blueprint file, or None where they cannot be read (a gap, not "gone")."""
        if "blueprint" not in self.hass.config.components:
            self.scan_coverage.absent("blueprints", "not_set_up")
            return None
        try:
            available = await async_available(self.hass)
        except Exception as err:
            _LOGGER.debug("The blueprint files could not be read: %s", type(err).__name__)
            self.scan_coverage.skipped("blueprints", "unreadable")
            return None
        self.scan_coverage.checked("blueprints")
        return {domain: set(files) for domain, files in available.items()}

    def _runtime_component(self, domain: str) -> Any | None:
        """Return a loaded entity component such as automation or script."""
        try:
            module = __import__(f"homeassistant.components.{domain}", fromlist=["DATA_COMPONENT"])
        except ImportError:
            return None
        return self.hass.data.get(getattr(module, "DATA_COMPONENT", domain))

    def _config_object_inventory(
        self,
        domain: str,
        summarize: Any,
        existing: dict[str, set[str]],
    ) -> tuple[list[dict[str, Any]], list[dict[str, str]], list[dict[str, Any]]]:
        """Inspect automations or scripts through Home Assistant runtime APIs."""
        component = self._runtime_component(domain)
        if component is None:
            if domain in self.hass.config.components:
                self.scan_coverage.skipped("automations", f"{domain}_not_ready")
            return [], [], []

        items: list[dict[str, Any]] = []
        edges: list[dict[str, str]] = []
        findings: list[dict[str, Any]] = []

        for entity in component.entities:
            entity_id = entity.entity_id
            state = self.hass.states.get(entity_id)
            summary = summarize(getattr(entity, "raw_config", None))
            references = summary["references"]

            references.extend(
                template_references(
                    getattr(entity, "raw_config", None), references, existing["entity"]
                )
            )
            # HA's runtime extraction adds what only its own view of the configuration shows.
            explicit_markers = {(ref["kind"], ref["object_id"]) for ref in references}
            runtime_sets = {
                kind: _runtime_references(entity, attr)
                for kind, attr in (
                    ("entity", "referenced_entities"),
                    ("device", "referenced_devices"),
                    ("area", "referenced_areas"),
                    ("floor", "referenced_floors"),
                    ("label", "referenced_labels"),
                )
            }
            for kind, object_ids in runtime_sets.items():
                for object_id in object_ids:
                    # Home Assistant may hand over unevaluated Template objects here.
                    if is_concrete_id(object_id) and (kind, object_id) not in explicit_markers:
                        references.append(
                            {
                                "kind": kind,
                                "object_id": object_id,
                                "relation": "REFERENCES",
                                "location": "runtime_extraction",
                                "confidence": "probable",
                            }
                        )

            edges.extend(
                {
                    "source": f"{domain}:{entity_id}",
                    "target": f"{reference['kind']}:{reference['object_id']}",
                    "relation": reference["relation"],
                    "confidence": reference["confidence"],
                    "location": reference["location"],
                }
                for reference in references
            )

            missing = missing_references(references, existing)
            findings.extend(_missing_findings(domain, entity_id, missing, existing["entity"]))
            self._created_scenes |= runtime_scene_ids(getattr(entity, "raw_config", None))

            attrs = state.attributes if state else {}
            blueprint = blueprint_path(entity)
            item = {
                "object_type": domain,
                "object_id": entity_id,
                "name": getattr(entity, "name", None) or attrs.get("friendly_name", entity_id),
                "status": "unavailable"
                if state is None or state.state == "unavailable"
                else ("active" if state.state == "on" or domain == "script" else "disabled"),
                "state": state.state if state else None,
                "source": "blueprint" if blueprint else "home_assistant_runtime",
                "blueprint": blueprint,
                "missing_reference_count": len(missing),
                "last_triggered": _iso(attrs.get("last_triggered")),
                **summary,
            }
            if domain == "automation":
                registry_entry = er.async_get(self.hass).async_get(entity_id)
                item.update(
                    {
                        "created_at": _iso(getattr(registry_entry, "created_at", None)),
                        "automation_id": getattr(entity, "unique_id", None),
                        "mode": attrs.get("mode"),
                        "current": attrs.get("current", 0),
                        "max": attrs.get("max"),
                    }
                )
            else:
                item["mode"] = attrs.get("mode")
            items.append(item)

        return items, edges, findings

    def _automation_inventory(
        self, existing: dict[str, set[str]]
    ) -> tuple[list[dict[str, Any]], list[dict[str, str]], list[dict[str, Any]]]:
        """Inspect automations, scripts and scenes."""
        self._created_scenes: set[str] = set()
        automations, edges, findings = self._config_object_inventory(
            "automation", summarize_automation_config, existing
        )
        scripts, script_edges, script_findings = self._config_object_inventory(
            "script", summarize_script_config, existing
        )
        scenes, scene_edges, scene_findings = self._scene_inventory(existing)
        all_findings = findings + script_findings + scene_findings
        for finding in all_findings:
            if finding.get("affected_object") in self._created_scenes:
                finding["runtime_created"] = True
        return (
            automations + scripts + scenes,
            edges + script_edges + scene_edges,
            all_findings,
        )

    def _subentry_devices(self) -> dict[tuple[str, str], list[str]]:
        """Map (config entry, sub-entry) to the IDs of the devices that belong to the sub-entry."""
        found: dict[tuple[str, str], list[str]] = {}
        for device in _registry_entries(dr.async_get(self.hass).devices):
            if getattr(device, "config_entry_id", None):
                pairs = {device.config_entry_id: [getattr(device, "config_subentry_id", None)]}
            else:  # older Home Assistant: one device may belong to several entries
                pairs = getattr(device, "config_entries_subentries", None) or {}
            for entry_id, subentry_ids in pairs.items():
                for subentry_id in subentry_ids:
                    if subentry_id:
                        found.setdefault((entry_id, subentry_id), []).append(device.id)
        return found

    def _template_options(self) -> dict[str, dict[str, Any]]:
        """The settings of the template helpers, which hold the actions they call."""
        entries = self.hass.config_entries.async_entries("template")
        return {entry.entry_id: dict(entry.options) for entry in entries}

    def _gone_entity_findings(
        self,
        entry: Any,
        existing: set[str],
        deleted: dict[str, Any],
        remembered: dict[str, dict[str, str]],
    ) -> tuple[list[dict[str, str]], list[dict[str, Any]]]:
        """Entities the settings of an integration (no helper) still name although they are gone.

        Home Assistant does not say which setting holds an entity, so a name that is merely unknown is
        never reported. It has to be proven that it was one: an earlier scan saw the settings name it
        while it was registered, or the registry lists it as deleted. ``remembered`` gets what the
        settings name now, for the next scan.
        """
        registry = er.async_get(self.hass)
        before = self.observations.entry_references(entry.entry_id)
        candidates = {
            entity_id
            for entity_id in {*before, *deleted} - existing
            # An action looks like an entity ID too (``notify.phone``).
            if not self.hass.services.has_service(*entity_id.split(".", 1))
        }
        # What the integration provided itself is its own business.
        own = {
            entity_id
            for entity_id, old in deleted.items()
            if entity_id not in before
            and (
                old.config_entry_id == entry.entry_id
                or (old.config_entry_id is None and old.platform == entry.domain)
            )
        }
        parts = [("data", dict(entry.data)), ("options", dict(entry.options))]
        parts += [(str(s.title), dict(s.data)) for s in getattr(entry, "subentries", {}).values()]
        places: dict[str, list[dict[str, str]]] = {}
        for reference in extract_entry_references(parts, candidates, own):
            places.setdefault(reference["object_id"], []).append(reference)
        references = [found[0] for found in places.values()]
        findings = _missing_findings("config_entry", entry.entry_id, references, existing)
        for finding in findings:
            entity_id = finding["affected_object"]
            evidence = finding["evidence"][0]
            evidence["integration_settings"] = True
            evidence["locations"] = [ref["location"] for ref in places[entity_id]]
            names = {at: entry_list_name(parts, at) for at in evidence["locations"]}
            if known_names := {at: name for at, name in names.items() if name}:
                evidence["entry_names"] = known_names
            registry_id = before.get(entity_id)
            if registry_id:
                remembered.setdefault(entry.entry_id, {})[entity_id] = registry_id
            current = registry.entities.get_entry(registry_id) if registry_id else None
            if current is not None:
                evidence["gone"] = "renamed"
                evidence["new_id"] = current.entity_id
                finding["suggestions"] = [current.entity_id]
                continue
            evidence.update(gone="deleted", **_deletion_facts(deleted.get(entity_id)))
        return references, findings

    def _deleted_entities(self) -> dict[str, Any]:
        """What the registry remembers of removed entities, the latest for each entity ID."""
        found: dict[str, Any] = {}
        for old in er.async_get(self.hass).deleted_entities.values():
            known = found.get(old.entity_id)
            if known is None or old.modified_at > known.modified_at:
                found[old.entity_id] = old
        return found

    def _helper_inventory(
        self, existing: dict[str, set[str]], observed_at: datetime, preliminary: bool
    ) -> tuple[list[dict[str, str]], list[dict[str, Any]]]:
        """Link helper config entries (template, derivative, ...) to the entities they use."""
        edges: list[dict[str, str]] = []
        findings: list[dict[str, Any]] = []
        registry = er.async_get(self.hass)
        subentry_devices = self._subentry_devices()
        deleted = {} if preliminary else self._deleted_entities()
        remembered: dict[str, dict[str, str]] = {}
        for entry in self.hass.config_entries.async_entries():
            gone: list[dict[str, str]] = []
            sources: list[tuple[str, list[dict[str, str]]]] = []
            if entry.domain in HELPER_DOMAINS:
                references = extract_helper_references(dict(entry.options), existing["entity"])
                sources.append((f"config_entry:{entry.entry_id}", references))
            elif entry.domain == DOMAIN or entry.source == SOURCE_IGNORE:
                continue
            else:
                # Any other integration may keep entities in its settings, a sub-entry (a device
                # with a thermostat, say) included; an exact entity ID there is a use. A sub-entry
                # that has exactly one device speaks for it, so the graph goes integration, device,
                # entity; otherwise the integration is named, with the sub-entry in the place.
                own = {
                    e.entity_id for e in er.async_entries_for_config_entry(registry, entry.entry_id)
                }
                own_parts = [("data", dict(entry.data)), ("options", dict(entry.options))]
                references = extract_entry_references(own_parts, existing["entity"], own)
                sources.append((f"config_entry:{entry.entry_id}", references))
                for sub in getattr(entry, "subentries", {}).values():
                    devices = subentry_devices.get((entry.entry_id, sub.subentry_id), [])
                    if len(devices) == 1:
                        found = extract_entry_references(
                            [("", dict(sub.data))], existing["entity"], own
                        )
                        for ref in found:
                            ref["location"] = ref["location"].lstrip("/")
                        sources.append((f"device:{devices[0]}", found))
                    else:
                        found = extract_entry_references(
                            [(str(sub.title), dict(sub.data))], existing["entity"], own
                        )
                        sources.append((f"config_entry:{entry.entry_id}", found))
                if not preliminary:
                    for _, refs in sources:
                        for ref in refs:
                            if (known := registry.async_get(ref["object_id"])) is not None:
                                remembered.setdefault(entry.entry_id, {})[known.entity_id] = (
                                    known.id
                                )
                    gone, gone_findings = self._gone_entity_findings(
                        entry, existing["entity"], deleted, remembered
                    )
                    sources.append((f"config_entry:{entry.entry_id}", gone))
                    findings.extend(gone_findings)
            for source, references in sources:
                edges.extend(
                    {
                        "source": source,
                        "target": f"entity:{reference['object_id']}",
                        "relation": reference["relation"],
                        "confidence": reference["confidence"],
                        "location": reference["location"],
                    }
                    for reference in references
                )
            references = [ref for _, refs in sources if refs is not gone for ref in refs]
            findings.extend(
                _missing_findings(
                    "config_entry",
                    entry.entry_id,
                    missing_references(references, existing),
                    existing["entity"],
                )
            )
        if not preliminary:
            self.observations.remember_entry_references(remembered, observed_at)
        return edges, findings

    async def _template_attribute_findings(self) -> list[dict[str, Any]]:
        """A template helper reads an attribute its entity has never shown (a hint, never a proof).

        The names each entity has shown are kept from scan to scan, so an attribute that comes and goes
        (a weather forecast, a light that is off) is never "missing", and a finding needs the entity to be
        watched for a week to count (until then it is listed as waiting). A template that guards the read
        (``is defined``, ``default`` ...) is left alone.
        """
        reads: list[tuple[Any, str, list[tuple[str, str]]]] = []
        referenced: set[str] = set()
        for entry in self.hass.config_entries.async_entries("template"):
            text = "\n".join(_template_strings(entry.options))
            pairs = [
                pair
                for pair in attribute_refs(text)
                if pair[0].split(".", 1)[0] not in ATTRIBUTE_SKIP_DOMAINS
            ]
            referenced.update(entity_id for entity_id, _ in pairs)
            if pairs and not any(word in text for word in ATTRIBUTE_GUARDS):
                reads.append((entry, text, pairs))
        live: dict[str, set[str]] = {}
        for entity_id in referenced:
            state = self.hass.states.get(entity_id)
            if state is None or state.state in ("off", "unavailable", "unknown"):
                continue
            names = set(state.attributes) - {"friendly_name"}
            if names:
                live[entity_id] = names
        now = datetime.now(UTC)
        await self.observations.async_remember_attributes(referenced, live, now)
        findings: list[dict[str, Any]] = []
        for entry, _text, pairs in reads:
            missing: dict[str, list[str]] = {}
            for entity_id, attribute in pairs:
                seen, since = self.observations.attributes_seen(entity_id)
                if since is None or not seen or attribute in seen:
                    continue
                missing.setdefault(entity_id, []).append(attribute)
            for entity_id, attributes in missing.items():
                seen, since = self.observations.attributes_seen(entity_id)
                # Listed at once, but it only counts once the entity has been watched for a week.
                counts_from = datetime.fromisoformat(since or now.isoformat()) + DEFAULT_WAIT
                findings.append(
                    {
                        "rule_id": "config_entry.missing_attribute",
                        "object_id": entry.entry_id,
                        "classification": "problem",
                        "confidence": 0.6,
                        "first_detected_at": since,
                        "affected_object": entity_id,
                        "waiting": now < counts_from,
                        "evidence": [
                            {
                                "kind": "missing_attribute",
                                "counts_from": counts_from.isoformat(),
                                "source": "template_helper",
                                "location": "template",
                                "attributes": attributes[:5],
                                "seen": sorted(seen)[:20],
                                "since": since,
                            }
                        ],
                    }
                )
        return findings

    def _group_inventory(
        self, existing: dict[str, set[str]]
    ) -> tuple[list[dict[str, str]], list[dict[str, Any]]]:
        """Link groups (any entity listing members in ``entity_id``) to their members."""
        edges: list[dict[str, str]] = []
        findings: list[dict[str, Any]] = []
        for state in self.hass.states.async_all():
            if state.domain in {"automation", "script", "scene"}:
                continue
            members = state.attributes.get("entity_id")
            if not isinstance(members, (list, tuple)) or not all(
                isinstance(member, str) for member in members
            ):
                continue
            references = [
                {
                    "kind": "entity",
                    "object_id": member,
                    "relation": "INCLUDES",
                    "location": "entity_id",
                    "confidence": "certain",
                }
                for member in members
            ]
            edges.extend(
                {
                    "source": f"entity:{state.entity_id}",
                    "target": f"entity:{reference['object_id']}",
                    "relation": reference["relation"],
                    "confidence": reference["confidence"],
                    "location": reference["location"],
                }
                for reference in references
            )
            for reference in missing_references(references, existing):
                findings.append(
                    {
                        "rule_id": "entity.missing_member",
                        "object_id": state.entity_id,
                        "classification": "broken_reference",
                        "confidence": 0.9,
                        "first_detected_at": None,
                        "affected_object": reference["object_id"],
                        "evidence": [
                            {
                                "kind": "missing_reference",
                                "source": "group_members",
                                "location": "entity_id",
                            }
                        ],
                    }
                )
        return edges, findings

    async def _person_inventory(
        self, existing: set[str], observed_at: datetime, preliminary: bool
    ) -> tuple[list[dict[str, str]], list[dict[str, Any]]]:
        """Link persons to their device trackers; a tracker that is gone becomes a finding.

        Only the IDs of the trackers are read, never where somebody is. One that was renamed or
        deleted is proven by the registry and reported at once. Any other (MQTT without a registry
        entry, say) may only be late, so it has to be missing for ``TRACKER_GONE_AFTER`` first.
        """
        edges: list[dict[str, str]] = []
        findings: list[dict[str, Any]] = []
        registry = er.async_get(self.hass)
        deleted = {} if preliminary else self._deleted_entities()
        remembered: dict[str, dict[str, str]] = {}
        missing: list[tuple[str, str, bool]] = []
        for state in self.hass.states.async_all("person"):
            trackers = state.attributes.get("device_trackers")
            if not isinstance(trackers, (list, tuple)):
                continue
            for tracker in dict.fromkeys(t for t in trackers if isinstance(t, str)):
                edges.append(
                    {
                        "source": f"entity:{state.entity_id}",
                        "target": f"entity:{tracker}",
                        "relation": "REFERENCES",
                        "confidence": "certain",
                        "location": "device_trackers",
                    }
                )
                if (known := registry.async_get(tracker)) is not None:
                    remembered.setdefault(state.entity_id, {})[tracker] = known.id
                if tracker not in existing:
                    missing.append(
                        (state.entity_id, tracker, state.attributes.get("editable") is False)
                    )
        if preliminary:
            return edges, []
        await self.observations.async_track_group(
            PERSON_GONE_KEY, {f"{person}|{tracker}" for person, tracker, _ in missing}, observed_at
        )
        for person, tracker, in_yaml in missing:
            evidence: dict[str, Any] = {
                "kind": "missing_reference",
                "source": "person_trackers",
                "location": "device_trackers",
                **({"person_yaml": True} if in_yaml else {}),
            }
            finding: dict[str, Any] = {
                "rule_id": "entity.missing_tracker",
                "object_id": person,
                "classification": "broken_reference",
                "confidence": 0.98,
                "first_detected_at": None,
                "affected_object": tracker,
                "evidence": [evidence],
            }
            before = self.observations.entry_references(person, PERSON_REFS_KEY)
            if registry_id := before.get(tracker):
                remembered.setdefault(person, {})[tracker] = registry_id
            current = registry.entities.get_entry(registry_id) if registry_id else None
            if current is not None:
                evidence.update(gone="renamed", new_id=current.entity_id)
                finding["suggestions"] = [current.entity_id]
            elif registry_id or tracker in deleted:
                evidence.update(gone="deleted", **_deletion_facts(deleted.get(tracker)))
            else:
                since = self.observations.since(f"{PERSON_GONE_KEY}{person}|{tracker}", "seen")
                if not since or observed_at - datetime.fromisoformat(since) < TRACKER_GONE_AFTER:
                    continue
                evidence.update(gone="missing", since=since)
            findings.append(finding)
        self.observations.remember_entry_references(remembered, observed_at, PERSON_REFS_KEY)
        return edges, findings

    async def _statistics(self) -> list[dict[str, Any]]:
        """Long-term statistics known to the recorder; empty without a recorder."""
        self._recorder_available = False
        self._statistics_readable = False
        if "recorder" not in self.hass.config.components:
            self.scan_coverage.absent("statistics", "no_recorder")
            return []
        try:
            from homeassistant.components.recorder.statistics import async_list_statistic_ids

            statistics = await async_list_statistic_ids(self.hass)
        except Exception:  # The recorder may be unavailable or still starting.
            self.scan_coverage.skipped("statistics", "not_ready")
            return []
        self._recorder_available = True
        self._statistics_readable = True
        self.scan_coverage.checked("statistics")
        return list(statistics)

    async def _energy_inventory(
        self, existing: dict[str, set[str]]
    ) -> tuple[list[dict[str, Any]], list[dict[str, str]]]:
        """Describe the Energy dashboard through the entities its preferences use."""
        if "energy" not in self.hass.config.components:
            self.scan_coverage.absent("energy", "not_set_up")
            return [], []
        try:
            from homeassistant.components.energy.data import async_get_manager

            manager = await async_get_manager(self.hass)
            preferences = manager.data
        except Exception:  # Energy is optional and may not be configured.
            self._unchecked.add("dashboard:energy")
            self.scan_coverage.skipped("energy", "unreadable")
            return [], []
        self.scan_coverage.checked("energy")
        references = extract_entity_references(
            preferences, existing["entity"], ENERGY_KEYS, "SHOWS"
        )
        if not references:
            return [], []
        edges = [
            {
                "source": "dashboard:energy",
                "target": f"entity:{reference['object_id']}",
                "relation": "SHOWS",
                "confidence": reference["confidence"],
                "location": reference["location"],
            }
            for reference in references
        ]
        dashboard = {
            "object_type": "dashboard",
            "object_id": "energy",
            "name": "Energy",
            "url_path": "energy",
            "mode": "energy",
            "view_count": 0,
            "entity_count": len({reference["object_id"] for reference in references}),
            "missing_reference_count": 0,
            "status": "active",
            "references": references,
        }
        return [dashboard], edges

    def _dashboard_action_findings(
        self,
        dashboards: list[dict[str, Any]],
        broken: list[dict[str, Any]],
        unloaded_domains: set[str],
    ) -> list[dict[str, Any]]:
        """The actions dashboards call that do not exist, each placed on its card."""
        known = {item["object_id"]: item for item in dashboards}
        found = missing_dashboard_findings(
            {
                ident: (config, known[ident].get("mode"))
                for ident, config in self._dashboard_configs.items()
            },
            self.hass.services.has_service,
            unloaded_domains,
        )
        for ident in {finding["object_id"] for finding in found}:
            # Together with the broken references of the dashboard, so that a card counts the same for all.
            same = [f for f in (*broken, *found) if f["object_id"] == ident]
            annotate_findings(same, self._dashboard_configs[ident], known[ident]["references"])
        return found

    async def yaml_structure(self) -> dict[str, Any]:
        """The includes of the configuration that lead nowhere, read now."""
        return await self.hass.async_add_executor_job(
            self._yaml_structure.check, self.hass.config.config_dir
        )

    async def _loose_references(
        self, existing: set[str]
    ) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
        """What the configuration files, voice assistants and voice commands name that is gone.

        Their objects exist only to carry these findings: an object without one is not listed.
        """
        structure = await self.yaml_structure()
        if not structure["complete"]:
            self._unchecked.add("config_file")
        objects, findings = structure_findings(structure["missing"])
        deleted = self._deleted_entities()

        def facts(entity_id: str) -> dict[str, str]:
            return _deletion_facts(deleted.get(entity_id))

        sources: tuple[tuple[str, Callable[[], Any]], ...] = (
            ("assistant", lambda: assistant_findings(assistants(self.hass), facts)),
            (
                "intent",
                lambda: intent_findings(
                    intent_entities(self.hass), existing | self._created_scenes, facts
                ),
            ),
        )
        for kind, read in sources:
            try:
                more_objects, more_findings = read()
            except Exception:  # noqa: BLE001 - inner parts of Home Assistant; the scan goes on without them
                _LOGGER.debug("Could not read the %s data", kind, exc_info=True)
                self._unchecked.add(kind)
                continue
            objects += more_objects
            findings += more_findings
        return objects, findings

    async def _card_findings(self, dashboards: list[dict[str, Any]]) -> list[dict[str, Any]]:
        """The custom cards of the dashboards no file brings; each dashboard learns its card sources."""
        names = {
            name for config in self._dashboard_configs.values() for name in custom_cards(config)
        }
        self._open_cards = None
        resources = await read_resources(self.hass) if names else []
        if resources is None:
            return []
        modules = [
            str(url)
            for key in ("frontend_extra_module_url", "frontend_extra_js_url_es5")
            for url in getattr(self.hass.data.get(key), "urls", ())
        ]
        sources = await self.hass.async_add_executor_job(
            self._card_sources.find,
            self.hass.config.config_dir,
            [resource["url"] for resource in resources],
            modules,
            names,
        )
        self._open_cards = {name for name, card in sources.items() if card["state"] == "unknown"}
        for item in dashboards:
            config = self._dashboard_configs.get(item["object_id"])
            item["card_sources"] = [
                {"card": name, **sources[name]} for name in sorted(custom_cards(config))
            ]
        return missing_card_findings(
            self._dashboard_configs, sources, store_kind(self.hass) is not None
        )

    async def _dashboard_inventory(
        self, existing: dict[str, set[str]]
    ) -> tuple[list[dict[str, Any]], list[dict[str, str]], list[dict[str, Any]]]:
        """Read dashboard configurations and link the entities they show."""
        try:
            from homeassistant.components.lovelace.const import LOVELACE_DATA
        except ImportError:
            self._unchecked.add("dashboard")
            self.scan_coverage.skipped("dashboards", "unavailable")
            return [], [], []
        lovelace = self.hass.data.get(LOVELACE_DATA)
        if lovelace is None:
            self._unchecked.add("dashboard")
            self.scan_coverage.skipped("dashboards", "not_ready")
            return [], [], []

        dashboards: list[dict[str, Any]] = []
        edges: list[dict[str, str]] = []
        findings: list[dict[str, Any]] = []
        configs: dict[str, Any] = {}
        self._dashboard_configs = configs
        unreadable: list[dict[str, str]] = []
        for url_path, dashboard in lovelace.dashboards.items():
            try:
                config = await dashboard.async_load(False)
            except Exception as err:  # Missing or invalid dashboards have nothing to read.
                # One that had findings before and cannot be read now has not become clean.
                self._unchecked.add(f"dashboard:{url_path or 'lovelace'}")
                reason = _dashboard_failure(err)
                if reason != "auto_generated":  # Nothing was saved, so there is nothing to miss.
                    unreadable.append({"id": url_path or "lovelace", "reason": reason})
                continue
            object_id = url_path or "lovelace"
            configs[object_id] = config
            references = extract_dashboard_references(config, existing["entity"])
            edges.extend(
                {
                    "source": f"dashboard:{object_id}",
                    "target": f"entity:{reference['object_id']}",
                    "relation": reference["relation"],
                    "confidence": reference["confidence"],
                    "location": reference["location"],
                }
                for reference in references
            )
            missing = missing_references(references, existing)
            broken = _missing_findings("dashboard", object_id, missing, existing["entity"])
            annotate_findings(broken, config, references)
            findings.extend(broken)
            settings = getattr(dashboard, "config", None) or {}
            views = config["views"] if isinstance(config.get("views"), list) else []
            dashboards.append(
                {
                    "object_type": "dashboard",
                    "object_id": object_id,
                    "name": settings.get("title") or config.get("title") or object_id,
                    "url_path": url_path,
                    "mode": getattr(dashboard, "mode", None),
                    "view_count": len(views),
                    "entity_count": len({ref["object_id"] for ref in references}),
                    "missing_reference_count": len(missing),
                    "status": "active",
                    "references": references,
                }
            )
        try:
            lovelace.resources.async_items()
            resources_known = True
        except Exception:  # noqa: BLE001 - only the cards without a source cannot be looked for
            resources_known = False
        for item in dashboards:
            item["health"] = dashboard_health(configs[item["object_id"]])
        if unreadable:
            self.scan_coverage.partial(
                "dashboards",
                "unreadable",
                read=len(dashboards),
                failed=len(unreadable),
                items=unreadable,
            )
        elif not resources_known:
            self.scan_coverage.partial("dashboards", "resources_unknown")
        else:
            self.scan_coverage.checked("dashboards")
        return dashboards, edges, findings

    def _scene_inventory(
        self, existing: dict[str, set[str]]
    ) -> tuple[list[dict[str, Any]], list[dict[str, str]], list[dict[str, Any]]]:
        """Describe scenes through the entities listed in their state attributes."""
        scenes: list[dict[str, Any]] = []
        edges: list[dict[str, str]] = []
        findings: list[dict[str, Any]] = []
        registry = er.async_get(self.hass)
        for state in self.hass.states.async_all("scene"):
            registry_entry = registry.async_get(state.entity_id)
            listed = state.attributes.get("entity_id", ())
            # A scene from a custom integration may list anything; only names can be linked.
            entity_ids = [
                value
                for value in (listed if isinstance(listed, (list, tuple)) else ())
                if value and isinstance(value, str)
            ]
            references = [
                {
                    "kind": "entity",
                    "object_id": entity_id,
                    "relation": "TARGETS",
                    "location": "entities",
                    "confidence": "certain",
                }
                for entity_id in entity_ids
            ]
            edges.extend(
                {
                    "source": f"scene:{state.entity_id}",
                    "target": f"entity:{reference['object_id']}",
                    "relation": reference["relation"],
                    "confidence": reference["confidence"],
                    "location": reference["location"],
                }
                for reference in references
            )
            missing = missing_references(references, existing)
            findings.extend(
                _missing_findings("scene", state.entity_id, missing, existing["entity"])
            )
            scenes.append(
                {
                    "object_type": "scene",
                    "object_id": state.entity_id,
                    "name": state.attributes.get("friendly_name", state.entity_id),
                    "status": "unavailable" if state.state == "unavailable" else "active",
                    "state": state.state,
                    "scene_id": state.attributes.get("id"),
                    "device_id": registry_entry.device_id if registry_entry else None,
                    "entities": entity_ids,
                    "entity_count": len(entity_ids),
                    "missing_reference_count": len(missing),
                    "references": references,
                }
            )
        return scenes, edges, findings
