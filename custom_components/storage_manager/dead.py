"""Dead entities: find them, disable them and enable them again."""

from __future__ import annotations

import logging
import time
from typing import TYPE_CHECKING, Any, NotRequired, TypedDict

from homeassistant.config_entries import ConfigEntryState
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import entity_registry as er
from homeassistant.util import dt as dt_util

from . import database
from .analysis_types import Amount
from .const import DOMAIN, USAGE_MAX_AGE
from .targets import LOG_IDS_MAX
from .usage import SwitchedOffUser, Uses

if TYPE_CHECKING:
    from .coordinator import StorageCoordinator

_LOGGER = logging.getLogger(__name__)

DEAD_DAYS = 7  # unavailable for this long without a real value counts as dead
# integrations that discover their entities (MQTT, Zigbee) may need a while
# after a start before every entity is back: placeholders count only after this
GONE_GRACE = 3600


class _Candidate(TypedDict):
    """An entity that is unavailable now."""

    entity_id: str
    name: str
    # gone, unavailable or yaml (see DeadEntities.async_list)
    kind: str
    platform: str | None


class Dead(_Candidate):
    """An entity without a real value for days."""

    since: float
    # only there when the database holds none at all
    no_value_recorded: NotRequired[bool]
    bytes: int
    # what still uses it, or may; None: nothing
    used: Uses | None
    # a template that reads every entity of its domain
    dynamic: bool
    # switched-off things that name it
    inactive: list[SwitchedOffUser]
    # kept longer or forever on purpose
    kept: bool
    selectable: bool


class Disabled(TypedDict):
    """An entity Storage Manager disabled."""

    entity_id: str
    name: str
    at: str


class Listed(TypedDict):
    """The dead entities, those that can be chosen first."""

    items: list[Dead]
    # of those that can be chosen
    bytes: int
    disabled: list[Disabled]


class DisableResult(TypedDict):
    """Which entities were disabled, and which are no longer offered."""

    disabled: list[str]
    skipped: list[str]


class EnableResult(TypedDict):
    """Which entities were enabled again."""

    enabled: list[str]


class DeadEntities:
    """Entities without a real value for days: the list, disabling and enabling."""

    def __init__(self, coordinator: StorageCoordinator) -> None:
        """Keep the coordinator: data, store and hass come from it."""
        self._c = coordinator
        # the overview's count of dead entities, cached per analysis and usage period
        self._dead: Amount | None = None
        self._dead_key: tuple[Any, ...] | None = None

    async def async_list(self) -> Listed:
        """Entities that have shown no real value for DEAD_DAYS.

        - gone: the integration loaded but no longer provides the entity;
          Home Assistant keeps a restored placeholder
        - unavailable: still provided, but unavailable without a real value
          (in the database) for DEAD_DAYS
        - yaml: the same for entities without a unique_id, which can only be
          removed from the configuration
        Entities of integrations that are not loaded are left out: they come
        back once the integration starts again. Entities that something
        still uses are listed with what uses them and cannot be selected.
        """
        hass = self._c.hass
        ent_reg = er.async_get(hass)
        now = time.time()
        cutoff = now - DEAD_DAYS * 86400
        candidates: dict[str, _Candidate] = {}
        changed: dict[str, float] = {}
        for state in hass.states.async_all():
            if state.state != "unavailable":
                continue
            entity_id = state.entity_id
            entry = ent_reg.async_get(entity_id)
            if entry is not None:
                if entry.platform == DOMAIN or entry.disabled_by is not None:
                    continue
                if entry.config_entry_id is not None:
                    config_entry = hass.config_entries.async_get_entry(entry.config_entry_id)
                    if config_entry is None or config_entry.state is not ConfigEntryState.LOADED:
                        continue
            gone = bool(state.attributes.get("restored"))
            if gone and now - self._c.setup_at < GONE_GRACE:
                continue
            if gone and self._c.energy_left_over(entity_id):
                # listed under Switched off and unused, with where Home
                # Assistant deletes it; not twice
                continue
            candidates[entity_id] = {
                "entity_id": entity_id,
                "name": state.name or entity_id,
                "kind": "gone" if gone else ("unavailable" if entry is not None else "yaml"),
                "platform": entry.platform if entry is not None else None,
            }
            changed[entity_id] = state.last_changed.timestamp()
        if not candidates:
            return {"items": [], "bytes": 0, "disabled": self.disabled()}
        try:
            values = await database.async_last_values(hass, list(candidates))
        except Exception:  # noqa: BLE001 - without the database only the state counts
            _LOGGER.debug("Last values not available", exc_info=True)
            values = {}
        found: dict[str, float] = {}
        without: set[str] = set()
        for entity_id in candidates:
            recorded = values.get(entity_id)
            if recorded is None:
                # not recorded: only the state itself tells
                since = changed[entity_id]
            elif recorded["last"] is not None:
                since = recorded["last"]
            else:
                # no real value as far back as the database goes
                since = min(changed[entity_id], recorded["oldest"] or changed[entity_id])
                without.add(entity_id)
            # also for "gone" (the integration has no such entity now): one
            # that is only late (a broker offline, a device asleep) had a
            # real value lately and is not offered
            if since > cutoff:
                continue
            found[entity_id] = since
        data = self._c.store.data
        analysis = data.analysis or {}
        entities = analysis.get("entities") or {}
        stats = analysis.get("statistics") or {}
        usage = await self._c.async_usage(set(found)) if found else {}
        items: list[Dead] = []
        for entity_id, since in found.items():
            candidate = candidates[entity_id]
            used = usage.get(entity_id)
            # use that cannot be read now (a dashboard unreadable, the plausibility
            # lock) counts as use: not offered until it can be told again
            in_use = used is not None and (used.used or used.unknown)
            # kept longer or forever on purpose: not offered, and said why
            kept = entity_id in data.stats_forever or self._c.keep_longer.is_longer(
                data.retention.get(entity_id)
            )
            item: Dead = {
                "entity_id": entity_id,
                "name": candidate["name"],
                "kind": candidate["kind"],
                "platform": candidate["platform"],
                "since": since,
                "bytes": int((entities.get(entity_id) or {}).get("est_bytes") or 0)
                + int((stats.get(entity_id) or {}).get("est_bytes") or 0),
                "used": used.as_dict() if used is not None and in_use else None,
                "dynamic": bool(used and used.dynamic),
                # switched-off automations, scripts or helpers that name it: no
                # use today, but they miss it when switched on again (shown)
                "inactive": list(used.inactive) if used is not None and not in_use else [],
                "kept": kept,
                "selectable": candidate["kind"] != "yaml" and not in_use and not kept,
            }
            if entity_id in without:
                item["no_value_recorded"] = True
            items.append(item)
        items.sort(key=lambda i: (not i["selectable"], -i["bytes"]))
        return {
            "items": items,
            "bytes": sum(i["bytes"] for i in items if i["selectable"]),
            "disabled": self.disabled(),
        }

    def disabled(self) -> list[Disabled]:
        """Entities Storage Manager disabled that are still disabled by it."""
        ent_reg = er.async_get(self._c.hass)
        out: list[Disabled] = []
        for entity_id, when in sorted(self._c.store.data.disabled_dead.items()):
            entry = ent_reg.async_get(entity_id)
            if entry is None or entry.disabled_by is not er.RegistryEntryDisabler.USER:
                continue
            out.append(
                {
                    "entity_id": entity_id,
                    "name": entry.name or entry.original_name or entity_id,
                    "at": when,
                }
            )
        return out

    async def async_selection(self, entity_ids: list[str] | None) -> list[Dead]:
        """The given entities, as far as the check still lists them as selectable.

        Nothing without an explicit selection: dead entities are never
        disabled or deleted in bulk by a target alone.
        """
        if not entity_ids:
            return []
        wanted = set(entity_ids)
        return [
            i
            for i in (await self.async_list())["items"]
            if i["selectable"] and i["entity_id"] in wanted
        ]

    def disable(self, entity_ids: list[str]) -> list[str]:
        """Disable entities in the registry and remember that we did."""
        ent_reg = er.async_get(self._c.hass)
        done = []
        now = dt_util.utcnow().isoformat()
        # the neighbours that work now are watched for a while (watch.py)
        self._c.watch_start(entity_ids)
        for entity_id in entity_ids:
            entry = ent_reg.async_get(entity_id)
            if entry is None or entry.disabled_by is not None:
                continue
            ent_reg.async_update_entity(entity_id, disabled_by=er.RegistryEntryDisabler.USER)
            self._c.store.data.disabled_dead[entity_id] = now
            done.append(entity_id)
        self._c.store.schedule_save()
        self._dead_key = None
        return done

    async def async_disable(self, entity_ids: list[str]) -> DisableResult:
        """Disable dead entities (only those the check still lists as selectable)."""
        if not entity_ids:
            raise HomeAssistantError("No entities given")
        items = await self.async_selection(entity_ids)
        done = self.disable([i["entity_id"] for i in items])
        self._c.store.log("disable_dead", 0, {"entities": done[:LOG_IDS_MAX]})
        await self._c.async_refresh()
        return {"disabled": done, "skipped": sorted(set(entity_ids) - set(done))}

    async def async_enable(self, entity_ids: list[str]) -> EnableResult:
        """Enable entities again that Storage Manager disabled."""
        ent_reg = er.async_get(self._c.hass)
        data = self._c.store.data
        done = []
        for entity_id in entity_ids:
            if entity_id not in data.disabled_dead:
                continue
            entry = ent_reg.async_get(entity_id)
            data.disabled_dead.pop(entity_id, None)
            if entry is None or entry.disabled_by is not er.RegistryEntryDisabler.USER:
                continue
            ent_reg.async_update_entity(entity_id, disabled_by=None)
            done.append(entity_id)
        self._c.watch_forget(entity_ids)
        self._c.store.schedule_save()
        self._dead_key = None
        self._c.store.log("enable_dead", 0, {"entities": done[:LOG_IDS_MAX]})
        await self._c.async_refresh()
        return {"enabled": done}

    async def async_summary(self) -> Amount | None:
        """Count and size of dead entities for the overview (cached)."""
        analysis = self._c.store.data.analysis
        key = (
            (analysis or {}).get("generated_at"),
            len(self._c.store.data.disabled_dead),
            int(time.time() // USAGE_MAX_AGE),
        )
        if key != self._dead_key:
            try:
                dead = await self.async_list()
            except Exception:  # noqa: BLE001 - the overview must not fail on it
                _LOGGER.debug("Dead entities not available", exc_info=True)
                return None
            items = [i for i in dead["items"] if i["selectable"]]
            self._dead = {"count": len(items), "bytes": dead["bytes"]}
            self._dead_key = key
        return self._dead
