"""Stable per-entry entity used to scope native Activity history.

The anchor is a registry entry with one constant state and no ``Entity`` object.
An ``Entity`` writes "unavailable" on every unload, and each reload would then
add rows to the Activity timeline. Without an ``Entity``, this module has to
follow renames, disabling and removal itself.
"""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import Event, HomeAssistant, callback
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.util.hass_dict import HassKey

from .const import CONF_INSTANCE_TYPE, DOMAIN, INSTANCE_TYPE_ZONE
from .device import async_get_or_create_entry_device

_ICON = "mdi:map-marker-radius"
_NAME = "Warning activity"
# Anchor entity ids, kept across entry unloads so a later removal is still seen
_ANCHORS: HassKey[set[str]] = HassKey(f"{DOMAIN}_activity_anchors")


def activity_anchor_entity_id(hass: HomeAssistant, entry_id: str) -> str | None:
    """Return the enabled anchor of an entry, under its current entity id."""
    registry = er.async_get(hass)
    entity_id = registry.async_get_entity_id("sensor", DOMAIN, f"{entry_id}_warning_activity")
    if entity_id is None or registry.entities[entity_id].disabled:
        return None
    return entity_id


@callback
def _async_write_anchor(hass: HomeAssistant, entity_id: str) -> None:
    """Write the constant anchor state, or drop it while the anchor is disabled."""
    anchor = er.async_get(hass).async_get(entity_id)
    if anchor is None or anchor.disabled:
        hass.states.async_remove(entity_id)
        return
    device = dr.async_get(hass).async_get(anchor.device_id) if anchor.device_id else None
    device_name = (device.name_by_user or device.name) if device else None
    # This state has no Entity to supply Recorder exclusions. Keep household
    # labels live only, including on registry updates after unload.
    entry = hass.config_entries.async_get_entry(anchor.config_entry_id or "")
    zone = entry is not None and entry.data.get(CONF_INSTANCE_TYPE) == INSTANCE_TYPE_ZONE
    hass.states.async_set(
        entity_id,
        "Event log",
        {
            "friendly_name": anchor.name or f"{device_name or 'ABC Emergency'} {_NAME}",
            "icon": anchor.icon or _ICON,
        },
        state_info=None if zone else {"unrecorded_attributes": frozenset({"friendly_name"})},
    )


@callback
def _async_track_anchors(hass: HomeAssistant) -> set[str]:
    """Follow registry changes of the anchors, once per Home Assistant instance."""
    existing: set[str] | None = hass.data.get(_ANCHORS)
    if existing is not None:
        return existing
    anchors: set[str] = set()
    hass.data[_ANCHORS] = anchors

    @callback
    def registry_updated(event: Event[er.EventEntityRegistryUpdatedData]) -> None:
        data = event.data
        entity_id = data["entity_id"]
        old_entity_id = str(data.get("old_entity_id", entity_id))
        if old_entity_id not in anchors:
            return
        if old_entity_id != entity_id or data["action"] == "remove":
            anchors.discard(old_entity_id)
            hass.states.async_remove(old_entity_id)
        if data["action"] != "remove":
            anchors.add(entity_id)
            _async_write_anchor(hass, entity_id)

    hass.bus.async_listen(er.EVENT_ENTITY_REGISTRY_UPDATED, registry_updated)
    return anchors


@callback
def async_setup_warning_activity_anchor(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Register the anchor of a zone or person entry and write its state."""
    device = async_get_or_create_entry_device(hass, entry)
    anchor = er.async_get(hass).async_get_or_create(
        "sensor",
        DOMAIN,
        f"{entry.entry_id}_warning_activity",
        config_entry=entry,
        device_id=device.id,
        has_entity_name=True,
        original_name=_NAME,
        original_icon=_ICON,
        suggested_object_id=f"{device.name} {_NAME}",
    )
    _async_track_anchors(hass).add(anchor.entity_id)
    _async_write_anchor(hass, anchor.entity_id)
