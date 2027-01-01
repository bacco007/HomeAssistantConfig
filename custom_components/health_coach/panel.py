"""The Health Coach sidebar page, added automatically."""

from __future__ import annotations

from pathlib import Path

from homeassistant.components import frontend, panel_custom
from homeassistant.components.http import StaticPathConfig
from homeassistant.core import HomeAssistant, callback
from homeassistant.loader import async_get_integration

from .const import CONF_PAGE, DOMAIN, PAGE_ADMIN, PAGE_OFF

URL_PATH = "health-coach"
STATIC_URL = f"/{DOMAIN}_static/panel.js"
_FILE = Path(__file__).parent / "frontend" / "panel.js"
_STATIC_DONE = f"{DOMAIN}_static_registered"
_PANEL = f"{DOMAIN}_panel_admin_only"


async def async_update_panel(hass: HomeAssistant, exclude_entry_id: str | None = None) -> None:
    """Add, change or remove the page according to the loaded entries' settings.

    With several entries the page is shown if any wants it, and is admin only
    if any of those asks for that.
    """
    settings = [
        {**entry.data, **entry.options}.get(CONF_PAGE, PAGE_ADMIN)
        for entry in hass.config_entries.async_entries(DOMAIN)
        if entry.entry_id != exclude_entry_id and not entry.disabled_by
    ]
    wanted = [value for value in settings if value != PAGE_OFF]
    if "frontend" not in hass.config.components or hass.http is None:
        return
    if not wanted:
        _remove(hass)
        return
    admin_only = PAGE_ADMIN in wanted
    if hass.data.get(_PANEL) == admin_only:
        return
    if not hass.data.get(_STATIC_DONE):
        await hass.http.async_register_static_paths(
            [StaticPathConfig(STATIC_URL, str(_FILE), cache_headers=False)]
        )
        hass.data[_STATIC_DONE] = True
    integration = await async_get_integration(hass, DOMAIN)
    _remove(hass)
    await panel_custom.async_register_panel(
        hass,
        frontend_url_path=URL_PATH,
        webcomponent_name="health-coach-panel",
        sidebar_title="Health Coach",
        sidebar_icon="mdi:heart-pulse",
        module_url=f"{STATIC_URL}?v={integration.version}",
        require_admin=admin_only,
        config={},
    )
    hass.data[_PANEL] = admin_only


@callback
def _remove(hass: HomeAssistant) -> None:
    if hass.data.pop(_PANEL, None) is not None:
        frontend.async_remove_panel(hass, URL_PATH)
