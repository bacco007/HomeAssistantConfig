"""Switched-off helpers, automations, scripts and scenes that nothing uses.

They are left over from trying something out: an automation turned off
months ago, a helper disabled with its config entry. So are the sensors
the Energy dashboard made for a source it no longer has (cost,
compensation, power). Storage Manager does not delete configuration; it
lists them with a link to where Home Assistant deletes them. Their recorded history then counts as orphaned and goes with
the orphan cleanup.
"""

from __future__ import annotations

import logging
import time
from typing import TYPE_CHECKING, Any, TypedDict

from homeassistant.const import ATTR_RESTORED, STATE_OFF
from homeassistant.core import CoreState
from homeassistant.helpers import entity_registry as er
from homeassistant.util import dt as dt_util

from .analysis_types import Amount
from .const import USAGE_MAX_AGE
from .usage import SwitchedOffUser

if TYPE_CHECKING:
    from .coordinator import StorageCoordinator

_LOGGER = logging.getLogger(__name__)

OFF_DAYS = 30  # switched off (and not run) for at least this long
# helpers set up in YAML or the helpers page under their own domain
HELPER_DOMAINS = frozenset(
    {
        "input_boolean",
        "input_number",
        "input_select",
        "input_text",
        "input_datetime",
        "input_button",
        "counter",
        "timer",
        "schedule",
    }
)
# helpers set up as config entries ("Create helper"), by their integration
HELPER_PLATFORMS = frozenset(
    {
        "derivative",
        "filter",
        "generic_hygrostat",
        "generic_thermostat",
        "group",
        "history_stats",
        "integration",
        "min_max",
        "mold_indicator",
        "random",
        "statistics",
        "switch_as_x",
        "template",
        "threshold",
        "tod",
        "trend",
        "utility_meter",
    }
)
EDITORS = {"automation": "automation", "script": "script", "scene": "scene"}
# the sensors the Energy dashboard makes; the integration forgets one when its
# source goes from the dashboard, the registry entry stays
ENERGY = "energy"
ENERGY_PATH = "/config/entities?domain=energy"
# who switched it off: a person (directly or with the helper's config entry);
# entities an integration disables by default are not left-overs
OFF_BY = (er.RegistryEntryDisabler.USER, er.RegistryEntryDisabler.CONFIG_ENTRY)


def kind_of(entry: er.RegistryEntry) -> str | None:
    """automation, script, scene or helper; None for anything an integration provides."""
    domain = entry.domain
    if entry.platform == ENERGY and domain == "sensor":
        return ENERGY
    if domain in EDITORS and entry.platform == domain:
        return domain
    if domain in HELPER_DOMAINS and entry.platform == domain:
        return "helper"
    # set up with "Create helper"; the same platforms in YAML are not
    # deleted on the helpers page
    if entry.platform in HELPER_PLATFORMS and entry.config_entry_id:
        return "helper"
    return None


def editor_path(entry: er.RegistryEntry, kind: str) -> str:
    """Where Home Assistant edits or deletes it."""
    # the editors go by the key in the configuration: the unique id (the
    # entity id changes with a rename, the key does not)
    if kind in ("automation", "script", "scene") and entry.unique_id:
        return f"/config/{kind}/edit/{entry.unique_id}"
    if kind in ("automation", "script", "scene"):
        return f"/config/{kind}/dashboard"
    if kind == ENERGY:
        return ENERGY_PATH
    return "/config/helpers"


class _Found(TypedDict):
    """A helper, automation, script or scene that is switched off."""

    entity_id: str
    name: str
    # automation, script, scene, helper or energy
    kind: str
    # by a person; else the automation is turned off, or the source is gone
    disabled: bool
    # the Energy dashboard no longer makes it
    left_over: bool
    since: float
    # where Home Assistant edits or deletes it
    path: str


class LeftOver(_Found):
    """One that nothing uses."""

    # switched-off things that name it
    inactive: list[SwitchedOffUser]
    bytes: int


class Listed(TypedDict):
    """The left-overs, the largest first."""

    items: list[LeftOver]
    bytes: int


class SwitchedOff:
    """Switched-off helpers, automations, scripts and scenes nothing uses."""

    def __init__(self, coordinator: StorageCoordinator) -> None:
        """Keep the coordinator: hass, store and usage come from it."""
        self._c = coordinator
        self._summary: Amount | None = None
        self._summary_key: tuple[Any, ...] | None = None

    def _off_since(self, entry: er.RegistryEntry, now: float) -> float | None:
        """Since when it is switched off at the latest (a lower bound), if it is.

        - disabled by a person: the registry entry's last change (the disable
          or something after it)
        - an automation turned off: when Storage Manager first saw it off,
          kept across restarts; its first sighting counts from its
          last_changed (a restart moves that later, never earlier)
        """
        hass = self._c.hass
        seen = self._c.store.data.seen_off
        if entry.disabled_by in OFF_BY:
            return entry.modified_at.timestamp()
        if entry.disabled_by is None and entry.platform == ENERGY:
            if not self.left_over(entry.entity_id):
                return None
            if entry.entity_id not in seen:
                seen[entry.entity_id] = now
                self._c.store.schedule_save()
            return seen[entry.entity_id]
        if entry.disabled_by is not None or entry.domain != "automation":
            return None
        state = hass.states.get(entry.entity_id)
        if state is None or state.state != STATE_OFF:
            return None
        if entry.entity_id not in seen:
            seen[entry.entity_id] = min(state.last_changed.timestamp(), now)
            self._c.store.schedule_save()
        # run by hand while off (automation.trigger): counts from that run
        last = state.attributes.get("last_triggered")
        ran = dt_util.parse_datetime(str(last)) if last else None
        return max(seen[entry.entity_id], ran.timestamp() if ran is not None else 0.0)

    def _energy_ready(self) -> bool:
        """Home Assistant runs and the energy sensors are set up.

        Before that every one of them still lacks its state.
        """
        hass = self._c.hass
        return hass.state is CoreState.running and f"{ENERGY}.sensor" in hass.config.components

    def left_over(self, entity_id: str) -> bool:
        """The Energy dashboard no longer makes this sensor.

        Home Assistant writes the "restored" placeholder for a registry entry
        nothing provides, at the start and when an entity goes at run time.
        No state at all is something else: a sensor enabled again that only
        comes back with the next restart.
        """
        if not self._energy_ready():
            return False
        entry = er.async_get(self._c.hass).async_get(entity_id)
        if entry is None or entry.platform != ENERGY:
            return False
        state = self._c.hass.states.get(entity_id)
        return state is not None and bool(state.attributes.get(ATTR_RESTORED))

    async def async_list(self) -> Listed:
        """The left-overs, with what they cost in the database.

        - switched off by a person for OFF_DAYS (disabled, or the
          automation turned off and not run since)
        - a sensor the Energy dashboard no longer makes, right away: Home
          Assistant itself dropped it
        - nothing switched on uses them; switched-off things that do are
          shown (they lose it when deleted)
        """
        ent_reg = er.async_get(self._c.hass)
        now = time.time()
        # dead entities Storage Manager disabled are listed there
        ours = self._c.store.data.disabled_dead
        found: dict[str, _Found] = {}
        for entry in list(ent_reg.entities.values()):
            kind = kind_of(entry)
            if kind is None or entry.entity_id in ours:
                continue
            since = self._off_since(entry, now)
            left_over = kind == ENERGY and entry.disabled_by is None
            if since is None or (not left_over and now - since < OFF_DAYS * 86400):
                continue
            found[entry.entity_id] = {
                "entity_id": entry.entity_id,
                "name": entry.name or entry.original_name or entry.entity_id,
                "kind": kind,
                "disabled": entry.disabled_by is not None,
                "left_over": left_over,
                "since": since,
                "path": editor_path(entry, kind),
            }
        # automations on again, or gone: forget when they were first seen off
        seen = self._c.store.data.seen_off
        # while Home Assistant starts or stops nothing counts as left over:
        # keep when energy sensors were first seen left over until then
        ready = self._energy_ready()
        gone = [e for e in seen if e not in found and not self._still_off(e, ready)]
        for entity_id in gone:
            del seen[entity_id]
            self._c.store.schedule_save()
        if not found:
            return {"items": [], "bytes": 0}
        usage = await self._c.async_usage(set(found))
        analysis = self._c.store.data.analysis or {}
        entities = analysis.get("entities") or {}
        stats = analysis.get("statistics") or {}
        items: list[LeftOver] = []
        for entity_id, item in found.items():
            used = usage.get(entity_id)
            # in use, or its use cannot be read now: not offered
            if used is not None and (used.used or used.unknown):
                continue
            items.append(
                {
                    **item,
                    "inactive": list(used.inactive) if used is not None else [],
                    "bytes": int((entities.get(entity_id) or {}).get("est_bytes") or 0)
                    + int((stats.get(entity_id) or {}).get("est_bytes") or 0),
                }
            )
        items.sort(key=lambda i: (-i["bytes"], i["kind"], i["name"].lower()))
        return {"items": items, "bytes": sum(i["bytes"] for i in items)}

    def _still_off(self, entity_id: str, ready: bool) -> bool:
        """Still off: an automation turned off, an energy sensor left over."""
        if entity_id.startswith("sensor."):
            if not ready:
                # cannot tell yet; an entry deleted meanwhile goes next time
                return er.async_get(self._c.hass).async_get(entity_id) is not None
            return self.left_over(entity_id)
        state = self._c.hass.states.get(entity_id)
        return state is not None and state.state == STATE_OFF

    async def async_summary(self) -> Amount | None:
        """Count and size for the overview (cached like the dead entities)."""
        analysis = self._c.store.data.analysis
        key = ((analysis or {}).get("generated_at"), int(time.time() // USAGE_MAX_AGE))
        if key != self._summary_key:
            try:
                listed = await self.async_list()
            except Exception:  # noqa: BLE001 - the overview must not fail on it
                _LOGGER.debug("Switched-off entities not available", exc_info=True)
                return None
            self._summary = {"count": len(listed["items"]), "bytes": listed["bytes"]}
            self._summary_key = key
        return self._summary
