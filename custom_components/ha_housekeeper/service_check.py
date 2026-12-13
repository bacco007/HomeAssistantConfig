"""Automations, scripts and template helpers that call a service which does not exist (any more).

Removing an integration removes its services; what still calls them fails at that step, or, with
``continue_on_error``, fails unnoticed. Only a literal ``domain.service`` is looked at: a template,
an input of a blueprint or anything else that is not of that shape says nothing. A service of an
integration that has a configuration entry which is not loaded is left out, because that outage is
the cause and is reported on its own.
"""

from __future__ import annotations

import re
from collections.abc import Callable, Collection, Iterable, Mapping
from typing import Any

SERVICE_SHAPE = re.compile(r"^[a-z0-9_]+\.[a-z0-9_]+$")
SERVICE_KEYS = ("action", "service", "perform_action")  # the last one: dashboard cards
# content, not calls
SKIPPED_KEYS = ("data", "data_template", "service_data", "variables", "target")
CALL_KINDS = ("call-service", "perform-action")  # how a dashboard names the step that calls one
ROW_KINDS = (
    *CALL_KINDS,
    "service-button",
)  # rows and picture elements that carry the call themselves
MAX_DEPTH = 60  # a call inside a few nested choose or if blocks is a call as well
DASHBOARD_DEPTH = 60  # views, sections and stacks of cards nest far deeper than actions


def service_calls(actions: Any, root: str = "actions") -> list[tuple[str, str]]:
    """The literal services an action list calls, with their place: (service, location)."""
    found: list[tuple[str, str]] = []

    def walk(value: Any, path: str, depth: int) -> None:
        if depth > MAX_DEPTH:
            return
        if isinstance(value, dict):
            for key, child in value.items():
                where = f"{path}/{key}" if path else str(key)
                if key in SKIPPED_KEYS:
                    continue
                if key in SERVICE_KEYS and isinstance(child, str) and SERVICE_SHAPE.match(child):
                    found.append((child, where))
                else:
                    walk(child, where, depth + 1)
        elif isinstance(value, list):
            for index, child in enumerate(value):
                walk(child, f"{path}/{index}", depth + 1)

    walk(actions, root, 0)
    return found


def dashboard_call_places(config: Any) -> list[tuple[str, str, bool]]:
    """Where a dashboard calls an action: (action, location, whether it stands inside content).

    A card may use a key ``service`` for anything, a sensor for one. So it counts only where the
    card says that this is a call: beside ``action: call-service`` or ``perform-action``, in a row or
    element of such a type, or as ``perform_action``. Content is read as well, because a popup keeps
    whole cards in the data of its call.
    """
    found: list[tuple[str, str, bool]] = []

    def walk(node: Any, path: str, depth: int, content: bool) -> None:
        if depth > DASHBOARD_DEPTH:
            return
        if isinstance(node, Mapping):
            keys = ["perform_action"]
            if node.get("action") in CALL_KINDS:
                keys.append("service")
            if node.get("type") in ROW_KINDS:
                keys.extend(("service", "action"))
            for key in dict.fromkeys(keys):
                value = node.get(key)
                if isinstance(value, str) and SERVICE_SHAPE.match(value):
                    found.append((value, f"{path}/{key}" if path else key, content))
            for key, child in node.items():
                where = f"{path}/{key}" if path else str(key)
                walk(child, where, depth + 1, content or key in SKIPPED_KEYS)
        elif isinstance(node, list):
            for index, child in enumerate(node):
                walk(child, f"{path}/{index}" if path else str(index), depth + 1, content)

    walk(config, "", 0, False)
    return found


def dashboard_calls(config: Any) -> set[str]:
    """The actions a dashboard calls."""
    return {action for action, _, _ in dashboard_call_places(config)}


def action_callers(
    items: Iterable[dict[str, Any]],
    dashboards: Mapping[str, Any],
    helpers: Mapping[str, Any] | None = None,
) -> dict[str, list[str]]:
    """Which automations, scripts, dashboards and template helpers call each action: action -> source keys.

    Only literal calls count; a template or a blueprint input that merely names an action does not.
    """
    found: dict[str, set[str]] = {}
    for item in items:
        if item["object_type"] not in ("automation", "script"):
            continue
        for service, _ in service_calls(item.get("actions")):
            found.setdefault(service, set()).add(f"{item['object_type']}:{item['object_id']}")
    for ident, options in (helpers or {}).items():
        for service, _ in service_calls(options, ""):
            found.setdefault(service, set()).add(f"config_entry:{ident}")
    for ident, config in dashboards.items():
        for service in dashboard_calls(config):
            found.setdefault(service, set()).add(f"dashboard:{ident}")
    return {action: sorted(keys) for action, keys in sorted(found.items())}


def _in_outage(domain: str, name: str, unloaded_domains: Collection[str]) -> bool:
    """Whether an integration that is not loaded explains that this action is gone.

    A platform names its notify actions after itself (``notify.mobile_app_phone``).
    """
    if domain in unloaded_domains:
        return True
    return domain == "notify" and any(
        name == other or name.startswith(f"{other}_") for other in unloaded_domains
    )


def _missing(
    object_type: str, object_id: str, service: str, evidence: dict[str, Any]
) -> dict[str, Any]:
    return {
        "rule_id": f"{object_type}.missing_service",
        "object_id": object_id,
        "classification": "broken_reference",
        "confidence": 0.9,
        "first_detected_at": None,
        "affected_object": service,
        "evidence": [{"kind": "missing_service", "source": "service_registry", **evidence}],
    }


def missing_dashboard_findings(
    dashboards: Mapping[str, tuple[Any, str | None]],
    has_service: Callable[[str, str], bool],
    unloaded_domains: Collection[str],
) -> list[dict[str, Any]]:
    """One finding for each action a dashboard calls and that is not registered.

    ``dashboards`` maps an ID to its configuration and mode. Housekeeper rewrites only a dashboard
    saved by the editor, and never a call inside content: ``rewritable`` says whether there is
    anything it can change, ``by_hand`` why a person has to.
    """
    findings = []
    for ident, (config, mode) in dashboards.items():
        places: dict[str, list[tuple[str, bool]]] = {}
        for service, location, content in dashboard_call_places(config):
            places.setdefault(service, []).append((location, content))
        for service, found in places.items():
            domain, name = service.split(".", 1)
            if has_service(domain, name) or _in_outage(domain, name, unloaded_domains):
                continue
            direct = [location for location, content in found if not content]
            stored = mode == "storage"
            findings.append(
                _missing(
                    "dashboard",
                    ident,
                    service,
                    {
                        "location": direct[0] if direct else found[0][0],
                        "calls": len(found),
                        "rewritable": stored and bool(direct),
                        "by_hand": "yaml"
                        if not stored
                        else None
                        if len(direct) == len(found)
                        else "popup",
                    },
                )
            )
    return findings


def missing_service_findings(
    items: Iterable[dict[str, Any]],
    has_service: Callable[[str, str], bool],
    unloaded_domains: Collection[str],
    helpers: Mapping[str, Any] | None = None,
) -> list[dict[str, Any]]:
    """One finding for each service an automation, script or template helper calls that is not registered.

    ``helpers`` maps the ID of a template helper to its options; its actions lie there (``press``,
    ``turn_on`` and so on), so all of them are read.
    """
    sources = [
        (item["object_type"], item["object_id"], item.get("actions"), "actions", _lone_call(item))
        for item in items
        if item["object_type"] in ("automation", "script")
    ]
    sources += [
        ("config_entry", ident, options, "", False) for ident, options in (helpers or {}).items()
    ]
    findings = []
    for object_type, object_id, actions, root, lone in sources:
        reported: set[str] = set()
        for service, location in service_calls(actions, root):
            domain, name = service.split(".", 1)
            if service in reported or has_service(domain, name):
                continue
            if _in_outage(domain, name, unloaded_domains):
                continue
            reported.add(service)
            evidence: dict[str, Any] = {"location": location}
            if lone:
                evidence["only_step"] = True
            findings.append(_missing(object_type, object_id, service, evidence))
    return findings


def _lone_call(item: dict[str, Any]) -> bool:
    """Whether an automation does nothing but this one call: one step at the top, no other call inside.

    An automation made from a blueprint is left out: the fault lies in the blueprint, not in the
    automation itself.
    """
    actions = item.get("actions")
    if item["object_type"] != "automation" or item.get("blueprint"):
        return False
    if not isinstance(actions, list) or len(actions) != 1:
        return False
    calls = service_calls(actions)
    return len(calls) == 1 and calls[0][1] in ("actions/0/action", "actions/0/service")
