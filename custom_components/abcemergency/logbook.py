"""Native Activity rows for containment transitions.

``inside_polygon`` is not described: it repeats on every poll.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping

from homeassistant.core import Event, HomeAssistant, callback

from .activity_anchor import activity_anchor_entity_id
from .const import DOMAIN
from .coordinator import ALERT_LEVEL_PRIORITY
from .helpers import sanitize_plain_text

_Describer = Callable[[Event], dict[str, str]]


def _text(value: object, default: str) -> str:
    """Return a stored event field as plain text."""
    return (sanitize_plain_text(value) if isinstance(value, str) else None) or default


@callback
def async_describe_events(
    hass: HomeAssistant,
    async_describe_event: Callable[[str, str, _Describer], None],
) -> None:
    """Describe the entry, severity change and exit events."""

    def parts(data: Mapping[str, object], level: object) -> tuple[str, str, str]:
        """Return the leading "level · type.", the place and the incident."""
        return (
            f"{_text(level, 'Information')} · {_text(data.get('event_type'), 'Incident')}.",
            # Events recorded before location_name existed carry instance_name only
            _text(data.get("location_name") or data.get("instance_name"), "monitored location"),
            _text(data.get("headline"), "Emergency incident"),
        )

    def row(data: Mapping[str, object], message: str, icon: str) -> dict[str, str]:
        result = {"name": "ABC Emergency", "message": message, "icon": icon}
        # Link the anchor under its current id, so a rename leaves no dead link
        if "entity_id" in data and (
            anchor := activity_anchor_entity_id(hass, str(data.get("config_entry_id")))
        ):
            result["entity_id"] = anchor
        return result

    @callback
    def entered(event: Event) -> dict[str, str]:
        data = event.data
        lead, place, headline = parts(data, data.get("alert_text"))
        return row(
            data,
            f"{lead} Warning area now covers {place}: {headline}",
            "mdi:map-marker-alert",
        )

    @callback
    def changed(event: Event) -> dict[str, str]:
        data = event.data
        lead, place, headline = parts(data, data.get("new_alert_text"))
        previous = ALERT_LEVEL_PRIORITY.get(str(data.get("previous_alert_level")), 0)
        current = ALERT_LEVEL_PRIORITY.get(str(data.get("new_alert_level")), 0)
        if data.get("escalated"):
            verb, icon = "raised", "mdi:arrow-up-bold-circle"
        elif 0 < current < previous:
            verb, icon = "lowered", "mdi:arrow-down-bold-circle"
        else:
            verb, icon = "changed", "mdi:swap-vertical-bold"
        return row(
            data,
            f"{lead} Warning {verb} for {place}: {headline}, "
            f"from {_text(data.get('previous_alert_text'), 'Information')}",
            icon,
        )

    @callback
    def exited(event: Event) -> dict[str, str]:
        data = event.data
        lead, place, headline = parts(data, data.get("alert_text"))
        return row(
            data,
            f"{lead} Warning area no longer covers {place}: {headline}. "
            "The incident may still be active.",
            "mdi:map-marker-off",
        )

    async_describe_event(DOMAIN, "abc_emergency_entered_polygon", entered)
    async_describe_event(DOMAIN, "abc_emergency_containment_severity_changed", changed)
    async_describe_event(DOMAIN, "abc_emergency_exited_polygon", exited)
