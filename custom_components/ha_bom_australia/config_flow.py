"""Config flow for BOM.

A location is chosen by name/postcode search (``resolve_place``), or from a
coordinate (``resolve_coordinate``, NEW_API.md §3.3) taken either from Home
Assistant's home or entered directly, then resolved to the grid cell, nearest
station and area codes the collector polls.
"""
from __future__ import annotations

import logging
from typing import Any

import voluptuous as vol
from homeassistant import config_entries, exceptions
from homeassistant.const import CONF_LATITUDE, CONF_LONGITUDE
from homeassistant.core import callback
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .const import (
    CONF_AACS,
    CONF_CAPABILITY_RESOLVED,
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
    CONF_STATION_MANUAL,
    CONF_TIMEZONE,
    CONF_WARNINGS_CREATE,
    CONF_WARNINGS_MONITORED,
    CONF_WEATHER_NAME,
    DOMAIN,
    FORECAST_DEFAULT_SENSORS,
    FORECAST_SENSOR_TYPES,
    OBSERVATION_DEFAULT_OFF_SENSORS,
    OBSERVATION_SENSOR_TYPES,
    WARNING_TYPES,
)
from .PyBoM.collector import (
    resolve_coordinate,
    resolve_place,
    resolve_stations,
    search_locations,
)

_LOGGER = logging.getLogger(__name__)

CONF_SEARCH = "search"

# Sentinel option id for "revert to auto-selection" in the station picker.
STATION_AUTO = "__auto__"


def _candidate_label(candidate: dict[str, Any]) -> str:
    """Describe a search candidate for the selection dropdown."""
    parts = [candidate.get("name") or "Unknown"]
    state = candidate.get("state")
    postcode = (candidate.get("postcode") or {}).get("name")
    suffix = " ".join(p for p in (state, postcode) if p)
    if suffix:
        parts.append(f"({suffix})")
    return " ".join(parts)


def _identifiers_to_data(identifiers: dict[str, Any]) -> dict[str, Any]:
    """Map resolved identifiers onto config entry data keys."""
    return {
        CONF_LATITUDE: identifiers.get("latitude"),
        CONF_LONGITUDE: identifiers.get("longitude"),
        CONF_PLACE_ID: identifiers.get("place_id"),
        CONF_GRID_X: identifiers.get("grid_x"),
        CONF_GRID_Y: identifiers.get("grid_y"),
        CONF_STATION: identifiers.get("station"),
        CONF_AACS: identifiers.get("aacs") or [],
        CONF_TIMEZONE: identifiers.get("timezone"),
        # resolve_place/resolve_coordinate already apply the temperature filter,
        # so a freshly resolved entry never needs the one-time re-resolve.
        CONF_CAPABILITY_RESOLVED: True,
        CONF_STATION_MANUAL: bool(identifiers.get("station_manual", False)),
    }


def _default_prefix(location_name: str) -> str:
    """Return the default entity prefix for a location name."""
    return f"bom_{location_name.lower().replace(' ', '_').replace('-', '_')}"


def _valid_coordinates(latitude: Any, longitude: Any) -> bool:
    """True for finite numeric coordinates within geographic bounds."""
    return (
        isinstance(latitude, (int, float))
        and not isinstance(latitude, bool)
        and isinstance(longitude, (int, float))
        and not isinstance(longitude, bool)
        and -90 <= latitude <= 90
        and -180 <= longitude <= 180
    )


class _LocationSearchMixin:
    """Shared location search + selection + prefix + sensor steps.

    The config flow and the options flow use the same screens; only how they
    seed defaults and finish differs, which the subclasses provide.
    """

    # Populated by the search steps.
    candidates: list[dict[str, Any]]
    identifiers: dict[str, Any]
    location_name: str
    has_observations: bool
    data: dict[str, Any]
    # Set once the user pins a station by hand, for the picker's default selection.
    _station_manual: bool = False

    def _session(self):
        return async_get_clientsession(self.hass)

    async def _run_search(self, search: str) -> tuple[str | None, str | None]:
        """Search for a place name/postcode.

        Returns ``(step, error)``: ``("select", None)`` to show the chooser,
        ``("resolved", None)`` when a lone result was resolved, or
        ``(None, error_key)`` on failure.
        """
        try:
            candidates = await search_locations(self._session(), search.strip())
        except Exception:  # noqa: BLE001
            _LOGGER.exception("Error searching BOM locations for %r", search)
            return None, "cannot_connect"
        if not candidates:
            return None, "no_results"
        self.candidates = candidates
        if len(candidates) == 1:
            error = await self._resolve(candidates[0]["id"])
            return (None, error) if error else ("resolved", None)
        return "select", None

    async def _resolve(self, place_id: str) -> str | None:
        """Resolve a place id to identifiers, returning an error key or None."""
        try:
            identifiers = await resolve_place(self._session(), place_id)
        except Exception:  # noqa: BLE001
            _LOGGER.exception("Error resolving BOM place %s", place_id)
            return "cannot_connect"
        return self._accept(identifiers)

    async def _resolve_coordinate(self, latitude: float, longitude: float) -> str | None:
        """Resolve a coordinate to identifiers, returning an error key or None."""
        try:
            identifiers = await resolve_coordinate(self._session(), latitude, longitude)
        except Exception:  # noqa: BLE001
            _LOGGER.exception(
                "Error resolving BOM coordinate %s,%s", latitude, longitude
            )
            return "cannot_connect"
        return self._accept(identifiers)

    def _accept(self, identifiers: dict[str, Any] | None) -> str | None:
        """Store resolved identifiers, or return an error key if unusable."""
        if not identifiers or not identifiers.get("grid_x"):
            return "bad_location"
        self.identifiers = identifiers
        self.location_name = identifiers.get("name") or "Unknown"
        self.has_observations = bool(identifiers.get("station"))
        return None

    async def async_step_home(self, user_input: dict[str, Any] | None = None) -> Any:
        """Use Home Assistant's home coordinate, resolved to the nearest BOM town."""
        latitude = self.hass.config.latitude
        longitude = self.hass.config.longitude
        error: str | None = "bad_location"
        if latitude is not None and longitude is not None:
            error = await self._resolve_coordinate(latitude, longitude)
        if not error:
            return await self.async_step_station()

        return self.async_show_form(
            step_id="home",
            data_schema=vol.Schema({}),
            errors={"base": error},
            description_placeholders={
                "latitude": str(round(latitude, 4)) if latitude is not None else "?",
                "longitude": str(round(longitude, 4)) if longitude is not None else "?",
            },
        )

    def _coordinate_defaults(self) -> tuple[Any, Any]:
        """Starting point for the coordinate form. Options overrides with its own."""
        return self.hass.config.latitude, self.hass.config.longitude

    async def async_step_coordinates(
        self, user_input: dict[str, Any] | None = None
    ) -> Any:
        """Enter a latitude/longitude and resolve it to the nearest BOM town."""
        latitude, longitude = self._coordinate_defaults()
        errors: dict[str, str] = {}
        if user_input is not None:
            latitude = user_input[CONF_LATITUDE]
            longitude = user_input[CONF_LONGITUDE]
            if not _valid_coordinates(latitude, longitude):
                errors["base"] = "bad_coordinates"
            else:
                error = await self._resolve_coordinate(latitude, longitude)
                if error:
                    errors["base"] = error
                else:
                    return await self.async_step_station()

        return self.async_show_form(
            step_id="coordinates",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_LATITUDE, default=latitude): vol.Coerce(float),
                    vol.Required(CONF_LONGITUDE, default=longitude): vol.Coerce(float),
                }
            ),
            errors=errors,
        )

    async def async_step_search(self, user_input: dict[str, Any] | None = None) -> Any:
        """Search for a location by name or postcode."""
        errors: dict[str, str] = {}
        if user_input is not None:
            search = (user_input.get(CONF_SEARCH) or "").strip()
            if not search:
                errors["base"] = "search_required"
            else:
                step, error = await self._run_search(search)
                if error:
                    errors["base"] = error
                elif step == "select":
                    return await self.async_step_select_location()
                else:
                    return await self.async_step_station()

        return self.async_show_form(
            step_id="search",
            data_schema=vol.Schema({vol.Required(CONF_SEARCH): str}),
            errors=errors,
        )

    async def async_step_select_location(
        self, user_input: dict[str, Any] | None = None
    ) -> Any:
        """Pick a place from the search results."""
        errors: dict[str, str] = {}
        if user_input is not None:
            error = await self._resolve(user_input["location_id"])
            if error:
                errors["base"] = error
            else:
                return await self.async_step_station()

        return self.async_show_form(
            step_id="select_location",
            data_schema=self._selection_schema(),
            errors=errors,
        )

    def _selection_schema(self) -> vol.Schema:
        options = {c["id"]: _candidate_label(c) for c in self.candidates}
        return vol.Schema({vol.Required("location_id"): vol.In(options)})

    async def async_step_station(self, user_input: dict[str, Any] | None = None) -> Any:
        """Choose the observation station, defaulting to auto-selection.

        Lists every nearby station, asterisking those that report air temperature.
        Skipped when the location has no station or no alternative to the nearest,
        so the common path is one extra Next at most.
        """
        place_id = self.identifiers.get("place_id")
        if self.has_observations and place_id and not hasattr(self, "_station_cache"):
            try:
                self._station_cache = await resolve_stations(self._session(), place_id)
            except Exception:  # noqa: BLE001
                _LOGGER.exception("Error resolving stations for place %s", place_id)
                self._station_cache = None

        cache = getattr(self, "_station_cache", None) or {}
        candidates = cache.get("candidates") or []
        auto_station = cache.get("auto_station") or self.identifiers.get("station")
        if not self.has_observations or len(candidates) <= 1:
            return await self.async_step_weather_name()

        def label(candidate: dict[str, Any]) -> str:
            distance_km = round((candidate.get("distance") or 0) / 1000, 1)
            star = " *" if candidate.get("temperature") else ""
            return f"{candidate.get('name') or candidate['id']} — {distance_km} km{star}"

        auto_name = next((c.get("name") for c in candidates if c["id"] == auto_station), None)
        options = {
            STATION_AUTO: f"Auto — {auto_name} *" if auto_name else "Auto (nearest with temperature)"
        }
        options.update({c["id"]: label(c) for c in candidates})

        if user_input is not None:
            choice = user_input["station_id"]
            if choice == STATION_AUTO:
                self.identifiers["station"] = auto_station
                self._station_manual = False
            else:
                self.identifiers["station"] = choice
                self.identifiers["station_name"] = next(
                    (c.get("name") for c in candidates if c["id"] == choice), None
                )
                self._station_manual = True
            self.identifiers["station_manual"] = self._station_manual
            return await self.async_step_weather_name()

        current = self.identifiers.get("station")
        default = current if self._station_manual and current in options else STATION_AUTO
        return self.async_show_form(
            step_id="station",
            data_schema=vol.Schema(
                {vol.Required("station_id", default=default): vol.In(options)}
            ),
            description_placeholders={"location_name": self.location_name},
        )

    def _prefix_placeholders(self, default_prefix: str) -> dict[str, str]:
        if self.has_observations:
            station_name = self.identifiers.get("station_name") or "Unknown"
            station_id = self.identifiers.get("station") or "Unknown"
        else:
            station_name = "None (forecasts and warnings only)"
            station_id = "N/A"
        return {
            "location_name": self.location_name,
            "default_prefix": default_prefix,
            "station_name": station_name,
            "station_id": str(station_id),
        }


class ConfigFlow(_LocationSearchMixin, config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for BOM."""

    VERSION = 4

    @staticmethod
    @callback
    def async_get_options_flow(
        config_entry: config_entries.ConfigEntry,
    ) -> config_entries.OptionsFlow:
        return BomOptionsFlow(config_entry)

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> Any:
        """Choose how to set the location: home, search, or explicit coordinates."""
        self.data = {}
        return self.async_show_menu(
            step_id="user",
            menu_options=["home", "search", "coordinates"],
        )

    async def async_step_weather_name(
        self, user_input: dict[str, Any] | None = None
    ) -> Any:
        """Choose the entity prefix."""
        default_prefix = _default_prefix(self.location_name)
        errors: dict[str, str] = {}
        if user_input is not None:
            self.data.update(_identifiers_to_data(self.identifiers))
            self.data[CONF_ENTITY_PREFIX] = user_input[CONF_ENTITY_PREFIX]
            self.data[CONF_WEATHER_NAME] = self.location_name
            return await self.async_step_sensors_create()

        return self.async_show_form(
            step_id="weather_name",
            data_schema=vol.Schema(
                {vol.Required(CONF_ENTITY_PREFIX, default=default_prefix): str}
            ),
            errors=errors,
            description_placeholders=self._prefix_placeholders(default_prefix),
        )

    async def async_step_sensors_create(
        self, user_input: dict[str, Any] | None = None
    ) -> Any:
        """Choose which groups of sensors to create."""
        observations_default = getattr(self, "has_observations", True)
        data_schema = vol.Schema(
            {
                vol.Required(CONF_OBSERVATIONS_CREATE, default=observations_default): bool,
                vol.Required(CONF_FORECASTS_CREATE, default=True): bool,
                vol.Required(CONF_WARNINGS_CREATE, default=True): bool,
            }
        )
        if user_input is not None:
            self.data.update(user_input)
            if self.data[CONF_OBSERVATIONS_CREATE]:
                return await self.async_step_observations_monitored()
            if self.data[CONF_WARNINGS_CREATE]:
                return await self.async_step_warnings_monitored()
            if self.data[CONF_FORECASTS_CREATE]:
                return await self.async_step_forecasts_monitored()
            return self.async_create_entry(title=self.location_name, data=self.data)

        return self.async_show_form(step_id="sensors_create", data_schema=data_schema)

    async def async_step_observations_monitored(
        self, user_input: dict[str, Any] | None = None
    ) -> Any:
        """Choose which observation sensors to create."""
        if user_input is not None:
            self.data[CONF_OBSERVATIONS_MONITORED] = [
                key for key, value in user_input.items() if value is True
            ]
            if self.data[CONF_WARNINGS_CREATE]:
                return await self.async_step_warnings_monitored()
            if self.data[CONF_FORECASTS_CREATE]:
                return await self.async_step_forecasts_monitored()
            return self.async_create_entry(title=self.location_name, data=self.data)

        schema = {
            vol.Optional(s.key, default=(s.key not in OBSERVATION_DEFAULT_OFF_SENSORS)): bool
            for s in OBSERVATION_SENSOR_TYPES
        }
        return self.async_show_form(
            step_id="observations_monitored", data_schema=vol.Schema(schema)
        )

    async def async_step_warnings_monitored(
        self, user_input: dict[str, Any] | None = None
    ) -> Any:
        """Choose which warning types to monitor."""
        if user_input is not None:
            self.data[CONF_WARNINGS_MONITORED] = [
                key for key, value in user_input.items() if value is True
            ]
            if self.data[CONF_FORECASTS_CREATE]:
                return await self.async_step_forecasts_monitored()
            return self.async_create_entry(title=self.location_name, data=self.data)

        schema = {
            vol.Optional(w, default=info.get("default", True)): bool
            for w, info in WARNING_TYPES.items()
        }
        return self.async_show_form(
            step_id="warnings_monitored", data_schema=vol.Schema(schema)
        )

    async def async_step_forecasts_monitored(
        self, user_input: dict[str, Any] | None = None
    ) -> Any:
        """Choose which forecast sensors to create and how many days."""
        if user_input is not None:
            forecast_days = user_input.pop(CONF_FORECASTS_DAYS)
            self.data[CONF_FORECASTS_MONITORED] = [
                key for key, value in user_input.items() if value is True
            ]
            self.data[CONF_FORECASTS_DAYS] = list(range(0, forecast_days + 1))
            return self.async_create_entry(title=self.location_name, data=self.data)

        schema = {
            vol.Optional(s.key, default=(s.key in FORECAST_DEFAULT_SENSORS)): bool
            for s in FORECAST_SENSOR_TYPES
        }
        schema[vol.Required(CONF_FORECASTS_DAYS, default=5)] = vol.All(
            vol.Coerce(int), vol.Range(min=0, max=7)
        )
        return self.async_show_form(
            step_id="forecasts_monitored", data_schema=vol.Schema(schema)
        )


class BomOptionsFlow(_LocationSearchMixin, config_entries.OptionsFlow):
    """Handle options: optionally change location, then re-pick sensors."""

    def __init__(self, config_entry: config_entries.ConfigEntry) -> None:
        """Initialise the options flow."""
        super().__init__()
        self.data: dict[str, Any] = {}
        self._entry = config_entry

    def _setting(self, key: str, default: Any = None) -> Any:
        return self._entry.options.get(key, self._entry.data.get(key, default))

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> Any:
        """Keep the current location, or change it by home, search or coordinates."""
        return self.async_show_menu(
            step_id="init",
            menu_options=["keep", "home", "search", "coordinates"],
        )

    async def async_step_keep(self, user_input: dict[str, Any] | None = None) -> Any:
        """Keep the location; offer the station picker, then re-pick sensors."""
        self.identifiers = {
            "name": self._setting(CONF_WEATHER_NAME, "Unknown"),
            "latitude": self._setting(CONF_LATITUDE),
            "longitude": self._setting(CONF_LONGITUDE),
            "timezone": self._setting(CONF_TIMEZONE),
            "place_id": self._setting(CONF_PLACE_ID),
            "grid_x": self._setting(CONF_GRID_X),
            "grid_y": self._setting(CONF_GRID_Y),
            "station": self._setting(CONF_STATION),
            "aacs": self._setting(CONF_AACS, []),
            "station_manual": bool(self._setting(CONF_STATION_MANUAL)),
        }
        self.location_name = self.identifiers["name"]
        self.has_observations = bool(self.identifiers.get("station"))
        self._station_manual = bool(self._setting(CONF_STATION_MANUAL))
        return await self.async_step_station()

    def _coordinate_defaults(self) -> tuple[Any, Any]:
        """Start the coordinate form at the current location, or Home if unset."""
        latitude = self._setting(CONF_LATITUDE)
        longitude = self._setting(CONF_LONGITUDE)
        if not _valid_coordinates(latitude, longitude):
            return super()._coordinate_defaults()
        return latitude, longitude

    async def async_step_weather_name(
        self, user_input: dict[str, Any] | None = None
    ) -> Any:
        """Choose the entity prefix (defaults to the existing one)."""
        existing_prefix = self._setting(CONF_ENTITY_PREFIX)
        default_prefix = existing_prefix or _default_prefix(self.location_name)
        if user_input is not None:
            self.data.update(_identifiers_to_data(self.identifiers))
            self.data[CONF_ENTITY_PREFIX] = user_input[CONF_ENTITY_PREFIX]
            self.data[CONF_WEATHER_NAME] = self.location_name
            return await self.async_step_sensors_create()

        return self.async_show_form(
            step_id="weather_name",
            data_schema=vol.Schema(
                {vol.Required(CONF_ENTITY_PREFIX, default=default_prefix): str}
            ),
            description_placeholders=self._prefix_placeholders(default_prefix),
        )

    async def async_step_sensors_create(
        self, user_input: dict[str, Any] | None = None
    ) -> Any:
        """Choose which groups of sensors to create."""
        data_schema = vol.Schema(
            {
                vol.Required(
                    CONF_OBSERVATIONS_CREATE,
                    default=self._setting(CONF_OBSERVATIONS_CREATE, True),
                ): bool,
                vol.Required(
                    CONF_FORECASTS_CREATE,
                    default=self._setting(CONF_FORECASTS_CREATE, True),
                ): bool,
                vol.Required(
                    CONF_WARNINGS_CREATE,
                    default=self._setting(CONF_WARNINGS_CREATE, True),
                ): bool,
            }
        )
        if user_input is not None:
            self.data.update(user_input)
            if self.data[CONF_OBSERVATIONS_CREATE]:
                return await self.async_step_observations_monitored()
            if self.data[CONF_WARNINGS_CREATE]:
                return await self.async_step_warnings_monitored()
            if self.data[CONF_FORECASTS_CREATE]:
                return await self.async_step_forecasts_monitored()
            return self.async_create_entry(title=self.location_name, data=self.data)

        return self.async_show_form(step_id="sensors_create", data_schema=data_schema)

    async def async_step_observations_monitored(
        self, user_input: dict[str, Any] | None = None
    ) -> Any:
        """Choose which observation sensors to create."""
        current = self._setting(CONF_OBSERVATIONS_MONITORED, [])
        if user_input is not None:
            self.data[CONF_OBSERVATIONS_MONITORED] = [
                key for key, value in user_input.items() if value is True
            ]
            if self.data[CONF_WARNINGS_CREATE]:
                return await self.async_step_warnings_monitored()
            if self.data[CONF_FORECASTS_CREATE]:
                return await self.async_step_forecasts_monitored()
            return self.async_create_entry(title=self.location_name, data=self.data)

        schema = {
            vol.Optional(
                s.key,
                default=(
                    s.key in current
                    if current
                    else s.key not in OBSERVATION_DEFAULT_OFF_SENSORS
                ),
            ): bool
            for s in OBSERVATION_SENSOR_TYPES
        }
        return self.async_show_form(
            step_id="observations_monitored", data_schema=vol.Schema(schema)
        )

    async def async_step_warnings_monitored(
        self, user_input: dict[str, Any] | None = None
    ) -> Any:
        """Choose which warning types to monitor."""
        current = self._setting(CONF_WARNINGS_MONITORED, list(WARNING_TYPES))
        if user_input is not None:
            self.data[CONF_WARNINGS_MONITORED] = [
                key for key, value in user_input.items() if value is True
            ]
            if self.data[CONF_FORECASTS_CREATE]:
                return await self.async_step_forecasts_monitored()
            return self.async_create_entry(title=self.location_name, data=self.data)

        schema = {
            vol.Optional(w, default=(w in current if current else True)): bool
            for w in WARNING_TYPES
        }
        return self.async_show_form(
            step_id="warnings_monitored", data_schema=vol.Schema(schema)
        )

    async def async_step_forecasts_monitored(
        self, user_input: dict[str, Any] | None = None
    ) -> Any:
        """Choose which forecast sensors to create and how many days."""
        current = self._setting(CONF_FORECASTS_MONITORED, [])
        current_days = self._setting(CONF_FORECASTS_DAYS, [0, 1, 2, 3, 4, 5])
        default_days = max(current_days) if isinstance(current_days, list) and current_days else 5
        if user_input is not None:
            forecast_days = user_input.pop(CONF_FORECASTS_DAYS)
            self.data[CONF_FORECASTS_MONITORED] = [
                key for key, value in user_input.items() if value is True
            ]
            self.data[CONF_FORECASTS_DAYS] = list(range(0, forecast_days + 1))
            return self.async_create_entry(title=self.location_name, data=self.data)

        schema = {
            vol.Optional(
                s.key,
                default=(s.key in current if current else s.key in FORECAST_DEFAULT_SENSORS),
            ): bool
            for s in FORECAST_SENSOR_TYPES
        }
        schema[vol.Required(CONF_FORECASTS_DAYS, default=default_days)] = vol.All(
            vol.Coerce(int), vol.Range(min=0, max=7)
        )
        return self.async_show_form(
            step_id="forecasts_monitored", data_schema=vol.Schema(schema)
        )


class CannotConnect(exceptions.HomeAssistantError):
    """Error to indicate we cannot connect."""
