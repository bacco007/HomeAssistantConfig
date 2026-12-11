"""Adds config flow for Armadarr."""

from __future__ import annotations

from typing import Any

import probatio
from homeassistant import config_entries
from homeassistant.core import callback
from homeassistant.helpers import selector
from homeassistant.helpers.httpx_client import get_async_client
from pyarr import (
    AsyncBazarr,
    AsyncDispatcharr,
    AsyncLidarr,
    AsyncProwlarr,
    AsyncRadarr,
    AsyncReadarr,
    AsyncSonarr,
    AsyncWhisparr,
    PyarrUnauthorizedError,
)

from .const import (
    APP_TYPES,
    AUTH_SCHEMES,
    CONF_API_KEY,
    CONF_APP_TYPE,
    CONF_AUTH_SCHEME,
    CONF_UPCOMING_DAYS,
    CONF_URL,
    CONF_VERIFY_SSL,
    CONF_WANTED_COUNT,
    DEFAULT_DISPATCHARR_AUTH_SCHEME,
    DEFAULT_UPCOMING_DAYS,
    DEFAULT_WANTED_COUNT,
    DOMAIN,
    LOGGER,
)

MEDIA_APPS = ["Sonarr", "Radarr", "Lidarr", "Readarr", "Whisparr"]

CLIENT_MAP: dict[str, type[Any]] = {
    "Sonarr": AsyncSonarr,
    "Radarr": AsyncRadarr,
    "Lidarr": AsyncLidarr,
    "Readarr": AsyncReadarr,
    "Prowlarr": AsyncProwlarr,
    "Bazarr": AsyncBazarr,
    "Dispatcharr": AsyncDispatcharr,
    "Whisparr": AsyncWhisparr,
}


def build_client(  # noqa: PLR0913
    app_type: str,
    url: str,
    api_key: str,
    session: Any,
    *,
    verify_ssl: bool = True,
    auth_scheme: str | None = None,
) -> Any:
    """Create a pyarr async client instance for the given ``app_type``."""
    client_cls = CLIENT_MAP.get(app_type)
    if client_cls is None:
        msg = f"Unsupported app type: {app_type}"
        raise ValueError(msg)

    kwargs: dict[str, Any] = {
        "host": url,
        "api_key": api_key,
        "session": session,
        "verify_ssl": verify_ssl,
    }
    if app_type == "Dispatcharr":
        kwargs["auth_scheme"] = auth_scheme or DEFAULT_DISPATCHARR_AUTH_SCHEME

    return client_cls(**kwargs)


class ArmadarrFlowHandler(config_entries.ConfigFlow, domain=DOMAIN):
    """Config flow for Armadarr."""

    VERSION = 1

    def __init__(self) -> None:
        """Initialize."""
        self._config: dict[str, Any] = {}

    async def async_step_user(
        self,
        user_input: dict[str, Any] | None = None,
    ) -> config_entries.ConfigFlowResult:
        """Handle a flow initialized by the user."""
        _errors: dict[str, str] = {}
        if user_input is not None:
            try:
                resolved_auth_scheme = await self._test_connection(
                    app_type=user_input[CONF_APP_TYPE],
                    url=user_input[CONF_URL],
                    api_key=user_input[CONF_API_KEY],
                    verify_ssl=user_input.get(CONF_VERIFY_SSL, True),
                )
            except PyarrUnauthorizedError as exception:
                LOGGER.error(exception)
                _errors["base"] = "auth"
            except Exception as exception:  # noqa: BLE001
                LOGGER.error(exception)
                _errors["base"] = "connection"
            else:
                self._config = dict(user_input)
                if resolved_auth_scheme is not None:
                    self._config[CONF_AUTH_SCHEME] = resolved_auth_scheme
                if user_input[CONF_APP_TYPE] in MEDIA_APPS:
                    return await self.async_step_options()

                return self._async_create_entry()

        return self.async_show_form(
            step_id="user",
            data_schema=probatio.Schema(
                {
                    probatio.Required(CONF_APP_TYPE): selector.SelectSelector(
                        selector.SelectSelectorConfig(
                            options=APP_TYPES,
                            mode=selector.SelectSelectorMode.DROPDOWN,
                        ),
                    ),
                    probatio.Required(CONF_URL): selector.TextSelector(
                        selector.TextSelectorConfig(
                            type=selector.TextSelectorType.URL,
                        ),
                    ),
                    probatio.Required(CONF_API_KEY): selector.TextSelector(
                        selector.TextSelectorConfig(
                            type=selector.TextSelectorType.PASSWORD,
                        ),
                    ),
                    probatio.Optional(
                        CONF_VERIFY_SSL, default=True
                    ): selector.BooleanSelector(),
                },
            ),
            errors=_errors,
        )

    async def async_step_options(
        self,
        user_input: dict[str, Any] | None = None,
    ) -> config_entries.ConfigFlowResult:
        """Handle options step."""
        if user_input is not None:
            self._config.update(user_input)
            return self._async_create_entry()

        return self.async_show_form(
            step_id="options",
            data_schema=probatio.Schema(
                {
                    probatio.Optional(
                        CONF_UPCOMING_DAYS, default=DEFAULT_UPCOMING_DAYS
                    ): selector.NumberSelector(
                        selector.NumberSelectorConfig(
                            min=1, max=365, mode=selector.NumberSelectorMode.BOX
                        )
                    ),
                    probatio.Optional(
                        CONF_WANTED_COUNT, default=DEFAULT_WANTED_COUNT
                    ): selector.NumberSelector(
                        selector.NumberSelectorConfig(
                            min=1, max=500, mode=selector.NumberSelectorMode.BOX
                        )
                    ),
                },
            ),
        )

    def _async_create_entry(self) -> config_entries.ConfigFlowResult:
        """Create the config entry."""
        return self.async_create_entry(
            title=f"{self._config[CONF_APP_TYPE]} ({self._config[CONF_URL]})",
            data=self._config,
        )

    @staticmethod
    @callback
    def async_get_options_flow(
        config_entry: config_entries.ConfigEntry,  # noqa: ARG004  # required by HA API
    ) -> ArmadarrOptionsFlowHandler:
        """Get the options flow for this handler."""
        return ArmadarrOptionsFlowHandler()

    async def _test_connection(
        self,
        app_type: str,
        url: str,
        api_key: str,
        *,
        verify_ssl: bool,
    ) -> str | None:
        """Validate connection and auto-detect Dispatcharr auth scheme if needed."""
        session: Any = get_async_client(self.hass, verify_ssl=verify_ssl)

        if app_type == "Dispatcharr":
            try:
                client = build_client(
                    app_type=app_type,
                    url=url,
                    api_key=api_key,
                    session=session,
                    verify_ssl=verify_ssl,
                    auth_scheme="bearer",
                )
                await client.system.get_status()
            except PyarrUnauthorizedError:
                fallback_client = build_client(
                    app_type=app_type,
                    url=url,
                    api_key=api_key,
                    session=session,
                    verify_ssl=verify_ssl,
                    auth_scheme="apikey",
                )
                await fallback_client.system.get_status()
                return "apikey"
            else:
                return "bearer"

        client = build_client(
            app_type=app_type,
            url=url,
            api_key=api_key,
            session=session,
            verify_ssl=verify_ssl,
        )
        await client.system.get_status()
        return None


class ArmadarrOptionsFlowHandler(config_entries.OptionsFlow):
    """Handle Armadarr options."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> config_entries.ConfigFlowResult:
        """Manage the options."""
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)

        app_type = self.config_entry.data.get(CONF_APP_TYPE)
        schema_dict: dict[Any, Any] = {}

        if app_type in MEDIA_APPS:
            schema_dict.update(
                {
                    probatio.Optional(
                        CONF_UPCOMING_DAYS,
                        default=self.config_entry.options.get(
                            CONF_UPCOMING_DAYS,
                            self.config_entry.data.get(
                                CONF_UPCOMING_DAYS, DEFAULT_UPCOMING_DAYS
                            ),
                        ),
                    ): selector.NumberSelector(
                        selector.NumberSelectorConfig(
                            min=1, max=365, mode=selector.NumberSelectorMode.BOX
                        )
                    ),
                    probatio.Optional(
                        CONF_WANTED_COUNT,
                        default=self.config_entry.options.get(
                            CONF_WANTED_COUNT,
                            self.config_entry.data.get(
                                CONF_WANTED_COUNT, DEFAULT_WANTED_COUNT
                            ),
                        ),
                    ): selector.NumberSelector(
                        selector.NumberSelectorConfig(
                            min=1, max=500, mode=selector.NumberSelectorMode.BOX
                        )
                    ),
                }
            )

        if app_type == "Dispatcharr":
            schema_dict[
                probatio.Optional(
                    CONF_AUTH_SCHEME,
                    default=self.config_entry.options.get(
                        CONF_AUTH_SCHEME,
                        self.config_entry.data.get(
                            CONF_AUTH_SCHEME, DEFAULT_DISPATCHARR_AUTH_SCHEME
                        ),
                    ),
                )
            ] = selector.SelectSelector(
                selector.SelectSelectorConfig(
                    options=AUTH_SCHEMES,
                    mode=selector.SelectSelectorMode.DROPDOWN,
                )
            )

        if not schema_dict:
            return self.async_create_entry(title="", data={})

        return self.async_show_form(
            step_id="init",
            data_schema=probatio.Schema(schema_dict),
        )
