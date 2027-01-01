"""Two calendars per place: public holidays and school holidays. A calendar is "on" while a holiday is going on."""

from __future__ import annotations

from datetime import datetime, timedelta

from homeassistant.components.calendar import CalendarEntity, CalendarEvent
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from homeassistant.util import dt as dt_util

from .const import CONF_REGION, CONF_SCHOOL_REGION, DOMAIN
from .coordinator import DayOffPilotConfigEntry, DayOffPilotCoordinator
from .dates import Span, between, current_or_next, public_holidays, school_holidays


async def async_setup_entry(hass: HomeAssistant, entry: DayOffPilotConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    """Add the calendars of one place."""
    kinds = ["public_holidays"]
    if entry.data.get(CONF_SCHOOL_REGION):
        kinds.append("school_holidays")
    async_add_entities(DayOffPilotCalendar(entry.runtime_data, entry, kind) for kind in kinds)


def _event(span: Span) -> CalendarEvent:
    return CalendarEvent(start=span.start, end=span.end, summary=span.name)


class DayOffPilotCalendar(CoordinatorEntity[DayOffPilotCoordinator], CalendarEntity):
    """Public or school holidays of one place."""

    _attr_has_entity_name = True
    _attr_attribution = "Data: Day Off Pilot (dayoffpilot.com), CC BY-SA 4.0"

    def __init__(self, coordinator: DayOffPilotCoordinator, entry: DayOffPilotConfigEntry, kind: str) -> None:
        """Remember which holidays this calendar shows."""
        super().__init__(coordinator)
        self._kind = kind
        self._entry = entry
        self._attr_translation_key = kind
        self._attr_unique_id = f"{entry.entry_id}_{kind}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name=entry.title,
            manufacturer="Day Off Pilot",
            entry_type=DeviceEntryType.SERVICE,
            configuration_url="https://dayoffpilot.com",
        )

    def _spans(self) -> list[Span]:
        country, data = self.coordinator.data, self._entry.data
        language = self.hass.config.language.split("-")[0]
        if self._kind == "public_holidays":
            return public_holidays(country, data.get(CONF_REGION), language)
        return school_holidays(country, data[CONF_SCHOOL_REGION], language)

    @property
    def event(self) -> CalendarEvent | None:
        """The holiday going on, else the next one."""
        span = current_or_next(self._spans(), dt_util.now().date())
        return _event(span) if span else None

    async def async_get_events(self, hass: HomeAssistant, start_date: datetime, end_date: datetime) -> list[CalendarEvent]:
        """Holidays in a stretch of time."""
        # A stretch that ends during a day includes that day.
        last = dt_util.as_local(end_date)
        end = last.date() if last.time() == datetime.min.time() else last.date() + timedelta(days=1)
        return [_event(span) for span in between(self._spans(), dt_util.as_local(start_date).date(), end)]
