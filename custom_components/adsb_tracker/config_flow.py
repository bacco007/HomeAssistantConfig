"""Configuration and options for ADS-B Aircraft Tracker."""
import logging
import voluptuous as vol

from homeassistant import config_entries
from homeassistant.core import callback
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import ApiError, normalize_url, validate_receiver
from .const import DEFAULTS, DEFAULT_URL, DOMAIN

_LOGGER = logging.getLogger(__name__)


def schema(values, include_url=False):
    def required(key, validator):
        return vol.Required(key, default=values.get(key, DEFAULTS[key])), validator

    def integer(low, high):
        return vol.All(vol.Coerce(int), vol.Range(min=low, max=high))

    def decimal(low, high):
        return vol.All(vol.Coerce(float), vol.Range(min=low, max=high))

    fields = {}
    if include_url:
        fields[vol.Required("url", default=values.get("url", DEFAULT_URL))] = str
    fields.update(dict([
        required("scan_interval", integer(5, 300)),
        required("nearby_radius", decimal(0.1, 1000)),
        required("overhead_radius", decimal(0.1, 1000)),
        required("max_seen", integer(5, 600)),
        required("max_seen_pos", integer(5, 600)),
        required("use_home", bool),
        required("latitude", decimal(-90, 90)),
        required("longitude", decimal(-180, 180)),
        required("enrichment", bool),
        required("aircraft_cache_hours", integer(1, 720)),
        required("route_cache_hours", integer(1, 24)),
        required("tracker_count", integer(0, 20)),
        required("list_limit", integer(1, 200)),
        required("events", bool),
    ]))
    return vol.Schema(fields)


def validate(values):
    if values["overhead_radius"] > values["nearby_radius"]:
        return {"overhead_radius": "radius_order"}
    return {}


class ADSBConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        errors = {}
        if user_input is not None:
            errors = validate(user_input)
            if not errors:
                try:
                    url = normalize_url(user_input["url"])
                except (ValueError, TypeError):
                    errors["url"] = "invalid_url"
                else:
                    await self.async_set_unique_id(url)
                    self._abort_if_unique_id_configured()
                    try:
                        await validate_receiver(async_get_clientsession(self.hass), url)
                    except ApiError as err:
                        _LOGGER.warning("ADS-B receiver validation failed: %s", err)
                        errors["base"] = err.code
                    else:
                        return self.async_create_entry(title="ADS-B", data={**user_input, "url": url})
        return self.async_show_form(step_id="user", data_schema=schema(user_input or {}, True), errors=errors)

    async def async_step_reconfigure(self, user_input=None):
        entry = self._get_reconfigure_entry()
        errors = {}
        if user_input is not None:
            try:
                url = normalize_url(user_input["url"])
            except (ValueError, TypeError):
                errors["url"] = "invalid_url"
            else:
                if any(other.entry_id != entry.entry_id and other.data.get("url") == url
                       for other in self._async_current_entries()):
                    errors["url"] = "duplicate_url"
                else:
                    try:
                        await validate_receiver(async_get_clientsession(self.hass), url)
                    except ApiError as err:
                        _LOGGER.warning("ADS-B receiver validation failed: %s", err)
                        errors["base"] = err.code
                    else:
                        return self.async_update_reload_and_abort(
                            entry, unique_id=url, data_updates={"url": url})
        return self.async_show_form(
            step_id="reconfigure", errors=errors,
            data_schema=vol.Schema({vol.Required("url", default=entry.data["url"]): str}))

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        return ADSBOptionsFlow()


class ADSBOptionsFlow(config_entries.OptionsFlowWithReload):
    async def async_step_init(self, user_input=None):
        errors = {}
        if user_input is not None:
            errors = validate(user_input)
            if not errors:
                return self.async_create_entry(title="", data=user_input)
        values = {**self.config_entry.data, **self.config_entry.options, **(user_input or {})}
        return self.async_show_form(step_id="init", data_schema=schema(values), errors=errors)
