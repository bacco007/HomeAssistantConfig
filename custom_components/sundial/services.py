"""Admin services exposing the panel's configuration API to automations and agents."""

from __future__ import annotations

from functools import wraps
from typing import Any

from homeassistant.core import HomeAssistant, ServiceCall, SupportsResponse
from homeassistant.exceptions import ServiceValidationError, Unauthorized, UnknownUser
from homeassistant.helpers import config_validation as cv
import voluptuous as vol

from .const import (
    DEFAULT_SCHEMA_ID,
    DOMAIN,
    HOURS_PER_DAY,
    LIMIT_MODES,
    RENDER_MODES,
)
from .coordinator import SundialCoordinator, get_coordinator
from .models import GlobalSettings, Schema
from .panel import config_payload, status_payload


def _int(low: int, high: int) -> vol.All:
    return vol.All(vol.Coerce(int), vol.Range(min=low, max=high))


def _time_string(value: Any) -> str:
    return cv.time(value).isoformat()


_PERCENT = _int(0, 100)
_KELVIN = _int(1000, 10000)
_SECONDS = _int(0, 86400)
_OFFSET = _int(-86400, 86400)
_OPTIONAL_TIME = vol.Any(None, _time_string)

_RANGE = {
    vol.Optional("min_brightness"): _PERCENT,
    vol.Optional("max_brightness"): _PERCENT,
    vol.Optional("min_color_temp"): _KELVIN,
    vol.Optional("max_color_temp"): _KELVIN,
}

_HOUR_CELL = vol.Schema(
    {
        vol.Required("brightness"): _PERCENT,
        vol.Required("color_temp"): _KELVIN,
        vol.Optional("rgb_color"): vol.Any(
            None, vol.All([_int(0, 255)], vol.Length(min=3, max=3))
        ),
    }
)

SUN_SCHEMA = vol.Schema(
    {
        **_RANGE,
        vol.Optional("ramp_dark"): _int(1, 86400),
        vol.Optional("ramp_light"): _int(1, 86400),
        vol.Optional("sunrise_time"): _OPTIONAL_TIME,
        vol.Optional("sunset_time"): _OPTIONAL_TIME,
        vol.Optional("sunrise_offset"): _OFFSET,
        vol.Optional("sunset_offset"): _OFFSET,
        vol.Optional("min_sunrise_time"): _OPTIONAL_TIME,
        vol.Optional("max_sunrise_time"): _OPTIONAL_TIME,
        vol.Optional("min_sunset_time"): _OPTIONAL_TIME,
        vol.Optional("max_sunset_time"): _OPTIONAL_TIME,
    }
)

LIGHT_SCHEMA = vol.Schema(
    {
        **_RANGE,
        vol.Optional("separate_turn_on_commands"): cv.boolean,
        vol.Optional("limit_mode"): vol.In(LIMIT_MODES),
        vol.Optional("render_mode"): vol.In(RENDER_MODES),
        vol.Optional("hours"): vol.All(
            [vol.Any(None, _HOUR_CELL)],
            vol.Length(min=HOURS_PER_DAY, max=HOURS_PER_DAY),
        ),
    }
)

SETTINGS_SCHEMA = vol.Schema(
    {
        vol.Optional("interval"): _int(10, 86400),
        vol.Optional("transition"): _SECONDS,
        vol.Optional("initial_transition"): _SECONDS,
        vol.Optional("send_split_delay"): _int(0, 10000),
        vol.Optional("autoreset_control"): _SECONDS,
        vol.Optional("take_over_control"): cv.boolean,
        vol.Optional("sun_latitude"): vol.Any(None, cv.latitude),
        vol.Optional("sun_longitude"): vol.Any(None, cv.longitude),
    }
)

SCHEMA_ID = vol.All(cv.string, vol.Length(min=1))


def _get_schema(coordinator: SundialCoordinator, schema_id: str) -> Schema:
    schema = coordinator.data.schemas.get(schema_id)
    if schema is None:
        known = ", ".join(coordinator.data.schemas)
        raise ServiceValidationError(
            f"Unknown schema '{schema_id}'. Available: {known}"
        )
    return schema


async def _get_config(coordinator: SundialCoordinator, data: dict) -> dict:
    payload = config_payload(coordinator.hass, coordinator)
    del payload["home_latitude"], payload["home_longitude"]
    return payload


async def _get_status(coordinator: SundialCoordinator, data: dict) -> dict:
    return status_payload(coordinator.hass, coordinator)


async def _get_timeline(coordinator: SundialCoordinator, data: dict) -> dict:
    schema_id = data.get("schema_id", coordinator.data.active_schema_id)
    schema = _get_schema(coordinator, schema_id)
    return {"schema_id": schema_id, **coordinator.compute_timeline(schema)}


async def _update_settings(coordinator: SundialCoordinator, data: dict) -> dict:
    merged = {**coordinator.data.settings.to_dict(), **data}
    coordinator.data.settings = GlobalSettings.from_dict(merged)
    await coordinator.async_apply_config_change()
    return {"settings": coordinator.data.settings.to_dict()}


async def _save_schema(coordinator: SundialCoordinator, data: dict) -> dict:
    """Merge the given fields into a schema, creating it if it doesn't exist."""
    schema_id = data["schema_id"]
    lights = data.get("lights", {})
    if unknown := sorted(set(lights) - set(coordinator.controlled_lights)):
        raise ServiceValidationError(
            f"Not controlled by Sundial: {', '.join(unknown)}"
        )
    existing = coordinator.data.schemas.get(schema_id)
    merged = (existing or Schema(id=schema_id, name=schema_id)).to_dict()
    if "name" in data:
        merged["name"] = data["name"]
    merged["sun"].update(data.get("sun", {}))
    for entity_id, changes in lights.items():
        if changes is None:
            merged["lights"].pop(entity_id, None)
        else:
            merged["lights"].setdefault(entity_id, {}).update(changes)
    schema = Schema.from_dict(merged)
    coordinator.data.schemas[schema_id] = schema
    await coordinator.async_apply_config_change()
    return {"schema": schema.to_dict()}


async def _delete_schema(coordinator: SundialCoordinator, data: dict) -> dict:
    schema_id = data["schema_id"]
    if schema_id == DEFAULT_SCHEMA_ID:
        raise ServiceValidationError("The default schema cannot be deleted")
    _get_schema(coordinator, schema_id)
    del coordinator.data.schemas[schema_id]
    if coordinator.data.active_schema_id == schema_id:
        coordinator.data.active_schema_id = DEFAULT_SCHEMA_ID
    await coordinator.async_apply_config_change()
    return {"active_schema_id": coordinator.data.active_schema_id}


async def _set_active_schema(coordinator: SundialCoordinator, data: dict) -> dict:
    schema_id = data["schema_id"]
    _get_schema(coordinator, schema_id)
    coordinator.set_active_schema(schema_id)
    await coordinator.async_apply_config_change()
    return {"active_schema_id": schema_id}


def _admin_handler(hass: HomeAssistant, handler):
    @wraps(handler)
    async def wrapper(call: ServiceCall) -> dict:
        if call.context.user_id:
            user = await hass.auth.async_get_user(call.context.user_id)
            if user is None:
                raise UnknownUser(context=call.context)
            if not user.is_admin:
                raise Unauthorized(context=call.context)
        coordinator = get_coordinator(hass)
        if coordinator is None:
            raise ServiceValidationError("Sundial is not set up")
        return await handler(coordinator, dict(call.data))

    return wrapper


def async_register_config_services(hass: HomeAssistant) -> None:
    """Register the services that read and edit the stored configuration."""
    schema_id = {vol.Required("schema_id"): SCHEMA_ID}
    read, write = SupportsResponse.ONLY, SupportsResponse.OPTIONAL
    for name, handler, schema, response in (
        ("get_config", _get_config, {}, read),
        ("get_status", _get_status, {}, read),
        ("get_timeline", _get_timeline, {vol.Optional("schema_id"): SCHEMA_ID}, read),
        ("update_settings", _update_settings, SETTINGS_SCHEMA, write),
        (
            "save_schema",
            _save_schema,
            {
                **schema_id,
                vol.Optional("name"): SCHEMA_ID,
                vol.Optional("sun"): SUN_SCHEMA,
                vol.Optional("lights"): {cv.entity_id: vol.Any(None, LIGHT_SCHEMA)},
            },
            write,
        ),
        ("delete_schema", _delete_schema, schema_id, write),
        ("set_active_schema", _set_active_schema, schema_id, write),
    ):
        hass.services.async_register(
            DOMAIN,
            name,
            _admin_handler(hass, handler),
            schema=vol.Schema(schema) if isinstance(schema, dict) else schema,
            supports_response=response,
        )
