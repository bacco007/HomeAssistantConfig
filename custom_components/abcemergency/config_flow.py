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


# Stored radius key and default for each incident category, in display order.
_RADII: dict[str, tuple[str, int]] = {
    "bushfire": (CONF_RADIUS_BUSHFIRE, DEFAULT_RADIUS_BUSHFIRE),
    "earthquake": (CONF_RADIUS_EARTHQUAKE, DEFAULT_RADIUS_EARTHQUAKE),
    "storm": (CONF_RADIUS_STORM, DEFAULT_RADIUS_STORM),
    "flood": (CONF_RADIUS_FLOOD, DEFAULT_RADIUS_FLOOD),
    "fire": (CONF_RADIUS_FIRE, DEFAULT_RADIUS_FIRE),
    "heat": (CONF_RADIUS_HEAT, DEFAULT_RADIUS_HEAT),
    "other": (CONF_RADIUS_OTHER, DEFAULT_RADIUS_OTHER),
}
_DEFAULT_SHARED_RADIUS = 50
# Field names of the review action. Each conflict takes the next name and no
# earlier name comes back, so the schema rejects a late duplicate of any
# confirm that hit a conflict (the frontend can send one Enter press twice).
# Each name needs a translated label, so the list is finite; then the flow aborts.
_ACTION_FIELDS = ("radius_action", *(f"radius_action_{number}" for number in range(2, 11)))

if TYPE_CHECKING:
    from collections.abc import Mapping

    from homeassistant.config_entries import ConfigFlowContext
    from homeassistant.data_entry_flow import FlowHandler

    _FlowBase = FlowHandler[ConfigFlowContext, ConfigFlowResult, str]
else:
    _FlowBase = object


def _number_selector() -> NumberSelector:
    """Return the radius input.

    It has no min/max and accepts any step, so that the flow validates the
    value itself and shows the same translated error in setup and options.
    """
    return NumberSelector(
        NumberSelectorConfig(unit_of_measurement="km", mode=NumberSelectorMode.BOX, step="any")
    )


def _is_valid_radius(value: float) -> bool:
    """Return True for a whole number of kilometres from 1 to 500."""
    return float(value).is_integer() and 1 <= value <= 500


def _km(values: Mapping[str, float], suffix: str = "") -> dict[str, str]:
    """Return description placeholders for the radii of all categories."""
    return {name + suffix: f"{values[name]:g} km" for name in _RADII}


class _RadiusSteps(_FlowBase):
    """Radius steps shared by zone setup, person setup and options.

    All edits stay in a draft held by the flow. Nothing is written until the
    user confirms the review, or submits the separate seven-field form.

    A save writes all seven values, so before each review and save the draft is
    compared with what is stored now. If another flow saved in the meantime the
    draft is rebased and shown on the review: typed values stay, everything the
    user did not choose follows the newer values.
    """

    # Step id prefix: "zone_", "person_" or "" for options.
    _radius_prefix = ""
    _radius_cancel_reason: str
    _radius_current: dict[str, float]
    _radius_draft: dict[str, float]
    _radius_edited: dict[str, float]
    _radius_keep: set[str]
    # Types whose draft value was typed by the user.
    _radius_typed: set[str]
    _radius_shared: int | None
    # Number of conflicts shown; selects the review action field name.
    _radius_conflicts: int

    def _radius_save(self, values: Mapping[str, float]) -> ConfigFlowResult:
        """Store the radii and finish the flow."""
        raise NotImplementedError

    def _radius_stored(self) -> Mapping[str, float]:
        """Return the radii stored now. Setup has nothing stored to change."""
        return self._radius_current

    async def _radius_start(self, current: Mapping[str, float]) -> ConfigFlowResult:
        """Begin a draft from the current (or default) radii."""
        self._radius_current = dict(current)
        self._radius_draft = dict(current)
        self._radius_edited = {}
        self._radius_keep = set()
        self._radius_typed = set()
        self._radius_shared = None
        self._radius_conflicts = 0
        return await self._radius_mode()

    def _radius_list(self, options: list[str], key: str, multiple: bool = False) -> SelectSelector:
        """Return a translated list selector."""
        return SelectSelector(
            SelectSelectorConfig(
                options=options,
                multiple=multiple,
                mode=SelectSelectorMode.LIST,
                translation_key=key,
            )
        )

    async def _radius_mode(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Choose between one radius for all types and separate radii."""
        if user_input is not None:
            if user_input["radius_mode"] == "all":
                return await self._radius_all()
            return await self._radius_separate()
        return self.async_show_form(
            step_id=f"{self._radius_prefix}radius_mode",
            data_schema=vol.Schema(
                {vol.Required("radius_mode"): self._radius_list(["all", "separate"], "radius_mode")}
            ),
            description_placeholders=_km(self._radius_current),
            last_step=False,
        )

    def _radius_fields(
        self, step: str, user_input: dict[str, Any] | None
    ) -> tuple[ConfigFlowResult | None, dict[str, float]]:
        """Show the seven-field form, or return the validated values."""
        errors: dict[str, str] = {}
        if user_input is not None:
            errors = {
                key: "whole_km"
                for key, _ in _RADII.values()
                if not _is_valid_radius(user_input[key])
            }
            if not errors:
                return None, {name: int(user_input[key]) for name, (key, _) in _RADII.items()}
        schema = vol.Schema(
            {
                vol.Required(key, default=self._radius_draft[name]): _number_selector()
                for name, (key, _) in _RADII.items()
            }
        )
        form = self.async_show_form(
            step_id=f"{self._radius_prefix}{step}",
            data_schema=self.add_suggested_values_to_schema(schema, user_input),
            errors=errors,
            last_step=step == "radius",
        )
        return form, {}

    async def _radius_separate(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Set each radius separately; submit saves."""
        form, values = self._radius_fields("radius", user_input)
        if form is not None:
            return form
        if self._radius_stored() == self._radius_current:
            return self._radius_save(values)
        # Only the fields the user changed are theirs; the rest follow the store.
        self._radius_edited = {
            name: value for name, value in values.items() if value != self._radius_current[name]
        }
        self._radius_typed = set(self._radius_edited)
        self._radius_keep = set(_RADII)
        self._radius_draft = values
        return self._radius_review()

    async def _radius_edit(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Edit individual values of the draft, then return to the review."""
        form, values = self._radius_fields("radius_edit", user_input)
        if form is not None:
            return form
        changed = {
            name: value for name, value in values.items() if value != self._radius_draft[name]
        }
        self._radius_edited.update(changed)
        self._radius_typed.update(changed)
        self._radius_draft = values
        return self._radius_review()

    async def _radius_all(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Take one radius and the types that keep their own value."""
        errors: dict[str, str] = {}
        if user_input is not None:
            if _is_valid_radius(user_input["radius_all"]):
                shared = int(user_input["radius_all"])
                keep = user_input.get("keep_types", [])
                own = {**self._radius_current, **self._radius_edited}
                self._radius_shared = shared
                self._radius_keep = set(keep)
                self._radius_typed = self._radius_keep & set(self._radius_edited)
                self._radius_draft = {
                    name: own[name] if name in keep else shared for name in _RADII
                }
                return self._radius_review()
            errors["radius_all"] = "whole_km"

        shown = user_input or self._radius_suggestion()
        schema = vol.Schema(
            {
                vol.Required("radius_all"): _number_selector(),
                vol.Optional("keep_types"): self._radius_list(
                    list(_RADII), "radius_type", multiple=True
                ),
            }
        )
        return self.async_show_form(
            step_id=f"{self._radius_prefix}radius_all",
            data_schema=self.add_suggested_values_to_schema(schema, shown),
            errors=errors,
            description_placeholders=_km(self._radius_current),
            last_step=False,
        )

    def _radius_suggestion(self) -> dict[str, Any]:
        """Suggest a shared radius and the types to keep.

        This is a heuristic for prefilling the form only. No "override" flag is
        stored, so the user's intent is unknown and the review shows the result.
        A value held by four or more types is taken as a shared radius; a value
        that differs from it and from the default is offered as one to keep.
        """
        if self._radius_shared is not None:
            return {
                "radius_all": self._radius_shared,
                "keep_types": [
                    name
                    for name in _RADII
                    if name in self._radius_keep or self._radius_draft[name] != self._radius_shared
                ],
            }
        values = list(self._radius_current.values())
        common = next((value for value in values if values.count(value) >= 4), None)
        return {
            "radius_all": common or _DEFAULT_SHARED_RADIUS,
            "keep_types": [
                name
                for name, (_, default) in _RADII.items()
                if self._radius_current[name] not in (default, common) or name in self._radius_typed
            ],
        }

    def _radius_rebase(self) -> bool:
        """Move the draft onto newer stored radii. Return True if they had changed."""
        stored = self._radius_stored()
        if stored == self._radius_current:
            return False
        self._radius_current = dict(stored)
        for name in self._radius_keep - self._radius_typed:
            self._radius_draft[name] = stored[name]
        self._radius_conflicts += 1
        return True

    def _radius_review(self) -> ConfigFlowResult:
        """Show current, own and final values for every type."""
        errors = {"base": "radius_conflict"} if self._radius_rebase() else {}
        if self._radius_conflicts >= len(_ACTION_FIELDS):
            return self.async_abort(reason="radius_changed_too_often")
        own = [name for name in _RADII if self._radius_draft[name] != self._radius_shared]
        scope = "setup" if self._radius_prefix else "options"
        return self.async_show_form(
            step_id=f"{self._radius_prefix}radius_review",
            errors=errors,
            # The frontend preselects the first option, so it must not save.
            data_schema=vol.Schema(
                {
                    vol.Required(_ACTION_FIELDS[self._radius_conflicts]): self._radius_list(
                        ["edit", "shared", "confirm", "cancel"], f"review_{scope}"
                    )
                }
            ),
            description_placeholders={
                "shared": "—" if self._radius_shared is None else f"{self._radius_shared} km",
                "count": str(len(own)),
                **_km(self._radius_current, "_now"),
                **{
                    f"{name}_own": f"{self._radius_draft[name]:g} km" if name in own else "—"
                    for name in _RADII
                },
                **_km(self._radius_draft, "_new"),
            },
            last_step=True,
        )

    async def _radius_act(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Run the action chosen on the review."""
        if user_input is None:
            return self._radius_review()
        action = user_input[_ACTION_FIELDS[self._radius_conflicts]]
        # Newer stored radii must be seen on the review before anything else.
        if action != "cancel" and self._radius_stored() != self._radius_current:
            return self._radius_review()
        if action == "confirm":
            return self._radius_save(self._radius_draft)
        if action == "edit":
            return await self._radius_edit()
        if action == "shared":
            return await self._radius_all()
        return self.async_abort(reason=self._radius_cancel_reason)


class ABCEmergencyConfigFlow(_RadiusSteps, ConfigFlow, domain=DOMAIN):
    """Config flow for ABC Emergency."""

    VERSION = 3
    _radius_cancel_reason = "radius_setup_cancelled"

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
            except Exception as err:
                _LOGGER.error(
                    "Unexpected error during ABC Emergency API test (%s)",
                    type(err).__name__,
                )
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

                    self._radius_prefix = "zone_"
                    return await self._radius_start(
                        {name: default for name, (_, default) in _RADII.items()}
                    )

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

    def _radius_save(self, values: Mapping[str, float]) -> ConfigFlowResult:
        """Create the zone or person entry with the chosen radii."""
        self._data.update({key: values[name] for name, (key, _) in _RADII.items()})
        if self._data[CONF_INSTANCE_TYPE] == INSTANCE_TYPE_PERSON:
            name = self._data.get(CONF_PERSON_NAME, "Person")
        else:
            name = self._data.get(CONF_ZONE_NAME, "Zone")
        title = f"ABC Emergency ({name})"
        self._data[CONF_ENTITY_SOURCE] = title
        return self.async_create_entry(title=title, data=self._data)

    async_step_zone_radius_mode = _RadiusSteps._radius_mode
    async_step_zone_radius = _RadiusSteps._radius_separate
    async_step_zone_radius_all = _RadiusSteps._radius_all
    async_step_zone_radius_review = _RadiusSteps._radius_act
    async_step_zone_radius_edit = _RadiusSteps._radius_edit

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
                self._radius_prefix = "person_"
                return await self._radius_start(
                    {name: default for name, (_, default) in _RADII.items()}
                )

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

    async_step_person_radius_mode = _RadiusSteps._radius_mode
    async_step_person_radius = _RadiusSteps._radius_separate
    async_step_person_radius_all = _RadiusSteps._radius_all
    async_step_person_radius_review = _RadiusSteps._radius_act
    async_step_person_radius_edit = _RadiusSteps._radius_edit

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
            except Exception as err:
                _LOGGER.error(
                    "Unexpected error during ABC Emergency API test (%s)",
                    type(err).__name__,
                )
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


class ABCEmergencyOptionsFlow(_RadiusSteps, OptionsFlow):
    """Options flow for ABC Emergency."""

    _radius_cancel_reason = "radius_discarded"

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
        return await self._radius_start(self._radius_stored())

    def _radius_stored(self) -> dict[str, float]:
        """Return the radii in force: options first, then data, then defaults."""
        entry = self.config_entry

        def get_radius(key: str, default: int) -> float:
            value = entry.options.get(key, entry.data.get(key, default))
            return float(value) if value is not None else default

        return {name: get_radius(key, default) for name, (key, default) in _RADII.items()}

    def _radius_save(self, values: Mapping[str, float]) -> ConfigFlowResult:
        """Store the radii as options under the existing per-type keys."""
        # Home Assistant replaces all options, so carry the latest other keys.
        radii = {key: values[name] for name, (key, _) in _RADII.items()}
        return self.async_create_entry(title="", data={**self.config_entry.options, **radii})

    async_step_radius_mode = _RadiusSteps._radius_mode
    async_step_radius = _RadiusSteps._radius_separate
    async_step_radius_all = _RadiusSteps._radius_all
    async_step_radius_review = _RadiusSteps._radius_act
    async_step_radius_edit = _RadiusSteps._radius_edit
