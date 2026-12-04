"""Parse Open Electricity static power feeds."""
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from math import isfinite
import re
from typing import Any

from .freshness import MAX_TOTAL_AGE, max_age, parse_utc
from .fueltech import FUELTECHS

@dataclass(frozen=True)
class Series:
    start: datetime
    last: datetime
    interval: timedelta
    values: list[Any]

    def value_at(self, timestamp: datetime) -> float | None:
        index, remainder = divmod(timestamp - self.start, self.interval)
        if remainder or not 0 <= index < len(self.values):
            return None
        value = self.values[index]
        if type(value) in (int, float) and isfinite(value):
            return value
        return None


def _series(history: dict) -> Series:
    match = re.fullmatch(r"([1-9][0-9]*)([mh])", history["interval"])
    if not match:
        raise ValueError("Unsupported history interval")
    interval = timedelta(minutes=int(match[1]) * (60 if match[2] == "h" else 1))
    start, last = parse_utc(history["start"]), parse_utc(history["last"])
    values = history["data"]
    if not isinstance(values, list) or not values:
        raise ValueError("Empty or invalid history")
    if start + (len(values) - 1) * interval != last:
        raise ValueError("History timestamps and sample count disagree")
    return Series(start, last, interval, values)


def parse_feed(payload: Any, region: str, *, now: datetime | None = None) -> dict[str, Any]:
    """Return the latest measurements and time-aligned generation totals."""
    if not isinstance(payload, dict) or not isinstance(payload.get("data"), list):
        raise ValueError("Invalid static feed response")
    network, code = {
        "nem": ("nem", "nem"), "au": ("au", "au"), "wa": ("wem", "wem"),
    }.get(region, ("nem", f"{region}1"))
    if (str(payload.get("network")).lower(), str(payload.get("code")).lower()) != (network, code):
        raise ValueError("Response is for a different network or region")
    try:
        published = parse_utc(payload["created_at"])
    except (KeyError, TypeError, ValueError) as err:
        raise ValueError("Invalid feed publication time") from err

    now = now if now is not None else datetime.now(UTC)
    cutoff = min(published, now)
    prefix = f"au.{network}" + (f".{code}" if code != network else "")
    identities = {
        f"{prefix}.demand": ("demand", "power", "MW"),
        f"{prefix}.curtailment.solar.utility": ("curtailment_solar_utility", "power", "MW"),
        f"{prefix}.curtailment.wind": ("curtailment_wind", "power", "MW"),
        f"{prefix}.price": ("price", "price", "AUD/MWh"),
        f"{prefix}.temperature": ("temperature", "temperature", "C"),
    }
    identities.update({
        f"{prefix}.fuel_tech.{fuel}.power": (fuel, "power", "MW") for fuel in FUELTECHS
    })
    series: dict[str, Series | None] = {}
    issues = {}
    for row in payload["data"]:
        if not isinstance(row, dict) or not isinstance(row.get("id"), str):
            continue
        identity = identities.get(row["id"].lower())
        if identity is None:
            continue
        key, metric, unit = identity
        if key in series:
            series[key] = None
            issues[key] = "Duplicate series"
            continue
        try:
            if row.get("type") != metric or row.get("units") != unit:
                raise ValueError("Unexpected metric or unit")
            series[key] = _series(row["history"])
        except (KeyError, TypeError, ValueError, OverflowError) as err:
            series[key] = None
            issues[key] = str(err)

    if not any(history is not None for history in series.values()):
        raise ValueError("Feed has no usable measurement series")

    values: dict[str, Any] = {}
    timestamps: dict[str, str] = {}
    ages: dict[str, int] = {}

    def publish(key: str, value: float, timestamp: datetime) -> None:
        values[key] = round(value, 2)
        timestamps[key] = timestamp.isoformat()
        ages[key] = int((now - timestamp).total_seconds())

    for key, history in series.items():
        if history is None:
            continue
        timestamp = min(history.last, cutoff)
        timestamp -= (timestamp - history.start) % history.interval
        value = history.value_at(timestamp)
        age_limit = max_age(key, history.interval)
        if key == "temperature":
            while value is None and timestamp - history.interval >= max(
                history.start, now - age_limit
            ):
                timestamp -= history.interval
                value = history.value_at(timestamp)
        if timestamp >= history.start:
            ages[key] = int((now - timestamp).total_seconds())
        if timestamp >= history.start and now - timestamp > age_limit:
            issues[key] = "Stale reading"
            continue
        if value is None:
            issues[key] = "No usable reading"
            continue
        if key in {"exports", "battery_charging"}:
            value = -abs(value)
        elif key == "imports":
            value = abs(value)
        publish(key, value, timestamp)

    generation_keys = {
        key for key in series if key in FUELTECHS and FUELTECHS[key].generation
    }
    for key, category in (
        ("fossilfuel", "fossil"), ("renewables", "renewable"), ("generation", None)
    ):
        contributors = sorted(
            fuel for fuel in generation_keys
            if category is None or FUELTECHS[fuel].generation == category
        )
        if not contributors:
            if key == "generation":
                issues[key] = "No generation series in the feed"
            continue
        histories = [series[fuel] for fuel in contributors]
        aligned = _aligned_total(histories, cutoff, now - MAX_TOTAL_AGE)
        if aligned is None:
            issues[key] = "No recent common interval for contributing series"
            continue
        total, timestamp = aligned
        publish(key, total, timestamp)
        if key == "generation" and region != "wa":
            demand = series.get("demand")
            if demand is not None and now - timestamp <= max_age("demand", demand.interval):
                aligned_demand = demand.value_at(timestamp)
                if aligned_demand is not None:
                    publish("genvsdemand", total - aligned_demand, timestamp)

    return {
        **values,
        "last_update": published,
        "sample_times": timestamps,
        "sample_ages_seconds": ages,
        "sample_sources": dict.fromkeys(timestamps, "static"),
        "data_issues": issues,
    }


def _aligned_total(
    histories: list[Series | None], cutoff: datetime, earliest: datetime
) -> tuple[float, datetime] | None:
    if any(history is None for history in histories):
        return None
    valid = [history for history in histories if history is not None]
    anchor = max(valid, key=lambda history: history.interval)
    timestamp = min(cutoff, *(history.last for history in valid))
    timestamp -= (timestamp - anchor.start) % anchor.interval
    while timestamp >= max(earliest, *(history.start for history in valid)):
        samples = [history.value_at(timestamp) for history in valid]
        if all(sample is not None for sample in samples):
            return sum(sample for sample in samples if sample is not None), timestamp
        timestamp -= anchor.interval
    return None
