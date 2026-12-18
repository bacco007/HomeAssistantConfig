"""Places that name something inside an object that the object does not have.

Two kinds: a button of a dashboard that opens a view its target does not have, and an automation that
selects or compares an option its ``input_select`` does not have. Both are read from the configurations
of the scan; what only shows at run time (a template) is never judged.
"""

from __future__ import annotations

import difflib
from collections.abc import Collection, Iterable, Iterator, Mapping
from typing import Any

from .dashboard_analysis import describe_location, view_keys

PLACES = 10  # places named per finding; the count stays exact
LISTED = 20  # views or options listed per finding
# Views Home Assistant brings itself: they are in no configuration.
OWN_VIEWS = frozenset({"hass-unused-entities"})
TEMPLATE_MARKS = ("{{", "{%", "[[", "${")
NO_OPTION = ("unavailable", "unknown")  # states every helper can have
SELECTS = "automation.option_gone"
COMPARES = "automation.option_never"
VIEW_RULE = "dashboard.missing_view"


def _targets(value: Any, path: str = "") -> Iterator[tuple[str, str]]:
    """Every ``navigation_path`` of a configuration with its location."""
    if isinstance(value, Mapping):
        for key, child in value.items():
            here = f"{path}/{key}" if path else str(key)
            if key == "navigation_path" and isinstance(child, str):
                yield child, here
            else:
                yield from _targets(child, here)
    elif isinstance(value, list):
        for index, child in enumerate(value):
            yield from _targets(child, f"{path}/{index}")


def split_target(target: str) -> tuple[str, str]:
    """The dashboard and the view a navigation path names; the view is empty when there is none."""
    parts = target.split("#")[0].split("?")[0].strip("/").split("/")
    return parts[0], parts[1] if len(parts) > 1 else ""


def _views(config: Any) -> list[Any] | None:
    """The views of a dashboard, or None for one whose views are made while it is shown."""
    if not isinstance(config, Mapping) or "strategy" in config:
        return None
    views = config.get("views")
    return views if isinstance(views, list) and views else None


def missing_view_findings(configs: Mapping[str, Any]) -> list[dict[str, Any]]:
    """One finding for each dashboard and view it opens that does not exist, however often it does.

    Judged only inside dashboards that were read and list their views; other pages never are.
    """
    known = {ident: views for ident, config in configs.items() if (views := _views(config))}
    keys = {
        ident: {key for index, view in enumerate(views) for key in view_keys(view, index)}
        for ident, views in known.items()
    }
    findings = []
    for ident, config in configs.items():
        found: dict[tuple[str, str], list[str]] = {}
        for target, location in _targets(config):
            if any(mark in target for mark in TEMPLATE_MARKS):
                continue
            board, view = split_target(target)
            if board in keys and view and view not in keys[board] and view not in OWN_VIEWS:
                found.setdefault((board, view), []).append(location)
        for (board, view), locations in found.items():
            there = [
                {
                    "title": str(v.get("title") or v.get("path") or i),
                    "path": str(v.get("path") or i),
                }
                for i, v in enumerate(known[board])
                if isinstance(v, Mapping)
            ]
            close = difflib.get_close_matches(view, [v["path"] for v in there], 1)
            findings.append(
                {
                    "rule_id": VIEW_RULE,
                    "object_id": ident,
                    "classification": "broken_reference",
                    "confidence": 0.98,
                    "first_detected_at": None,
                    "affected_object": f"/{board}/{view}",
                    "evidence": [
                        {
                            "kind": "missing_view",
                            "source": "dashboard_config",
                            "location": locations[0],
                            "board": board,
                            "view": view,
                            "views": there[:LISTED],
                            "similar": close[0] if close else None,
                            "count": len(locations),
                            "places": [
                                {
                                    key: value
                                    for key, value in describe_location(config, path).items()
                                    if key in ("view", "section", "card")
                                }
                                for path in locations[:PLACES]
                            ],
                        }
                    ],
                }
            )
    return findings


def _active(value: Any, path: str) -> Iterator[tuple[dict[str, Any], str]]:
    """Every dict of nested steps with its location, without what is switched off."""
    if isinstance(value, dict):
        if value.get("enabled") is False:
            return
        yield value, path
        for key, child in value.items():
            yield from _active(child, f"{path}/{key}")
    elif isinstance(value, list):
        for index, child in enumerate(value):
            yield from _active(child, f"{path}/{index}")


def _ids(step: Mapping[str, Any]) -> list[str]:
    """The entities a step names, wherever it may name them."""
    found: list[str] = []
    for holder in (step, step.get("target"), step.get("data")):
        value = holder.get("entity_id") if isinstance(holder, Mapping) else None
        if isinstance(value, str):
            found += [part.strip() for part in value.split(",") if part.strip()]
        elif isinstance(value, list):
            found += [part for part in value if isinstance(part, str)]
    return list(dict.fromkeys(found))


def _texts(value: Any) -> list[str]:
    """Plain text values; a template or anything that is no text is left out."""
    found = value if isinstance(value, list) else [value]
    return [
        v for v in found if isinstance(v, str) and not any(mark in v for mark in TEMPLATE_MARKS)
    ]


def _action(step: Mapping[str, Any]) -> Any:
    return step.get("action") or step.get("service")


def _changing(items: Iterable[dict[str, Any]]) -> set[str] | None:
    """The helpers whose options an automation or script sets itself; None when one of them is not named."""
    found: set[str] = set()
    for item in items:
        for step, _ in _active(item.get("actions") or [], "actions"):
            if _action(step) == "input_select.set_options":
                ids = [i for i in _ids(step) if i.startswith("input_select.")]
                if not ids or len(ids) != len(_ids(step)):
                    return None
                found.update(ids)
    return found


def _wrong(step: dict[str, Any], options: Mapping[str, Collection[str]]) -> Iterator[tuple]:
    """The (rule, helper, option) of one step that names an option its helper does not have."""
    ids = _ids(step)
    kind = step.get("trigger") or step.get("platform") or step.get("condition")
    if _action(step) == "input_select.select_option":
        data = step.get("data")
        for option in _texts(data.get("option") if isinstance(data, Mapping) else None):
            for entity_id in ids:
                if entity_id in options and option not in options[entity_id]:
                    yield SELECTS, entity_id, option
    elif kind == "state" and not step.get("attribute") and ids and all(i in options for i in ids):
        for field in ("to", "from", "state"):
            for option in _texts(step.get(field)):
                # Several helpers in one step: the option may be meant for any of them.
                if option not in NO_OPTION and not any(option in options[i] for i in ids):
                    yield COMPARES, ids[0], option


def missing_option_findings(
    items: list[dict[str, Any]], options: Mapping[str, Collection[str]]
) -> list[dict[str, Any]]:
    """One finding for each automation, helper and option that the helper does not have.

    ``options`` holds the options of every ``input_select`` that is there. Selecting such an option
    ends in an error; a trigger or condition on it merely never fits and may be a leftover.
    """
    read = [item for item in items if item.get("source") != "state_fallback"]
    changing = _changing(read)
    if changing is None:
        return []
    fixed = {entity_id: list(o) for entity_id, o in options.items() if entity_id not in changing}
    findings = []
    for item in read:
        if item["object_type"] != "automation":
            continue
        found: dict[tuple, list[str]] = {}
        for block in ("triggers", "conditions", "actions"):
            for step, location in _active(item.get(block) or [], block):
                for wrong in _wrong(step, fixed):
                    found.setdefault(wrong, []).append(location)
        for (rule, entity_id, option), locations in found.items():
            # What selects the option says enough: the comparison beside it has the same cause.
            if rule == COMPARES and (SELECTS, entity_id, option) in found:
                continue
            findings.append(
                {
                    "rule_id": rule,
                    "object_id": item["object_id"],
                    "classification": "problem",
                    "confidence": 0.98 if rule == SELECTS else 0.6,
                    "first_detected_at": None,
                    "affected_object": f"{entity_id} → {option}",
                    "evidence": [
                        {
                            "kind": "missing_option",
                            "source": "automation_config",
                            "location": locations[0],
                            "entity_id": entity_id,
                            "option": option,
                            "options": fixed[entity_id][:LISTED],
                            "count": len(locations),
                            "places": locations[:PLACES],
                        }
                    ],
                }
            )
    return findings


def older_decision(finding: Mapping[str, Any]) -> str | None:
    """The key under which a decision was kept while the finding was still a rule of its own."""
    if finding["rule_id"] == VIEW_RULE:
        return f"policy.dashboard_navigation|{finding['object_id']}|"
    if finding["rule_id"] in (SELECTS, COMPARES):
        return f"policy.input_select_options|{finding['evidence'][0]['entity_id']}|"
    return None


OLDER_RULES = ("policy.dashboard_navigation|", "policy.input_select_options|")
