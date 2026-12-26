"""Coordinate receiver polling without waiting for internet lookups."""
from __future__ import annotations

import asyncio
from datetime import timedelta
import logging
import time

from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.storage import Store
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from .api import ApiError, Cache, Enrichment, read_receiver
from .const import DEFAULTS, DOMAIN, STORE_VERSION
from .model import (CALLSIGN, ICAO, Daily, Transitions, detail_attributes, in_radius,
                    is_emergency, number, parse_receiver)

_LOGGER = logging.getLogger(__name__)


class ADSBCoordinator(DataUpdateCoordinator):
    def __init__(self, hass, entry):
        self.entry = entry
        self.settings = {**DEFAULTS, **entry.data, **entry.options}
        super().__init__(hass, _LOGGER, name=f"{DOMAIN}_{entry.entry_id}",
                         config_entry=entry,
                         update_interval=timedelta(seconds=self.settings["scan_interval"]))
        self.session = async_get_clientsession(hass)
        self.store = Store(hass, STORE_VERSION, f"{DOMAIN}.{entry.entry_id}")
        self.daily = Daily()
        self.transitions = Transitions()
        self.enrichment = None
        self.lookup_task = None
        self.closed = False
        self.save_pending = False
        self.last_success = None
        self.last_source_time = None
        self.last_source_change = None

    async def load(self):
        saved = await self.store.async_load() or {}
        self.daily = Daily(saved.get("daily"))
        self.enrichment = Enrichment(
            self.session, Cache(saved.get("aircraft_cache")), Cache(),
            self.settings["aircraft_cache_hours"] * 3600,
            self.settings["route_cache_hours"] * 3600)

    def storage_data(self):
        self.save_pending = False
        return {"daily": self.daily.dump(), "aircraft_cache":
                self.enrichment.aircraft.export(self.enrichment.aircraft_ttl)}

    def schedule_save(self):
        if not self.closed and not self.save_pending:
            self.save_pending = True
            self.store.async_delay_save(self.storage_data, 60)

    async def close(self):
        self.closed = True
        if self.lookup_task and not self.lookup_task.done():
            self.lookup_task.cancel()
            await asyncio.gather(self.lookup_task, return_exceptions=True)
        if self.enrichment:
            await self.store.async_save(self.storage_data())

    async def _lookup(self, plane):
        if plane is None:
            return
        changed = False
        if ICAO.fullmatch(plane["hex"]):
            changed = await self.enrichment.lookup("aircraft", plane["hex"])
            if changed:
                self.schedule_save()
        if plane["flight"] and CALLSIGN.fullmatch(plane["flight"]):
            await self.enrichment.lookup("route", plane["flight"])

    def _details(self, plane):
        if plane is None:
            return detail_attributes(None)
        a = r = None
        if self.settings["enrichment"]:
            _, a = self.enrichment.aircraft.get(plane["hex"], self.enrichment.aircraft_ttl)
            if plane["flight"]:
                _, r = self.enrichment.route.get(plane["flight"], self.enrichment.route_ttl)
        return detail_attributes(plane, a, r)

    def _home(self):
        if self.settings["use_home"]:
            return self.hass.config.latitude, self.hass.config.longitude
        return self.settings["latitude"], self.settings["longitude"]

    async def _async_update_data(self):
        s = self.settings
        try:
            payload = await read_receiver(self.session, s["url"],
                                          timeout=min(8, s["scan_interval"] - 1))
            now = time.monotonic()
            source_time = number(payload.get("now"))
            if source_time is not None:
                if source_time != self.last_source_time:
                    self.last_source_time, self.last_source_change = source_time, now
                elif now - self.last_source_change > max(60, s["scan_interval"] * 3):
                    raise ApiError("Receiver timestamp stopped changing")
            else:
                self.last_source_time = self.last_source_change = None
            planes = parse_receiver(payload, self._home(), s)
        except (ApiError, ValueError) as err:
            self.transitions.reset()
            raise UpdateFailed(str(err)) from err
        positioned = [p for p in planes if p["distance"] is not None]
        nearby = [p for p in positioned if in_radius(p, s["nearby_radius"])]
        overhead = [p for p in positioned if in_radius(p, s["overhead_radius"])]
        emergency = [p for p in planes if is_emergency(p)]
        # Closest positioned callsign; when none has a position, preserve
        # the old ability to show a callsign without coordinates.
        primary = next((p for p in planes if p["flight"]), None)
        nearest = positioned[0] if positioned else None
        timestamp = dt_util.now()
        self.last_success = timestamp.isoformat()
        if self.daily.update(timestamp.date().isoformat(), planes, overhead, self.last_success):
            self.schedule_save()
        transitions = self.transitions.update(planes, nearby, overhead)
        if s["events"]:
            for event, plane in transitions:
                self.hass.bus.async_fire(f"{DOMAIN}_{event}", {
                    "entry_id": self.entry.entry_id, "aircraft": plane})
        details = self._details(primary)
        if s["enrichment"] and primary and not self.closed and (
                self.lookup_task is None or self.lookup_task.done()):
            self.lookup_task = self.entry.async_create_background_task(
                self.hass, self._lookup(primary), f"{DOMAIN} lookup")
        return {"planes": planes, "positioned": positioned, "nearby": nearby,
                "overhead": overhead, "emergency": emergency, "primary": primary,
                "nearest": nearest, "details": details, "daily": self.daily.dump(),
                "last_success": self.last_success, "messages": number(payload.get("messages")),
                "api_status": self.enrichment.status if s["enrichment"] else "disabled",
                "api_requests": self.enrichment.requests}
