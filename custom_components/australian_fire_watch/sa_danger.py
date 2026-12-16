"""District forecasts from the South Australian Country Fire Service."""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import Any

from .const import ADELAIDE_TZ
from .model import normalize_danger
from .parsers import (
    FeedParseError,
    _children,
    _descendants,
    _local,
    _parse_datetime,
    _safe_xml,
    _text,
)


def parse_sa_danger(payload: bytes | str) -> dict[str, Any]:
    """Validate the product separately from the incident snapshot."""
    root = _safe_xml(payload)
    issue = _parse_datetime(_text(root, "updated"))
    headers = _children(root, "header")
    if _local(root) != "product" or not issue or len(headers) != 1:
        raise FeedParseError("Expected a dated SA CFS district forecast")
    if any(
        _text(headers[0], key).casefold() != "true"
        for key in ("feedAvailable", "forecastActive")
    ):
        raise FeedParseError("SA CFS forecasts inactive or unavailable")
    districts: dict[str, Any] = {}
    for area in _descendants(root, "area"):
        if area.get("type") != "fire-district":
            continue
        name = area.get("description")
        if not name or name in districts:
            raise FeedParseError("Missing or duplicate SA district")
        days: dict[str, Any] = {}
        declarations: dict[str, dict[str | None, str]] = {}
        for period in _children(area, "forecast-period"):
            start = _parse_datetime(period.get("start-time-utc"))
            end = _parse_datetime(period.get("end-time-utc"))
            if not start or not end or end <= start:
                raise FeedParseError("Invalid SA forecast period")
            local = start.astimezone(ADELAIDE_TZ)
            if local.time() != datetime.min.time() or end != local + timedelta(days=1):
                raise FeedParseError("SA period does not cover one local day")
            date = local.date().isoformat()
            fields = {}
            for node in _children(period, "text"):
                key = node.get("type")
                if key in fields:
                    raise FeedParseError("Duplicate SA forecast value")
                fields[key] = (node.text or "").strip()
            # At local midnight CFS can publish the same Adelaide day at
            # indices 1 and 2. Only coalesce identical raw declarations.
            if date in declarations:
                if fields != declarations[date]:
                    raise FeedParseError("Conflicting SA forecasts for one date")
                continue
            declarations[date] = fields
            rating = normalize_danger(fields.get("fire_danger"))
            ban = {"true": True, "false": False}.get(
                fields.get("fire_ban", "").casefold()
            )
            fbi = fields.get("fbi", "")
            days[date] = {
                "rating": rating,
                "total_fire_ban": ban,
                "fbi": int(fbi) if fbi.isdecimal() else None,
            }
        if not days:
            raise FeedParseError("SA district has no dated forecast")
        districts[name] = days
    if not districts:
        raise FeedParseError("No SA fire districts")
    return {"issued_at": issue.isoformat(), "districts": districts}


def sa_danger_days(
    product: dict[str, Any] | None, district: str, now: datetime
) -> dict[str, Any]:
    """Use explicit Adelaide calendar dates and never infer a negative ban."""
    days = (product or {}).get("districts", {}).get(district, {})
    issued = (product or {}).get("issued_at")
    today = now.astimezone(ADELAIDE_TZ).date()
    # A multi-day forecast left on the server after an outage is not a
    # current declaration. Allow yesterday's product across local midnight.
    publication = _parse_datetime(issued)
    if publication is None or (
        today - publication.astimezone(ADELAIDE_TZ).date()
    ).days not in (0, 1):
        days = {}

    def day(offset: int) -> dict[str, Any]:
        date = (today + timedelta(days=offset)).isoformat()
        item = days.get(date, {})
        return {
            "date": date,
            "available": bool(item),
            "rating": item.get("rating", "Unknown"),
            "total_fire_ban": item.get("total_fire_ban"),
            "fbi": item.get("fbi"),
            "issued_at": issued,
            "rating_source": "SA CFS" if item else None,
            "fbi_source": "SA CFS" if item.get("fbi") is not None else None,
        }

    return {
        "district": district,
        "today": day(0),
        "tomorrow": day(1),
        "source_note": "SA CFS district forecast. Check CFS for current restrictions.",
    }
