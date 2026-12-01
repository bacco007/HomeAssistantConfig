"""The spoken answers, in every language of `answers/`.

Spoken text differs from entity text: callsigns, sectors and heights must be
written to be heard. English is the fallback for any phrase or language that
is missing.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Final

from homeassistant.const import UnitOfLength, UnitOfSpeed

from .const import FEET_TO_METRES
from .coordinator import AircraftSummary
from .reference import designator_of
from .units import Units

DEFAULT_LANGUAGE: Final = "en"

ANSWERS: Final = Path(__file__).parent / "answers"


def _tables() -> dict[str, dict[str, Any]]:
    """Return each spoken language's file, translated on Weblate.

    A language counts once it can write a number: the separators the wrong way
    round turn a height into a different number, so without them it answers in
    English.
    """
    tables = {}
    for path in sorted(ANSWERS.glob("*.json")):
        table = json.loads(path.read_text("utf-8"))
        numbers = table.get("numbers", {})
        if numbers.get("thousands") and numbers.get("decimal"):
            tables[path.stem] = table
    return tables


_TABLES: Final = _tables()

# Which way to look, in words rather than in the letters an entity uses.
SECTORS: Final[dict[str, dict[str, str]]] = {
    code: table.get("sectors", {}) for code, table in _TABLES.items()
}
PHRASES: Final[dict[str, dict[str, str]]] = {
    code: table.get("phrases", {}) for code, table in _TABLES.items()
}
# In Dutch "3,700" reads as three point seven.
_THOUSANDS: Final = {code: t["numbers"]["thousands"] for code, t in _TABLES.items()}
_DECIMAL: Final = {code: t["numbers"]["decimal"] for code, t in _TABLES.items()}

# Letters are spaced so they are spelled, not read as a word.
_SPELL: Final = " "


def language_of(language: str | None) -> str:
    """Return which of our languages to answer in, by the part before the dash."""
    if language is None:
        return DEFAULT_LANGUAGE
    code = language.replace("_", "-").split("-", 1)[0].lower()
    return code if code in PHRASES else DEFAULT_LANGUAGE


def say(language: str, key: str, **values: object) -> str:
    """Return one phrase, filled in, in English where the language lacks it."""
    phrase = PHRASES[language].get(key) or PHRASES[DEFAULT_LANGUAGE][key]
    return phrase.format(**values)


def whole(value: float, language: str) -> str:
    """Return a whole number written the way the language writes it."""
    return f"{round(value):,}".replace(",", _THOUSANDS[language])


def rounded(value: float, language: str) -> str:
    """Return a number with one decimal, without a trailing nought."""
    text = f"{value:.1f}".rstrip("0").rstrip(".")
    return text.replace(".", _DECIMAL[language])


def name_of(summary: AircraftSummary, language: str) -> str:
    """Return what to call this aircraft out loud.

    An airline flight by airline and number; anything else spelled out.
    """
    flight = None if summary.flight is None else summary.flight.strip().upper()
    if flight:
        designator = designator_of(flight)
        if designator is not None and summary.airline is not None:
            return say(
                language,
                "flight_of",
                airline=summary.airline,
                number=flight[len(designator) :].lstrip("0") or flight,
            )
        return _SPELL.join(flight)
    if summary.registration is not None:
        return _SPELL.join(summary.registration.upper().replace("-", ""))
    if summary.hex:
        return _SPELL.join(summary.hex.upper())
    return say(language, "unknown_aircraft")


def altitude_of(summary: AircraftSummary, language: str, units: Units) -> str:
    """Return how high an aircraft is, in whole units of the right kind."""
    if summary.altitude is None:
        return say(language, "no_altitude")
    if units.altitude == UnitOfLength.FEET:
        # To the nearest five hundred feet and hundred metres. Nobody asking
        # out loud wants to hear that something is at 30,175 feet.
        return say(
            language, "feet", value=whole(round(summary.altitude / 500) * 500, language)
        )
    metres = summary.altitude * FEET_TO_METRES
    return say(language, "metres", value=whole(round(metres / 100) * 100, language))


def distance_of(metres: float, language: str, units: Units) -> str:
    """Return how far away something is, rounded to something sayable."""
    if units.distance == UnitOfLength.MILES:
        return say(language, "miles", value=rounded(metres / 1609.344, language))
    if units.distance == UnitOfLength.NAUTICAL_MILES:
        return say(language, "nautical_miles", value=rounded(metres / 1852, language))
    return say(language, "kilometres", value=rounded(metres / 1000, language))


def speed_of(knots: float, language: str, units: Units) -> str:
    """Return how fast something goes, to the nearest ten of its unit."""
    if units.speed == UnitOfSpeed.KNOTS:
        return say(language, "knots", value=whole(round(knots, -1), language))
    if units.speed == UnitOfSpeed.MILES_PER_HOUR:
        mph = knots * 1.150779
        return say(language, "miles_an_hour", value=whole(round(mph, -1), language))
    kmh = knots * 1.852
    return say(language, "kilometres_an_hour", value=whole(round(kmh, -1), language))


def sector_word(sector: str | None, language: str) -> str | None:
    """Return a compass sector as the word for it."""
    if sector is None:
        return None
    words = SECTORS.get(language, {})
    return words.get(sector) or SECTORS[DEFAULT_LANGUAGE].get(sector)


def ago_of(seconds: float, language: str) -> str:
    """Return how long ago something was, in whole minutes once it is one."""
    minutes = int(seconds // 60)
    if minutes < 1:
        return say(language, "just_now")
    if minutes == 1:
        return say(language, "a_minute_ago")
    return say(language, "minutes_ago", count=minutes)


def counted(count: int, language: str) -> str:
    """Return an aircraft count, with the words a count needs around it."""
    if count == 0:
        return say(language, "no_aircraft")
    if count == 1:
        return say(language, "one_aircraft")
    return say(language, "n_aircraft", count=count)
