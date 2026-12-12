"""Config flow for ABC Emergency integration.

This module provides the configuration flow for setting up ABC Emergency
via the Home Assistant UI. Users can select instance types (State, Zone, or Person)
and configure each accordingly.
"""

from __future__ import annotations

import logging
from types import ModuleType
from typing import TYPE_CHECKING, Any

from homeassistant import data_entry_flow as _core_flow
from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlow,
)
from homeassistant.const import (
    CONF_LATITUDE,
    CONF_LONGITUDE,
)
from homeassistant.core import callback
from homeassistant.data_entry_flow import AbortFlow
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.selector import (
    EntitySelector,
    EntitySelectorConfig,
    LocationSelector,
    LocationSelectorConfig,
    NumberSelector,
    NumberSelectorConfig,
    NumberSelectorMode,
    SelectOptionDict,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
    TextSelector,
    TextSelectorConfig,
    TextSelectorType,
)
from homeassistant.util import slugify

from .api import ABCEmergencyClient
from .const import (
    CONF_ENTITY_SOURCE,
    CONF_INSTANCE_TYPE,
    CONF_PERSON_ENTITY_ID,
    CONF_PERSON_NAME,
    CONF_RADIUS_BUSHFIRE,
    CONF_RADIUS_EARTHQUAKE,
    CONF_RADIUS_FIRE,
    CONF_RADIUS_FLOOD,
    CONF_RADIUS_HEAT,
    CONF_RADIUS_OTHER,
    CONF_RADIUS_STORM,
    CONF_STATE,
    CONF_ZONE_NAME,
    DEFAULT_RADIUS_BUSHFIRE,
    DEFAULT_RADIUS_EARTHQUAKE,
    DEFAULT_RADIUS_FIRE,
    DEFAULT_RADIUS_FLOOD,
    DEFAULT_RADIUS_HEAT,
    DEFAULT_RADIUS_OTHER,
    DEFAULT_RADIUS_STORM,
    DOMAIN,
    INSTANCE_TYPE_PERSON,
    INSTANCE_TYPE_STATE,
    INSTANCE_TYPE_ZONE,
    STATE_NAMES,
    STATES,
)
from .exceptions import ABCEmergencyAPIError, ABCEmergencyConnectionError
from .helpers import get_state_from_coordinates

_LOGGER = logging.getLogger(__name__)


def _core_schema_backend(core_flow: ModuleType) -> ModuleType:
    """Return the schema library that this Core's data entry flow validates with.

    Core 2026.9 can have probatio installed while its flow still uses voluptuous,
    and Core 2026.10 uses probatio. Installed-package presence is not evidence of
    the backend, so follow the module Core itself imported.
    """
    backend = getattr(core_flow, "probatio", None) or getattr(core_flow, "vol")  # noqa: B009
    assert isinstance(backend, ModuleType)
    return backend


if TYPE_CHECKING:
    # Static typing follows the installed Core: probatio on 2026.10+, else voluptuous.
    try:
        from homeassistant.data_entry_flow import (  # type: ignore[attr-defined,unused-ignore]
            probatio as vol,
        )
    except ImportError:
        from homeassistant.data_entry_flow import (  # type: ignore[attr-defined,no-redef,unused-ignore]
            vol,
        )
else:  # Runtime: the exact backend Core's flow expects (voluptuous or probatio).
    vol = _core_schema_backend(_core_flow)


class ABCEmergencyConfigFlow(ConfigFlow, domain=DOMAIN):
    """Config flow for ABC Emergency."""

    VERSION = 3

    def __init__(self) -> None:
        """Initialize the config flow."""
        self._data: dict[str, Any] = {}

    async def async_step_user(
        self,
        user_input: dict[str, Any] | None = None,
    ) -> ConfigFlowResult:
        """Handle the initial step - instance type selection."""
        if user_input is not None:
            instance_type = user_input[CONF_INSTANCE_TYPE]
            self._data[CONF_INSTANCE_TYPE] = instance_type

            if instance_type == INSTANCE_TYPE_STATE:
                return await self.async_step_state()
            if instance_type == INSTANCE_TYPE_ZONE:
                return await self.async_step_zone_name()
            if instance_type == INSTANCE_TYPE_PERSON:
                return await self.async_step_person()

        instance_type_options = [
            SelectOptionDict(
                value=INSTANCE_TYPE_STATE,
                label="Monitor a State/Territory",
            ),
            SelectOptionDict(
                value=INSTANCE_TYPE_ZONE,
                label="Monitor a fixed location (zone)",
            ),
            SelectOptionDict(
                value=INSTANCE_TYPE_PERSON,
                label="Monitor a person's location",
            ),
        ]

        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_INSTANCE_TYPE): SelectSelector(
                        SelectSelectorConfig(
                            options=instance_type_options,
                            mode=SelectSelectorMode.LIST,
                        )
                    ),
                }
            ),
        )

    async def async_step_state(
        self,
        user_input: dict[str, Any] | None = None,
    ) -> ConfigFlowResult:
        """Handle state selection for state instance."""
        errors: dict[str, str] = {}

        if user_input is not None:
            state = user_input[CONF_STATE]

            # Create unique ID for state instance
            unique_id = f"abc_emergency_state_{state}"
            await self.async_set_unique_id(unique_id)
            self._abort_if_unique_id_configured()

            # Test API connectivity
            try:
                session = async_get_clientsession(self.hass)
                client = ABCEmergencyClient(session)
                await client.async_get_emergencies_by_state(state)
            except ABCEmergencyConnectionError:
                errors["base"] = "cannot_connect"
            except ABCEmergencyAPIError:
                errors["base"] = "api_error"
            except Exception:
                _LOGGER.exception("Unexpected error during API test")
                errors["base"] = "unknown"

            if not errors:
                self._data[CONF_STATE] = state
                state_name = STATE_NAMES.get(state, state.upper())
                title = f"ABC Emergency ({state_name})"
                self._data[CONF_ENTITY_SOURCE] = title
                return self.async_create_entry(
                    title=title,
                    data=self._data,
                )

        # Build state options
        state_options = [
            SelectOptionDict(value=code, label=STATE_NAMES.get(code, code.upper()))
            for code in STATES
        ]

        return self.async_show_form(
            step_id="state",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_STATE): SelectSelector(
                        SelectSelectorConfig(
                            options=state_options,
                            mode=SelectSelectorMode.DROPDOWN,
                        )
                    ),
                }
            ),
            errors=errors,
        )

    async def async_step_zone_name(
        self,
        user_input: dict[str, Any] | None = None,
    ) -> ConfigFlowResult:
        """Handle zone name and location configuration."""
        errors: dict[str, str] = {}

        if user_input is not None:
            zone_name = user_input.get(CONF_ZONE_NAME, "").strip()
            if not zone_name:
                errors["base"] = "name_required"
            else:
                # Get location (LocationSelector always returns valid data with required=True)
                location = user_input.get("location", {})
                if location:
                    latitude = location.get("latitude")
                    longitude = location.get("longitude")
                else:  # pragma: no cover - defensive fallback, Required selector always provides value
                    latitude = self.hass.config.latitude
                    longitude = self.hass.config.longitude

                # Reject points outside supported coverage before creating the entry (#139)
                if (
                    latitude is None
                    or longitude is None
                    or get_state_from_coordinates(float(latitude), float(longitude)) is None
                ):
                    errors["base"] = "unsupported_location"
                else:
                    # Check for duplicate zone name
                    unique_id = f"abc_emergency_zone_{slugify(zone_name)}"
                    await self.async_set_unique_id(unique_id)
                    self._abort_if_unique_id_configured()

                    self._data[CONF_ZONE_NAME] = zone_name
                    self._data[CONF_LATITUDE] = latitude
                    self._data[CONF_LONGITUDE] = longitude

                    return await self.async_step_zone_radius()

        # Default location to the rejected point so it stays editable, else home
        default_location: dict[str, float] = {
            "latitude": self.hass.config.latitude,
            "longitude": self.hass.config.longitude,
        }
        submitted: dict[str, Any] = (user_input or {}).get("location") or {}
        if submitted.get("latitude") is not None and submitted.get("longitude") is not None:
            default_location = {
                "latitude": float(submitted["latitude"]),
                "longitude": float(submitted["longitude"]),
            }

        return self.async_show_form(
            step_id="zone_name",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_ZONE_NAME): TextSelector(
                        TextSelectorConfig(type=TextSelectorType.TEXT)
                    ),
                    vol.Required("location", default=default_location): LocationSelector(
                        LocationSelectorConfig(radius=False, icon="mdi:map-marker")
                    ),
                }
            ),
            errors=errors,
        )

    async def async_step_zone_radius(
        self,
        user_input: dict[str, Any] | None = None,
    ) -> ConfigFlowResult:
        """Handle per-incident-type radius configuration for zone."""
        if user_input is not None:
            self._data[CONF_RADIUS_BUSHFIRE] = user_input.get(
                CONF_RADIUS_BUSHFIRE, DEFAULT_RADIUS_BUSHFIRE
            )
            self._data[CONF_RADIUS_EARTHQUAKE] = user_input.get(
                CONF_RADIUS_EARTHQUAKE, DEFAULT_RADIUS_EARTHQUAKE
            )
            self._data[CONF_RADIUS_STORM] = user_input.get(CONF_RADIUS_STORM, DEFAULT_RADIUS_STORM)
            self._data[CONF_RADIUS_FLOOD] = user_input.get(CONF_RADIUS_FLOOD, DEFAULT_RADIUS_FLOOD)
            self._data[CONF_RADIUS_FIRE] = user_input.get(CONF_RADIUS_FIRE, DEFAULT_RADIUS_FIRE)
            self._data[CONF_RADIUS_HEAT] = user_input.get(CONF_RADIUS_HEAT, DEFAULT_RADIUS_HEAT)
            self._data[CONF_RADIUS_OTHER] = user_input.get(CONF_RADIUS_OTHER, DEFAULT_RADIUS_OTHER)

            zone_name = self._data.get(CONF_ZONE_NAME, "Zone")
            title = f"ABC Emergency ({zone_name})"
            self._data[CONF_ENTITY_SOURCE] = title
            return self.async_create_entry(
                title=title,
                data=self._data,
            )

        radius_config = NumberSelectorConfig(
            min=1,
            max=500,
            step=1,
            unit_of_measurement="km",
            mode=NumberSelectorMode.BOX,
        )

        return self.async_show_form(
            step_id="zone_radius",
            data_schema=vol.Schema(
                {
                    vol.Required(
                        CONF_RADIUS_BUSHFIRE, default=DEFAULT_RADIUS_BUSHFIRE
                    ): NumberSelector(radius_config),
                    vol.Required(
                        CONF_RADIUS_EARTHQUAKE, default=DEFAULT_RADIUS_EARTHQUAKE
                    ): NumberSelector(radius_config),
                    vol.Required(CONF_RADIUS_STORM, default=DEFAULT_RADIUS_STORM): NumberSelector(
                        radius_config
                    ),
                    vol.Required(CONF_RADIUS_FLOOD, default=DEFAULT_RADIUS_FLOOD): NumberSelector(
                        radius_config
                    ),
                    vol.Required(CONF_RADIUS_FIRE, default=DEFAULT_RADIUS_FIRE): NumberSelector(
                        radius_config
                    ),
                    vol.Required(CONF_RADIUS_HEAT, default=DEFAULT_RADIUS_HEAT): NumberSelector(
                        radius_config
                    ),
                    vol.Required(CONF_RADIUS_OTHER, default=DEFAULT_RADIUS_OTHER): NumberSelector(
                        radius_config
                    ),
                }
            ),
        )

    async def async_step_person(
        self,
        user_input: dict[str, Any] | None = None,
    ) -> ConfigFlowResult:
        """Handle person entity selection."""
        errors: dict[str, str] = {}

        if user_input is not None:
            person_entity_id = user_input.get(CONF_PERSON_ENTITY_ID)
            # EntitySelector with Required always provides a value, but handle edge case
            if not person_entity_id:  # pragma: no cover - defensive fallback
                errors["base"] = "person_required"
            else:
                # Check for duplicate person
                entity_slug = slugify(person_entity_id.replace(".", "_"))
                unique_id = f"abc_emergency_person_{entity_slug}"
                await self.async_set_unique_id(unique_id)
                self._abort_if_unique_id_configured()

                self._data[CONF_PERSON_ENTITY_ID] = person_entity_id

                # Get friendly name from entity registry or entity state
                ent_reg = er.async_get(self.hass)
                entity_entry = ent_reg.async_get(person_entity_id)
                if entity_entry and entity_entry.name:
                    person_name = entity_entry.name
                else:
                    state = self.hass.states.get(person_entity_id)
                    if state and state.attributes.get("friendly_name"):
                        person_name = state.attributes["friendly_name"]
                    else:
                        # Extract name from entity_id (e.g., "person.dad" -> "Dad")
                        person_name = person_entity_id.split(".")[-1].replace("_", " ").title()

                self._data[CONF_PERSON_NAME] = person_name
                return await self.async_step_person_radius()

        return self.async_show_form(
            step_id="person",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_PERSON_ENTITY_ID): EntitySelector(
                        EntitySelectorConfig(domain="person")
                    ),
                }
            ),
            errors=errors,
        )

    async def async_step_person_radius(
        self,
        user_input: dict[str, Any] | None = None,
    ) -> ConfigFlowResult:
        """Handle per-incident-type radius configuration for person."""
        if user_input is not None:
            self._data[CONF_RADIUS_BUSHFIRE] = user_input.get(
                CONF_RADIUS_BUSHFIRE, DEFAULT_RADIUS_BUSHFIRE
            )
            self._data[CONF_RADIUS_EARTHQUAKE] = user_input.get(
                CONF_RADIUS_EARTHQUAKE, DEFAULT_RADIUS_EARTHQUAKE
            )
            self._data[CONF_RADIUS_STORM] = user_input.get(CONF_RADIUS_STORM, DEFAULT_RADIUS_STORM)
            self._data[CONF_RADIUS_FLOOD] = user_input.get(CONF_RADIUS_FLOOD, DEFAULT_RADIUS_FLOOD)
            self._data[CONF_RADIUS_FIRE] = user_input.get(CONF_RADIUS_FIRE, DEFAULT_RADIUS_FIRE)
            self._data[CONF_RADIUS_HEAT] = user_input.get(CONF_RADIUS_HEAT, DEFAULT_RADIUS_HEAT)
            self._data[CONF_RADIUS_OTHER] = user_input.get(CONF_RADIUS_OTHER, DEFAULT_RADIUS_OTHER)

            person_name = self._data.get(CONF_PERSON_NAME, "Person")
            title = f"ABC Emergency ({person_name})"
            self._data[CONF_ENTITY_SOURCE] = title
            return self.async_create_entry(
                title=title,
                data=self._data,
            )

        radius_config = NumberSelectorConfig(
            min=1,
            max=500,
            step=1,
            unit_of_measurement="km",
            mode=NumberSelectorMode.BOX,
        )

        return self.async_show_form(
            step_id="person_radius",
            data_schema=vol.Schema(
                {
                    vol.Required(
                        CONF_RADIUS_BUSHFIRE, default=DEFAULT_RADIUS_BUSHFIRE
                    ): NumberSelector(radius_config),
                    vol.Required(
                        CONF_RADIUS_EARTHQUAKE, default=DEFAULT_RADIUS_EARTHQUAKE
                    ): NumberSelector(radius_config),
                    vol.Required(CONF_RADIUS_STORM, default=DEFAULT_RADIUS_STORM): NumberSelector(
                        radius_config
                    ),
                    vol.Required(CONF_RADIUS_FLOOD, default=DEFAULT_RADIUS_FLOOD): NumberSelector(
                        radius_config
                    ),
                    vol.Required(CONF_RADIUS_FIRE, default=DEFAULT_RADIUS_FIRE): NumberSelector(
                        radius_config
                    ),
                    vol.Required(CONF_RADIUS_HEAT, default=DEFAULT_RADIUS_HEAT): NumberSelector(
                        radius_config
                    ),
                    vol.Required(CONF_RADIUS_OTHER, default=DEFAULT_RADIUS_OTHER): NumberSelector(
                        radius_config
                    ),
                }
            ),
        )

    async def async_step_reconfigure(
        self,
        user_input: dict[str, Any] | None = None,
    ) -> ConfigFlowResult:
        """Dispatch to the per-instance-type reconfigure step.

        Shows the user the existing target (state, zone location or person)
        and lets them replace it without deleting and recreating the entry,
        so the entry_id and every entity built on it keep their identity
        (see #143).
        """
        reconfigure_entry = self._get_reconfigure_entry()
        instance_type = reconfigure_entry.data.get(CONF_INSTANCE_TYPE, INSTANCE_TYPE_STATE)

        if instance_type == INSTANCE_TYPE_STATE:
            return await self.async_step_reconfigure_state()
        if instance_type == INSTANCE_TYPE_ZONE:
            return await self.async_step_reconfigure_zone()
        if instance_type == INSTANCE_TYPE_PERSON:
            return await self.async_step_reconfigure_person()

        # Unknown/legacy instance type: nothing sensible to reconfigure.
        return self.async_abort(reason="reconfigure_unsupported")  # pragma: no cover

    async def async_step_reconfigure_state(
        self,
        user_input: dict[str, Any] | None = None,
    ) -> ConfigFlowResult:
        """Replace the monitored state/territory on an existing entry."""
        errors: dict[str, str] = {}
        reconfigure_entry = self._get_reconfigure_entry()
        current_state = reconfigure_entry.data.get(CONF_STATE)

        if user_input is not None:
            state = user_input[CONF_STATE]

            try:
                session = async_get_clientsession(self.hass)
                client = ABCEmergencyClient(session)
                await client.async_get_emergencies_by_state(state)
            except ABCEmergencyConnectionError:
                errors["base"] = "cannot_connect"
            except ABCEmergencyAPIError:
                errors["base"] = "api_error"
            except Exception:
                _LOGGER.exception("Unexpected error during API test")
                errors["base"] = "unknown"

            if not errors:
                unique_id = f"abc_emergency_state_{state}"
                self._abort_if_unique_id_mismatch_allows_self(unique_id, reconfigure_entry)

                state_name = STATE_NAMES.get(state, state.upper())
                return self.async_update_reload_and_abort(
                    reconfigure_entry,
                    title=f"ABC Emergency ({state_name})",
                    unique_id=unique_id,
                    data_updates={CONF_STATE: state},
                )

            current_state = state

        state_options = [
            SelectOptionDict(value=code, label=STATE_NAMES.get(code, code.upper()))
            for code in STATES
        ]

        return self.async_show_form(
            step_id="reconfigure_state",
            data_schema=self.add_suggested_values_to_schema(
                vol.Schema(
                    {
                        vol.Required(CONF_STATE): SelectSelector(
                            SelectSelectorConfig(
                                options=state_options,
                                mode=SelectSelectorMode.DROPDOWN,
                            )
                        ),
                    }
                ),
                {CONF_STATE: current_state},
            ),
            errors=errors,
        )

    async def async_step_reconfigure_zone(
        self,
        user_input: dict[str, Any] | None = None,
    ) -> ConfigFlowResult:
        """Replace the monitored location of an existing zone entry."""
        errors: dict[str, str] = {}
        reconfigure_entry = self._get_reconfigure_entry()
        current_zone_name = reconfigure_entry.data.get(CONF_ZONE_NAME, "Zone")
        current_location = {
            "latitude": reconfigure_entry.data.get(CONF_LATITUDE, self.hass.config.latitude),
            "longitude": reconfigure_entry.data.get(CONF_LONGITUDE, self.hass.config.longitude),
        }

        if user_input is not None:
            zone_name = user_input.get(CONF_ZONE_NAME, "").strip()
            location = user_input.get("location") or {}
            latitude = location.get("latitude")
            longitude = location.get("longitude")

            if not zone_name:
                errors["base"] = "name_required"
            elif (
                latitude is None
                or longitude is None
                or get_state_from_coordinates(float(latitude), float(longitude)) is None
            ):
                errors["base"] = "unsupported_location"
            else:
                # A zone's unique_id is derived from its name (see
                # async_step_zone_name), so renaming it to another entry's
                # zone name must abort instead of silently taking over that
                # entry's identity (review finding, BLOCKING 1).
                unique_id = f"abc_emergency_zone_{slugify(zone_name)}"
                self._abort_if_unique_id_mismatch_allows_self(unique_id, reconfigure_entry)

                return self.async_update_reload_and_abort(
                    reconfigure_entry,
                    title=f"ABC Emergency ({zone_name})",
                    unique_id=unique_id,
                    data_updates={
                        CONF_ZONE_NAME: zone_name,
                        CONF_LATITUDE: latitude,
                        CONF_LONGITUDE: longitude,
                    },
                )

            current_zone_name = zone_name or current_zone_name
            current_location = {"latitude": latitude, "longitude": longitude}

        return self.async_show_form(
            step_id="reconfigure_zone",
            data_schema=self.add_suggested_values_to_schema(
                vol.Schema(
                    {
                        vol.Required(CONF_ZONE_NAME): TextSelector(
                            TextSelectorConfig(type=TextSelectorType.TEXT)
                        ),
                        vol.Required("location", default=current_location): LocationSelector(
                            LocationSelectorConfig(radius=False, icon="mdi:map-marker")
                        ),
                    }
                ),
                {CONF_ZONE_NAME: current_zone_name},
            ),
            errors=errors,
        )

    async def async_step_reconfigure_person(
        self,
        user_input: dict[str, Any] | None = None,
    ) -> ConfigFlowResult:
        """Replace the monitored person entity of an existing entry."""
        errors: dict[str, str] = {}
        reconfigure_entry = self._get_reconfigure_entry()
        current_person_entity_id = reconfigure_entry.data.get(CONF_PERSON_ENTITY_ID)

        if user_input is not None:
            person_entity_id = user_input.get(CONF_PERSON_ENTITY_ID)
            current_person_entity_id = person_entity_id

            if not person_entity_id:  # pragma: no cover - defensive fallback
                errors["base"] = "person_required"
            else:
                entity_slug = slugify(person_entity_id.replace(".", "_"))
                unique_id = f"abc_emergency_person_{entity_slug}"
                self._abort_if_unique_id_mismatch_allows_self(unique_id, reconfigure_entry)

                ent_reg = er.async_get(self.hass)
                entity_entry = ent_reg.async_get(person_entity_id)
                if entity_entry and entity_entry.name:
                    person_name = entity_entry.name
                else:
                    state = self.hass.states.get(person_entity_id)
                    if state and state.attributes.get("friendly_name"):
                        person_name = state.attributes["friendly_name"]
                    else:
                        person_name = person_entity_id.split(".")[-1].replace("_", " ").title()

                return self.async_update_reload_and_abort(
                    reconfigure_entry,
                    title=f"ABC Emergency ({person_name})",
                    unique_id=unique_id,
                    data_updates={
                        CONF_PERSON_ENTITY_ID: person_entity_id,
                        CONF_PERSON_NAME: person_name,
                    },
                )

        return self.async_show_form(
            step_id="reconfigure_person",
            data_schema=self.add_suggested_values_to_schema(
                vol.Schema(
                    {
                        vol.Required(CONF_PERSON_ENTITY_ID): EntitySelector(
                            EntitySelectorConfig(domain="person")
                        ),
                    }
                ),
                {CONF_PERSON_ENTITY_ID: current_person_entity_id},
            ),
            errors=errors,
        )

    def _abort_if_unique_id_mismatch_allows_self(
        self, unique_id: str, reconfigure_entry: ConfigEntry
    ) -> None:
        """Abort the reconfigure flow if another entry already owns this target.

        Replacing a target with itself (a no-op) or with a target that
        belongs to no other entry is allowed; a target already claimed by a
        *different* entry aborts with ``already_configured`` and leaves the
        entry being reconfigured untouched.
        """
        existing = self.hass.config_entries.async_entry_for_domain_unique_id(
            self.handler, unique_id
        )
        if existing is not None and existing.entry_id != reconfigure_entry.entry_id:
            raise AbortFlow("already_configured")

    @staticmethod
    @callback
    def async_get_options_flow(
        config_entry: ConfigEntry,
    ) -> OptionsFlow:
        """Get the options flow."""
        return ABCEmergencyOptionsFlow()


class ABCEmergencyOptionsFlow(OptionsFlow):
    """Options flow for ABC Emergency."""

    async def async_step_init(
        self,
        user_input: dict[str, Any] | None = None,
    ) -> ConfigFlowResult:
        """Handle options initialization."""
        instance_type = self.config_entry.data.get(CONF_INSTANCE_TYPE, INSTANCE_TYPE_STATE)

        # State instances have no configurable options
        if instance_type == INSTANCE_TYPE_STATE:
            return self.async_abort(reason="no_options_state")

        # Zone and person instances can modify radii
        return await self.async_step_radius()

    async def async_step_radius(
        self,
        user_input: dict[str, Any] | None = None,
    ) -> ConfigFlowResult:
        """Handle radius options for zone/person instances."""
        if user_input is not None:
            return self.async_create_entry(
                title="",
                data={
                    CONF_RADIUS_BUSHFIRE: user_input.get(
                        CONF_RADIUS_BUSHFIRE, DEFAULT_RADIUS_BUSHFIRE
                    ),
                    CONF_RADIUS_EARTHQUAKE: user_input.get(
                        CONF_RADIUS_EARTHQUAKE, DEFAULT_RADIUS_EARTHQUAKE
                    ),
                    CONF_RADIUS_STORM: user_input.get(CONF_RADIUS_STORM, DEFAULT_RADIUS_STORM),
                    CONF_RADIUS_FLOOD: user_input.get(CONF_RADIUS_FLOOD, DEFAULT_RADIUS_FLOOD),
                    CONF_RADIUS_FIRE: user_input.get(CONF_RADIUS_FIRE, DEFAULT_RADIUS_FIRE),
                    CONF_RADIUS_HEAT: user_input.get(CONF_RADIUS_HEAT, DEFAULT_RADIUS_HEAT),
                    CONF_RADIUS_OTHER: user_input.get(CONF_RADIUS_OTHER, DEFAULT_RADIUS_OTHER),
                },
            )

        def get_radius(key: str, default: int) -> int:
            value = self.config_entry.options.get(key, self.config_entry.data.get(key, default))
            return int(value) if value is not None else default

        radius_config = NumberSelectorConfig(
            min=1,
            max=500,
            step=1,
            unit_of_measurement="km",
            mode=NumberSelectorMode.BOX,
        )

        return self.async_show_form(
            step_id="radius",
            data_schema=vol.Schema(
                {
                    vol.Required(
                        CONF_RADIUS_BUSHFIRE,
                        default=get_radius(CONF_RADIUS_BUSHFIRE, DEFAULT_RADIUS_BUSHFIRE),
                    ): NumberSelector(radius_config),
                    vol.Required(
                        CONF_RADIUS_EARTHQUAKE,
                        default=get_radius(CONF_RADIUS_EARTHQUAKE, DEFAULT_RADIUS_EARTHQUAKE),
                    ): NumberSelector(radius_config),
                    vol.Required(
                        CONF_RADIUS_STORM,
                        default=get_radius(CONF_RADIUS_STORM, DEFAULT_RADIUS_STORM),
                    ): NumberSelector(radius_config),
                    vol.Required(
                        CONF_RADIUS_FLOOD,
                        default=get_radius(CONF_RADIUS_FLOOD, DEFAULT_RADIUS_FLOOD),
                    ): NumberSelector(radius_config),
                    vol.Required(
                        CONF_RADIUS_FIRE,
                        default=get_radius(CONF_RADIUS_FIRE, DEFAULT_RADIUS_FIRE),
                    ): NumberSelector(radius_config),
                    vol.Required(
                        CONF_RADIUS_HEAT,
                        default=get_radius(CONF_RADIUS_HEAT, DEFAULT_RADIUS_HEAT),
                    ): NumberSelector(radius_config),
                    vol.Required(
                        CONF_RADIUS_OTHER,
                        default=get_radius(CONF_RADIUS_OTHER, DEFAULT_RADIUS_OTHER),
                    ): NumberSelector(radius_config),
                }
            ),
        )
