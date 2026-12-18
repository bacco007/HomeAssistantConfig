"""How much a finding matters, from what depends on the object and whether it is critical.

Only reads the objects and edges of the last scan. The answer is a level (high, medium, low, info)
with the facts behind it (an outage that has lasted under an hour is "info"), never a score: "used by 3 automations", "critical area". A missing target
of a lock automation ranks above an orphaned temperature sensor nobody uses.

An object is critical when it carries the label ``housekeeper_critical`` (itself, its device or
its area) or by its kind: locks, alarm panels, valves, sirens, garage doors and gates, and the
sensors for smoke, gas, carbon monoxide, water leaks and safety.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from .const import CRITICAL_LABEL

CRITICAL_DOMAINS = ("lock", "alarm_control_panel", "valve", "siren")
CRITICAL_COVERS = ("garage", "gate")
CRITICAL_CLASSES = ("smoke", "gas", "carbon_monoxide", "moisture", "safety")
USAGE = ("TRIGGERS_ON", "USES_AS_CONDITION", "TARGETS", "REFERENCES", "SHOWS", "INCLUDES")
CONSUMERS = ("automation", "script")
MANY = 5  # this many dependents make a finding high on their own
FACT_LIMIT = 5
RANK = {"none": 0, "info": 1, "low": 2, "medium": 3, "high": 4}
OUTAGE_RULE = "config_entry.not_loaded"
REAUTH_RULE = "config_entry.reauth"
DEVICE_RULE = "device.down"
APP_RULE = "app.stopped_in_use"
ENTITY_OUTAGE_RULES = ("entity.state_unavailable", "entity.state_unknown")
# An automation that does not fire is not broken: guarding something critical (an alarm, a leak
# warning) is a reason for it to stay quiet, so criticality and many dependents do not raise these.
# References of things no object of the installation uses: what they break is known from the rule.
LOOSE_RULES = {
    "config_file.missing_file": ("high", "no_restart"),
    "config_file.missing_folder": ("medium", "silent_gap"),
    "assistant.missing_engine": ("medium", "voice_assistant"),
    "intent.missing_target": ("medium", "voice_command"),
}
DASHBOARD_RULES = frozenset(
    {"dashboard.missing_entity", "dashboard.missing_card", "dashboard.missing_service"}
)
IDLE_RULES = ("automation.never_triggered", "automation.stale")


def _kind_critical(object_id: str, device_class: str | None) -> bool:
    domain = object_id.split(".", 1)[0]
    if domain in CRITICAL_DOMAINS:
        return True
    if domain == "cover":
        return device_class in CRITICAL_COVERS
    return domain == "binary_sensor" and device_class in CRITICAL_CLASSES


def critical_reason(
    item: dict[str, Any], devices: dict[str, dict[str, Any]], areas: dict[str, dict[str, Any]]
) -> str | None:
    """Why an entity counts as critical: ``label``, ``device_label``, ``area_label`` or ``kind``."""
    if CRITICAL_LABEL in (item.get("labels") or []):
        return "label"
    device = devices.get(item.get("device_id") or "")
    if device and CRITICAL_LABEL in (device.get("labels") or []):
        return "device_label"
    area = areas.get(item.get("area_id") or (device or {}).get("area_id") or "")
    if area and CRITICAL_LABEL in (area.get("labels") or []):
        return "area_label"
    if _kind_critical(item["object_id"], item.get("device_class")):
        return "kind"
    return None


def apply_impact(
    objects: list[dict[str, Any]], edges: list[dict[str, Any]], findings: list[dict[str, Any]]
) -> None:
    """Set ``impact`` and ``impact_facts`` on every finding."""
    by_key = {f"{o['object_type']}:{o['object_id']}": o for o in objects}
    devices = {o["object_id"]: o for o in objects if o["object_type"] == "device"}
    areas = {o["object_id"]: o for o in objects if o["object_type"] == "area"}
    critical = {
        o["object_id"]: reason
        for o in objects
        if o["object_type"] == "entity" and (reason := critical_reason(o, devices, areas))
    }
    for o in objects:  # cleanup asks for a separate confirmation of critical objects
        o.pop("critical", None)
        if o["object_type"] == "entity" and o["object_id"] in critical:
            o["critical"] = critical[o["object_id"]]
    users: dict[str, list[str]] = {}
    controls: dict[str, list[str]] = {}
    provided: dict[str, list[str]] = {}
    for edge in edges:
        if edge["relation"] == "PROVIDES":
            provided.setdefault(edge["source"], []).append(edge["target"])
        if edge["relation"] not in USAGE:
            continue
        users.setdefault(edge["target"], []).append(edge["source"])
        if edge["relation"] == "TARGETS":
            controls.setdefault(edge["source"], []).append(edge["target"])
    sharing: dict[tuple[str, str], int] = {}
    for o in objects:  # active users of one blueprint file
        path = o.get("blueprint")
        if (
            o["object_type"] in CONSUMERS
            and isinstance(path, str)
            and path
            and o.get("status") == "active"
        ):
            key = (o["object_type"], path)
            sharing[key] = sharing.get(key, 0) + 1
    for finding in findings:
        used = users
        helper = f"config_entry:{finding['object_id']}"
        if finding["rule_id"] == "config_entry.missing_service" or (
            # The same for a gone entity in its settings, while the entry runs: it counts as far as what it
            # provides is used. An entry that is off or not loaded has no use.
            finding["rule_id"] == "config_entry.missing_entity"
            and (by_key.get(helper) or {}).get("status") == "active"
        ):
            # Nothing uses a helper itself: a dead action matters as much as the use of its entities.
            used = {helper: [s for e in provided.get(helper, []) for s in users.get(e, [])]}
        level, facts = _judge(finding, by_key, used, controls, critical)
        if finding["rule_id"].endswith(".missing_blueprint"):
            level = _blueprint_shared(finding, by_key, sharing, level, facts)
        steady = level  # what it is without the age of an outage: only age made it grow, no change of the finding
        if finding["rule_id"] == OUTAGE_RULE or "outage_level" in finding:
            # the longer something stays down, the more it matters
            aged = finding.pop("outage_level", None) or "info"
            facts.append({"fact": "outage_age", "level": aged})
            level = max(level, aged, key=RANK.__getitem__)
        if finding["rule_id"] == REAUTH_RULE:  # nothing heals it by itself: it never starts quiet
            level = max(level, "medium", key=RANK.__getitem__)
            steady = max(steady, "medium", key=RANK.__getitem__)
        if (
            "run_level" in finding
        ):  # red runs are high, yellow ones at least medium, as use adds to it
            facts.append({"fact": "runs_failing", "level": finding["run_level"]})
            floor = "high" if finding["run_level"] == "red" else "medium"
            level = max(level, floor, key=RANK.__getitem__)
            steady = max(steady, floor, key=RANK.__getitem__)
        finding["impact"], finding["impact_facts"] = level, facts[:FACT_LIMIT]
        # A "later" is lifted when a finding gets worse, not when an outage merely lasts longer.
        finding["impact_steady"] = steady

    # An outage matters at least as much as the outages it causes: what uses the entities counts for
    # them, not for the device, integration or app above, which could otherwise stay "not urgent"
    # while one of its own follow-ups is open. Upwards in order: entities, devices, integrations, apps.
    def owner_of(field: str) -> Callable[[dict[str, Any]], str | None]:
        return lambda f: (by_key.get(f"entity:{f['object_id']}") or {}).get(field)

    integration_rules = (OUTAGE_RULE, REAUTH_RULE)
    _lift(findings, ENTITY_OUTAGE_RULES, owner_of("device_id"), (DEVICE_RULE,), _own_id)
    _lift(findings, ENTITY_OUTAGE_RULES, owner_of("config_entry_id"), integration_rules, _own_id)
    _lift(findings, integration_rules, _own_id, (APP_RULE,), lambda f: f.get("affected_object"))


def _own_id(finding: dict[str, Any]) -> str | None:
    return finding["object_id"]


def _lift(
    findings: list[dict[str, Any]],
    below_rules: tuple[str, ...],
    below_owner: Callable[[dict[str, Any]], str | None],
    above_rules: tuple[str, ...],
    above_owner: Callable[[dict[str, Any]], str | None],
) -> None:
    """Raise each finding of ``above_rules`` to the worst level of the findings below it."""
    worst: dict[str, tuple[str, str]] = {}
    for finding in findings:
        if finding["rule_id"] not in below_rules:
            continue
        owner = below_owner(finding)
        if not owner:
            continue
        level, steady = worst.get(owner, ("none", "none"))
        worst[owner] = (
            max(level, finding["impact"], key=RANK.__getitem__),
            max(steady, finding["impact_steady"], key=RANK.__getitem__),
        )
    for finding in findings:
        owner = above_owner(finding) if finding["rule_id"] in above_rules else None
        if not owner or owner not in worst:
            continue
        level, steady = worst[owner]
        if RANK[level] > RANK[finding["impact"]]:
            finding["impact"] = level
            finding["impact_facts"] = [
                {"fact": "followers", "level": level},
                *finding["impact_facts"],
            ][:FACT_LIMIT]
        finding["impact_steady"] = max(finding["impact_steady"], steady, key=RANK.__getitem__)


def _blueprint_shared(
    finding: dict[str, Any],
    by_key: dict[str, dict[str, Any]],
    sharing: dict[tuple[str, str], int],
    level: str,
    facts: list[dict[str, Any]],
) -> str:
    """A gone blueprint hits every automation or script that uses it: the others raise the level."""
    kind = finding["rule_id"].split(".", 1)[0]
    item = by_key.get(f"{kind}:{finding['object_id']}") or {}
    own = 1 if item.get("status") == "active" else 0
    others = sharing.get((kind, item.get("blueprint") or ""), 0) - own
    if others < 1:
        return level
    facts.append({"fact": "blueprint_shared", "n": others})
    return max(level, "high" if others >= MANY else "medium", key=RANK.__getitem__)


def _judge(
    finding: dict[str, Any],
    by_key: dict[str, dict[str, Any]],
    users: dict[str, list[str]],
    controls: dict[str, list[str]],
    critical: dict[str, str],
) -> tuple[str, list[dict[str, Any]]]:
    if finding["rule_id"] in (
        "config_entry.missing_attribute",
        "device.not_seen",
        "device.mqtt_silent",
    ):
        return "low", []  # an observation, not a proof: never more than a hint
    if finding["rule_id"] == "dashboard.missing_view":
        # Nothing uses a dashboard, but whoever looks at it finds the button.
        return "low", [{"fact": "on_dashboards", "n": 1}]
    if finding["rule_id"] in LOOSE_RULES:
        level, fact = LOOSE_RULES[finding["rule_id"]]
        devices = (finding.get("evidence") or [{}])[0].get("devices") or []
        if devices:
            return level, [{"fact": "voice_devices", "n": len(devices)}]
        return level, [{"fact": fact}]
    kind = finding["rule_id"].split(".", 1)[0]
    key = f"{kind}:{finding['object_id']}"
    item = by_key.get(key)
    facts: list[dict[str, Any]] = []
    high = False
    if finding["object_id"] in critical:
        facts.append({"fact": "critical", "why": critical[finding["object_id"]]})
        high = True
    target = finding.get("affected_object")
    # A card that calls a lock's action which is gone locks nothing: the kind of the target counts for what acts.
    acts = finding["rule_id"] != "dashboard.missing_service"
    if (
        acts and target and (target in critical or _kind_critical(target, None))
    ):  # a missing one too
        facts.append({"fact": "target_critical", "id": target})
        high = True
    controlled = {t[7:] for t in controls.get(key, []) if t.startswith("entity:")} & critical.keys()
    if controlled:
        facts.append({"fact": "controls_critical", "n": len(controlled)})
        high = True
    sources = list(dict.fromkeys(users.get(key, [])))
    active = [
        s
        for s in sources
        if s.split(":", 1)[0] in CONSUMERS and (by_key.get(s) or {}).get("status") == "active"
    ]
    boards = [s for s in sources if s.startswith("dashboard:")]
    if active:
        facts.append({"fact": "used_by_active", "n": len(active)})
    if boards:
        facts.append({"fact": "on_dashboards", "n": len(boards)})
    elif finding["rule_id"] in DASHBOARD_RULES:
        # Nothing uses a dashboard, but whoever looks at it sees the card or finds the button.
        boards = [key]
        facts.append({"fact": "on_dashboards", "n": 1})
    # A voice assistant that may use it: seen like a dashboard, not more (exposed is not yet spoken to).
    voice = (item or {}).get("exposed_to") or []
    if voice:
        facts.append({"fact": "voice", "n": len(voice)})
    own_active = kind in CONSUMERS and item is not None and item.get("status") == "active"
    if own_active:
        facts.append({"fact": "runs_active"})
    elif kind in CONSUMERS and item is not None:
        facts.append({"fact": "runs_inactive"})
    if finding["rule_id"] in IDLE_RULES:
        high = False
    elif high or len(sources) >= MANY:
        if not high:
            facts.append({"fact": "many_dependents", "n": len(sources)})
        return "high", facts
    if active or own_active:
        return "medium", facts
    if sources or boards or voice or kind in CONSUMERS:
        return "low", facts
    return "info", facts
