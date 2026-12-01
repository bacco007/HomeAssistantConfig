"""Config flow for Health Bridge integration."""
from __future__ import annotations

import secrets

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_TOKEN
from homeassistant.core import callback
from homeassistant.data_entry_flow import FlowResult
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import selector

from . import async_delete_device_for_entry
from .const import DOMAIN
from .sleep_estimate_ha import (
    APP_TYPE_SLEEP_ESTIMATE,
    CONF_BED_ON_MEANS_IN_BED,
    CONF_BED_SENSOR,
    CONF_HEALTH_USER,
    CONF_PHONE_USER,
    NO_PHONE_USER,
    known_health_users,
    known_phone_users,
)

_BED_SELECTOR = selector.EntitySelector(
    selector.EntitySelectorConfig(domain=["binary_sensor", "input_boolean", "switch"])
)


def _phone_choices(users: list[str]) -> dict[str, str]:
    choices = {NO_PHONE_USER: "Don't use Phone Assistant Link"}
    choices.update({u: u for u in users})
    return choices


def _bed_schema(bed: str | None, on_means_in_bed: bool) -> dict:
    return {
        vol.Optional(CONF_BED_SENSOR, description={"suggested_value": bed}): _BED_SELECTOR,
        vol.Required(CONF_BED_ON_MEANS_IN_BED, default=on_means_in_bed): bool,
    }

CONF_DEVICE_ID = "device_id"
CONF_APP_TYPE = "app_type"
CONF_NUTRIENT_MASS_UNIT = "nutrient_mass_unit"
CONF_WATER_VOLUME_UNIT = "water_volume_unit"

APP_TYPE_HEALTH_ASSISTANT_LINK = "health_assistant_link"
APP_TYPE_PHONE_ASSISTANT_LINK = "phone_assistant_link"

ENTRY_TITLE_HEALTH_BRIDGE = "Health Bridge"
ENTRY_TITLE_PHONE_BRIDGE = "Phone Bridge"

DEFAULT_NUTRIENT_MASS_UNIT = "g"
DEFAULT_WATER_VOLUME_UNIT = "mL"
MINIMUM_TOKEN_LENGTH = 32


def _entry_unique_id(app_type: str) -> str:
    """Return a stable identifier that never contains authentication material."""
    return f"{DOMAIN}:{app_type}"


def _new_token() -> str:
    """Create a copy-friendly token with 256 bits of randomness."""
    return secrets.token_urlsafe(32)


def _normalized_strong_token(value: object) -> str | None:
    """Validate a user-supplied shared token without logging it."""
    if not isinstance(value, str):
        return None
    token = value.strip()
    return token if len(token) >= MINIMUM_TOKEN_LENGTH else None


def _build_options_schema(
    mass_unit: str = DEFAULT_NUTRIENT_MASS_UNIT,
    water_unit: str = DEFAULT_WATER_VOLUME_UNIT,
) -> vol.Schema:
    """Build the options form schema."""
    return vol.Schema(
        {
            vol.Required(
                CONF_NUTRIENT_MASS_UNIT,
                default=mass_unit,
            ): vol.In(["g", "oz"]),
            vol.Required(
                CONF_WATER_VOLUME_UNIT,
                default=water_unit,
            ): vol.In(["mL", "fl_oz"]),
        }
    )


class HealthBridgeConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Health Bridge."""

    VERSION = 1

    async def async_step_user(self, user_input: dict | None = None) -> FlowResult:
        """Choose which Assistant Link app is initiating shared setup."""
        return self.async_show_menu(
            step_id="user",
            menu_options=[
                APP_TYPE_HEALTH_ASSISTANT_LINK,
                APP_TYPE_PHONE_ASSISTANT_LINK,
                APP_TYPE_SLEEP_ESTIMATE,
            ],
        )

    # --- Sleep estimate (Beta) wizard ----------------------------------------
    async def async_step_sleep_estimate(self, user_input: dict | None = None) -> FlowResult:
        """Intro: explain what the estimate needs and show what is connected."""
        health_users = known_health_users(self.hass)
        phone_users = known_phone_users(self.hass)
        errors: dict[str, str] = {}
        if user_input is not None:
            if health_users:
                return await self.async_step_sleep_estimate_sources()
            errors["base"] = "health_required"
        health_status = (
            f"✅ Connected ({', '.join(health_users)})"
            if health_users
            else "❌ Not set up yet. Install Health Assistant Link on your iPhone, then add "
            "Health Bridge → Health Assistant Link here and let it sync once."
        )
        phone_status = (
            f"✅ Connected ({', '.join(phone_users)})"
            if phone_users
            else "➖ Not set up. Optional, but strongly recommended: install Phone Assistant "
            "Link and add Health Bridge → Phone Assistant Link. Without it the estimate is "
            "less accurate and more likely to think you're asleep on a quiet evening."
        )
        return self.async_show_form(
            step_id="sleep_estimate",
            data_schema=vol.Schema({}),
            errors=errors,
            description_placeholders={
                "health_status": health_status,
                "phone_status": phone_status,
            },
        )

    async def async_step_sleep_estimate_sources(
        self, user_input: dict | None = None
    ) -> FlowResult:
        """Pick the Health Assistant Link user and optional Phone Assistant Link user."""
        health_users = known_health_users(self.hass)
        phone_users = known_phone_users(self.hass)
        if user_input is not None and CONF_HEALTH_USER in user_input:
            self._sleep_sources = user_input
            return await self.async_step_sleep_estimate_bed()
        default_phone = phone_users[0] if len(phone_users) == 1 else NO_PHONE_USER
        return self.async_show_form(
            step_id="sleep_estimate_sources",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_HEALTH_USER, default=health_users[0]): vol.In(health_users),
                    vol.Required(CONF_PHONE_USER, default=default_phone): vol.In(
                        _phone_choices(phone_users)
                    ),
                }
            ),
        )

    async def async_step_sleep_estimate_bed(self, user_input: dict | None = None) -> FlowResult:
        """Optional bed occupancy sensor, then create the entry."""
        if user_input is not None and CONF_BED_ON_MEANS_IN_BED in user_input:
            sources = getattr(self, "_sleep_sources", {})
            health_user = sources[CONF_HEALTH_USER]
            await self.async_set_unique_id(f"{DOMAIN}:{APP_TYPE_SLEEP_ESTIMATE}:{health_user}")
            self._abort_if_unique_id_configured()
            return self.async_create_entry(
                title=f"Sleep Estimate ({health_user})",
                data={CONF_APP_TYPE: APP_TYPE_SLEEP_ESTIMATE, CONF_HEALTH_USER: health_user},
                options={
                    CONF_PHONE_USER: sources.get(CONF_PHONE_USER, NO_PHONE_USER),
                    CONF_BED_SENSOR: user_input.get(CONF_BED_SENSOR) or None,
                    CONF_BED_ON_MEANS_IN_BED: user_input.get(CONF_BED_ON_MEANS_IN_BED, True),
                },
            )
        return self.async_show_form(
            step_id="sleep_estimate_bed",
            data_schema=vol.Schema(_bed_schema(None, True)),
        )

    async def async_step_health_assistant_link(
        self, user_input: dict | None = None
    ) -> FlowResult:
        """Set up Health Bridge from Health Assistant Link."""
        return await self._async_step_app(
            APP_TYPE_HEALTH_ASSISTANT_LINK, user_input
        )

    async def async_step_phone_assistant_link(
        self, user_input: dict | None = None
    ) -> FlowResult:
        """Set up Health Bridge from Phone Assistant Link."""
        return await self._async_step_app(
            APP_TYPE_PHONE_ASSISTANT_LINK, user_input
        )

    async def _async_step_app(
        self, app_type: str, user_input: dict | None
    ) -> FlowResult:
        """Create the single shared integration entry for either app."""
        errors: dict[str, str] = {}

        if user_input is not None:
            token = _normalized_strong_token(user_input.get(CONF_TOKEN))
            if token is None:
                errors[CONF_TOKEN] = "weak_token"
            else:
                await self.async_set_unique_id(_entry_unique_id(app_type))
                self._abort_if_unique_id_configured()

                # Create the config entry; options can be set/changed later
                return self.async_create_entry(
                    title=(
                        ENTRY_TITLE_PHONE_BRIDGE
                        if app_type == APP_TYPE_PHONE_ASSISTANT_LINK
                        else ENTRY_TITLE_HEALTH_BRIDGE
                    ),
                    data={
                        CONF_TOKEN: token,
                        CONF_APP_TYPE: app_type,
                    },
                    options={
                        CONF_NUTRIENT_MASS_UNIT: DEFAULT_NUTRIENT_MASS_UNIT,
                        CONF_WATER_VOLUME_UNIT: DEFAULT_WATER_VOLUME_UNIT,
                    },
                )

        return self.async_show_form(
            step_id=app_type,
            data_schema=vol.Schema(
                {vol.Required(CONF_TOKEN, default=_new_token()): str}
            ),
            errors=errors,
        )

    async def async_step_reconfigure(
        self, user_input: dict | None = None
    ) -> FlowResult:
        """Handle updates to config entry data from the settings UI."""
        entry = self._get_reconfigure_entry()

        if user_input is not None:
            token = _normalized_strong_token(user_input.get(CONF_TOKEN))
            if token is None:
                errors = {CONF_TOKEN: "weak_token"}
            else:
                return self.async_update_reload_and_abort(
                    entry,
                    data_updates={CONF_TOKEN: token},
                )
        else:
            errors = {}

        return self.async_show_form(
            step_id="reconfigure",
            data_schema=vol.Schema(
                {vol.Required(CONF_TOKEN, default=entry.data.get(CONF_TOKEN, "")): str}
            ),
            errors=errors,
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlowHandler:
        return OptionsFlowHandler()


class OptionsFlowHandler(config_entries.OptionsFlow):
    """Handle options."""

    def __init__(self) -> None:
        self._selected_device_id: str | None = None

    async def async_step_init(self, user_input: dict | None = None) -> FlowResult:
        if self.config_entry.data.get(CONF_APP_TYPE) == APP_TYPE_SLEEP_ESTIMATE:
            return await self.async_step_sleep_options()
        return self.async_show_menu(
            step_id="init",
            menu_options=["units", "edit_delete"],
        )

    async def async_step_sleep_options(self, user_input: dict | None = None) -> FlowResult:
        """Change the linked Phone Assistant Link user and the bed sensor."""
        cur = self.config_entry.options
        if user_input is not None:
            return self.async_create_entry(
                title="",
                data={
                    CONF_PHONE_USER: user_input.get(CONF_PHONE_USER, NO_PHONE_USER),
                    CONF_BED_SENSOR: user_input.get(CONF_BED_SENSOR) or None,
                    CONF_BED_ON_MEANS_IN_BED: user_input.get(CONF_BED_ON_MEANS_IN_BED, True),
                },
            )
        phone_users = known_phone_users(self.hass)
        current_phone = cur.get(CONF_PHONE_USER, NO_PHONE_USER)
        if current_phone not in phone_users:
            phone_users = sorted({*phone_users, current_phone} - {NO_PHONE_USER})
        return self.async_show_form(
            step_id="sleep_options",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_PHONE_USER, default=current_phone): vol.In(
                        _phone_choices(phone_users)
                    ),
                    **_bed_schema(cur.get(CONF_BED_SENSOR), cur.get(CONF_BED_ON_MEANS_IN_BED, True)),
                }
            ),
        )

    async def async_step_units(self, user_input: dict | None = None) -> FlowResult:
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)

        cur = self.config_entry.options
        mass_unit = cur.get(CONF_NUTRIENT_MASS_UNIT, DEFAULT_NUTRIENT_MASS_UNIT)
        vol_unit = cur.get(CONF_WATER_VOLUME_UNIT, DEFAULT_WATER_VOLUME_UNIT)

        return self.async_show_form(
            step_id="units",
            data_schema=_build_options_schema(mass_unit, vol_unit),
        )

    async def async_step_edit_delete(
        self, user_input: dict | None = None
    ) -> FlowResult:
        devices = self._get_health_bridge_devices()
        if not devices:
            return self.async_abort(reason="no_devices")

        if user_input is not None:
            self._selected_device_id = user_input[CONF_DEVICE_ID]
            return await self.async_step_confirm_delete()

        return self.async_show_form(
            step_id="edit_delete",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_DEVICE_ID): vol.In(
                        {
                            device.id: self._get_device_label(device)
                            for device in devices
                        }
                    )
                }
            ),
        )

    async def async_step_confirm_delete(
        self, user_input: dict | None = None
    ) -> FlowResult:
        device = self._get_selected_device()
        if device is None:
            return self.async_abort(reason="device_not_found")

        if user_input is not None:
            if user_input["confirm"]:
                await async_delete_device_for_entry(
                    self.hass, self.config_entry, device.id
                )
                return self.async_create_entry(
                    title="",
                    data=dict(self.config_entry.options),
                )

            return await self.async_step_init()

        return self.async_show_form(
            step_id="confirm_delete",
            data_schema=vol.Schema({vol.Required("confirm", default=False): bool}),
            description_placeholders={"device_name": self._get_device_label(device)},
        )

    def _get_health_bridge_devices(self) -> list[dr.DeviceEntry]:
        """Return Health Bridge devices attached to this config entry."""
        device_registry = dr.async_get(self.hass)
        return [
            device
            for device in dr.async_entries_for_config_entry(
                device_registry, self.config_entry.entry_id
            )
            if any(identifier[0] == DOMAIN for identifier in device.identifiers)
        ]

    def _get_selected_device(self) -> dr.DeviceEntry | None:
        """Return the device selected for deletion."""
        if self._selected_device_id is None:
            return None

        return dr.async_get(self.hass).async_get(self._selected_device_id)

    @staticmethod
    def _get_device_label(device: dr.DeviceEntry) -> str:
        """Build a readable device label for the options UI."""
        return device.name_by_user or device.name or device.id
