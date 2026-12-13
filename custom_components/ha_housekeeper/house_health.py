"""The state of the house in a few numbers, for the sensor behind the dashboard card.

The numbers are the ones of the tiles on the overview page of the panel: per topic the objects that have a
finding of their own (a follow-up is a consequence, not a job), and the most urgent finding in that topic. The card and
the panel therefore say the same.
"""

from __future__ import annotations

from typing import Any, Final

from .finding_topics import TOPICS, topic_of
from .history import _finding_key, diff_checkpoints, object_counts
from .urgency import URGENCY_RANK, quiet

OK: Final = "ok"
ATTENTION: Final = "attention"
URGENT: Final = "urgent"
STATES: Final = (OK, ATTENTION, URGENT)


def house_health(snapshot: dict[str, Any], previous: dict[str, Any] | None) -> dict[str, Any]:
    """The state, the objects per topic and what changed since the scan before.

    ``urgent`` while something is "look now", ``attention`` while something is "when you get to it"; what
    can wait or is still watched is listed on the card without a color. ``new`` and ``resolved`` are ``None`` while there is no scan to compare with.
    """
    # The card lists what is watched too, so it counts every open finding, not only what the tiles of the panel do.
    objects, by_topic = object_counts(
        snapshot,
        [f for f in snapshot["findings"] if not f.get("ignored") and not f.get("waiting")],
        snapshot.get("causes", []),
    )
    worst = {name: "none" for name in TOPICS}
    for finding in snapshot["findings"]:
        if finding.get("ignored") or finding.get("watching"):
            continue
        name = str(finding.get("topic") or topic_of(finding["rule_id"]))
        level = str(finding.get("urgency") or "none")
        if name in worst and URGENCY_RANK.get(level, 0) > URGENCY_RANK[worst[name]]:
            worst[name] = level
    top = max((URGENCY_RANK[level] for level in worst.values()), default=0)
    changes = diff_checkpoints(previous, snapshot) if previous is not None else None
    # What is new is counted here and not taken from the comparison: a finding that is hidden is nothing to look at.
    known = set(previous["findings"]) if previous is not None else set()
    fresh = [
        f
        for f in snapshot["findings"]
        if not f.get("ignored") and not quiet(f) and _finding_key(f) not in known
    ]
    return {
        "state": URGENT
        if top >= URGENCY_RANK["now"]
        else ATTENTION
        if top >= URGENCY_RANK["soon"]
        else OK,
        "objects": objects,
        "topics": {
            name: {"objects": by_topic.get(name, 0), "level": worst[name]} for name in TOPICS
        },
        "new": len(fresh) if changes else None,
        "resolved": changes["resolved_findings"]["total"] if changes else None,
        "since": changes["baseline_at"] if changes else None,
    }
