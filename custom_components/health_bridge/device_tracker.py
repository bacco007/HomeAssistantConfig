"""iPhone location from Health Assistant Link, as a GPS device tracker.

The app sends `data["device_status"]["iphone_location"]` when the user turns on
iPhone Location in its Device category. Home Assistant derives home / away /
zone state from the coordinates.
"""

from __future__ import annotations

import logging
from typing import Any

from homeassistant.components.device_tracker import SourceType
from homeassistant.components.device_tracker.config_entry import TrackerEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.restore_state import RestoreEntity

from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)

IPHONE_TRACKER_KEY = "iphone_location"
_EXTRA_KEYS = ("altitude", "vertical_accuracy", "speed", "course", "recorded_at", "source")


def tracker_unique_id(user_id: str) -> str:
    return f"{DOMAIN}_{IPHONE_TRACKER_KEY}_{user_id}"


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> bool:
    """Expose an updater for the webhook and restore known trackers."""
    if entry.data.get("app_type") not in (None, "health_assistant_link"):
        return True

    domain_data = hass.data.setdefault(DOMAIN, {})
    trackers: dict[str, HealthBridgeIPhoneTracker] = domain_data.setdefault(
        "iphone_trackers", {}
    )

    @callback
    def update_iphone_location(user_id: str, location: dict[str, Any]) -> bool:
        """Create or update the user's iPhone tracker. Returns True if applied."""
        try:
            lat = float(location["latitude"])
            lon = float(location["longitude"])
        except (KeyError, TypeError, ValueError):
            return False
        if not (-90 <= lat <= 90 and -180 <= lon <= 180):
            return False

        tracker = trackers.get(user_id)
        if tracker is not None and tracker.hass is None:
            # Detached by a config-entry reload; recreate it.
            trackers.pop(user_id, None)
            tracker = None

        if tracker is None:
            ent_reg = er.async_get(hass)
            if ent_reg.async_get_entity_id("device_tracker", DOMAIN, tracker_unique_id(user_id)) is None:
                ent_reg.async_get_or_create(
                    domain="device_tracker",
                    platform=DOMAIN,
                    unique_id=tracker_unique_id(user_id),
                    suggested_object_id=f"iphone_{user_id}",
                    config_entry=entry,
                    original_name=f"iPhone ({user_id})",
                )
            tracker = HealthBridgeIPhoneTracker(user_id)
            tracker.set_location(lat, lon, location)
            trackers[user_id] = tracker
            async_add_entities([tracker])
            return True

        tracker.set_location(lat, lon, location)
        tracker.async_write_ha_state()
        return True

    domain_data["update_iphone_location"] = update_iphone_location

    # Recreate trackers already in the registry so they restore their last
    # position after a restart instead of waiting for the next sync.
    prefix = f"{DOMAIN}_{IPHONE_TRACKER_KEY}_"
    restored: list[HealthBridgeIPhoneTracker] = []
    for reg_entry in list(er.async_get(hass).entities.values()):
        if (
            reg_entry.platform != DOMAIN
            or reg_entry.domain != "device_tracker"
            or reg_entry.disabled
            or not reg_entry.unique_id.startswith(prefix)
        ):
            continue
        user_id = reg_entry.unique_id.removeprefix(prefix)
        if not user_id or user_id in trackers:
            continue
        tracker = HealthBridgeIPhoneTracker(user_id)
        trackers[user_id] = tracker
        restored.append(tracker)
    if restored:
        async_add_entities(restored)

    return True


class HealthBridgeIPhoneTracker(TrackerEntity, RestoreEntity):
    """GPS tracker for the user's iPhone."""

    _attr_has_entity_name = True
    _attr_icon = "mdi:cellphone"
    _attr_should_poll = False

    def __init__(self, user_id: str) -> None:
        self._user_id = user_id
        self._attr_unique_id = tracker_unique_id(user_id)
        self._attr_name = f"iPhone ({user_id})"
        self._lat: float | None = None
        self._lon: float | None = None
        self._accuracy: float = 0
        self._extra: dict[str, Any] = {}
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, f"health_bridge_{user_id}")},
            name=f"Health Bridge ({user_id})",
            manufacturer="Health Bridge",
            model="Health Tracker",
            sw_version="1.0",
        )

    def set_location(self, lat: float, lon: float, data: dict[str, Any]) -> None:
        self._lat = lat
        self._lon = lon
        try:
            self._accuracy = max(0, float(data.get("accuracy") or 0))
        except (TypeError, ValueError):
            self._accuracy = 0
        self._extra = {k: data[k] for k in _EXTRA_KEYS if data.get(k) is not None}

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        if self._lat is not None:
            return
        last = await self.async_get_last_state()
        if last is None:
            return
        attrs = last.attributes
        lat, lon = attrs.get("latitude"), attrs.get("longitude")
        if lat is None or lon is None:
            return
        self.set_location(
            float(lat),
            float(lon),
            {"accuracy": attrs.get("gps_accuracy"), **{k: attrs.get(k) for k in _EXTRA_KEYS}},
        )
        self.async_write_ha_state()

    @property
    def source_type(self) -> SourceType:
        return SourceType.GPS

    @property
    def latitude(self) -> float | None:
        return self._lat

    @property
    def longitude(self) -> float | None:
        return self._lon

    @property
    def location_accuracy(self) -> float:
        return self._accuracy

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        return dict(self._extra)
