from __future__ import annotations

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.core import callback

from .const import (
    DOMAIN,
    NAME,
    DEFAULT_OPTIONS,
    CONF_EXCLUDE_LABEL,
    CONF_RELOAD_LABEL,
    CONF_SCAN_INTERVAL,
    CONF_FAILURE_DURATION,
    CONF_STARTUP_GRACE,
    CONF_COOLDOWN,
    CONF_MAX_ATTEMPTS,
    CONF_VERIFY_DELAY,
    CONF_NOTIFICATIONS,
)


def options_schema(options):

    values = {
        **DEFAULT_OPTIONS,
        **options,
    }

    return vol.Schema({
        vol.Required(
            CONF_EXCLUDE_LABEL,
            default=values[CONF_EXCLUDE_LABEL],
        ): str,

        vol.Required(
            CONF_RELOAD_LABEL,
            default=values[CONF_RELOAD_LABEL],
        ): str,

        vol.Required(
            CONF_SCAN_INTERVAL,
            default=values[CONF_SCAN_INTERVAL],
        ): vol.All(
            vol.Coerce(int),
            vol.Range(min=60, max=3600),
        ),

        vol.Required(
            CONF_FAILURE_DURATION,
            default=values[CONF_FAILURE_DURATION],
        ): vol.All(
            vol.Coerce(int),
            vol.Range(min=60, max=86400),
        ),

        vol.Required(
            CONF_STARTUP_GRACE,
            default=values[CONF_STARTUP_GRACE],
        ): vol.All(
            vol.Coerce(int),
            vol.Range(min=0, max=3600),
        ),

        vol.Required(
            CONF_COOLDOWN,
            default=values[CONF_COOLDOWN],
        ): vol.All(
            vol.Coerce(int),
            vol.Range(min=300, max=604800),
        ),

        vol.Required(
            CONF_MAX_ATTEMPTS,
            default=values[CONF_MAX_ATTEMPTS],
        ): vol.All(
            vol.Coerce(int),
            vol.Range(min=1, max=10),
        ),

        vol.Required(
            CONF_VERIFY_DELAY,
            default=values[CONF_VERIFY_DELAY],
        ): vol.All(
            vol.Coerce(int),
            vol.Range(min=15, max=600),
        ),

        vol.Required(
            CONF_NOTIFICATIONS,
            default=values[CONF_NOTIFICATIONS],
        ): bool,
    })


class IntegrationRecoveryConfigFlow(
    config_entries.ConfigFlow,
    domain=DOMAIN,
):

    VERSION = 1

    async def async_step_user(self, user_input=None):

        await self.async_set_unique_id(DOMAIN)
        self._abort_if_unique_id_configured()

        if user_input is not None:
            return self.async_create_entry(
                title=NAME,
                data={},
                options=user_input,
            )

        return self.async_show_form(
            step_id="user",
            data_schema=options_schema({}),
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        return IntegrationRecoveryOptionsFlow()


class IntegrationRecoveryOptionsFlow(
    config_entries.OptionsFlow
):

    async def async_step_init(self, user_input=None):

        if user_input is not None:
            return self.async_create_entry(
                title="",
                data=user_input,
            )

        return self.async_show_form(
            step_id="init",
            data_schema=options_schema(
                self.config_entry.options
            ),
        )