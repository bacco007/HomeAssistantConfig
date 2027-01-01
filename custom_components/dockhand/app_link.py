"""Where "open in Dockhand" links point when Dockhand runs as a Home
Assistant app.

The integration reaches such a Dockhand at the app's hostname on
Supervisor's internal network (http://<slug with - for _>:<port>), which no
browser can open. When the API URL's host is an installed app that opens
inside Home Assistant (ingress), links use Home Assistant's own page for it,
homeassistant://app/<slug>, instead. That page always opens the app at its
start: Home Assistant ignores the rest of the path, so a link to a section
still opens Dockhand, at its dashboard. Any app qualifies, whoever packaged
it; nothing here knows one.
"""

import logging
from urllib.parse import urlparse

from homeassistant.core import HomeAssistant
from homeassistant.helpers.hassio import is_hassio

_LOGGER = logging.getLogger(__name__)

APP_LINK_PREFIX = "homeassistant://app/"


async def async_link_url(hass: HomeAssistant, api_url: str) -> str:
    """The base of every link to Dockhand: its app's page in Home Assistant
    when it runs as one, otherwise the API URL."""
    host = urlparse(api_url.strip()).hostname if api_url else None
    if not host or "." in host or not is_hassio(hass):
        return api_url
    # Imported here: it pulls in the Supervisor client, which only a
    # Supervisor install has loaded.
    from homeassistant.components.hassio import get_supervisor_client  # noqa: PLC0415

    client = get_supervisor_client(hass)
    try:
        apps = await client.addons.list()
        # An app's hostname is its slug with - for _; its own info confirms
        # it, and says whether it opens inside Home Assistant.
        slug = next((a.slug for a in apps if a.slug.replace("_", "-") == host), None)
        if slug is None:
            return api_url
        info = await client.addons.addon_info(slug)
    except Exception as err:  # noqa: BLE001 - any failure keeps the API URL
        _LOGGER.debug("Dockhand: couldn't look up Home Assistant apps: %s", err)
        return api_url
    if info.hostname == host and info.ingress:
        return f"{APP_LINK_PREFIX}{slug}"
    return api_url


def is_app_link(url: str) -> bool:
    """Whether a link is Dockhand's app page rather than its own URL."""
    return url.startswith(APP_LINK_PREFIX)
