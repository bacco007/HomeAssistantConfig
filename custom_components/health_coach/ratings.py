"""Green, amber or red for each mapped measurement. Pure logic.

The green limits are the same ones the reports use. The amber to red limits are
general guidance, not medical limits. Body fat is not rated: healthy ranges
depend on sex and age, which Health Coach does not ask for.
"""

from __future__ import annotations

from typing import Any

from .assessment import (
    BMI_HEALTHY_MAX,
    BMI_HEALTHY_MIN,
    DEEP_SLEEP_LOW_PCT,
    DEEP_SLEEP_VERY_LOW_PCT,
    HRV_LOW_RATIO,
    REM_LOW_PCT,
    RESTING_HR_ELEVATED_BPM,
    SLEEP_LONG_MIN,
    SLEEP_SHORT_MIN,
    SPO2_LOW_PCT,
    STEPS_LOW,
    STEPS_MODERATE,
    TRAINING_LIGHT_MIN,
    TRAINING_SOLID_MIN,
    Baselines,
    Metrics,
    blood_pressure_label,
    bmi,
    format_hours_minutes,
)

GOOD = "good"
WATCH = "watch"
CHECK = "check"
NONE = "none"  # shown, but there is no good or bad value


def _band(value: float, good: float, watch: float) -> str:
    """Rate a value where higher is better."""
    if value >= good:
        return GOOD
    return WATCH if value >= watch else CHECK


def build_ratings(m: Metrics, b: Baselines, height_cm: float | None) -> list[dict[str, Any]]:
    """Return one entry per measurement that has a value, in display order."""
    items: list[dict[str, Any]] = []

    def add(group: str, key: str, name: str, value: str, rating: str, note: str = "") -> None:
        items.append(
            {
                "group": group,
                "key": key,
                "name": name,
                "value": value,
                "rating": rating,
                "note": note,
            }
        )

    if m.sleep_min is not None:
        if SLEEP_SHORT_MIN <= m.sleep_min <= SLEEP_LONG_MIN:
            rating = GOOD
        else:
            rating = WATCH if m.sleep_min >= SLEEP_SHORT_MIN - 60 else CHECK
        add("Sleep", "sleep_duration", "Sleep", format_hours_minutes(m.sleep_min), rating)
        for key, name, minutes, good, watch in (
            ("deep_sleep", "Deep sleep", m.deep_min, DEEP_SLEEP_LOW_PCT, DEEP_SLEEP_VERY_LOW_PCT),
            ("rem_sleep", "REM sleep", m.rem_min, REM_LOW_PCT, 10.0),
        ):
            if minutes is not None and m.sleep_min > 0:
                pct = minutes / m.sleep_min * 100
                add(
                    "Sleep",
                    key,
                    name,
                    f"{round(minutes)} min",
                    _band(pct, good, watch),
                    f"{round(pct)}% of sleep",
                )

    if m.core_min is not None:
        add("Sleep", "core_sleep", "Core sleep", f"{round(m.core_min)} min", NONE)
    if m.awake_min is not None:
        rating = GOOD if m.awake_min <= 30 else WATCH if m.awake_min <= 60 else CHECK
        add("Sleep", "awake", "Awake", f"{round(m.awake_min)} min", rating)

    if m.resting_hr is not None:
        rating, note = NONE, "no average yet"
        if b.resting_hr is not None:
            delta = m.resting_hr - b.resting_hr
            if delta < RESTING_HR_ELEVATED_BPM:
                rating = GOOD
            else:
                rating = WATCH if delta < 2 * RESTING_HR_ELEVATED_BPM else CHECK
            note = f"7-day average {round(b.resting_hr)}"
        value = f"{round(m.resting_hr)} bpm"
        add("Heart", "resting_heart_rate", "Resting heart rate", value, rating, note)
    if m.hrv is not None:
        rating, note = NONE, "no average yet"
        if b.hrv:
            rating = _band(m.hrv / b.hrv, HRV_LOW_RATIO, 0.65)
            note = f"7-day average {round(b.hrv)}"
        add("Heart", "heart_rate_variability", "HRV", f"{round(m.hrv)} ms", rating, note)
    if m.spo2 is not None:
        rating = _band(m.spo2, SPO2_LOW_PCT, 92.0)
        add("Heart", "blood_oxygen", "Blood oxygen", f"{m.spo2:.1f}%", rating)
    if m.systolic is not None and m.diastolic is not None:
        label, flag = blood_pressure_label(m.systolic, m.diastolic)
        rating = {None: GOOD, "bp_elevated": WATCH, "bp_low": WATCH}.get(flag, CHECK)
        value = f"{round(m.systolic)}/{round(m.diastolic)}"
        add("Heart", "blood_pressure", "Blood pressure", value, rating, label)

    if m.respiratory is not None:
        if 12 <= m.respiratory <= 20:
            rating = GOOD
        else:
            rating = WATCH if 10 <= m.respiratory <= 24 else CHECK
        value = f"{round(m.respiratory)} /min"
        add("Heart", "respiratory_rate", "Breathing rate", value, rating)
    if m.heart_rate is not None:
        add("Heart", "heart_rate", "Heart rate", f"{round(m.heart_rate)} bpm", NONE)
    if m.walking_hr is not None:
        value = f"{round(m.walking_hr)} bpm"
        add("Heart", "walking_heart_rate", "Walking heart rate", value, NONE)

    if m.weight_kg is not None:
        index = bmi(m.weight_kg, height_cm)
        rating, note = NONE, ""
        if index is not None:
            if BMI_HEALTHY_MIN <= index < BMI_HEALTHY_MAX:
                rating = GOOD
            else:
                rating = WATCH if 17 <= index < 30 else CHECK
            note = f"BMI {index:.1f}"
        add("Body", "weight", "Weight", f"{m.weight_kg:.1f} kg", rating, note)
    if m.body_fat_pct is not None:
        add("Body", "body_fat", "Body fat", f"{m.body_fat_pct:.1f}%", NONE)
    if m.lean_mass_kg is not None:
        add("Body", "lean_body_mass", "Lean mass", f"{m.lean_mass_kg:.1f} kg", NONE)

    if m.scale_kg is not None:
        add("Body", "scale_weight", "Scale (latest, anyone)", f"{m.scale_kg:.1f} kg", NONE)

    if m.steps is not None:
        rating = _band(m.steps, STEPS_MODERATE, STEPS_LOW)
        add("Activity", "steps", "Steps today", f"{round(m.steps):,}", rating)
    if m.exercise_today_min is not None:
        rating = _band(m.exercise_today_min, TRAINING_SOLID_MIN, TRAINING_LIGHT_MIN)
        value = f"{round(m.exercise_today_min)} min"
        add("Activity", "exercise_minutes", "Exercise today", value, rating)
    if m.distance_km is not None:
        add("Activity", "distance", "Distance today", f"{m.distance_km:.1f} km", NONE)
    if m.flights is not None:
        add("Activity", "flights_climbed", "Floors today", f"{round(m.flights)}", NONE)
    if m.active_energy_kcal is not None:
        value = f"{round(m.active_energy_kcal)} kcal"
        add("Activity", "active_energy", "Active energy", value, NONE, "rough")
    if m.vo2_max is not None:
        add("Activity", "vo2_max", "VO2 max", f"{m.vo2_max:.1f}", NONE)
    return items


def overall(items: list[dict[str, Any]]) -> str | None:
    """Return the worst rating present, or None when nothing is rated."""
    present = {item["rating"] for item in items}
    for rating in (CHECK, WATCH, GOOD):
        if rating in present:
            return rating
    return None
