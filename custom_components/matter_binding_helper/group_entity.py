"""Shared base and platform plumbing for Matter group entities (issue #397).

Each group in the GroupStore becomes one entity (light or switch, picked from
the group's clusters). Entities are added/updated/removed live from GroupStore
change notifications, so creating or deleting a group in the panel needs no
restart. Commands are forwarded to the members' HA Matter entities; see
matter/group_entities.py for the logic.
"""

from __future__ import annotations

import logging
from collections.abc import Callable
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import Event, HomeAssistant, callback
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.entity import Entity
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.event import async_track_state_change_event

from .const import CONF_GROUP_ENTITIES, DEFAULT_GROUP_ENTITIES, DOMAIN
from .matter.demo import is_demo_mode
from .matter.group_entities import (
    MEMBER_DOMAINS,
    AggregatedState,
    aggregate_states,
    async_forward_command,
    group_entity_domain,
    group_unique_id,
    resolve_member_entities,
)
from .matter.group_store import (
    GROUP_EVENT_CREATED,
    GROUP_EVENT_DELETED,
    GROUP_EVENT_UPDATED,
    GroupRecord,
    get_group_store,
)

_LOGGER = logging.getLogger(__name__)

GROUP_ENTITY_DOMAINS = ("light", "switch")


def group_entities_enabled(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Return True if group entities should be created for this entry."""
    return bool(
        entry.options.get(CONF_GROUP_ENTITIES, DEFAULT_GROUP_ENTITIES)
    ) and not is_demo_mode(hass)


@callback
def async_remove_stale_group_entities(
    hass: HomeAssistant,
    entry: ConfigEntry,
    domain: str,
    keep_unique_ids: set[str],
) -> None:
    """Drop registry entries for groups that no longer exist (or are disabled)."""
    registry = er.async_get(hass)
    for reg_entry in er.async_entries_for_config_entry(registry, entry.entry_id):
        if reg_entry.domain != domain or reg_entry.platform != DOMAIN:
            continue
        if reg_entry.unique_id not in keep_unique_ids:
            registry.async_remove(reg_entry.entity_id)


async def async_setup_group_platform(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
    domain: str,
    entity_factory: Callable[[GroupRecord], MatterGroupEntity],
) -> None:
    """Create one entity per group of ``domain`` and follow store changes."""
    if not group_entities_enabled(hass, entry):
        async_remove_stale_group_entities(hass, entry, domain, set())
        return

    store = get_group_store(hass)
    await store.async_load()

    entities: dict[int, MatterGroupEntity] = {}

    @callback
    def _async_add(record: GroupRecord) -> None:
        if group_entity_domain(record.clusters) != domain:
            return
        if record.group_id in entities:
            return
        entity = entity_factory(record)
        entities[record.group_id] = entity
        async_add_entities([entity])

    records = store.list_groups()
    async_remove_stale_group_entities(
        hass,
        entry,
        domain,
        {
            group_unique_id(r.group_id)
            for r in records
            if group_entity_domain(r.clusters) == domain
        },
    )
    for record in records:
        _async_add(record)

    @callback
    def _async_on_group_change(event: str, group_id: int) -> None:
        if event == GROUP_EVENT_CREATED:
            record = store.get_group(group_id)
            if record is not None:
                _async_add(record)
        elif event == GROUP_EVENT_UPDATED:
            entity = entities.get(group_id)
            record = store.get_group(group_id)
            if entity is not None and record is not None:
                entity.async_update_record(record)
        elif event == GROUP_EVENT_DELETED:
            entity = entities.pop(group_id, None)
            if entity is None:
                return
            registry = er.async_get(hass)
            if entity.entity_id and registry.async_get(entity.entity_id):
                # Removing the registry entry also removes the entity from hass.
                registry.async_remove(entity.entity_id)
            else:
                hass.async_create_task(entity.async_remove())

    entry.async_on_unload(store.async_add_listener(_async_on_group_change))


class MatterGroupEntity(Entity):
    """Base for an entity that represents one Matter group."""

    _attr_should_poll = False
    _attr_has_entity_name = False
    _group_domain: str

    def __init__(self, record: GroupRecord) -> None:
        self._group_id = record.group_id
        self._members: list[dict[str, int]] = list(record.members)
        self._member_entity_ids: list[str] = []
        self._unsub_state: Callable[[], None] | None = None
        self._aggregate = AggregatedState(
            available=False, is_on=None, brightness=None, supports_brightness=False
        )
        self._attr_name = record.name
        self._attr_unique_id = group_unique_id(record.group_id)

    # -- lifecycle ----------------------------------------------------------

    async def async_added_to_hass(self) -> None:
        """Resolve members and start following their state."""
        await super().async_added_to_hass()
        # Matter entities created after us (e.g. a newly commissioned member)
        # only become resolvable once they hit the entity registry.
        self.async_on_remove(
            self.hass.bus.async_listen(
                er.EVENT_ENTITY_REGISTRY_UPDATED,
                self._async_member_registry_updated,
                event_filter=_matter_registry_change,
            )
        )
        self._async_resubscribe()

    async def async_will_remove_from_hass(self) -> None:
        """Stop following member state."""
        if self._unsub_state is not None:
            self._unsub_state()
            self._unsub_state = None
        await super().async_will_remove_from_hass()

    @callback
    def async_update_record(self, record: GroupRecord) -> None:
        """Apply a membership/name change from the group store."""
        self._members = list(record.members)
        self._attr_name = record.name
        if self.hass is not None:
            self._async_resubscribe()

    @callback
    def _async_member_registry_updated(self, _event: Event) -> None:
        self._async_resubscribe()

    @callback
    def _async_resubscribe(self) -> None:
        member_ids = resolve_member_entities(
            self.hass, self._members, MEMBER_DOMAINS[self._group_domain]
        )
        if member_ids != self._member_entity_ids or self._unsub_state is None:
            if self._unsub_state is not None:
                self._unsub_state()
            self._member_entity_ids = member_ids
            self._unsub_state = async_track_state_change_event(
                self.hass, member_ids, self._async_member_changed
            )
        self._async_refresh_state()
        self.async_write_ha_state()

    @callback
    def _async_member_changed(self, _event: Event) -> None:
        self._async_refresh_state()
        self.async_write_ha_state()

    @callback
    def _async_refresh_state(self) -> None:
        states = [self.hass.states.get(eid) for eid in self._member_entity_ids]
        self._aggregate = aggregate_states(states)

    # -- state ---------------------------------------------------------------

    @property
    def available(self) -> bool:
        """Available while at least one member is."""
        return self._aggregate.available

    @property
    def is_on(self) -> bool | None:
        """On if any member is on."""
        return self._aggregate.is_on

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Expose members like HA groups do, plus the Matter group id."""
        return {
            "entity_id": list(self._member_entity_ids),
            "matter_group_id": self._group_id,
        }

    # -- commands ------------------------------------------------------------

    async def _async_forward(self, turn_on: bool, light_data: dict[str, Any]) -> None:
        await async_forward_command(
            self.hass,
            self._member_entity_ids,
            turn_on,
            light_data,
            context=self._context,
        )

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Turn all members on."""
        await self._async_forward(True, kwargs)

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Turn all members off."""
        await self._async_forward(False, kwargs)


@callback
def _matter_registry_change(event_data: Any) -> bool:
    """React to entities appearing, disappearing or being (re-)enabled."""
    return event_data.get("action") in ("create", "remove", "update")
