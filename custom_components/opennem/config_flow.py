"""OpenNEM Config Flow"""
from __future__ import annotations

from typing import Any
import voluptuous as vol

from homeassistant import config_entries
from homeassistant.const import CONF_API_KEY
from homeassistant.helpers import selector
from homeassistant.core import HomeAssistant, callback
from homeassistant.data_entry_flow import FlowResult

from .const import CONF_REGION, CONF_REGION_SIMP, DEFAULT_NAME, DOMAIN, ENRICHMENT_REGIONS


@callback
def configured_instances(hass: HomeAssistant):
    """Return configured OpenNEM Instances"""
    return {
        entry.data[CONF_REGION].strip().lower()
        for entry in hass.config_entries.async_entries(DOMAIN)
    }


class OpenNEMFlowHandler(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle OpenNEM Config Flow"""

    VERSION = 2

    async def _show_form(self, errors: dict[str, Any] | None = None) -> FlowResult:
        """Show Form to User"""
        data_schema = vol.Schema({vol.Required(CONF_REGION): vol.In(CONF_REGION_SIMP)})

        return self.async_show_form(
            step_id="user", data_schema=data_schema, errors=errors or {}
        )

    async def async_step_import(self, user_input: dict[str, Any]) -> FlowResult:
        """Import Config from YAML"""
        return await self.async_step_user(user_input)

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Handle Start ConfigFlow"""
        if not user_input:
            return await self._show_form()

        region = user_input[CONF_REGION].strip().lower()
        if region not in CONF_REGION_SIMP:
            return self.async_abort(reason="invalid_region")

        identifier = f"{DEFAULT_NAME} {region.upper()}"
        await self.async_set_unique_id(identifier)
        self._abort_if_unique_id_configured()

        if region in configured_instances(self.hass):
            return self.async_abort(reason="already_configured")

        return self.async_create_entry(title=identifier, data={**user_input, CONF_REGION: region})

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: config_entries.ConfigEntry) -> OpenNEMOptionsFlow:
        return OpenNEMOptionsFlow()


class OpenNEMOptionsFlow(config_entries.OptionsFlowWithReload):
    """Set or clear an optional API key without redisplaying it."""

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> FlowResult:
        region = self.config_entry.data[CONF_REGION].strip().lower()
        if region not in ENRICHMENT_REGIONS:
            return self.async_abort(reason="api_region_unsupported")
        if user_input is not None:
            options = dict(self.config_entry.options)
            key = user_input.get(CONF_API_KEY, "").strip()
            if user_input["clear_api_key"]:
                options.pop(CONF_API_KEY, None)
            elif key:
                options[CONF_API_KEY] = key
            return self.async_create_entry(data=options)
        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema({
                vol.Optional(CONF_API_KEY): selector.TextSelector(
                    selector.TextSelectorConfig(type=selector.TextSelectorType.PASSWORD)
                ),
                vol.Required("clear_api_key", default=False): bool,
            }),
        )
