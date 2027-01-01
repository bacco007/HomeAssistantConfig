"""Buttons for Storage Manager."""

from __future__ import annotations

from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from typing import Any

from homeassistant.components.button import ButtonEntity, ButtonEntityDescription
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import Unauthorized
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import StorageConfigEntry, errors
from .coordinator import StorageCoordinator
from .entity import StorageEntity

# one press at a time: each may delete or rewrite
PARALLEL_UPDATES = 1


@dataclass(frozen=True, kw_only=True)
class StorageButtonDescription(ButtonEntityDescription):
    """Button description with an action."""

    press_fn: Callable[[StorageCoordinator], Awaitable[Any]]


BUTTONS: tuple[StorageButtonDescription, ...] = (
    StorageButtonDescription(
        key="safe_cleanup",
        press_fn=lambda c: c.async_clean(c.safe_targets()),
    ),
    StorageButtonDescription(
        key="analyze_database",
        entity_category=EntityCategory.DIAGNOSTIC,
        press_fn=lambda c: c.async_run_analysis(),
    ),
    StorageButtonDescription(
        key="repack_database",
        entity_category=EntityCategory.CONFIG,
        press_fn=lambda c: c.async_clean(["repack"]),
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: StorageConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up buttons."""
    coordinator = entry.runtime_data
    async_add_entities(StorageButton(coordinator, d) for d in BUTTONS)


class StorageButton(StorageEntity, ButtonEntity):
    """A Storage Manager button."""

    entity_description: StorageButtonDescription

    def __init__(
        self, coordinator: StorageCoordinator, description: StorageButtonDescription
    ) -> None:
        """Initialize."""
        super().__init__(coordinator, description.key)
        self.entity_description = description

    async def async_press(self) -> None:
        """Run the action (only for administrators and automations)."""
        user_id = self._context.user_id if self._context else None
        if user_id is not None:
            user = await self.hass.auth.async_get_user(user_id)
            if user is None or not user.is_admin:
                raise Unauthorized(context=self._context)
        with errors.for_people():
            result = await self.entity_description.press_fn(self.coordinator)
        if isinstance(result, dict) and (blocked := result.get("blocked")):
            # nothing was deleted: the press must not look done
            raise await errors.async_blocked(self.hass, blocked, what="cleanup_blocked")
