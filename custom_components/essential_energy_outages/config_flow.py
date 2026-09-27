"""UI setup and editable options."""
import voluptuous as vol
from homeassistant import config_entries
from homeassistant.core import callback
from .const import DEFAULTS, DOMAIN

def schema(values):
    return vol.Schema({
        vol.Required("latitude", default=values["latitude"]): vol.All(vol.Coerce(float), vol.Range(min=-90, max=90)),
        vol.Required("longitude", default=values["longitude"]): vol.All(vol.Coerce(float), vol.Range(min=-180, max=180)),
        vol.Required("radius_km", default=values["radius_km"]): vol.All(vol.Coerce(float), vol.Range(min=0.1, max=500)),
        vol.Required("scan_interval", default=values["scan_interval"]): vol.All(vol.Coerce(int), vol.Range(min=5, max=1440)),
    })

class ConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        await self.async_set_unique_id(DOMAIN)
        self._abort_if_unique_id_configured()
        if user_input is not None:
            return self.async_create_entry(title="Essential Energy Outages", data=user_input)
        return self.async_show_form(step_id="user", data_schema=schema(DEFAULTS))

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        return OptionsFlow()

class OptionsFlow(config_entries.OptionsFlow):
    async def async_step_init(self, user_input=None):
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)
        values = {**DEFAULTS, **self.config_entry.data, **self.config_entry.options}
        return self.async_show_form(step_id="init", data_schema=schema(values))
