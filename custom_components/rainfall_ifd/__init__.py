"""Rainfall IFD integration and maintenance actions."""

from datetime import datetime

from homeassistant.const import Platform
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.service import async_register_admin_service
from homeassistant.util import dt as dt_util
import voluptuous as vol

from .const import DOMAIN, PERIODS
from .coordinator import RainfallCoordinator

PLATFORMS = [Platform.SENSOR]
CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)


async def async_setup(hass, _config):
    def coordinator(call):
        ready = [entry.runtime_data for entry in hass.config_entries.async_loaded_entries(DOMAIN)]
        source = call.data.get("source")
        matches = [item for item in ready if source is None or item.source == source]
        if len(matches) != 1 or matches[0].closed:
            raise HomeAssistantError("Specify the source of one loaded Rainfall IFD integration")
        return matches[0]

    def date(value):
        if value is None:
            return None
        try:
            result = datetime.fromisoformat(value)
        except ValueError as error:
            raise HomeAssistantError("Use an ISO date or date and time") from error
        return dt_util.as_utc(result)

    def date_range(call):
        start = date(call.data.get("start"))
        end = date(call.data.get("end"))
        if start is not None and start >= min(end or dt_util.utcnow(), dt_util.utcnow()):
            raise HomeAssistantError("Backfill start must precede its end and the current time")
        return start, end

    async def backfill(call):
        await coordinator(call).backfill(*date_range(call))

    async def backfill_utility_meter(call):
        target = coordinator(call)
        meter = call.data["meter"]
        if not meter.startswith("sensor.") or meter == target.source:
            raise HomeAssistantError("Choose a cumulative rainfall meter distinct from the live source")
        await target.backfill(*date_range(call), meter=meter)

    async def recalculate(call):
        await coordinator(call).recalculate()

    async def reset(call):
        await coordinator(call).reset(call.data["periods"])

    target = {vol.Optional("source"): cv.entity_id}
    dates = {**target, vol.Optional("start"): cv.string, vol.Optional("end"): cv.string}
    async_register_admin_service(hass, DOMAIN, "backfill", backfill, vol.Schema(dates))
    async_register_admin_service(
        hass, DOMAIN, "backfill_utility_meter", backfill_utility_meter,
        vol.Schema({**dates, vol.Required("meter"): cv.entity_id}),
    )
    async_register_admin_service(hass, DOMAIN, "recalculate", recalculate, vol.Schema(target))
    async_register_admin_service(hass, DOMAIN, "reset_maximums", reset, vol.Schema({
        **target,
        vol.Required("periods"): vol.All(cv.ensure_list, vol.Length(min=1), [vol.In(PERIODS[1:])]),
    }))
    return True


async def async_setup_entry(hass, entry):
    coordinator = RainfallCoordinator(hass, entry)
    await coordinator.initialize()
    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    coordinator.start()
    return True


async def async_unload_entry(hass, entry):
    if not await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        return False
    await entry.runtime_data.stop()
    return True
