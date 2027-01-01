"""Suggest health sensors from the entities that already exist.

Matching is by entity id suffix and only suggests a sensor when exactly one
entity matches the best pattern, so a household with several phones is never
guessed wrong. Patterns cover the Home Assistant Companion app (Apple Health on
iOS, Health Connect on Android) and the core Google Health integration.
"""

from __future__ import annotations

import re
from collections.abc import Iterable

from .const import (
    CONF_ACTIVE_ENERGY,
    CONF_AWAKE,
    CONF_BODY_FAT,
    CONF_CORE,
    CONF_DEEP,
    CONF_DIASTOLIC,
    CONF_DISTANCE,
    CONF_EXERCISE,
    CONF_FLIGHTS,
    CONF_HEART_RATE,
    CONF_HRV,
    CONF_LEAN,
    CONF_REM,
    CONF_RESPIRATORY,
    CONF_RHR,
    CONF_SCALE,
    CONF_SLEEP,
    CONF_SPO2,
    CONF_STEPS,
    CONF_SYSTOLIC,
    CONF_VO2,
    CONF_WALKING_HR,
    CONF_WEIGHT,
)

# Patterns per key in priority order: the first pattern with exactly one match wins.
PATTERNS: dict[str, tuple[str, ...]] = {
    CONF_SLEEP: (r"health_connect_sleep_duration$", r"sleep_duration$", r"time_asleep$"),
    CONF_DEEP: (r"health_connect_sleep_deep_duration$", r"deep_sleep$"),
    CONF_REM: (r"health_connect_sleep_rem_duration$", r"rem_sleep$"),
    CONF_RHR: (r"resting_heart_rate$",),
    CONF_HRV: (r"heart_rate_variability$", r"_hrv$"),
    CONF_SPO2: (r"blood_oxygen$", r"oxygen_saturation$", r"spo2$"),
    CONF_WEIGHT: (r"health_connect_weight$", r"_weight$"),
    CONF_BODY_FAT: (r"body_fat_percentage$", r"body_fat$"),
    CONF_LEAN: (r"lean_body_mass$",),
    CONF_EXERCISE: (r"exercise_time$", r"exercise_minutes$", r"active_zone_minutes$"),
    CONF_STEPS: (r"health_steps$", r"daily_steps$", r"_steps$"),
    CONF_DISTANCE: (r"walking_running_distance$", r"daily_distance$", r"_distance$"),
    CONF_FLIGHTS: (r"flights_climbed$", r"daily_floors$", r"_floors$"),
    CONF_SYSTOLIC: (r"blood_pressure_systolic$", r"systolic_blood_pressure$"),
    CONF_DIASTOLIC: (r"blood_pressure_diastolic$", r"diastolic_blood_pressure$"),
    CONF_AWAKE: (r"sleep_awake_duration$", r"time_awake$", r"_awake$"),
    CONF_CORE: (r"core_sleep$", r"sleep_light_duration$", r"light_sleep$"),
    CONF_RESPIRATORY: (r"respiratory_rate$",),
    CONF_HEART_RATE: (r"health_connect_heart_rate$", r"(?<!resting)_heart_rate$"),
    CONF_WALKING_HR: (r"walking_heart_rate_average$",),
    CONF_VO2: (r"vo2_max$",),
    CONF_SCALE: (),  # which scale is "the other one" cannot be guessed
    CONF_ACTIVE_ENERGY: (r"active_calories_burned$", r"active_calories$", r"active_energy$"),
}


def suggest_sensors(entity_ids: Iterable[str]) -> dict[str, str]:
    """Return ``{key: entity_id}`` for every key with one clear match."""
    candidates = [e for e in entity_ids if e.startswith("sensor.")]
    result: dict[str, str] = {}
    for key, patterns in PATTERNS.items():
        for pattern in patterns:
            matches = [e for e in candidates if re.search(pattern, e.split(".", 1)[1])]
            if len(matches) == 1:
                result[key] = matches[0]
                break
            if len(matches) > 1:
                break  # ambiguous at this priority: do not guess a lower one
    return result
