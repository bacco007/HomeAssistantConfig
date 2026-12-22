"""Entry-scoped "currently covered" condition for the visual editor (#154).

The condition reads only the latest coordinator snapshot and never fetches
the ABC Emergency feed. The class-based condition API is absent on the minimum
supported Home Assistant Core (2024.12.0). When it is missing this module still
imports, defines no condition class and registers no condition, so the
blueprints remain the fallback. Newer Core keeps the class-based path.
"""

from __future__ import annotations

import voluptuous as vol
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.typing import ConfigType

from .const import DOMAIN, INSTANCE_TYPE_PERSON, INSTANCE_TYPE_STATE
from .coordinator import ABCEmergencyCoordinator

CONF_CONFIG_ENTRY_ID = "config_entry_id"
CONF_EVENT_TYPE = "event_type"

OPTIONS_SCHEMA: vol.Schema = vol.Schema(
    {
        vol.Required(CONF_CONFIG_ENTRY_ID): cv.string,
        vol.Optional(CONF_EVENT_TYPE): cv.string,
    }
)

try:
    from typing import Unpack

    from homeassistant.exceptions import ConditionErrorMessage
    from homeassistant.helpers.condition import (
        Condition,
        ConditionChecker,
        ConditionCheckParams,
        ConditionConfig,
    )
except ImportError:  # Core without the class-based condition API (e.g. 2024.12.0).
    HAS_CLASS_CONDITION_API: bool = False
else:
    HAS_CLASS_CONDITION_API = True

if HAS_CLASS_CONDITION_API:

    class CurrentlyCoveredCondition(Condition):
        """True while the selected entry's latest snapshot covers the location."""

        @classmethod
        async def async_validate_config(cls, hass: HomeAssistant, config: ConfigType) -> ConfigType:
            """Validate the entry and optional hazard options."""
            return {**config, "options": OPTIONS_SCHEMA(config.get("options") or {})}

        def __init__(self, hass: HomeAssistant, config: ConditionConfig) -> None:
            """Store the selected entry and hazard."""
            super().__init__(hass, config)
            options = config.options or {}
            self._entry_id: str = str(options[CONF_CONFIG_ENTRY_ID])
            event_type = options.get(CONF_EVENT_TYPE)
            self._event_type: str | None = None if event_type in (None, "") else str(event_type)

        def _async_check(self, **kwargs: Unpack[ConditionCheckParams]) -> bool:
            """Read the latest snapshot only; Core 2026.10 calls this on the condition itself."""
            coordinator = self._coordinator()
            data = coordinator.data
            if data is None:
                raise ConditionErrorMessage("currently_covered", "no data snapshot available")
            if not coordinator.last_update_success:
                raise ConditionErrorMessage(
                    "currently_covered", "latest feed update failed; coverage unknown"
                )
            if (
                not coordinator.coverage_config_current
                or not data.location_available
                or coordinator.instance_type == INSTANCE_TYPE_STATE
            ):
                raise ConditionErrorMessage("currently_covered", "location unavailable")
            if data.feed_incomplete and (hazards := data._polled_covering_hazards) is not None:
                if hazards and (self._event_type is None or self._event_type in hazards):
                    return True
            elif any(
                self._event_type is None or incident.event_type == self._event_type
                for incident in data.containing_incidents
            ):
                return True
            # A missing match on a partial poll must not satisfy a NOT condition.
            if data.feed_incomplete:
                raise ConditionErrorMessage(
                    "currently_covered", "incomplete feed; coverage unknown"
                )
            if coordinator.location_miss_uncertain(self._event_type):
                raise ConditionErrorMessage("currently_covered", "pending update; coverage unknown")
            # Preserve a reported match above, but do not infer absence for a
            # different fix. Even a small move can cross a warning boundary.
            if coordinator.instance_type == INSTANCE_TYPE_PERSON:
                _, matches = coordinator.person_diagnostics_location()
                if not matches:
                    raise ConditionErrorMessage("currently_covered", "location unverified")
            return False

        async def async_get_checker(self) -> ConditionChecker:
            """Return the checker for Core before 2026.10, which has no native checker."""
            return self._async_check  # type: ignore[return-value,unused-ignore]

        def _coordinator(self) -> ABCEmergencyCoordinator:
            """Return the entry's coordinator or raise when the entry is not loaded."""
            entries: dict[str, ABCEmergencyCoordinator] = self._hass.data.get(DOMAIN, {})
            coordinator: ABCEmergencyCoordinator | None = entries.get(self._entry_id)
            if coordinator is None:
                raise ConditionErrorMessage("currently_covered", "config entry is not loaded")
            return coordinator


async def async_get_conditions(hass: HomeAssistant) -> dict[str, type[Condition]]:
    """Return the warning conditions offered in the picker; empty without the class API."""
    if not HAS_CLASS_CONDITION_API:
        return {}
    return {"currently_covered": CurrentlyCoveredCondition}
