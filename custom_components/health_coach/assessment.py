"""Pure health assessment logic.

Nothing in this module imports Home Assistant, so it can be unit tested on its
own. A small local language model is bad at interpreting raw numbers, so every
comparison and flag is computed here and the model only has to phrase them. The
same assessment also produces a rule-based report for people who run without AI.
"""

from __future__ import annotations

from dataclasses import dataclass

# Thresholds (minutes unless stated otherwise).
SLEEP_SHORT_MIN = 420  # under 7 h
SLEEP_LONG_MIN = 540  # over 9 h
DEEP_SLEEP_VERY_LOW_PCT = 8.0
DEEP_SLEEP_LOW_PCT = 13.0
REM_LOW_PCT = 15.0
RESTING_HR_ELEVATED_BPM = 5.0
HRV_LOW_RATIO = 0.8
HRV_HIGH_RATIO = 1.2
SPO2_LOW_PCT = 95.0
WEIGHT_CHANGE_KG = 0.5
BMI_HEALTHY_MIN = 18.5
BMI_HEALTHY_MAX = 25.0
HARD_TRAINING_MIN = 45
TRAINING_LIGHT_MIN = 10
TRAINING_SOLID_MIN = 30
TRAINING_BIG_MIN = 60
TREND_MIN_DAYS = 7
STEPS_LOW = 4000
STEPS_MODERATE = 7000
STEPS_HIGH = 10000
ACTIVITY_LOW_RATIO = 0.7
ACTIVITY_HIGH_RATIO = 1.3
ACTIVITY_MAX_PERCENT_RATIO = 3.0  # above this a percentage is silly, say "well above"
FRESH_WEIGH_IN_HOURS = 24
# Blood pressure in mmHg, for readings taken at home. Normal, elevated and high
# follow the 2024 ESC guideline (home values: under 120/70, up to 135/85, and
# 135/85 or higher). Low is the NHS definition (under 90/60). 180/120 or higher
# is the level NHS services treat as needing urgent attention.
BP_LOW = (90, 60)
BP_ELEVATED = (120, 70)
BP_HIGH = (135, 85)
BP_VERY_HIGH = (180, 120)
BP_URGENT_NOTE = (
    "IMPORTANT: this blood pressure reading is very high. Rest for 5 minutes and "
    "measure again. If it is still 180/120 or higher, or you have chest pain, "
    "breathlessness, weakness, changes in vision or a severe headache, get urgent "
    "medical help now."
)

KIND_SLEEP = "sleep"
KIND_DAY = "day"
KIND_WEEKLY = "weekly"
KINDS = (KIND_SLEEP, KIND_DAY, KIND_WEEKLY)
LEGACY_KIND_DAILY = "daily"  # version 0.1 name of the sleep report

# Flags that count towards the "worth checking with a doctor" sentence.
RECOVERY_FLAGS = frozenset(
    {
        "deep_sleep_very_low",
        "deep_sleep_low",
        "rem_low",
        "resting_hr_elevated",
        "hrv_low",
    }
)


def normalise_kind(kind: str) -> str:
    """Return the report kind, mapping the old name ``daily`` to ``sleep``."""
    if kind == LEGACY_KIND_DAILY:
        return KIND_SLEEP
    if kind not in KINDS:
        msg = f"Unknown review kind: {kind}"
        raise ValueError(msg)
    return kind


@dataclass(frozen=True, slots=True)
class Metrics:
    """Latest readings in canonical units. Anything missing is None."""

    sleep_min: float | None = None
    deep_min: float | None = None
    rem_min: float | None = None
    resting_hr: float | None = None
    hrv: float | None = None
    spo2: float | None = None
    weight_kg: float | None = None
    body_fat_pct: float | None = None
    lean_mass_kg: float | None = None
    exercise_today_min: float | None = None
    exercise_yesterday_min: float | None = None
    weight_age_hours: float | None = None
    steps: float | None = None
    distance_km: float | None = None
    flights: float | None = None
    active_energy_kcal: float | None = None
    systolic: float | None = None
    diastolic: float | None = None
    awake_min: float | None = None
    core_min: float | None = None
    respiratory: float | None = None
    heart_rate: float | None = None
    walking_hr: float | None = None
    vo2_max: float | None = None
    scale_kg: float | None = None


@dataclass(frozen=True, slots=True)
class Baselines:
    """Rolling averages (normally 7 days). Anything missing is None."""

    sleep_min: float | None = None
    resting_hr: float | None = None
    hrv: float | None = None
    weight_kg: float | None = None
    body_fat_pct: float | None = None
    steps_typical: float | None = None
    exercise_typical: float | None = None
    distance_typical: float | None = None
    systolic: float | None = None
    diastolic: float | None = None


@dataclass(frozen=True, slots=True)
class Assessment:
    """The computed assessment that is handed to the language model."""

    kind: str
    lines: tuple[str, ...]
    flags: tuple[str, ...]
    body_line: str
    summary: str = ""

    @property
    def urgent_note(self) -> str:
        """Return the fixed warning for a very high blood pressure, or ''."""
        return BP_URGENT_NOTE if "bp_very_high" in self.flags else ""

    @property
    def needs_doctor_note(self) -> bool:
        """Return True when oxygen is low or two or more recovery flags are set."""
        recovery = len(RECOVERY_FLAGS.intersection(self.flags))
        pressure = {"bp_high", "bp_very_high"}.intersection(self.flags)
        return "spo2_low" in self.flags or bool(pressure) or recovery >= 2


def format_hours_minutes(minutes: float | None) -> str:
    """Format minutes as 'H h MM min'."""
    if minutes is None:
        return "n/a"
    total = round(minutes)
    return f"{total // 60} h {total % 60:02d} min"


def bmi(weight_kg: float | None, height_cm: float | None) -> float | None:
    """Return the body mass index, or None when it cannot be computed."""
    if weight_kg is None or not height_cm or height_cm <= 0:
        return None
    metres = height_cm / 100
    return weight_kg / (metres * metres)


def _num(value: float | None, digits: int = 0) -> str:
    if value is None:
        return "n/a"
    if digits == 0:
        return str(round(value))
    return f"{value:.{digits}f}"


def sleep_length_label(minutes: float) -> tuple[str, str | None]:
    """Return a label and an optional flag for the sleep length."""
    if minutes < SLEEP_SHORT_MIN:
        return "SHORT (under 7 h)", "sleep_short"
    if minutes > SLEEP_LONG_MIN:
        return "LONG (over 9 h)", "sleep_long"
    return "in the healthy 7-9 h range", None


def deep_sleep_label(pct: float) -> tuple[str, str | None]:
    """Return a label and an optional flag for the deep sleep share."""
    if pct < DEEP_SLEEP_VERY_LOW_PCT:
        return "VERY LOW (healthy is about 13-23%)", "deep_sleep_very_low"
    if pct < DEEP_SLEEP_LOW_PCT:
        return "LOW", "deep_sleep_low"
    return "normal or good", None


def rem_label(pct: float) -> tuple[str, str | None]:
    """Return a label and an optional flag for the REM share."""
    if pct < REM_LOW_PCT:
        return "LOW", "rem_low"
    return "normal or good", None


def resting_hr_label(value: float, baseline: float) -> tuple[str, str | None]:
    """Compare resting heart rate with its baseline."""
    delta = value - baseline
    if delta >= RESTING_HR_ELEVATED_BPM:
        return (
            f"ELEVATED by {round(delta)} bpm (a sign of reduced recovery, "
            "stress, illness or poor sleep)",
            "resting_hr_elevated",
        )
    if delta <= -RESTING_HR_ELEVATED_BPM:
        return "lower than baseline (good)", None
    return "about normal", None


def hrv_label(value: float, baseline: float) -> tuple[str, str | None]:
    """Compare heart rate variability with its baseline."""
    if baseline > 0 and value < baseline * HRV_LOW_RATIO:
        return "LOW (under 80% of baseline, reduced recovery)", "hrv_low"
    if baseline > 0 and value > baseline * HRV_HIGH_RATIO:
        return "HIGH (good recovery)", None
    return "about normal", None


def spo2_label(value: float) -> tuple[str, str | None]:
    """Label the blood oxygen reading."""
    if value < SPO2_LOW_PCT:
        return "BELOW 95%", "spo2_low"
    return "normal", None


def weight_trend_label(delta: float) -> str:
    """Label the weight change against the baseline."""
    if delta >= WEIGHT_CHANGE_KG:
        return "UP"
    if delta <= -WEIGHT_CHANGE_KG:
        return "DOWN"
    return "STABLE"


def training_label(minutes: float) -> str:
    """Label a day's exercise minutes."""
    if minutes < TRAINING_LIGHT_MIN:
        return "little or no exercise"
    if minutes < TRAINING_SOLID_MIN:
        return "light activity"
    if minutes < TRAINING_BIG_MIN:
        return "a solid training day"
    return "a big training day"


def steps_label(steps: float) -> tuple[str, str | None]:
    """Label a day's step count against common 4,000 / 7,000 / 10,000 guidance."""
    if steps < STEPS_LOW:
        return "LOW (under 4,000)", "steps_low"
    if steps < STEPS_MODERATE:
        return "moderate", None
    if steps < STEPS_HIGH:
        return "good", None
    return "HIGH (10,000 or more)", "steps_high"


def vs_usual(value: float, usual: float | None, unit: str = "") -> str:
    """Describe ``value`` against the usual daily total, or return ''."""
    if not usual or usual <= 0:
        return ""
    ratio = value / usual
    suffix = f" {unit}" if unit else ""
    if ratio > ACTIVITY_MAX_PERCENT_RATIO:
        return f"; well above your usual {_num(usual)}{suffix}"
    if ratio >= ACTIVITY_HIGH_RATIO:
        word = "well above usual"
    elif ratio <= ACTIVITY_LOW_RATIO:
        word = "well below usual"
    else:
        word = "about usual"
    return f"; {round(ratio * 100)}% of your usual {_num(usual)}{suffix} ({word})"


def blood_pressure_label(systolic: float, diastolic: float) -> tuple[str, str | None]:
    """Label one home reading. The worse of the two numbers decides."""
    if systolic >= BP_VERY_HIGH[0] or diastolic >= BP_VERY_HIGH[1]:
        return "VERY HIGH (180/120 or higher)", "bp_very_high"
    if systolic >= BP_HIGH[0] or diastolic >= BP_HIGH[1]:
        return "HIGH (135/85 or higher at home)", "bp_high"
    if systolic < BP_LOW[0] or diastolic < BP_LOW[1]:
        return "LOW (under 90/60)", "bp_low"
    if systolic >= BP_ELEVATED[0] or diastolic >= BP_ELEVATED[1]:
        return "ELEVATED (120/70 up to 135/85)", "bp_elevated"
    return "normal", None


def _pressure_lines(m: Metrics, b: Baselines, flags: list[str]) -> list[str]:
    if m.systolic is None or m.diastolic is None:
        return []
    label, flag = blood_pressure_label(m.systolic, m.diastolic)
    if flag:
        flags.append(flag)
    average = ""
    if b.systolic is not None and b.diastolic is not None:
        average = f"; 7-day average {_num(b.systolic)}/{_num(b.diastolic)}"
    return [
        f"- Blood pressure (latest reading): {_num(m.systolic)}/{_num(m.diastolic)} mmHg "
        f"= {label}{average}"
    ]


# Short wording of each flag, for the phone notification.
SHORT_FLAGS = {
    "bp_very_high": "blood pressure VERY HIGH",
    "spo2_low": "oxygen below 95%",
    "bp_high": "blood pressure high",
    "bp_low": "blood pressure low",
    "resting_hr_elevated": "resting HR up",
    "hrv_low": "HRV low",
    "deep_sleep_very_low": "deep sleep very low",
    "deep_sleep_low": "deep sleep low",
    "rem_low": "REM low",
    "sleep_short": "short sleep",
    "bp_elevated": "blood pressure elevated",
    "steps_low": "few steps",
    "hard_training": "hard training",
}


def build_summary(kind: str, m: Metrics, flags: list[str]) -> str:
    """Return a few lines that fit on a lock screen: key numbers, then what to check."""
    numbers: list[str] = []
    if kind == KIND_DAY:
        if m.steps is not None:
            numbers.append(f"{_num(m.steps)} steps")
        if m.exercise_today_min is not None:
            numbers.append(f"{_num(m.exercise_today_min)} min exercise")
    elif m.sleep_min is not None:
        total = round(m.sleep_min)
        numbers.append(f"Sleep {total // 60} h {total % 60:02d}")
    if m.resting_hr is not None:
        numbers.append(f"RHR {_num(m.resting_hr)}")
    if m.hrv is not None:
        numbers.append(f"HRV {_num(m.hrv)}")
    if m.systolic is not None and m.diastolic is not None:
        numbers.append(f"BP {_num(m.systolic)}/{_num(m.diastolic)}")
    if kind != KIND_DAY and m.weight_kg is not None:
        numbers.append(f"{_num(m.weight_kg, 1)} kg")
    # SHORT_FLAGS is in priority order, so the most serious come first.
    checks = [text for flag, text in SHORT_FLAGS.items() if flag in flags][:3]
    lines = [" · ".join(numbers) or "Your report is ready."]
    lines.append("Check: " + ", ".join(checks) if checks else "Nothing flagged.")
    return "\n".join(lines)


def _sleep_lines(m: Metrics, b: Baselines, flags: list[str]) -> list[str]:
    lines: list[str] = []
    if m.sleep_min is None:
        return lines
    label, flag = sleep_length_label(m.sleep_min)
    if flag:
        flags.append(flag)
    baseline = f"; 7-day average {format_hours_minutes(b.sleep_min)}" if b.sleep_min else ""
    lines.append(f"- Sleep length: {format_hours_minutes(m.sleep_min)} = {label}{baseline}")
    if m.deep_min is not None and m.sleep_min > 0:
        pct = m.deep_min / m.sleep_min * 100
        label, flag = deep_sleep_label(pct)
        if flag:
            flags.append(flag)
        lines.append(f"- Deep sleep: {_num(m.deep_min)} min = {_num(pct)}% of sleep = {label}")
    if m.rem_min is not None and m.sleep_min > 0:
        pct = m.rem_min / m.sleep_min * 100
        label, flag = rem_label(pct)
        if flag:
            flags.append(flag)
        lines.append(f"- REM sleep: {_num(m.rem_min)} min = {_num(pct)}% of sleep = {label}")
    return lines


def _recovery_lines(m: Metrics, b: Baselines, flags: list[str]) -> list[str]:
    lines: list[str] = []
    if m.resting_hr is not None:
        text = f"- Resting heart rate: {_num(m.resting_hr)} bpm"
        if b.resting_hr is not None:
            label, flag = resting_hr_label(m.resting_hr, b.resting_hr)
            if flag:
                flags.append(flag)
            text += f" vs {_num(b.resting_hr, 1)} baseline = {label}"
        else:
            text += " (no baseline yet)"
        lines.append(text)
    if m.hrv is not None:
        text = f"- HRV: {_num(m.hrv)} ms"
        if b.hrv is not None:
            label, flag = hrv_label(m.hrv, b.hrv)
            if flag:
                flags.append(flag)
            text += f" vs {_num(b.hrv, 1)} baseline = {label}"
        else:
            text += " (no baseline yet)"
        lines.append(text)
    if m.spo2 is not None:
        label, flag = spo2_label(m.spo2)
        if flag:
            flags.append(flag)
        lines.append(f"- Blood oxygen: {_num(m.spo2, 1)}% = {label}")
    return lines


def _body_lines(m: Metrics, b: Baselines, height_cm: float | None, days_tracked: int) -> list[str]:
    lines: list[str] = []
    if m.weight_kg is not None:
        text = f"- Weight: {_num(m.weight_kg, 1)} kg"
        index = bmi(m.weight_kg, height_cm)
        if index is not None:
            if BMI_HEALTHY_MIN <= index < BMI_HEALTHY_MAX:
                band = "healthy range"
            elif index >= BMI_HEALTHY_MAX:
                band = "above the healthy range"
            else:
                band = "below the healthy range"
            text += f" (BMI {index:.1f} = {band})"
        if m.weight_age_hours is not None:
            text += f"; last weigh-in {round(m.weight_age_hours)} hours ago"
        if b.weight_kg is not None:
            delta = m.weight_kg - b.weight_kg
            text += (
                f"; {weight_trend_label(delta)} ({delta:+.1f} kg) vs "
                f"7-day average {_num(b.weight_kg, 1)} kg"
            )
        lines.append(text)
    composition = []
    if m.body_fat_pct is not None:
        text = f"body fat {_num(m.body_fat_pct, 1)}%"
        if b.body_fat_pct is not None:
            text += f" (7-day average {_num(b.body_fat_pct, 1)}%)"
        composition.append(text)
    if m.lean_mass_kg is not None:
        composition.append(f"lean mass {_num(m.lean_mass_kg, 1)} kg")
    if composition:
        lines.append("- Body composition: " + ", ".join(composition))
    if lines and days_tracked < TREND_MIN_DAYS:
        lines.append(
            f"- Body history: only {days_tracked} day(s). Treat today's values "
            "as the starting baseline and make NO claims about weight or body "
            "fat trends."
        )
    return lines


def _training_lines(m: Metrics, flags: list[str]) -> list[str]:
    """Yesterday's training, for the sleep and weekly reports."""
    if m.exercise_yesterday_min is None and m.exercise_today_min is None:
        return []
    parts = []
    if m.exercise_today_min is not None:
        parts.append(f"{_num(m.exercise_today_min)} min of exercise so far today")
    text = "- Training: " + ", ".join(parts) if parts else "- Training:"
    if m.exercise_yesterday_min is not None:
        label = training_label(m.exercise_yesterday_min)
        sep = "; " if parts else " "
        text += (
            f"{sep}highest daily exercise total in the last 24 h: "
            f"{_num(m.exercise_yesterday_min)} min = {label}"
        )
        recovery = RECOVERY_FLAGS.intersection(flags)
        if m.exercise_yesterday_min >= HARD_TRAINING_MIN and (
            "resting_hr_elevated" in recovery or "hrv_low" in recovery
        ):
            flags.append("hard_training")
            text += "; hard training in the last 24 h may explain the recovery flags"
    return [text]


def _activity_lines(m: Metrics, b: Baselines, flags: list[str]) -> list[str]:
    """Today's activity, for the day report."""
    lines: list[str] = []
    if m.steps is not None:
        label, flag = steps_label(m.steps)
        if flag:
            flags.append(flag)
        lines.append(
            f"- Steps today: {_num(m.steps)} = {label}{vs_usual(m.steps, b.steps_typical)}"
        )
    if m.exercise_today_min is not None:
        text = (
            f"- Exercise today: {_num(m.exercise_today_min)} min = "
            f"{training_label(m.exercise_today_min)}"
            f"{vs_usual(m.exercise_today_min, b.exercise_typical, 'min')}"
        )
        if m.exercise_today_min >= HARD_TRAINING_MIN:
            flags.append("big_activity_day")
        lines.append(text)
    if m.distance_km is not None:
        lines.append(
            f"- Distance today: {_num(m.distance_km, 1)} km"
            f"{vs_usual(m.distance_km, b.distance_typical, 'km')}"
        )
    if m.flights is not None:
        lines.append(f"- Floors climbed today: {_num(m.flights)}")
    if m.active_energy_kcal is not None:
        lines.append(
            f"- Active energy today: {_num(m.active_energy_kcal)} kcal "
            "(rough: some platforms count one workout twice)"
        )
    return lines


def build_body_line(m: Metrics, b: Baselines, height_cm: float | None) -> str:
    """Return the exact one-line body summary appended after the AI text."""
    parts: list[str] = []
    if m.weight_kg is not None:
        text = f"Weight {_num(m.weight_kg, 1)} kg"
        if b.weight_kg is not None:
            text += f" ({m.weight_kg - b.weight_kg:+.1f} vs 7-day avg {_num(b.weight_kg, 1)})"
        parts.append(text)
    if m.body_fat_pct is not None:
        parts.append(f"Body fat {_num(m.body_fat_pct, 1)}%")
    if m.lean_mass_kg is not None:
        parts.append(f"Lean mass {_num(m.lean_mass_kg, 1)} kg")
    index = bmi(m.weight_kg, height_cm)
    if index is not None:
        parts.append(f"BMI {index:.1f}")
    return " · ".join(parts)


def build_assessment(
    metrics: Metrics,
    baselines: Baselines,
    height_cm: float | None,
    days_tracked: int,
    kind: str = KIND_SLEEP,
) -> Assessment:
    """Compute every comparison and flag for the report ``kind``."""
    kind = normalise_kind(kind)
    flags: list[str] = []
    lines: list[str] = []
    if kind == KIND_DAY:
        lines += _activity_lines(metrics, baselines, flags)
        lines += _recovery_lines(metrics, baselines, flags)
        lines += _pressure_lines(metrics, baselines, flags)
        # Only last night's length is shown as context, so only its flags count: the
        # hidden deep and REM lines must not trigger a "doctor" sentence about
        # values the report never shows.
        sleep_flags: list[str] = []
        lines += _sleep_lines(metrics, baselines, sleep_flags)[:1]
        flags += [flag for flag in sleep_flags if flag in ("sleep_short", "sleep_long")]
        fresh = (
            metrics.weight_age_hours is not None and metrics.weight_age_hours < FRESH_WEIGH_IN_HOURS
        )
        if fresh:
            lines += _body_lines(metrics, baselines, height_cm, days_tracked)
    else:
        lines += _sleep_lines(metrics, baselines, flags)
        lines += _recovery_lines(metrics, baselines, flags)
        lines += _pressure_lines(metrics, baselines, flags)
        lines += _body_lines(metrics, baselines, height_cm, days_tracked)
        lines += _training_lines(metrics, flags)
    lines.append(f"- Data history: {days_tracked} day(s) of tracking.")
    return Assessment(
        kind=kind,
        lines=tuple(lines),
        flags=tuple(flags),
        body_line=build_body_line(metrics, baselines, height_cm) if kind != KIND_DAY else "",
        summary=build_summary(kind, metrics, flags),
    )


# Short, fixed advice for the rule-based report (no AI involved).
TIPS = {
    "sleep_short": "Sleep was short: aim for an earlier night tonight.",
    "sleep_long": "Sleep was long: keep a regular wake-up time.",
    "deep_sleep_very_low": (
        "Deep sleep was very low: keep a regular bedtime, a cool dark room, and "
        "avoid screens and alcohol before bed."
    ),
    "deep_sleep_low": "Deep sleep was low: keep a regular bedtime and wind down early.",
    "rem_low": (
        "REM sleep was low: avoid late caffeine and alcohol, and keep a steady wake-up time."
    ),
    "resting_hr_elevated": (
        "Resting heart rate is above your baseline: keep training light and hydrate."
    ),
    "hrv_low": "HRV is below your baseline: favour recovery over intensity.",
    "spo2_low": "Blood oxygen is below 95%: if it stays low, check in with a doctor.",
    "bp_very_high": "Blood pressure is very high: follow the warning at the top.",
    "bp_high": (
        "Blood pressure is high: sit quietly for 5 minutes and measure again. If your home "
        "average stays 135/85 or higher, see a doctor."
    ),
    "bp_elevated": "Blood pressure is a little raised: keep measuring and watch the average.",
    "bp_low": "Blood pressure is low: if you feel dizzy or faint, speak to a doctor.",
    "hard_training": "Hard training may explain the recovery flags: take it easy today.",
    "steps_low": "Steps were low: a short walk this evening or tomorrow morning will help.",
    "big_activity_day": "Big activity day: prioritise rest and a good night's sleep.",
}


def build_plain_report(assessment: Assessment) -> str:
    """Return a readable report from the assessment alone, without any AI."""
    body = [line[2:] if line.startswith("- ") else line for line in assessment.lines]
    text = "\n".join(body)
    seen: list[str] = []
    for flag in assessment.flags:
        tip = TIPS.get(flag)
        if tip and tip not in seen:
            seen.append(tip)
    if seen:
        text += "\n\nWhat to do:\n" + "\n".join(f"- {tip}" for tip in seen)
    if assessment.needs_doctor_note:
        text += "\n\nIf this persists, it is worth checking in with a doctor."
    if assessment.urgent_note:
        text = f"{assessment.urgent_note}\n\n{text}"
    return text + "\n\nThis is not medical advice."


def build_prompt(kind: str, assessment: Assessment, days_tracked: int) -> str:
    """Build the instruction handed to the AI Task entity."""
    kind = normalise_kind(kind)
    if kind == KIND_DAY:
        intro = "an end-of-day review of today's activity"
        structure = (
            "one sentence on activity compared with your usual (steps and exercise), "
            "one on recovery signals today (resting heart rate and HRV, if listed), "
            "then two concrete suggestions for this evening and tomorrow "
        )
        words = 130
    else:
        intro = "a morning review" if kind == KIND_SLEEP else "a weekly review"
        structure = (
            "one sentence on sleep, one on recovery (resting heart rate and HRV, "
            "mentioning the training line if there is one), one or two on weight and "
            "body composition (an exact body summary line with the numbers is "
            "appended automatically, so just say in words how the weight compares "
            f"with the 7-day average; if the history is under {TREND_MIN_DAYS} days, "
            "call today's values the starting baseline and make no trend claims), "
            f"then two concrete suggestions for {'today' if kind == KIND_SLEEP else 'next week'} "
        )
        words = 130 if kind == KIND_SLEEP else 200
    header = (
        f"You are a concise, supportive health coach writing {intro}. Use only the "
        f"ASSESSMENT below. Plain text, no markdown, no headings, maximum {words} "
        f"words: {structure}limited to training intensity, sleep habits, hydration "
        "and stress. No nutrition, supplement or medication advice. "
    )
    if any(line.startswith("- Blood pressure") for line in assessment.lines):
        header += (
            "Add one sentence on blood pressure using the label given, without "
            "interpreting it further. "
        )
    if assessment.needs_doctor_note:
        if "spo2_low" in assessment.flags:
            reason = "oxygen is below 95%"
        elif {"bp_high", "bp_very_high"}.intersection(assessment.flags):
            reason = "blood pressure is high"
        else:
            reason = "two or more recovery values are flagged"
        header += (
            f"Because {reason}, add one sentence that it is worth checking in "
            "with a doctor if it persists. "
        )
    else:
        header += "Do not mention doctors. "
    header += (
        "Never mention a measurement that is not listed in the assessment. This is "
        "not medical advice."
    )
    body = "\n".join(assessment.lines)
    return (
        f"{header}\n\nASSESSMENT (already computed; base every statement on "
        f"these lines and do not reinterpret raw numbers):\n{body}"
    )
