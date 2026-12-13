"""Quality policies: rules you switch on, and the objects that break them.

Only reads. A policy violation is a hint about tidiness, never a defect: it is not part of the
findings, the health ring, the repair hints or the sensors. All rules are off until switched on.
A violation is hidden through the label ``housekeeper_ignore`` on the object or through the ignore
list of Housekeeper (the key is ``policy.<rule>|<object id>|``).
"""

from __future__ import annotations

import re
from collections.abc import Mapping
from datetime import UTC, datetime
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers.storage import Store

from . import policy_rules as rules_more
from .const import DOMAIN, IGNORE_LABEL, POLICIES_STORAGE_KEY, STORAGE_VERSION
from .dashboard_analysis import HELPER_DOMAINS
from .hygiene import finding_key
from .payloads import PoliciesResult

SAVE_DELAY = 10
ITEM_LIMIT = 200
RULES = (
    "entity_area",
    "device_area",
    "automation_description",
    "battery_device",
    "duplicate_name",
    "automation_label",
    "naming_scheme",
    "state_rate",
    "entity_id_suffix",
    "entity_id_address",
    "default_name",
    "script_description",
    "script_label",
    "device_model",
    "area_empty",
    "label_unused",
    "automation_error_handling",
    "automation_triggers",
    "automation_literal_ids",
    "template_unused",
    "helper_write_only",
    "helper_area",
    "input_select_options",
    "statistic_helper_source",
    "helper_cycle",
    "helper_duplicate",
    "group_members",
    "input_number_config",
    "template_guard",
    "template_attribute",
    "template_no_unique_id",
    "automation_self_trigger",
    "turn_on_only",
    "exposure_sensitive",
    "battery_no_automation",
    "recorder_unused",
    "recorder_retention",
    "statistics_unit",
    "statistics_class",
    "dashboard_navigation",
    "dashboard_disabled_entities",
    "dashboard_duplicate_cards",
    "dashboard_size",
    "dashboard_custom_cards",
    "http_trusted_networks",
    "http_external_url",
    "http_proxies",
    "user_inactive",
    "user_old_tokens",
    "user_dead_tokens",
    "companion_silent",
    "hacs_archived",
    "hacs_blocked",
)
# Rules that wait for numbers the Recorder views keep; they never start a recorder query themselves.
NEEDS_LOAD = ("state_rate", "recorder_unused")
NEEDS_DB = ("recorder_retention",)
LIMIT_DEFAULT = 5000
# The limits a person can set: rule (or part of a rule) -> default, lowest, highest.
LIMITS: dict[str, tuple[int, int, int]] = {
    "state_rate": (LIMIT_DEFAULT, 100, 100000),
    "automation_triggers": (rules_more.TRIGGER_LIMIT, 1, 500),
    "dashboard_size": (rules_more.DASHBOARD_CARDS, 10, 5000),
    "recorder_unused": (rules_more.RECORDER_MIN_PER_DAY, 10, 100000),
    "recorder_retention": (rules_more.RETENTION_DAYS, 1, 3650),
    "recorder_retention_gb": (rules_more.RETENTION_BYTES // 1024**3, 1, 1000),
    "user_inactive": (rules_more.ACCOUNT_DAYS, 1, 3650),
    "user_old_tokens": (rules_more.ACCOUNT_DAYS, 1, 3650),
    "companion_silent": (rules_more.COMPANION_DAYS, 1, 3650),
}
PREFIX_LIMIT = 10
DOMAIN_SHAPE = re.compile(r"^[a-z0-9_]{1,40}$")
PREFIX_SHAPE = re.compile(r"^[a-z0-9_]{1,30}$")
ALSO_LIMIT = 3
KEY_PREFIX = "policy."


def policy_key(rule: str, object_id: str) -> str:
    """The ignore-list key of one violation; same shape as the key of a finding."""
    return finding_key({"rule_id": f"{KEY_PREFIX}{rule}", "object_id": object_id})


def _fits(rule: str, value: Any) -> bool:
    _, low, high = LIMITS[rule]
    return isinstance(value, int) and not isinstance(value, bool) and low <= value <= high


class PolicyStore:
    """Which rules are switched on."""

    def __init__(self, hass: HomeAssistant) -> None:
        self._store: Store[dict[str, Any]] = Store(hass, STORAGE_VERSION, POLICIES_STORAGE_KEY)
        self.enabled: set[str] = set()
        self.prefixes: dict[str, str] = {}  # domain -> the prefix its entity ids must start with
        self.limits = {rule: default for rule, (default, _, _) in LIMITS.items()}

    async def async_load(self) -> None:
        """Load the switches; anything that is not a known rule set to ``true`` is dropped."""
        data = await self._store.async_load()
        if not isinstance(data, dict):
            return
        if isinstance(data.get("enabled"), dict):
            self.enabled = {
                rule for rule, on in data["enabled"].items() if rule in RULES and on is True
            }
        stored = data.get("limits")
        stored = dict(stored) if isinstance(stored, dict) else {}
        stored["state_rate"] = data.get("limit")  # the key of the one limit older versions know
        for rule, value in stored.items():
            if rule in LIMITS and _fits(rule, value):
                self.limits[rule] = value
        if isinstance(data.get("prefixes"), dict):
            self.prefixes = {
                domain: prefix
                for domain, prefix in data["prefixes"].items()
                if isinstance(domain, str)
                and isinstance(prefix, str)
                and DOMAIN_SHAPE.match(domain)
                and PREFIX_SHAPE.match(prefix)
            }
            self.prefixes = dict(sorted(self.prefixes.items())[:PREFIX_LIMIT])

    def set_enabled(self, rule: str, on: bool) -> None:
        """Switch one rule and persist the change."""
        if rule not in RULES:
            raise ValueError(rule)
        if on == (rule in self.enabled):
            return
        (self.enabled.add if on else self.enabled.discard)(rule)
        self._store.async_delay_save(self._data, SAVE_DELAY)

    def set_prefix(self, domain: str, prefix: str) -> None:
        """Set the prefix for a domain; an empty prefix removes it. Raises ``ValueError`` on bad input."""
        if not DOMAIN_SHAPE.match(domain):
            raise ValueError(domain)
        if not prefix:
            if self.prefixes.pop(domain, None) is not None:
                self._store.async_delay_save(self._data, SAVE_DELAY)
            return
        if not PREFIX_SHAPE.match(prefix):
            raise ValueError(prefix)
        if domain not in self.prefixes and len(self.prefixes) >= PREFIX_LIMIT:
            raise ValueError("too many prefixes")
        if self.prefixes.get(domain) != prefix:
            self.prefixes[domain] = prefix
            self._store.async_delay_save(self._data, SAVE_DELAY)

    @property
    def limit(self) -> int:
        """State changes per entity and day from which the state_rate rule counts."""
        return self.limits["state_rate"]

    def set_limit(self, value: int, rule: str = "state_rate") -> None:
        """Set the limit of a rule. Raises ``ValueError`` outside the range."""
        if rule not in LIMITS or not _fits(rule, value):
            raise ValueError(value)
        if value != self.limits[rule]:
            self.limits[rule] = value
            self._store.async_delay_save(self._data, SAVE_DELAY)

    def _data(self) -> dict[str, Any]:
        return {
            "limit": self.limit,
            "limits": {
                rule: value
                for rule, value in sorted(self.limits.items())
                if rule != "state_rate" and value != LIMITS[rule][0]
            },
            "enabled": {rule: True for rule in sorted(self.enabled)},
            "prefixes": dict(sorted(self.prefixes.items())),
        }


def _entity_area(objects: dict[str, dict[str, Any]], devices: dict[str, dict[str, Any]]):
    """Physical entities: with a device, no category, not disabled, and no area of their own or from the device."""
    for item in objects.values():
        device = devices.get(item.get("device_id") or "")
        if (
            device is None
            or item.get("disabled_by")
            or item.get("entity_category")
            or device.get("entry_type") == "service"
            or item.get("area_id")
            or device.get("area_id")
        ):
            continue
        yield item


def _device_area(devices: dict[str, dict[str, Any]]):
    """Devices that are used, not services, not sub-devices, without an area."""
    for item in devices.values():
        if (
            item.get("status") == "active"
            and item.get("device_kind") != "child"
            and item.get("entry_type") != "service"
            and not item.get("area_id")
        ):
            yield item


def _automation_description(automations: list[dict[str, Any]]):
    """Automations with a configuration but an empty description."""
    for item in automations:
        if (
            item.get("source") != "state_fallback"
            and not str(item.get("description") or "").strip()
        ):
            yield item


def _battery_device(entities: dict[str, dict[str, Any]]):
    """Battery entities that belong to no device."""
    for item in entities.values():
        if (
            item.get("device_class") == "battery"
            and not item.get("device_id")
            and not item.get("disabled_by")
        ):
            yield item


def _duplicate_name(
    entities: dict[str, dict[str, Any]], display_names: Mapping[str, str] | None = None
):
    """Active entities that share a display name with another active entity of the same domain."""
    groups: dict[tuple[str, str], list[dict[str, Any]]] = {}
    for item in entities.values():
        # The name people see. The registry name of a device's entity is often just "Battery".
        shown = item.get("name") if display_names is None else display_names.get(item["object_id"])
        name = str(shown or "").strip().casefold()
        if not name or name == item["object_id"] or item.get("disabled_by"):
            continue
        item = {**item, "name": shown}
        groups.setdefault((item["object_id"].split(".", 1)[0], name), []).append(item)
    for group in groups.values():
        if len(group) > 1:
            for item in group:
                others = sorted(i["object_id"] for i in group if i is not item)
                yield {**item, "also": others[:ALSO_LIMIT]}


def _automation_label(automations: list[dict[str, Any]], with_labels: dict[str, bool]):
    """Automations that can carry a label (they are in the entity registry) and carry none."""
    for item in automations:
        if with_labels.get(item["object_id"]) is False:
            yield item


def _naming_scheme(entities: dict[str, dict[str, Any]], prefixes: dict[str, str]):
    """Entities whose id does not start with the prefix chosen for their domain."""
    for item in entities.values():
        domain, _, name = item["object_id"].partition(".")
        prefix = prefixes.get(domain)
        if prefix and not name.startswith(prefix) and not item.get("disabled_by"):
            yield {**item, "expected": prefix}


def _state_rate(entities: dict[str, dict[str, Any]], rates: dict[str, int], limit: int):
    """Entities that changed state at least ``limit`` times a day in the last calculated load numbers."""
    for entity_id, per_day in rates.items():
        item = entities.get(entity_id)
        if item is not None and per_day >= limit and not item.get("disabled_by"):
            yield {**item, "rate": per_day}


def evaluate(
    snapshot: dict[str, Any],
    enabled: set[str] | frozenset[str],
    ignored_keys: set[str],
    labelled: set[str],
    automation_labels: dict[str, bool] | None = None,
    prefixes: dict[str, str] | None = None,
    rates: dict[str, int] | None = None,
    limit: int = LIMIT_DEFAULT,
    extra: dict[str, Any] | None = None,
) -> PoliciesResult:
    """Violations per rule. ``labelled`` holds the object ids that carry the ignore label.

    ``automation_labels`` maps an automation to whether it carries any label (only automations in
    the entity registry can carry one); ``prefixes`` is the naming scheme per domain. ``extra`` holds
    what some rules need from outside the snapshot: ``used_labels``, ``exposed`` (entity id to the
    assistants that reach it), ``battery_percent`` and ``db`` (the kept database numbers or ``None``).
    """
    extra = extra or {}
    excepted = extra.get("excepted") or frozenset()
    by_type: dict[str, list[dict[str, Any]]] = {}
    for item in snapshot["objects"]:
        by_type.setdefault(item["object_type"], []).append(item)
    entities = {i["object_id"]: i for i in by_type.get("entity", [])}
    devices = {i["object_id"]: i for i in by_type.get("device", [])}
    integrations = by_type.get("config_entry", [])
    automations = by_type.get("automation", [])
    scripts = by_type.get("script", [])
    dashboards = by_type.get("dashboard", [])
    labels_of = automation_labels or {}
    edges = snapshot.get("edges", [])
    exposed = extra.get("exposed") or {}
    # What a voice assistant may use counts as used.
    used = rules_more.referenced(edges) | set(exposed)
    reacted = rules_more.referenced(edges, ("automation", "script"))
    limits = {rule: default for rule, (default, _, _) in LIMITS.items()}
    limits |= extra.get("limits") or {}
    limits["state_rate"] = limit
    auth = extra.get("auth") or {}
    now = extra.get("now") or datetime.now(UTC)
    found = {
        "entity_id_suffix": lambda: rules_more.entity_id_suffix(entities),
        "entity_id_address": lambda: rules_more.entity_id_address(entities),
        "default_name": lambda: rules_more.default_name(automations, scripts),
        "script_description": lambda: rules_more.script_description(scripts),
        "script_label": lambda: rules_more.script_label(scripts, labels_of),
        "device_model": lambda: rules_more.device_model(devices),
        "area_empty": lambda: rules_more.area_empty(by_type.get("area", []), entities, devices),
        "label_unused": lambda: rules_more.label_unused(
            by_type.get("label", []), extra.get("used_labels") or set(), IGNORE_LABEL
        ),
        "automation_error_handling": lambda: rules_more.automation_error_handling(automations),
        "automation_triggers": lambda: rules_more.automation_triggers(
            automations, limits["automation_triggers"]
        ),
        "automation_literal_ids": lambda: rules_more.automation_literal_ids(automations),
        "automation_self_trigger": lambda: rules_more.automation_self_trigger(automations),
        "helper_cycle": lambda: rules_more.helper_cycle(
            integrations, entities, snapshot.get("edges", [])
        ),
        "input_select_options": lambda: rules_more.input_select_options(entities, automations),
        "statistic_helper_source": lambda: rules_more.statistic_helper_source(
            extra.get("statistic_helpers") or [], entities
        ),
        "helper_area": lambda: rules_more.helper_area(entities, devices),
        "helper_duplicate": lambda: rules_more.helper_duplicate(extra.get("helper_entries") or []),
        "group_members": lambda: rules_more.group_members(
            extra.get("helper_entries") or [], entities, extra.get("state_ids") or frozenset()
        ),
        "input_number_config": lambda: rules_more.input_number_config(entities),
        "helper_write_only": lambda: rules_more.helper_write_only(
            entities, snapshot.get("edges", [])
        ),
        "template_unused": lambda: rules_more.template_unused(integrations, entities, used),
        "template_guard": lambda: rules_more.template_guard(extra.get("templates") or []),
        "template_attribute": lambda: rules_more.template_attribute(
            extra.get("templates") or [], extra.get("template_attributes") or {}
        ),
        "template_no_unique_id": lambda: rules_more.template_no_unique_id(
            extra.get("template_no_unique_id") or []
        ),
        "turn_on_only": lambda: rules_more.turn_on_only(automations, scripts, entities),
        "exposure_sensitive": lambda: rules_more.exposure_sensitive(exposed, entities),
        "battery_no_automation": lambda: rules_more.battery_no_automation(
            entities,
            reacted,
            extra.get("battery_percent", 20),
            extra.get("battery_low_volts") or [],
        ),
        "http_trusted_networks": lambda: rules_more.http_trusted_networks(extra.get("http") or {}),
        "http_external_url": lambda: rules_more.http_external_url(extra.get("http") or {}),
        "http_proxies": lambda: rules_more.http_proxies(extra.get("http") or {}),
        "user_inactive": lambda: rules_more.user_inactive(auth, now, limits["user_inactive"]),
        "user_old_tokens": lambda: rules_more.user_old_tokens(auth, now, limits["user_old_tokens"]),
        "user_dead_tokens": lambda: rules_more.user_dead_tokens(auth, now),
        "companion_silent": lambda: rules_more.companion_silent(
            devices, entities, now, limits["companion_silent"]
        ),
        "hacs_archived": lambda: rules_more.hacs_archived(integrations),
        "hacs_blocked": lambda: rules_more.hacs_blocked(integrations),
        "recorder_unused": lambda: rules_more.recorder_unused(
            entities, rates or {}, used, limits["recorder_unused"]
        ),
        "recorder_retention": lambda: rules_more.recorder_retention(
            extra.get("db") or {},
            limits["recorder_retention"],
            limits["recorder_retention_gb"] * 1024**3,
        ),
        "statistics_unit": lambda: rules_more.statistics_issue(
            "unit", snapshot.get("statistic_issues") or [], entities
        ),
        "statistics_class": lambda: rules_more.statistics_issue(
            "class", snapshot.get("statistic_issues") or [], entities
        ),
        "dashboard_navigation": lambda: rules_more.dashboard_navigation(dashboards),
        "dashboard_disabled_entities": lambda: rules_more.dashboard_disabled_entities(
            dashboards, entities
        ),
        "dashboard_duplicate_cards": lambda: rules_more.dashboard_duplicate_cards(dashboards),
        "dashboard_size": lambda: rules_more.dashboard_size(dashboards, limits["dashboard_size"]),
        "dashboard_custom_cards": lambda: rules_more.dashboard_custom_cards(dashboards),
        "entity_area": lambda: _entity_area(entities, devices),
        "device_area": lambda: _device_area(devices),
        "automation_description": lambda: _automation_description(by_type.get("automation", [])),
        "battery_device": lambda: _battery_device(entities),
        "duplicate_name": lambda: _duplicate_name(entities, extra.get("display_names")),
        "automation_label": lambda: _automation_label(
            by_type.get("automation", []), automation_labels or {}
        ),
        "naming_scheme": lambda: _naming_scheme(entities, prefixes or {}),
        "state_rate": lambda: _state_rate(entities, rates or {}, limit),
    }
    rules: list[dict[str, Any]] = []
    for rule in RULES:
        if rule not in enabled:
            rules.append({"id": rule, "enabled": False, "count": 0, "ignored": 0, "items": []})
            continue
        if (rule in NEEDS_LOAD and rates is None) or (rule in NEEDS_DB and extra.get("db") is None):
            # Never calculated: the rule waits for the load numbers instead of starting a recorder query.
            rules.append(
                {
                    "id": rule,
                    "enabled": True,
                    "count": 0,
                    "ignored": 0,
                    "items": [],
                    "pending": True,
                }
            )
            continue
        items, ignored = [], 0
        for item in found[rule]():
            key = policy_key(rule, item["object_id"])
            hidden = (
                item["object_id"] in labelled
                or item["object_id"] in excepted
                or key in ignored_keys
            )
            ignored += hidden
            items.append(
                {
                    "object_type": item["object_type"],
                    "object_id": item["object_id"],
                    "name": item.get("name") or item["object_id"],
                    "key": key,
                    "ignored": bool(hidden),
                    "by": "label"
                    if item["object_id"] in labelled
                    else "rule"
                    if item["object_id"] in excepted
                    else "user"
                    if hidden
                    else None,
                    "ignore_info": (extra.get("decisions") or {}).get(key),
                    "resurfaced": key in (extra.get("due") or ()),
                    **{
                        k: item[k]
                        for k in (
                            "also",
                            "expected",
                            "rate",
                            "keep_days",
                            "db_bytes",
                            "days",
                            "idle_days",
                        )
                        if k in item
                    },
                }
            )
        items.sort(key=lambda i: (i["ignored"], i["name"].casefold(), i["object_id"]))
        rules.append(
            {
                "id": rule,
                "enabled": True,
                "count": len(items) - ignored,
                "ignored": ignored,
                "items": items[:ITEM_LIMIT],
            }
        )
    return {
        "available": True,
        "rules": rules,  # type: ignore[typeddict-item]
        "violations": sum(r["count"] for r in rules),
        "enabled": len(enabled),
        "prefixes": dict(prefixes or {}),
        "limit": limit,
        "limits": {
            rule: {"value": limits[rule], "min": low, "max": high}
            for rule, (_, low, high) in LIMITS.items()
        },
    }


def policies(
    hass: HomeAssistant,
    snapshot: dict[str, Any],
    store: PolicyStore,
    ignored: Any,
    replies: Any = None,
    battery_percent: int = 20,
    auth: dict[str, Any] | None = None,
) -> PoliciesResult:
    """The result for the panel: the rules, how many objects break each, and which are hidden."""
    from homeassistant.helpers import entity_registry as er

    registry = er.async_get(hass)
    labelled = {
        item["object_id"]
        for item in snapshot["objects"]
        if item["object_type"] in ("entity", "device")
        and IGNORE_LABEL in (item.get("labels") or [])
    }
    excepted = {
        item["object_id"]
        for item in snapshot["objects"]
        if item["object_type"] in ("entity", "device") and item.get("excepted")
    }
    for item in snapshot["objects"]:
        if item["object_type"] in ("automation", "script"):
            entry = registry.async_get(item["object_id"])
            if entry is not None and IGNORE_LABEL in entry.labels:
                labelled.add(item["object_id"])
    with_labels = {}
    for item in snapshot["objects"]:
        if item["object_type"] in ("automation", "script"):
            entry = registry.async_get(item["object_id"])
            if entry is not None:
                with_labels[item["object_id"]] = bool(entry.labels)
    facts = _extra(hass, snapshot, store, registry, replies, battery_percent)
    object_ids = (
        [item["object_id"] for item in snapshot["objects"]]
        # YAML template entities without a unique id are in no registry, so not in the snapshot.
        + [item["object_id"] for item in facts.get("template_no_unique_id") or []]
        + list(rules_more.SYSTEM_OBJECTS)
        + [user["id"] for user in (auth or {}).get("users") or []]
    )
    keys: set[str] = set()
    due: set[str] = set()
    for rule in RULES:
        for object_id in object_ids:
            key = policy_key(rule, object_id)  # built once: two lookups share it
            if ignored.is_ignored(key):
                keys.add(key)
            elif ignored.is_due(key):
                due.add(key)
    decisions = {key: ignored.info(key) for key in keys}
    return evaluate(
        snapshot,
        store.enabled,
        keys,
        labelled,
        with_labels,
        store.prefixes,
        stored_rates(replies),
        store.limit,
        {
            **facts,
            "limits": dict(store.limits),
            "auth": auth,
            "decisions": decisions,
            "due": due,
            "excepted": excepted,
        },
    )


def _extra(
    hass: HomeAssistant,
    snapshot: dict[str, Any],
    store: PolicyStore,
    registry: Any,
    replies: Any,
    battery_percent: int,
) -> dict[str, Any]:
    """What some rules need from outside the snapshot; each part only when its rule is on."""
    from homeassistant.helpers import area_registry as ar
    from homeassistant.helpers import device_registry as dr

    from .exposure import exposure
    from .inventory import _registry_entries

    extra: dict[str, Any] = {
        "battery_percent": battery_percent,
        "battery_low_volts": snapshot["meta"].get("low_voltage_ids") or [],
    }
    if "label_unused" in store.enabled:
        used = {label for entry in registry.entities.values() for label in entry.labels}
        used |= {
            label for dev in _registry_entries(dr.async_get(hass).devices) for label in dev.labels
        }
        used |= {label for area in ar.async_get(hass).async_list_areas() for label in area.labels}
        extra["used_labels"] = used
    if store.enabled & {"exposure_sensitive", "template_unused", "recorder_unused"}:
        result = exposure(hass, snapshot)
        extra["exposed"] = {
            row["entity_id"]: row["assistants"] for row in result["exposed_entities"]
        }
    if store.enabled & {"helper_duplicate", "group_members"}:
        extra["helper_entries"] = [
            {
                "object_type": "config_entry",
                "object_id": entry.entry_id,
                "name": entry.title,
                "domain": entry.domain,
                "options": dict(entry.options or {}),
            }
            for domain in HELPER_DOMAINS - {DOMAIN}
            for entry in hass.config_entries.async_entries(domain)
        ]
    if "group_members" in store.enabled:
        extra["state_ids"] = set(hass.states.async_entity_ids())
    if "duplicate_name" in store.enabled:
        extra["display_names"] = {state.entity_id: state.name for state in hass.states.async_all()}
    if "statistic_helper_source" in store.enabled:
        extra["statistic_helpers"] = [
            {
                "object_type": "config_entry",
                "object_id": entry.entry_id,
                "name": entry.title,
                "domain": entry.domain,
                "source": entry.options.get("source"),
            }
            for domain in ("utility_meter", "integration", "derivative")
            for entry in hass.config_entries.async_entries(domain)
        ]
    if store.enabled & {"template_guard", "template_attribute", "template_no_unique_id"}:
        extra.update(template_facts(hass, store.enabled))
    if store.enabled & {"http_trusted_networks", "http_external_url", "http_proxies"}:
        extra["http"] = http_facts(hass)
    kept = getattr(replies, "replies", {}).get("db_health")
    if isinstance(kept, dict) and "db_bytes" in kept:
        extra["db"] = kept
    return extra


def _template_strings(value: Any) -> list[str]:
    """Every string of the options of a template helper that holds a template."""
    if isinstance(value, str):
        return [value] if "{{" in value or "{%" in value else []
    if isinstance(
        value, Mapping
    ):  # the options of a config entry are a read-only mapping, not a dict
        value = list(value.values())
    if isinstance(value, list):
        return [text for part in value for text in _template_strings(part)]
    return []


def _live_attributes(hass: HomeAssistant, templates: list[dict[str, Any]]) -> dict[str, set[str]]:
    """The attribute names of the entities the templates read an attribute of.

    Left out: an entity that is off, unavailable, unknown or missing, and one with nothing besides its
    name; their attributes may only be absent for the moment.
    """
    found: dict[str, set[str]] = {}
    for item in templates:
        for entity_id, _ in rules_more.attribute_refs(item.get("text") or ""):
            state = hass.states.get(entity_id)
            if state is None or state.state in ("off", "unavailable", "unknown"):
                continue
            names = set(state.attributes) - {"friendly_name"}
            if names:
                found[entity_id] = names
    return found


def template_facts(hass: HomeAssistant, enabled: Any) -> dict[str, Any]:
    """The state templates of template helpers and the template entities that have no unique id."""
    facts: dict[str, Any] = {}
    if enabled & {"template_guard", "template_attribute"}:
        facts["templates"] = [
            {
                "object_type": "config_entry",
                "object_id": entry.entry_id,
                "name": entry.title,
                "state": entry.options.get("state"),
                "text": "\n".join(_template_strings(entry.options)),
            }
            for entry in hass.config_entries.async_entries("template")
        ]
    if "template_attribute" in enabled:
        facts["template_attributes"] = _live_attributes(hass, facts.get("templates") or [])
    if "template_no_unique_id" in enabled:
        from homeassistant.helpers import entity_platform

        found: list[dict[str, Any]] = []
        try:
            for platform in entity_platform.async_get_platforms(hass, "template"):
                for entity in platform.entities.values():
                    if entity.unique_id is None and entity.entity_id:
                        state = hass.states.get(entity.entity_id)
                        name = state.attributes.get("friendly_name") if state else None
                        found.append(
                            {
                                "object_type": "entity",
                                "object_id": entity.entity_id,
                                "name": name or entity.entity_id,
                            }
                        )
        except Exception:  # noqa: BLE001 - a platform that cannot be read means no hint, not an error
            found = []
        facts["template_no_unique_id"] = found
    return facts


def http_facts(hass: HomeAssistant) -> dict[str, Any]:
    """What the running Home Assistant says about how it can be reached; a key is left out when
    it cannot be read, so its rule reports nothing. Only networks and the host are kept."""
    facts: dict[str, Any] = {"external_url": getattr(hass.config, "external_url", None)}
    proxies = getattr(getattr(hass, "http", None), "trusted_proxies", None)
    if proxies is not None:
        facts["trusted_proxies"] = [str(net) for net in proxies]
    providers = getattr(getattr(hass, "auth", None), "auth_providers", None)
    if providers is not None:
        trusted = [p for p in providers if getattr(p, "type", None) == "trusted_networks"]
        facts["trusted_networks"] = [
            str(net) for p in trusted for net in getattr(p, "trusted_networks", [])
        ]
        facts["bypass_login"] = any(
            (getattr(p, "config", None) or {}).get("allow_bypass_login") for p in trusted
        )
    return facts


USER_RULES = frozenset({"user_inactive", "user_old_tokens", "user_dead_tokens"})


async def auth_facts(hass: HomeAssistant, enabled: Any) -> dict[str, Any] | None:
    """The people of this Home Assistant and their tokens, or ``None`` when no account rule is on.

    Only names, dates and the kind of a token are kept: never a token value, never an address.
    Accounts the system made for itself (Supervisor, add-ons) are left out.
    """
    from .sensitive_fields import account_facts

    if not USER_RULES & set(enabled):
        return None
    try:
        return {"users": await account_facts(hass)}
    except Exception:  # noqa: BLE001 - no readable accounts, no hints
        return None


def stored_rates(replies: Any) -> dict[str, int] | None:
    """Changes per day and entity from the newest kept load reply; ``None`` if there is none.

    Only reads what the load view already kept; it never starts a recorder query.
    """
    kept = [
        reply
        for key, reply in getattr(replies, "replies", {}).items()
        if key.startswith("storms:") and isinstance(reply.get("entities"), list)
    ]
    if not kept:
        return None
    newest = max(kept, key=lambda r: r.get("computed_at", 0))
    return {
        row["entity_id"]: int(row["per_day"])
        for row in newest["entities"]
        if isinstance(row.get("entity_id"), str) and isinstance(row.get("per_day"), (int, float))
    }
