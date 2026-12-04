"""Additional API data for regional NEM entries."""
from asyncio import gather
from datetime import timedelta
from math import isfinite

import aiohttp

from .parser import _utc

API_ROOT = "https://api.openelectricity.org.au/v4"


def parse_api_data(payload: dict, region: str, route: str) -> tuple[dict, dict]:
    """Extract timestamped measurements from an authenticated response."""
    if not isinstance(payload, dict) or payload.get("success") is not True:
        raise ValueError("API reported an unsuccessful response")
    datasets = payload.get("data")
    if not isinstance(datasets, list):
        raise ValueError("Missing API datasets")
    published = _utc(payload["created_at"])
    values, timestamps = {}, {}
    for dataset in datasets:
        if dataset.get("network_code") != "NEM":
            continue
        metric = dataset.get("metric")
        if route == "data":
            if metric != "power" or dataset.get("unit") != "MW":
                continue
            key = "api_battery_net_power"
        else:
            expected = {
                "price": "$/MWh", "demand": "MW",
                "flow_imports": "MW", "flow_exports": "MW",
            }
            if metric not in expected or dataset.get("unit") != expected[metric]:
                continue
            key = f"api_{metric}"
        for result in dataset["results"]:
            columns = result["columns"]
            if columns.get("region") != region:
                continue
            if route == "data" and columns.get("fueltech") != "battery":
                continue
            readings = {}
            for point in result["data"]:
                if not isinstance(point, list) or len(point) != 2:
                    continue
                stamp, value = point
                if type(value) not in (int, float) or not isfinite(value):
                    continue
                stamp = _utc(stamp)
                if stamp <= published:
                    readings[stamp] = value
            if not readings:
                continue
            latest = max(readings)
            if key not in timestamps or latest.isoformat() > timestamps[key]:
                value = readings[latest]
                if key == "api_flow_exports":
                    value = -abs(value)
                elif key == "api_flow_imports":
                    value = abs(value)
                values[key] = round(value, 2)
                timestamps[key] = latest.isoformat()
                if key == "api_price":
                    for statistic in ("min", "max"):
                        window_key = f"api_price_{statistic}_24h"
                        values.pop(window_key, None)
                        timestamps.pop(window_key, None)
                    if dataset.get("interval") == "5m":
                        window = [readings.get(latest - timedelta(minutes=5 * i)) for i in range(288)]
                        if all(value is not None for value in window):
                            for statistic, value in (("min", min(window)), ("max", max(window))):
                                window_key = f"api_price_{statistic}_24h"
                                values[window_key] = round(value, 2)
                                timestamps[window_key] = latest.isoformat()
    if "api_flow_imports" in timestamps and (
        timestamps["api_flow_imports"] == timestamps.get("api_flow_exports")
    ):
        values["api_net_export"] = round(-values["api_flow_exports"] - values["api_flow_imports"], 2)
        timestamps["api_net_export"] = timestamps["api_flow_imports"]
    if not values:
        raise ValueError("No usable API measurements")
    return values, timestamps


async def enrich(session, snapshot: dict, region: str, api_key: str | None) -> None:
    """Add independent route results while retaining the static snapshot on failures."""
    headers = {"Authorization": f"Bearer {api_key}"} if api_key else {}

    async def fetch(route, params):
        try:
            async with session.get(
                f"{API_ROOT}/{route}/network/NEM",
                params=[("network_region", region), *params],
                headers=headers,
                timeout=aiohttp.ClientTimeout(total=10),
                allow_redirects=False,
            ) as response:
                if response.status != 200:
                    return {}, {}, f"HTTP {response.status}"
                payload = await response.json()
            values, timestamps = parse_api_data(payload, region, route)
            return values, timestamps, None
        except (aiohttp.ClientError, TimeoutError):
            return {}, {}, "Request failed"
        except (AttributeError, KeyError, TypeError, ValueError, OverflowError):
            return {}, {}, "Invalid API response"

    production, market = await gather(
        fetch("data", [("metrics", "power"), ("secondary_grouping", "fueltech")]),
        fetch("market", [
            ("metrics", metric) for metric in ("price", "demand", "flow_imports", "flow_exports")
        ]),
    )
    for name, (values, timestamps, error) in zip(("production", "market"), (production, market)):
        snapshot.update(values)
        snapshot["sample_times"].update(timestamps)
        if error:
            snapshot["data_issues"][f"api_{name}"] = error
