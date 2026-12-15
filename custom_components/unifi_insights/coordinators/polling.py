# Copyright 2026 UniFi Insights contributors
"""Connection-aware poll intervals and adaptive backoff for coordinators (#558)."""

from __future__ import annotations

import math
from contextvars import ContextVar
from dataclasses import dataclass
from datetime import timedelta
from http import HTTPStatus
from typing import TYPE_CHECKING

from unifi_official_api import (
    UniFiAuthenticationError,
    UniFiRateLimitError,
    UniFiResponseError,
    UniFiTimeoutError,
)

from custom_components.unifi_insights.const import (
    CONF_CONNECTION_TYPE,
    CONNECTION_TYPE_REMOTE,
    POLL_BACKOFF_FAILURE_THRESHOLD,
    POLL_BACKOFF_MAX_INTERVAL,
    POLL_BACKOFF_RECOVERY_THRESHOLD,
)

if TYPE_CHECKING:
    from homeassistant.config_entries import ConfigEntry


def base_poll_interval(
    entry: ConfigEntry,
    *,
    local_interval: timedelta,
    remote_interval: timedelta,
) -> timedelta:
    """Return the connection-type-aware base poll interval for a config entry."""
    if entry.data.get(CONF_CONNECTION_TYPE) == CONNECTION_TYPE_REMOTE:
        return remote_interval
    return local_interval


def is_backoff_eligible_error(err: Exception) -> bool:
    """Return True for HTTP 408, transport timeout, or HTTP 429 errors."""
    if isinstance(err, UniFiAuthenticationError):
        return False
    if isinstance(err, (UniFiTimeoutError, UniFiRateLimitError)):
        return True
    if isinstance(err, UniFiResponseError):
        return err.status_code in (
            HTTPStatus.REQUEST_TIMEOUT,
            HTTPStatus.TOO_MANY_REQUESTS,
        )
    return False


def extract_retry_after_seconds(err: Exception) -> float | None:
    """Return a positive finite Retry-After delay in seconds from an error, if any."""
    retry_after = getattr(err, "retry_after", None)
    if (
        isinstance(retry_after, (int, float))
        and not isinstance(retry_after, bool)
        and math.isfinite(retry_after)
        and retry_after > 0
    ):
        return float(retry_after)
    return None


@dataclass
class PollOutcome:
    """Track absorbed fetch errors in one coordinator poll or reconcile cycle."""

    backoff_error: Exception | None = None
    had_error: bool = False

    def note_error(self, err: Exception) -> None:
        """Record an absorbed error, capturing the first backoff-eligible one."""
        self.had_error = True
        if self.backoff_error is None and is_backoff_eligible_error(err):
            self.backoff_error = err


ACTIVE_POLL_OUTCOME: ContextVar[PollOutcome | None] = ContextVar(
    "unifi_insights_active_poll_outcome",
    default=None,
)


class AdaptivePollBackoff:
    """Track consecutive timeout/rate-limit failures and lengthen poll intervals."""

    def __init__(
        self,
        base_interval: timedelta,
        *,
        failure_threshold: int = POLL_BACKOFF_FAILURE_THRESHOLD,
        recovery_threshold: int = POLL_BACKOFF_RECOVERY_THRESHOLD,
        max_interval: timedelta = POLL_BACKOFF_MAX_INTERVAL,
    ) -> None:
        """Initialize the adaptive backoff state machine."""
        self.base_interval = base_interval
        self.failure_threshold = failure_threshold
        self.recovery_threshold = recovery_threshold
        self.max_interval = max(max_interval, base_interval)
        self.current_interval = base_interval
        self.consecutive_failures = 0
        self.consecutive_successes = 0

    @property
    def is_backed_off(self) -> bool:
        """Return True when the active interval is lengthened above the base."""
        return self.current_interval > self.base_interval

    def record_failure(self, err: Exception) -> timedelta | None:
        """
        Record a poll failure and return the new interval when changed.

        Only HTTP 408, transport timeout, and HTTP 429 failures trigger backoff.
        Any failure interrupts a pending recovery streak.
        """
        self.consecutive_successes = 0
        if not is_backoff_eligible_error(err):
            return None

        self.consecutive_failures += 1
        if self.consecutive_failures < self.failure_threshold:
            return None

        next_interval = min(self.current_interval * 2, self.max_interval)
        retry_after = extract_retry_after_seconds(err)
        if retry_after is not None:
            next_interval = min(
                max(next_interval, timedelta(seconds=retry_after)),
                self.max_interval,
            )

        if next_interval == self.current_interval:
            return None
        self.current_interval = next_interval
        return next_interval

    def record_success(self) -> timedelta | None:
        """Record a successful poll and return the base interval upon recovery."""
        self.consecutive_failures = 0
        if not self.is_backed_off:
            self.consecutive_successes = 0
            return None

        self.consecutive_successes += 1
        if self.consecutive_successes >= self.recovery_threshold:
            self.current_interval = self.base_interval
            self.consecutive_successes = 0
            return self.base_interval
        return None
