"""Entity IDs of the live map markers of one config entry (issue #255).

HA owns a marker's entity ID: it can carry a collision suffix or a user rename.
Each marker entity records its assigned ID here while it is added to HA, so
references never need a predicted ID or a registry lookup. A marker that is not
added (disabled, removed or not yet set up) has no reference.
"""

from __future__ import annotations

import asyncio

from homeassistant.core import CALLBACK_TYPE, HomeAssistant, callback


class MarkerEntityIds:
    """Incident ID to marker entity ID, with change notification."""

    def __init__(self, hass: HomeAssistant) -> None:
        """Initialize an empty index."""
        self._hass = hass
        self._entity_ids: dict[str, str] = {}
        self._listeners: dict[object, CALLBACK_TYPE] = {}
        self._pending: asyncio.Handle | None = None

    @property
    def listener_count(self) -> int:
        """Return the number of subscribed listeners."""
        return len(self._listeners)

    def resolve(self, incident_id: str) -> str | None:
        """Return the entity ID of the live marker, or None."""
        return self._entity_ids.get(incident_id)

    @callback
    def async_add(self, incident_id: str, entity_id: str) -> CALLBACK_TYPE:
        """Record a live marker and return the callback that forgets it."""
        self._entity_ids[incident_id] = entity_id
        self._async_schedule_notify()

        @callback
        def remove() -> None:
            if self._entity_ids.pop(incident_id, None) is not None:
                self._async_schedule_notify()

        return remove

    @callback
    def async_listen(self, listener: CALLBACK_TYPE) -> CALLBACK_TYPE:
        """Call listener after markers change and return the unsubscribe callback."""
        key = object()
        self._listeners[key] = listener

        @callback
        def unsubscribe() -> None:
            self._listeners.pop(key, None)

        return unsubscribe

    @callback
    def _async_schedule_notify(self) -> None:
        """Notify once per event loop pass, however many markers changed."""
        if self._pending is None:
            self._pending = self._hass.loop.call_soon(self._async_notify)

    @callback
    def _async_notify(self) -> None:
        self._pending = None
        for listener in list(self._listeners.values()):
            listener()
