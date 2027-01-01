"""The Health Coach integration.

Turns the health sensors in Home Assistant (Apple Health, Health Connect, Google
Health, Withings, ...) into a sleep report after you wake up, a day report in the
evening and a weekly report. A local AI model can write them; without one they
are rule based.
"""

from __future__ import annotations

import logging

import voluptuous as vol
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import (
    HomeAssistant,
    ServiceCall,
    ServiceResponse,
    SupportsResponse,
    callback,
)
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.typing import ConfigType

from .assessment import KIND_SLEEP, KINDS, LEGACY_KIND_DAILY
from .const import (
    ATTR_CONFIG_ENTRY_ID,
    ATTR_DRY_RUN,
    ATTR_KIND,
    ATTR_NOTIFY,
    CONF_SENSORS,
    CONF_SLEEP,
    CONF_SLEEP_ENABLED,
    DOMAIN,
    LEGACY_DAILY_ENABLED,
    LEGACY_DAILY_TIME,
    PAGE_ONLY_KEYS,
    SERVICE_GENERATE_REVIEW,
)
from .manager import HealthCoachManager, sensor_map_for_entry
from .overview import Overview
from .panel import async_update_panel
from .suggest import suggest_sensors

_LOGGER = logging.getLogger(__name__)

PLATFORMS = ["sensor"]

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)

type HealthCoachConfigEntry = ConfigEntry[HealthCoachManager]

SERVICE_SCHEMA = vol.Schema(
    {
        vol.Optional(ATTR_CONFIG_ENTRY_ID): cv.string,
        # "daily" is the version 0.1 name of the sleep report.
        vol.Optional(ATTR_KIND, default=KIND_SLEEP): vol.In((*KINDS, LEGACY_KIND_DAILY)),
        vol.Optional(ATTR_NOTIFY): cv.boolean,
        vol.Optional(ATTR_DRY_RUN, default=False): cv.boolean,
    }
)


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Register the integration's service."""

    async def _generate_review(call: ServiceCall) -> ServiceResponse:
        entries = hass.config_entries.async_loaded_entries(DOMAIN)
        if not entries:
            raise ServiceValidationError(translation_domain=DOMAIN, translation_key="no_entry")
        entry_id = call.data.get(ATTR_CONFIG_ENTRY_ID)
        if entry_id is not None:
            matches = [entry for entry in entries if entry.entry_id == entry_id]
            if not matches:
                raise ServiceValidationError(
                    translation_domain=DOMAIN,
                    translation_key="unknown_entry",
                    translation_placeholders={"entry_id": entry_id},
                )
            entry = matches[0]
        elif len(entries) == 1:
            entry = entries[0]
        else:
            raise ServiceValidationError(
                translation_domain=DOMAIN, translation_key="entry_required"
            )
        manager: HealthCoachManager = entry.runtime_data
        return await manager.async_generate_review(
            call.data[ATTR_KIND],
            notify=call.data.get(ATTR_NOTIFY),
            dry_run=call.data[ATTR_DRY_RUN],
        )

    hass.services.async_register(
        DOMAIN,
        SERVICE_GENERATE_REVIEW,
        _generate_review,
        schema=SERVICE_SCHEMA,
        supports_response=SupportsResponse.OPTIONAL,
    )
    return True


@callback
def _same_device_sensors(hass: HomeAssistant, mapped: dict[str, str]) -> dict[str, str]:
    """Find the page-only sensors on the device that holds the sleep sensor.

    Only that device is searched, so another person's phone is never picked.
    """
    registry = er.async_get(hass)
    anchor = mapped.get(CONF_SLEEP) or next(iter(mapped.values()), None)
    entity = registry.async_get(anchor) if anchor else None
    if entity is None or entity.device_id is None:
        return {}
    siblings = [e.entity_id for e in er.async_entries_for_device(registry, entity.device_id)]
    found = suggest_sensors(siblings)
    return {key: found[key] for key in PAGE_ONLY_KEYS if key in found and key not in mapped}


async def async_migrate_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Migrate older config entries."""
    if entry.version > 2:
        return False
    if entry.version == 1:
        # Version 0.1 had one "daily" review at a fixed time. It becomes the sleep
        # report (written after you wake up). The new day report starts disabled
        # so an update never adds a notification you did not ask for.
        options = dict(entry.options)
        if LEGACY_DAILY_ENABLED in options:
            options[CONF_SLEEP_ENABLED] = options.pop(LEGACY_DAILY_ENABLED)
        options.pop(LEGACY_DAILY_TIME, None)
        options.setdefault("day_enabled", False)
        hass.config_entries.async_update_entry(entry, options=options, version=2)
        _LOGGER.debug("Migrated Health Coach entry %s to version 2", entry.entry_id)
    if entry.minor_version < 2:
        # Runs once, so a sensor you remove later stays removed.
        mapped = sensor_map_for_entry(entry)
        options = dict(entry.options)
        if added := _same_device_sensors(hass, mapped):
            options[CONF_SENSORS] = {**mapped, **added}
        hass.config_entries.async_update_entry(entry, options=options, minor_version=2)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: HealthCoachConfigEntry) -> bool:
    """Set up Health Coach from a config entry."""
    manager = HealthCoachManager(hass, entry)
    await manager.async_load()
    entry.runtime_data = manager
    entry.async_on_unload(manager.async_schedule())
    manager.overview = Overview(hass, manager)
    await manager.overview.async_refresh()
    entry.async_on_unload(manager.overview.async_start())
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    await async_update_panel(hass)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: HealthCoachConfigEntry) -> bool:
    """Unload a config entry."""
    unloaded = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unloaded:
        # A reload adds it again; a removed or disabled entry leaves no page behind.
        await async_update_panel(hass, exclude_entry_id=entry.entry_id)
    return unloaded
