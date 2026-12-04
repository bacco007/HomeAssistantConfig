"""Parse Open Electricity static power feeds."""
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from math import isfinite
import re
from typing import Any

FOSSIL = frozenset({
    "coal_black", "coal_brown", "distillate", "gas_ccgt", "gas_ocgt",
    "gas_recip", "gas_steam", "gas_wcmg",
})
RENEWABLE = frozenset({
    "bioenergy_biomass", "bioenergy_biogas", "hydro", "solar_utility",
    "solar_rooftop", "solar_thermal", "wind", "wind_offshore",
})
GENERATION = FOSSIL | RENEWABLE | {"nuclear"}
POWER = GENERATION | {
    "battery", "battery_charging", "battery_discharging", "pumps",
    "imports", "exports", "interconnector", "aggregator_vpp", "aggregator_dr",
}
MAX_TOTAL_LAG = timedelta(minutes=30)
MAX_TEMPERATURE_AGE = timedelta(hours=1)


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


def _utc(value: str) -> datetime:
    timestamp = datetime.fromisoformat(value)
    if timestamp.utcoffset() is None:
        raise ValueError("Missing timestamp offset")
    return timestamp.astimezone(UTC)


def _series(history: dict) -> Series:
    match = re.fullmatch(r"([1-9][0-9]*)([mh])", history["interval"])
    if not match:
        raise ValueError("Unsupported history interval")
    interval = timedelta(minutes=int(match[1]) * (60 if match[2] == "h" else 1))
    start, last = _utc(history["start"]), _utc(history["last"])
    values = history["data"]
    if not isinstance(values, list) or not values:
        raise ValueError("Empty or invalid history")
    if start + (len(values) - 1) * interval != last:
        raise ValueError("History timestamps and sample count disagree")
    return Series(start, last, interval, values)


def parse_feed(payload: Any, region: str) -> dict[str, Any]:
    """Return the latest measurements and time-aligned generation totals."""
    if not isinstance(payload, dict) or not isinstance(payload.get("data"), list):
        raise ValueError("Invalid static feed response")
    network, code = {
        "nem": ("nem", "nem"), "au": ("au", "au"), "wa": ("wem", "wem"),
    }.get(region, ("nem", f"{region}1"))
    if (str(payload.get("network")).lower(), str(payload.get("code")).lower()) != (network, code):
        raise ValueError("Response is for a different network or region")
    try:
        published = _utc(payload["created_at"])
    except (KeyError, TypeError, ValueError) as err:
        raise ValueError("Invalid feed publication time") from err

    prefix = f"au.{network}" + (f".{code}" if code != network else "")
    identities = {
        f"{prefix}.demand": ("demand", "power", "MW"),
        f"{prefix}.curtailment.solar.utility": ("curtailment_solar_utility", "power", "MW"),
        f"{prefix}.curtailment.wind": ("curtailment_wind", "power", "MW"),
        f"{prefix}.price": ("price", "price", "AUD/MWh"),
        f"{prefix}.temperature": ("temperature", "temperature", "C"),
    }
    identities.update({
        f"{prefix}.fuel_tech.{fuel}.power": (fuel, "power", "MW") for fuel in POWER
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

    values: dict[str, Any] = {}
    timestamps = {}
    for key, history in series.items():
        if history is None:
            continue
        timestamp = min(history.last, published)
        timestamp -= (timestamp - history.start) % history.interval
        value = history.value_at(timestamp)
        if key == "temperature":
            while value is None and timestamp - history.interval >= max(
                history.start, published - MAX_TEMPERATURE_AGE
            ):
                timestamp -= history.interval
                value = history.value_at(timestamp)
            if published - timestamp > MAX_TEMPERATURE_AGE:
                value = None
        if value is None:
            issues[key] = "No usable reading"
            continue
        if key in {"exports", "battery_charging"}:
            value = -abs(value)
        elif key == "imports":
            value = abs(value)
        values[key] = round(value, 2)
        timestamps[key] = timestamp.isoformat()

    if not values:
        raise ValueError("Feed has no usable readings")
    generation_keys = GENERATION & series.keys()
    if generation_keys and all(series[key] is not None for key in generation_keys):
        histories = {key: series[key] for key in sorted(generation_keys)}
        anchor = min(histories.values(), key=lambda history: history.last)
        timestamp = min(anchor.last, published)
        timestamp -= (timestamp - anchor.start) % anchor.interval
        while timestamp >= max(anchor.start, published - MAX_TOTAL_LAG):
            samples = {key: history.value_at(timestamp) for key, history in histories.items()}
            if all(value is not None for value in samples.values()):
                fossil = sum(samples[key] for key in samples if key in FOSSIL)
                renewables = sum(samples[key] for key in samples if key in RENEWABLE)
                generation = fossil + renewables + samples.get("nuclear", 0)
                values.update(
                    fossilfuel=round(fossil, 2), renewables=round(renewables, 2),
                    generation=round(generation, 2),
                )
                for key in ("fossilfuel", "renewables", "generation"):
                    timestamps[key] = timestamp.isoformat()
                demand = series.get("demand")
                if region != "wa" and demand is not None:
                    aligned_demand = demand.value_at(timestamp)
                    if aligned_demand is not None:
                        values["genvsdemand"] = round(generation - aligned_demand, 2)
                        timestamps["genvsdemand"] = timestamp.isoformat()
                break
            timestamp -= anchor.interval

    if "generation" not in values:
        issues["generation"] = "No recent common interval for generation series"
    return {**values, "last_update": published, "sample_times": timestamps, "data_issues": issues}
