"""Entities that take room in InfluxDB and are of little use there.

Only what the last analysis knows is looked at: how many values an entity
writes, and what kind of values. Nothing is left out by itself; whether a
dashboard outside Home Assistant shows one of them cannot be seen from here.
"""

from __future__ import annotations

from collections.abc import Callable, Collection, Iterable
from fnmatch import translate
import re
from typing import TypedDict

from .advisor import EntityFacts, noise_kind

DAY = 86400
# a share of all values that is worth a line
WORTH = 0.01
# rows of which so many only repeat the value
REPEATS = 0.8
REPEATS_PER_DAY = 100
# what these measure is their state; a thermostat has its temperature beside it
PLAIN_DOMAINS = frozenset({"sensor", "binary_sensor", "switch", "select", "button", "update"})
# so many names that differ in a number only, none of them there for a day
FAMILY = 5
MOST = 10
_NUMBER = re.compile(r"\d+")


class Candidate(TypedDict):
    """One line of the list."""

    # an entity, or a glob for many that come and go
    id: str
    # one of them by name, and how many there are
    example: str
    count: int
    reason: str
    # of all values sent in a day; None: nothing was written lately
    share: float | None
    # named in the user's own lines: only they can take it out
    by_hand: bool


def _families(
    facts: Iterable[EntityFacts], present: Collection[str]
) -> dict[str, list[EntityFacts]]:
    """Glob -> entities that come under ever new numbers and are gone within a day."""
    groups: dict[str, list[EntityFacts]] = {}
    for fact in facts:
        domain, _, name = fact.entity_id.partition(".")
        if _NUMBER.search(name) and fact.oldest is not None and fact.newest is not None:
            glob = f"{domain}.{_NUMBER.sub('[0-9]*', name)}"
            groups.setdefault(glob, []).append(fact)
    found = {}
    for glob, members in groups.items():
        short = [m for m in members if (m.newest or 0) - (m.oldest or 0) < DAY]
        # some of them may be there right now; one that lasts means it is no such family
        stays = {m.entity_id for m in members} - {m.entity_id for m in short}
        gone = [m for m in short if m.entity_id not in present]
        if stays or len(gone) < FAMILY:
            continue
        names = {m.entity_id for m in members}
        # translated once: this runs over every entity there is
        same = re.compile(translate(glob)).match
        if not any(e not in names and same(e) for e in present):
            found[glob] = short
    return found


def candidates(
    facts: list[EntityFacts],
    present: Collection[str],
    sent: Callable[[str], bool],
    can_leave: Callable[[str, str], bool],
) -> list[Candidate]:
    """What need not go to InfluxDB, the heaviest first.

    ``sent``: whether Home Assistant sends an entity. ``can_leave``: whether
    leaving out a name or glob keeps an entity away beside the user's own lines.
    """
    going = [f for f in facts if sent(f.entity_id)]
    total = sum(f.rows_24h for f in going)

    def share(rows: int) -> float | None:
        return rows / total if total else None

    found: list[Candidate] = []
    families = _families(going, present)
    together = {m.entity_id for members in families.values() for m in members}
    for glob, members in families.items():
        found.append(
            {
                "id": glob,
                "example": max(members, key=lambda m: m.newest or 0).entity_id,
                "count": len(members),
                "reason": "short_lived",
                "share": share(sum(m.rows_24h for m in members)),
                "by_hand": not all(can_leave(glob, m.entity_id) for m in members),
            }
        )
    for fact in going:
        part = share(fact.rows_24h) or 0
        if fact.entity_id in together or part < WORTH or fact.entity_id not in present:
            continue
        plain = fact.entity_id.partition(".")[0] in PLAIN_DOMAINS
        if plain and fact.rows_24h >= REPEATS_PER_DAY and fact.attr_only >= REPEATS * fact.rows:
            reason = "repeats"
        elif fact.state_class is None and (kind := noise_kind(fact)):
            reason = kind
        else:
            continue
        found.append(
            {
                "id": fact.entity_id,
                "example": fact.entity_id,
                "count": 1,
                "reason": reason,
                "share": part,
                "by_hand": not can_leave(fact.entity_id, fact.entity_id),
            }
        )
    return sorted(found, key=lambda c: (c["by_hand"], -(c["share"] or 0), c["id"]))[:MOST]
