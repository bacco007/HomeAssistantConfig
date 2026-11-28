"""Home Assistant coordinator and storage lifecycle."""

import asyncio
import logging
from datetime import UTC, datetime

from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.storage import Store
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator

from .api import Client
from .config_flow import defaults, migrate_groups
from .const import DOMAIN
from .polling import Poller, Settings

_LOGGER = logging.getLogger(__name__)


def entry_store(hass, entry):
    return Store(hass, 1, f"{DOMAIN}.{entry.entry_id}", private=True)


class SpotifyCoordinator(DataUpdateCoordinator):
    """Refresh one account and publish a view of its active datasets."""

    def __init__(self, hass, entry, saved):
        options = {**defaults(entry.data["account"]), **entry.options}
        options["groups"] = migrate_groups(options["groups"])
        options["groups"] = tuple(options["groups"])
        options["periods"] = tuple(options["periods"])
        options["report_timezone"] = hass.config.time_zone
        self.poller = Poller(
            Client(
                async_get_clientsession(hass),
                entry.data["url"],
                entry.data["token"],
                timeout=options["request_timeout"],
                verify_ssl=options["verify_ssl"],
            ),
            Settings(**options),
            entry.data["account"],
            saved,
        )
        self.store = entry_store(hass, entry)
        self.force = False
        self.refresh_lock = asyncio.Lock()
        self.storage_failed = False
        self.has_saved = bool(saved)
        self.pending_save = False
        self.reauth_started = False
        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            config_entry=entry,
            update_interval=self.poller.interval(datetime.now(UTC)),
        )

    async def _async_update_data(self):
        async with self.refresh_lock:
            return await self._refresh_and_save()

    async def _refresh_and_save(self):
        force, self.force = self.force, False
        rows = await self.poller.refresh(datetime.now(UTC), force)
        if self.poller.settings.persistent_cache and (
            self.poller.changed or self.storage_failed
        ):
            self.pending_save = True
            if self.has_saved and not self.storage_failed:
                self.store.async_delay_save(self.poller.snapshot, 30)
            else:
                await self._flush_cache()
        self.update_interval = self.poller.interval(datetime.now(UTC))
        if self.poller.auth_failed:
            if not self.reauth_started:
                self.config_entry.async_start_reauth(self.hass)
                self.reauth_started = True
        return rows

    async def _flush_cache(self):
        if not self.pending_save:
            return
        try:
            await self.store.async_save(self.poller.snapshot())
        except OSError:
            self.storage_failed = True
        else:
            self.has_saved = True
            self.pending_save = False
            self.storage_failed = False

    async def async_flush_cache(self):
        async with self.refresh_lock:
            await self._flush_cache()

    async def async_force_refresh(self):
        self.force = True
        await self.async_request_refresh()
