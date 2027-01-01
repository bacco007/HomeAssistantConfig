"""Config flow for Health Coach."""

from __future__ import annotations

from typing import Any

import voluptuous as vol
from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlowWithReload,
)
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import selector

from .const import (
    CONF_AI_TASK,
    CONF_DAY_ENABLED,
    CONF_DAY_TIME,
    CONF_HEIGHT,
    CONF_NOTIFICATION_STYLE,
    CONF_NOTIFICATION_URL,
    CONF_NOTIFY_ACTION,
    CONF_PAGE,
    CONF_SEND_NOTIFICATION,
    CONF_SENSORS,
    CONF_SLEEP_DELAY,
    CONF_SLEEP_ENABLED,
    CONF_SLEEP_FALLBACK_TIME,
    CONF_SLEEP_WINDOW_START,
    CONF_WEEKLY_DAY,
    CONF_WEEKLY_ENABLED,
    CONF_WEEKLY_TIME,
    DEFAULT_DAY_TIME,
    DEFAULT_HEIGHT_CM,
    DEFAULT_SLEEP_DELAY,
    DEFAULT_SLEEP_FALLBACK_TIME,
    DEFAULT_SLEEP_WINDOW_START,
    DEFAULT_WEEKLY_DAY,
    DEFAULT_WEEKLY_TIME,
    DOMAIN,
    NOTIFICATION_STYLES,
    PAGE_ADMIN,
    PAGE_CHOICES,
    SENSOR_KEYS,
    STYLE_AUTO,
    WEEKDAYS,
)
from .manager import sensor_map_for_entry
from .suggest import suggest_sensors

_SENSOR = selector.EntitySelector(selector.EntitySelectorConfig(domain="sensor"))
_AI_TASK = selector.EntitySelector(selector.EntitySelectorConfig(domain="ai_task"))
_HEIGHT = selector.NumberSelector(
    selector.NumberSelectorConfig(
        min=100,
        max=250,
        step=1,
        mode=selector.NumberSelectorMode.BOX,
        unit_of_measurement="cm",
    )
)
_DELAY = selector.NumberSelector(
    selector.NumberSelectorConfig(
        min=0,
        max=120,
        step=1,
        mode=selector.NumberSelectorMode.BOX,
        unit_of_measurement="min",
    )
)
_TEXT = selector.TextSelector()
_BOOL = selector.BooleanSelector()
_TIME = selector.TimeSelector()
_WEEKDAY = selector.SelectSelector(
    selector.SelectSelectorConfig(
        options=list(WEEKDAYS),
        mode=selector.SelectSelectorMode.DROPDOWN,
        translation_key="weekday",
    )
)


_STYLE = selector.SelectSelector(
    selector.SelectSelectorConfig(
        options=list(NOTIFICATION_STYLES),
        mode=selector.SelectSelectorMode.DROPDOWN,
        translation_key="notification_style",
    )
)


_PAGE = selector.SelectSelector(
    selector.SelectSelectorConfig(
        options=list(PAGE_CHOICES),
        mode=selector.SelectSelectorMode.DROPDOWN,
        translation_key="page",
    )
)


def _valid_action(hass: HomeAssistant, action: str) -> bool:
    """Return True for an existing notify action or notify entity."""
    if "." not in action or action == "notify.send_message":
        return False
    if action.startswith("notify.") and hass.states.get(action) is not None:
        return True
    domain, service = action.split(".", 1)
    return hass.services.has_service(domain, service)


def _suggested(value: Any) -> dict[str, Any]:
    return {"suggested_value": value} if value not in (None, "") else {}


def _sensor_fields(values: dict[str, Any]) -> dict[Any, Any]:
    """Return one optional entity picker per sensor, pre-filled from ``values``."""
    return {
        vol.Optional(key, description=_suggested(values.get(key))): _SENSOR for key in SENSOR_KEYS
    }


def _clean(user_input: dict[str, Any]) -> dict[str, Any]:
    return {key: value for key, value in user_input.items() if value not in (None, "")}


class HealthCoachConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Health Coach."""

    VERSION = 2
    MINOR_VERSION = 2

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Choose the sensors, optionally an AI Task entity, and a notify action."""
        errors: dict[str, str] = {}
        if user_input is not None:
            cleaned = _clean(user_input)
            mapped = [key for key in SENSOR_KEYS if key in cleaned]
            action = cleaned.get(CONF_NOTIFY_ACTION)
            if not mapped:
                errors["base"] = "no_sensors"
            elif action and not _valid_action(self.hass, action):
                errors[CONF_NOTIFY_ACTION] = "unknown_notify_action"
            else:
                await self.async_set_unique_id(cleaned[mapped[0]])
                self._abort_if_unique_id_configured()
                return self.async_create_entry(title="Health Coach", data=cleaned)
            values = user_input
        else:
            values = suggest_sensors(self.hass.states.async_entity_ids("sensor"))
        schema = vol.Schema(
            {
                **_sensor_fields(values),
                vol.Optional(CONF_AI_TASK, description=_suggested(values.get(CONF_AI_TASK))): (
                    _AI_TASK
                ),
                vol.Required(CONF_HEIGHT, default=values.get(CONF_HEIGHT, DEFAULT_HEIGHT_CM)): (
                    _HEIGHT
                ),
                vol.Optional(
                    CONF_NOTIFY_ACTION, description=_suggested(values.get(CONF_NOTIFY_ACTION))
                ): _TEXT,
            }
        )
        return self.async_show_form(step_id="user", data_schema=schema, errors=errors)

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> HealthCoachOptionsFlow:
        """Return the options flow."""
        return HealthCoachOptionsFlow()


class HealthCoachOptionsFlow(OptionsFlowWithReload):
    """Change the sensors, the reports and schedule, or the AI and notifications."""

    def _current(self) -> dict[str, Any]:
        return {**self.config_entry.data, **self.config_entry.options}

    def _save(self, **changes: Any) -> ConfigFlowResult:
        return self.async_create_entry(data={**self.config_entry.options, **changes})

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Show the menu."""
        return self.async_show_menu(step_id="init", menu_options=["sensors", "reports", "delivery"])

    async def async_step_sensors(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Choose which health sensors Health Coach uses."""
        errors: dict[str, str] = {}
        if user_input is not None:
            mapping = {
                key: value for key, value in _clean(user_input).items() if key in SENSOR_KEYS
            }
            if mapping:
                return self._save(**{CONF_SENSORS: mapping})
            errors["base"] = "no_sensors"
            current = user_input
        else:
            current = sensor_map_for_entry(self.config_entry)
        return self.async_show_form(
            step_id="sensors",
            data_schema=vol.Schema(_sensor_fields(current)),
            errors=errors,
        )

    async def async_step_reports(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Choose which reports are written and when."""
        if user_input is not None:
            return self._save(**user_input)
        cur = self._current()
        schema = vol.Schema(
            {
                vol.Required(CONF_SLEEP_ENABLED, default=cur.get(CONF_SLEEP_ENABLED, True)): _BOOL,
                vol.Required(
                    CONF_SLEEP_WINDOW_START,
                    default=cur.get(CONF_SLEEP_WINDOW_START, DEFAULT_SLEEP_WINDOW_START),
                ): _TIME,
                vol.Required(
                    CONF_SLEEP_FALLBACK_TIME,
                    default=cur.get(CONF_SLEEP_FALLBACK_TIME, DEFAULT_SLEEP_FALLBACK_TIME),
                ): _TIME,
                vol.Required(
                    CONF_SLEEP_DELAY, default=cur.get(CONF_SLEEP_DELAY, DEFAULT_SLEEP_DELAY)
                ): _DELAY,
                vol.Required(CONF_DAY_ENABLED, default=cur.get(CONF_DAY_ENABLED, True)): _BOOL,
                vol.Required(
                    CONF_DAY_TIME, default=cur.get(CONF_DAY_TIME, DEFAULT_DAY_TIME)
                ): _TIME,
                vol.Required(
                    CONF_WEEKLY_ENABLED, default=cur.get(CONF_WEEKLY_ENABLED, True)
                ): _BOOL,
                vol.Required(
                    CONF_WEEKLY_DAY, default=cur.get(CONF_WEEKLY_DAY, DEFAULT_WEEKLY_DAY)
                ): _WEEKDAY,
                vol.Required(
                    CONF_WEEKLY_TIME, default=cur.get(CONF_WEEKLY_TIME, DEFAULT_WEEKLY_TIME)
                ): _TIME,
            }
        )
        return self.async_show_form(step_id="reports", data_schema=schema)

    async def async_step_delivery(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Choose the AI Task entity (optional), notifications and height."""
        errors: dict[str, str] = {}
        cur = self._current()
        if user_input is not None:
            action = user_input.get(CONF_NOTIFY_ACTION)
            if action and not _valid_action(self.hass, action):
                errors[CONF_NOTIFY_ACTION] = "unknown_notify_action"
                cur = {**cur, **user_input}
            else:
                # An empty string overrides a value from the first setup, so a
                # cleared field really is cleared.
                return self._save(
                    **{
                        CONF_AI_TASK: user_input.get(CONF_AI_TASK, ""),
                        CONF_NOTIFY_ACTION: user_input.get(CONF_NOTIFY_ACTION, ""),
                        CONF_NOTIFICATION_URL: user_input.get(CONF_NOTIFICATION_URL, ""),
                        CONF_HEIGHT: user_input[CONF_HEIGHT],
                        CONF_SEND_NOTIFICATION: user_input[CONF_SEND_NOTIFICATION],
                        CONF_PAGE: user_input.get(CONF_PAGE, PAGE_ADMIN),
                        CONF_NOTIFICATION_STYLE: user_input.get(
                            CONF_NOTIFICATION_STYLE, STYLE_AUTO
                        ),
                    }
                )
        schema = vol.Schema(
            {
                vol.Optional(CONF_AI_TASK, description=_suggested(cur.get(CONF_AI_TASK))): _AI_TASK,
                vol.Required(CONF_HEIGHT, default=cur.get(CONF_HEIGHT, DEFAULT_HEIGHT_CM)): _HEIGHT,
                vol.Required(
                    CONF_SEND_NOTIFICATION, default=cur.get(CONF_SEND_NOTIFICATION, True)
                ): _BOOL,
                vol.Optional(
                    CONF_NOTIFY_ACTION, description=_suggested(cur.get(CONF_NOTIFY_ACTION))
                ): _TEXT,
                vol.Required(CONF_PAGE, default=cur.get(CONF_PAGE, PAGE_ADMIN)): _PAGE,
                vol.Required(
                    CONF_NOTIFICATION_STYLE,
                    default=cur.get(CONF_NOTIFICATION_STYLE, STYLE_AUTO),
                ): _STYLE,
                vol.Optional(
                    CONF_NOTIFICATION_URL, description=_suggested(cur.get(CONF_NOTIFICATION_URL))
                ): _TEXT,
            }
        )
        return self.async_show_form(step_id="delivery", data_schema=schema, errors=errors)
