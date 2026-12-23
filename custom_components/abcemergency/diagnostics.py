"""Redacted diagnostics download for the ABC Emergency integration.

What this module returns is an allowlist, served in the ``data`` section of
the file. It reports integration status, the selected state code, refresh
health, coverage codes and counts only. It holds no config entry data,
coordinates, zone or person names, person entity IDs, incident IDs, headlines
or upstream payloads.

These statements do not cover the whole file. Home Assistant adds other
sections, and on some versions every repair of this integration, with another
entry's area names and ID (#288). ``ISSUE_KEYS_TO_REDACT`` removes the area
names only on a Core that reads it. It never removes the entry ID.
"""

from __future__ import annotations

import re
from datetime import datetime
from typing import TYPE_CHECKING, Final

from homeassistant.config_entries import ConfigEntryState
from homeassistant.helpers import entity_registry as er
from homeassistant.loader import async_get_integration
from homeassistant.util import slugify

from .const import (
    DOMAIN,
    INSTANCE_TYPE_PERSON,
    INSTANCE_TYPE_STATE,
    SETUP_FAILURES,
    SOURCE,
)
from .coverage_status import Coverage, assess_coverage
from .entity import entity_source_for_entry, scoped_marker_entity_id, scoped_marker_prefix
from .models import DiagnosticCounts
from .warning_levels import MAX_FUTURE_SKEW, warning_freshness

if TYPE_CHECKING:
    from homeassistant.config_entries import ConfigEntry
    from homeassistant.core import HomeAssistant

    from .coordinator import ABCEmergencyCoordinator
    from .models import CoordinatorData

# Public Core hook: Core redacts these placeholders in its copy of each repair
# that it adds to the file. The stored repair does not change. Core 2026.12.2 and
# earlier releases do not read it (#288). List each placeholder in strings.json.
ISSUE_KEYS_TO_REDACT: Final[tuple[str, ...]] = ("restore",)

# Snapshot fields whose empty value would read as "no warnings".
_NEGATIVE_UNPROVEN_KEYS = (
    "total_count",
    "nearby_count",
    "containing_count",
    "inside_polygon",
    "incidents_by_type",
    "source_freshness",
    "source_freshness_population",
)

# Settings domains where Home Assistant itself stores a "should_expose" flag.
_ASSISTANTS = frozenset({"conversation", "cloud.alexa", "cloud.google_assistant"})


def _freshness_counts(data: CoordinatorData, now: datetime | None) -> dict[str, int] | None:
    """Count the warnings listed for a state by source age at this report.

    Only state entries use this: the feed is public and not tied to a place. A
    zone or person count of nearby warnings would show which public warnings are
    near the monitored point, so it is never exported. No time or ID leaves here.
    Age is read from each validated source time against one UTC time for the
    report. A missing time, or one later than the allowed skew, is ``unknown``.
    The counts say nothing about how many warnings exist, and a recent time proves
    neither complete coverage nor which of several duplicates won (#282).
    """
    if data.ambiguous_ids:
        return None
    counts: dict[str, int] = {}
    for incident in data.incidents:
        updated = incident.updated
        if (
            now is None
            or updated is None
            or updated.tzinfo is None
            or updated - now > MAX_FUTURE_SKEW
        ):
            key = "unknown"
        else:
            key, _ = warning_freshness(updated, now)
        counts[key] = counts.get(key, 0) + 1
    return counts


def _marker_defaults(row: er.RegistryEntry, scoped: str, source_prefix: str) -> set[str]:
    """Recognise the generated object ID, not just the collision suffix."""
    if not row.unique_id.startswith(scoped):
        # Releases before 0.4.4 could build the ID from the headline.
        return {slugify(row.unique_id), slugify(row.original_name or row.unique_id)}
    encoded = row.unique_id.removeprefix(scoped)
    try:
        incident_id = bytes.fromhex(encoded).decode()
    except ValueError:
        return set()
    if not incident_id or incident_id.encode().hex() != encoded:
        return set()
    requested = f"geo_location.{slugify(source_prefix + incident_id)}"
    return {scoped_marker_entity_id(requested, row.unique_id).partition(".")[2]}


def _is_customised(row: er.RegistryEntry, default_ids: set[str]) -> bool:
    """Return whether a marker row differs from what Home Assistant creates."""
    # Newer Core gives every row a "computed name" alias; older Core gives none.
    computed_name = getattr(er, "COMPUTED_NAME", None)
    default_aliases = [] if computed_name is None else [computed_name]
    object_id = row.entity_id.partition(".")[2]
    return bool(
        row.name is not None
        or row.icon is not None
        or row.area_id is not None
        or row.labels
        or row.categories
        or list(row.aliases) != default_aliases
        or row.entity_category is not None
        or row.hidden_by is not None
        or row.disabled_by is not None
        or (object_id not in default_ids and re.sub(r"_\d+$", "", object_id) not in default_ids)
    )


def _marker_registry_report(
    hass: HomeAssistant,
    entry: ConfigEntry,
    coordinator: ABCEmergencyCoordinator | None,
) -> dict[str, int]:
    """Count this entry's marker registry rows without changing any of them.

    ABC omitting an incident does not prove that it cleared, so
    ``unmatched_restored`` is not a list of rows that are safe to delete.
    Rows are only classified against a successful, complete snapshot.
    """
    rows = [
        row
        for row in er.async_entries_for_config_entry(er.async_get(hass), entry.entry_id)
        if row.platform == DOMAIN and row.domain == "geo_location"
    ]
    report = {"total": len(rows)}
    if coordinator is None:
        return report
    data = coordinator.data
    if (
        data is None
        or not coordinator.last_update_success
        or not data.feed_complete
        or not data.location_available
    ):
        return report

    # SOURCE is the unique ID prefix that v0.1.0 used for every entry.
    scoped = scoped_marker_prefix(entry.entry_id)
    prefixes = (f"{entity_source_for_entry(entry)}_", f"{SOURCE}_", scoped)
    current_ids = {
        prefix + (incident.id.encode().hex() if prefix == scoped else incident.id)
        for prefix in prefixes
        for incident in data.incidents + data.containing_incidents
    }
    report |= dict.fromkeys(
        (
            "current",
            "customised",
            "assistant_settings_only",
            "not_restored",
            "unrecognised",
            "unmatched_restored",
        ),
        0,
    )
    for row in rows:
        state = hass.states.get(row.entity_id)
        if row.unique_id in current_ids:
            bucket = "current"
        elif not (defaults := _marker_defaults(row, scoped, prefixes[0])):
            bucket = "unrecognised"
        elif _is_customised(row, defaults) or any(
            domain not in _ASSISTANTS or set(options) != {"should_expose"}
            for domain, options in row.options.items()
        ):
            bucket = "customised"
        elif row.options:
            bucket = "assistant_settings_only"
        elif state is None or not state.attributes.get("restored"):
            bucket = "not_restored"
        elif not row.unique_id.startswith(prefixes):
            bucket = "unrecognised"
        else:
            bucket = "unmatched_restored"
        report[bucket] += 1
    return report


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant,
    entry: ConfigEntry,
) -> dict[str, object]:
    """Return redacted diagnostics for a config entry.

    Args:
        hass: Home Assistant instance.
        entry: Config entry to describe.

    Returns:
        A JSON serializable dict with status fields and counts only.
    """
    integration = await async_get_integration(hass, DOMAIN)
    coordinator: ABCEmergencyCoordinator | None = hass.data.get(DOMAIN, {}).get(entry.entry_id)

    diagnostics: dict[str, object] = {
        "integration_version": integration.version,
        "loaded": coordinator is not None,
        "instance_type": None,
        "selected_state": None,
        "last_refresh_succeeded": None,
        "coverage_status": None,
        "coverage_reason": None,
        "feed_incomplete": None,
        "counts_basis": None,
        "location_available": None,
        "total_count": None,
        "nearby_count": None,
        "containing_count": None,
        "inside_polygon": None,
        "rejected_polygon_count": None,
        "incidents_by_type": None,
        "source_freshness": None,
        "source_freshness_population": None,
        "marker_registry": None,
    }

    if coordinator is None:
        diagnostics["marker_registry"] = _marker_registry_report(hass, entry, None)
        # A disabled or unloaded entry is not retrying, whatever failed before
        failure: str | None = (
            None
            if entry.state is ConfigEntryState.NOT_LOADED
            else hass.data.get(SETUP_FAILURES, {}).get(entry.entry_id)
        )
        diagnostics["coverage_status"] = "not_loaded" if failure is None else "setup_failed"
        diagnostics["coverage_reason"] = failure or "not_loaded"
        return diagnostics

    if not coordinator.coverage_config_current:
        # The coordinator may still describe a different person, area or radius.
        diagnostics["coverage_status"] = "no_data"
        diagnostics["coverage_reason"] = "configuration_changed"
        diagnostics["feed_incomplete"] = True
        diagnostics["marker_registry"] = _marker_registry_report(hass, entry, None)
        return diagnostics

    data = coordinator.data
    diagnostics["instance_type"] = coordinator.instance_type
    diagnostics["selected_state"] = (
        coordinator.selected_state if coordinator.instance_type == INSTANCE_TYPE_STATE else None
    )
    diagnostics["last_refresh_succeeded"] = coordinator.last_update_success
    coverage = assess_coverage(coordinator)
    live_available: bool | None = None
    marker_coordinator: ABCEmergencyCoordinator | None = coordinator
    if coverage.counts_basis == "latest_check" and (gap := coordinator.diagnostics_publication_gap):
        # Keep published positives. Do not inspect the uncommitted candidate.
        coverage = Coverage("incomplete", gap, "earlier_check")
        marker_coordinator = None
    if coordinator.instance_type == INSTANCE_TYPE_PERSON:
        live_available, matches = coordinator.person_diagnostics_location()
        if not matches:
            # This is a download-time location observation, not a refresh.
            # Keep the recorded cause of an actual failed refresh intact.
            if (
                coordinator.last_update_success
                and data is not None
                and (data.location_available or live_available)
            ):
                code = "location_unverified" if live_available else "location_unavailable"
                coverage = Coverage(code, code, "earlier_check")
            marker_coordinator = None
    diagnostics["marker_registry"] = _marker_registry_report(hass, entry, marker_coordinator)
    diagnostics["coverage_status"] = coverage.status
    diagnostics["coverage_reason"] = coverage.reason
    # Never False: completeness cannot be proven while #282 is open
    diagnostics["feed_incomplete"] = None if coverage.counts_basis == "latest_check" else True

    basis = coverage.counts_basis
    if data is not None:
        diagnostics["location_available"] = (
            live_available if live_available is not None else data.location_available
        )
        seen = coordinator.seen_snapshot
        if seen is not None and not (data.total_count or data.containing_incidents):
            # This snapshot lists none: keep reporting the earlier warnings
            summary, basis = seen, "earlier_check"
        else:
            summary = DiagnosticCounts.from_data(data)
        diagnostics["total_count"] = summary.total_count
        diagnostics["nearby_count"] = summary.nearby_count
        diagnostics["containing_count"] = summary.containing_count
        diagnostics["inside_polygon"] = summary.inside_polygon
        diagnostics["incidents_by_type"] = dict(summary.incidents_by_type)
        if (
            coordinator.instance_type != INSTANCE_TYPE_STATE
            and basis in ("latest_check", "unconfirmed")
            and data.location_available
        ):
            # All fetched states, wherever the boundary is. Never which or where.
            diagnostics["rejected_polygon_count"] = data.rejected_polygon_count
        # Only the latest successful check has tracked provenance. A retained,
        # merged or earlier snapshot, or one with a gap, is withheld.
        if (
            coverage.counts_basis == "latest_check"
            and basis == "latest_check"
            and coordinator.instance_type == INSTANCE_TYPE_STATE
        ):
            counts = _freshness_counts(data, coordinator.source_age_clock())
            if counts:
                diagnostics["source_freshness"] = counts
                diagnostics["source_freshness_population"] = "listed_records_after_state_filter"
        # A zero or "not inside" proves nothing
        for key in _NEGATIVE_UNPROVEN_KEYS:
            diagnostics[key] = diagnostics[key] or None
    diagnostics["counts_basis"] = basis

    return diagnostics
