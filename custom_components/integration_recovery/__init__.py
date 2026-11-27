from __future__ import annotations

import voluptuous as vol

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, ServiceCall
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import config_validation as cv

from .const import (
    DOMAIN,
    PLATFORMS,
    SERVICE_RELOAD,
    SERVICE_RESET_RETRIES,
)
from .manager import RecoveryManager


async def async_setup(
    hass: HomeAssistant,
    config: dict,
) -> bool:
    return True


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
) -> bool:

    manager = RecoveryManager(hass, entry)

    await manager.async_initialize()

    hass.data.setdefault(DOMAIN, {})
    hass.data[DOMAIN][entry.entry_id] = manager

    await hass.config_entries.async_forward_entry_setups(
        entry,
        PLATFORMS,
    )

    await manager.async_start()

    entry.async_on_unload(
        entry.add_update_listener(async_options_updated)
    )

    async def handle_reload(call: ServiceCall) -> None:
        await manager.async_manual_reload(
            call.data["entry_id"]
        )

    async def handle_reset(call: ServiceCall) -> None:
        await manager.async_reset_retries(
            call.data.get("entry_id")
        )

    async def require_admin(call, handler):
        if call.context.user_id:
            user = await hass.auth.async_get_user(
                call.context.user_id
            )
            if user is None or not user.is_admin:
                raise HomeAssistantError(
                    "Administrator access required"
                )

        await handler(call)

    async def admin_reload(call):
        await require_admin(call, handle_reload)

    async def admin_reset(call):
        await require_admin(call, handle_reset)

    hass.services.async_register(
        DOMAIN,
        SERVICE_RELOAD,
        admin_reload,
        schema=vol.Schema({
            vol.Required("entry_id"): cv.string,
        }),
    )

    hass.services.async_register(
        DOMAIN,
        SERVICE_RESET_RETRIES,
        admin_reset,
        schema=vol.Schema({
            vol.Optional("entry_id"): cv.string,
        }),
    )

    return True


async def async_options_updated(
    hass: HomeAssistant,
    entry: ConfigEntry,
) -> None:

    manager = hass.data[DOMAIN][entry.entry_id]

    await manager.async_update_options()


async def async_unload_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
) -> bool:

    manager = hass.data[DOMAIN][entry.entry_id]

    await manager.async_stop()

    unloaded = await hass.config_entries.async_unload_platforms(
        entry,
        PLATFORMS,
    )

    if unloaded:
        hass.data[DOMAIN].pop(entry.entry_id)

        hass.services.async_remove(
            DOMAIN,
            SERVICE_RELOAD,
        )

        hass.services.async_remove(
            DOMAIN,
            SERVICE_RESET_RETRIES,
        )
    else:
        await manager.async_start()

    return unloaded