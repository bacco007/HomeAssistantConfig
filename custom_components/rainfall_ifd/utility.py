"""Recover short positive increments from a recorded cumulative rainfall meter."""

from datetime import datetime
from math import isfinite

from .const import SCALE
from .rainfall import minute


def meter_increments(states):
    """Yield unambiguous local pairs and leave gaps and resets unallocated."""
    previous = None
    for state in states:
        try:
            unit = state.attributes["unit_of_measurement"]
            depth = float(state.state) * {"mm": 1, "in": 25.4}[unit]
            reset = datetime.fromisoformat(state.attributes["last_reset"])
            stamp = state.last_updated
            if reset.tzinfo is None or reset > stamp or not isfinite(depth) or not 0 <= depth < 1_000_000:
                raise ValueError("Invalid cumulative reading")
        except (KeyError, TypeError, ValueError):
            previous = None
            continue
        value = round(depth * SCALE)
        bucket = minute(stamp)
        if previous is not None:
            old_stamp, old_value, old_reset, old_unit = previous
            if (reset == old_reset and unit == old_unit and value > old_value
                    and bucket == minute(old_stamp) + 1
                    and 45 <= (stamp - old_stamp).total_seconds() <= 75):
                yield bucket, value - old_value
        previous = stamp, value, reset, unit
