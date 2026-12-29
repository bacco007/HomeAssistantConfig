"""Config flow for the Yahoo Finance integration."""

from datetime import timedelta
import re
from typing import Any

import probatio

from homeassistant import config_entries
from homeassistant.config_entries import ConfigSubentryFlow, SubentryFlowResult
from homeassistant.const import CONF_SCAN_INTERVAL
from homeassistant.data_entry_flow import FlowResult
from homeassistant.helpers import config_validation as cv, selector

from .const import (
    CONF_DECIMAL_PLACES,
    CONF_INCLUDE_DIVIDEND_VALUES,
    CONF_INCLUDE_FIFTY_DAY_VALUES,
    CONF_INCLUDE_FIFTY_TWO_WEEK_VALUES,
    CONF_INCLUDE_OVERNIGHT_VALUES,
    CONF_INCLUDE_POST_VALUES,
    CONF_INCLUDE_PRE_VALUES,
    CONF_INCLUDE_TWO_HUNDRED_DAY_VALUES,
    CONF_NO_UNIT,
    CONF_SHOW_CURRENCY_SYMBOL_AS_UNIT,
    CONF_SHOW_OFF_MARKET_VALUES,
    CONF_SHOW_TRENDING_ICON,
    CONF_SYMBOLS,
    CONF_TARGET_CURRENCY,
    CONFIG_ENTRY_VERSION,
    DEFAULT_CONF_DECIMAL_PLACES,
    DEFAULT_CONF_INCLUDE_DIVIDEND_VALUES,
    DEFAULT_CONF_INCLUDE_FIFTY_DAY_VALUES,
    DEFAULT_CONF_INCLUDE_FIFTY_TWO_WEEK_VALUES,
    DEFAULT_CONF_INCLUDE_OVERNIGHT_VALUES,
    DEFAULT_CONF_INCLUDE_POST_VALUES,
    DEFAULT_CONF_INCLUDE_PRE_VALUES,
    DEFAULT_CONF_INCLUDE_TWO_HUNDRED_DAY_VALUES,
    DEFAULT_CONF_SHOW_CURRENCY_SYMBOL_AS_UNIT,
    DEFAULT_CONF_SHOW_OFF_MARKET_VALUES,
    DEFAULT_CONF_SHOW_TRENDING_ICON,
    DEFAULT_SCAN_INTERVAL,
    DOMAIN,
    MANUAL_SCAN_INTERVAL,
    MINIMUM_SCAN_INTERVAL,
    SETTING_DEFAULTS,
    SUBENTRY_TYPE_SYMBOL,
    YAML_IMPORT_UNIQUE_ID,
)
from .issues import async_create_yaml_deprecated_issue
from .symbols import is_valid_symbol, symbol_subentries_data

CONF_SCAN_INTERVAL_MODE = "scan_interval_mode"
CONF_SYMBOL_SCAN_INTERVAL_MODE = "symbol_scan_interval_mode"

_SYMBOL_SEPARATORS = re.compile(r"[,\s]+")
# The currency conversion symbol is built as `<from><to>=X` from 3 letter codes.
_CURRENCY_FORMAT = re.compile(r"[A-Z]{3}")


class _FieldError(Exception):
    """Invalid value for a form field."""

    def __init__(self, field: str, error: str) -> None:
        """Remember the field and the error key to show."""
        super().__init__(error)
        self.field = field
        self.error = error


def _format_symbols(symbols: list[Any] | tuple[Any, ...] | str) -> str:
    """Format symbols for editing in a comma-separated text field."""
    if isinstance(symbols, str):
        return symbols

    formatted = []
    for symbol in symbols:
        if isinstance(symbol, str):
            formatted.append(symbol.upper())
        else:
            formatted.append(str(symbol["symbol"]).upper())
    return ", ".join(dict.fromkeys(formatted))


def _normalize_symbols(symbols: Any) -> list[Any]:
    """Normalize a symbol field or a YAML symbol list.

    Symbols are upper-cased and de-duplicated. Entries given as a dict (YAML
    symbols with per-symbol settings) keep their settings.
    """
    if isinstance(symbols, str):
        parsed_symbols = [
            symbol for symbol in _SYMBOL_SEPARATORS.split(symbols.strip()) if symbol
        ]
    else:
        parsed_symbols = list(symbols)

    normalized: list[Any] = []
    seen: set[str] = set()
    for parsed in parsed_symbols:
        if isinstance(parsed, dict):
            entry: Any = dict(parsed)
            symbol = str(entry["symbol"]).strip().upper()
            entry["symbol"] = symbol
        else:
            symbol = str(parsed).strip().upper()
            entry = symbol

        if not symbol or symbol in seen:
            continue
        seen.add(symbol)
        normalized.append(entry)
    return normalized


def _symbols_schema(default: str = "") -> probatio.Schema:
    """Build the initial symbols form schema."""
    return probatio.Schema({probatio.Required(CONF_SYMBOLS, default=default): str})


def _duration_selector_value(interval: Any) -> dict[str, int]:
    """Convert an interval value into a duration-selector default.

    The selector only shows the hours, minutes and seconds fields (days are
    disabled), so the total must be split across those fields. A value such as
    {"seconds": 21600} would be displayed as 0 hours and 0 minutes.
    """
    if isinstance(interval, (int, float)):
        interval = timedelta(seconds=interval)
    elif not isinstance(interval, timedelta):
        interval = cv.time_period(interval)
    hours, remainder = divmod(int(interval.total_seconds()), 3600)
    minutes, seconds = divmod(remainder, 60)
    return {"hours": hours, "minutes": minutes, "seconds": seconds}


def _duration_selector_field(
    interval: Any,
) -> dict[probatio.Optional, selector.DurationSelector]:
    """Build an optional hours, minutes and seconds duration selector field.

    Seconds are enabled because the minimum scan interval is 30 seconds and
    intervals imported from YAML can be shorter than a minute.
    """
    return {
        probatio.Optional(
            CONF_SCAN_INTERVAL,
            default=_duration_selector_value(interval),
        ): selector.DurationSelector(
            selector.DurationSelectorConfig(
                enable_day=False,
                enable_second=True,
                allow_negative=False,
            )
        )
    }


def _scan_interval_seconds(interval: Any) -> int:
    """Parse an interval and enforce the minimum supported duration."""
    parsed_interval = cv.time_period(interval)
    if parsed_interval < MINIMUM_SCAN_INTERVAL:
        raise probatio.Invalid(
            f"Scan interval should be at least {MINIMUM_SCAN_INTERVAL.total_seconds()} seconds"
        )
    return int(parsed_interval.total_seconds())


def _global_options_schema(defaults: dict[str, Any]) -> probatio.Schema:
    """Build the integration-wide options schema."""
    interval = defaults.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL)
    manual_interval = interval == MANUAL_SCAN_INTERVAL
    if manual_interval:
        interval = DEFAULT_SCAN_INTERVAL

    return probatio.Schema(
        {
            probatio.Optional(
                CONF_SCAN_INTERVAL_MODE,
                default="manual" if manual_interval else "interval",
            ): probatio.In(
                {"interval": "Use scan interval", "manual": "Manual updates"}
            )
        }
        | _duration_selector_field(interval)
        | {
            probatio.Optional(
                CONF_DECIMAL_PLACES,
                default=defaults.get(CONF_DECIMAL_PLACES, DEFAULT_CONF_DECIMAL_PLACES),
            ): probatio.All(probatio.Coerce(int), probatio.Range(min=-1)),
            probatio.Optional(
                CONF_INCLUDE_DIVIDEND_VALUES,
                default=defaults.get(
                    CONF_INCLUDE_DIVIDEND_VALUES,
                    DEFAULT_CONF_INCLUDE_DIVIDEND_VALUES,
                ),
            ): cv.boolean,
            probatio.Optional(
                CONF_INCLUDE_FIFTY_DAY_VALUES,
                default=defaults.get(
                    CONF_INCLUDE_FIFTY_DAY_VALUES,
                    DEFAULT_CONF_INCLUDE_FIFTY_DAY_VALUES,
                ),
            ): cv.boolean,
            probatio.Optional(
                CONF_INCLUDE_FIFTY_TWO_WEEK_VALUES,
                default=defaults.get(
                    CONF_INCLUDE_FIFTY_TWO_WEEK_VALUES,
                    DEFAULT_CONF_INCLUDE_FIFTY_TWO_WEEK_VALUES,
                ),
            ): cv.boolean,
            probatio.Optional(
                CONF_INCLUDE_OVERNIGHT_VALUES,
                default=defaults.get(
                    CONF_INCLUDE_OVERNIGHT_VALUES,
                    DEFAULT_CONF_INCLUDE_OVERNIGHT_VALUES,
                ),
            ): cv.boolean,
            probatio.Optional(
                CONF_INCLUDE_POST_VALUES,
                default=defaults.get(
                    CONF_INCLUDE_POST_VALUES,
                    DEFAULT_CONF_INCLUDE_POST_VALUES,
                ),
            ): cv.boolean,
            probatio.Optional(
                CONF_INCLUDE_PRE_VALUES,
                default=defaults.get(
                    CONF_INCLUDE_PRE_VALUES,
                    DEFAULT_CONF_INCLUDE_PRE_VALUES,
                ),
            ): cv.boolean,
            probatio.Optional(
                CONF_INCLUDE_TWO_HUNDRED_DAY_VALUES,
                default=defaults.get(
                    CONF_INCLUDE_TWO_HUNDRED_DAY_VALUES,
                    DEFAULT_CONF_INCLUDE_TWO_HUNDRED_DAY_VALUES,
                ),
            ): cv.boolean,
            probatio.Optional(
                CONF_SHOW_TRENDING_ICON,
                default=defaults.get(
                    CONF_SHOW_TRENDING_ICON,
                    DEFAULT_CONF_SHOW_TRENDING_ICON,
                ),
            ): cv.boolean,
            probatio.Optional(
                CONF_SHOW_CURRENCY_SYMBOL_AS_UNIT,
                default=defaults.get(
                    CONF_SHOW_CURRENCY_SYMBOL_AS_UNIT,
                    DEFAULT_CONF_SHOW_CURRENCY_SYMBOL_AS_UNIT,
                ),
            ): cv.boolean,
            probatio.Optional(
                CONF_SHOW_OFF_MARKET_VALUES,
                default=defaults.get(
                    CONF_SHOW_OFF_MARKET_VALUES,
                    DEFAULT_CONF_SHOW_OFF_MARKET_VALUES,
                ),
            ): cv.boolean,
        }
    )


def _symbol_subentry_schema(
    defaults: dict[str, Any] | None = None,
    *,
    include_symbol: bool = True,
) -> probatio.Schema:
    """Build the symbol subentry schema.

    The symbol is only editable when adding. It is the identity of the entity and
    device, so changing it on an existing subentry would orphan them.
    """
    defaults = defaults or {}
    interval = defaults.get(CONF_SCAN_INTERVAL)
    interval_mode = (
        "global"
        if interval is None
        else "manual"
        if interval == MANUAL_SCAN_INTERVAL
        else "custom"
    )
    interval_default = (
        DEFAULT_SCAN_INTERVAL
        if interval is None or interval == MANUAL_SCAN_INTERVAL
        else interval
    )
    symbol_field: dict[Any, Any] = (
        {probatio.Required("symbol", default=defaults.get("symbol", "")): str}
        if include_symbol
        else {}
    )
    return probatio.Schema(
        symbol_field
        | {
            # Optional with a suggested value (not a default) so that the field can be
            # cleared: a cleared field is omitted from the input, whereas a default
            # would silently bring the old value back.
            probatio.Optional(
                CONF_TARGET_CURRENCY,
                description=(
                    {"suggested_value": defaults[CONF_TARGET_CURRENCY]}
                    if defaults.get(CONF_TARGET_CURRENCY)
                    else None
                ),
            ): str,
            probatio.Required(
                CONF_NO_UNIT,
                default=defaults.get(CONF_NO_UNIT, False),
            ): cv.boolean,
            probatio.Required(
                CONF_SYMBOL_SCAN_INTERVAL_MODE,
                default=interval_mode,
            ): probatio.In(
                {
                    "global": "Use global interval",
                    "custom": "Custom interval",
                    "manual": "Manual updates",
                }
            ),
        }
        | _duration_selector_field(interval_default)
    )


class YahooFinanceConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Yahoo Finance."""

    VERSION = CONFIG_ENTRY_VERSION

    @classmethod
    def async_get_supported_subentry_types(
        cls, config_entry: config_entries.ConfigEntry
    ) -> dict[str, type[ConfigSubentryFlow]]:
        """Return subentry types supported by this handler."""
        return {SUBENTRY_TYPE_SYMBOL: YahooFinanceSymbolSubentryFlow}

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Handle the initial step."""
        if user_input is not None:
            symbols = _normalize_symbols(user_input[CONF_SYMBOLS])
            if not symbols:
                return self.async_show_form(
                    step_id="user",
                    data_schema=_symbols_schema(),
                    errors={CONF_SYMBOLS: "required"},
                )
            if not all(is_valid_symbol(symbol) for symbol in symbols):
                return self.async_show_form(
                    step_id="user",
                    data_schema=_symbols_schema(_format_symbols(symbols)),
                    errors={CONF_SYMBOLS: "invalid_symbol"},
                )

            # Subentries are created together with the entry so that the first
            # setup already sees them.
            return self.async_create_entry(
                title="Yahoo Finance",
                data={},
                subentries=symbol_subentries_data(symbols),
            )

        return self.async_show_form(
            step_id="user",
            data_schema=_symbols_schema(),
        )

    async def async_step_import(self, import_config: dict[str, Any]) -> FlowResult:
        """Import legacy YAML configuration."""
        # Only a single entry is supported. Never import on top of an existing one.
        if self._async_current_entries():
            return self.async_abort(reason="already_configured")

        await self.async_set_unique_id(YAML_IMPORT_UNIQUE_ID)
        self._abort_if_unique_id_configured()

        symbols = import_config.get(CONF_SYMBOLS, [])
        normalized_symbols = _normalize_symbols(symbols)

        if not normalized_symbols:
            return self.async_abort(reason="missing_symbols")

        # `_normalize_symbols` already upper-cased the symbols and returned copies of
        # the per-symbol dicts, so only the intervals need converting for storage.
        for symbol in normalized_symbols:
            if isinstance(symbol, dict) and isinstance(
                symbol.get(CONF_SCAN_INTERVAL), timedelta
            ):
                symbol[CONF_SCAN_INTERVAL] = int(
                    symbol[CONF_SCAN_INTERVAL].total_seconds()
                )

        # Only keep settings that differ from the defaults. The YAML schema fills in
        # every default, and storing those would pin imported entries to today's
        # defaults while entries created from the UI follow future changes. Keys
        # that are not settings are dropped too: `symbols` live in subentries, and
        # the integration-wide `target_currency` was accepted but never used.
        data = {
            key: value
            for key, value in import_config.items()
            if key in SETTING_DEFAULTS and value != SETTING_DEFAULTS[key]
        }
        if isinstance(data.get(CONF_SCAN_INTERVAL), timedelta):
            data[CONF_SCAN_INTERVAL] = int(data[CONF_SCAN_INTERVAL].total_seconds())
        async_create_yaml_deprecated_issue(self.hass)
        return self.async_create_entry(
            title="Yahoo Finance",
            data=data,
            subentries=symbol_subentries_data(normalized_symbols),
        )

    @staticmethod
    def async_get_options_flow(
        config_entry: config_entries.ConfigEntry,
    ) -> YahooFinanceOptionsFlow:
        """Get the options flow for this handler."""
        return YahooFinanceOptionsFlow()


class YahooFinanceSymbolSubentryFlow(ConfigSubentryFlow):
    """Handle a Yahoo Finance symbol subentry."""

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> SubentryFlowResult:
        """Add a symbol subentry."""
        errors: dict[str, str] = {}
        if user_input is not None:
            symbol = user_input.pop("symbol").strip().upper()
            if not symbol:
                errors["symbol"] = "required"
            elif not is_valid_symbol(symbol):
                errors["symbol"] = "invalid_symbol"
            elif any(
                subentry.unique_id == symbol
                for subentry in self._get_entry().subentries.values()
            ):
                errors["symbol"] = "already_configured"
            else:
                try:
                    data = self._build_subentry_data(symbol, user_input)
                except _FieldError as err:
                    errors[err.field] = err.error
                except probatio.Invalid:
                    errors["base"] = "invalid_scan_interval"
                else:
                    return self.async_create_entry(
                        title=symbol,
                        data=data,
                        unique_id=symbol,
                    )

        return self.async_show_form(
            step_id="user",
            data_schema=_symbol_subentry_schema(),
            errors=errors,
        )

    async def async_step_reconfigure(
        self, user_input: dict[str, Any] | None = None
    ) -> SubentryFlowResult:
        """Reconfigure a symbol subentry. The symbol itself cannot be changed."""
        subentry = self._get_reconfigure_subentry()
        symbol = str(subentry.data.get("symbol") or subentry.title).strip().upper()
        defaults = dict(subentry.data)
        errors: dict[str, str] = {}

        if user_input is not None:
            try:
                data = self._build_subentry_data(symbol, user_input)
            except _FieldError as err:
                errors[err.field] = err.error
            except probatio.Invalid:
                errors["base"] = "invalid_scan_interval"
            else:
                return self.async_update_and_abort(
                    self._get_entry(),
                    subentry,
                    data=data,
                )

        return self.async_show_form(
            step_id="reconfigure",
            data_schema=_symbol_subentry_schema(defaults, include_symbol=False),
            description_placeholders={"symbol": symbol},
            errors=errors,
        )

    @staticmethod
    def _build_subentry_data(symbol: str, user_input: dict[str, Any]) -> dict[str, Any]:
        """Convert subentry form input to stored symbol configuration."""
        data: dict[str, Any] = {"symbol": symbol}
        currency = (user_input.get(CONF_TARGET_CURRENCY) or "").strip().upper()
        if currency:
            if not _CURRENCY_FORMAT.fullmatch(currency):
                raise _FieldError(CONF_TARGET_CURRENCY, "invalid_currency")
            data[CONF_TARGET_CURRENCY] = currency
        data[CONF_NO_UNIT] = user_input[CONF_NO_UNIT]

        interval_mode = user_input[CONF_SYMBOL_SCAN_INTERVAL_MODE]
        if interval_mode == "manual":
            data[CONF_SCAN_INTERVAL] = MANUAL_SCAN_INTERVAL
        elif interval_mode == "custom":
            data[CONF_SCAN_INTERVAL] = _scan_interval_seconds(
                user_input[CONF_SCAN_INTERVAL]
            )
        return data


class YahooFinanceOptionsFlow(config_entries.OptionsFlow):
    """Handle Yahoo Finance options.

    Only the integration-wide settings live here. Symbols are managed as symbol
    subentries so that there is a single place that adds, changes and removes them.
    """

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Edit integration-wide settings."""
        current = {**self.config_entry.data, **self.config_entry.options}

        if user_input is not None:
            updates = dict(user_input)
            interval_mode = updates.pop(CONF_SCAN_INTERVAL_MODE)
            try:
                updates[CONF_SCAN_INTERVAL] = (
                    MANUAL_SCAN_INTERVAL
                    if interval_mode == "manual"
                    else _scan_interval_seconds(updates[CONF_SCAN_INTERVAL])
                )
            except probatio.Invalid:
                return self.async_show_form(
                    step_id="init",
                    data_schema=_global_options_schema(current),
                    errors={CONF_SCAN_INTERVAL: "invalid_scan_interval"},
                )
            return self.async_create_entry(
                title="", data={**self.config_entry.options, **updates}
            )

        return self.async_show_form(
            step_id="init",
            data_schema=_global_options_schema(current),
        )
