"""Helpers for turning stored symbol configuration into config subentries."""

from collections.abc import Container, Iterable
import re
from typing import Any

from homeassistant.config_entries import ConfigSubentryData

from .const import SUBENTRY_TYPE_SYMBOL

_INVALID_SYMBOL_CHARS = re.compile(r"[\s,&?#/%+;]")


def is_valid_symbol(symbol: str) -> bool:
    """Return whether a symbol is safe to join into the quote URL."""
    return bool(symbol) and _INVALID_SYMBOL_CHARS.search(symbol) is None


def symbol_subentries_data(
    symbols: Iterable[str | dict[str, Any]],
    exclude: Container[str] = (),
) -> list[ConfigSubentryData]:
    """Build symbol subentry definitions, upper-casing and de-duplicating symbols.

    `exclude` holds upper-cased symbols that already exist and must be skipped.
    """
    seen: set[str] = set()
    result: list[ConfigSubentryData] = []

    for value in symbols:
        if isinstance(value, dict):
            symbol = str(value["symbol"]).strip().upper()
            data = {k: v for k, v in value.items() if v is not None}
        else:
            symbol = str(value).strip().upper()
            data = {}

        if not symbol or symbol in seen or symbol in exclude:
            continue
        seen.add(symbol)

        data["symbol"] = symbol
        result.append(
            ConfigSubentryData(
                data=data,
                subentry_type=SUBENTRY_TYPE_SYMBOL,
                title=symbol,
                unique_id=symbol,
            )
        )

    return result
