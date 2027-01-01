"""Fetches the data files of dayoffpilot.com."""

from __future__ import annotations

from asyncio import timeout
from typing import Any

from aiohttp import ClientError

from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .const import DATA_URL


class FetchError(Exception):
    """The site did not answer with data."""


async def async_fetch(hass: HomeAssistant, file: str) -> dict[str, Any]:
    """One data file: "index" or a country code in small letters."""
    try:
        async with timeout(30):
            response = await async_get_clientsession(hass).get(f"{DATA_URL}{file}.json")
            response.raise_for_status()
            return await response.json()
    except (ClientError, TimeoutError, ValueError) as err:
        raise FetchError(str(err)) from err
