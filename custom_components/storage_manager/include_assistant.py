"""Include assistant: what recording only the used entities would mean.

Instead of excluding entity after entity, the recorder can be told to record
only a list of entities (``recorder: include:``). This module works out that
list from what Storage Manager knows: entities something uses, entities with
long-term statistics (excluding them stops their statistics) and entities
whose use can't be told (domain-wide templates). It shows what the rest
writes today and gives the YAML to copy. Read-only: nothing is written; the
user decides and edits ``configuration.yaml`` themselves.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, TypedDict

from homeassistant.core import HomeAssistant

if TYPE_CHECKING:
    from .coordinator import StorageCoordinator
    from .entity_list import Row

TOP = 10  # entities shown by name that would no longer be recorded

REASON_USED = "used"
REASON_STATISTICS = "statistics"
REASON_UNKNOWN = "unknown"
REASON_COPY = "copy"


class Dropped(TypedDict):
    """An entity that would no longer be recorded."""

    entity_id: str
    name: str
    rows_24h: int
    est_bytes: int


class Split(TypedDict):
    """The recorded entities, split into those the include list names and the others."""

    recorded: int
    include: int
    # REASON_* -> how many stay for it
    by_reason: dict[str, int]
    dropped: int
    dropped_rows_24h: int
    # of all rows a day, 0 to 1
    dropped_share: float
    dropped_bytes: int
    biggest: list[Dropped]
    keep_statistics: bool
    # empty: nothing to include
    yaml: str


class Plan(Split):
    """The same for the running instance."""

    # an include list is there already
    uses_include: bool
    conflicts: dict[str, list[str]]
    analysis_at: float | None


def reason(row: Row, has_statistics: bool, keep_statistics: bool, copy: bool = False) -> str | None:
    """Why an entity stays in the include list, or None when it would drop."""
    used = row["used"]
    if copy:
        # a lean copy replaces an original that is no longer recorded
        return REASON_COPY
    if used == "yes":
        return REASON_USED
    if has_statistics and keep_statistics:
        return REASON_STATISTICS
    if used in (None, "dynamic"):
        return REASON_UNKNOWN
    return None


def render_yaml(entity_ids: list[str]) -> str:
    """The recorder include block for ``configuration.yaml``."""
    lines = ["recorder:", "  include:", "    entities:"]
    lines += [f"      - {entity_id}" for entity_id in sorted(entity_ids)]
    return "\n".join(lines) + "\n"


def plan(
    rows: list[Row],
    with_statistics: set[str],
    *,
    keep_statistics: bool = True,
    copies: set[str] | None = None,
) -> Split:
    """Split the recorded entities into kept and dropped (pure function).

    Only entities that exist and are recorded today count: orphans and
    entities that are excluded already stay as they are either way.
    """
    kept: list[str] = []
    by_reason = {REASON_USED: 0, REASON_STATISTICS: 0, REASON_UNKNOWN: 0, REASON_COPY: 0}
    dropped: list[Row] = []
    rows_24h_total = 0
    for row in rows:
        if row["orphan"] or not row["recorded"]:
            continue
        rows_24h_total += row["rows_24h"]
        why = reason(
            row,
            row["entity_id"] in with_statistics,
            keep_statistics,
            row["entity_id"] in (copies or set()),
        )
        if why is None:
            dropped.append(row)
            continue
        kept.append(row["entity_id"])
        by_reason[why] += 1
    dropped.sort(key=lambda r: (r["rows_24h"], r["est_bytes"]), reverse=True)
    dropped_24h = sum(r["rows_24h"] for r in dropped)
    return {
        "recorded": len(kept) + len(dropped),
        "include": len(kept),
        "by_reason": by_reason,
        "dropped": len(dropped),
        "dropped_rows_24h": dropped_24h,
        "dropped_share": round(dropped_24h / rows_24h_total, 3) if rows_24h_total else 0.0,
        "dropped_bytes": sum(r["est_bytes"] for r in dropped),
        "biggest": [
            {
                "entity_id": r["entity_id"],
                "name": r["name"],
                "rows_24h": r["rows_24h"],
                "est_bytes": r["est_bytes"],
            }
            for r in dropped[:TOP]
        ],
        "keep_statistics": keep_statistics,
        "yaml": render_yaml(kept) if kept else "",
    }


def statistics_entities(hass: HomeAssistant) -> set[str]:
    """Entities with a state class: the recorder compiles long-term statistics for them."""
    return {
        state.entity_id
        for state in hass.states.async_all()
        if state.attributes.get("state_class") is not None
    }


def conflicts(*filters: dict[str, list[str]]) -> dict[str, list[str]]:
    """Excluded domains and patterns: with them, an include list barely matters.

    Home Assistant's recorder filter with entity includes and domain or
    pattern excludes records every entity outside those domains and patterns
    (case 5 of ``entityfilter``): the include list only lets single entities
    back in.
    """
    found: dict[str, set[str]] = {"domains": set(), "entity_globs": set()}
    for block in filters:
        for key, values in found.items():
            values.update(str(v) for v in block.get(key) or [])
    return {key: sorted(values) for key, values in found.items() if values}


async def async_plan(
    hass: HomeAssistant, coordinator: StorageCoordinator, *, keep_statistics: bool = True
) -> Plan:
    """The include plan for the running instance."""
    listing = await coordinator.async_entity_rows()
    copies = {
        entity_id
        for entry in coordinator.lean_templates.summary().values()
        for entity_id in entry["entity_ids"]
    }
    split = plan(
        listing["rows"],
        statistics_entities(hass),
        keep_statistics=keep_statistics,
        copies=copies,
    )
    filters = listing["yaml_filters"]
    return {
        **split,
        "uses_include": bool(filters.get("uses_include")),
        "conflicts": conflicts(filters.get("exclude") or {}, coordinator.store.data.filters),
        "analysis_at": listing["analysis_at"],
    }
