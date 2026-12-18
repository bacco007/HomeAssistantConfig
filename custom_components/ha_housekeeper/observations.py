"""Persistent first-seen observations for diagnoses."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers.storage import Store

from .const import STORAGE_KEY, STORAGE_VERSION

SAVE_DELAY = 10  # seconds; coalesces writes and is flushed when Home Assistant stops
# Keys of groups that are followed on their own (see ``async_track_group``): the update of the
# classifications leaves them alone.
GROUP_PREFIXES = (
    "orphan_stat:",
    "attrs:",
    "battery:",
    "entry_refs:",
    "person_refs:",
    "person_gone:",
)
BATTERY_KEY = (
    "battery:"  # per battery entity: its last level in percent or "low" flag, kept while it is gone
)
START_BACK_KEPT = 3  # how many returns after a restart are remembered per object
ATTRS_KEY = (
    "attrs:"  # per entity a template helper reads an attribute of: the names it has shown so far
)
ENTRY_REFS_KEY = (
    "entry_refs:"  # per config entry: the entities its settings name, with their registry IDs
)
PERSON_REFS_KEY = "person_refs:"  # the same per person: its device trackers
PERSON_GONE_KEY = "person_gone:"  # per person and tracker: since when the tracker is missing


class ObservationStore:
    """Remember when Housekeeper first observed a classification."""

    def __init__(self, hass: HomeAssistant) -> None:
        self._store: Store[dict[str, Any]] = Store(hass, STORAGE_VERSION, STORAGE_KEY)
        self._items: dict[str, dict[str, Any]] = {}

    async def async_load(self) -> None:
        """Load observations."""
        data = await self._store.async_load()
        if isinstance(data, dict) and isinstance(data.get("items"), dict):
            self._items = data["items"]

    async def async_update(
        self,
        classifications: dict[str, str],
        observed_at: datetime,
        at_start: frozenset[str] = frozenset(),
    ) -> None:
        """Update classification periods and persist changed data.

        ``at_start`` holds what is down at the first full scan after Home Assistant started. One that
        had a value before then went down with the restart; how long it takes to come back is kept.
        """
        timestamp = observed_at.isoformat()
        changed = False
        active_ids = set(classifications)

        for object_id, classification in classifications.items():
            previous = self._items.get(object_id)
            if previous is None or previous.get("classification") != classification:
                item: dict[str, Any] = {"classification": classification, "since": timestamp}
                # Without a value now, but with one before: that is what makes "unknown" a problem.
                if (
                    previous is not None
                    and classification in ("unknown", "unavailable")
                    and (previous.get("classification") == "active" or previous.get("had_value"))
                ):
                    item["had_value"] = True
                # How often it came back with a value after it had none: an entity that follows its device does.
                returns = (previous or {}).get("returns", 0)
                if (
                    classification == "active"
                    and previous is not None
                    and previous.get("classification") in ("unknown", "unavailable")
                ):
                    returns += 1
                if returns:
                    item["returns"] = returns
                back = list((previous or {}).get("start_back") or [])
                start = (previous or {}).get("start")
                if classification in ("unknown", "unavailable"):
                    # "unknown" and "unavailable" in turns are one outage: its start stays.
                    if (
                        not start
                        and object_id in at_start
                        and previous is not None
                        and previous.get("classification") == "active"
                    ):
                        start = timestamp
                    if start:
                        item["start"] = start
                elif classification == "active" and start:
                    seconds = (observed_at - datetime.fromisoformat(start)).total_seconds()
                    back = [*back, round(seconds)][-START_BACK_KEPT:]
                if back:
                    item["start_back"] = back
                self._items[object_id] = item
                changed = True

        for object_id in set(self._items) - active_ids:
            if object_id.startswith(GROUP_PREFIXES):
                continue
            del self._items[object_id]
            changed = True

        if changed:
            self._store.async_delay_save(lambda: {"items": self._items}, SAVE_DELAY)

    async def async_track_group(self, prefix: str, ids: set[str], observed_at: datetime) -> None:
        """Follow how long each id of a group has been there without a break.

        An id seen for the first time starts a period, an id that is gone ends it, so the period of
        one that disappears and comes back starts again.
        """
        timestamp = observed_at.isoformat()
        changed = False
        for object_id in ids:
            if f"{prefix}{object_id}" not in self._items:
                self._items[f"{prefix}{object_id}"] = {"classification": "seen", "since": timestamp}
                changed = True
        for key in [k for k in self._items if k.startswith(prefix) and k[len(prefix) :] not in ids]:
            del self._items[key]
            changed = True
        if changed:
            self._store.async_delay_save(lambda: {"items": self._items}, SAVE_DELAY)

    async def async_remember_attributes(
        self, referenced: set[str], live: dict[str, set[str]], observed_at: datetime
    ) -> None:
        """Keep, per referenced entity, every attribute name it has shown and since when it is watched.

        ``live`` holds the names of the entities that can be read now. The names only grow, so an
        attribute that was there once is never "missing"; an entity no template names any more is
        forgotten.
        """
        timestamp = observed_at.isoformat()
        changed = False
        for entity_id, names in live.items():
            if entity_id not in referenced:
                continue
            item = self._items.get(f"{ATTRS_KEY}{entity_id}")
            if item is None:
                self._items[f"{ATTRS_KEY}{entity_id}"] = {
                    "classification": "seen",
                    "since": timestamp,
                    "names": sorted(names),
                }
                changed = True
            elif not names <= set(item.get("names") or []):
                item["names"] = sorted(names | set(item.get("names") or []))
                changed = True
        for key in [k for k in self._items if k.startswith(ATTRS_KEY)]:
            if key[len(ATTRS_KEY) :] not in referenced:
                del self._items[key]
                changed = True
        if changed:
            self._store.async_delay_save(lambda: {"items": self._items}, SAVE_DELAY)

    def remember_batteries(
        self, levels: dict[str, float | bool], present: set[str], observed_at: datetime
    ) -> None:
        """Keep the last reading of each battery entity, so it is known once the device is silent.

        ``levels`` holds the entities that report now: a level in percent, or for a binary sensor
        "battery low" whether it is on. ``present`` is every battery entity there is; one that is gone
        from the registry is forgotten.
        """
        timestamp = observed_at.isoformat()
        changed = False
        for entity_id, level in levels.items():
            key = f"{BATTERY_KEY}{entity_id}"
            item = self._items.get(key)
            # A flag is kept as "low", apart from "level": True would otherwise read as 1 %.
            field = "low" if isinstance(level, bool) else "level"
            if item is None or field not in item or item[field] != level:
                self._items[key] = {
                    "classification": "seen",
                    "since": timestamp,
                    field: level,
                    "at": timestamp,
                }
                changed = True
        for key in [k for k in self._items if k.startswith(BATTERY_KEY)]:
            if key[len(BATTERY_KEY) :] not in present:
                del self._items[key]
                changed = True
        if changed:
            self._store.async_delay_save(lambda: {"items": self._items}, SAVE_DELAY)

    def last_battery(self, entity_id: str) -> tuple[float | bool, str] | None:
        """The last reading of a battery entity (level or "low" flag) and when; None if never seen."""
        item = self._items.get(f"{BATTERY_KEY}{entity_id}")
        if not item:
            return None
        at = str(item.get("at") or item.get("since") or "")
        if isinstance(item.get("low"), bool):
            return item["low"], at
        level = item.get("level")
        if isinstance(level, bool) or not isinstance(level, int | float):
            return None
        return float(level), at

    def remember_entry_references(
        self,
        references: dict[str, dict[str, str]],
        observed_at: datetime,
        prefix: str = ENTRY_REFS_KEY,
    ) -> None:
        """Keep which registered entities the settings of each config entry name (entity ID -> registry ID).

        The registry ID stays when an entity is renamed, so a name that is gone later can be told apart
        as renamed or deleted. ``references`` is everything there is now: the rest is forgotten.
        """
        changed = False
        for entry_id, entities in references.items():
            key = f"{prefix}{entry_id}"
            if entities and (self._items.get(key) or {}).get("entities") != entities:
                self._items[key] = {
                    "classification": "seen",
                    "since": observed_at.isoformat(),
                    "entities": dict(entities),
                }
                changed = True
        for key in [k for k in self._items if k.startswith(prefix)]:
            if not references.get(key[len(prefix) :]):
                del self._items[key]
                changed = True
        if changed:
            self._store.async_delay_save(lambda: {"items": self._items}, SAVE_DELAY)

    def entry_references(self, entry_id: str, prefix: str = ENTRY_REFS_KEY) -> dict[str, str]:
        """The entities the settings of a config entry named so far, with their registry IDs."""
        return dict((self._items.get(f"{prefix}{entry_id}") or {}).get("entities") or {})

    def attributes_seen(self, entity_id: str) -> tuple[set[str], str | None]:
        """The attribute names the entity has shown, and since when it is watched (None: not yet)."""
        item = self._items.get(f"{ATTRS_KEY}{entity_id}")
        if not item:
            return set(), None
        return set(item.get("names") or []), item.get("since")

    def had_value(self, object_id: str) -> bool:
        """Whether the object had a value before it lost it; false for one never seen working."""
        item = self._items.get(object_id)
        return bool(item and item.get("had_value"))

    def returns(self, object_id: str) -> int:
        """How often the object came back with a value after it had none, since it is watched."""
        item = self._items.get(object_id)
        return int((item or {}).get("returns") or 0)

    def began_at_start(self, object_id: str) -> bool:
        """Whether the object is down since a start of Home Assistant."""
        return bool((self._items.get(object_id) or {}).get("start"))

    def start_back(self, object_id: str) -> list[int]:
        """Seconds the object took to come back after its last restarts, the latest last."""
        return list((self._items.get(object_id) or {}).get("start_back") or [])

    def since(self, object_id: str, classification: str) -> str | None:
        """Return the start of the current continuously observed classification."""
        item = self._items.get(object_id)
        if item and item.get("classification") == classification:
            return item.get("since")
        return None
