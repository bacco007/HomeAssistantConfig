"""Custom integration to integrate Armadarr with Home Assistant."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from homeassistant.const import Platform
from homeassistant.helpers.httpx_client import get_async_client
from homeassistant.loader import async_get_loaded_integration

from .config_flow import build_client
from .const import (
    CONF_API_KEY,
    CONF_APP_TYPE,
    CONF_AUTH_SCHEME,
    CONF_URL,
    CONF_VERIFY_SSL,
    DEFAULT_DISPATCHARR_AUTH_SCHEME,
    LOGGER,
)
from .coordinator import DailyCoordinator, StandardCoordinator
from .data import ArmadarrData
from .image_proxy import async_register_image_proxy
from .services import async_setup_services
from .websocket_api import async_register_websocket_api

if TYPE_CHECKING:
    from homeassistant.core import HomeAssistant

    from .data import ArmadarrConfigEntry

PLATFORMS: list[Platform] = [
    Platform.SENSOR,
    Platform.BINARY_SENSOR,
    Platform.BUTTON,
    Platform.CALENDAR,
]


async def async_setup(hass: HomeAssistant, _config: dict[str, Any]) -> bool:
    """Set up the Armadarr integration."""
    async_register_image_proxy(hass)
    async_register_websocket_api(hass)
    return True


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ArmadarrConfigEntry,
) -> bool:
    """Set up this integration using UI."""
    app_type = entry.data[CONF_APP_TYPE]
    url = entry.data[CONF_URL]
    api_key = entry.data[CONF_API_KEY]
    verify_ssl = entry.data.get(CONF_VERIFY_SSL, True)
    auth_scheme = entry.options.get(
        CONF_AUTH_SCHEME,
        entry.data.get(CONF_AUTH_SCHEME, DEFAULT_DISPATCHARR_AUTH_SCHEME),
    )
    session: Any = get_async_client(hass, verify_ssl=verify_ssl)

    # Register HTTP image proxy, WebSocket API, and services for this app type
    async_register_image_proxy(hass)
    async_register_websocket_api(hass)
    await async_setup_services(hass, app_type)

    try:
        client = build_client(
            app_type=app_type,
            url=url,
            api_key=api_key,
            session=session,
            verify_ssl=verify_ssl,
            auth_scheme=auth_scheme,
        )
    except ValueError:
        LOGGER.error("Unsupported app type: %s", app_type)
        return False

    standard_coordinator = StandardCoordinator(
        hass=hass,
        config_entry=entry,
    )
    daily_coordinator = DailyCoordinator(
        hass=hass,
        config_entry=entry,
    )

    entry.runtime_data = ArmadarrData(
        client=client,
        standard_coordinator=standard_coordinator,
        daily_coordinator=daily_coordinator,
        integration=async_get_loaded_integration(hass, entry.domain),
    )

    await standard_coordinator.async_config_entry_first_refresh()
    await daily_coordinator.async_config_entry_first_refresh()

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(async_reload_entry))

    return True


async def async_unload_entry(
    hass: HomeAssistant,
    entry: ArmadarrConfigEntry,
) -> bool:
    """Handle removal of an entry."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)


async def async_reload_entry(
    hass: HomeAssistant,
    entry: ArmadarrConfigEntry,
) -> None:
    """Reload config entry."""
    await hass.config_entries.async_reload(entry.entry_id)
