"""After disabling dead entities: do other entities of the same integration fail?

Disabling an entity can take something with it that shares the device or
the connection. For a while after the action Storage Manager watches the
other entities of the same device (and the devices connected through it)
that were working at that moment; for an entity without a device, those of
its config entry, unless that entry is a hub with many entities.
It reports one that went down within a day of the action, has had no valid
value since and has been down for hours, as a hint (not proof) with a way
to enable the entities again.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping, Sequence
import time
from typing import TYPE_CHECKING, Any, TypedDict
import uuid

from homeassistant.const import STATE_UNAVAILABLE, STATE_UNKNOWN
from homeassistant.core import CoreState
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er

from .const import DOMAIN
from .dead import EnableResult
from .store import Watch

if TYPE_CHECKING:
    from .coordinator import StorageCoordinator

WATCH_DAYS = 14  # how long after the action a failure is reported
DOWN_WITHIN = 24 * 3600  # it must go down within this time after the action
DOWN_FOR = 3 * 3600  # and stay down this long (a short dropout does not count)
NAMES_MAX = 8
# an entity without a device in an entry with more than this many entities
# (a hub: MQTT, Zigbee) has no neighbours worth watching: a battery that dies
# somewhere would be reported as caused by the action
ENTRY_MAX = 50
# at the start only entities with a value are watched; afterwards only
# unavailable counts as down: many working entities go to unknown on purpose
# (a washing machine's remaining time after a cycle, a forecast at night)
NO_VALUE = (STATE_UNAVAILABLE, STATE_UNKNOWN)
# an open hint nobody answers ends after this long (HA's "Ignore" keeps it
# out of sight, but the watch would stay in the store for good)
FLAGGED_MAX_DAYS = 60


def evaluate(watch: Watch, states: Mapping[str, tuple[str, float] | None], now: float) -> Watch:
    """The watch after a look at the current states (a new dict, pure).

    ``states`` maps each watched entity to (state, last_changed) or None when
    it no longer exists. ``watched`` keeps per entity since when it is down
    (None while it works), so a restart that resets last_changed does not
    hide how long it has been down.
    """
    at = float(watch["at"])
    watched: dict[str, float | None] = {}
    for entity_id, since in (watch.get("watched") or {}).items():
        current = states.get(entity_id)
        if current is None:
            continue  # removed since: nothing to report about it
        state, changed = current
        if state == STATE_UNAVAILABLE:
            watched[entity_id] = float(since) if since is not None else max(float(changed), at)
        else:
            watched[entity_id] = None
    flagged = sorted(
        entity_id
        for entity_id, since in watched.items()
        if since is not None and since - at <= DOWN_WITHIN and now - since >= DOWN_FOR
    )
    return {**watch, "watched": watched, "flagged": flagged}


def expired(watch: Watch, now: float) -> bool:
    """The watch ended: nothing new after WATCH_DAYS.

    A hint that is still open stays until it is answered or the neighbour
    works again: it would otherwise vanish with the entities still disabled.
    """
    age = now - float(watch["at"])
    if watch.get("flagged"):
        return age > FLAGGED_MAX_DAYS * 86400
    return age > WATCH_DAYS * 86400


class Neighbour(TypedDict):
    """An entity by its name."""

    entity_id: str
    name: str


class Failed(Neighbour):
    """A neighbour that went down."""

    since: float | None


class Hint(TypedDict):
    """Something disabled, and what failed since."""

    id: str
    at: float
    title: str
    disabled: list[Neighbour]
    failed: list[Failed]


class _Group(TypedDict):
    """Entities about to be disabled that share a device or config entry."""

    title: str
    disabled: list[str]
    candidates: dict[str, er.RegistryEntry]


class PostDisableWatch:
    """Watch the neighbours of entities Storage Manager disabled."""

    def __init__(self, coordinator: StorageCoordinator) -> None:
        """Keep the coordinator: store and hass come from it."""
        self._c = coordinator

    @property
    def watches(self) -> list[Watch]:
        """The running watches (stored)."""
        return self._c.store.data.post_disable

    def _neighbours(
        self, entry: er.RegistryEntry
    ) -> tuple[str, str, list[er.RegistryEntry]] | None:
        """(group key, title, candidates) for one entity about to be disabled."""
        hass = self._c.hass
        ent_reg = er.async_get(hass)
        if entry.device_id:
            dev_reg = dr.async_get(hass)
            device = dev_reg.async_get(entry.device_id)
            # typed as a collection of devices, a mapping by id at run time
            items: Any = dev_reg.devices
            known = items.values() if isinstance(items, Mapping) else items
            children = {
                d.id for d in list(known) if getattr(d, "via_device_id", None) == entry.device_id
            }
            own = er.async_entries_for_device(ent_reg, entry.device_id)
            found = own + [e for d in children for e in er.async_entries_for_device(ent_reg, d)]
            # a hub device (a Zigbee bridge, a gateway) has whole networks
            # behind it: then only its own entities, and none if even those
            # are too many
            if len(found) > ENTRY_MAX:
                found = own
            if len(found) > ENTRY_MAX:
                return None
            title = (device.name_by_user or device.name) if device else None
            return f"device:{entry.device_id}", str(title or entry.device_id), found
        if not entry.config_entry_id:
            return None
        found = er.async_entries_for_config_entry(ent_reg, entry.config_entry_id)
        if len(found) > ENTRY_MAX:
            return None
        config_entry = hass.config_entries.async_get_entry(entry.config_entry_id)
        title = config_entry.title if config_entry else entry.config_entry_id
        return f"entry:{entry.config_entry_id}", str(title), found

    def start(self, entity_ids: Iterable[str]) -> list[str]:
        """Before disabling: note the working neighbours per device (or entry).

        Called with the entities about to be disabled; returns the ids of the
        watches started.
        """
        hass = self._c.hass
        ent_reg = er.async_get(hass)
        wanted = set(entity_ids)
        groups: dict[str, _Group] = {}
        for entity_id in sorted(wanted):
            entry = ent_reg.async_get(entity_id)
            if entry is None or entry.disabled_by is not None:
                continue
            found = self._neighbours(entry)
            if found is None:
                continue
            key, title, candidates = found
            group = groups.setdefault(key, {"title": title, "disabled": [], "candidates": {}})
            group["disabled"].append(entity_id)
            for neighbour in candidates:
                group["candidates"][neighbour.entity_id] = neighbour
        now = time.time()
        started = []
        for key, group in groups.items():
            watched: dict[str, float | None] = {}
            for neighbour in group["candidates"].values():
                if neighbour.entity_id in wanted or neighbour.disabled_by is not None:
                    continue
                if neighbour.platform == DOMAIN:
                    continue
                state = hass.states.get(neighbour.entity_id)
                if state is None or state.state in NO_VALUE:
                    continue  # not working now: its failure is not ours
                watched[neighbour.entity_id] = None
            if not watched:
                continue
            # unique also for two actions in the same second
            watch_id = f"{int(now)}_{uuid.uuid4().hex[:8]}"
            self.watches.append(
                {
                    "id": watch_id,
                    "at": now,
                    "entry": key,
                    "title": group["title"],
                    "disabled": group["disabled"],
                    "watched": watched,
                    "flagged": [],
                }
            )
            started.append(watch_id)
        if started:
            self._c.store.schedule_save()
        return started

    def check(self, now: float | None = None) -> bool:
        """Look at the neighbours again; True when something changed."""
        now = time.time() if now is None else now
        hass = self._c.hass
        if hass.state is not CoreState.running:
            # while starting, integrations still add their entities: a
            # neighbour without a state yet would be dropped from the watch
            return False
        before = self.watches
        after = []
        for watch in before:
            states: dict[str, tuple[str, float] | None] = {}
            for entity_id in watch.get("watched") or {}:
                state = hass.states.get(entity_id)
                states[entity_id] = (
                    (state.state, state.last_changed.timestamp()) if state is not None else None
                )
            looked = evaluate(watch, states, now)
            if not expired(looked, now):
                after.append(looked)
        if after == before:
            return False
        self._c.store.data.post_disable = after
        self._c.store.schedule_save()
        return True

    def forget(self, entity_ids: Iterable[str]) -> None:
        """Entities enabled again: they no longer belong to a watch."""
        gone = set(entity_ids)
        kept = []
        for watch in self.watches:
            disabled = [e for e in watch["disabled"] if e not in gone]
            if disabled:
                watch = {**watch, "disabled": disabled}
                kept.append(watch)
        if kept != self.watches:
            self._c.store.data.post_disable = kept
            self._c.store.schedule_save()

    def dismiss(self, watch_id: str) -> bool:
        """The user looked and it is fine: end the watch."""
        kept = [w for w in self.watches if w["id"] != watch_id]
        if len(kept) == len(self.watches):
            return False
        self._c.store.data.post_disable = kept
        self._c.store.schedule_save()
        return True

    def get(self, watch_id: str) -> Watch | None:
        """One watch by id."""
        return next((w for w in self.watches if w["id"] == watch_id), None)

    def _name(self, entity_id: str) -> str:
        state = self._c.hass.states.get(entity_id)
        if state is not None and state.name:
            return str(state.name)
        entry = er.async_get(self._c.hass).async_get(entity_id)
        if entry is not None:
            return str(entry.name or entry.original_name or entity_id)
        return entity_id

    def summary(self) -> list[Hint]:
        """Watches with a failed neighbour, for the panel and the repair issue."""
        return [
            {
                "id": w["id"],
                "at": w["at"],
                "title": w["title"],
                "disabled": [{"entity_id": e, "name": self._name(e)} for e in w["disabled"]],
                "failed": [
                    {"entity_id": e, "name": self._name(e), "since": w["watched"].get(e)}
                    for e in w["flagged"]
                ],
            }
            for w in self.watches
            if w["flagged"]
        ]

    def names(self, items: Sequence[Neighbour]) -> str:
        """A short list of names for a repair text."""
        shown = ", ".join(i["name"] for i in items[:NAMES_MAX])
        return shown + (f" (+{len(items) - NAMES_MAX})" if len(items) > NAMES_MAX else "")

    async def async_enable(self, watch_id: str) -> EnableResult:
        """Enable the watch's entities again (the hint was right)."""
        watch = self.get(watch_id)
        if watch is None:
            return {"enabled": []}
        # enabling them again ends the watch (forget)
        return await self._c.async_enable_dead(list(watch["disabled"]))
