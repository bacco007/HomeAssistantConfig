"""Delete unchanged map markers after 30 days of absence from complete checks (#124).

Owner decision, 23 December 2026: a ``geo_location`` registry row of this
entry is deleted when every complete check for 30 days omitted its incident,
and nobody changed the row. A returning incident gets its marker back. Deleting
a marker says nothing about the incident: ABC can omit a warning, and a zone
or person radius can exclude one that is still active.

Each publication is a check only when it is complete, current, and has a
checked location. Anything else leaves every clock where it was, and a
gap of more than a day restarts them all (see ``marker_absence``). A row is
kept whenever its ownership, contents or Home Assistant's registry layout is
not fully understood.
"""

from __future__ import annotations

import asyncio
import logging
from collections.abc import Callable
from datetime import UTC, datetime
from time import monotonic
from typing import TYPE_CHECKING, Final

import attr
from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import STATE_UNAVAILABLE
from homeassistant.core import HomeAssistant, callback
from homeassistant.core_config import DATA_CUSTOMIZE
from homeassistant.helpers import entity_registry as er
from homeassistant.util import slugify
from homeassistant.util.hass_dict import HassKey

from .const import DOMAIN, INSTANCE_TYPE_PERSON, INSTANCE_TYPE_STATE, SOURCE
from .entity import scoped_marker_entity_id, scoped_marker_prefix

if TYPE_CHECKING:
    from homeassistant.config_entries import ConfigEntry

    from .coordinator import ABCEmergencyCoordinator
    from .models import CoordinatorData

_LOGGER = logging.getLogger(__name__)

# Rows deleted between yields to the event loop.
BATCH_SIZE: Final = 50

_RETIREMENTS: HassKey[dict[str, MarkerRetirement]] = HassKey(f"{DOMAIN}_marker_retirement")

# Home Assistant writes {"should_expose": False} for these assistants on every
# entity it sees. That value alone is not a user choice for a map marker.
_ASSISTANTS: Final = frozenset({"conversation", "cloud.alexa", "cloud.google_assistant"})

# Registry fields Home Assistant or this integration sets. Every other field a
# supported Core defines is one a user can change, and is checked below.
_SYSTEM_FIELDS: Final = frozenset(
    {
        "entity_id",
        "unique_id",
        "platform",
        "previous_unique_id",
        "capabilities",
        "config_entry_id",
        "config_subentry_id",
        "created_at",
        "device_id",
        "domain",
        "has_entity_name",
        "id",
        "modified_at",
        "object_id_base",
        "original_device_class",
        "original_icon",
        "original_name",
        "original_name_unprefixed",
        "suggested_object_id",
        "supported_features",
        "translation_key",
        "unit_of_measurement",
        "_cache",
    }
)
_USER_FIELDS: Final = frozenset(
    {
        "aliases",
        "compat_aliases",
        "area_id",
        "categories",
        "device_class",
        "disabled_by",
        "entity_category",
        "hidden_by",
        "icon",
        "labels",
        "name",
        "options",
    }
)


def _utcnow() -> datetime:
    """Return wall time; replaced in tests."""
    return datetime.now(UTC)


def _monotonic() -> float:
    """Return monotonic time; replaced in tests."""
    return monotonic()


def registry_layout_understood() -> bool:
    """Whether every registry field of this Core is classified above.

    A future Core can add a field a user can set. Until it is reviewed, no
    marker is deleted on that Core.
    """
    entry_class: type = er.RegistryEntry
    if not attr.has(entry_class):
        return False
    names = {field.name for field in attr.fields(entry_class)}
    return names <= _SYSTEM_FIELDS | _USER_FIELDS


def _remove_batch(registry: er.EntityRegistry, entity_ids: list[str]) -> None:
    """Delete rows through the registry, which also removes loaded entities."""
    for entity_id in entity_ids:
        registry.async_remove(entity_id)


class MarkerIdentity:
    """Recognise this entry's marker unique IDs and their generated entity IDs."""

    def __init__(self, entry_id: str, source: str) -> None:
        """Build the prefixes of one entry."""
        self.scoped = scoped_marker_prefix(entry_id)
        self.source_prefix = f"{source}_"
        # SOURCE is the unique ID prefix that v0.1.0 used for every entry.
        self.legacy_prefixes = (self.source_prefix, f"{SOURCE}_")

    def incident_id(self, unique_id: str) -> str | None:
        """Return the incident ID of a marker row, or None if it is not one of ours."""
        if unique_id.startswith(self.scoped):
            encoded = unique_id.removeprefix(self.scoped)
            try:
                incident_id = bytes.fromhex(encoded).decode()
            except ValueError:
                return None
            if not incident_id or incident_id.encode().hex() != encoded:
                return None
            return incident_id
        for prefix in self.legacy_prefixes:
            if unique_id.startswith(prefix) and len(unique_id) > len(prefix):
                return unique_id.removeprefix(prefix)
        return None

    def unique_ids(self, incident_id: str) -> set[str]:
        """Return every unique ID that a marker for this incident can have."""
        return {prefix + incident_id for prefix in self.legacy_prefixes} | {
            self.scoped + incident_id.encode().hex()
        }

    def default_entity_id(self, row: er.RegistryEntry, incident_id: str) -> str:
        """Return the entity ID this integration requests for the row.

        Core stores a collision suffix (``_2``) exactly like a user rename, so
        a suffixed row is kept, as is one named by an old release from its
        headline: neither can be told apart from a rename.
        """
        requested = f"geo_location.{slugify(self.source_prefix + incident_id)}"
        if row.unique_id.startswith(self.scoped):
            return scoped_marker_entity_id(requested, row.unique_id)
        return f"geo_location.{slugify(row.unique_id)}"


def _default_aliases() -> list[object]:
    """Newer Core gives every row a "computed name" alias; older Core gives none."""
    computed_name: object = getattr(er, "COMPUTED_NAME", None)
    return [] if computed_name is None else [computed_name]


def is_untouched(
    hass: HomeAssistant, row: er.RegistryEntry, identity: MarkerIdentity, incident_id: str
) -> bool:
    """Whether a marker row is exactly what Home Assistant and this entry created."""
    if row.entity_id != identity.default_entity_id(row, incident_id):
        return False
    if (
        row.name is not None
        or row.icon is not None
        or row.area_id is not None
        or row.labels
        or row.categories
        or list(row.aliases) != _default_aliases()
        or getattr(row, "compat_aliases", None)
        or row.device_class is not None
        or row.entity_category is not None
        or row.hidden_by is not None
        or row.disabled_by is not None
    ):
        return False
    for domain, options in (row.options or {}).items():
        if domain not in _ASSISTANTS or dict(options) != {"should_expose": False}:
            return False
    # customize.yaml applies to the entity ID, outside the registry.
    customize = hass.data.get(DATA_CUSTOMIZE)
    return customize is None or not customize.get(row.entity_id)


class MarkerRetirement:
    """Observe complete checks and delete unchanged markers that have been absent 30 days."""

    def __init__(
        self,
        hass: HomeAssistant,
        entry: ConfigEntry,
        coordinator: ABCEmergencyCoordinator,
        identity: MarkerIdentity,
        forget_marker: Callable[[str], None],
    ) -> None:
        """Bind to one loaded entry."""
        self._hass = hass
        self._entry = entry
        self._coordinator = coordinator
        self._identity = identity
        self._forget_marker = forget_marker
        self._observed: CoordinatorData | None = None
        self._task: asyncio.Task[None] | None = None
        self._stopped = False
        self._layout_understood = registry_layout_understood()

    @callback
    def async_register(self) -> None:
        """Let entry unload find and stop this retirement."""
        self._hass.data.setdefault(_RETIREMENTS, {})[self._entry.entry_id] = self

    async def async_stop(self) -> None:
        """Stop before platforms unload. The current batch always completes."""
        self._stopped = True
        task = self._task
        if task is None or task.done():
            return
        task.cancel()
        await asyncio.wait([task])

    @callback
    def async_schedule(self) -> None:
        """Consider the current publication once, after listeners have run."""
        data = self._coordinator.data
        if self._stopped or data is None or data is self._observed or not self._layout_understood:
            return
        if self._task is not None and not self._task.done():
            return
        self._observed = data
        self._task = self._entry.async_create_task(
            self._hass, self._async_run(data), f"{DOMAIN} marker retirement"
        )

    def _check_usable(self, data: CoordinatorData) -> bool:
        """Whether this publication is a complete check of a known location."""
        coordinator = self._coordinator
        if (
            self._hass.is_stopping
            or coordinator.data is not data
            or not coordinator.last_update_success
            or not coordinator.coverage_config_current
            or coordinator.history_retired
            or coordinator.diagnostics_publication_gap is not None
            or data.feed_incomplete
            or not data.location_available
            or data.malformed_feed
            or data.ambiguous_ids
            or data.conflicting_source_ids
            or data.source_conflict
            or data.unmatched_containment_marker_ids
            or data.polygon_rejected
            or data.last_successful_feed_check is None
        ):
            return False
        if coordinator.instance_type == INSTANCE_TYPE_STATE:
            return True
        # Without covering history a hull miss cannot rule out containment.
        if coordinator.covering_ids is None:
            return False
        if coordinator.instance_type == INSTANCE_TYPE_PERSON:
            # The live fix must still be the one this check used.
            available, matches = coordinator.person_diagnostics_location()
            return available and matches
        return True

    def _protected_incidents(self, data: CoordinatorData) -> set[str]:
        """Incidents listed now, or that covered the location when last known."""
        coordinator = self._coordinator
        protected = {incident.id for incident in data.incidents}
        protected.update(incident.id for incident in data.containing_incidents)
        protected.update(coordinator.covering_ids or ())
        protected.update(coordinator.previously_containing_ids)
        return protected

    def _candidate(self, row: er.RegistryEntry, protected: set[str]) -> str | None:
        """Return the incident ID if a row may be measured and later deleted.

        Callers read ``row`` from the registry in the same step. Its domain is
        always ``geo_location`` here because ``is_untouched`` requires the
        generated ``geo_location.`` entity ID, from which Core derives it.
        """
        if (
            row.config_entry_id != self._entry.entry_id
            or row.platform != DOMAIN
            or getattr(row, "config_subentry_id", None) is not None
        ):
            return None
        incident_id = self._identity.incident_id(row.unique_id)
        if incident_id is None or incident_id in protected:
            return None
        # A marker showing anything but "unavailable" is in use.
        state = self._hass.states.get(row.entity_id)
        if state is not None and state.state != STATE_UNAVAILABLE:
            return None
        return incident_id if is_untouched(self._hass, row, self._identity, incident_id) else None

    def _candidates(self, data: CoordinatorData) -> dict[str, str]:
        """Map unique ID to entity ID for every row that qualifies now."""
        registry = er.async_get(self._hass)
        protected = self._protected_incidents(data)
        return {
            row.unique_id: row.entity_id
            for row in er.async_entries_for_config_entry(registry, self._entry.entry_id)
            if self._candidate(row, protected) is not None
        }

    async def _async_run(self, data: CoordinatorData) -> None:
        """Record one check and delete rows that are due, in bounded batches."""
        # Let Core finish this publication (success flag, person revision).
        await asyncio.sleep(0)
        if not self._check_usable(data):
            return
        ledger = self._coordinator.marker_absence
        revision = ledger.revision
        due = ledger.observe(_utcnow(), _monotonic(), self._candidates(data))
        removed = 0
        try:
            if due:
                removed = await self._async_delete(data, sorted(due))
        finally:
            if removed:
                # Counts only: never an incident ID, headline or place.
                _LOGGER.info(
                    "Removed %d unchanged map marker(s) absent from complete checks "
                    "for 30 days; incidents can still be active",
                    removed,
                )
        if ledger.revision != revision:
            await self._coordinator.async_save_marker_absence()

    def _release(self, registry: er.EntityRegistry, incident_id: str) -> None:
        """Let a returning incident get a new marker once this entry has no row of it.

        Another entry's row with the same legacy ID does not count: this entry
        then uses its scoped ID.
        """
        for candidate in self._identity.unique_ids(incident_id):
            entity_id = registry.async_get_entity_id("geo_location", DOMAIN, candidate)
            row = registry.async_get(entity_id) if entity_id is not None else None
            if row is not None and row.config_entry_id == self._entry.entry_id:
                return
        self._forget_marker(incident_id)

    async def _async_delete(self, data: CoordinatorData, due: list[str]) -> int:
        """Delete due rows, rechecking every condition before each batch."""
        registry = er.async_get(self._hass)
        ledger = self._coordinator.marker_absence
        removed = 0
        for offset in range(0, len(due), BATCH_SIZE):
            if (
                self._entry.state is not ConfigEntryState.LOADED
                or self._stopped
                or not self._check_usable(data)
            ):
                break
            now = _utcnow()
            protected = self._protected_incidents(data)
            # unique ID -> (entity ID, incident ID), rechecked at deletion time.
            batch: dict[str, tuple[str, str]] = {}
            for unique_id in due[offset : offset + BATCH_SIZE]:
                entity_id = registry.async_get_entity_id("geo_location", DOMAIN, unique_id)
                row = registry.async_get(entity_id) if entity_id is not None else None
                if row is None or not ledger.is_due(unique_id, now):
                    continue
                if (incident_id := self._candidate(row, protected)) is not None:
                    batch[unique_id] = (row.entity_id, incident_id)
            _remove_batch(registry, [entity_id for entity_id, _ in batch.values()])
            ledger.forget(batch)
            for _, incident_id in batch.values():
                self._release(registry, incident_id)
            removed += len(batch)
            # Yield so entity removal and other work run between batches.
            await asyncio.sleep(0)
        return removed


async def async_stop_marker_retirement(hass: HomeAssistant, entry_id: str) -> None:
    """Stop an entry's marker clean-up, if any, before its platforms unload."""
    retirement = hass.data.get(_RETIREMENTS, {}).pop(entry_id, None)
    if retirement is not None:
        await retirement.async_stop()
