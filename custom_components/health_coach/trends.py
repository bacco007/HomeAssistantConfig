"""Which history graphs the Health Coach page draws, from the mapped sensors."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from .const import (
    CONF_BODY_FAT,
    CONF_DIASTOLIC,
    CONF_EXERCISE,
    CONF_HRV,
    CONF_RESPIRATORY,
    CONF_RHR,
    CONF_SLEEP,
    CONF_SPO2,
    CONF_STEPS,
    CONF_SYSTOLIC,
    CONF_VO2,
    CONF_WEIGHT,
)
from .units import STATISTICS_UNITS

# key, title, unit shown, statistic to plot, days, chart
# "mean" is the day's average, "max" the day's highest value (one night of
# sleep), "change" the day's total of a running counter.
_GRAPHS = (
    (CONF_SLEEP, "Sleep", "h", "max", 30, "bar"),
    (CONF_RHR, "Resting heart rate", "bpm", "mean", 30, "line"),
    (CONF_HRV, "HRV", "ms", "mean", 30, "line"),
    (CONF_SPO2, "Blood oxygen", "%", "mean", 30, "line"),
    (CONF_RESPIRATORY, "Breathing rate", "/min", "mean", 30, "line"),
    (CONF_SYSTOLIC, "Blood pressure, systolic", "mmHg", "mean", 90, "line"),
    (CONF_DIASTOLIC, "Blood pressure, diastolic", "mmHg", "mean", 90, "line"),
    (CONF_WEIGHT, "Weight", "kg", "mean", 90, "line"),
    (CONF_BODY_FAT, "Body fat", "%", "mean", 90, "line"),
    (CONF_STEPS, "Steps", "", "change", 30, "bar"),
    (CONF_EXERCISE, "Exercise", "min", "change", 30, "bar"),
    (CONF_VO2, "VO2 max", "", "mean", 90, "line"),
)


def build_trends(sensor_map: Mapping[str, str]) -> list[dict[str, Any]]:
    """Return one graph description per mapped sensor that has history to show."""
    return [
        {
            "entity_id": sensor_map[key],
            "title": title,
            "unit": unit,
            "stat": stat,
            "days": days,
            "chart": chart,
            "units": STATISTICS_UNITS.get(key, {}),
            # Sleep is read in minutes and drawn in hours.
            "divide": 60 if key == CONF_SLEEP else 1,
        }
        for key, title, unit, stat, days, chart in _GRAPHS
        if key in sensor_map
    ]
