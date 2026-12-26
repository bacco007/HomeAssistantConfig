import logging
from typing import Any

import aiohttp
import voluptuous as vol
from homeassistant.config_entries import ConfigEntry, ConfigFlow, ConfigFlowResult, OptionsFlow
from homeassistant.core import HomeAssistant, callback

from .const import (
    CONF_API_KEY,
    CONF_RADIUS,
    CONF_SCAN_INTERVAL,
    DEFAULT_RADIUS_KM,
    DEFAULT_SCAN_INTERVAL_MINUTES,
    DOMAIN,
    API_BASE_URL,
)

_LOGGER = logging.getLogger(__name__)

STEP_USER_DATA_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_API_KEY): str,
        vol.Optional(CONF_RADIUS, default=DEFAULT_RADIUS_KM): vol.All(
            vol.Coerce(int), vol.Range(min=1, max=500)
        ),
        vol.Optional(CONF_SCAN_INTERVAL, default=DEFAULT_SCAN_INTERVAL_MINUTES): vol.All(
            vol.Coerce(int), vol.Range(min=2, max=60)
        ),
    }
)

OPTIONS_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_RADIUS): vol.All(vol.Coerce(int), vol.Range(min=1, max=500)),
        vol.Required(CONF_SCAN_INTERVAL): vol.All(vol.Coerce(int), vol.Range(min=2, max=60)),
    }
)


async def validate_api_key(hass: HomeAssistant, api_key: str) -> str | None:
    """None when the key works, else the setup form's error. Only a 401 says the key is wrong: with no internet, a full
    monthly limit or a fault on our side, a good key was called invalid (found 2026-12-25 on a blocked network)."""
    url = f"{API_BASE_URL}/incidents?limit=1"
    headers = {"Authorization": f"Bearer {api_key}"}
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url, headers=headers, timeout=aiohttp.ClientTimeout(total=10)) as resp:
                return {200: None, 401: "invalid_auth", 429: "limit_reached"}.get(resp.status, "server_error")
    except (aiohttp.ClientError, TimeoutError):
        return "cannot_connect"


class EmergencyAPIConfigFlow(ConfigFlow, domain=DOMAIN):
    VERSION = 2

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> "EmergencyAPIOptionsFlow":
        return EmergencyAPIOptionsFlow()

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        errors: dict[str, str] = {}

        if user_input is not None:
            api_key = user_input[CONF_API_KEY]

            problem = await validate_api_key(self.hass, api_key)
            if problem:
                errors["base"] = problem
            else:
                await self.async_set_unique_id(api_key[:16])
                self._abort_if_unique_id_configured()

                return self.async_create_entry(
                    title="DataQuoll",
                    data=user_input,
                )

        return self.async_show_form(
            step_id="user",
            data_schema=STEP_USER_DATA_SCHEMA,
            errors=errors,
        )


class EmergencyAPIOptionsFlow(OptionsFlow):
    """Let users change the poll interval and radius after setup."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        if user_input is not None:
            return self.async_create_entry(data=user_input)

        return self.async_show_form(
            step_id="init",
            data_schema=self.add_suggested_values_to_schema(
                OPTIONS_SCHEMA,
                {**self.config_entry.data, **self.config_entry.options},
            ),
        )
