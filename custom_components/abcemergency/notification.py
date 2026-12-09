"""Select the single incident a notification describes (issue #130).

Selection happens once per coordinator update so every notification consumer
reads one coherent record instead of re-deriving tiers from separate sensors.
"""

from __future__ import annotations

from .models import EmergencyIncident, NotificationIncident

_OFFICIAL_TIER_RANK: dict[str, int] = {
    "Emergency Warning": 3,
    "Watch and Act": 2,
    "Advice": 1,
}


def _rank_key(
    incident: EmergencyIncident,
) -> tuple[int, int, float, str, str, str, str]:
    """Order by explicit official tier, then containment, distance and id.

    The trailing copied fields only break ties between records that share an id,
    so the published record never depends on input order.
    """
    return (
        -_OFFICIAL_TIER_RANK.get(incident.official_warning_tier or "", 0),
        0 if incident.contains_point else 1,
        incident.distance_km if incident.distance_km is not None else float("inf"),
        incident.id,
        incident.headline,
        incident.event_type,
        incident.hazard_severity,
    )


def select_notification_incident(
    containing: list[EmergencyIncident],
    nearby: list[EmergencyIncident],
) -> NotificationIncident | None:
    """Return the record for the best incident containing the point OR nearby.

    Only an explicitly issued tier is copied; an untiered incident is a hazard
    with ``official_warning_tier`` None, never an inferred warning or all-clear.
    """
    # Rank every candidate: keying by id would let a later same-id record
    # overwrite a higher-tier one, making the winner depend on input order.
    candidates = [*containing, *nearby]
    if not candidates:
        return None
    winner = min(candidates, key=_rank_key)
    tier = winner.official_warning_tier
    return NotificationIncident(
        id=winner.id,
        headline=winner.headline,
        official_warning_tier=tier if tier in _OFFICIAL_TIER_RANK else None,
        contains_point=winner.contains_point is True,
        distance_km=winner.distance_km,
        event_type=winner.event_type,
        hazard_severity=winner.hazard_severity,
        warning_url=winner.warning_url,
    )
