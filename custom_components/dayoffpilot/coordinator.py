"""Keeps the data of one country up to date."""

from __future__ import annotations

from datetime import timedelta
import logging
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_COUNTRY
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import FetchError, async_fetch
from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)

type DayOffPilotConfigEntry = ConfigEntry[DayOffPilotCoordinator]


class DayOffPilotCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Fetches the country file once a day: dates change a few times a year."""

    config_entry: DayOffPilotConfigEntry

    def __init__(self, hass: HomeAssistant, entry: DayOffPilotConfigEntry) -> None:
        """Set up the daily update."""
        super().__init__(hass, _LOGGER, config_entry=entry, name=DOMAIN, update_interval=timedelta(days=1))

    async def _async_update_data(self) -> dict[str, Any]:
        try:
            return await async_fetch(self.hass, self.config_entry.data[CONF_COUNTRY].lower())
        except FetchError as err:
            raise UpdateFailed(f"dayoffpilot.com did not answer: {err}") from err
