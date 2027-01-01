"""The InfluxDB app of Home Assistant: databases and users without a sign-in of the person's.

The app (InfluxDB 1) has an administrator's page of its own, which Home
Assistant opens for the person through the Supervisor and which is signed in to
InfluxDB already. What Storage Manager creates there, a database and a user for
Home Assistant, goes the same way, so nobody has to invent and enter an
administrator first. Used only while the setup the person started is at work.
"""

from __future__ import annotations

from typing import Any

import aiohttp
from homeassistant.core import HomeAssistant

from .app_setup import connection, supervisor
from .influx_client import Connection, InfluxClient, InfluxError
from .store import USER_ID

# of the Home Assistant Community Apps, whose repository every Supervisor has
APP = "a0d7b954_influxdb"
PORT = 8086
TIMEOUT = aiohttp.ClientTimeout(total=30)
QUERY = "chronograf/v1/sources/0/proxy"


def is_app(slug: str) -> bool:
    """Whether this is that app, also from another repository."""
    return slug.endswith("_influxdb")


class AppClient(InfluxClient):
    """Asks InfluxDB through the app's own page, as an administrator."""

    def __init__(self, hass: HomeAssistant, target: Connection, slug: str) -> None:
        """``target``: as Home Assistant will use it."""
        super().__init__(hass, target)
        self._slug = slug
        self._way: tuple[aiohttp.ClientSession, str, str] | None = None

    async def _async_way(self) -> tuple[aiohttp.ClientSession, str, str]:
        """The way to the Supervisor, the address of the app's page behind the Supervisor, and a session for it."""
        if self._way is None:
            try:
                http, address, sign_in = connection(self._hass)
                info = await supervisor(self._hass).addons.addon_info(self._slug)
                async with http.post(
                    f"{address}/ingress/session",
                    json={"user_id": USER_ID.get()},
                    headers=sign_in,
                    timeout=TIMEOUT,
                ) as response:
                    session = str((await response.json())["data"]["session"])
                page = str(info.ingress_url).strip("/").rpartition("/")[2]
            except Exception as err:
                raise InfluxError("app", type(err).__name__) from err
            self._way = http, f"{address}/ingress/{page}/{QUERY}", session
        return self._way

    async def async_query(self, query: str, epoch: str = "s") -> list[dict[str, Any]]:
        """The series of an InfluxQL statement."""
        status, found = await self._async_post(query)
        if status == 401:
            # the Supervisor ends a session nobody used for a while: a new one, once
            self._way = None
            status, found = await self._async_post(query)
        if status != 200:
            raise InfluxError("app", f"{status}")
        try:
            results = found["results"]
            error = next((r["error"] for r in results if r.get("error")), None)
            series = [s for result in results for s in result.get("series") or []]
        except (KeyError, TypeError, AttributeError) as err:
            raise InfluxError("app", type(err).__name__) from None
        if error:
            raise InfluxError("app", "refused")
        return series

    async def _async_post(self, query: str) -> tuple[int, Any]:
        http, url, session = await self._async_way()
        try:
            async with http.post(
                url,
                json={"query": query},
                headers={
                    "Cookie": f"ingress_session={session}",
                    "X-Requested-With": "XMLHttpRequest",
                },
                timeout=TIMEOUT,
                allow_redirects=False,
            ) as response:
                if response.status != 200:
                    return response.status, None
                return 200, await response.json(content_type=None)
        except (aiohttp.ClientError, TimeoutError, ValueError) as err:
            # without its text: a query can hold the new user's password
            raise InfluxError("app", type(err).__name__) from None
