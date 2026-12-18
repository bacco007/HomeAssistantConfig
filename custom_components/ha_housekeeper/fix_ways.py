"""The ways to fix a finding: what Housekeeper can offer for it, the recommended one first.

Only names the ways; nothing here changes anything. A way is a note to wait, a link into Home Assistant
or a step of the panel that has its own preview and confirmation. The three exits (intended, later, hidden)
come with every finding and are not listed.
"""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any
from urllib.parse import quote

from .cleanup import USAGE_RELATIONS
from .finding_topics import BROKEN_REFERENCES, DOWN, FAILING_AUTOMATIONS, UNNEEDED

WAIT_STATES = ("setup_retry", "setup_in_progress", "paused")
QUIET_OUTAGE_DAYS = 7  # a device that has been down this long, with (almost) nothing on it, is most likely off on purpose
QUIET_OUTAGE_FOLLOWERS = 2
RESTART_STATES = ("migration_error", "failed_unload")


def _domain(snapshot: dict[str, Any], entry_id: str) -> str | None:
    for item in snapshot.get("objects", []):
        if item["object_type"] == "config_entry" and item["object_id"] == entry_id:
            return item.get("domain")
    return None


def _quiet_outage(finding: dict[str, Any], snapshot: dict[str, Any]) -> bool:
    """Whether an outage has lasted a week or more and almost nothing depends on it."""
    since = finding.get("first_detected_at")
    if not since:
        return False
    try:
        began = datetime.fromisoformat(since)
    except ValueError:
        return False
    if began.tzinfo is None:  # a stored time without a zone: Housekeeper writes UTC
        began = began.replace(tzinfo=UTC)
    age = datetime.now(UTC) - began
    if age.days < QUIET_OUTAGE_DAYS:
        return False
    cause = next(
        (c for c in snapshot.get("causes", []) if c.get("finding_key") == finding.get("key")), None
    )
    if cause is None:
        return True
    return cause.get("total_followers", 0) <= QUIET_OUTAGE_FOLLOWERS and not any(
        (cause.get("consumers") or {}).values()
    )


def mark_quiet_outages(snapshot: dict[str, Any]) -> None:
    """Flag the device outages that are quiet, so that a card can recommend the same as the page of the finding."""
    for finding in snapshot.get("findings", []):
        if finding.get("rule_id") == "device.down" and _quiet_outage(finding, snapshot):
            finding["quiet_outage"] = True
        else:
            finding.pop("quiet_outage", None)


def mark_deletions(snapshot: dict[str, Any]) -> None:
    """Flag the automations whose lost call is all they do (``lone_call``), where deleting is advised, and why not.

    The card of the first cleanup reads both flags before the ways of the finding have come in.
    """
    for finding in snapshot.get("findings", []):
        finding.pop("lone_call", None)
        finding.pop("delete_advised", None)
        finding.pop("delete_held", None)
        if lone_call(finding):
            finding["lone_call"] = True
            if deletion_advised(finding, snapshot):
                finding["delete_advised"] = True
            else:  # why not: something uses it, or a plan cannot delete it from where it is
                finding["delete_held"] = "used" if _used(finding, snapshot) else "file"


def _way(way: str, kind: str, recommended: bool = False, **fields: Any) -> dict[str, Any]:
    return {"way": way, "kind": kind, "recommended": recommended, **fields}


REMOVABLE_TARGETS = ("entity", "device", "area", "floor", "label")
ID_TARGETS = (
    "area",
    "floor",
    "label",
)  # plain identifiers: replaced by an existing one of the same kind
REWRITABLE_OWNERS = ("automation", "script", "scene", "dashboard")


def lone_call(finding: dict[str, Any]) -> bool:
    """Whether the call that is gone is all the automation does (see ``service_check._lone_call``)."""
    return finding.get("rule_id") == "automation.missing_service" and bool(
        (finding.get("evidence") or [{}])[0].get("only_step")
    )


def _used(finding: dict[str, Any], snapshot: dict[str, Any]) -> bool:
    key = f"entity:{finding['object_id']}"
    return any(
        edge["target"] == key and edge["relation"] in USAGE_RELATIONS
        for edge in snapshot.get("edges", [])
    )


def deletion_advised(finding: dict[str, Any], snapshot: dict[str, Any]) -> bool:
    """Deleting is the best way: the call that is gone is all the automation does, nothing uses it, and a plan can delete it.

    A plan deletes only from ``automations.yaml`` (``in_yaml``, said by the scan).
    """
    return (
        lone_call(finding)
        and bool((finding.get("evidence") or [{}])[0].get("in_yaml"))
        and not _used(finding, snapshot)
    )


def _broken_ways(
    finding: dict[str, Any], refactor_enabled: bool, snapshot: dict[str, Any] | None = None
) -> list[dict[str, Any]]:
    """The ways for a reference whose target is gone: replace the target (an entity), or open the editor."""
    snapshot = snapshot or {}
    domain, _, kind = finding["rule_id"].partition(".missing_")
    ways: list[dict[str, Any]] = []
    if (finding.get("evidence") or [{}])[0].get("integration_settings"):
        # Only the integration itself may change its settings.
        page = _domain(snapshot, finding["object_id"])
        path = f"/config/integrations/integration/{page}" if page else "/config/integrations"
        return [_way("open_integration", "link", True, path=path)]
    if kind == "tracker":
        # A person from YAML is changed in that file, by hand; any other one Housekeeper can rewrite.
        by_hand = bool((finding.get("evidence") or [{}])[0].get("person_yaml"))
        if by_hand:
            return [_way("person_yaml", "info", True)]
        suggestions = finding.get("suggestions") or []
        replace = _way(
            "replace_target",
            "panel",
            True,
            target=finding["affected_object"],
            suggestion=suggestions[0] if suggestions else None,
        )
        return [replace, _way("open_person", "link", path="/config/person")]
    if domain == "config_file":
        return [_way("restore_include", "info", True), _way("remove_include", "info")]
    if domain == "assistant":
        ways.append(_way("choose_engine", "link", True, path="/config/voice-assistants/assistants"))
        if (finding.get("evidence") or [{}])[0].get("reason") == "disabled":
            path = f"/config/entities?search={quote(str(finding['affected_object']))}"
            ways.append(_way("enable_engine", "link", path=path))
        else:
            ways.append(_way("return_engine", "link", path="/config/integrations/dashboard"))
        return ways
    if domain == "intent":
        return [_way("edit_intent", "info", True)]
    if kind == "card":
        evidence = (finding.get("evidence") or [{}])[0]
        if evidence.get("reason") == "unregistered":
            ways.append(_way("add_resource", "link", True, path="/config/lovelace/resources"))
        elif evidence.get("store"):
            ways.append(_way("install_card", "link", True, path="/hacs/dashboard"))
    if kind == "entity" and finding.get("affected_object"):
        suggestions = finding.get("suggestions") or []
        ways.append(
            _way(
                "replace_target",
                "panel",
                True,
                target=finding["affected_object"],
                suggestion=suggestions[0] if suggestions else None,
            )
        )
    elif kind in ID_TARGETS and finding.get("affected_object") and domain in REWRITABLE_OWNERS:
        ways.append(
            _way(
                "replace_target",
                "panel",
                True,
                target=finding["affected_object"],
                target_kind=kind,
            )
        )
    elif (
        kind == "service"
        and finding.get("affected_object")
        # A dashboard only where there is a call Housekeeper can rewrite: not a YAML file, not a popup's data.
        and (
            domain in ("automation", "script", "config_entry")
            or (domain == "dashboard" and (finding.get("evidence") or [{}])[0].get("rewritable"))
        )
    ):
        ways.append(
            _way(
                "replace_target",
                "panel",
                True,
                target=finding["affected_object"],
                target_kind="action",
            )
        )
    if (
        finding["rule_id"].startswith("automation.")
        and kind in REMOVABLE_TARGETS
        and finding.get("affected_object")
    ):
        ways.append(
            _way(
                "remove_reference",
                "panel",
                target=finding["affected_object"],
                enabled=refactor_enabled,
            )
        )
    if finding["rule_id"] == "automation.missing_service" and kind == "service":
        # Switching it off or deleting it: both with a preview. Only where the call is all it does, and nothing
        # uses it, is deleting the recommended way; else the editor is.
        advised = deletion_advised(finding, snapshot)
        if advised:
            for way in ways:
                way["recommended"] = False
        automation: dict[str, Any] = next(
            (
                o
                for o in snapshot.get("objects", [])
                if o["object_type"] == "automation" and o["object_id"] == finding["object_id"]
            ),
            {},
        )
        if automation.get("status") != "disabled":
            ways.append(_way("disable_automation", "panel"))
        ways.append(_way("delete_automation", "panel", advised))
    ways.append(_way("open_editor", "panel", not any(w["recommended"] for w in ways)))
    return ways


# The objects an object note can be set on; the others have no note, so a way that says "note it" would lead nowhere.
NOTE_DOMAINS = frozenset({"entity", "device", "config_entry", "app"})
DELETABLE_AUTOMATION_RULES = frozenset(
    {"automation.never_triggered", "automation.stale", "automation.disabled_long"}
)
DISABLEABLE_AUTOMATION_RULES = frozenset({"automation.never_triggered", "automation.stale"})


def _unneeded_ways(finding: dict[str, Any]) -> list[dict[str, Any]]:
    """The ways for something unneeded.

    An automation: the careful step first (switched off, it can be switched on again), then deleting it, and the
    round last, a tool for many objects at once. Anything else: the round first; the note and the actions of the
    object only where the object has them.
    """
    rule_id = finding["rule_id"]
    if rule_id in DELETABLE_AUTOMATION_RULES:
        disableable = rule_id in DISABLEABLE_AUTOMATION_RULES
        ways = [_way("disable_automation", "panel", True)] if disableable else []
        ways.append(_way("delete_automation", "panel", not disableable))
        ways.append(_way("cleanup_round", "panel"))
        return ways
    ways = [_way("cleanup_round", "panel", True)]
    if rule_id.partition(".")[0] in NOTE_DOMAINS:
        ways += [_way("mark", "panel"), _way("object_actions", "panel")]
    return ways


# What is dead because of dead entities with one common cause (see ``causes.py``): it goes with the outage, so its
# ways are those of an automation or script, not of an entity.
DEAD_FOLLOW_RULES = frozenset(
    {
        "automation.blocked",
        "automation.dead_condition",
        "automation.dead_actions",
        "script.dead_condition",
        "script.dead_actions",
    }
)
# A cause that is off on purpose, quiet, only watched or hidden is no one to send the person to.
NOT_A_START = ("switch_off", "quiet_outage", "long_off", "watching", "ignored")


def _dead_ways(finding: dict[str, Any], snapshot: dict[str, Any]) -> list[dict[str, Any]]:
    """The ways for an automation or script that is dead because of an outage: the cause first, or the editor.

    The cause comes first where it has a finding to go to that is not off on purpose, quiet, watched or hidden;
    otherwise the editor is the way. Only an automation that is blocked has the actions of its object.
    """
    cause: dict[str, Any] = next(
        (c for c in snapshot.get("causes", []) if c.get("id") == finding.get("cause_id")), {}
    )
    head = next(
        (
            f
            for f in snapshot.get("findings", [])
            if cause.get("finding_key") and f.get("key") == cause["finding_key"]
        ),
        None,
    )
    cause_first = head is not None and not any(head.get(flag) for flag in NOT_A_START)
    ways = [_way("fix_cause", "panel", True)] if cause_first else []
    ways.append(_way("open_editor", "panel", not cause_first))
    if finding["rule_id"] == "automation.blocked":
        ways.append(_way("object_actions", "panel"))
    return ways


def ways_for(
    finding: dict[str, Any], snapshot: dict[str, Any], *, refactor_enabled: bool = False
) -> list[dict[str, Any]]:
    """The ways for one finding of the topics "down" and "broken references"; others have none yet."""
    if finding.get("cause_id") and finding["rule_id"] in DEAD_FOLLOW_RULES:
        return _dead_ways(finding, snapshot)
    if finding.get("topic") == BROKEN_REFERENCES:
        return _broken_ways(finding, refactor_enabled, snapshot)
    if finding.get("topic") == FAILING_AUTOMATIONS:
        caused = bool(finding.get("cause_id"))
        ways: list[dict[str, Any]] = [_way("fix_cause", "panel", True)] if caused else []
        ways.append(_way("open_editor", "panel", not caused))
        if finding["rule_id"] in ("automation.run_failing", "automation.never_ok"):
            ways.append(_way("catch_error", "panel", enabled=refactor_enabled))
        if finding["rule_id"] == "automation.blocked":
            ways.append(_way("object_actions", "panel"))
        if finding["rule_id"] in ("automation.option_gone", "automation.option_never"):
            ways.append(_way("add_option", "link", path="/config/helpers"))
        return ways
    if finding.get("topic") == UNNEEDED:
        return _unneeded_ways(finding)
    if finding.get("topic") != DOWN:
        return []
    rule = finding["rule_id"]
    ways = []
    if rule == "config_entry.not_loaded":
        evidence = (finding.get("evidence") or [{}])[0]
        state = evidence.get("kind")
        # Waiting is no advice once a retry has gone on for days, or auto-pause has given up.
        over = bool(finding.get("long_off") or evidence.get("exhausted"))
        domain = _domain(snapshot, finding["object_id"])
        page = f"/config/integrations/integration/{domain}" if domain else "/config/integrations"
        if state in WAIT_STATES and not over:
            ways.append(_way("wait", "info", True))
        elif state in RESTART_STATES:
            ways.append(_way("restart_or_update", "info", True))
        reloadable = state not in (*WAIT_STATES, *RESTART_STATES)
        if reloadable:
            ways.append(_way("reload", "panel", True))
        ways.append(_way("open_integration", "link", state in WAIT_STATES and over, path=page))
        ways.append(_way("mark", "panel"))
    elif rule == "config_entry.reauth":
        domain = _domain(snapshot, finding["object_id"])
        page = f"/config/integrations/integration/{domain}" if domain else "/config/integrations"
        ways.append(_way("reauth", "link", True, path=page))
        ways.append(_way("mark", "panel"))
    elif rule == "device.down":
        device: dict[str, Any] = next(
            (
                i
                for i in snapshot.get("objects", [])
                if i["object_type"] == "device" and i["object_id"] == finding["object_id"]
            ),
            {},
        )
        single = len(device.get("config_entry_ids") or []) == 1
        quiet = _quiet_outage(finding, snapshot)
        if single:
            ways.append(_way("reload", "panel", not quiet))
        ways.extend(
            [
                _way("mark", "panel", quiet or not single),
                _way("exchange", "panel"),
                _way("object_actions", "panel"),
            ]
        )
    elif rule == "device.not_seen":
        # The note is there already: wait longer, or take it away; a device that is gone for good is swapped or tidied.
        ways.extend(
            [
                _way("wait_more", "panel", True),
                _way("mark_clear", "panel"),
                _way("exchange", "panel"),
                _way("object_actions", "panel"),
            ]
        )
    elif rule == "device.mqtt_silent":
        # Deleting it in Home Assistant also empties its announcement in the broker, so it is done there.
        page = f"/config/devices/device/{quote(finding['object_id'], safe='')}"
        ways.extend(
            [
                _way("check_mqtt", "info", True),
                _way("open_device", "link", path=page),
                _way("mark", "panel"),
            ]
        )
    elif rule == "app.stopped_in_use":
        # The page of the app in Home Assistant, where it is started: a way with a button, not only a sentence.
        page = f"/hassio/addon/{quote(finding['object_id'], safe='')}/info"
        ways.extend([_way("start_app", "link", True, path=page), _way("mark", "panel")])
    else:  # an entity without a value, or silent
        ways.extend(
            [
                _way("mark", "panel", True),
                _way("replace_entity", "panel"),
                _way("object_actions", "panel"),
            ]
        )
    return ways
