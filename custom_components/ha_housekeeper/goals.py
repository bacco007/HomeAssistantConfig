"""Maintenance goals: what "in order" means for this house, and whether it is so right now.

Reads what Housekeeper knows already (findings, backup report, daily database sizes, policies) and
compares it with limits the person sets. Nothing is changed and the health figure is not touched.
A goal whose source is missing is ``unknown``, never ``met``; "never confirmed" counts as missed.
"""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers.storage import Store

from .const import GOALS_STORAGE_KEY, STORAGE_VERSION
from .db_health import growth
from .hygiene import counted_findings
from .policies import RULES, devices_without_area, evaluated

SAVE_DELAY = 5
NEVER = "never"  # measured: the thing was never done
EXTERNAL = "external"  # measured: the backups are made outside Home Assistant, out of sight
# id -> (unit, default limit, smallest, largest)
CATALOG: dict[str, tuple[str, int, int, int]] = {
    "broken_references": ("count", 0, 0, 100000),
    "unavailable": ("count", 10, 0, 100000),
    "backup_age": ("hours", 36, 1, 8760),
    "restore_test_age": ("days", 90, 1, 3650),
    "recorder_growth": ("mb_per_day", 50, 1, 1000000),
    "weak_batteries": ("count", 0, 0, 100000),
    "devices_without_area": ("count", 5, 0, 100000),
    "stale_sensors": ("count", 0, 0, 100000),
    "recurring_devices": ("count", 0, 0, 100000),
    "automation_errors": ("count", 0, 0, 100000),
    "blocked_automations": ("count", 0, 0, 100000),
    "orphaned_statistics": ("count", 0, 0, 1000000),
}

# A goal made from a rule: how many objects may break it. Made by the person, none is there by itself.
RULE_PREFIX = "rule:"
RULE_RANGE = (0, 100000)
# "Devices without area" is a goal of its own already.
GOAL_RULES = tuple(rule for rule in RULES if rule != "device_area")


def rule_of(goal_id: str) -> str | None:
    """The rule of a goal made from one, else ``None``."""
    rule = goal_id.removeprefix(RULE_PREFIX)
    return rule if rule != goal_id and rule in GOAL_RULES else None


def _range(goal_id: str) -> tuple[int, int] | None:
    if goal_id in CATALOG:
        return CATALOG[goal_id][2:]
    return RULE_RANGE if rule_of(goal_id) else None


def _number(value: Any) -> int | None:
    return value if isinstance(value, int) and not isinstance(value, bool) else None


class GoalStore:
    """The person's choices; a goal that was never touched keeps its default and is on."""

    def __init__(self, hass: HomeAssistant) -> None:
        self._store: Store[dict[str, Any]] = Store(hass, STORAGE_VERSION, GOALS_STORAGE_KEY)
        self.items: dict[str, dict[str, Any]] = {}

    async def async_load(self) -> None:
        data = await self._store.async_load()
        if not isinstance(data, dict) or not isinstance(data.get("items"), dict):
            return
        for goal_id, value in data["items"].items():
            if (allowed := _range(goal_id)) and isinstance(value, dict):
                limit = _number(value.get("limit"))
                if limit is not None and not allowed[0] <= limit <= allowed[1]:
                    limit = None
                if limit is None and goal_id not in CATALOG:
                    continue  # a goal made from a rule has no default to fall back to
                self.items[goal_id] = {"enabled": value.get("enabled") is not False, "limit": limit}

    def set(self, goal_id: str, *, enabled: bool | None = None, limit: int | None = None) -> bool:
        """Change one goal; False for an unknown goal or a limit outside its range."""
        allowed = _range(goal_id)
        if allowed is None or (limit is not None and not allowed[0] <= limit <= allowed[1]):
            return False
        if limit is None and goal_id not in CATALOG and goal_id not in self.items:
            return False
        item = self.items.setdefault(goal_id, {"enabled": True, "limit": None})
        if enabled is not None:
            item["enabled"] = enabled
        if limit is not None:
            item["limit"] = limit
        self._store.async_delay_save(lambda: {"items": self.items}, SAVE_DELAY)
        return True

    def remove(self, goal_id: str) -> bool:
        """Take away a goal made from a rule; the fixed ones can only be switched off."""
        if goal_id in CATALOG or self.items.pop(goal_id, None) is None:
            return False
        self._store.async_delay_save(lambda: {"items": self.items}, SAVE_DELAY)
        return True


def _check(backup: dict[str, Any] | None, check_id: str) -> dict[str, Any] | None:
    if not backup or not backup.get("available"):
        return None
    return next((c for c in backup.get("checks", []) if c["id"] == check_id), None)


def measure(
    snapshot: dict[str, Any],
    backup: dict[str, Any] | None,
    growth: dict[str, Any] | None,
    policy_rules: list[dict[str, Any]] | None,
    automation_errors: int | None = None,
) -> dict[str, Any]:
    """The current value of each goal: a number, ``NEVER``, or ``None`` when it cannot be told."""
    findings = counted_findings(snapshot)
    measured: dict[str, Any] = {
        "broken_references": sum(f["classification"] == "broken_reference" for f in findings),
        "unavailable": sum(f["classification"] == "unavailable" for f in findings),
        "weak_batteries": snapshot["meta"].get("low_batteries"),
        "stale_sensors": sum(f["classification"] == "stale" for f in findings),
        "recurring_devices": snapshot["meta"].get("recurring_devices"),
        "orphaned_statistics": snapshot["meta"].get("orphaned_statistics"),
        "automation_errors": automation_errors,
        "blocked_automations": sum(f.get("rule_id") == "automation.blocked" for f in findings),
    }
    newest = _check(backup, "newest")
    if _check(backup, "external"):
        measured["backup_age"] = EXTERNAL
    elif newest and newest["level"] != "unknown":
        age = newest["values"].get("age_hours")
        measured["backup_age"] = NEVER if age is None else age
    restore = _check(backup, "restore_test")
    if restore:
        age = restore["values"].get("age_days")
        measured["restore_test_age"] = NEVER if age is None else age
    if growth and growth.get("known"):
        measured["recorder_growth"] = round(growth["per_day"] / 1_000_000, 1)
    rule = next((r for r in policy_rules or [] if r["id"] == "device_area"), None)
    if rule and rule["enabled"] and not rule.get("pending"):
        measured["devices_without_area"] = rule["count"]
    return measured


async def stand(
    hass: HomeAssistant,
    scanner: Any,
    snapshot: dict[str, Any],
    backup: dict[str, Any] | None,
    now: datetime,
) -> dict[str, Any]:
    """Every goal measured and compared with its limit, for the panel and for the central log."""
    month = (now - timedelta(days=30)).date().isoformat()
    errors = (
        sum(
            key.startswith("automation.") and scanner.runs.errors_since(key, month) > 0
            for key in scanner.runs.items
        )
        if scanner.runs.since
        else None
    )
    measured = measure(
        snapshot,
        backup,
        growth(scanner.events.sizes, now.date()),
        devices_without_area(hass, snapshot, scanner.policies, scanner.ignored),
        errors,
    )
    enabled = scanner.policies.enabled
    wanted = frozenset(r for r in map(rule_of, scanner.goals.items) if r and r in enabled)
    if wanted:
        for rule in (await evaluated(hass, snapshot, scanner, wanted))["rules"]:
            if rule["enabled"] and not rule.get("pending") and not rule.get("unread"):
                measured[RULE_PREFIX + rule["id"]] = rule["count"]
    return evaluate(measured, scanner.goals.items, enabled)


def evaluate(
    measured: dict[str, Any],
    settings: dict[str, dict[str, Any]],
    rules_on: set[str] | frozenset[str] = frozenset(),
) -> dict[str, Any]:
    """Each goal with its limit, value and state: ``met``, ``missed``, ``unknown`` or ``off``.

    A goal made from a rule that is switched off is ``off`` as well.
    """
    goals = []
    for goal_id, chosen in settings.items():
        if (rule := rule_of(goal_id)) is None:
            continue
        value, limit = measured.get(goal_id), chosen["limit"]
        on = chosen["enabled"] and rule in rules_on
        goals.append(
            {
                "id": goal_id,
                "rule": rule,
                "rule_off": rule not in rules_on,
                "unit": "count",
                "enabled": chosen["enabled"],
                "limit": limit,
                "default": None,
                "min": RULE_RANGE[0],
                "max": RULE_RANGE[1],
                "value": value if on else None,
                "never": False,
                "external": False,
                "state": "off"
                if not on
                else "unknown"
                if value is None
                else "met"
                if value <= limit
                else "missed",
            }
        )
    for goal_id, (unit, default, _, _) in CATALOG.items():
        chosen = settings.get(goal_id) or {}
        enabled = chosen.get("enabled", True)
        limit = chosen.get("limit")
        limit = default if limit is None else limit
        value = measured.get(goal_id)
        if not enabled:
            state = "off"
        elif value is None or value == EXTERNAL:
            state = "unknown"
        else:
            state = "met" if value != NEVER and value <= limit else "missed"
        goals.append(
            {
                "id": goal_id,
                "unit": unit,
                "enabled": enabled,
                "limit": limit,
                "default": default,
                "min": CATALOG[goal_id][2],
                "max": CATALOG[goal_id][3],
                "value": None if value in (None, NEVER, EXTERNAL) else value,
                "never": value == NEVER,
                "external": value == EXTERNAL,
                "state": state,
            }
        )
    return {
        "goals": goals,
        "met": sum(g["state"] == "met" for g in goals),
        "missed": sum(g["state"] == "missed" for g in goals),
    }
