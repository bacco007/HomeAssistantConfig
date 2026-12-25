"""Select the single incident a notification describes (issue #130).

Selection happens once per coordinator update so every notification consumer
reads one coherent record instead of re-deriving tiers from separate sensors.
"""

from __future__ import annotations

from dataclasses import replace
from itertools import chain

from .models import CoordinatorData, EmergencyIncident, NotificationIncident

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
        notice_effective=winner.notice_effective,
        notice_sent=winner.notice_sent,
    )


class AnnouncedWarnings:
    """Number each feed record the first time it is selected (issue #286).

    "New" means new to this selection memory. It does not mean that the agency
    issued or updated the warning recently.

    Identity is the source ID alone: two IDs are never treated as one warning.
    The memory lives with the coordinator, so a restart or reload forgets it,
    and a doubtful case counts as new rather than staying silent.
    """

    def __init__(self) -> None:
        """Start with nothing announced."""
        # Source ID -> (official tier, area has covered the point)
        self._known: dict[str, tuple[str, bool]] = {}
        self._count = 0
        # (source ID, number) while an announced warning stays selected
        self._selected: tuple[str, int] | None = None

    def interrupt(self) -> None:
        """Forget the selection after a refresh that published unavailable.

        A number repeated on recovery would then look new to an automation.
        """
        self._selected = None

    def reserve_published_numbers(self, candidate: AnnouncedWarnings) -> None:
        """Do not reuse a visible number when rejecting its candidate selection."""
        self._count = candidate._count

    def record_delivered_exit(self, incident_id: str) -> None:
        """Allow a new coverage notice without forgetting the announced tier."""
        if known := self._known.get(incident_id):
            self._known[incident_id] = (known[0], False)

    def mark(self, data: CoordinatorData) -> CoordinatorData:
        """Return the snapshot with ``notice_id`` set on its selected record."""
        if not data.feed_incomplete:
            self._forget_ended(data)
        record = data.notification_incident
        if record is None or record.official_warning_tier is None:
            self._selected = None
            return data
        tier = record.official_warning_tier
        known = self._known.get(record.id)
        if known is not None and known[0] != tier:
            # Missing coverage cannot establish that a warning was lowered.
            if data.feed_incomplete and _OFFICIAL_TIER_RANK[tier] < _OFFICIAL_TIER_RANK[known[0]]:
                self._selected = None
                return data
            known = None
        covered_before = known is not None and known[1]
        self._known[record.id] = (tier, record.contains_point or covered_before)
        if known is None or (record.contains_point and not covered_before):
            self._count += 1
            self._selected = (record.id, self._count)
        elif self._selected is not None and self._selected[0] != record.id:
            self._selected = None
        if self._selected is None:
            return data
        return replace(data, notification_incident=replace(record, notice_id=self._selected[1]))

    def _forget_ended(self, data: CoordinatorData) -> None:
        """Drop warnings a complete snapshot no longer shows at the same level."""
        if not self._known:
            return
        remaining: dict[str, tuple[str, bool]] = {}
        for report in chain(data.incidents, data.containing_incidents):
            known = self._known.get(report.id)
            if known is None or report.official_warning_tier != known[0]:
                continue
            # A nearby copy must not undo a same-tier covering match. Only
            # selection, not this cleanup, can start a coverage notice.
            if known[1] and report.contains_point:
                remaining[report.id] = known
            else:
                remaining.setdefault(report.id, (known[0], False))
        self._known = remaining
