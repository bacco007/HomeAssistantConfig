"""Exceptions for ABC Emergency integration."""

from __future__ import annotations

from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.update_coordinator import UpdateFailed


class PersonEntityNotFoundError(UpdateFailed):
    """The configured person entity does not exist at this refresh."""


class ABCEmergencyError(HomeAssistantError):
    """Base exception for ABC Emergency integration."""


class ABCEmergencyConnectionError(ABCEmergencyError):
    """Exception raised when connection to ABC Emergency API fails."""


class ABCEmergencyAPIError(ABCEmergencyError):
    """Exception raised when ABC Emergency API returns an error."""

    def __init__(self, message: str, *, status: int | None = None) -> None:
        """Store a safe message and optional HTTP status."""
        super().__init__(message)
        self.status = status


class ABCEmergencyRateLimitError(ABCEmergencyAPIError):
    """Exception raised when the API rate-limits requests."""

    def __init__(self, message: str, retry_after: str | None = None) -> None:
        """Store the server's optional Retry-After value."""
        super().__init__(message)
        self.retry_after = retry_after


class ABCEmergencyAuthError(ABCEmergencyError):
    """Exception raised for authentication errors (unexpected - API is public)."""
