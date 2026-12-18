"""ABC Emergency API Client.

This module provides an async HTTP client for the ABC Emergency API,
which aggregates emergency data from state and territory emergency services
across Australia.
"""

from __future__ import annotations

import json
import logging
from datetime import UTC, datetime, timedelta
from email.utils import parsedate_to_datetime
from math import ceil
from typing import TYPE_CHECKING, cast
from urllib.parse import urlencode

from aiohttp import ClientError, ClientResponseError, ClientTimeout
from homeassistant.util import dt as dt_util

from .const import (
    API_BASE_URL,
    USER_AGENT,
    EmergencyFeedResponse,
    EmergencySearchResponse,
)
from .exceptions import (
    ABCEmergencyAPIError,
    ABCEmergencyConnectionError,
    ABCEmergencyRateLimitError,
)

if TYPE_CHECKING:
    from aiohttp import ClientSession

_LOGGER = logging.getLogger(__name__)

# Default timeout for API requests (30 seconds)
DEFAULT_TIMEOUT = 30
_RATE_LIMIT_UNTIL: datetime | None = None


class ABCEmergencyClient:
    """Client for ABC Emergency API.

    This client provides methods to fetch emergency incident data from the
    ABC Emergency service, which aggregates data from state and territory
    emergency services across Australia.
    """

    def __init__(
        self,
        session: ClientSession,
        *,
        base_url: str = API_BASE_URL,
    ) -> None:
        """Initialize the client.

        Args:
            session: An aiohttp ClientSession for making HTTP requests.
            base_url: The base URL for the API. Defaults to the production URL.
        """
        self._session = session
        self._base_url = base_url.rstrip("/")
        self._cooldown_until: datetime | None = None

    @property
    def request_scope(self) -> tuple[ClientSession, str]:
        """Return what identifies this client's upstream: session and endpoint."""
        return (self._session, self._base_url)

    async def _async_request(
        self,
        endpoint: str,
        params: dict[str, str] | None = None,
    ) -> dict[str, object]:
        """Make an async request to the API.

        Args:
            endpoint: The API endpoint (e.g., "emergencySearch").
            params: Optional query parameters.

        Returns:
            The JSON response as a dictionary.

        Raises:
            ABCEmergencyConnectionError: If a connection error occurs.
            ABCEmergencyAPIError: If the API returns an error or invalid response.
        """
        global _RATE_LIMIT_UNTIL
        now = dt_util.utcnow()
        if _RATE_LIMIT_UNTIL is not None and now >= _RATE_LIMIT_UNTIL:
            _RATE_LIMIT_UNTIL = None
        deadlines = [deadline for deadline in (self._cooldown_until, _RATE_LIMIT_UNTIL) if deadline]
        cooldown_until = max(deadlines, default=None)
        if cooldown_until is not None and cooldown_until > now:
            raise ABCEmergencyRateLimitError(
                "ABC Emergency rate-limit cooldown is active",
                str(max(1, ceil((cooldown_until - now).total_seconds()))),
            )
        url = f"{self._base_url}/{endpoint}"
        if params:
            url = f"{url}?{urlencode(params, safe='[]')}"

        headers = {
            "User-Agent": USER_AGENT,
            "Accept": "application/json",
        }

        _LOGGER.debug("Requesting ABC Emergency endpoint")

        try:
            async with self._session.get(
                url,
                headers=headers,
                timeout=ClientTimeout(total=DEFAULT_TIMEOUT),
            ) as response:
                response.raise_for_status()
                data: dict[str, object] = await response.json()
                _LOGGER.debug("Received successful ABC Emergency response")
                return data

        except TimeoutError as err:
            raise ABCEmergencyConnectionError("Timeout connecting to ABC Emergency API") from err

        except ClientResponseError as err:
            _LOGGER.debug("ABC Emergency API request failed: HTTP %s", err.status)
            if err.status == 429:
                retry_after = err.headers.get("Retry-After") if err.headers else None
                delay = self._retry_after_delay(retry_after, dt_util.utcnow())
                self._cooldown_until = dt_util.utcnow() + timedelta(seconds=delay)
                _RATE_LIMIT_UNTIL = max(
                    (
                        deadline
                        for deadline in (_RATE_LIMIT_UNTIL, self._cooldown_until)
                        if deadline
                    ),
                    default=self._cooldown_until,
                )
                raise ABCEmergencyRateLimitError(
                    "ABC Emergency rate limit reached", retry_after
                ) from err
            raise ABCEmergencyAPIError(f"HTTP error {err.status}", status=err.status) from err

        except ClientError as err:
            raise ABCEmergencyConnectionError("Connection error to ABC Emergency API") from err

        except json.JSONDecodeError as err:
            raise ABCEmergencyAPIError("Invalid JSON response from ABC Emergency API") from err

    @staticmethod
    def _retry_after_delay(value: str | None, now: datetime) -> int:
        """Parse Retry-After seconds or HTTP date; default to five minutes."""
        fallback = 300
        if value is None:
            return fallback
        value = value.strip(" \t")
        if value.isascii() and value.isdigit():
            # Six significant digits already exceed the one-day cap. Bound
            # conversion even when a long numeric field has leading zeros.
            seconds = int(value.lstrip("0")[:6] or "0")
        else:
            try:
                retry_at = parsedate_to_datetime(value)
                if retry_at.tzinfo is None:
                    retry_at = retry_at.replace(tzinfo=UTC)
                seconds = ceil((retry_at - now).total_seconds())
            except (TypeError, ValueError, OverflowError):
                return fallback
        return max(1, min(seconds, 86_400))

    async def async_get_emergencies_by_state(
        self,
        state: str,
    ) -> EmergencySearchResponse:
        """Fetch emergencies for a specific state.

        Args:
            state: The state code (e.g., "nsw", "vic", "qld").

        Returns:
            EmergencySearchResponse containing all emergencies in the state.

        Raises:
            ABCEmergencyConnectionError: If a connection error occurs.
            ABCEmergencyAPIError: If the API returns an error.
        """
        _LOGGER.debug("Fetching emergencies for configured state")

        result = await self._async_request(
            "emergencySearch",
            params={"state": state.lower()},
        )

        return cast(EmergencySearchResponse, result)

    async def async_get_emergencies_by_geohash(
        self,
        geohashes: list[str],
    ) -> EmergencySearchResponse:
        """Fetch emergencies for geohash locations.

        Geohashes provide location-based filtering. Common Australian prefixes:
        - r1, r3, r4, r5, r6, r7 - NSW regions
        - r65 - Sydney metropolitan area

        Args:
            geohashes: List of geohash prefixes to search.

        Returns:
            EmergencySearchResponse containing emergencies in the specified areas.

        Raises:
            ABCEmergencyConnectionError: If a connection error occurs.
            ABCEmergencyAPIError: If the API returns an error.
        """
        _LOGGER.debug("Fetching emergencies for configured geohash area")

        # Format geohashes as JSON array string
        geohash_param = json.dumps(geohashes)

        result = await self._async_request(
            "emergencySearch",
            params={"geohashes": geohash_param},
        )

        return cast(EmergencySearchResponse, result)

    async def async_get_all_emergencies(self) -> EmergencyFeedResponse:
        """Fetch all emergencies across Australia.

        This returns all active emergencies from the emergency feed,
        which is useful for getting a complete picture of current incidents.

        Returns:
            EmergencyFeedResponse containing all active emergencies.

        Raises:
            ABCEmergencyConnectionError: If a connection error occurs.
            ABCEmergencyAPIError: If the API returns an error.
        """
        _LOGGER.debug("Fetching all emergencies from feed")

        result = await self._async_request("emergencyFeed")

        return cast(EmergencyFeedResponse, result)
