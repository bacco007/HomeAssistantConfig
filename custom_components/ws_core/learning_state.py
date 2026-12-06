"""Persistent learning state for ws_core v1.2.0.

Stores long-running adaptive calibration biases, forecast skill scores,
growing degree day season totals, streak counters, and 90-day climatology.
All data is persisted to HA storage so it survives restarts.

Design principles:
  - Never auto-applies calibration corrections (user must call service).
  - Graceful degradation: missing/corrupt store → start fresh, no errors.
  - Stateless algorithms (EMA, Brier) live here; coordinator calls into them.
"""

from __future__ import annotations

import logging
import math
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime, timedelta
from typing import Any

from homeassistant.util import dt as dt_util

from .weather_windows import parse_forecast_slot_utc

_LOGGER = logging.getLogger(__name__)

LEARNING_SCHEMA_VERSION = 2  # v0.3.0: removed METAR bias fields, GDD season tracking
EMA_ALPHA = 0.05  # ~20 observations halflife
# v0.3.0: removed MIN_SAMPLES_MEDIUM, MIN_SAMPLES_HIGH (METAR bias confidence thresholds)


# ---------------------------------------------------------------------------
# State dataclass
# ---------------------------------------------------------------------------


@dataclass
class LearningState:
    """All persistent learned state for one ws_core entry.

    v0.3.0: removed METAR-related bias EMAs (temp_bias_*, pressure_bias_*)
    and GDD season tracking (gdd_season_*). Schema bumped to v2 - old
    state files are discarded on load.
    """

    schema_version: int = LEARNING_SCHEMA_VERSION

    # Forecast skill (Brier score per source, rolling 90 d)
    # Each entry: {ts, outcome, local_prob, openmeteo_prob}
    forecast_outcomes: list = field(default_factory=list)
    blend_local: float = 0.5
    blend_openmeteo: float = 0.5

    # Solar lux-to-irradiance factor
    solar_lux_factor: float = 126.0
    solar_factor_n: int = 0

    # Streak counters (kept; backed by RestoreEntity in v0.3.0)
    dry_streak_days: int = 0
    dry_streak_last_rain_date: str = ""
    heat_streak_days: int = 0
    heat_streak_last_hot_date: str = ""
    frost_streak_days: int = 0
    frost_streak_last_frost_date: str = ""
    # v2.7 (issue #127): all-time longest streak ever recorded, never resets
    dry_streak_record: int = 0
    heat_streak_record: int = 0
    frost_streak_record: int = 0
    # v1.6.6: persisted guard so streaks are counted exactly once per completed
    # calendar day, surviving restarts/reloads (replaces in-memory guard)
    streak_last_counted_date: str = ""

    # Rolling 90-day climatology buffer
    # Each entry: {date, t_high, t_low, rain_total}
    climatology_days: list = field(default_factory=list)

    # v1.3.0 - Canadian FWI moisture codes (persist across HA restarts)
    # Standard initial values per Van Wagner 1987 (start-of-season defaults)
    fwi_ffmc: float = 85.0
    fwi_dmc: float = 6.0
    fwi_dc: float = 15.0
    fwi_last_date: str = ""  # ISO date string of last FWI daily computation

    # v2.7 - Adaptive calibration bias EMAs (local minus regional NWP reference)
    cal_bias_temp_c: float | None = None
    cal_bias_humidity: float | None = None
    cal_bias_pressure_hpa: float | None = None
    cal_bias_n: int = 0
    cal_last_auto_apply_date: str = ""  # ISO date of the last auto-applied nudge
    # v2.14.0 - Reference version marker for one-time residual bias reset without
    # bumping LEARNING_SCHEMA_VERSION (preserves all other learned state).
    cal_bias_ref_version: int = 0

    # Internal: last time we pushed a 6h forecast outcome window
    _last_outcome_window: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> LearningState:
        if not data:
            return cls()
        version = data.get("schema_version", 0)
        if version != LEARNING_SCHEMA_VERSION:
            _LOGGER.warning(
                "ws_core learning state schema v%s != current v%s - starting fresh",
                version,
                LEARNING_SCHEMA_VERSION,
            )
            return cls()
        known = {f for f in cls.__dataclass_fields__}  # type: ignore[attr-defined]
        kwargs = {k: v for k, v in data.items() if k in known}
        return cls(**kwargs)


# ---------------------------------------------------------------------------
# Storage helpers
# ---------------------------------------------------------------------------


async def async_load_learning(store) -> LearningState:
    """Load state from HA storage; return fresh state if missing/corrupt."""
    try:
        data = await store.async_load()
        return LearningState.from_dict(data or {})
    except Exception as exc:
        _LOGGER.warning("ws_core: failed to load learning state (%s) - starting fresh", exc)
        return LearningState()


async def async_save_learning(store, state: LearningState) -> None:
    """Persist state to HA storage."""
    try:
        await store.async_save(state.to_dict())
    except Exception as exc:
        _LOGGER.warning("ws_core: failed to save learning state: %s", exc)


# ---------------------------------------------------------------------------
# EMA calibration helpers
# ---------------------------------------------------------------------------


def update_ema(current: float | None, new_value: float, alpha: float = EMA_ALPHA) -> float:
    """Exponential moving average update."""
    if current is None:
        return new_value
    return alpha * new_value + (1.0 - alpha) * current


# ---------------------------------------------------------------------------
# Brier skill scoring (A3)
# ---------------------------------------------------------------------------

BRIER_WINDOW_DAYS = 90
SKILL_WINDOW_HOURS = 6
MIN_SCORED_OUTCOMES = 10

# Which provider probability an outcome window was scored against.
API_BASIS_HOURLY = "hourly_6h"  # highest hourly chance over the same 6 h window
API_BASIS_DAILY = "daily"  # today's daily chance (fallback; all windows before 2.13.5)


def api_rain_prob_for_window(
    forecast: dict | None, now_local_hour: datetime | str, hours: int = SKILL_WINDOW_HOURS
) -> tuple[float | None, str | None]:
    """Provider rain chance for the next ``hours``, and the basis it came from.

    Takes the highest hourly precipitation probability from the current local
    hour (``YYYY-MM-DDTHH``) onwards as a proxy for rain during the window.
    The exact window probability depends on correlations across hours.
    Falls back to today's daily probability when
    fewer than half of the hours have a value.
    """
    forecast = forecast or {}
    local = dt_util.as_local(
        datetime.fromisoformat(now_local_hour) if isinstance(now_local_hour, str) else now_local_hour
    )
    start = local.replace(minute=0, second=0, microsecond=0).astimezone(UTC)
    end = start + timedelta(hours=hours)
    probs: dict[int, float] = {}
    for item in forecast.get("hourly") or []:
        if not isinstance(item, dict):
            continue
        slot = parse_forecast_slot_utc(item, local.tzinfo)
        pp = item.get("precip_prob")
        if slot is not None and start <= slot < end and isinstance(pp, (int, float)) and 0 <= pp <= 100:
            hour = int((slot - start).total_seconds() // 3600)
            probs[hour] = max(probs.get(hour, 0.0), float(pp))
    if probs and len(probs) * 2 >= hours:
        return max(probs.values()), API_BASIS_HOURLY
    today = local.date().isoformat()
    daily = [row for row in forecast.get("daily") or [] if isinstance(row, dict)]
    day = next((row for row in daily if row.get("date") == today), {})
    if not day and daily and not any(row.get("date") for row in daily):
        day = daily[0]  # Legacy undated provider payload.
    pp = day.get("precip_prob")
    if isinstance(pp, (int, float)) and 0 <= pp <= 100:
        return float(pp), API_BASIS_DAILY
    return None, None


def scoring_outcomes(outcomes: list) -> list:
    """The outcome windows the Brier scores and blend weights are computed from.

    Before 2.13.5 the provider side was its daily probability, scored against a
    6-hour window. Once enough windows use the 6-hour hourly probability, only
    those are scored, so both sources answer the same question on the same
    windows. Until then every window counts, so learned weights carry over
    instead of dropping back to 50/50.
    """
    hourly = [o for o in outcomes if o.get("api_basis") == API_BASIS_HOURLY]
    return hourly if len(hourly) >= MIN_SCORED_OUTCOMES else outcomes


def _prune_old_outcomes(outcomes: list) -> list:
    cutoff = datetime.now(UTC) - timedelta(days=BRIER_WINDOW_DAYS)
    fresh = []
    for o in outcomes:
        try:
            ts = datetime.fromisoformat(o["ts"])
            if ts >= cutoff:
                fresh.append(o)
        except (KeyError, ValueError, TypeError):
            pass
    return fresh


def brier_score(outcomes: list, source_key: str) -> float | None:
    """Rolling Brier score for one probability source.  Lower = better."""
    scores = []
    for o in outcomes:
        try:
            prob = o.get(source_key)
            if prob is None:
                continue
            outcome = float(o["outcome"])
            scores.append((float(prob) / 100.0 - outcome) ** 2)
        except (KeyError, ValueError, TypeError):
            continue
    if len(scores) < MIN_SCORED_OUTCOMES:
        return None
    return round(sum(scores) / len(scores), 4)


def compute_blend_weights(outcomes: list) -> tuple[float, float]:
    """Softmax-derived blend weights from Brier scores; lower BS → higher weight."""
    outcomes = scoring_outcomes(outcomes)
    bs_local = brier_score(outcomes, "local_prob")
    bs_api = brier_score(outcomes, "openmeteo_prob")
    if bs_local is None or bs_api is None:
        return 0.5, 0.5
    # Skill = (1 - BS); softmax normalisation
    skill_l = max(0.0, 1.0 - bs_local)
    skill_a = max(0.0, 1.0 - bs_api)
    total = skill_l + skill_a
    if total < 1e-6:
        return 0.5, 0.5
    w_l = round(skill_l / total, 3)
    w_a = round(1.0 - w_l, 3)
    return w_l, w_a


def record_forecast_outcome(
    state: LearningState,
    local_prob: float | None,
    openmeteo_prob: float | None,
    rained: bool,
    api_basis: str | None = None,
) -> None:
    """Append a verified 6h outcome window and update blend weights."""
    state.forecast_outcomes.append(
        {
            "ts": datetime.now(UTC).isoformat(),
            "outcome": 1 if rained else 0,
            "local_prob": local_prob,
            "openmeteo_prob": openmeteo_prob,
            "api_basis": api_basis,
        }
    )
    state.forecast_outcomes = _prune_old_outcomes(state.forecast_outcomes)
    state.blend_local, state.blend_openmeteo = compute_blend_weights(state.forecast_outcomes)


# ---------------------------------------------------------------------------
# Solar lux factor update (A4)
# ---------------------------------------------------------------------------


def update_solar_lux_factor(
    current_factor: float,
    lux: float,
    sun_elevation_deg: float,
    beta: float = 0.02,
    factor_min: float = 80.0,
    factor_max: float = 200.0,
) -> float:
    """Update the learned lux→W/m² factor on a clear day near solar noon.

    Args:
        current_factor: current learned factor (lux per W/m²)
        lux: measured illuminance in lux
        sun_elevation_deg: current solar elevation in degrees
        beta: adaptation rate (0.02 ≈ very slow, ~50 day halflife)
    Returns:
        Updated factor, clamped to [factor_min, factor_max]
    """
    if lux <= 0 or sun_elevation_deg <= 10:
        return current_factor
    # Theoretical clear-sky irradiance (Kasten-Young simplified)
    zenith_rad = math.radians(90.0 - sun_elevation_deg)
    cos_z = math.cos(zenith_rad)
    if cos_z <= 0:
        return current_factor
    try:
        am = 1.0 / (cos_z + 0.50572 * max(0.1, (96.07995 - (90.0 - sun_elevation_deg))) ** -1.6364)
        am = min(am, 38.0)
    except (ValueError, ZeroDivisionError):
        return current_factor
    theoretical_wm2 = 1353.0 * 0.7 ** (am**0.678)
    if theoretical_wm2 < 50.0:
        return current_factor
    # Implied factor = lux / theoretical_wm2
    implied_factor = lux / theoretical_wm2
    if not (factor_min * 0.5 <= implied_factor <= factor_max * 2.0):
        return current_factor  # outlier - ignore
    new_factor = beta * implied_factor + (1.0 - beta) * current_factor
    return round(max(factor_min, min(factor_max, new_factor)), 2)


# ---------------------------------------------------------------------------
# GDD accumulation helper (B4)
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# Streak & GDD daily update (B4/B5)  - called once per day at midnight
# ---------------------------------------------------------------------------


def update_daily_streaks(
    state: LearningState,
    date_str: str,
    t_high: float | None,
    t_low: float | None,
    rain_today_mm: float,
    thresh_heat_c: float,
    thresh_freeze_c: float,
) -> None:
    """Update streak counters for the given calendar date.

    v0.3.0: GDD season accumulation removed (degree-days were cut entirely).
    Only streak counters (dry/heat/frost) are updated here.
    """

    # ── Dry streak ──────────────────────────────────────────────────────────
    if rain_today_mm < 1.0:
        if state.dry_streak_last_rain_date != date_str:
            state.dry_streak_days += 1
    else:
        state.dry_streak_days = 0
        state.dry_streak_last_rain_date = date_str
    if state.dry_streak_days > state.dry_streak_record:
        state.dry_streak_record = state.dry_streak_days

    # ── Heat streak ──────────────────────────────────────────────────────────
    if t_high is not None and t_high > thresh_heat_c:
        if state.heat_streak_last_hot_date != date_str:
            state.heat_streak_days += 1
            state.heat_streak_last_hot_date = date_str
    else:
        state.heat_streak_days = 0
    if state.heat_streak_days > state.heat_streak_record:
        state.heat_streak_record = state.heat_streak_days

    # ── Frost streak ─────────────────────────────────────────────────────────
    if t_low is not None and t_low <= thresh_freeze_c:
        if state.frost_streak_last_frost_date != date_str:
            state.frost_streak_days += 1
            state.frost_streak_last_frost_date = date_str
    else:
        state.frost_streak_days = 0
    if state.frost_streak_days > state.frost_streak_record:
        state.frost_streak_record = state.frost_streak_days


# ---------------------------------------------------------------------------
# Climatology (D1)
# ---------------------------------------------------------------------------

CLIMATOLOGY_WINDOW = 90


def update_climatology(
    state: LearningState,
    date_str: str,
    t_high: float | None,
    t_low: float | None,
    rain_today_mm: float,
) -> None:
    """Add or update today's climatology record; prune to 90 days."""
    if t_high is None or t_low is None:
        return
    # Replace today's entry if already present; otherwise append
    existing = next((i for i, d in enumerate(state.climatology_days) if d.get("date") == date_str), None)
    record = {"date": date_str, "t_high": t_high, "t_low": t_low, "rain_total": rain_today_mm}
    if existing is not None:
        state.climatology_days[existing] = record
    else:
        state.climatology_days.append(record)
    # Keep sorted, prune to window
    state.climatology_days.sort(key=lambda x: x.get("date", ""))
    state.climatology_days = state.climatology_days[-CLIMATOLOGY_WINDOW:]


def climatology_stats(state: LearningState) -> dict[str, Any] | None:
    """Compute rolling statistics from all stored climatology records."""
    return climatology_stats_by_window(state, len(state.climatology_days))


def climatology_stats_by_window(state: LearningState, window_days: int) -> dict[str, Any] | None:
    """Compute rolling statistics for the most recent window_days of data."""
    days = state.climatology_days[-window_days:] if window_days > 0 else []
    if len(days) < 2:
        return None
    highs = [d["t_high"] for d in days if d.get("t_high") is not None]
    lows = [d["t_low"] for d in days if d.get("t_low") is not None]
    rains = [d["rain_total"] for d in days if d.get("rain_total") is not None]
    if not highs:
        return None
    n = len(days)
    return {
        "n_days": n,
        "temp_high_avg": round(sum(highs) / len(highs), 1),
        "temp_low_avg": round(sum(lows) / len(lows), 1) if lows else None,
        "temp_high_record": round(max(highs), 1),
        "temp_low_record": round(min(lows), 1) if lows else None,
        "rain_total_avg_day": round(sum(rains) / len(rains), 1) if rains else None,
        "rain_total_period": round(sum(rains), 1) if rains else None,
        "days_with_rain": sum(1 for r in rains if r >= 1.0),
        "first_date": days[0].get("date"),
        "last_date": days[-1].get("date"),
    }


# ---------------------------------------------------------------------------
# Adaptive calibration bias (v2.7)
# ---------------------------------------------------------------------------
# Tracks a slow EMA of (local - regional NWP reference) per field, then - once
# confident and past a noise deadband - proposes a small, bounded, sign-correct
# nudge toward canceling that bias. Never computed here to be applied blindly:
# the caller (coordinator) decides whether/when to actually write it, gated by
# the enable_auto_calibration option and a once-per-day rate limit.

AUTO_CAL_FIELDS = ("cal_temp_c", "cal_humidity", "cal_pressure_hpa")
CALIBRATION_BIAS_REF_VERSION = 1


def ensure_calibration_ref_version(
    state: LearningState,
    version: int = CALIBRATION_BIAS_REF_VERSION,
) -> bool:
    """Reset residual calibration bias EMAs once when reference semantics change."""
    if getattr(state, "cal_bias_ref_version", 0) >= version:
        return False
    had_samples = (
        state.cal_bias_n > 0
        or state.cal_bias_temp_c is not None
        or state.cal_bias_humidity is not None
        or state.cal_bias_pressure_hpa is not None
    )
    state.cal_bias_temp_c = None
    state.cal_bias_humidity = None
    state.cal_bias_pressure_hpa = None
    state.cal_bias_n = 0
    state.cal_bias_ref_version = version
    if had_samples:
        _LOGGER.info(
            "ws_core: reset auto-calibration residual bias accumulators for reference v%s "
            "(applied calibration offsets and learned models preserved)",
            version,
        )
    return True


def update_calibration_bias(
    state: LearningState,
    local_temp_c: float | None,
    nwp_temp_c: float | None,
    local_humidity: float | None,
    nwp_humidity: float | None,
    local_pressure_hpa: float | None,
    nwp_pressure_hpa: float | None,
    alpha: float,
) -> None:
    """Fold one (local, reference) sample into the residual-bias EMAs.

    Called once per hourly neighbor-QC fetch. `local_*` values are the
    already-calibrated readings (post cal_temp_c/etc.), so the resulting bias
    is the *remaining* offset - it naturally shrinks as corrections are
    applied, with no need to reset the EMA after a nudge.
    """
    had_sample = False
    if local_temp_c is not None and nwp_temp_c is not None:
        state.cal_bias_temp_c = update_ema(state.cal_bias_temp_c, float(local_temp_c) - float(nwp_temp_c), alpha=alpha)
        had_sample = True
    if local_humidity is not None and nwp_humidity is not None:
        state.cal_bias_humidity = update_ema(
            state.cal_bias_humidity, float(local_humidity) - float(nwp_humidity), alpha=alpha
        )
        had_sample = True
    if local_pressure_hpa is not None and nwp_pressure_hpa is not None:
        state.cal_bias_pressure_hpa = update_ema(
            state.cal_bias_pressure_hpa, float(local_pressure_hpa) - float(nwp_pressure_hpa), alpha=alpha
        )
        had_sample = True
    if had_sample:
        state.cal_bias_n += 1


def compute_auto_calibration_step(
    state: LearningState,
    min_samples: int,
    deadband: dict[str, float],
    step: dict[str, float],
) -> dict[str, float]:
    """Return {field: delta} nudges toward canceling a confident, persistent bias.

    Empty dict if there aren't enough samples yet, or every field's learned
    bias is within its noise deadband. A field's delta is capped at `step[field]`
    and never overshoots the bias itself (so it can't oscillate past zero).
    """
    if state.cal_bias_n < min_samples:
        return {}
    biases = {
        "cal_temp_c": state.cal_bias_temp_c,
        "cal_humidity": state.cal_bias_humidity,
        "cal_pressure_hpa": state.cal_bias_pressure_hpa,
    }
    deltas: dict[str, float] = {}
    for cal_field in AUTO_CAL_FIELDS:
        bias = biases[cal_field]
        if bias is None or abs(bias) <= deadband[cal_field]:
            continue
        deltas[cal_field] = -math.copysign(min(step[cal_field], abs(bias)), bias)
    return deltas
