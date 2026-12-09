"""The BOM integration."""
from __future__ import annotations

import logging
from datetime import timedelta
from typing import Any, Final

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_LATITUDE, CONF_LONGITUDE
from homeassistant.core import Event, HomeAssistant, callback
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers import debounce
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers import issue_registry as ir
from homeassistant.helpers.storage import Store
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator

from .const import (
    COLLECTOR,
    CONF_AACS,
    CONF_ENTITY_PREFIX,
    CONF_FORECASTS_CREATE,
    CONF_FORECASTS_DAYS,
    CONF_FORECASTS_MONITORED,
    CONF_GRID_X,
    CONF_GRID_Y,
    CONF_OBSERVATIONS_CREATE,
    CONF_OBSERVATIONS_MONITORED,
    CONF_PLACE_ID,
    CONF_STATION,
    CONF_TIMEZONE,
    CONF_WARNINGS_CREATE,
    CONF_WARNINGS_MONITORED,
    CONF_WEATHER_NAME,
    COORDINATOR,
    DAY_INDEPENDENT_FORECAST_SENSORS,
    DOMAIN,
    FORECAST_SENSOR_TYPES,
    LAST_UPDATED_SENSOR,
    OBSERVATION_SENSOR_TYPES,
    UPDATE_LISTENER,
    WARNING_TYPES,
    WARNINGS_SENSOR,
    entity_unique_id,
    forecast_unique_id,
    warning_unique_id,
)
from .PyBoM.collector import Collector, resolve_place, search_locations
from .PyBoM.const import grid_cell

_LOGGER = logging.getLogger(__name__)

PLATFORMS = ["binary_sensor", "sensor", "weather"]

DEFAULT_SCAN_INTERVAL = timedelta(minutes=5)
DEBOUNCE_TIME: Final[int] = 60  # in seconds

# Config flow only - no YAML configuration
CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)


async def async_setup(hass: HomeAssistant, config: dict[str, Any]) -> bool:
    """Set up the BOM component."""
    hass.data.setdefault(DOMAIN, {})
    return True


async def async_migrate_entry(hass: HomeAssistant, config_entry: ConfigEntry) -> bool:
    """Migrate old entry."""
    _LOGGER.debug("Migrating from version %s", config_entry.version)

    if config_entry.version == 1:
        # Migrate from v1 to v2
        # Old v1 used forecasts_basename, new v2 uses weather_name
        new = {**config_entry.data}
        if "forecasts_basename" in new:
            new[CONF_WEATHER_NAME] = config_entry.data["forecasts_basename"]

        hass.config_entries.async_update_entry(config_entry, data=new, version=2)

    if config_entry.version == 2:
        # Migrate from v2 (old geohash API) to v3 (bom.gov.au website API).
        # The old entry has only a coordinate; derive the forecast grid cell so
        # forecasts and warnings work immediately. The observation station and
        # area codes need a place id the website API cannot derive from a
        # coordinate (NEW_API.md §3.3); async_setup_entry resolves those from the
        # saved location name on first run, or raises a Repair if it can't.
        new = {**config_entry.data}
        latitude = new.get(CONF_LATITUDE)
        longitude = new.get(CONF_LONGITUDE)
        if latitude is not None and longitude is not None and CONF_GRID_X not in new:
            grid_x, grid_y = grid_cell(latitude, longitude)
            new[CONF_GRID_X] = grid_x
            new[CONF_GRID_Y] = grid_y
        hass.config_entries.async_update_entry(config_entry, data=new, version=3)

    _LOGGER.info("Migration to version %s successful", config_entry.version)
    return True


def _collector_kwargs(entry: ConfigEntry) -> dict[str, Any]:
    """Build the Collector keyword arguments from a config entry's stored data."""
    data = entry.data
    return {
        "latitude": data.get(CONF_LATITUDE),
        "longitude": data.get(CONF_LONGITUDE),
        "name": data.get(CONF_WEATHER_NAME),
        "timezone": data.get(CONF_TIMEZONE),
        "place_id": data.get(CONF_PLACE_ID),
        "grid_x": data.get(CONF_GRID_X),
        "grid_y": data.get(CONF_GRID_Y),
        "station": data.get(CONF_STATION),
        "aacs": data.get(CONF_AACS) or [],
    }


_REPAIR_ISSUE = "reconfigure_required"


async def _ensure_resolved(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Resolve a migrated entry's place identifiers from its saved location name.

    A v2 entry carries only a coordinate. The website API needs a place id to
    reach observations and fire danger, which it will not give for a coordinate,
    so the saved location name is searched and the closest match resolved. On
    success the identifiers are persisted and any reconfigure Repair is cleared;
    on failure a Repair asks the user to reconfigure (observations and fire
    danger stay unavailable until they do, but forecasts and warnings work).
    """
    data = entry.data
    if data.get(CONF_PLACE_ID):
        ir.async_delete_issue(hass, DOMAIN, f"{_REPAIR_ISSUE}_{entry.entry_id}")
        return

    name = data.get(CONF_WEATHER_NAME)
    latitude = data.get(CONF_LATITUDE)
    longitude = data.get(CONF_LONGITUDE)
    identifiers = None
    if name:
        session = async_get_clientsession(hass)
        try:
            candidates = await search_locations(session, name)
            best = _closest_candidate(candidates, latitude, longitude)
            if best:
                identifiers = await resolve_place(session, best["id"])
        except Exception as err:  # noqa: BLE001 - never block setup on resolution
            _LOGGER.warning("Could not auto-resolve %s to a BOM place: %s", name, err)

    if identifiers and identifiers.get("place_id"):
        new = {
            **data,
            CONF_PLACE_ID: identifiers.get("place_id"),
            CONF_GRID_X: identifiers.get("grid_x"),
            CONF_GRID_Y: identifiers.get("grid_y"),
            CONF_STATION: identifiers.get("station"),
            CONF_AACS: identifiers.get("aacs") or [],
            CONF_TIMEZONE: identifiers.get("timezone"),
        }
        hass.config_entries.async_update_entry(entry, data=new)
        ir.async_delete_issue(hass, DOMAIN, f"{_REPAIR_ISSUE}_{entry.entry_id}")
        _LOGGER.info("Auto-resolved %s to BOM place %s", name, identifiers.get("place_id"))
    else:
        ir.async_create_issue(
            hass,
            DOMAIN,
            f"{_REPAIR_ISSUE}_{entry.entry_id}",
            is_fixable=False,
            severity=ir.IssueSeverity.WARNING,
            translation_key=_REPAIR_ISSUE,
            translation_placeholders={"name": entry.title or name or "BOM"},
        )


def _closest_candidate(
    candidates: list[dict[str, Any]], latitude: float | None, longitude: float | None
) -> dict[str, Any] | None:
    """Return the search candidate nearest a coordinate, or the first one."""
    if not candidates:
        return None
    if latitude is None or longitude is None:
        return candidates[0]

    def distance_sq(candidate: dict[str, Any]) -> float:
        coordinate = candidate.get("coordinate") or {}
        clat = coordinate.get("latitude")
        clon = coordinate.get("longitude")
        if clat is None or clon is None:
            return float("inf")
        return (clat - latitude) ** 2 + (clon - longitude) ** 2

    return min(candidates, key=distance_sq)


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up BOM from a config entry."""
    # Migrated (v2) entries have no place id; resolve it from the saved name so
    # observations and fire danger come back without the user reconfiguring.
    await _ensure_resolved(hass, entry)

    collector = Collector(async_get_clientsession(hass), **_collector_kwargs(entry))

    coordinator = BomDataUpdateCoordinator(hass=hass, collector=collector, config_entry=entry)
    await coordinator.async_load_temps()

    hass_data = hass.data.setdefault(DOMAIN, {})
    hass_data[entry.entry_id] = {
        COLLECTOR: collector,
        COORDINATOR: coordinator,
    }

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    await coordinator.async_config_entry_first_refresh()

    update_listener = entry.add_update_listener(async_update_options)
    hass.data[DOMAIN][entry.entry_id][UPDATE_LISTENER] = update_listener

    return True


async def async_update_options(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Handle config entry updates."""
    await hass.config_entries.async_reload(entry.entry_id)


def _configured_unique_ids(entry: ConfigEntry) -> set[tuple[str, str]]:
    """Return (domain, unique id) for every entity the entry's settings create.

    This mirrors what the platforms' async_setup_entry builds, including their
    fallback from options to data: the initial config flow saves its selections
    to data, and options stays empty until the options flow is first saved.
    A unique id missing here is removed from the registry on every reload.
    """

    def setting(key: str, default: Any = None) -> Any:
        return entry.options.get(key, entry.data.get(key, default))

    location_name = setting(CONF_WEATHER_NAME, "Home")
    entity_prefix = setting(
        CONF_ENTITY_PREFIX,
        f"bom_{location_name.lower().replace(' ', '_').replace('-', '_')}",
    )

    keep = {
        ("weather", entity_prefix),
        # Created whatever was selected.
        ("sensor", entity_unique_id(entity_prefix, LAST_UPDATED_SENSOR)),
        ("sensor", entity_unique_id(entity_prefix, WARNINGS_SENSOR)),
    }

    # A stored selection can still name a sensor type that has since been
    # removed. sensor.py creates nothing for it, so neither is its entity kept.
    observation_keys = {description.key for description in OBSERVATION_SENSOR_TYPES}
    forecast_keys = {description.key for description in FORECAST_SENSOR_TYPES}

    if setting(CONF_OBSERVATIONS_CREATE) is True:
        for observation in setting(CONF_OBSERVATIONS_MONITORED) or []:
            if observation in observation_keys:
                keep.add(("sensor", entity_unique_id(entity_prefix, observation)))

    if setting(CONF_FORECASTS_CREATE) is True:
        forecast_days = setting(CONF_FORECASTS_DAYS, [])
        # Handle legacy integer format
        if isinstance(forecast_days, int):
            forecast_days = list(range(0, forecast_days + 1))
        elif not isinstance(forecast_days, list):
            forecast_days = []

        for forecast in setting(CONF_FORECASTS_MONITORED) or []:
            if forecast not in forecast_keys:
                continue
            if forecast in DAY_INDEPENDENT_FORECAST_SENSORS:
                # Created once, and only when day 0 is among the days.
                if 0 in forecast_days:
                    keep.add(("sensor", entity_unique_id(entity_prefix, forecast)))
            else:
                for day in forecast_days:
                    keep.add(("sensor", forecast_unique_id(entity_prefix, day, forecast)))

    if setting(CONF_WARNINGS_CREATE, False):
        for warning_type in setting(CONF_WARNINGS_MONITORED, list(WARNING_TYPES)):
            keep.add(("binary_sensor", warning_unique_id(entity_prefix, warning_type)))

    return keep


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Remove unconfigured entities and unload the config entry."""

    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)

    entities_to_keep = _configured_unique_ids(entry)
    _LOGGER.debug("Keeping %s", sorted(entities_to_keep))

    # remove any entities that are not configured
    entity_registry = er.async_get(hass)
    for entity in er.async_entries_for_config_entry(entity_registry, entry.entry_id):
        if (entity.domain, entity.unique_id) not in entities_to_keep:
            entity_registry.async_remove(entity_id=entity.entity_id)
            _LOGGER.debug("Removing %s from entity registry", entity.entity_id)

    if unload_ok:
        update_listener = hass.data[DOMAIN][entry.entry_id][UPDATE_LISTENER]
        update_listener()
        hass.data[DOMAIN].pop(entry.entry_id)

    return unload_ok


class BomDataUpdateCoordinator(DataUpdateCoordinator):
    """Data update coordinator for Bureau of Meteorology."""

    def __init__(self, hass: HomeAssistant, collector: Collector, config_entry: ConfigEntry) -> None:
        """Initialise the data update coordinator."""
        self.collector = collector
        self._store = Store(hass, version=1, key=f"{DOMAIN}.{collector.location_key}.temps")
        self._last_valid_temps: dict[str, float | None] = {}

        super().__init__(
            hass=hass,
            logger=_LOGGER,
            name=DOMAIN,
            config_entry=config_entry,
            update_method=self._async_update_with_persistence,
            update_interval=DEFAULT_SCAN_INTERVAL,
            request_refresh_debouncer=debounce.Debouncer(
                hass, _LOGGER, cooldown=DEBOUNCE_TIME, immediate=True
            ),
        )

        self.entity_registry_updated_unsub = self.hass.bus.async_listen(
            er.EVENT_ENTITY_REGISTRY_UPDATED, self.entity_registry_updated
        )

    async def async_shutdown(self) -> None:
        """Unsubscribe from entity registry events on shutdown."""
        self.entity_registry_updated_unsub()
        await super().async_shutdown()

    async def async_load_temps(self) -> None:
        """Load last valid temperature values from storage."""
        data = await self._store.async_load()
        if data:
            self._last_valid_temps = data
            _LOGGER.debug("Loaded saved temperatures: %s", self._last_valid_temps)

    async def async_save_temps(self) -> None:
        """Save last valid temperature values to storage."""
        await self._store.async_save(self._last_valid_temps)

    async def _async_update_with_persistence(self) -> None:
        """Update data and handle temperature and fire danger persistence."""
        # Call the original update method
        await self.collector.async_update()

        # After update, handle temperature and fire danger persistence for today's forecast
        if (
            self.collector.daily_forecasts_data
            and "data" in self.collector.daily_forecasts_data
            and len(self.collector.daily_forecasts_data["data"]) > 0
        ):
            today = self.collector.daily_forecasts_data["data"][0]
            temps_changed = False

            # If API returned null but we have saved values, use them
            if today.get("temp_min") is None and self._last_valid_temps.get("temp_min") is not None:
                today["temp_min"] = self._last_valid_temps["temp_min"]
                _LOGGER.debug(
                    "Restored temp_min from storage: %s", self._last_valid_temps["temp_min"]
                )

            if today.get("temp_max") is None and self._last_valid_temps.get("temp_max") is not None:
                today["temp_max"] = self._last_valid_temps["temp_max"]
                _LOGGER.debug(
                    "Restored temp_max from storage: %s", self._last_valid_temps["temp_max"]
                )

            if today.get("fire_danger") is None and self._last_valid_temps.get("fire_danger") is not None:
                today["fire_danger"] = self._last_valid_temps["fire_danger"]
                _LOGGER.debug(
                    "Restored fire_danger from storage: %s", self._last_valid_temps["fire_danger"]
                )

            if today.get("fire_danger_category") is None and self._last_valid_temps.get("fire_danger_category") is not None:
                today["fire_danger_category"] = self._last_valid_temps["fire_danger_category"]
                _LOGGER.debug(
                    "Restored fire_danger_category from storage: %s", self._last_valid_temps["fire_danger_category"]
                )

            # Save valid temp values for future use
            if today.get("temp_min") is not None:
                if self._last_valid_temps.get("temp_min") != today["temp_min"]:
                    self._last_valid_temps["temp_min"] = today["temp_min"]
                    temps_changed = True

            if today.get("temp_max") is not None:
                if self._last_valid_temps.get("temp_max") != today["temp_max"]:
                    self._last_valid_temps["temp_max"] = today["temp_max"]
                    temps_changed = True

            if today.get("fire_danger") is not None:
                if self._last_valid_temps.get("fire_danger") != today["fire_danger"]:
                    self._last_valid_temps["fire_danger"] = today["fire_danger"]
                    temps_changed = True

            if today.get("fire_danger_category") is not None:
                if self._last_valid_temps.get("fire_danger_category") != today["fire_danger_category"]:
                    self._last_valid_temps["fire_danger_category"] = today["fire_danger_category"]
                    temps_changed = True

            # Persist to storage if changed
            if temps_changed:
                await self.async_save_temps()
                _LOGGER.debug("Saved updated temperatures and fire danger: %s", self._last_valid_temps)

    @callback
    def entity_registry_updated(self, event: Event) -> None:
        """Handle entity registry update events."""
        if event.data["action"] == "remove":
            self.remove_empty_devices()

    def remove_empty_devices(self) -> None:
        """Remove devices with no entities."""
        entity_registry = er.async_get(self.hass)
        device_registry = dr.async_get(self.hass)
        device_list = dr.async_entries_for_config_entry(
            device_registry, self.config_entry.entry_id
        )

        for device_entry in device_list:
            entities = er.async_entries_for_device(
                entity_registry, device_entry.id, include_disabled_entities=True
            )

            if not entities:
                _LOGGER.debug("Removing orphaned device: %s", device_entry.name)
                device_registry.async_update_device(
                    device_entry.id, remove_config_entry_id=self.config_entry.entry_id
                )
