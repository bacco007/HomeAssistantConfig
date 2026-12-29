"""Data classes for Yahoo finance component."""

from dataclasses import dataclass
from datetime import timedelta
from typing import Any

from homeassistant.const import CONF_SCAN_INTERVAL

from .const import CONF_NO_UNIT, CONF_TARGET_CURRENCY, DEFAULT_SCAN_INTERVAL


def scan_interval_key(scan_interval: str | timedelta) -> int | str:
    """Return a coordinator key for a scan interval."""
    if isinstance(scan_interval, str):
        return scan_interval
    return int(scan_interval.total_seconds())


def resolve_scan_interval(
    scan_interval: str | timedelta | float | None,
    global_scan_interval: str | timedelta | float | None,
) -> str | timedelta:
    """Return the effective scan interval of a symbol.

    A symbol without its own interval uses the integration-wide one. Intervals
    stored in seconds become a timedelta; `manual` is kept as is. Both the entry
    setup and the sensor platform use this, so a symbol always maps to the key of
    the coordinator that was created for it.
    """
    interval = global_scan_interval if scan_interval is None else scan_interval
    if interval is None:
        interval = DEFAULT_SCAN_INTERVAL
    if isinstance(interval, (int, float)):
        interval = timedelta(seconds=interval)
    return interval


class SymbolDefinition:
    """Symbol definition."""

    symbol: str
    target_currency: str | None = None
    scan_interval: str | timedelta | None = None
    no_unit: bool = False

    def __init__(self, symbol: str, **kwargs: Any) -> None:
        """Create a new symbol definition.

        ### Parameters
            symbol(str): The symbol
            **scan_interval (time_delta): The symbol scan interval
        """
        self.symbol = symbol

        if CONF_TARGET_CURRENCY in kwargs:
            self.target_currency = kwargs[CONF_TARGET_CURRENCY]
        if CONF_SCAN_INTERVAL in kwargs:
            self.scan_interval = kwargs[CONF_SCAN_INTERVAL]
        if CONF_NO_UNIT in kwargs:
            self.no_unit = kwargs[CONF_NO_UNIT]

    def __repr__(self) -> str:
        """Return the representation."""
        return (
            f"{self.symbol},{self.target_currency},{self.scan_interval},{self.no_unit}"
        )

    def __eq__(self, other: object) -> bool:
        """Return the comparison."""
        return (
            isinstance(other, SymbolDefinition)
            and self.symbol == other.symbol
            and self.target_currency == other.target_currency
            and self.scan_interval == other.scan_interval
            and self.no_unit == other.no_unit
        )

    def __hash__(self) -> int:
        """Make hashable."""
        return hash(
            (self.symbol, self.target_currency, self.scan_interval, self.no_unit)
        )


@dataclass
class ConsentData:
    """Class for data related to GDPR consent."""

    consent_content: str = ""
    """Consent verification content"""
    consent_post_url: str = ""
    """Url from consent check where data is to be submitted"""
    successful_consent_url: str = ""
    """Url to navigate to after successful consent"""
    need_consent: bool = False
    """Consent is needed"""
