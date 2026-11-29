"""Set up Rainfall IFD and optionally match legacy entity IDs."""

import re

from homeassistant import config_entries
from homeassistant.const import ATTR_ENTITY_ID
from homeassistant.helpers.selector import EntitySelector, EntitySelectorConfig
import voluptuous as vol

from .const import DEFAULT_IDS, DEFAULT_SOURCE, DOMAIN, DURATIONS


class RainfallConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        if user_input is not None:
            await self.async_set_unique_id(user_input[ATTR_ENTITY_ID])
            self._abort_if_unique_id_configured()
            self.settings = user_input
            return await self.async_step_entity_ids()

        schema = vol.Schema({
            vol.Required(ATTR_ENTITY_ID, default=DEFAULT_SOURCE):
                EntitySelector(EntitySelectorConfig(domain="sensor")),
            vol.Required("dry_hours", default=6): vol.All(vol.Coerce(int), vol.Range(min=1, max=72)),
        })
        return self.async_show_form(step_id="user", data_schema=schema)

    async def async_step_entity_ids(self, user_input=None):
        errors = {}
        if user_input is not None:
            patterns = {key: value.strip().removeprefix("sensor.") for key, value in user_input.items()}
            ids = [pattern.replace("{minutes}", str(duration))
                   for pattern in patterns.values() for duration in DURATIONS]
            if (len(set(ids)) != len(ids)
                    or any(pattern.count("{minutes}") != 1 for pattern in patterns.values())
                    or any(not re.fullmatch(r"[a-z0-9]+(?:_[a-z0-9]+)*", name) for name in ids)):
                errors["base"] = "invalid_patterns"
            else:
                self._abort_if_unique_id_configured()
                return self.async_create_entry(
                    title=f"Rainfall IFD · {self.settings[ATTR_ENTITY_ID]}",
                    data={**self.settings, "entity_ids": patterns},
                )
        return self.async_show_form(
            step_id="entity_ids",
            data_schema=vol.Schema({vol.Required(key, default=value): str
                                    for key, value in (user_input or DEFAULT_IDS).items()}),
            errors=errors,
        )
