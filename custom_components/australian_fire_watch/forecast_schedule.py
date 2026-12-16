"""Hold routine NSW forecast notices until a current morning snapshot."""

from __future__ import annotations

from datetime import datetime, time
from typing import Any

from .model import DangerLifecycleEvent, danger_day_records

Pending = dict[str, dict[str, Any]]


def _routine(event: DangerLifecycleEvent) -> bool:
    detail = event.danger
    previous = event.previous or {}
    if detail.get("rating") in {"Catastrophic", "Unknown"}:
        return False
    if detail.get("total_fire_ban") is True:
        # A previously published, identical declaration has simply rolled
        # from tomorrow to today. A new ban or a changed rating stays urgent.
        return (
            previous.get("period") == "tomorrow"
            and detail.get("period") == "today"
            and previous.get("district") == detail.get("district")
            and previous.get("total_fire_ban") is True
            and previous.get("rating") == detail.get("rating")
        )
    return (
        detail.get("rating") == "High"
        and detail.get("total_fire_ban") is False
        and previous.get("rating") in {None, "Unknown"}
        and previous.get("total_fire_ban") is not True
    )


def schedule_forecasts(
    pending: Pending,
    events: tuple[DangerLifecycleEvent, ...],
    danger: dict[str, Any],
    local_now: datetime,
    release: time,
    *,
    delivery_problem: bool = False,
) -> tuple[Pending, list[DangerLifecycleEvent]]:
    """Recheck raw declarations, never retained fields, before dispatch.

    Run on successful district polls only. Persist this result with the
    lifecycle records so restarting HA does not lose a scheduled notice.
    """
    raw = danger_day_records(danger)
    today = local_now.date().isoformat()
    waiting = {
        key: item
        for key, item in pending.items()
        if key in raw
        and item.get("district") == danger.get("district")
        and item.get("scheduled_day") == today
    }
    ready: list[DangerLifecycleEvent] = []
    for event in events:
        key = event.danger_id
        prior = waiting.pop(key, None)
        if prior and event.lifecycle == "resolved" and not prior.get("ban"):
            # An unpublished High forecast was withdrawn before the reminder.
            continue
        can_repeat = not event.danger.get("total_fire_ban") or (
            (event.previous or {}).get("ban_announced") and not delivery_problem
        )
        if local_now.time() < release and can_repeat and _routine(event):
            waiting[key] = {
                "district": event.danger["district"],
                "rating": event.danger["rating"],
                "ban": event.danger["total_fire_ban"],
                "scheduled_day": today,
                "lifecycle": event.lifecycle,
                "previous": dict(event.previous or {}),
            }
        else:
            ready.append(event)

    for key, item in list(waiting.items()):
        current = raw[key]
        if current["rating"] == "Unknown" or current["total_fire_ban"] is None:
            continue
        if (current["rating"], current["total_fire_ban"]) != (
            item["rating"],
            item["ban"],
        ):
            del waiting[key]
        elif local_now.time() >= release:
            ready.append(
                DangerLifecycleEvent(
                    key,
                    item["lifecycle"],
                    current,
                    item["previous"] or None,
                    qualifies_for_alert=True,
                    morning_reminder=True,
                )
            )
            del waiting[key]
    return waiting, ready
