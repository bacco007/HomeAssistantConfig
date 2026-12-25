"""Per-charge demand accumulator. Pure state: no hass, timers or billing-day logic."""

import logging
import math
from datetime import datetime

from .demand_windows import ChargeKey

_LOGGER = logging.getLogger(__name__)

KNOWN_METHODS = frozenset(
    {"30min_avg", "30min_max", "rolling_12month_max", "monthly_peak", "daily_window_avg"}
)


def saved_time(value: object) -> datetime | None:
    """A saved ISO time with a UTC offset; anything else counts as not saved."""
    if not isinstance(value, str):
        return None
    try:
        parsed = datetime.fromisoformat(value)
    except ValueError:
        return None
    return parsed if parsed.utcoffset() is not None else None


def _saved_number(value: object) -> float | None:
    """A saved finite number of at least 0; anything else counts as not saved."""
    if isinstance(value, bool) or not isinstance(value, int | float):
        return None
    return float(value) if math.isfinite(value) and value >= 0 else None


class ChargeTracker:
    """Accumulates peak demand for one demand charge."""

    def __init__(self, key: ChargeKey, charge: dict) -> None:
        """Initialize."""
        self.key = key
        self.charge = charge

        self.month_peak_kw: float = 0.0
        self.month_peak_recorded_at: datetime | None = None
        self.previous_month_peak_kw: float = 0.0
        self.current_block_samples: list[float] = []
        self.current_block_start: datetime | None = None
        self.last_reset: datetime | None = None
        self.monthly_peaks_12: list[tuple[float, datetime | None]] = []
        # daily_window_avg: the open day's midnight, and its in-window readings' sum and count.
        self.day_start: datetime | None = None
        self.day_sum: float = 0.0
        self.day_count: int = 0
        self._warned_methods: set[str] = set()
        self._warn_unknown_method()

    def update_charge(self, charge: dict) -> None:
        """Replace the charge definition (rate, method, period)."""
        self.charge = charge
        self._warn_unknown_method()

    def _warn_unknown_method(self) -> None:
        """Warn once per unknown method; it is measured as 30min_avg."""
        method = self.charge.get("measurement_method")
        if method is None or repr(method) in self._warned_methods:
            return
        if isinstance(method, str) and method in KNOWN_METHODS:
            return
        self._warned_methods.add(repr(method))
        _LOGGER.warning(
            "Demand charge %s has unknown measurement method %r; measuring it as 30min_avg",
            self.key,
            method,
        )

    @staticmethod
    def _get_block_start(now: datetime) -> datetime:
        """Get the start of the clock-aligned 30-min block."""
        minute = 0 if now.minute < 30 else 30
        return now.replace(minute=minute, second=0, microsecond=0)

    @property
    def _method(self) -> str:
        return self.charge.get("measurement_method", "30min_avg")

    def _process_block(self) -> None:
        """Process a completed 30-min block and update peak if needed."""
        if not self.current_block_samples:
            return

        if self._method in ("30min_max", "monthly_peak", "rolling_12month_max"):
            block_value = max(self.current_block_samples)
        else:
            block_value = sum(self.current_block_samples) / len(self.current_block_samples)

        self._record_peak(block_value, self.current_block_start)

    def _record_peak(self, value: float, recorded_at: datetime | None) -> None:
        if value > self.month_peak_kw:
            self.month_peak_kw = round(value, 3)
            self.month_peak_recorded_at = recorded_at
            _LOGGER.debug("New month peak demand: %.3f kW", self.month_peak_kw)

    def _close_day(self) -> None:
        """Record the open day's average as a candidate peak, then clear the day."""
        if self.day_count:
            self._record_peak(self.day_sum / self.day_count, self.day_start)
        self.day_start = None
        self.day_sum = 0.0
        self.day_count = 0

    def interrupt(self) -> None:
        """A gap in readings: process and clear a 30-min block; a daily_window_avg day stays open."""
        self._process_block()
        self.current_block_samples = []
        self.current_block_start = None

    def flush(self) -> None:
        """Process and clear any in-progress block, and close an open daily_window_avg day."""
        self.interrupt()
        self._close_day()

    @property
    def pending_samples(self) -> int:
        """Readings not yet in the month peak: the open block's, or the open day's."""
        return len(self.current_block_samples) + self.day_count

    def _sample_daily(self, now: datetime, power_kw: float, in_window: bool) -> None:
        """daily_window_avg: the day (midnight to midnight) holds every in-window reading.

        The day's average becomes a candidate peak at the first reading of a later day.
        """
        day = now.replace(hour=0, minute=0, second=0, microsecond=0)
        if self.day_start is not None and self.day_start != day:
            self._close_day()
        if in_window:
            if self.day_start is None:
                self.day_start = day
            self.day_sum += power_kw
            self.day_count += 1

    def sample(self, now: datetime, power_kw: float, in_window: bool) -> None:
        """Record one reading. An out-of-window reading flushes a pending block and is dropped."""
        if self._method == "daily_window_avg":
            self._sample_daily(now, power_kw, in_window)
            return
        if not in_window:
            if self.current_block_samples:
                self.flush()
            return

        block_start = self._get_block_start(now)
        if self.current_block_start != block_start:
            self._process_block()
            self.current_block_samples = []
            self.current_block_start = block_start

        if self._method == "monthly_peak":
            if power_kw > self.month_peak_kw:
                self.month_peak_kw = round(power_kw, 3)
                self.month_peak_recorded_at = now
        else:
            self.current_block_samples.append(power_kw)

    def reset_billing_month(self, now: datetime) -> None:
        """Roll the month peak into history and start a new billing month."""
        self.previous_month_peak_kw = self.month_peak_kw
        self.monthly_peaks_12.append((self.month_peak_kw, self.month_peak_recorded_at))
        if len(self.monthly_peaks_12) > 12:
            self.monthly_peaks_12 = self.monthly_peaks_12[-12:]
        self.month_peak_kw = 0.0
        self.month_peak_recorded_at = None
        self.last_reset = now
        _LOGGER.info(
            "Demand charge %s billing reset. Previous peak: %.3f kW",
            self.key,
            self.previous_month_peak_kw,
        )

    def _chargeable_peak(self) -> tuple[float, datetime | None]:
        """Return (value, recorded_at) for whichever peak is chargeable."""
        if self.charge.get("peak_period") == "rolling_12_months":
            candidates = [*self.monthly_peaks_12, (self.month_peak_kw, self.month_peak_recorded_at)]
            return max(candidates, key=lambda peak: peak[0])
        return self.month_peak_kw, self.month_peak_recorded_at

    @property
    def chargeable_demand(self) -> float:
        """Return the demand value used for charging."""
        return self._chargeable_peak()[0]

    @property
    def chargeable_demand_recorded_at(self) -> datetime | None:
        """Return when the chargeable peak was recorded."""
        return self._chargeable_peak()[1]

    def restore_state(self, data: dict) -> None:
        """Restore state from a saved blob. The rate in the blob is not applied.

        A value that cannot be read counts as not saved.
        """
        if not isinstance(data, dict):
            return
        self.month_peak_kw = _saved_number(data.get("month_peak_kw")) or 0.0
        self.previous_month_peak_kw = _saved_number(data.get("previous_month_peak_kw")) or 0.0
        self.month_peak_recorded_at = saved_time(data.get("month_peak_recorded_at"))

        # monthly_peaks_12 entries are [value, iso-timestamp]; older blobs hold plain floats.
        peaks = []
        entries = data.get("monthly_peaks_12")
        for entry in entries if isinstance(entries, list) else []:
            value, ts = entry, None
            if isinstance(entry, list):
                value = entry[0] if entry else None
                ts = entry[1] if len(entry) > 1 else None
            kw = _saved_number(value)
            if kw is not None:
                peaks.append((kw, saved_time(ts)))
        self.monthly_peaks_12 = peaks

        last_reset = saved_time(data.get("last_reset"))
        if last_reset is not None:
            self.last_reset = last_reset

        day_start = saved_time(data.get("day_start"))
        day_sum = _saved_number(data.get("day_sum", 0.0))
        day_count = data.get("day_count", 0)
        count_ok = isinstance(day_count, int) and not isinstance(day_count, bool) and day_count >= 0
        if day_start is not None and day_sum is not None and count_ok:
            self.day_start = day_start
            self.day_sum = day_sum
            self.day_count = day_count

    def save_state(self) -> dict:
        """Return state for HA storage."""
        return {
            "month_peak_kw": self.month_peak_kw,
            "month_peak_recorded_at": (
                self.month_peak_recorded_at.isoformat() if self.month_peak_recorded_at else None
            ),
            "previous_month_peak_kw": self.previous_month_peak_kw,
            "monthly_peaks_12": [
                [value, ts.isoformat() if ts else None] for value, ts in self.monthly_peaks_12
            ],
            "last_reset": self.last_reset.isoformat() if self.last_reset else None,
            "rate": self.charge.get("rate"),
            "day_start": self.day_start.isoformat() if self.day_start else None,
            "day_sum": self.day_sum,
            "day_count": self.day_count,
        }
