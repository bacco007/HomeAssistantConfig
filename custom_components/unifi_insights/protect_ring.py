# Copyright 2026 UniFi Insights contributors
"""Pure helpers for Protect doorbell ring timestamps and active-window expiry (#640)."""

from __future__ import annotations

import math
from datetime import UTC, datetime
from typing import TYPE_CHECKING, Any, Final

if TYPE_CHECKING:
    from collections.abc import Mapping

_MILLISECOND_EPOCH_THRESHOLD: Final = 100_000_000_000.0

# Cap bounded doorbell ring duration and clock-skew compensation (#640).
MAX_BOUNDED_RING_DURATION_SECONDS: Final = 60.0
RING_CLOCK_SKEW_TOLERANCE_SECONDS: Final = 15.0


def normalize_epoch_seconds(value: Any) -> float | None:
    """
    Normalize a Protect/API timestamp to UTC epoch seconds, or None.

    Numbers are interpreted as seconds or milliseconds (split at
    ``_MILLISECOND_EPOCH_THRESHOLD``), datetimes convert directly (naive ones
    are treated as UTC), and strings parse as ISO 8601. Booleans and
    non-finite floats are rejected.
    """
    if value is None or isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        if not math.isfinite(value):
            return None
        return value / 1000.0 if value > _MILLISECOND_EPOCH_THRESHOLD else float(value)
    if isinstance(value, datetime):
        dt = value if value.tzinfo is not None else value.replace(tzinfo=UTC)
        return dt.timestamp()
    if isinstance(value, str):
        try:
            dt = datetime.fromisoformat(value)
        except ValueError:
            return None
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=UTC)
        return dt.timestamp()
    return None


def bounded_ring_active_until(
    prev_camera: Mapping[str, Any],
    start: Any,
    end: Any,
    now_wall: datetime,
) -> float | None:
    """
    Compute the HA-clock expiry epoch for a Protect ring frame with ``end`` set.

    Protect 7.4.119+ can emit the initial ``ring`` frame with ``end`` already
    populated (typically 10 s after ``start``). Anchoring the ring's duration
    (``end - start``) to Home Assistant's arrival clock when console and HA
    clocks differ within ``RING_CLOCK_SKEW_TOLERANCE_SECONDS`` ensures the
    binary sensor activates reliably without sticking on stale replays or
    re-arming when an open-ended ring receives its closing ``end`` frame.
    """
    if end is None:
        return None
    prev_start = prev_camera.get("lastRingStart")
    prev_end = prev_camera.get("lastRingEnd")
    if prev_start == start:
        if prev_end is None:
            return None
        existing = prev_camera.get("lastRingActiveUntil")
        return existing if isinstance(existing, float) else None

    start_s = normalize_epoch_seconds(start)
    end_s = normalize_epoch_seconds(end)
    if start_s is None or end_s is None or end_s <= start_s:
        return None

    duration = min(end_s - start_s, MAX_BOUNDED_RING_DURATION_SECONDS)
    now_s = now_wall.timestamp()
    if end_s > now_s and (end_s - now_s) <= duration:
        return end_s
    if abs(now_s - start_s) <= RING_CLOCK_SKEW_TOLERANCE_SECONDS:
        return now_s + duration
    return None


def preserve_active_bounded_rings(
    cached_cameras: Mapping[str, Mapping[str, Any]],
    fetched_cameras: Mapping[str, dict[str, Any]],
    now_wall: datetime,
) -> Mapping[str, dict[str, Any]]:
    """
    Carry active bounded doorbell ring fields across a camera REST poll (#640).

    The Protect REST camera payload omits WebSocket-derived ``lastRing*``
    fields. Without preservation, a 30 s REST poll completing mid-ring would
    wipe ``lastRingActiveUntil`` and turn ``camera_doorbell_ring`` off early.
    Only rings whose ``lastRingActiveUntil`` is still in the future are
    carried over; expired rings and open-ended latches are left untouched.
    """
    now_s = now_wall.timestamp()
    merged: dict[str, dict[str, Any]] | None = None
    for camera_id, fetched in fetched_cameras.items():
        if fetched.get("lastRingStart") is not None:
            continue
        cached = cached_cameras.get(camera_id)
        if cached is None or cached.get("lastRingStart") is None:
            continue
        active_until = doorbell_ring_active_until(cached)
        if active_until is None or active_until <= now_s:
            continue
        if merged is None:
            merged = dict(fetched_cameras)
        preserved: dict[str, Any] = {
            **fetched,
            "lastRingStart": cached["lastRingStart"],
            "lastRingEnd": cached["lastRingEnd"],
            "lastRingActiveUntil": active_until,
        }
        if "lastRingEventId" in cached:
            preserved["lastRingEventId"] = cached["lastRingEventId"]
        merged[camera_id] = preserved
    return merged if merged is not None else fetched_cameras


def doorbell_ring_active_until(device: Mapping[str, Any]) -> float | None:
    """
    Return the UTC epoch-second deadline for a bounded Protect doorbell ring.

    Returns ``None`` when no ring is present, when the ring is open-ended
    (``lastRingEnd is None``), or when the coordinator explicitly marked a
    closed/stale ring inactive (``lastRingActiveUntil`` set to ``None``).
    """
    if device.get("lastRingStart") is None or device.get("lastRingEnd") is None:
        return None
    if "lastRingActiveUntil" in device:
        raw_until = device["lastRingActiveUntil"]
        if (
            isinstance(raw_until, (int, float))
            and not isinstance(raw_until, bool)
            and math.isfinite(raw_until)
        ):
            return float(raw_until)
        return None
    return normalize_epoch_seconds(device.get("lastRingEnd"))


def is_doorbell_ring_active(
    device: Mapping[str, Any], *, now_ts: float | None = None
) -> bool:
    """Return True while a Protect doorbell ring is active (#640)."""
    if device.get("lastRingStart") is None:
        return False
    if device.get("lastRingEnd") is None:
        return True
    active_until = doorbell_ring_active_until(device)
    if active_until is None:
        return False
    current = datetime.now(tz=UTC).timestamp() if now_ts is None else now_ts
    return active_until > current
