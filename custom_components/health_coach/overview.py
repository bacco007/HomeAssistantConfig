"""Keeps the colour ratings up to date for the overview sensor and page."""

from __future__ import annotations

import logging
from collections.abc import Callable
from datetime import datetime, timedelta
from typing import Any

from homeassistant.core import Event, HomeAssistant, callback
from homeassistant.helpers.debounce import Debouncer
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.helpers.event import async_track_state_change_event, async_track_time_interval

from .assessment import KIND_SLEEP
from .const import CONF_HEIGHT, DEFAULT_HEIGHT_CM
from .manager import HealthCoachManager
from .ratings import build_ratings
from .units import STATISTICS_UNITS

_LOGGER = logging.getLogger(__name__)

COOLDOWN_SECONDS = 15
REFRESH_EVERY = timedelta(hours=1)


class Overview:
    """The current ratings of every mapped sensor."""

    def __init__(self, hass: HomeAssistant, manager: HealthCoachManager) -> None:
        """Initialize."""
        self.hass = hass
        self.manager = manager
        self.items: list[dict[str, Any]] = []
        self._debouncer = Debouncer(
            hass, _LOGGER, cooldown=COOLDOWN_SECONDS, immediate=False, function=self.async_refresh
        )

    async def async_refresh(self) -> None:
        """Recompute the ratings and tell the sensor."""
        metrics, baselines = await self.manager.async_collect(KIND_SLEEP)
        height = self.manager.config.get(CONF_HEIGHT, DEFAULT_HEIGHT_CM)
        items = build_ratings(metrics, baselines, height)
        mapped = self.manager.sensor_map
        for item in items:
            # The page needs the source sensor for its graph, details and age.
            key = item["key"]
            source = "systolic_blood_pressure" if key == "blood_pressure" else key
            entity_id = mapped.get(source)
            state = self.hass.states.get(entity_id) if entity_id else None
            item["entity_id"] = entity_id
            item["updated"] = state.last_changed.isoformat() if state else None
            item["units"] = STATISTICS_UNITS.get(source, {})
        self.items = items
        async_dispatcher_send(self.hass, self.manager.signal)

    @callback
    def async_start(self) -> Callable[[], None]:
        """Follow the mapped sensors; return a function that stops it."""

        @callback
        def _changed(_event: Event) -> None:
            self._debouncer.async_schedule_call()

        async def _hourly(_now: datetime) -> None:
            await self.async_refresh()

        cancels = [async_track_time_interval(self.hass, _hourly, REFRESH_EVERY)]
        if entities := list(self.manager.sensor_map.values()):
            cancels.append(async_track_state_change_event(self.hass, entities, _changed))

        @callback
        def _stop() -> None:
            self._debouncer.async_shutdown()
            for cancel in cancels:
                cancel()

        return _stop
