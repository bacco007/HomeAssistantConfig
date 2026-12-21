"""Entry-scoped warning triggers for the visual automation editor (#154).

The class-based trigger API is absent on the minimum supported Home Assistant
Core (2024.12.0). When it is missing this module still imports, defines no
trigger classes and registers no triggers, so the blueprints remain the
fallback. Newer Core keeps the class-based path.
"""

from __future__ import annotations

from typing import ClassVar

import voluptuous as vol
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.typing import ConfigType

try:
    from homeassistant.core import CALLBACK_TYPE, Event, callback
    from homeassistant.helpers.trigger import (
        Trigger,
        TriggerActionRunner,
        TriggerConfig,
    )
except ImportError:  # Core without the class-based trigger API (e.g. 2024.12.0).
    HAS_CLASS_TRIGGER_API: bool = False
else:
    HAS_CLASS_TRIGGER_API = True

EVENT_ENTERED_POLYGON = "abc_emergency_entered_polygon"
EVENT_CONTAINMENT_SEVERITY_CHANGED = "abc_emergency_containment_severity_changed"

CONF_OPTIONS = "options"  # homeassistant.const.CONF_OPTIONS is absent on 2024.12.
CONF_CONFIG_ENTRY_ID = "config_entry_id"
CONF_EVENT_TYPE = "event_type"

OPTIONS_SCHEMA: vol.Schema = vol.Schema(
    {
        vol.Required(CONF_CONFIG_ENTRY_ID): cv.string,
        vol.Optional(CONF_EVENT_TYPE): cv.string,
    }
)

if HAS_CLASS_TRIGGER_API:

    class _WarningTrigger(Trigger):
        """Fire on one bus event for one ABC Emergency entry."""

        _event_name: ClassVar[str] = ""
        _require_escalation: ClassVar[bool] = False

        @classmethod
        async def async_validate_config(cls, hass: HomeAssistant, config: ConfigType) -> ConfigType:
            """Validate the entry and optional hazard options."""
            return {**config, CONF_OPTIONS: OPTIONS_SCHEMA(config.get(CONF_OPTIONS, {}))}

        def __init__(self, hass: HomeAssistant, config: TriggerConfig) -> None:
            """Store the selected entry and hazard."""
            super().__init__(hass, config)
            options = config.options or {}
            self._entry_id: str = str(options[CONF_CONFIG_ENTRY_ID])
            event_type = options.get(CONF_EVENT_TYPE)
            self._event_type: str | None = None if event_type in (None, "") else str(event_type)

        async def async_attach_runner(
            self, run_action: TriggerActionRunner, did_not_trigger: object | None = None
        ) -> CALLBACK_TYPE:
            """Listen on the bus and run the action for each matching event."""

            @callback
            def _handle(event: Event[dict[str, object]]) -> None:
                data = event.data
                if data.get(CONF_CONFIG_ENTRY_ID) != self._entry_id:
                    return
                if self._event_type is not None and data.get(CONF_EVENT_TYPE) != self._event_type:
                    return
                if self._require_escalation and data.get("escalated") is not True:
                    return
                run_action(dict(data), f"ABC Emergency {self._event_name}")

            remove: CALLBACK_TYPE = self._hass.bus.async_listen(self._event_name, _handle)
            return remove

    class WarningEnteredTrigger(_WarningTrigger):
        """Fires when a warning area starts covering the selected location."""

        _event_name: ClassVar[str] = EVENT_ENTERED_POLYGON

    class WarningEscalatedTrigger(_WarningTrigger):
        """Fires when a warning covering the selected location escalates."""

        _event_name: ClassVar[str] = EVENT_CONTAINMENT_SEVERITY_CHANGED
        _require_escalation: ClassVar[bool] = True


async def async_get_triggers(hass: HomeAssistant) -> dict[str, type[Trigger]]:
    """Return the warning triggers offered in the picker; empty without the class API."""
    if not HAS_CLASS_TRIGGER_API:
        return {}
    return {
        "warning_entered": WarningEnteredTrigger,
        "warning_escalated": WarningEscalatedTrigger,
    }
