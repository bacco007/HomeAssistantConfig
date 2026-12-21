"""Dockhand's own icon, `dockhand:logo`, for Home Assistant's frontend.

Material Design Icons has no Dockhand icon, and icons.json only takes
`mdi:` icons, so the integration serves a small script that registers an
icon set (window.customIcons) and has the frontend load it on every page.
"""

from pathlib import Path

from homeassistant.components.frontend import add_extra_js_url
from homeassistant.components.http.server import StaticPathConfig
from homeassistant.core import HomeAssistant
from homeassistant.loader import async_get_integration

from .const import DOMAIN

DOCKHAND_ICON = "dockhand:logo"
ICONS_URL = f"/{DOMAIN}/dockhand-icons.js"
_ICONS_FILE = Path(__file__).parent / "static" / "dockhand-icons.js"


async def async_register_icons(hass: HomeAssistant) -> None:
    """Serve the icon set and load it on every page. Without the frontend
    (a headless setup) there's nothing to show icons."""
    if "frontend" not in hass.config.components:
        return
    await hass.http.async_register_static_paths(
        [StaticPathConfig(ICONS_URL, str(_ICONS_FILE), True)]
    )
    # Cached by browsers, so the URL changes with each release.
    version = (await async_get_integration(hass, DOMAIN)).version
    add_extra_js_url(hass, f"{ICONS_URL}?v={version}")
