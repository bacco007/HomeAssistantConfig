"""Dead entities: find them, disable them and enable them again."""

from __future__ import annotations

import logging
import time
from typing import TYPE_CHECKING, Any

from homeassistant.config_entries import ConfigEntryState
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import entity_registry as er
from homeassistant.util import dt as dt_util

from . import database
from .const import DOMAIN, USAGE_MAX_AGE
from .targets import LOG_IDS_MAX

if TYPE_CHECKING:
    from .coordinator import StorageCoordinator

_LOGGER = logging.getLogger(__name__)

DEAD_DAYS = 7  # unavailable for this long without a real value counts as dead
# integrations that discover their entities (MQTT, Zigbee) may need a while
# after a start before every entity is back: placeholders count only after this
GONE_GRACE = 3600


class DeadEntities:
    """Entities without a real value for days: the list, disabling and enabling."""

    def __init__(self, coordinator: StorageCoordinator) -> None:
        """Keep the coordinator: data, store and hass come from it."""
        self._c = coordinator
        # the overview's count of dead entities, cached per analysis and usage period
        self._dead: dict[str, int] | None = None
        self._dead_key: tuple[Any, ...] | None = None

    async def async_list(self) -> dict[str, Any]:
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
        candidates: dict[str, dict[str, Any]] = {}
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
                "changed": state.last_changed.timestamp(),
            }
        if not candidates:
            return {"items": [], "bytes": 0, "disabled": self.disabled()}
        try:
            values = await database.async_last_values(hass, list(candidates))
        except Exception:  # noqa: BLE001 - without the database only the state counts
            _LOGGER.debug("Last values not available", exc_info=True)
            values = {}
        found: dict[str, dict[str, Any]] = {}
        for entity_id, item in candidates.items():
            recorded = values.get(entity_id)
            if recorded is None:
                # not recorded: only the state itself tells
                since = item["changed"]
            elif recorded["last"] is not None:
                since = recorded["last"]
            else:
                # no real value as far back as the database goes
                since = min(item["changed"], recorded["oldest"] or item["changed"])
                item["no_value_recorded"] = True
            # also for "gone" (the integration has no such entity now): one
            # that is only late (a broker offline, a device asleep) had a
            # real value lately and is not offered
            if since > cutoff:
                continue
            item["since"] = since
            found[entity_id] = item
        analysis = self._c.store.data.analysis or {}
        entities = analysis.get("entities") or {}
        stats = analysis.get("statistics") or {}
        usage = await self._c.async_usage(set(found)) if found else {}
        for entity_id, item in found.items():
            info = entities.get(entity_id) or {}
            item["bytes"] = int(info.get("est_bytes") or 0) + int(
                (stats.get(entity_id) or {}).get("est_bytes") or 0
            )
            used = usage.get(entity_id)
            # use that cannot be read now (a dashboard unreadable, the plausibility
            # lock) counts as use: not offered until it can be told again
            in_use = used is not None and (used.used or used.unknown)
            item["used"] = used.as_dict() if used is not None and in_use else None
            item["dynamic"] = bool(used and used.dynamic)
            # switched-off automations, scripts or helpers that name it: no
            # use today, but they miss it when switched on again (shown)
            item["inactive"] = list(used.inactive) if used is not None and not in_use else []
            item["selectable"] = item["kind"] != "yaml" and item["used"] is None
            item.pop("changed", None)
        items = sorted(found.values(), key=lambda i: (not i["selectable"], -i["bytes"]))
        return {
            "items": items,
            "bytes": sum(i["bytes"] for i in items if i["selectable"]),
            "disabled": self.disabled(),
        }

    def disabled(self) -> list[dict[str, Any]]:
        """Entities Storage Manager disabled that are still disabled by it."""
        ent_reg = er.async_get(self._c.hass)
        out = []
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

    async def async_selection(self, entity_ids: list[str] | None) -> list[dict[str, Any]]:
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

    async def async_disable(self, entity_ids: list[str]) -> dict[str, Any]:
        """Disable dead entities (only those the check still lists as selectable)."""
        if not entity_ids:
            raise HomeAssistantError("No entities given")
        items = await self.async_selection(entity_ids)
        done = self.disable([i["entity_id"] for i in items])
        self._c.store.log("disable_dead", 0, {"entities": done[:LOG_IDS_MAX]})
        await self._c.async_refresh()
        return {"disabled": done, "skipped": sorted(set(entity_ids) - set(done))}

    async def async_enable(self, entity_ids: list[str]) -> dict[str, Any]:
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

    async def async_summary(self) -> dict[str, int] | None:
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
