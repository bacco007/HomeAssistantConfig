"""Pirate Weather forecast provider (Dark Sky-compatible API, free tier, API key required)."""

from __future__ import annotations

import logging
from datetime import datetime, timedelta
from typing import Any
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

import aiohttp

from .base import ForecastProvider, local_date_str, local_datetime_str, utc_datetime_str

_LOGGER = logging.getLogger(__name__)

_ICON_TO_WMO: dict[str, int] = {
    "clear-day": 0,
    "clear-night": 0,
    "partly-cloudy-day": 2,
    "partly-cloudy-night": 2,
    "cloudy": 3,
    "fog": 45,
    "wind": 1,
    "rain": 63,
    "sleet": 68,
    "snow": 73,
    "hail": 89,
    "thunderstorm": 95,
    "tornado": 99,
}


def _daily_precip_mm(day: dict, hourly_rates: dict, current_time: int | None, tz: ZoneInfo) -> float | None:
    """Return liquid-water equivalent over the forecast part of a local day."""
    amount = day.get("precipAccumulation")
    liquid = day.get("liquidAccumulation")
    if amount == 0 or (amount is not None and amount == liquid):
        return round(float(amount) * 10, 1)
    if day.get("snowAccumulation") == 0 and day.get("iceAccumulation") == 0 and liquid is not None:
        return round(float(liquid) * 10, 1)

    start = day.get("time")
    if start is None:
        return None
    local_start = datetime.fromtimestamp(start, tz)
    midnight = local_start.replace(hour=0, minute=0, second=0, microsecond=0) + timedelta(days=1)
    end = int(midnight.timestamp())
    first_hour = start + max(0, (current_time - start) // 3600) * 3600 if current_time is not None else start
    hours = range(first_hour, end, 3600)
    if hours and all(hourly_rates.get(hour) is not None for hour in hours):
        return round(sum(hourly_rates[hour] for hour in hours), 1)
    # A future daily mean rate represents a complete local day, including DST.
    if current_time is not None and current_time < start and day.get("precipIntensity") is not None:
        return round(float(day["precipIntensity"]) * ((end - start) / 3600), 1)
    return None


class PirateWeatherProvider(ForecastProvider):
    """Pirate Weather provider. Free tier available, API key required."""

    PROVIDER_ID = "pirate_weather"
    PROVIDER_NAME = "Pirate Weather"
    REQUIRES_API_KEY = True

    async def async_fetch(
        self,
        session: aiohttp.ClientSession,
        lat: float,
        lon: float,
        api_key: str | None = None,
    ) -> dict[str, Any]:
        if not api_key:
            raise ValueError("Pirate Weather requires an API key")

        url = f"https://api.pirateweather.net/forecast/{api_key}/{lat},{lon}?units=si&exclude=minutely,alerts,flags"
        async with session.get(url, timeout=aiohttp.ClientTimeout(total=20)) as resp:
            if resp.status == 403:
                raise ValueError("Pirate Weather: invalid or unauthorized API key")
            if resp.status == 429:
                raise ValueError("Pirate Weather: API rate limit exceeded")
            if resp.status != 200:
                # Not ClientResponseError: its message embeds the request URL,
                # which carries the API key, and would leak it into the logs.
                raise ValueError(f"Pirate Weather: HTTP {resp.status}")
            js = await resp.json(content_type=None)

        # Accumulated snow depth and liquid-water equivalent have different units.
        try:
            tz = ZoneInfo(js.get("timezone") or "UTC")
        except (ValueError, ZoneInfoNotFoundError):
            tz = ZoneInfo("UTC")
        hourly_rates = {
            row["time"]: row.get("precipIntensity") for row in js.get("hourly", {}).get("data", []) if "time" in row
        }
        current_time = (js.get("currently") or {}).get("time")

        # Daily
        daily_out: list[dict[str, Any]] = []
        for day in (js.get("daily", {}).get("data") or [])[:7]:
            dt = day.get("time", 0)
            date_str = local_date_str(dt)
            daily_out.append(
                {
                    "date": date_str,
                    "tmax_c": day.get("temperatureHigh"),
                    "tmin_c": day.get("temperatureLow"),
                    "precip_mm": _daily_precip_mm(day, hourly_rates, current_time, tz),
                    "wind_kmh": round(float(day["windSpeed"]) * 3.6, 1) if day.get("windSpeed") is not None else None,
                    "gust_kmh": round(float(day["windGust"]) * 3.6, 1) if day.get("windGust") is not None else None,
                    "weathercode": _ICON_TO_WMO.get(day.get("icon", "")),
                    "precip_prob": (
                        round(float(day["precipProbability"]) * 100)
                        if day.get("precipProbability") is not None
                        else None
                    ),
                }
            )

        # Hourly (up to 25 slots for full mid-hour 24h coverage)
        hourly_out: list[dict[str, Any]] = []
        for hour in (js.get("hourly", {}).get("data") or [])[:25]:
            dt = hour.get("time", 0)
            dt_str = local_datetime_str(dt)
            h_intensity = hour.get("precipIntensity")
            hourly_out.append(
                {
                    "datetime": dt_str,
                    "utc_datetime": utc_datetime_str(dt),
                    "temp_c": hour.get("temperature"),
                    "apparent_temp_c": hour.get("apparentTemperature"),
                    "dewpoint_c": hour.get("dewPoint"),
                    "precip_prob": (
                        round(float(hour["precipProbability"]) * 100)
                        if hour.get("precipProbability") is not None
                        else None
                    ),
                    "precip_mm": round(float(h_intensity), 2) if h_intensity is not None else None,
                    "weathercode": _ICON_TO_WMO.get(hour.get("icon", "")),
                    "wind_kmh": round(float(hour["windSpeed"]) * 3.6, 1) if hour.get("windSpeed") is not None else None,
                    "gust_kmh": round(float(hour["windGust"]) * 3.6, 1) if hour.get("windGust") is not None else None,
                    "humidity": (round(hour.get("humidity", 0) * 100, 1) if hour.get("humidity") is not None else None),
                    "cloud_cover": (
                        round(hour.get("cloudCover", 0) * 100, 1) if hour.get("cloudCover") is not None else None
                    ),
                }
            )

        return {"provider": self.PROVIDER_ID, "daily": daily_out, "hourly": hourly_out}
