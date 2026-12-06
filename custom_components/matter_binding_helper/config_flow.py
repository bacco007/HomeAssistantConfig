"""Config flow for Matter Binding Helper integration."""

from __future__ import annotations

from typing import Any

import voluptuous as vol
from homeassistant.components.matter import DOMAIN as MATTER_DOMAIN
from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlow,
)

from .const import (
    CONF_DEMO_MODE,
    CONF_GROUP_ENTITIES,
    CONF_MATTER_SERVER_URL,
    CONF_TELEMETRY_ENABLED,
    DEFAULT_DEMO_MODE,
    DEFAULT_GROUP_ENTITIES,
    DEFAULT_MATTER_SERVER_URL,
    DEFAULT_TELEMETRY_ENABLED,
    DOMAIN,
)


class MatterBindingHelperConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Matter Binding Helper."""

    VERSION = 1

    @staticmethod
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        """Get the options flow for this handler."""
        return MatterBindingHelperOptionsFlow()

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle the initial step."""
        # Check if already configured (single instance only)
        await self.async_set_unique_id(DOMAIN)
        self._abort_if_unique_id_configured()

        # Require Matter integration to be configured
        if not self.hass.config_entries.async_entries(MATTER_DOMAIN):
            return self.async_abort(reason="matter_not_configured")

        if user_input is not None:
            return await self.async_step_telemetry()

        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema({}),
            description_placeholders={"matter_integration": "Matter"},
        )

    async def async_step_telemetry(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle the telemetry opt-in/out step."""
        if user_input is not None:
            # Store telemetry preference in options
            return self.async_create_entry(
                title="Matter Binding Helper",
                data={},
                options={
                    CONF_TELEMETRY_ENABLED: user_input.get(
                        CONF_TELEMETRY_ENABLED, DEFAULT_TELEMETRY_ENABLED
                    ),
                },
            )

        return self.async_show_form(
            step_id="telemetry",
            data_schema=vol.Schema(
                {
                    vol.Optional(
                        CONF_TELEMETRY_ENABLED,
                        default=DEFAULT_TELEMETRY_ENABLED,
                    ): bool,
                }
            ),
        )


class MatterBindingHelperOptionsFlow(OptionsFlow):
    """Handle options flow for Matter Binding Helper."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Manage the options."""
        options = self.config_entry.options
        if user_input is not None:
            # Merge so options not shown in this form are kept.
            return self.async_create_entry(title="", data={**options, **user_input})

        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema(
                {
                    vol.Optional(
                        CONF_TELEMETRY_ENABLED,
                        default=options.get(
                            CONF_TELEMETRY_ENABLED, DEFAULT_TELEMETRY_ENABLED
                        ),
                    ): bool,
                    # Expose each Matter group as a light/switch entity (#397).
                    vol.Optional(
                        CONF_GROUP_ENTITIES,
                        default=options.get(
                            CONF_GROUP_ENTITIES, DEFAULT_GROUP_ENTITIES
                        ),
                    ): bool,
                    vol.Optional(
                        CONF_DEMO_MODE,
                        default=options.get(CONF_DEMO_MODE, DEFAULT_DEMO_MODE),
                    ): bool,
                    # Optional: connect directly to this Matter server WS URL
                    # (e.g. ws://localhost:5580/ws). Empty = use HA's Matter
                    # integration. Must point at the same server/fabric (#61).
                    vol.Optional(
                        CONF_MATTER_SERVER_URL,
                        default=options.get(
                            CONF_MATTER_SERVER_URL, DEFAULT_MATTER_SERVER_URL
                        ),
                    ): str,
                }
            ),
        )
