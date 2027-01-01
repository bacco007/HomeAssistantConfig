"""Asks for a country, then for its region."""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.const import CONF_COUNTRY
from homeassistant.helpers.selector import SelectOptionDict, SelectSelector, SelectSelectorConfig, SelectSelectorMode

from .api import FetchError, async_fetch
from .const import CONF_REGION, CONF_SCHOOL_REGION, DOMAIN, NATIONWIDE
from .dates import name_in


def _choice(names: dict[str, str]) -> SelectSelector:
    options = [SelectOptionDict(value=code, label=name) for code, name in names.items()]
    return SelectSelector(SelectSelectorConfig(options=options, mode=SelectSelectorMode.DROPDOWN))


class DayOffPilotConfigFlow(ConfigFlow, domain=DOMAIN):
    """Set up one place. Add the integration again for another one."""

    VERSION = 1

    def __init__(self) -> None:
        """Start without a country."""
        self._country: dict[str, Any] = {}

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Choose the country."""
        errors: dict[str, str] = {}
        try:
            if user_input is not None:
                self._country = await async_fetch(self.hass, user_input[CONF_COUNTRY].lower())
                return await self.async_step_region()
            index = await async_fetch(self.hass, "index")
        except FetchError:
            if user_input is None:
                return self.async_abort(reason="cannot_connect")
            errors["base"] = "cannot_connect"
            try:
                index = await async_fetch(self.hass, "index")
            except FetchError:
                return self.async_abort(reason="cannot_connect")
        codes = {country["code"]: country["name"] for country in index["countries"]}
        home = self.hass.config.country
        field = vol.Required(CONF_COUNTRY, default=home) if home in codes else vol.Required(CONF_COUNTRY)
        return self.async_show_form(step_id="user", data_schema=vol.Schema({field: _choice(codes)}), errors=errors)

    async def async_step_region(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Choose the region, for public holidays and for school holidays, where there is a choice."""
        language = self.hass.config.language.split("-")[0]
        regions = {code: name_in(names, language) for code, names in self._country["regions"].items()}
        school = {code: name_in(region["name"], language) for code, region in self._country.get("school", {}).get("regions", {}).items()}
        # The same regions for both: ask once.
        ask_school = len(school) > 1 and set(school) != set(regions)
        fields: dict[Any, Any] = {}
        if regions:
            fields[vol.Required(CONF_REGION, default=NATIONWIDE)] = _choice({NATIONWIDE: name_in(self._country["name"], language), **regions})
        if ask_school:
            fields[vol.Optional(CONF_SCHOOL_REGION)] = _choice(school)
        if fields and user_input is None:
            return self.async_show_form(step_id="region", data_schema=vol.Schema(fields))

        chosen = user_input or {}
        region = chosen.get(CONF_REGION)
        region = None if region == NATIONWIDE else region
        if ask_school:
            school_region = chosen.get(CONF_SCHOOL_REGION)
        elif len(school) == 1:
            school_region = next(iter(school))
        else:
            school_region = region if region in school else None
        code = self._country["code"]
        await self.async_set_unique_id(f"{code}_{region}_{school_region}")
        self._abort_if_unique_id_configured()
        title = name_in(self._country["name"], language)
        if region in regions:
            title = regions[region]
        elif ask_school and school_region:
            # "Zone A" alone does not say where that is.
            title = f"{school[school_region]}, {title}"
        return self.async_create_entry(title=title, data={CONF_COUNTRY: code, CONF_REGION: region, CONF_SCHOOL_REGION: school_region})
