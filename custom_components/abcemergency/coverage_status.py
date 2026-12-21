"""Fixed codes that say how far the current data can be trusted (issue #253).

Only codes leave this module: never an error text, a location or an incident.

No result is ever "complete": conflicting duplicates and undated records can
hide warnings without a detectable gap (issue #282).
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Literal, NamedTuple

from homeassistant.helpers.update_coordinator import UpdateFailed

from .const import INSTANCE_TYPE_PERSON
from .exceptions import (
    ABCEmergencyAPIError,
    ABCEmergencyConnectionError,
    ABCEmergencyRateLimitError,
    PersonEntityNotFoundError,
)
from .helpers import get_states_for_radius

if TYPE_CHECKING:
    from .coordinator import ABCEmergencyCoordinator

CountsBasis = Literal["latest_check", "unconfirmed", "earlier_check"]


class Coverage(NamedTuple):
    """Coverage of the snapshot a coordinator holds.

    Attributes:
        status: Fixed status code.
        reason: Fixed reason code.
        counts_basis: What any reported count stands for, or None without data.
            ``latest_check``: the latest check; completeness is not verified.
            ``unconfirmed``: warnings that were seen or retained. There can be
            more, and a retained one is not confirmed as still active.
            ``earlier_check``: from before the failed check.
    """

    status: str
    reason: str
    counts_basis: CountsBasis | None


def failure_reason(coordinator: ABCEmergencyCoordinator) -> str:
    """Return the fixed code for the coordinator's latest failed refresh."""
    error = coordinator.last_exception
    if isinstance(error, PersonEntityNotFoundError):
        return "location_source_missing"
    if not isinstance(error, UpdateFailed):
        return "processing_error"
    cause = error.__cause__
    if isinstance(cause, ABCEmergencyRateLimitError):
        return "rate_limited"
    if isinstance(cause, ABCEmergencyConnectionError | TimeoutError):
        return "connection_failed"
    if isinstance(cause, ABCEmergencyAPIError):
        return "api_error"
    return "update_failed"


def assess_coverage(coordinator: ABCEmergencyCoordinator) -> Coverage:
    """Classify a loaded coordinator. The first matching problem wins."""
    data = coordinator.data
    basis: CountsBasis | None = None if data is None else "earlier_check"
    if not coordinator.last_update_success:
        return Coverage("failed", failure_reason(coordinator), basis)
    if data is None:
        return Coverage("no_data", "no_data", None)
    if not data.location_available:
        return Coverage("location_unavailable", "location_unavailable", "unconfirmed")
    if (
        coordinator.instance_type == INSTANCE_TYPE_PERSON
        and data.current_latitude is not None
        and data.current_longitude is not None
        and not get_states_for_radius(
            data.current_latitude, data.current_longitude, coordinator.largest_radius_km
        )
    ):
        return Coverage("outside_coverage", "outside_supported_area", "unconfirmed")
    if data.feed_incomplete:
        reason = "data_incomplete"
        if data.polygon_rejected:
            reason = "polygon_rejected"
        elif data.source_conflict:
            reason = "source_conflict"
        return Coverage("incomplete", reason, "unconfirmed")
    return Coverage("completeness_unverified", "completeness_unverified", "latest_check")
