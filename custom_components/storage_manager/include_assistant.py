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

from typing import TYPE_CHECKING, Any

from homeassistant.core import HomeAssistant

if TYPE_CHECKING:
    from .coordinator import StorageCoordinator

TOP = 10  # entities shown by name that would no longer be recorded

REASON_USED = "used"
REASON_STATISTICS = "statistics"
REASON_UNKNOWN = "unknown"
REASON_COPY = "copy"


def reason(
    row: dict[str, Any], has_statistics: bool, keep_statistics: bool, copy: bool = False
) -> str | None:
    """Why an entity stays in the include list, or None when it would drop."""
    used = row.get("used")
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
    rows: list[dict[str, Any]],
    with_statistics: set[str],
    *,
    keep_statistics: bool = True,
    copies: set[str] | None = None,
) -> dict[str, Any]:
    """Split the recorded entities into kept and dropped (pure function).

    Only entities that exist and are recorded today count: orphans and
    entities that are excluded already stay as they are either way.
    """
    kept: list[str] = []
    by_reason = {REASON_USED: 0, REASON_STATISTICS: 0, REASON_UNKNOWN: 0, REASON_COPY: 0}
    dropped: list[dict[str, Any]] = []
    rows_24h_total = 0
    for row in rows:
        if row.get("orphan") or not row.get("recorded"):
            continue
        rows_24h_total += int(row.get("rows_24h") or 0)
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
    dropped.sort(
        key=lambda r: (int(r.get("rows_24h") or 0), int(r.get("est_bytes") or 0)), reverse=True
    )
    dropped_24h = sum(int(r.get("rows_24h") or 0) for r in dropped)
    return {
        "recorded": len(kept) + len(dropped),
        "include": len(kept),
        "by_reason": by_reason,
        "dropped": len(dropped),
        "dropped_rows_24h": dropped_24h,
        "dropped_share": round(dropped_24h / rows_24h_total, 3) if rows_24h_total else 0.0,
        "dropped_bytes": sum(int(r.get("est_bytes") or 0) for r in dropped),
        "biggest": [
            {
                "entity_id": r["entity_id"],
                "name": r.get("name") or r["entity_id"],
                "rows_24h": int(r.get("rows_24h") or 0),
                "est_bytes": int(r.get("est_bytes") or 0),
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


def conflicts(*filters: dict[str, Any]) -> dict[str, list[str]]:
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
) -> dict[str, Any]:
    """The include plan for the running instance."""
    listing = await coordinator.async_entity_rows()
    copies = {
        entity_id
        for entry in coordinator.lean_templates.summary().values()
        for entity_id in entry["entity_ids"]
    }
    result = plan(
        listing["rows"],
        statistics_entities(hass),
        keep_statistics=keep_statistics,
        copies=copies,
    )
    filters = listing.get("yaml_filters") or {}
    result["uses_include"] = bool(filters.get("uses_include"))
    result["conflicts"] = conflicts(filters.get("exclude") or {}, coordinator.store.data.filters)
    result["analysis_at"] = listing.get("analysis_at")
    return result
