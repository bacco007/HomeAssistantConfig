"""Dashboard warning state that separates inside, nearby, none and unknown (issue #148).

The state is derived only from coordinator data. It never reports a clear
result when the monitored location or feed is unavailable.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from .const import INSTANCE_TYPE_PERSON, INSTANCE_TYPE_ZONE
from .models import CoordinatorData

if TYPE_CHECKING:
    from .models import EmergencyIncident

DASHBOARD_STATE_INSIDE = "inside"
DASHBOARD_STATE_NEARBY = "nearby"
DASHBOARD_STATE_NONE = "none"
DASHBOARD_STATE_UNKNOWN = "unknown"

_TIER_ORDER: tuple[str, ...] = ("Emergency Warning", "Watch and Act", "Advice")


def _highest_tier(incidents: list[EmergencyIncident]) -> str | None:
    """Return the highest explicit official tier among incidents, or None."""
    tiers = {i.official_warning_tier for i in incidents if i.official_warning_tier}
    for tier in _TIER_ORDER:
        if tier in tiers:
            return tier
    return None


def dashboard_state_value(data: CoordinatorData) -> str:
    """Return inside, nearby, none or unknown for the monitored point.

    Zone and person instances have a monitored point and are evaluated the
    same way. Unknown covers state mode (no monitored point), unavailable
    location, and a missing nearby count. Inside takes precedence over
    nearby.
    """
    if data.instance_type not in (INSTANCE_TYPE_ZONE, INSTANCE_TYPE_PERSON):
        return DASHBOARD_STATE_UNKNOWN
    if not data.location_available or data.nearby_count is None:
        return DASHBOARD_STATE_UNKNOWN
    if data.containing_incidents:
        return DASHBOARD_STATE_INSIDE
    if not data.feed_complete:
        return DASHBOARD_STATE_UNKNOWN
    if data.nearby_count > 0:
        return DASHBOARD_STATE_NEARBY
    return DASHBOARD_STATE_NONE


def dashboard_state_attributes(data: CoordinatorData) -> dict[str, str | int | bool | None]:
    """Return attributes that name the highest applicable tier for each side."""
    inside_tier = _highest_tier(data.containing_incidents)
    nearby_tier = _highest_tier(data.incidents)
    nearby_count: int | None = None
    if data.location_available and data.nearby_count is not None:
        nearby_count = data.nearby_count
    return {
        "location_available": data.location_available,
        "feed_complete": data.feed_complete,
        "inside_count": len(data.containing_incidents),
        "inside_official_warning_tier": inside_tier,
        "nearby_count": nearby_count,
        "nearby_official_warning_tier": nearby_tier,
    }


def dashboard_state_unknown_attributes() -> dict[str, str | int | bool | None]:
    """Return the attribute set for a feed-poll failure (issue #148, review finding 1).

    A failed poll leaves the coordinator holding stale data (the last known
    successful snapshot), which still has its old ``location_available`` and
    counts. Reporting those stale values as current would contradict the
    ``unknown`` state. This fixed "nothing is known right now" attribute set
    is used instead whenever ``coordinator.last_update_success`` is False.
    """
    return {
        "location_available": False,
        "feed_complete": False,
        "inside_count": 0,
        "inside_official_warning_tier": None,
        "nearby_count": None,
        "nearby_official_warning_tier": None,
    }
