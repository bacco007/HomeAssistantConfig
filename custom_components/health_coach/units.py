"""Normalise sensor values to the units the assessment works in.

Health platforms disagree: the Home Assistant Companion app reports weight in
kilograms on iOS but in grams on Android (Health Connect), distance in metres
or kilometres, sleep in minutes or hours. Every value is converted using the
sensor's own ``unit_of_measurement`` so the integration works with any source.
A value with an unrecognised unit is skipped rather than guessed.
"""

from __future__ import annotations

import logging
from collections.abc import Callable

from homeassistant.util.unit_conversion import (
    DistanceConverter,
    DurationConverter,
    EnergyConverter,
    MassConverter,
    PressureConverter,
)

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

_LOGGER = logging.getLogger(__name__)

_ALIASES = {
    "minute": "min",
    "minutes": "min",
    "mins": "min",
    "hour": "h",
    "hours": "h",
    "hr": "h",
    "hrs": "h",
    "second": "s",
    "seconds": "s",
    "sec": "s",
    "millisecond": "ms",
    "milliseconds": "ms",
    "gram": "g",
    "grams": "g",
    "kilogram": "kg",
    "kilograms": "kg",
    "kgs": "kg",
    "pound": "lb",
    "pounds": "lb",
    "lbs": "lb",
    "stone": "st",
    "meter": "m",
    "meters": "m",
    "metre": "m",
    "metres": "m",
    "kilometer": "km",
    "kilometers": "km",
    "kilometre": "km",
    "kilometres": "km",
    "mile": "mi",
    "miles": "mi",
    "kilocalories": "kcal",
    "kilocalorie": "kcal",
    "calories": "kcal",
    "cal": "cal",
    "mmhg": "mmHg",
    "millimeters of mercury": "mmHg",
    "percent": "%",
    "pct": "%",
    "beats/min": "bpm",
    "beats per minute": "bpm",
    "bpm": "bpm",
}

_NO_UNIT = (None, "", "unknown", "unavailable")


def _canonical(unit: str | None) -> str | None:
    """Return the canonical spelling of ``unit`` (or None when there is none)."""
    if unit in _NO_UNIT:
        return None
    text = str(unit).strip()
    return _ALIASES.get(text.lower(), text)


def _convert(converter: type, value: float, unit: str | None, target: str) -> float | None:
    unit = _canonical(unit)
    if unit is None or unit == target:
        return value
    if unit not in converter.VALID_UNITS:
        return None
    return converter.convert(value, unit, target)


def to_minutes(value: float, unit: str | None) -> float | None:
    """Convert a duration to minutes (no unit means minutes)."""
    return _convert(DurationConverter, value, unit, "min")


def to_milliseconds(value: float, unit: str | None) -> float | None:
    """Convert a duration to milliseconds (no unit means milliseconds)."""
    return _convert(DurationConverter, value, unit, "ms")


def to_kg(value: float, unit: str | None) -> float | None:
    """Convert a mass to kilograms (no unit means kilograms)."""
    return _convert(MassConverter, value, unit, "kg")


def to_km(value: float, unit: str | None) -> float | None:
    """Convert a distance to kilometres (no unit means kilometres)."""
    return _convert(DistanceConverter, value, unit, "km")


def to_kcal(value: float, unit: str | None) -> float | None:
    """Convert an energy to kilocalories (no unit means kilocalories).

    A bare "cal" is read as the food Calorie (kcal), as health apps mean it.
    """
    if _canonical(unit) == "cal":
        return value
    return _convert(EnergyConverter, value, unit, "kcal")


def to_mmhg(value: float, unit: str | None) -> float | None:
    """Convert a pressure to millimetres of mercury (no unit means mmHg)."""
    return _convert(PressureConverter, value, unit, "mmHg")


def to_percent(value: float, unit: str | None) -> float | None:
    """Return a percentage; a fraction in the 0..1 range stays as reported."""
    unit = _canonical(unit)
    if unit in (None, "%"):
        return value
    return None


def to_bpm(value: float, unit: str | None) -> float | None:
    """Return beats per minute."""
    unit = _canonical(unit)
    if unit in (None, "bpm"):
        return value
    return None


def to_count(value: float, unit: str | None) -> float | None:
    """Return a plain count (steps, floors): the unit is only a label."""
    return value


_NORMALISERS: dict[str, Callable[[float, str | None], float | None]] = {
    CONF_SLEEP: to_minutes,
    CONF_DEEP: to_minutes,
    CONF_REM: to_minutes,
    CONF_EXERCISE: to_minutes,
    CONF_RHR: to_bpm,
    CONF_HRV: to_milliseconds,
    CONF_SPO2: to_percent,
    CONF_WEIGHT: to_kg,
    CONF_LEAN: to_kg,
    CONF_BODY_FAT: to_percent,
    CONF_STEPS: to_count,
    CONF_FLIGHTS: to_count,
    CONF_DISTANCE: to_km,
    CONF_ACTIVE_ENERGY: to_kcal,
    CONF_SYSTOLIC: to_mmhg,
    CONF_AWAKE: to_minutes,
    CONF_CORE: to_minutes,
    CONF_RESPIRATORY: to_count,
    CONF_HEART_RATE: to_bpm,
    CONF_WALKING_HR: to_bpm,
    CONF_VO2: to_count,
    CONF_SCALE: to_kg,
    CONF_DIASTOLIC: to_mmhg,
}

# Statistics unit class and target unit per key, so rolling averages are
# returned in the same unit as the live value.
STATISTICS_UNITS: dict[str, dict[str, str]] = {
    CONF_SLEEP: {"duration": "min"},
    CONF_DEEP: {"duration": "min"},
    CONF_REM: {"duration": "min"},
    CONF_EXERCISE: {"duration": "min"},
    CONF_HRV: {"duration": "ms"},
    CONF_WEIGHT: {"mass": "kg"},
    CONF_LEAN: {"mass": "kg"},
    CONF_DISTANCE: {"distance": "km"},
    CONF_SYSTOLIC: {"pressure": "mmHg"},
    CONF_AWAKE: {"duration": "min"},
    CONF_CORE: {"duration": "min"},
    CONF_SCALE: {"mass": "kg"},
    CONF_DIASTOLIC: {"pressure": "mmHg"},
}


def normalise(key: str, value: float, unit: str | None) -> float | None:
    """Return ``value`` converted for sensor ``key``, or None if the unit is unknown."""
    converter = _NORMALISERS.get(key)
    if converter is None:
        return value
    result = converter(value, unit)
    if result is None:
        _LOGGER.debug("Unrecognised unit %r for %s, skipping the value", unit, key)
    return result
