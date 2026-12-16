"""Read-only warning geometry, kept out of Recorder and entity attributes."""

from __future__ import annotations

from typing import Any

import voluptuous as vol
from homeassistant.auth.permissions.const import POLICY_READ
from homeassistant.components import websocket_api
from homeassistant.core import HomeAssistant, callback
from homeassistant.util import dt as dt_util

from .const import DOMAIN
from .model import incident_entity_id


@websocket_api.websocket_command(
    {vol.Required("type"): f"{DOMAIN}/warning_areas", vol.Required("entry_id"): str}
)
@callback
def websocket_warning_areas(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    """Only return current polygons for markers this user can already read."""
    entry_id = msg["entry_id"]
    coordinator = hass.data[DOMAIN]["entries"].get(entry_id)
    result = []
    if coordinator and coordinator.last_update_success:
        now = dt_util.utcnow()
        for item in coordinator._current_monitored:
            if not item.warning_areas or (item.expires_at and item.expires_at <= now):
                continue
            entity_id = incident_entity_id(entry_id, item.id)
            if not connection.user.permissions.check_entity(entity_id, POLICY_READ):
                continue
            state = hass.states.get(entity_id)
            if not state or state.state in {"unavailable", "unknown"}:
                continue
            attrs = state.attributes
            if (
                attrs.get("source") != DOMAIN
                or attrs.get("entry_id") != entry_id
                or attrs.get("external_id") != item.id
                or not attrs.get("has_warning_area")
            ):
                continue
            result.append({
                "entity_id": entity_id,
                "title": item.title,
                "warning": item.warning_level,
                "areas": item.warning_areas,
                "point": [item.latitude, item.longitude],
                "expires": item.expires_at.isoformat() if item.expires_at else None,
            })
    connection.send_result(msg["id"], result)
