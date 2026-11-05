# SPDX-FileCopyrightText: 2026 gurrier <https://github.com/gurrier>
# SPDX-License-Identifier: GPL-3.0-only

"""The Lifeblood blood supply levels integration."""

from __future__ import annotations

import logging

from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers import entity_registry as er
from homeassistant.loader import async_get_integration

from .const import ALL_BLOOD_TYPES, CONF_REGION, DOMAIN, selected_blood_types
from .coordinator import LifebloodConfigEntry, LifebloodDataUpdateCoordinator

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)

PLATFORMS = [Platform.SENSOR]

_LOGGER = logging.getLogger(__name__)


def _async_migrate_plasma_supply(
    hass: HomeAssistant, config_entry: LifebloodConfigEntry
) -> None:
    """Rename the 0.1.0 "Plasma supply" sensor to "Plasma shortfall" in place.

    Renaming the unique_id keeps the existing entity (and its history)
    rather than leaving the old one orphaned beside a new duplicate. The
    entity_id is renamed too, but only if it's still the generated one - an
    entity_id someone has chosen themselves is left alone.
    """
    region = config_entry.data[CONF_REGION]
    registry = er.async_get(hass)
    old_entity_id = registry.async_get_entity_id(
        Platform.SENSOR, DOMAIN, f"{region}_plasma_supply"
    )
    if old_entity_id is None:
        return

    new_unique_id = f"{region}_plasma_shortfall"
    if registry.async_get_entity_id(Platform.SENSOR, DOMAIN, new_unique_id):
        # Both exist (a restored backup, say). Renaming onto a unique_id
        # that's taken raises and would block setup every start; the newer
        # entity is the live one, so drop the stale original instead.
        _LOGGER.info("Removing stale Lifeblood entity %s", old_entity_id)
        registry.async_remove(old_entity_id)
        return

    updates: dict[str, str] = {"new_unique_id": new_unique_id}
    if old_entity_id.endswith("_plasma_supply"):
        new_entity_id = old_entity_id.removesuffix("_plasma_supply") + "_plasma_shortfall"
        if registry.async_get(new_entity_id) is None:
            updates["new_entity_id"] = new_entity_id
    _LOGGER.info("Migrating Lifeblood %s to plasma shortfall", old_entity_id)
    registry.async_update_entity(old_entity_id, **updates)


def _async_remove_deselected_entities(
    hass: HomeAssistant, config_entry: LifebloodConfigEntry
) -> None:
    """Drop registry entries for blood types no longer selected.

    Without this, unticking a type in the options leaves its entity behind
    as permanently "unavailable" rather than removing it.
    """
    region = config_entry.data[CONF_REGION]
    keep = set(selected_blood_types(config_entry))
    registry = er.async_get(hass)
    for entry in er.async_entries_for_config_entry(registry, config_entry.entry_id):
        prefix = f"{region}_"
        if not entry.unique_id.startswith(prefix):
            continue
        blood_type = entry.unique_id.removeprefix(prefix)
        # Plasma shortfall rides along with the plasma level sensor.
        blood_type = blood_type.removesuffix("_shortfall")
        if blood_type in ALL_BLOOD_TYPES and blood_type not in keep:
            _LOGGER.debug("Removing deselected Lifeblood entity %s", entry.entity_id)
            registry.async_remove(entry.entity_id)


async def async_setup_entry(hass: HomeAssistant, config_entry: LifebloodConfigEntry) -> bool:
    """Set up Lifeblood from a config entry."""
    integration = await async_get_integration(hass, DOMAIN)
    version = str(integration.version) if integration.version else "unknown"

    coordinator = LifebloodDataUpdateCoordinator(hass, config_entry, version)
    await coordinator.async_config_entry_first_refresh()
    config_entry.runtime_data = coordinator

    _async_migrate_plasma_supply(hass, config_entry)
    _async_remove_deselected_entities(hass, config_entry)

    await hass.config_entries.async_forward_entry_setups(config_entry, PLATFORMS)
    config_entry.async_on_unload(config_entry.add_update_listener(_async_update_listener))
    return True


async def _async_update_listener(hass: HomeAssistant, config_entry: LifebloodConfigEntry) -> None:
    """Reload when the selected blood types change."""
    await hass.config_entries.async_reload(config_entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, config_entry: LifebloodConfigEntry) -> bool:
    """Unload a config entry."""
    return await hass.config_entries.async_unload_platforms(config_entry, PLATFORMS)
