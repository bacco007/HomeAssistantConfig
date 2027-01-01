"""Set up a lean template copy directly, and take it back.

An entity whose attributes fill the database can be replaced in the history
by a template copy that carries only its state (and a few attributes as
entities of their own). Until 1.5 the panel built that YAML for copying.
Here Storage Manager writes the copy, with ``unique_id``, into its own
package file and stops recording the original. Nothing is deleted: the
original's history stays until the recorder's purge, and *Remove* takes the
copy out again and records the original as before.
"""

from __future__ import annotations

import asyncio
import logging
from typing import TYPE_CHECKING, Any, TypedDict

from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import entity_registry as er
from homeassistant.util import dt as dt_util

from . import recorder_config, template_builder

if TYPE_CHECKING:
    from .coordinator import StorageCoordinator
    from .entity_list import Switch

_LOGGER = logging.getLogger(__name__)

TEMPLATE_DOMAIN = "template"


class Copy(TypedDict):
    """A copy set up, for the panel."""

    entity_ids: list[str]
    attributes: list[str]
    created: str | None
    excluded_by_us: bool


class SetUp(TypedDict):
    """After writing a copy."""

    entity_ids: list[str]
    # the template integration took it in; else a restart does
    reloaded: bool
    restart_required: bool
    # what reads the original's history and has to use the copy instead
    switch: list[Switch]


class Removed(TypedDict):
    """After taking a copy out."""

    entity_ids: list[str]
    reloaded: bool
    restart_required: bool
    packages_missing: bool


class LeanTemplates:
    """Lean template copies written to the package file."""

    def __init__(self, coordinator: StorageCoordinator) -> None:
        """Keep the coordinator: store, hass and the package file come from it."""
        self._c = coordinator
        # its own lock: the database lock is held for whole purges
        self._lock = asyncio.Lock()

    def summary(self) -> dict[str, Copy]:
        """The copies set up, by original entity (for the panel)."""
        return {
            entity_id: {
                "entity_ids": list(entry.get("entity_ids") or []),
                "attributes": list(entry.get("attributes") or []),
                "created": entry.get("created"),
                "excluded_by_us": bool(entry.get("excluded_by_us")),
            }
            for entity_id, entry in sorted(self._c.store.data.lean_templates.items())
        }

    def _taken_unique_ids(self, skip: str) -> set[str]:
        return {
            uid
            for entity_id, entry in self._c.store.data.lean_templates.items()
            if entity_id != skip
            for uid in template_builder.unique_ids(entry["blocks"])
        }

    async def _async_reload(self) -> bool:
        """Reload the template integration; False when it isn't loaded (restart then)."""
        hass = self._c.hass
        if not hass.services.has_service(TEMPLATE_DOMAIN, "reload"):
            return False
        try:
            await hass.services.async_call(TEMPLATE_DOMAIN, "reload", blocking=True)
        except HomeAssistantError as err:
            _LOGGER.warning("Reloading the template integration failed: %s", err)
            return False
        return True

    def adopt(self, package: dict[str, Any]) -> int:
        """Take the copies back from the package file when the store was lost.

        Without this the next write of the package would drop the copies
        while their originals stay excluded: neither would be recorded.
        """
        data = self._c.store.data
        found = template_builder.parse(package.get(recorder_config.TEMPLATE_KEY) or [])
        for entity_id, entry in found.items():
            data.lean_templates.setdefault(
                entity_id,
                {
                    **entry,
                    "created": None,
                    "excluded_by_us": entity_id in data.excluded,
                },
            )
        return len(found)

    def _missing(self, blocks: list[dict[str, Any]]) -> list[str]:
        """Unique ids of the copy that the template integration did not create."""
        registry = er.async_get(self._c.hass)
        return [
            uid
            for block in blocks
            for kind, entities in block.items()
            for entity in entities
            if (uid := str(entity["unique_id"]))
            and registry.async_get_entity_id(kind, TEMPLATE_DOMAIN, uid) is None
        ]

    async def async_setup(
        self, entity_id: str, attributes: list[str], language: str | None = None
    ) -> SetUp:
        """Write the copy into the package file and stop recording the original."""
        c = self._c
        if not c.packages.available:
            raise HomeAssistantError("packages_missing")
        if (c.yaml_filters or {}).get("uses_include"):
            # with an include list the exclusion has no effect and the copy
            # would not be recorded unless added to the list by hand
            raise HomeAssistantError("include_in_use")
        built = await c.async_attribute_template(entity_id, attributes, language)
        data = c.store.data
        async with self._lock:
            if entity_id in data.lean_templates or set(
                template_builder.unique_ids(built["blocks"])
            ) & self._taken_unique_ids(entity_id):
                raise HomeAssistantError("template_exists")
            excluded_by_us = entity_id not in data.excluded
            data.lean_templates[entity_id] = {
                "attributes": list(attributes),
                "blocks": built["blocks"],
                "entity_ids": built["entity_ids"],
                "created": dt_util.utcnow().isoformat(),
                "excluded_by_us": excluded_by_us,
            }
            if excluded_by_us:
                data.excluded = sorted({*data.excluded, entity_id})
            c.store.schedule_save()
            await c.async_sync_package()  # packages are available: checked above
            reloaded = await self._async_reload()
            if reloaded and self._missing(built["blocks"]):
                # Home Assistant refused the copy: take everything back
                del data.lean_templates[entity_id]
                if excluded_by_us:
                    data.excluded = [e for e in data.excluded if e != entity_id]
                c.store.schedule_save()
                await c.async_sync_package()
                await self._async_reload()
                raise HomeAssistantError("template_invalid")
        c.store.log(
            "lean_template",
            0,
            {"entity_id": entity_id, "entity_ids": built["entity_ids"], "set_up": True},
        )
        c.invalidate_usage()
        await c.async_refresh()
        return {
            "entity_ids": built["entity_ids"],
            "reloaded": reloaded,
            "restart_required": excluded_by_us,
            "switch": built["switch"],
        }

    async def async_remove(self, entity_id: str) -> Removed:
        """Take the copy out and record the original again (if we stopped it)."""
        c = self._c
        data = c.store.data
        async with self._lock:
            entry = data.lean_templates.get(entity_id)
            if entry is None:
                raise HomeAssistantError("template_unknown")
            del data.lean_templates[entity_id]
            if entry.get("excluded_by_us"):
                data.excluded = [e for e in data.excluded if e != entity_id]
            c.store.schedule_save()
            written = await c.async_sync_package()
            reloaded = await self._async_reload() if written else False
        c.store.log(
            "lean_template",
            0,
            {"entity_id": entity_id, "entity_ids": entry.get("entity_ids") or [], "set_up": False},
        )
        c.invalidate_usage()
        await c.async_refresh()
        return {
            "entity_ids": list(entry.get("entity_ids") or []),
            "reloaded": reloaded,
            "restart_required": bool(entry.get("excluded_by_us")),
            "packages_missing": not written,
        }
