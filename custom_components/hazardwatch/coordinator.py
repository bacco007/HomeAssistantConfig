"""Independent polling and availability for each feed."""
import asyncio
from datetime import timedelta
import logging
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util
from .const import BASE_URL, DOMAIN
from .parser import FeedError, parse_feed

_LOGGER = logging.getLogger(__name__)
MAX_BYTES = 20 * 1024 * 1024

class HazardCoordinator(DataUpdateCoordinator):
    def __init__(self, hass, entry, feed, settings):
        super().__init__(hass, _LOGGER, name=f"{DOMAIN}_{feed}",
                         config_entry=entry,
                         update_interval=timedelta(minutes=settings["scan_interval"]))
        self.feed = feed
        self.settings = settings
        self.url = BASE_URL
        self.session = async_get_clientsession(hass)

    async def _async_update_data(self):
        async with asyncio.timeout(30):
            async with self.session.get(self.url) as response:
                response.raise_for_status()
                body = bytearray()
                async for chunk in response.content.iter_chunked(65536):
                    body.extend(chunk)
                    if len(body) > MAX_BYTES:
                        raise UpdateFailed("Feed exceeds 20 MiB")
        try:
            result = await self.hass.async_add_executor_job(
                parse_feed, bytes(body), self.settings["latitude"],
                self.settings["longitude"], self.settings["radius_km"])
        except FeedError as err:
            raise UpdateFailed(str(err)) from err
        if result["skipped_alerts"]:
            _LOGGER.warning("Skipped %s malformed alerts", result["skipped_alerts"])
        if result["skipped_records"]:
            _LOGGER.warning("%s: skipped %s malformed features", self.feed, result["skipped_records"])
        result["lastcheck"] = dt_util.utcnow().isoformat()
        return result
