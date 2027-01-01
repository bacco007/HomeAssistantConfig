"""Sensor platform for Health Coach."""

from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING, Any

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.restore_state import RestoreEntity
from homeassistant.util import dt as dt_util

from .assessment import KIND_DAY, KIND_SLEEP, KIND_WEEKLY, normalise_kind
from .const import DOMAIN
from .manager import HealthCoachManager, ReviewResult
from .ratings import CHECK, GOOD, WATCH, overall
from .trends import build_trends

if TYPE_CHECKING:
    from . import HealthCoachConfigEntry

PARALLEL_UPDATES = 0

# None is the "latest report of any kind" sensor, kept from version 0.1.
KINDS: tuple[str | None, ...] = (None, KIND_SLEEP, KIND_DAY, KIND_WEEKLY)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: HealthCoachConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the report sensors."""
    async_add_entities(HealthCoachReviewSensor(entry.runtime_data, kind) for kind in KINDS)
    async_add_entities([HealthCoachOverviewSensor(entry.runtime_data)])


class HealthCoachReviewSensor(SensorEntity, RestoreEntity):
    """Holds a report: state is when it was written, the text is an attribute."""

    _attr_has_entity_name = True
    _attr_device_class = SensorDeviceClass.TIMESTAMP
    _attr_should_poll = False

    def __init__(self, manager: HealthCoachManager, kind: str | None) -> None:
        """Initialize the sensor for ``kind`` (None means the latest of any kind)."""
        self._manager = manager
        self._kind = kind
        entry_id = manager.entry.entry_id
        # The "latest" sensor keeps its version 0.1 unique id and translation key.
        self._attr_unique_id = f"{entry_id}_review" if kind is None else f"{entry_id}_review_{kind}"
        self._attr_translation_key = "review" if kind is None else f"review_{kind}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry_id)},
            name="Health Coach",
            entry_type=DeviceEntryType.SERVICE,
        )

    @property
    def _review(self) -> ReviewResult | None:
        if self._kind is None:
            return self._manager.last_review
        return self._manager.last_reviews.get(self._kind)

    @property
    def native_value(self) -> datetime | None:
        """Return when the report was written."""
        review = self._review
        return review.generated_at if review else None

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        """Return the report text and the computed assessment."""
        review = self._review
        if review is None:
            return None
        return {
            "kind": review.kind,
            "text": review.text,
            "body_line": review.body_line,
            "assessment": list(review.assessment),
            "flags": list(review.flags),
            "ai_used": review.ai_used,
            "ai_error": review.ai_error,
            "summary": review.summary,
        }

    async def async_added_to_hass(self) -> None:
        """Restore the last report and listen for new ones."""
        await super().async_added_to_hass()
        if (last := await self.async_get_last_state()) is not None:
            self._restore(last.state, last.attributes)
        self.async_on_remove(
            async_dispatcher_connect(self.hass, self._manager.signal, self._handle_update)
        )

    def _restore(self, state: str, attributes: Any) -> None:
        generated = dt_util.parse_datetime(state)
        text = attributes.get("text")
        if generated is None or not text:
            return
        try:
            kind = normalise_kind(attributes.get("kind", KIND_SLEEP))
        except ValueError:
            return
        if self._kind is not None and kind != self._kind:
            return
        self._manager.restore_review(
            ReviewResult(
                kind=kind,
                text=text,
                assessment=tuple(attributes.get("assessment", ())),
                flags=tuple(attributes.get("flags", ())),
                body_line=attributes.get("body_line", ""),
                generated_at=generated,
                ai_used=attributes.get("ai_used", True),
                ai_error=attributes.get("ai_error"),
                summary=attributes.get("summary", ""),
            )
        )

    @callback
    def _handle_update(self) -> None:
        self.async_write_ha_state()


class HealthCoachOverviewSensor(SensorEntity):
    """The worst rating right now; every measurement's colour is an attribute."""

    _attr_has_entity_name = True
    _attr_translation_key = "overview"
    _attr_device_class = SensorDeviceClass.ENUM
    _attr_options = [GOOD, WATCH, CHECK]
    _attr_should_poll = False
    _unrecorded_attributes = frozenset({"items", "reports", "trends"})

    def __init__(self, manager: HealthCoachManager) -> None:
        """Initialize."""
        self._manager = manager
        entry_id = manager.entry.entry_id
        self._attr_unique_id = f"{entry_id}_overview"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry_id)},
            name="Health Coach",
            entry_type=DeviceEntryType.SERVICE,
        )

    @property
    def native_value(self) -> str | None:
        """Return good, watch or check."""
        return overall(self._manager.overview.items)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return the rated measurements and where the reports are."""
        registry = er.async_get(self.hass)
        entry_id = self._manager.entry.entry_id
        reports = {
            kind: entity_id
            for kind in (KIND_SLEEP, KIND_DAY, KIND_WEEKLY)
            if (
                entity_id := registry.async_get_entity_id(
                    "sensor", DOMAIN, f"{entry_id}_review_{kind}"
                )
            )
        }
        return {
            "health_coach_overview": True,
            "entry_id": entry_id,
            "items": self._manager.overview.items,
            "reports": reports,
            "trends": build_trends(self._manager.sensor_map),
        }

    async def async_added_to_hass(self) -> None:
        """Update when the ratings or a report change."""
        self.async_on_remove(
            async_dispatcher_connect(self.hass, self._manager.signal, self.async_write_ha_state)
        )
