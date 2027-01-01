"""Turns a country file of dayoffpilot.com into events. No Home Assistant imports, so it can be tested alone."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta
from typing import Any


@dataclass(frozen=True, order=True)
class Span:
    """Days off in a row. `end` is the day after the last one, as calendars count."""

    start: date
    end: date
    name: str


def name_in(names: dict[str, str], language: str) -> str:
    """The name in a language, else in English, else in any."""
    return names.get(language) or names.get("en") or next(iter(names.values()))


def public_holidays(country: dict[str, Any], region: str | None, language: str) -> list[Span]:
    """Public holidays of a region, or the nationwide ones."""
    covered = {str(year) for year in country["years"]}
    spans = set()
    for year, holidays in country["holidays"].items():
        if year not in covered:
            continue
        for holiday in holidays:
            if "regions" in holiday and region not in holiday["regions"]:
                continue
            day = date.fromisoformat(holiday["date"])
            spans.add(Span(day, day + timedelta(days=1), name_in(holiday["name"], language)))
    return sorted(spans)


def school_holidays(country: dict[str, Any], region: str, language: str) -> list[Span]:
    """Published school breaks of a region. Breaks nobody has published yet are left out."""
    school = country["school"]
    spans = set()
    for regions in school["years"].values():
        for item in regions.get(region, []):
            for part in item["spans"] or []:
                spans.add(
                    Span(
                        date.fromisoformat(part["from"]),
                        date.fromisoformat(part["to"]) + timedelta(days=1),
                        name_in(school["periods"][item["period"]], language),
                    )
                )
    return sorted(spans)


def current_or_next(spans: list[Span], today: date) -> Span | None:
    """The break going on today, else the next one."""
    return next((span for span in spans if span.end > today), None)


def between(spans: list[Span], start: date, end: date) -> list[Span]:
    """Breaks that touch the days from start up to, but not including, end."""
    return [span for span in spans if span.start < end and span.end > start]
