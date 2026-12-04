"""Shared clock-based freshness rules for Open Electricity measurements."""
from datetime import UTC, datetime, timedelta

MAX_TOTAL_AGE = timedelta(minutes=30)
MAX_TEMPERATURE_AGE = timedelta(hours=1)
MAX_MARKET_AGE = timedelta(minutes=20)


def parse_utc(value: str) -> datetime:
    """Parse a source timestamp, preserving its explicit offset."""
    timestamp = datetime.fromisoformat(value)
    if timestamp.utcoffset() is None:
        raise ValueError("Missing timestamp offset")
    return timestamp.astimezone(UTC)


def max_age(key: str, interval: timedelta) -> timedelta:
    """Return the maximum sample age for a measurement."""
    if key == "temperature":
        return MAX_TEMPERATURE_AGE
    if key in {"price", "demand", "imports", "exports"} or key.startswith("api_"):
        return MAX_MARKET_AGE
    return max(MAX_TOTAL_AGE, 2 * interval)
