"""Weather/irradiance clients for Solcast Solar Enhanced."""

from __future__ import annotations

import asyncio
import logging
from datetime import UTC, datetime
from http import HTTPStatus
from typing import TYPE_CHECKING, Any

import aiohttp

from .const import OPENMETEO_ARCHIVE_URL, OPENMETEO_FORECAST_URL, OPENMETEO_PAST_DAYS, OPENMETEO_RETRY_DELAY_S, OWM_URL

if TYPE_CHECKING:
    from collections.abc import Sequence

_LOGGER = logging.getLogger(__name__)

# Open-Meteo variable name -> our internal key. shortwave_radiation is GHI.
_OPENMETEO_VARS = {
    "shortwave_radiation": "ghi",
    "direct_normal_irradiance": "dni",
    "diffuse_radiation": "dhi",
    "cloud_cover": "clouds",
    "temperature_2m": "temp",
}


class OWMAuthError(Exception):
    """OpenWeatherMap rejected the API key."""


class OWMConnectionError(Exception):
    """OpenWeatherMap could not be reached, or replied unusably."""


class OWMClient:
    """Thin async OWM current-weather client."""

    def __init__(
        self,
        api_key: str,
        latitude: float,
        longitude: float,
        session: aiohttp.ClientSession | None = None,
    ) -> None:
        """Store credentials/location and the optional shared aiohttp session."""
        self._api_key = api_key
        self._lat = latitude
        self._lon = longitude
        # Prefer Home Assistant's shared session (passed in) to avoid building a
        # new TCP/TLS connector on every 30-min fetch. Falls back to an owned
        # session when used standalone (e.g. the tuning CLI / tests).
        #
        # Under Home Assistant that fallback never fires: every call site injects
        # `async_get_clientsession(hass)` (the coordinator and the config flow's
        # connection test), per the quality scale's `inject-websession` rule. The
        # owned-session branches below exist solely so this module stays usable
        # outside HA, where there is no shared session to borrow — do not read
        # them as the integration opening its own connections.
        self._session = session

    async def async_fetch(self) -> dict[str, Any]:
        """Fetch current weather. Returns dict with temp, clouds, description."""
        params = {
            "lat": self._lat,
            "lon": self._lon,
            "appid": self._api_key,
            "units": "metric",
        }
        try:
            if self._session is not None:
                data = await self._get(self._session, params)
            else:
                async with aiohttp.ClientSession() as session:
                    data = await self._get(session, params)
            # Missing temp/clouds in a "successful" response are treated as
            # *unknown* (None), not 0. 0 is a real, valid reading (clear sky / 0°C)
            # that the clear-sky filters trust; coercing an absent value to 0 would
            # inject a false clear-sky record. None is the fail-safe sentinel —
            # downstream treats it as overcast/unknown and excludes it.
            temp_raw = data.get("main", {}).get("temp")
            clouds_raw = data.get("clouds", {}).get("all")
            return {
                "temp": float(temp_raw) if temp_raw is not None else None,
                "clouds": int(clouds_raw) if clouds_raw is not None else None,
                "description": str(data.get("weather", [{}])[0].get("description", "")),
            }
        except Exception as exc:  # noqa: BLE001
            # aiohttp errors embed the request URL, which carries the API key in
            # its `appid` query param — redact it so the key never reaches the log.
            detail = str(exc)
            if self._api_key:
                detail = detail.replace(self._api_key, "***")
            _LOGGER.warning("OWM fetch failed: %s: %s", type(exc).__name__, detail)
            # Unknown weather → None (fail-safe): the record is excluded from
            # tuning/dampening rather than trusted as a false clear-sky reading.
            return {"temp": None, "clouds": None, "description": "unavailable"}

    async def async_validate(self) -> None:
        """Probe the API with the configured key, for the config flow's connection test.

        Unlike :meth:`async_fetch` — which is deliberately fail-safe and never raises,
        because a transient outage must not abort a collection cycle — this reports
        the failure, so setup can refuse a key that will never work.

        Raises:
            OWMAuthError: If the key was rejected (HTTP 401/403).
            OWMConnectionError: If the service was unreachable, timed out, or
                answered with any other error.
        """
        params = {
            "lat": self._lat,
            "lon": self._lon,
            "appid": self._api_key,
            "units": "metric",
        }
        try:
            if self._session is not None:
                await self._get(self._session, params)
            else:
                async with aiohttp.ClientSession() as session:
                    await self._get(session, params)
        except aiohttp.ClientResponseError as exc:
            if exc.status in (HTTPStatus.UNAUTHORIZED, HTTPStatus.FORBIDDEN):
                raise OWMAuthError from exc
            raise OWMConnectionError from exc
        except (aiohttp.ClientError, TimeoutError, ValueError) as exc:
            raise OWMConnectionError from exc

    @staticmethod
    async def _get(session: aiohttp.ClientSession, params: dict[str, Any]) -> dict[str, Any]:
        """Issue the GET and return parsed JSON (15s total timeout)."""
        async with session.get(OWM_URL, params=params, timeout=aiohttp.ClientTimeout(total=15)) as resp:
            resp.raise_for_status()
            data: dict[str, Any] = await resp.json()
            return data


class OpenMeteoClient:
    """Thin async Open-Meteo client for plane-of-array irradiance components.

    Keyless. ``async_get_interval`` reads the 15-minute forecast series (which spans
    the recent past) and returns the **half-hour mean** over a collection period —
    averaging the two preceding-mean samples that tile it — to match ``pv_actual``
    (itself a half-hour average). ``async_get_archive`` pulls a bulk hourly history
    for the one-pass backfill tool. Missing values come back as ``None`` (fail-safe),
    matching :class:`OWMClient`.
    """

    # A half-hour boundary must land within half a 15-min step of a real sample for
    # that sub-interval to count; a wider gap means the API didn't cover it (skip).
    _SAMPLE_TOLERANCE_S = 450

    def __init__(
        self,
        latitude: float,
        longitude: float,
        session: aiohttp.ClientSession | None = None,
    ) -> None:
        """Store location and the optional shared aiohttp session."""
        self._lat = latitude
        self._lon = longitude
        # As on OWMClient: Home Assistant always injects its shared session
        # (`inject-websession`), so the owned-session branch in `_fetch` is only
        # reached by the standalone tools, which have none to borrow.
        self._session = session

    async def async_get_interval(self, period_end_epoch: int) -> dict[str, Any]:
        """Half-hour-mean irradiance/weather for the period ending at ``period_end_epoch`` (UTC).

        Open-Meteo ``minutely_15`` radiation is a **preceding-15-minute mean** (the
        timestamp marks the *end* of its interval — confirmed against the docs and
        live data), so the half-hour ``[period_end − 30 min, period_end)`` is tiled
        exactly by the two samples timestamped at ``period_end − 15 min`` and
        ``period_end``. Averaging them yields a true half-hour mean that matches
        ``pv_actual`` (also a half-hour average), rather than a single point sample
        that represents only one 15-minute half of the period.

        Whichever of the two samples are present within tolerance are averaged; a
        value is ``None`` when neither is (fail-safe).
        """
        return (await self.async_get_intervals([period_end_epoch]))[period_end_epoch]

    async def async_get_intervals(self, period_end_epochs: Sequence[int]) -> dict[int, dict[str, Any]]:
        """Half-hour means for several periods, from one request.

        The series covers ``OPENMETEO_PAST_DAYS`` back, so a slot whose own fetch failed
        can be filled on a later cycle at no extra cost. Each period is reduced exactly
        as :meth:`async_get_interval` describes. A failed request gives every period the
        all-``None`` fail-safe; a period the series does not reach gets it alone.

        Args:
            period_end_epochs: Slot ends (UTC epoch seconds) to reduce.

        Returns:
            One dict per requested epoch, keyed by that epoch.
        """
        params = {
            "latitude": self._lat,
            "longitude": self._lon,
            "minutely_15": ",".join(_OPENMETEO_VARS),
            "past_days": OPENMETEO_PAST_DAYS,
            "forecast_days": 1,
            "timezone": "UTC",
        }
        try:
            data = await self._fetch_with_retry(params)
            series = data.get("minutely_15", {})
            times = series.get("time") or []
            epochs = [self._iso_to_epoch(t) for t in times]
            return {e: self._interval_mean(series, epochs, e) for e in period_end_epochs}
        except Exception as exc:  # noqa: BLE001
            _LOGGER.warning("Open-Meteo fetch failed: %s: %s", type(exc).__name__, exc)
            return {e: self._empty() for e in period_end_epochs}

    @classmethod
    def _interval_mean(cls, series: dict[str, Any], epochs: list[int], period_end_epoch: int) -> dict[str, Any]:
        """The half-hour mean of the two samples tiling the period, or the fail-safe."""
        # The two preceding-mean samples that tile the half-hour period.
        idxs: list[int] = []
        for target in (period_end_epoch - 900, period_end_epoch):
            i = cls._nearest_index(epochs, target)
            if i is not None and i not in idxs:
                idxs.append(i)
        if not idxs:
            return cls._empty()
        out: dict[str, Any] = {}
        for var, key in _OPENMETEO_VARS.items():
            col = series.get(var, [None] * len(epochs))
            vals = [v for v in (cls._num(col[i]) for i in idxs) if v is not None]
            out[key] = sum(vals) / len(vals) if vals else None
        return out

    async def _fetch_with_retry(self, params: dict[str, Any]) -> dict[str, Any]:
        """One forecast request, tried again once after a transient failure.

        A timeout, a connection error or a 5xx reply is retried after
        ``OPENMETEO_RETRY_DELAY_S``; anything else (a 4xx, bad JSON) fails at once,
        because the same request a few seconds later would fail the same way.
        """
        try:
            return await self._fetch(params)
        except (TimeoutError, aiohttp.ClientConnectionError, aiohttp.ClientResponseError) as exc:
            if isinstance(exc, aiohttp.ClientResponseError) and exc.status < HTTPStatus.INTERNAL_SERVER_ERROR:
                raise
            _LOGGER.debug("Open-Meteo request failed (%s); retrying once", type(exc).__name__)
        await asyncio.sleep(OPENMETEO_RETRY_DELAY_S)
        return await self._fetch(params)

    async def async_get_archive(self, start_date: str, end_date: str) -> list[dict[str, Any]]:
        """Bulk hourly history (``YYYY-MM-DD`` bounds, inclusive, UTC).

        Returns one dict per hour with ``epoch`` plus the irradiance/weather keys;
        used by the backfill tool (which interpolates these to each row midpoint).
        """
        params = {
            "latitude": self._lat,
            "longitude": self._lon,
            "hourly": ",".join(_OPENMETEO_VARS),
            "start_date": start_date,
            "end_date": end_date,
            "timezone": "UTC",
        }
        data = await self._fetch(params, archive=True)
        series = data.get("hourly", {})
        times = series.get("time") or []
        out: list[dict[str, Any]] = []
        for i, t in enumerate(times):
            row: dict[str, Any] = {"epoch": self._iso_to_epoch(t)}
            for var, key in _OPENMETEO_VARS.items():
                row[key] = self._num(series.get(var, [None] * len(times))[i])
            out.append(row)
        return out

    async def _fetch(self, params: dict[str, Any], archive: bool = False) -> dict[str, Any]:
        url = OPENMETEO_ARCHIVE_URL if archive else OPENMETEO_FORECAST_URL
        timeout = aiohttp.ClientTimeout(total=60 if archive else 15)
        if self._session is not None:
            async with self._session.get(url, params=params, timeout=timeout) as resp:
                resp.raise_for_status()
                data: dict[str, Any] = await resp.json()
                return data
        async with aiohttp.ClientSession() as session, session.get(url, params=params, timeout=timeout) as resp:
            resp.raise_for_status()
            fresh: dict[str, Any] = await resp.json()
            return fresh

    @classmethod
    def _nearest_index(cls, epochs: list[int], target: int) -> int | None:
        """Index of the sample nearest ``target``, or ``None`` if none is within tolerance."""
        best_i, best_gap = None, None
        for i, e in enumerate(epochs):
            gap = abs(e - target)
            if best_gap is None or gap < best_gap:
                best_i, best_gap = i, gap
        if best_gap is None or best_gap > cls._SAMPLE_TOLERANCE_S:
            return None
        return best_i

    @staticmethod
    def _iso_to_epoch(iso: str) -> int:
        """Open-Meteo timestamps are naive UTC (timezone=UTC requested)."""
        return int(datetime.fromisoformat(iso).replace(tzinfo=UTC).timestamp())

    @staticmethod
    def _num(value: Any) -> float | None:
        return float(value) if value is not None else None

    @staticmethod
    def _empty() -> dict[str, Any]:
        return dict.fromkeys(_OPENMETEO_VARS.values())
