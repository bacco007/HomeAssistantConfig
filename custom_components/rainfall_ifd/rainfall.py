"""Observation, rolling-window and reporting-period arithmetic."""

from collections import deque
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from math import isfinite

from .const import DURATIONS, PERIODS, SCALE


def minute(stamp):
    return int(stamp.timestamp() // 60)


def timestamp(bucket):
    return datetime.fromtimestamp(bucket * 60, UTC) if bucket is not None else None


def iso(bucket):
    stamp = timestamp(bucket)
    return stamp.isoformat() if stamp else None


def observation(state, *, history=False):
    """Extract one real observation from a WeatherFlow state write or history row."""
    try:
        multiplier = {"mm": 1, "in": 25.4}[state.attributes["unit_of_measurement"]]
        depth = float(state.state) * multiplier
        if not isfinite(depth) or not 0 <= depth < 1_000_000:
            return None
    except (AttributeError, KeyError, TypeError, ValueError):
        return None

    receipt = state.last_updated if history else state.last_reported
    marker = state.attributes.get("last_reset")
    if marker is not None:
        try:
            stamp = marker if isinstance(marker, datetime) else datetime.fromisoformat(marker)
            if stamp.tzinfo is None or not -30 <= (receipt - stamp).total_seconds() <= 120:
                return None
        except (TypeError, ValueError):
            return None
    else:
        if history and state.last_changed != state.last_updated:
            return None
        stamp = receipt
    return minute(stamp), round(depth * SCALE)


@dataclass(frozen=True)
class Window:
    amount: int
    observed: int
    end: int
    estimated: int = 0


@dataclass
class Rolling:
    samples: deque = field(default_factory=deque)
    total: int = 0
    estimated: int = 0

    def append(self, bucket, amount, estimated=False):
        self.samples.append((bucket, amount, estimated))
        self.total += amount
        self.estimated += estimated

    def window(self, end, duration):
        while self.samples and self.samples[0][0] <= end - duration:
            _, amount, estimated = self.samples.popleft()
            self.total -= amount
            self.estimated -= estimated
        return Window(self.total, len(self.samples), end, self.estimated)


@dataclass
class Period:
    start: int | None
    history_start: int | None = None
    observed: int = 0
    end: int | None = None
    peaks: dict = field(default_factory=dict)

    def record(self, end, windows, estimated):
        if self.history_start is None:
            self.history_start = end
        self.observed += not estimated
        for duration, window in windows.items():
            old = self.peaks.get(duration)
            if old is None or (window.amount, window.observed - window.estimated) > (old.amount, old.observed - old.estimated):
                self.peaks[duration] = window


class Rainfall:
    """Replay explicit observations. Gaps count against coverage and break dry streaks."""

    def __init__(self, zone, dry_minutes, resets):
        self.zone = zone
        self.dry_minutes = dry_minutes
        self.resets = resets
        self.last = None
        self.dry = 0
        self.event_confirmed = False
        self.event_ended = None
        self.calendar_through = None
        self.windows = {duration: Rolling() for duration in DURATIONS}
        self.periods = {period: Period(None) for period in PERIODS[1:]}
        self.event_started = None
        self.event_windows = {}

    def boundaries(self, end):
        local = timestamp(end).astimezone(self.zone)
        midnight = local.replace(hour=0, minute=0, second=0, microsecond=0)
        week = midnight - timedelta(days=midnight.weekday())
        year = midnight.replace(month=1, day=1)
        return minute(midnight + timedelta(days=1)), {
            key: max(minute(boundary), self.resets.get(key, -1))
            for key, boundary in (("weekly", week), ("yearly", year))
        }

    def calendar(self, end):
        if self.calendar_through is not None and end < self.calendar_through:
            return
        self.calendar_through, boundaries = self.boundaries(end)
        for key, start in boundaries.items():
            if self.periods[key].start != start:
                self.periods[key] = Period(start)

    def add(self, bucket, amount, *, estimated=False):
        if self.last is not None and bucket <= self.last:
            raise ValueError("Observations must be replayed in increasing minute order")
        if self.last != bucket - 1:
            self.dry = 0
        event = self.periods["event"]
        if amount:
            if self.event_started is None or self.event_ended is not None:
                self.event_started = bucket
                self.event_windows = {duration: Rolling() for duration in DURATIONS}
                event = self.periods["event"] = Period(max(bucket, self.resets.get("event", -1)))
                self.event_confirmed = self.dry >= self.dry_minutes
                self.event_ended = None
            self.dry = 0
        else:
            self.dry += 1

        self.calendar(bucket)
        windows = {}
        for duration, rolling in self.windows.items():
            rolling.append(bucket, amount, estimated)
            windows[duration] = rolling.window(bucket, duration)
        if self.event_started is not None and self.event_ended is None:
            event_windows = {}
            for duration, rolling in self.event_windows.items():
                if amount:
                    rolling.append(bucket, amount)
                depth = rolling.window(bucket, duration).amount
                event_windows[duration] = Window(depth, windows[duration].observed, bucket, windows[duration].estimated)
            if bucket >= event.start:
                event.record(bucket, event_windows, estimated)
        for key, period in self.periods.items():
            if key == "event":
                continue
            if period.start is None:
                period.start = max(bucket, self.resets.get(key, -1))
            if bucket >= period.start:
                period.record(bucket, windows, estimated)
        if event.start is not None and self.event_ended is None and self.dry >= self.dry_minutes:
            self.event_ended = bucket
            event.end = bucket
        self.last = bucket

    def snapshot(self, now):
        """Publish the latest eligible rolling endpoint and maximum metadata."""
        _, boundaries = self.boundaries(now)
        periods = self.periods.copy()
        for key, start in boundaries.items():
            if periods[key].start != start:
                periods[key] = Period(start)
        end = max(now - 1, self.last if self.last is not None else now - 1)
        result = {}
        for duration, rolling in self.windows.items():
            # Keep the full live deque intact: a delayed same-minute report can follow a tick.
            observed = len(rolling.samples)
            amount = rolling.total
            estimated = rolling.estimated
            for bucket, depth, inferred in rolling.samples:
                if bucket > end - duration:
                    break
                observed -= 1
                amount -= depth
                estimated -= inferred
            start = end - duration + 1
            first = rolling.samples[-observed][0] if observed else None
            result["current", duration] = (
                Window(amount, observed, end, estimated) if observed else None,
                start, first, (observed - estimated) / duration, None,
            )
            for key, period in periods.items():
                through = period.end if period.end is not None else end
                if period.start is None or through < period.start:
                    coverage = 0.0
                else:
                    coverage = min(1.0, period.observed / (through - period.start + 1))
                result[key, duration] = (
                    period.peaks.get(duration), period.start, period.history_start, coverage,
                    self.event_confirmed if key == "event" else None,
                )
        return result
