"""OpenNEM Home Assistant integration."""
from __future__ import annotations

from datetime import timedelta
import logging

import aiohttp
import voluptuous as vol
from homeassistant.config_entries import ConfigEntry, SOURCE_IMPORT
from homeassistant.const import CONF_API_KEY
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.typing import ConfigType
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .config_flow import configured_instances
from .const import (
    API_ENDPOINT,
    API_ENDPOINT_AU,
    API_ENDPOINT_NEM,
    API_ENDPOINT_WA,
    CONF_REGION,
    CONF_REGION_SIMP,
    DOMAIN,
    ENRICHMENT_REGIONS,
    PLATFORMS,
)
from .enrichment import enrich
from .parser import parse_feed

_LOGGER = logging.getLogger(__name__)
DEFAULT_SCAN_INTERVAL = timedelta(minutes=10)

CONFIG_SCHEMA = vol.Schema(
    {DOMAIN: vol.Schema({
        vol.Required(CONF_REGION): vol.All(str, str.strip, str.lower, vol.In(CONF_REGION_SIMP))
    })},
    extra=vol.ALLOW_EXTRA,
)


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Import legacy YAML configuration."""
    if DOMAIN in config:
        region = config[DOMAIN][CONF_REGION]
        if region not in configured_instances(hass):
            hass.async_create_task(hass.config_entries.flow.async_init(
                DOMAIN, context={"source": SOURCE_IMPORT}, data={CONF_REGION: region}
            ))
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Load a config entry after its first successful refresh."""
    coordinator = OpenNEMDataUpdateCoordinator(hass, entry)
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload the entry's platforms."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)


class OpenNEMDataUpdateCoordinator(DataUpdateCoordinator):
    """Fetch and parse a regional or aggregate power feed."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        super().__init__(
            hass, _LOGGER, config_entry=entry, name=DOMAIN,
            update_interval=DEFAULT_SCAN_INTERVAL,
        )
        self.region_name = entry.data[CONF_REGION].strip().lower()
        self.api_key = entry.options.get(CONF_API_KEY)
        self.session = async_get_clientsession(hass)

    async def _async_update_data(self) -> dict:
        url = {
            "nem": API_ENDPOINT_NEM, "au": API_ENDPOINT_AU, "wa": API_ENDPOINT_WA,
        }.get(self.region_name, API_ENDPOINT.format(f"{self.region_name.upper()}1"))
        static_error = None
        try:
            async with self.session.get(url, timeout=aiohttp.ClientTimeout(total=20)) as response:
                response.raise_for_status()
                payload = await response.json()
            snapshot = parse_feed(payload, self.region_name)
        except (aiohttp.ClientError, TimeoutError, ValueError) as err:
            static_error = err
            snapshot = {
                "last_update": None,
                "sample_times": {},
                "sample_ages_seconds": {},
                "sample_sources": {},
                "data_issues": {"static_feed": str(err)},
            }

        api_usable = False
        if self.region_name in ENRICHMENT_REGIONS:
            api_usable = await enrich(
                self.session, snapshot, f"{self.region_name.upper()}1", self.api_key
            )
        if static_error is not None and not api_usable:
            raise UpdateFailed(f"{self.region_name.upper()}: {static_error}") from static_error
        return snapshot
