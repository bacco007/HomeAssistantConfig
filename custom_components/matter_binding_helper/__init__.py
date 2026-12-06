"""Matter Binding Helper integration for Home Assistant."""

from __future__ import annotations

import logging
import os
from datetime import timedelta

from homeassistant.components import frontend, panel_custom
from homeassistant.components.matter import DOMAIN as MATTER_DOMAIN
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import (
    HomeAssistant,
    ServiceCall,
    ServiceResponse,
    SupportsResponse,
)
from homeassistant.helpers import issue_registry as ir
from homeassistant.helpers.event import async_track_time_interval

from .const import (
    CONF_TELEMETRY_ENABLED,
    DOMAIN,
    PANEL_ICON,
    PANEL_NAME,
    PANEL_TITLE,
    TELEMETRY_INTERVAL_HOURS,
)

_LOGGER = logging.getLogger(__name__)

# Light/switch host the per-group entities (#397); they are always forwarded and
# create nothing (and clean up leftovers) when the group-entities option is off.
PLATFORMS: list[Platform] = [Platform.SENSOR, Platform.LIGHT, Platform.SWITCH]


async def async_setup(hass: HomeAssistant, config: dict) -> bool:
    """Set up the Matter Binding Helper component."""
    hass.data.setdefault(DOMAIN, {})
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up Matter Binding Helper from a config entry."""
    # Store entry data
    hass.data.setdefault(DOMAIN, {})
    hass.data[DOMAIN][entry.entry_id] = {}

    from .const import (
        CONF_DEMO_MODE,
        CONF_MATTER_SERVER_URL,
        DEFAULT_DEMO_MODE,
        DEFAULT_MATTER_SERVER_URL,
    )

    demo_mode = entry.options.get(CONF_DEMO_MODE, DEFAULT_DEMO_MODE)
    server_url = (
        entry.options.get(CONF_MATTER_SERVER_URL, DEFAULT_MATTER_SERVER_URL) or ""
    ).strip()

    # In live mode we need a Matter client: either a directly-configured server
    # URL (#61) or HA's own Matter integration.
    if (
        not demo_mode
        and not server_url
        and not hass.config_entries.async_entries(MATTER_DOMAIN)
    ):
        _LOGGER.error("Matter integration is not set up")
        return False

    # Optional direct connection to a non-default / development server (#61).
    if not demo_mode and server_url:
        from homeassistant.exceptions import ConfigEntryNotReady

        from .matter.connection import DirectMatterConnection

        connection = DirectMatterConnection(hass, server_url, entry.entry_id)
        try:
            await connection.async_connect()
        except Exception as err:
            raise ConfigEntryNotReady(
                f"Could not connect to Matter server at {server_url}: {err}"
            ) from err
        hass.data[DOMAIN][entry.entry_id]["connection"] = connection

    # Register the frontend panel
    await _async_register_panel(hass)

    # Register WebSocket API
    from . import api

    await api.async_setup(hass)

    # Set up telemetry if explicitly enabled. Entries without a recorded choice
    # are treated (and recorded) as disabled; this runs before the update
    # listener below is registered, so it doesn't trigger a reload.
    from . import telemetry

    telemetry.async_ensure_telemetry_choice(hass, entry)
    if entry.options.get(CONF_TELEMETRY_ENABLED, False):
        await _async_setup_telemetry(hass, entry)

    # Register services
    await _async_register_services(hass)

    # Listen for options updates
    entry.async_on_unload(entry.add_update_listener(_async_update_listener))

    # Set up platforms (sensors, group lights/switches)
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    return True


async def _async_update_listener(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Handle options update."""
    _LOGGER.debug("Options updated, reloading integration")
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    # Unload platforms
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)

    if unload_ok:
        # Remove panel
        frontend.async_remove_panel(hass, PANEL_NAME)

        # Remove services
        hass.services.async_remove(DOMAIN, "submit_survey")

        # Tear down the optional direct Matter connection (#61).
        entry_data = hass.data[DOMAIN].get(entry.entry_id, {})
        connection = entry_data.get("connection")
        if connection is not None:
            await connection.async_disconnect()

        # Clean up stored data
        hass.data[DOMAIN].pop(entry.entry_id, None)

    return unload_ok


PANEL_MODULE_FILE = "matter-binding-panel.js"
ISSUE_MISSING_FRONTEND = "missing_frontend_bundle"


async def _async_check_frontend_bundle(hass: HomeAssistant, frontend_dir: str) -> None:
    """Raise a repair issue if the built panel bundle is missing (#370).

    The frontend is built in CI and shipped only in the release zip
    (``matter_binding_helper.zip``). Installing from GitHub's "Source code"
    archive or a git checkout leaves it out, and the panel then fails with
    "Unable to load custom panel" and a 404.
    """
    bundle = os.path.join(frontend_dir, PANEL_MODULE_FILE)
    if await hass.async_add_executor_job(os.path.isfile, bundle):
        ir.async_delete_issue(hass, DOMAIN, ISSUE_MISSING_FRONTEND)
        return

    _LOGGER.error(
        "Frontend bundle %s is missing, so the Matter Bindings panel cannot load. "
        "Install the integration from the matter_binding_helper.zip release asset "
        "(or via HACS), not from the 'Source code' archive",
        bundle,
    )
    ir.async_create_issue(
        hass,
        DOMAIN,
        ISSUE_MISSING_FRONTEND,
        is_fixable=False,
        severity=ir.IssueSeverity.ERROR,
        translation_key=ISSUE_MISSING_FRONTEND,
        translation_placeholders={"path": bundle},
        learn_more_url="https://github.com/cedricziel/ha-matter-binding-helper#manual-installation",
    )


async def _async_register_panel(hass: HomeAssistant) -> None:
    """Register the frontend panel."""
    frontend_dir = hass.config.path(f"custom_components/{DOMAIN}/frontend")
    await _async_check_frontend_bundle(hass, frontend_dir)

    # Register the panel serving the frontend
    from homeassistant.components.http import StaticPathConfig

    try:
        await hass.http.async_register_static_paths(
            [
                StaticPathConfig(
                    url_path="/matter_binding_helper/frontend",
                    path=frontend_dir,
                    cache_headers=False,
                )
            ]
        )
    except RuntimeError:
        pass  # Already registered (e.g. on reload)

    await panel_custom.async_register_panel(
        hass,
        webcomponent_name=PANEL_NAME,
        frontend_url_path=PANEL_NAME,
        sidebar_title=PANEL_TITLE,
        sidebar_icon=PANEL_ICON,
        module_url=f"/matter_binding_helper/frontend/{PANEL_MODULE_FILE}",
        embed_iframe=False,
        require_admin=True,
    )


async def _async_register_services(hass: HomeAssistant) -> None:
    """Register integration services."""
    from . import telemetry

    async def handle_submit_survey(call: ServiceCall) -> ServiceResponse:
        """Handle the submit_survey service call."""
        _LOGGER.info("Manual survey submission requested")

        # Collect data first to report device count
        data = await telemetry.collect_survey_data(hass)
        device_count = len(data.get("devices", []))

        _LOGGER.debug(
            "Survey data collected: installation_id=%s, devices=%d",
            data.get("installation_id"),
            device_count,
        )

        success = await telemetry.send_telemetry(hass, data)

        return {
            "success": success,
            "device_count": device_count,
            "message": f"Survey submitted successfully ({device_count} devices)"
            if success
            else "Survey submission failed",
        }

    hass.services.async_register(
        DOMAIN,
        "submit_survey",
        handle_submit_survey,
        supports_response=SupportsResponse.OPTIONAL,
    )


async def _async_setup_telemetry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Set up periodic telemetry submission."""
    from . import telemetry

    async def _send_telemetry_callback(_now=None) -> None:
        """Callback for periodic telemetry submission."""
        if telemetry.is_telemetry_enabled(hass):
            await telemetry.send_telemetry(hass)

    # Schedule periodic telemetry (weekly)
    cancel_interval = async_track_time_interval(
        hass,
        _send_telemetry_callback,
        timedelta(hours=TELEMETRY_INTERVAL_HOURS),
    )
    entry.async_on_unload(cancel_interval)

    # Schedule initial telemetry after a delay. This must be a *background*
    # task: tasks from ``hass.async_create_task`` are awaited by
    # ``async_block_till_done`` during bootstrap, so the multi-minute sleep
    # would hold "Wrapping up startup" open (#119). Entry-scoped background
    # tasks are also cancelled automatically when the entry unloads.
    entry.async_create_background_task(
        hass,
        telemetry.schedule_initial_telemetry(hass),
        f"{DOMAIN}_initial_telemetry",
    )
