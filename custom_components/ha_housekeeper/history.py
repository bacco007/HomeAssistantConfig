"""Scan history: compact checkpoints and a pure diff between two scans."""

from __future__ import annotations

import math
from datetime import UTC, datetime, timedelta
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from .const import DEFAULT_HISTORY_DAYS, HISTORY_STORAGE_KEY, LOOSE_TYPES, STORAGE_VERSION
from .finding_topics import topic_of
from .hygiene import finding_key as _finding_key
from .urgency import quiet

SAVE_DELAY = 10
LIST_LIMIT = 500  # entries per section sent to the panel; totals stay exact
PIN_LIMIT = 10  # own scan points; the daily clean-up never touches them
PIN_NAME_MAX = 60


class PinError(Exception):
    """A scan point was not accepted; the message names the reason."""


def _valid_checkpoint(value: Any) -> dict[str, Any] | None:
    """A stored checkpoint, or None when what is on disk is not one."""
    if (
        isinstance(value, dict)
        and isinstance(value.get("at"), str)
        and isinstance(value.get("objects"), dict)
        and all(isinstance(group, dict) for group in value["objects"].values())
        and isinstance(value.get("findings"), list)
    ):
        return value
    return None


# The rules whose outcome depends on a setting: when it changed between two scans, findings that
# vanished were not repaired, the rule just reads differently now.
_OUTAGE_RULES = {
    "entity.state_unavailable",
    "entity.state_unknown",
    "config_entry.not_loaded",
    "device.down",
}
SETTING_RULES = {
    "outage_info_minutes": _OUTAGE_RULES,
    "outage_low_hours": _OUTAGE_RULES,
    "outage_medium_hours": _OUTAGE_RULES,
    "outage_high_hours": _OUTAGE_RULES,
    "unused_automation_days": {
        "automation.disabled_long",
        "automation.stale",
        "automation.never_triggered",
    },
    "stale_hours": {"entity.stale"},
    "mqtt_silent_days": {"device.mqtt_silent"},
}


# The state of the house in points, as the panel reads it: the number of rated objects, minus the weight of each
# object that has a finding ("look now" 5, "when you get to it" 2, "can wait" 1, still watched a half), scaled
# to 100. An object counts once, with its worst level; the followers of a cause are objects too. A snapshot
# from before the urgency is read from its impact.
HEALTH_TYPES = frozenset({"entity", "automation", "script", "scene", "config_entry", "device"})
HEALTH_WEIGHTS = {"now": 5.0, "soon": 2.0, "whenever": 1.0, "watch": 0.5}
_FROM_IMPACT = {"high": "now", "medium": "soon", "low": "whenever"}


def _level(item: dict[str, Any]) -> str:
    if "urgency" not in item:
        return _FROM_IMPACT.get(str(item.get("impact")), "none")
    return "watch" if item.get("watching") else str(item["urgency"])


def _health(snapshot: dict[str, Any]) -> tuple[int, float]:
    """The rated objects and the weight the objects with a finding take off."""
    known = {
        f"{o['object_type']}:{o['object_id']}"
        for o in snapshot["objects"]
        if o["object_type"] in HEALTH_TYPES
    }
    # An automation, script or scene is one object: its registry entity is not rated a second time.
    known -= {
        f"entity:{key.split(':', 1)[1]}"
        for key in list(known)
        if key.split(":", 1)[0] in ("automation", "script", "scene")
    }
    worst: dict[str, float] = {}

    def note(key: str, level: str) -> None:
        if key in known:
            worst[key] = max(worst.get(key, 0.0), HEALTH_WEIGHTS.get(level, 0.0))

    for cause in snapshot.get("causes", []):
        if not cause.get("parent_id"):
            note(f"{cause['object_type']}:{cause['object_id']}", _level(cause))
    for finding in snapshot["findings"]:
        if not finding.get("ignored"):
            key = f"{finding['rule_id'].split('.')[0]}:{finding['object_id']}"
            note(key, _level(finding))
    return len(known), round(sum(worst.values()), 1)


def health_percent(base: int | None, load: float | None) -> float | None:
    """The state of the house in points out of 100, with one decimal; never below 0."""
    if not base or load is None:
        return None
    # Rounded down, so that a house with a finding never reads 100.
    return max(0.0, math.floor(round(1000 * (1 - load / base), 6)) / 10)


# The rules whose finding is a cause itself; any other finding with a cause_id is a follow-up.
CAUSE_OWN_RULES = {
    "config_entry.not_loaded",
    "config_entry.reauth",
    "device.down",
    "app.stopped_in_use",
}


def _is_follower(finding: dict[str, Any]) -> bool:
    return bool(finding.get("cause_id")) and finding.get("rule_id") not in CAUSE_OWN_RULES


def _is_follow_up(finding: dict[str, Any], causes: dict[str, dict[str, Any]]) -> bool:
    """A follow-up as the panel counts it: below a real cause, or the own finding of a cause that hangs below another.

    The callers of a missing target (a virtual cause) are no follow-ups: each of them is a job of its own.
    """
    cause = causes.get(finding.get("cause_id") or "")
    if not finding.get("cause_id") or (cause and cause.get("virtual")):
        return False
    return finding.get("rule_id") not in CAUSE_OWN_RULES or bool(cause and cause.get("parent_id"))


def _owner(finding: dict[str, Any], devices: set[str], entity_device: dict[str, str]) -> str:
    """The object a finding belongs to in the grouped list: an entity with a device belongs to the device."""
    kind = str(finding.get("rule_id") or "").split(".")[0]
    object_id = str(finding.get("object_id") or "")
    device = entity_device.get(object_id) if kind == "entity" else None
    return f"device:{device}" if device and device in devices else f"{kind}:{object_id}"


def is_aside(finding: dict[str, Any]) -> bool:
    """Whether an open finding stands outside "Open" (``isAside`` in the panel): watched, or left over."""
    if finding.get("resurfaced") or finding.get("in_work"):
        return False
    if finding.get("watching"):
        return True
    return finding.get("rule_id") == "entity.not_provided" and finding.get("impact") in (
        "info",
        "low",
    )


def _quiet_cause(cause: dict[str, Any]) -> bool:
    """A cause that is only watched; one that carries the urgency of what hangs on it is not."""
    return bool(cause.get("watching")) and cause.get("urgency") in (None, "none", "watch")


def object_counts(
    snapshot: dict[str, Any], findings: list[dict[str, Any]], listed: list[dict[str, Any]]
) -> tuple[int, dict[str, int]]:
    """How many objects ``findings`` and the ``listed`` causes name, and per topic the sites of work."""
    # The tiles count objects: every object with an open finding, and per topic the objects with a finding of their own
    # (a follow-up is a consequence, not a site of work), so a curve changes only when a house really gets better or worse.
    devices = {i["object_id"] for i in snapshot["objects"] if i["object_type"] == "device"}
    entity_device = {
        i["object_id"]: i["device_id"]
        for i in snapshot["objects"]
        if i["object_type"] == "entity" and i.get("device_id")
    }
    causes = {c.get("id"): c for c in snapshot.get("causes", [])}
    affected: set[str] = set()
    sites: dict[str, set[str]] = {}
    for finding in findings:
        owner = _owner(finding, devices, entity_device)
        name = str(finding.get("topic") or topic_of(finding["rule_id"]))
        affected.add(owner)
        site = sites.setdefault(name, set())
        if not _is_follow_up(finding, causes):
            site.add(owner)
            continue
        # The top of the chain stands for it when that has no finding of its own: a device that is down below an
        # integration is no job of its own.
        cause = causes.get(finding.get("cause_id") or "") or {}
        for _ in range(20):
            above = causes.get(cause.get("parent_id") or "")
            if not above:
                break
            cause = above
        if cause and not cause.get("virtual") and not cause.get("finding_key"):
            site.add(f"{cause['object_type']}:{cause['object_id']}")
    # The panel lists every real cause as an object of its own, whether or not it has a finding (a virtual one, a missing
    # target, is no object), so the total counts them as well.
    affected.update(f"{c['object_type']}:{c['object_id']}" for c in listed if not c.get("virtual"))
    # A topic with findings is never "none": the objects it names are at least one.
    lead_object_topics = {name: max(len(site), 1) for name, site in sites.items()}
    return len(affected), lead_object_topics


def make_checkpoint(snapshot: dict[str, Any]) -> dict[str, Any]:
    """Reduce a snapshot to what a later comparison needs."""
    objects: dict[str, dict[str, str]] = {}
    for item in snapshot["objects"]:
        if item["object_type"] in LOOSE_TYPES:
            continue  # it comes and goes with its finding, which is the change
        objects.setdefault(item["object_type"], {})[item["object_id"]] = item["status"]
    # A finding that still waits (a hint watched for less than its time) is listed but not counted.
    open_findings = [
        f for f in snapshot["findings"] if not f.get("ignored") and not f.get("waiting")
    ]
    classes: dict[str, int] = {}
    for finding in open_findings:
        name = str(finding.get("classification") or "")
        classes[name] = classes.get(name, 0) + 1
    # The tiles of the findings page count every open finding by its reason: what starts an outage chain is one
    # reason ("outage") whatever its class, so its curve does not split over several classes.
    reasons: dict[str, int] = {}
    for finding in open_findings:
        name = (
            "outage"
            if finding.get("rule_id") in CAUSE_OWN_RULES
            else str(finding.get("classification") or "")
        )
        reasons[name] = reasons.get(name, 0) + 1
    # Without the follow-ups that hang on a cause: kept for the points stored before the reasons.
    lead_classes: dict[str, int] = {}
    for finding in open_findings:
        if not _is_follower(finding):
            name = str(finding.get("classification") or "")
            lead_classes[name] = lead_classes.get(name, 0) + 1
    # The open findings of each topic, with and without the follow-ups, for the sparklines of the topic tiles.
    topics: dict[str, int] = {}
    lead_topics: dict[str, int] = {}
    for finding in open_findings:
        name = str(finding.get("topic") or topic_of(finding["rule_id"]))
        topics[name] = topics.get(name, 0) + 1
        if not _is_follower(finding):
            lead_topics[name] = lead_topics.get(name, 0) + 1
    # The curves of the tiles count what the tiles count: what is still watched and what an integration no longer
    # provides stands in a place of its own and is not in them.
    affected, lead_object_topics = object_counts(
        snapshot,
        [f for f in open_findings if not is_aside(f)],
        [c for c in snapshot.get("causes", []) if not _quiet_cause(c)],
    )
    health_base, health_load = _health(snapshot)
    return {
        "at": snapshot["meta"]["scanned_at"],
        "objects": objects,
        # A quiet outage (info, low) is not a change: it enters the list once it is medium.
        "findings": sorted({_finding_key(f) for f in snapshot["findings"] if not quiet(f)}),
        # For the sparklines: open findings, per class, and the state of the house.
        "open": len(open_findings),
        "classes": classes,
        "lead": sum(lead_classes.values()),
        "lead_classes": lead_classes,
        "reasons": reasons,
        "topics": topics,
        "lead_topics": lead_topics,
        "affected": affected,
        "lead_object_topics": lead_object_topics,
        "health_base": health_base,
        "health_load": health_load,
        # The settings that decide whether some findings exist at all.
        "rules": {
            name: snapshot["meta"][name] for name in SETTING_RULES if name in snapshot["meta"]
        },
        # Sources this scan could not read: what is missing from it is unknown, not gone.
        "unchecked": sorted(snapshot["meta"].get("unchecked") or []),
        # Open repairs (domain:issue_id), for the watch after an update.
        "repairs": list(snapshot["meta"].get("repairs") or []),
    }


def diff_checkpoints(base: dict[str, Any], snapshot: dict[str, Any]) -> dict[str, Any]:
    """Describe what changed between a stored checkpoint and the current snapshot."""
    current = make_checkpoint(snapshot)
    by_key = {(i["object_type"], i["object_id"]): i for i in snapshot["objects"]}

    old = {(t, oid): s for t, objs in base["objects"].items() for oid, s in objs.items()}
    now = {(t, oid): s for t, objs in current["objects"].items() for oid, s in objs.items()}

    # An object of a source that one of the two scans could not read did not appear or vanish: it was unseen.
    unchecked = set(snapshot["meta"].get("unchecked") or [])
    unread = unchecked | set(base.get("unchecked") or [])

    def is_unread(t: str, oid: str) -> bool:
        return t in unread or f"{t}:{oid}" in unread

    new_objects = [
        {
            "object_type": t,
            "object_id": oid,
            "name": by_key[(t, oid)]["name"],
            "status": now[(t, oid)],
        }
        for (t, oid) in now.keys() - old.keys()
        if not is_unread(t, oid)
    ]
    removed_objects = [
        {"object_type": t, "object_id": oid}
        for (t, oid) in old.keys() - now.keys()
        if not is_unread(t, oid)
    ]
    unread_objects = [
        {"object_type": t, "object_id": oid}
        for (t, oid) in old.keys() ^ now.keys()
        if is_unread(t, oid)
    ]
    status_changes = [
        {
            "object_type": t,
            "object_id": oid,
            "name": by_key[(t, oid)]["name"],
            "from": old[(t, oid)],
            "to": now[(t, oid)],
        }
        for (t, oid) in now.keys() & old.keys()
        if old[(t, oid)] != now[(t, oid)]
    ]

    base_findings = set(base["findings"])
    new_findings = [
        f for f in snapshot["findings"] if _finding_key(f) not in base_findings and not quiet(f)
    ]
    # Rules that read differently now than at the baseline: what vanished under them was not repaired.
    base_rules = base.get("rules") or {}
    # A checkpoint from before the levels by duration still holds the old setting: every outage reads differently now.
    legacy = "min_unavailable_days" in base_rules and "outage_info_minutes" not in base_rules
    changed = {
        name
        for name in SETTING_RULES
        if (name in base_rules and base_rules[name] != current["rules"].get(name))
        or (legacy and name.startswith("outage_"))
    }
    reworded = set().union(*(SETTING_RULES[name] for name in changed)) if changed else set()
    resolved_findings = []
    ended_findings = []
    # Still there, only quiet (the entity has a value just at times, or the outage is watched): neither resolved
    # nor ended.
    still = {
        _finding_key(f)
        for f in snapshot["findings"]
        if f.get("value_at_times") or f.get("watching")
    }
    for key in sorted(base_findings - set(current["findings"]) - still):
        rule_id, object_id, affected = key.split("|", 2)
        item = {"rule_id": rule_id, "object_id": object_id, "affected_object": affected or None}
        owner = (rule_id.split(".")[0], object_id)
        # Said only when it is proven: "resolved" needs the object still there, a rule that reads the
        # same and a source that was read. Otherwise the end is listed with its reason, not counted.
        if owner[0] in unchecked or f"{owner[0]}:{owner[1]}" in unchecked:
            ended_findings.append({**item, "reason": "unchecked"})
        elif owner[0] in LOOSE_TYPES:
            resolved_findings.append(item)  # read again and nothing is missing any more
        elif owner not in now:
            ended_findings.append(
                {**item, "reason": "object_removed" if owner in old else "unknown"}
            )
        elif rule_id in reworded:
            ended_findings.append({**item, "reason": "rules_changed"})
        else:
            resolved_findings.append(item)

    def cut(rows: list[dict[str, Any]]) -> dict[str, Any]:
        rows = sorted(rows, key=lambda r: (r.get("object_type", ""), r["object_id"]))
        return {"total": len(rows), "items": rows[:LIST_LIMIT]}

    return {
        "baseline_at": base["at"],
        "scanned_at": current["at"],
        "new_objects": cut(new_objects),
        "removed_objects": cut(removed_objects),
        "unread_objects": {"total": len(unread_objects)},
        "status_changes": cut(status_changes),
        "new_findings": cut(new_findings),
        "resolved_findings": cut(resolved_findings),
        "ended_findings": cut(ended_findings),
        "new_rating": legacy,
    }


def _topics_from_keys(checkpoint: dict[str, Any]) -> dict[str, int] | None:
    """The findings of a point stored before the topics, counted by topic: the rule is the start of each key.

    Hidden findings are among the keys, so the count can be a little high; the line without follow-ups cannot
    be recounted and starts with the topics.
    """
    keys = checkpoint.get("findings")
    if not isinstance(keys, list):
        return None
    counts: dict[str, int] = {}
    for key in keys:
        name = topic_of(str(key).split("|", 1)[0])
        counts[name] = counts.get(name, 0) + 1
    return counts


def checkpoint_counts(checkpoint: dict[str, Any]) -> dict[str, int]:
    """Totals for the timeline, derived from what a checkpoint already stores."""
    return {
        "objects": sum(len(objs) for objs in checkpoint["objects"].values()),
        "findings": len(checkpoint["findings"]),
    }


def _local_day(at: str) -> str:
    """The calendar day of a timestamp in Home Assistant's time zone, the day the panel shows."""
    try:
        moment = datetime.fromisoformat(at)
    except ValueError:
        return at[:10]
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=UTC)
    return dt_util.as_local(moment).date().isoformat()


def _one_per_day(checkpoints: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Keep the last checkpoint of each local day (older files counted the day in UTC)."""
    last: dict[str, dict[str, Any]] = {}
    for checkpoint in sorted(checkpoints, key=lambda cp: cp["at"]):
        last[_local_day(checkpoint["at"])] = checkpoint
    return list(last.values())


def _age_cutoff(at: str, days: int) -> str:
    """ISO timestamp ``days`` before ``at``; checkpoints older than this are dropped."""
    try:
        return (datetime.fromisoformat(at) - timedelta(days=days)).isoformat()
    except ValueError:
        return ""


class ScanHistory:
    """Persist the previous scan, the last scan of each earlier day and the scan points you set yourself."""

    def __init__(self, hass: HomeAssistant) -> None:
        self.retention_days = DEFAULT_HISTORY_DAYS
        self._store: Store[dict[str, Any]] = Store(hass, STORAGE_VERSION, HISTORY_STORAGE_KEY)
        self._latest: dict[str, Any] | None = None
        self._previous: dict[str, Any] | None = None
        self._daily: list[dict[str, Any]] = []
        self._pinned: list[dict[str, Any]] = []

    async def async_load(self) -> None:
        """Load stored checkpoints."""
        data = await self._store.async_load()
        if not isinstance(data, dict):
            return
        self._latest = _valid_checkpoint(data.get("latest"))
        self._previous = _valid_checkpoint(data.get("previous"))
        daily = data.get("daily")
        self._daily = _one_per_day(
            [cp for cp in daily if _valid_checkpoint(cp)] if isinstance(daily, list) else []
        )
        pinned = data.get("pinned")
        self._pinned = [
            {**cp, "name": str(cp.get("name") or "")[:PIN_NAME_MAX]}
            for cp in (pinned if isinstance(pinned, list) else [])
            if _valid_checkpoint(cp)
        ][:PIN_LIMIT]

    @property
    def previous(self) -> dict[str, Any] | None:
        """The scan before the latest one."""
        return self._previous

    def record(self, snapshot: dict[str, Any]) -> None:
        """Remember a finished scan; the last one becomes the 'previous' baseline."""
        checkpoint = make_checkpoint(snapshot)
        if self._latest is not None:
            self._previous = self._latest
            if _local_day(self._latest["at"]) != _local_day(checkpoint["at"]):
                self._daily = [*self._daily, self._latest]
        if self._daily:
            cutoff = _age_cutoff(checkpoint["at"], self.retention_days)
            self._daily = [cp for cp in self._daily if cp["at"] >= cutoff]
        self._latest = checkpoint
        self._store.async_delay_save(self._as_dict, SAVE_DELAY)

    def _as_dict(self) -> dict[str, Any]:
        return {
            "latest": self._latest,
            "previous": self._previous,
            "daily": self._daily,
            "pinned": self._pinned,
        }

    def pin(self, snapshot: dict[str, Any], name: str) -> None:
        """Keep this scan as a comparison point until it is deleted."""
        if snapshot["meta"].get("preliminary"):
            raise PinError("preliminary")
        name = name.strip()
        if len(name) > PIN_NAME_MAX:
            raise PinError("name")
        checkpoint = make_checkpoint(snapshot)
        if any(cp["at"] == checkpoint["at"] for cp in self._pinned):
            raise PinError("exists")
        if len(self._pinned) >= PIN_LIMIT:
            raise PinError("too_many")
        self._pinned.append({**checkpoint, "name": name})
        self._store.async_delay_save(self._as_dict, SAVE_DELAY)

    def unpin(self, baseline: str) -> None:
        """Delete a scan point by its id (``pin:<time>``)."""
        before = len(self._pinned)
        self._pinned = [cp for cp in self._pinned if f"pin:{cp['at']}" != baseline]
        if len(self._pinned) == before:
            raise PinError("not_found")
        self._store.async_delay_save(self._as_dict, SAVE_DELAY)

    def baselines(self) -> list[dict[str, str]]:
        """List selectable comparison points, newest first."""
        options = []
        if self._previous is not None:
            options.append(
                {"id": "previous", "at": self._previous["at"], **checkpoint_counts(self._previous)}
            )
        options.extend(
            {
                "id": f"pin:{cp['at']}",
                "at": cp["at"],
                "name": cp["name"],
                "pinned": True,
                **checkpoint_counts(cp),
            }
            for cp in sorted(self._pinned, key=lambda c: c["at"], reverse=True)
        )
        options.extend(
            {"id": cp["at"], "at": cp["at"], **checkpoint_counts(cp)}
            for cp in reversed(self._daily)
            if self._previous is None or cp["at"] != self._previous["at"]
        )
        return options

    def series(self) -> dict[str, Any]:
        """Totals per day for the sparklines: the stored days plus the latest scan, oldest first."""
        checkpoints = list(self._daily)
        if self._latest is not None:
            if checkpoints and _local_day(checkpoints[-1]["at"]) == _local_day(self._latest["at"]):
                checkpoints.pop()
            checkpoints.append(self._latest)
        return {
            "retention_days": self.retention_days,
            "points": [
                {
                    "at": cp["at"],
                    **checkpoint_counts(cp),
                    "open": cp.get("open"),
                    "classes": cp.get("classes"),
                    "lead": cp.get("lead"),
                    "lead_classes": cp.get("lead_classes"),
                    "reasons": cp.get("reasons"),
                    # A point that stores its topics, even none (a clean house), is not recounted from its keys.
                    "topics": cp["topics"] if "topics" in cp else _topics_from_keys(cp),
                    "lead_topics": cp.get("lead_topics"),
                    "affected": cp.get("affected"),
                    "lead_object_topics": cp.get("lead_object_topics"),
                    "health": health_percent(cp.get("health_base"), cp.get("health_load")),
                    "rated": cp.get("health_base"),
                    "unavailable": sum(
                        1
                        for objs in cp["objects"].values()
                        for status in objs.values()
                        if status == "unavailable"
                    ),
                }
                for cp in checkpoints
            ],
        }

    def compare(self, snapshot: dict[str, Any], baseline: str = "previous") -> dict[str, Any]:
        """Compare the current snapshot with a baseline; an empty result if none exists."""
        if baseline == "previous":
            base = self._previous
        elif isinstance(baseline, str) and baseline.startswith("pin:"):
            base = next((cp for cp in self._pinned if f"pin:{cp['at']}" == baseline), None)
        else:
            base = next((cp for cp in self._daily if cp["at"] == baseline), None)
        result: dict[str, Any] = {
            "baselines": self.baselines(),
            "baseline": baseline,
            "retention_days": self.retention_days,
            "current": checkpoint_counts(make_checkpoint(snapshot)),
        }
        if base is None:
            return {**result, "available": False}
        return {**result, "available": True, **diff_checkpoints(base, snapshot)}
