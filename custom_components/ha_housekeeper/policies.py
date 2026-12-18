"""Quality policies: rules you switch on, and the objects that break them.

Only reads. A policy violation is a hint about tidiness, never a defect: it is not part of the
findings, the health ring, the repair hints or the sensors. All rules are off until switched on.
A violation is hidden through the label ``housekeeper_ignore`` on the object or through the ignore
list of Housekeeper (the key is ``policy.<rule>|<object id>|``).
"""

from __future__ import annotations

import re
from collections.abc import Callable, Mapping
from datetime import UTC, datetime
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers.storage import Store

from . import policy_rules as rules_more
from .archived import archived_items
from .const import DOMAIN, IGNORE_LABEL, POLICIES_STORAGE_KEY, STORAGE_VERSION
from .dashboard_analysis import HELPER_DOMAINS
from .hacs import hacs_repositories, store_kind
from .hygiene import finding_key
from .payloads import PoliciesResult

SAVE_DELAY = 10
PREVIEW_ITEMS = 5  # examples of a rule that is off
ITEM_LIMIT = 1000  # violations listed per rule; the count stays exact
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
    "automation_triggers",
    "automation_literal_ids",
    "template_unused",
    "helper_write_only",
    "helper_area",
    "statistic_helper_source",
    "helper_cycle",
    "helper_duplicate",
    "group_members",
    "template_guard",
    "template_no_unique_id",
    "turn_on_only",
    "exposure_sensitive",
    "battery_no_automation",
    "recorder_unused",
    "recorder_retention",
    "statistics_unit",
    "statistics_class",
    "dashboard_disabled_entities",
    "dashboard_duplicate_cards",
    "dashboard_size",
    "user_inactive",
    "user_old_tokens",
    "user_dead_tokens",
    "companion_silent",
    "hacs_archived",
    "hacs_blocked",
    "resource_dead",
)
# Rules that conclude from signs instead of reading a fact, so they can be wrong.
ESTIMATES = frozenset(
    {
        "automation_literal_ids",
        "turn_on_only",
        "battery_no_automation",
        "template_unused",
        "template_guard",
        "helper_write_only",
        "statistic_helper_source",
    }
)
# Rules that are on until somebody switches them off; all others start off.
DEFAULT_ON = frozenset(
    {
        "hacs_archived",
        "hacs_blocked",
        "dashboard_disabled_entities",
        "statistics_unit",
        "statistics_class",
        "resource_dead",
        "user_dead_tokens",
    }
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
    "user_inactive": (rules_more.ACCOUNT_DAYS, 1, rules_more.ACCOUNT_DAYS),
    "user_old_tokens": (rules_more.ACCOUNT_DAYS, 1, 3650),
    "companion_silent": (rules_more.COMPANION_DAYS, 1, 3650),
}
PREFIX_LIMIT = 10
DOMAIN_SHAPE = re.compile(r"^[a-z0-9_]{1,40}$")
PREFIX_SHAPE = re.compile(r"^[a-z0-9_]{1,30}$")
ALSO_LIMIT = 3
KEY_PREFIX = "policy."
# Rules that read the configuration of an object, which the scan keeps apart from the snapshot.
NEEDS_DETAILS = {
    "automation_literal_ids": ("automation",),
    "turn_on_only": ("automation", "script"),
    "battery_no_automation": ("automation", "script"),
    "dashboard_disabled_entities": ("dashboard",),
}
# Rules that no longer exist: what was decided about them is cleared away.
REMOVED_KEYS = tuple(
    f"{KEY_PREFIX}{rule}|"
    for rule in (
        "template_attribute",
        "dashboard_custom_cards",
        "automation_self_trigger",
        "input_number_config",
        "automation_error_handling",
    )
)


# Rules about objects that are not among those a scan lists: accounts, repositories, files, the system.
NOT_SCANNED = frozenset(
    {
        "user_inactive",
        "user_old_tokens",
        "user_dead_tokens",
        "hacs_archived",
        "resource_dead",
        "recorder_retention",
        "http_trusted_networks",
        "http_external_url",
        "http_proxies",
    }
)


def object_known(there: set[str], rule: str, object_id: str) -> bool | None:
    """Whether the object of an exemption is still there; ``None`` when a scan cannot tell."""
    return None if rule in NOT_SCANNED else rule in RULES and object_id in there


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
        self.enabled: set[str] = set(DEFAULT_ON)
        self.prefixes: dict[str, str] = {}  # domain -> the prefix its entity ids must start with
        self.limits = {rule: default for rule, (default, _, _) in LIMITS.items()}

    async def async_load(self) -> None:
        """Load the switches; anything that is not a known rule set to ``true`` is dropped.

        A rule of ``DEFAULT_ON`` is off only where that was stored.
        """
        data = await self._store.async_load()
        if not isinstance(data, dict):
            return
        if isinstance(data.get("enabled"), dict):
            self.enabled = {
                rule for rule, on in data["enabled"].items() if rule in RULES and on is True
            } | {rule for rule in DEFAULT_ON if data["enabled"].get(rule) is not False}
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

    def set_many(self, rules: list[str], enabled: bool) -> list[str]:
        """Switch several rules; returns the ones that changed, so that just these can be undone."""
        changed = [rule for rule in rules if (rule in self.enabled) != enabled]
        for rule in changed:
            self.set_enabled(rule, enabled)
        return changed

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
            "enabled": {rule: rule in self.enabled for rule in sorted(self.enabled | DEFAULT_ON)},
            "prefixes": dict(sorted(self.prefixes.items())),
        }


def _entity_area(
    objects: dict[str, dict[str, Any]],
    devices: dict[str, dict[str, Any]],
    reported: set[str] | frozenset[str] = frozenset(),
):
    """Physical entities: with a device, no category, not disabled, and no area of their own or from the device.

    ``reported`` are the devices the rule ``device_area`` names already: one area there settles their
    entities too, so these are not listed a second time.
    """
    for item in objects.values():
        device = devices.get(item.get("device_id") or "")
        if (
            device is None
            or item["device_id"] in reported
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
        "automation_triggers": lambda: rules_more.automation_triggers(
            automations, limits["automation_triggers"]
        ),
        "automation_literal_ids": lambda: rules_more.automation_literal_ids(automations),
        "helper_cycle": lambda: rules_more.helper_cycle(
            integrations, entities, snapshot.get("edges", [])
        ),
        "statistic_helper_source": lambda: rules_more.statistic_helper_source(
            extra.get("statistic_helpers") or [], entities
        ),
        "helper_area": lambda: rules_more.helper_area(entities, devices),
        "helper_duplicate": lambda: rules_more.helper_duplicate(extra.get("helper_entries") or []),
        "group_members": lambda: rules_more.group_members(extra.get("helper_entries") or []),
        "helper_write_only": lambda: rules_more.helper_write_only(
            entities, snapshot.get("edges", [])
        ),
        "template_unused": lambda: rules_more.template_unused(integrations, entities, used),
        "template_guard": lambda: rules_more.template_guard(extra.get("templates") or []),
        "template_no_unique_id": lambda: rules_more.template_no_unique_id(
            extra.get("template_no_unique_id") or []
        ),
        "turn_on_only": lambda: rules_more.turn_on_only(
            automations, scripts, entities, devices, by_type.get("area", []), edges
        ),
        "exposure_sensitive": lambda: rules_more.exposure_sensitive(exposed, entities),
        "battery_no_automation": lambda: (
            []
            if rules_more.watches_batteries([*automations, *scripts])
            else rules_more.battery_no_automation(
                entities,
                reacted,
                extra.get("battery_percent", 20),
                extra.get("battery_low_volts") or [],
            )
        ),
        "user_inactive": lambda: rules_more.user_inactive(auth, now, limits["user_inactive"]),
        "user_old_tokens": lambda: rules_more.user_old_tokens(auth, now, limits["user_old_tokens"]),
        "user_dead_tokens": lambda: rules_more.user_dead_tokens(auth, now),
        "companion_silent": lambda: rules_more.companion_silent(
            devices, entities, now, limits["companion_silent"]
        ),
        "hacs_archived": lambda: rules_more.hacs_archived(extra.get("archived") or []),
        "hacs_blocked": lambda: rules_more.hacs_blocked(integrations),
        "resource_dead": lambda: extra.get("resources") or [],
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
        "dashboard_disabled_entities": lambda: rules_more.dashboard_disabled_entities(
            dashboards, entities
        ),
        "dashboard_duplicate_cards": lambda: rules_more.dashboard_duplicate_cards(dashboards),
        "dashboard_size": lambda: rules_more.dashboard_size(dashboards, limits["dashboard_size"]),
        "entity_area": lambda: _entity_area(
            entities,
            devices,
            {i["object_id"] for i in _device_area(devices)}
            if "device_area" in extra.get("active", enabled)
            else frozenset(),
        ),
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
        if rule in (
            extra.get("unread") or ()
        ):  # its source cannot be read right now: no "all fine"
            rules.append(
                {
                    "id": rule,
                    "enabled": True,
                    "count": 0,
                    "ignored": 0,
                    "items": [],
                    "unread": True,
                }
            )
            continue
        items, ignored = [], 0
        for item in found[rule]():
            key = policy_key(rule, item["object_id"])
            # A decision made when the rule named the object by another id still counts.
            older = [policy_key(rule, alias) for alias in item.get("aliases") or ()]
            due = extra.get("due") or ()
            key = next((k for k in (key, *older) if k in ignored_keys or k in due), key)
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
                    "resurfaced": key in due,
                    **{
                        k: item[k]
                        for k in (
                            "also",
                            "count",
                            "expected",
                            "rate",
                            "keep_days",
                            "db_bytes",
                            "days",
                            "idle_days",
                            "used_by",
                            "category",
                            "repository",
                            "url",
                            "dead",
                            "stays",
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
                "items": items if extra.get("full") else items[:ITEM_LIMIT],
            }
        )
    for item in rules:
        if item["id"] in ESTIMATES:
            item["estimate"] = True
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
    resources: list[dict[str, Any]] | None = None,
    only: frozenset[str] | None = None,
    details: Callable[[str, str], dict[str, Any] | None] | None = None,
    full: bool = False,
) -> PoliciesResult:
    """The result for the panel: the rules, how many objects break each, and which are hidden.

    ``details`` gives the triggers, conditions, actions and references of an object, which the
    snapshot leaves out; without it the rules in ``NEEDS_DETAILS`` find nothing.

    ``only`` evaluates these rules, switched on or not, instead of the ones that are on.
    ``full`` lists every violation instead of the first ``ITEM_LIMIT`` of a rule.
    """
    from homeassistant.helpers import entity_registry as er

    enabled = store.enabled if only is None else only
    wanted = {kind for rule in enabled for kind in NEEDS_DETAILS.get(rule, ())}
    if details is not None and wanted:
        snapshot = {
            **snapshot,
            "objects": [
                {**item, **(details(item["object_type"], item["object_id"]) or {})}
                if item["object_type"] in wanted
                else item
                for item in snapshot["objects"]
            ],
        }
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
    facts = _extra(hass, snapshot, enabled, registry, replies, battery_percent)
    object_ids = (
        [item["object_id"] for item in snapshot["objects"]]
        # YAML template entities without a unique id are in no registry, so not in the snapshot.
        + [item["object_id"] for item in facts.get("template_no_unique_id") or []]
        + list(rules_more.SYSTEM_OBJECTS)
        + [user["id"] for user in (auth or {}).get("users") or []]
        + [item["object_id"] for item in facts.get("archived") or []]
        + [item["object_id"] for item in resources or []]
    )
    keys: set[str] = set()
    due: set[str] = set()
    for rule in enabled:
        for object_id in object_ids:
            key = policy_key(rule, object_id)  # built once: two lookups share it
            if ignored.is_ignored(key):
                keys.add(key)
            elif ignored.is_due(key):
                due.add(key)
    decisions = {key: ignored.info(key) for key in keys}
    unread = set(facts.get("unread") or ())
    if auth is None:
        unread |= USER_RULES & set(enabled)
    if resources is None:
        unread |= {"resource_dead"} & set(enabled)
    return evaluate(
        snapshot,
        enabled,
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
            "resources": resources,
            "decisions": decisions,
            "due": due,
            "unread": unread,
            "full": full,
            "excepted": excepted,
            "active": store.enabled,  # what a rule leaves to another one depends on the switches
        },
    )


async def preview(
    hass: HomeAssistant,
    snapshot: dict[str, Any],
    store: PolicyStore,
    ignored: Any,
    replies: Any,
    battery_percent: int,
    details: Callable[[str, str], dict[str, Any] | None],
) -> dict[str, dict[str, Any]]:
    """What each rule that is off would report: how many, and a few examples. Changes nothing."""
    from .card_resources import resource_facts

    off = frozenset(RULES) - store.enabled
    result = policies(
        hass, snapshot, store, ignored, replies, battery_percent,
        await auth_facts(hass, off), await resource_facts(hass, off, snapshot),
        only=off, details=details,
    )  # fmt: skip
    return {
        rule["id"]: {"pending": True}
        if rule.get("pending") or rule.get("unread")
        else {
            "count": rule["count"],
            "items": [
                {key: item[key] for key in ("object_type", "object_id", "name")}
                for item in rule["items"][:PREVIEW_ITEMS]
                if not item["ignored"]
            ],
        }
        for rule in result["rules"]
        if rule["id"] in off
    }


def _extra(
    hass: HomeAssistant,
    snapshot: dict[str, Any],
    enabled: set[str] | frozenset[str],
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
    if enabled & {"hacs_archived", "hacs_blocked"}:
        repositories = hacs_repositories(hass)
        if repositories is None and store_kind(
            hass
        ):  # there is a store, but it gives no list (yet)
            extra["unread"] = {"hacs_archived", "hacs_blocked"}
        if "hacs_archived" in enabled:
            extra["archived"] = archived_items(snapshot, repositories or [])
    if "label_unused" in enabled:
        used = {label for entry in registry.entities.values() for label in entry.labels}
        used |= {
            label for dev in _registry_entries(dr.async_get(hass).devices) for label in dev.labels
        }
        used |= {label for area in ar.async_get(hass).async_list_areas() for label in area.labels}
        extra["used_labels"] = used
    if enabled & {"exposure_sensitive", "template_unused", "recorder_unused"}:
        result = exposure(hass, snapshot)
        extra["exposed"] = {
            row["entity_id"]: row["assistants"] for row in result["exposed_entities"]
        }
    if enabled & {"helper_duplicate", "group_members"}:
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
    if "duplicate_name" in enabled:
        extra["display_names"] = {state.entity_id: state.name for state in hass.states.async_all()}
    if "statistic_helper_source" in enabled:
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
    if enabled & {"template_guard", "template_no_unique_id"}:
        extra.update(template_facts(hass, enabled))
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


def template_facts(hass: HomeAssistant, enabled: Any) -> dict[str, Any]:
    """The state templates of template helpers and the template entities that have no unique id."""
    facts: dict[str, Any] = {}
    if "template_guard" in enabled:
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


async def evaluated(
    hass: HomeAssistant, snapshot: dict[str, Any], scanner: Any, only: frozenset[str] | None = None
) -> PoliciesResult:
    """The rules with everything they read, every violation listed. Read-only."""
    from .card_resources import resource_facts

    rules = scanner.policies.enabled if only is None else only
    return policies(
        hass, snapshot, scanner.policies, scanner.ignored, scanner.replies,
        scanner.low_battery_percent,
        await auth_facts(hass, rules), await resource_facts(hass, rules, snapshot),
        only=only, details=scanner.get_details, full=True,
    )  # fmt: skip


def devices_without_area(
    hass: HomeAssistant, snapshot: dict[str, Any], store: PolicyStore, ignored: Any
) -> list[dict[str, Any]]:
    """The rule ``device_area`` for the goal of the same thing, also while the rule is off."""
    only = frozenset({"device_area"})
    return [dict(r) for r in policies(hass, snapshot, store, ignored, only=only)["rules"]]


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
        if key.startswith("storms:") and isinstance(reply.get("rates"), dict)
    ]
    if not kept:
        return None
    newest = max(kept, key=lambda r: r.get("computed_at", 0))
    return {
        entity_id: int(per_day)
        for entity_id, per_day in newest["rates"].items()
        if isinstance(per_day, (int, float))
    }
