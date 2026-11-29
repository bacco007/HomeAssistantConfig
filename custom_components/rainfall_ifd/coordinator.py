"""Collect WeatherFlow reports and replay explicit Recorder observations."""

import asyncio
from collections import deque
from datetime import UTC, datetime, timedelta
from functools import partial
import logging
from zoneinfo import ZoneInfo

from homeassistant.components.recorder import get_instance, history
from homeassistant.const import ATTR_ENTITY_ID
from homeassistant.core import callback
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.helpers.event import (
    async_track_state_change_event,
    async_track_state_report_event,
    async_track_utc_time_change,
)
from homeassistant.helpers.start import async_at_started
from homeassistant.util import dt as dt_util

from .const import DOMAIN
from .ifd import load_tables
from .rainfall import iso, minute, observation, timestamp
from .storage import Archive
from .utility import meter_increments

_LOGGER = logging.getLogger(__name__)


class RainfallCoordinator:
    def __init__(self, hass, entry):
        self.hass = hass
        self.entry = entry
        self.source = entry.data[ATTR_ENTITY_ID]
        self.signal = f"{DOMAIN}_{entry.entry_id}"
        self.archive = Archive(
            hass.config.path(".storage", f"{DOMAIN}.{entry.entry_id}.sqlite"),
            ZoneInfo(hass.config.time_zone),
            entry.data["dry_hours"] * 60,
        )
        self.lock = asyncio.Lock()
        self.backfill_lock = asyncio.Lock()
        self.snapshot = {}
        self.tables = {}
        self.pending = deque()
        self.flush_task = None
        self.last_queued = None
        self.backfill_status = "waiting"
        self.backfill_entity = self.source
        self.backfill_rows = 0
        self.backfill_imported = 0
        self.closed = False

    async def initialize(self):
        self.tables = await self.hass.async_add_executor_job(load_tables)
        await self.hass.async_add_executor_job(self.archive.initialize)
        self.publish()

    @callback
    def start(self):
        self.entry.async_on_unload(async_track_state_change_event(self.hass, self.source, self.receive))
        self.entry.async_on_unload(async_track_state_report_event(self.hass, self.source, self.receive))
        self.entry.async_on_unload(async_track_utc_time_change(self.hass, self.tick, second=0))
        self.collect_current_report(dt_util.utcnow())
        self.entry.async_on_unload(async_at_started(self.hass, self.startup_backfill))

    @callback
    def receive(self, event):
        if self.closed:
            return
        self.queue(observation(event.data.get("new_state")))

    @callback
    def collect_current_report(self, now):
        state = self.hass.states.get(self.source)
        if state is not None and state.attributes.get("last_reset") is not None:
            sample = observation(state)
            if sample is not None and 0 <= minute(now) - sample[0] <= 2:
                self.queue(sample)

    @callback
    def queue(self, sample):
        if sample is not None and sample != self.last_queued:
            self.last_queued = sample
            self.pending.append(sample)
            self.schedule_flush()

    @callback
    def schedule_flush(self):
        if self.flush_task is None or self.flush_task.done():
            self.flush_task = self.entry.async_create_task(
                self.hass, self.flush(), "Archive rainfall observations"
            )

    @callback
    def tick(self, now):
        if self.closed:
            return
        self.collect_current_report(now)
        if not self.lock.locked():
            if self.pending:
                self.schedule_flush()
            else:
                self.publish()

    @callback
    def diagnostics(self):
        state = self.hass.states.get(self.source)
        return {
            "source_state": state.state if state else None,
            "source_unit": state.attributes.get("unit_of_measurement") if state else None,
            "source_last_reported": state.last_reported.isoformat() if state else None,
            "last_observation": iso(self.archive.model.last),
            "backfill_status": self.backfill_status,
            "backfill_entity": self.backfill_entity,
            "backfill_rows_read": self.backfill_rows,
            "backfill_minutes_imported": self.backfill_imported,
        }

    @callback
    def publish(self):
        self.snapshot = self.archive.model.snapshot(minute(dt_util.utcnow()))
        async_dispatcher_send(self.hass, self.signal)

    async def flush(self):
        async with self.lock:
            await self.drain()
            if not self.closed:
                self.publish()

    async def drain(self):
        while self.pending:
            sample = self.pending.popleft()
            try:
                await self.hass.async_add_executor_job(self.archive.add_live, sample)
            except Exception:
                self.pending.appendleft(sample)
                raise

    async def startup_backfill(self, _hass):
        try:
            await self.backfill(startup=True)
        except Exception:
            _LOGGER.exception("Rainfall Recorder recovery failed. Run rainfall_ifd.backfill to retry")

    async def backfill(self, start=None, end=None, *, startup=False, meter=None):
        """Import bounded batches and rebuild once, preserving live observations."""
        async with self.backfill_lock:
            if self.closed:
                return 0
            recorder = get_instance(self.hass)
            now = dt_util.utcnow()
            end = min(end or now, now)
            requested_start, requested_end = start, end
            if startup:
                last = await self.hass.async_add_executor_job(self.archive.last_backfill)
                if last is not None:
                    start = timestamp(last - 3)
            oldest = recorder.states_manager.oldest_ts
            earliest = now - timedelta(days=recorder.keep_days + 1)
            if oldest is not None:
                earliest = min(earliest, datetime.fromtimestamp(oldest, UTC) - timedelta(seconds=1))
            # Recorder timestamps describe receipt. A station timestamp can be earlier.
            if start is not None:
                start = max(start - timedelta(seconds=31), earliest)
            else:
                start = earliest
            end = min(end + timedelta(minutes=2), now)

            self.backfill_rows = 0
            self.backfill_imported = 0
            self.backfill_entity = meter or self.source
            self.backfill_status = "running"
            reader = partial(self.read_samples, meter=meter)
            importer = partial(self.archive.import_history, meter=meter is not None)
            try:
                while start < end and not self.closed:
                    stop = min(start + timedelta(days=2), end)
                    samples, row_count = await recorder.async_add_executor_job(
                        reader, start, stop, requested_start, requested_end
                    )
                    async with self.lock:
                        if self.closed:
                            break
                        self.backfill_rows += row_count
                        self.backfill_imported += await self.hass.async_add_executor_job(
                            importer, samples
                        )
                    # The history API uses a strict lower bound. The overlap is deduplicated.
                    if stop == end:
                        break
                    start = stop - timedelta(seconds=1)
                self.backfill_status = "complete" if self.backfill_rows else "no_recorder_rows"
            except Exception:
                self.backfill_status = "failed"
                raise
            finally:
                async with self.lock:
                    if not self.closed:
                        await self.hass.async_add_executor_job(self.archive.rebuild)
                        await self.drain()
                        self.publish()
                        if startup and self.backfill_status in ("complete", "no_recorder_rows"):
                            await self.hass.async_add_executor_job(
                                self.archive.mark_backfill, minute(requested_end)
                            )
            return self.backfill_imported

    def read_samples(self, start, end, requested_start, requested_end, *, meter=None):
        entity = meter or self.source
        query_start = start - timedelta(minutes=2) if meter else start
        rows = history.get_significant_states(
            self.hass, query_start, end, [entity], include_start_time_state=False,
            significant_changes_only=False,
        )
        first = requested_start.timestamp() if requested_start is not None else float("-inf")
        last = requested_end.timestamp()
        states = rows.get(entity, ())
        if meter:
            candidates = meter_increments(states)
        else:
            candidates = (observation(state, history=True) for state in states)
        samples = [sample for sample in candidates if sample is not None
                   and first <= sample[0] * 60 < last]
        return samples, len(states)

    async def recalculate(self):
        async with self.lock:
            self.tables = await self.hass.async_add_executor_job(load_tables)
            await self.hass.async_add_executor_job(self.archive.rebuild)
            self.publish()

    async def reset(self, periods):
        async with self.lock:
            await self.drain()
            await self.hass.async_add_executor_job(
                self.archive.reset, periods, minute(dt_util.utcnow()) + 1
            )
            self.publish()

    async def stop(self):
        self.closed = True
        async with self.lock:
            await self.drain()
