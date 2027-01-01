"""Health Coach manager: collects data, writes the report, publishes it."""

from __future__ import annotations

import logging
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime
from typing import TYPE_CHECKING, Any

import voluptuous as vol
from homeassistant.const import STATE_UNAVAILABLE, STATE_UNKNOWN
from homeassistant.core import CALLBACK_TYPE, Event, HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.helpers.event import (
    EventStateChangedData,
    async_call_later,
    async_track_state_change_event,
    async_track_time_change,
)
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from .assessment import (
    KIND_DAY,
    KIND_SLEEP,
    KIND_WEEKLY,
    Assessment,
    Baselines,
    Metrics,
    build_assessment,
    build_plain_report,
    build_prompt,
    normalise_kind,
)
from .const import (
    BASELINE_DAYS,
    CONF_ACTIVE_ENERGY,
    CONF_AI_TASK,
    CONF_AWAKE,
    CONF_BODY_FAT,
    CONF_CORE,
    CONF_DAY_ENABLED,
    CONF_DAY_TIME,
    CONF_DEEP,
    CONF_DIASTOLIC,
    CONF_DISTANCE,
    CONF_EXERCISE,
    CONF_FLIGHTS,
    CONF_HEART_RATE,
    CONF_HEIGHT,
    CONF_HRV,
    CONF_LEAN,
    CONF_NOTIFICATION_STYLE,
    CONF_NOTIFICATION_URL,
    CONF_NOTIFY_ACTION,
    CONF_REM,
    CONF_RESPIRATORY,
    CONF_RHR,
    CONF_SCALE,
    CONF_SEND_NOTIFICATION,
    CONF_SENSORS,
    CONF_SLEEP,
    CONF_SLEEP_DELAY,
    CONF_SLEEP_ENABLED,
    CONF_SLEEP_FALLBACK_TIME,
    CONF_SLEEP_WINDOW_START,
    CONF_SPO2,
    CONF_STEPS,
    CONF_SYSTOLIC,
    CONF_VO2,
    CONF_WALKING_HR,
    CONF_WEEKLY_DAY,
    CONF_WEEKLY_ENABLED,
    CONF_WEEKLY_TIME,
    CONF_WEIGHT,
    DEFAULT_DAY_TIME,
    DEFAULT_HEIGHT_CM,
    DEFAULT_SLEEP_DELAY,
    DEFAULT_SLEEP_FALLBACK_TIME,
    DEFAULT_SLEEP_WINDOW_START,
    DEFAULT_WEEKLY_DAY,
    DEFAULT_WEEKLY_TIME,
    DOMAIN,
    EVENT_REVIEW,
    SENSOR_KEYS,
    SIGNAL_REVIEW_UPDATED,
    STORAGE_VERSION,
    STYLE_AUTO,
    STYLE_SUMMARY,
    WEEKDAYS,
)
from .statistics import (
    async_daily_total_typical,
    async_history_days,
    async_mean_baselines,
    async_previous_day_peak,
)
from .units import STATISTICS_UNITS, normalise

if TYPE_CHECKING:
    from homeassistant.config_entries import ConfigEntry

    from .overview import Overview

_LOGGER = logging.getLogger(__name__)

TITLES = {
    KIND_SLEEP: "Sleep report",
    KIND_DAY: "Day report",
    KIND_WEEKLY: "Weekly report",
}


@dataclass(frozen=True, slots=True)
class ReviewResult:
    """A generated report."""

    kind: str
    text: str
    assessment: tuple[str, ...]
    flags: tuple[str, ...]
    body_line: str
    generated_at: datetime
    ai_used: bool = True
    ai_error: str | None = None
    summary: str = ""

    def as_dict(self) -> dict[str, Any]:
        """Return a JSON friendly representation."""
        return {
            "kind": self.kind,
            "text": self.text,
            "assessment": list(self.assessment),
            "flags": list(self.flags),
            "body_line": self.body_line,
            "generated_at": self.generated_at.isoformat(),
            "ai_used": self.ai_used,
            "ai_error": self.ai_error,
            "summary": self.summary,
        }


def sensor_map_for_entry(entry: ConfigEntry) -> dict[str, str]:
    """Return the mapped sensors: the edited mapping, else the first setup."""
    edited = entry.options.get(CONF_SENSORS)
    if edited is not None:
        return {key: entity for key, entity in edited.items() if entity}
    return {key: entry.data[key] for key in SENSOR_KEYS if entry.data.get(key)}


def _parse_time(value: str) -> tuple[int, int]:
    """Parse 'HH:MM' or 'HH:MM:SS' into (hour, minute)."""
    parts = value.split(":")
    return int(parts[0]), int(parts[1])


class HealthCoachManager:
    """Owns the data collection, the report, scheduling and notifications."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        """Initialize the manager."""
        self.hass = hass
        self.entry = entry
        self.last_reviews: dict[str, ReviewResult] = {}
        self.overview: Overview  # set during entry setup
        self._store: Store[dict[str, Any]] = Store(
            hass, STORAGE_VERSION, f"{DOMAIN}.{entry.entry_id}"
        )
        self._done: dict[str, str] = {}
        self._pending: CALLBACK_TYPE | None = None

    # -- configuration -------------------------------------------------

    @property
    def config(self) -> dict[str, Any]:
        """Return the entry data merged with the options."""
        return {**self.entry.data, **self.entry.options}

    @property
    def sensor_map(self) -> dict[str, str]:
        """Return the mapped sensors: the edited mapping, else the first setup."""
        return sensor_map_for_entry(self.entry)

    @property
    def ai_entity(self) -> str | None:
        """Return the AI Task entity, or None when reports are rule based."""
        return self.config.get(CONF_AI_TASK) or None

    @property
    def signal(self) -> str:
        """Return the dispatcher signal for this entry."""
        return f"{SIGNAL_REVIEW_UPDATED}{self.entry.entry_id}"

    @property
    def days_tracked(self) -> int:
        """Return the number of days since the entry was created (at least 1)."""
        delta = dt_util.utcnow() - self.entry.created_at
        return max(1, delta.days + 1)

    @property
    def last_review(self) -> ReviewResult | None:
        """Return the most recent report of any kind."""
        if not self.last_reviews:
            return None
        return max(self.last_reviews.values(), key=lambda review: review.generated_at)

    def restore_review(self, review: ReviewResult) -> None:
        """Restore a review at startup unless a newer one already exists."""
        current = self.last_reviews.get(review.kind)
        if current is None or current.generated_at < review.generated_at:
            self.last_reviews[review.kind] = review

    # -- state ---------------------------------------------------------

    def _entity(self, key: str) -> str | None:
        return self.sensor_map.get(key)

    def _float(self, key: str) -> float | None:
        entity_id = self._entity(key)
        if not entity_id:
            return None
        state = self.hass.states.get(entity_id)
        if state is None or state.state in (STATE_UNAVAILABLE, STATE_UNKNOWN):
            return None
        try:
            value = float(state.state)
        except ValueError:
            return None
        return normalise(key, value, state.attributes.get("unit_of_measurement"))

    def _age_hours(self, key: str) -> float | None:
        entity_id = self._entity(key)
        state = self.hass.states.get(entity_id) if entity_id else None
        if state is None:
            return None
        return (dt_util.utcnow() - state.last_changed).total_seconds() / 3600

    def _recent_pressure(self, key: str) -> float | None:
        """Return a blood pressure value unless it has not changed for a week."""
        age = self._age_hours(key)
        if age is None or age > BASELINE_DAYS * 24:
            return None
        return self._float(key)

    def has_sleep_data(self) -> bool:
        """Return True when the sleep sensor currently has a value."""
        return self._float(CONF_SLEEP) is not None

    def has_activity_data(self) -> bool:
        """Return True when steps or exercise currently have a value."""
        return self._float(CONF_STEPS) is not None or self._float(CONF_EXERCISE) is not None

    async def async_collect(self, kind: str) -> tuple[Metrics, Baselines]:
        """Read the latest values and the rolling baselines for ``kind``."""
        mapped = self.sensor_map
        exercise_entity = mapped.get(CONF_EXERCISE)
        yesterday = None
        if exercise_entity and kind != KIND_DAY:
            yesterday = await async_previous_day_peak(
                self.hass, exercise_entity, STATISTICS_UNITS.get(CONF_EXERCISE)
            )
        metrics = Metrics(
            sleep_min=self._float(CONF_SLEEP),
            deep_min=self._float(CONF_DEEP),
            rem_min=self._float(CONF_REM),
            resting_hr=self._float(CONF_RHR),
            hrv=self._float(CONF_HRV),
            spo2=self._float(CONF_SPO2),
            weight_kg=self._float(CONF_WEIGHT),
            body_fat_pct=self._float(CONF_BODY_FAT),
            lean_mass_kg=self._float(CONF_LEAN),
            exercise_today_min=self._float(CONF_EXERCISE),
            exercise_yesterday_min=yesterday,
            weight_age_hours=self._age_hours(CONF_WEIGHT),
            steps=self._float(CONF_STEPS),
            distance_km=self._float(CONF_DISTANCE),
            flights=self._float(CONF_FLIGHTS),
            active_energy_kcal=self._float(CONF_ACTIVE_ENERGY),
            systolic=self._recent_pressure(CONF_SYSTOLIC),
            diastolic=self._recent_pressure(CONF_DIASTOLIC),
            awake_min=self._float(CONF_AWAKE),
            core_min=self._float(CONF_CORE),
            respiratory=self._float(CONF_RESPIRATORY),
            heart_rate=self._float(CONF_HEART_RATE),
            walking_hr=self._float(CONF_WALKING_HR),
            vo2_max=self._float(CONF_VO2),
            scale_kg=self._float(CONF_SCALE),
        )
        keys = {
            "sleep": CONF_SLEEP,
            "resting_hr": CONF_RHR,
            "hrv": CONF_HRV,
            "weight": CONF_WEIGHT,
            "body_fat": CONF_BODY_FAT,
            "systolic": CONF_SYSTOLIC,
            "diastolic": CONF_DIASTOLIC,
        }
        entities = {name: mapped[conf] for name, conf in keys.items() if conf in mapped}
        units = {name: STATISTICS_UNITS.get(conf) for name, conf in keys.items()}
        means = await async_mean_baselines(self.hass, entities, BASELINE_DAYS, units)
        typical: dict[str, float | None] = {}
        if kind == KIND_DAY:
            for name, conf in (
                ("steps", CONF_STEPS),
                ("exercise", CONF_EXERCISE),
                ("distance", CONF_DISTANCE),
            ):
                if conf in mapped:
                    typical[name] = await async_daily_total_typical(
                        self.hass, mapped[conf], BASELINE_DAYS, STATISTICS_UNITS.get(conf)
                    )
        baselines = Baselines(
            sleep_min=means.get("sleep"),
            resting_hr=means.get("resting_hr"),
            hrv=means.get("hrv"),
            weight_kg=means.get("weight"),
            body_fat_pct=means.get("body_fat"),
            steps_typical=typical.get("steps"),
            exercise_typical=typical.get("exercise"),
            distance_typical=typical.get("distance"),
            systolic=means.get("systolic"),
            diastolic=means.get("diastolic"),
        )
        return metrics, baselines

    async def async_history_length(self) -> int:
        """Return the days of data: the longer of the entry age and the recorder history."""
        mapped = self.sensor_map
        anchor = mapped.get(CONF_SLEEP) or mapped.get(CONF_STEPS)
        recorded = await async_history_days(self.hass, anchor) if anchor else 0
        return max(self.days_tracked, recorded)

    async def async_build(self, kind: str) -> tuple[Assessment, str]:
        """Return the assessment and the AI prompt for ``kind``."""
        kind = normalise_kind(kind)
        metrics, baselines = await self.async_collect(kind)
        height = self.config.get(CONF_HEIGHT, DEFAULT_HEIGHT_CM)
        days = await self.async_history_length()
        assessment = build_assessment(metrics, baselines, height, days, kind)
        return assessment, build_prompt(kind, assessment, days)

    # -- writing the report ---------------------------------------------

    async def _async_ask(self, prompt: str) -> str:
        """Run the prompt on the configured AI Task entity."""
        try:
            response = await self.hass.services.async_call(
                "ai_task",
                "generate_data",
                {
                    "task_name": "Health report",
                    "instructions": prompt,
                    "entity_id": self.ai_entity,
                },
                blocking=True,
                return_response=True,
            )
        except HomeAssistantError as err:
            raise HomeAssistantError(
                translation_domain=DOMAIN,
                translation_key="ai_task_failed",
                translation_placeholders={"error": str(err)},
            ) from err
        text = str((response or {}).get("data", "")).strip()
        if not text:
            raise HomeAssistantError(translation_domain=DOMAIN, translation_key="ai_task_empty")
        return text

    async def _async_write(
        self, assessment: Assessment, prompt: str
    ) -> tuple[str, bool, str | None]:
        """Return (text, ai_used, ai_error). Falls back to the rule-based report."""
        if self.ai_entity is None:
            return build_plain_report(assessment), False, None
        try:
            ai_text = await self._async_ask(prompt)
        except HomeAssistantError as err:
            _LOGGER.warning("The AI Task entity failed, using the rule-based report: %s", err)
            return build_plain_report(assessment), False, str(err)
        # The urgent warning is fixed text: never left to the model to word or omit.
        parts = (assessment.urgent_note, ai_text, assessment.body_line)
        text = "\n\n".join(part for part in parts if part)
        return text, True, None

    async def async_generate_review(
        self,
        kind: str = KIND_SLEEP,
        *,
        notify: bool | None = None,
        dry_run: bool = False,
    ) -> dict[str, Any]:
        """Generate a report and return it as a dict.

        With ``dry_run`` the assessment and prompt are returned and the AI Task
        entity is not called, nothing is stored and nothing is sent.
        """
        kind = normalise_kind(kind)
        assessment, prompt = await self.async_build(kind)
        if dry_run:
            return {
                "kind": kind,
                "assessment": list(assessment.lines),
                "flags": list(assessment.flags),
                "body_line": assessment.body_line,
                "prompt": prompt,
                "ai_configured": self.ai_entity is not None,
            }
        text, ai_used, ai_error = await self._async_write(assessment, prompt)
        result = ReviewResult(
            kind=kind,
            text=text,
            assessment=assessment.lines,
            flags=assessment.flags,
            body_line=assessment.body_line,
            generated_at=dt_util.utcnow(),
            ai_used=ai_used,
            ai_error=ai_error,
            summary=assessment.summary,
        )
        self.last_reviews[kind] = result
        async_dispatcher_send(self.hass, self.signal)
        self.hass.bus.async_fire(
            EVENT_REVIEW, {"entry_id": self.entry.entry_id, **result.as_dict()}
        )
        send = self.config.get(CONF_SEND_NOTIFICATION, True) if notify is None else notify
        if send:
            await self._async_notify(result)
        return result.as_dict()

    def _wants_summary(self, action: str) -> bool:
        style = self.config.get(CONF_NOTIFICATION_STYLE, STYLE_AUTO)
        if style == STYLE_AUTO:
            return action.startswith("notify.mobile_app_")
        return style == STYLE_SUMMARY

    async def _async_notify(self, result: ReviewResult) -> None:
        """Send the report through the configured notify action or notify entity."""
        action = self.config.get(CONF_NOTIFY_ACTION)
        if not action or "." not in action:
            return
        domain, name = action.split(".", 1)
        message = result.text
        if result.summary and self._wants_summary(action):
            message = result.summary
        data: dict[str, Any] = {"title": TITLES[result.kind], "message": message}
        if not self.hass.services.has_service(domain, name) and self.hass.states.get(action):
            # A notify entity: it takes only a title and a message.
            domain, name = "notify", "send_message"
            data["entity_id"] = action
        elif action.startswith("notify.mobile_app_"):
            # Without a link, tapping opens the report itself. iOS reads "url",
            # Android reads "clickAction".
            url = self.config.get(CONF_NOTIFICATION_URL) or self._report_link(result.kind)
            data["data"] = {"url": url, "clickAction": url, "tag": f"{DOMAIN}_{result.kind}"}
        elif url := self.config.get(CONF_NOTIFICATION_URL):
            data["data"] = {"url": url}
        try:
            await self.hass.services.async_call(domain, name, data, blocking=True)
        except (HomeAssistantError, vol.Invalid) as err:
            _LOGGER.warning("Could not send the report notification: %s", err)

    def _report_link(self, kind: str) -> str:
        """Return a link that opens the report sensor's details."""
        registry = er.async_get(self.hass)
        unique_id = f"{self.entry.entry_id}_review_{kind}"
        entity_id = registry.async_get_entity_id("sensor", DOMAIN, unique_id)
        return f"/?more-info-entity-id={entity_id}" if entity_id else "/"

    # -- once per day --------------------------------------------------

    async def async_load(self) -> None:
        """Load which reports were already written today."""
        data = await self._store.async_load() or {}
        self._done = dict(data.get("done", {}))

    def done_today(self, kind: str) -> bool:
        """Return True when the scheduled ``kind`` report already ran today."""
        return self._done.get(kind) == dt_util.now().date().isoformat()

    async def async_mark_done(self, kind: str) -> None:
        """Remember that the scheduled ``kind`` report ran today."""
        self._done[kind] = dt_util.now().date().isoformat()
        await self._store.async_save({"done": self._done})

    # -- scheduling ----------------------------------------------------

    def _has_data_for(self, kind: str) -> bool:
        if kind == KIND_SLEEP:
            return self.has_sleep_data()
        if kind == KIND_DAY:
            return self.has_activity_data()
        return self.has_sleep_data() or self.has_activity_data()

    async def _async_scheduled(self, kind: str) -> None:
        """Run a scheduled report: once a day, only when its data exists."""
        if self.done_today(kind):
            _LOGGER.debug("Skipping the %s report: already written today", kind)
            return
        if not self._has_data_for(kind):
            _LOGGER.debug("Skipping the %s report: no data yet", kind)
            return
        try:
            await self.async_generate_review(kind)
        except HomeAssistantError as err:
            _LOGGER.warning("Scheduled %s report failed: %s", kind, err)
            return
        await self.async_mark_done(kind)

    def _in_sleep_window(self) -> bool:
        cfg = self.config
        start = _parse_time(cfg.get(CONF_SLEEP_WINDOW_START, DEFAULT_SLEEP_WINDOW_START))
        end = _parse_time(cfg.get(CONF_SLEEP_FALLBACK_TIME, DEFAULT_SLEEP_FALLBACK_TIME))
        now = dt_util.now()
        return start <= (now.hour, now.minute) < end

    def _cancel_pending(self) -> None:
        if self._pending is not None:
            self._pending()
            self._pending = None

    @callback
    def _handle_sleep_change(self, event: Event[EventStateChangedData]) -> None:
        """A new night of sleep arrived: write the sleep report after a short delay."""
        new = event.data["new_state"]
        old = event.data["old_state"]
        if new is None or new.state in (STATE_UNAVAILABLE, STATE_UNKNOWN):
            return
        if old is not None and old.state == new.state:
            return  # attribute-only change
        if not self._in_sleep_window() or self.done_today(KIND_SLEEP):
            return
        delay = float(self.config.get(CONF_SLEEP_DELAY, DEFAULT_SLEEP_DELAY)) * 60
        self._cancel_pending()

        async def _run(_now: datetime) -> None:
            self._pending = None
            await self._async_scheduled(KIND_SLEEP)

        self._pending = async_call_later(self.hass, delay, _run)

    @callback
    def async_schedule(self) -> Callable[[], None]:
        """Register the triggers; return a function that cancels them all."""
        cancels: list[Callable[[], None]] = [self._cancel_pending]
        cfg = self.config
        mapped = self.sensor_map

        if cfg.get(CONF_SLEEP_ENABLED, True) and CONF_SLEEP in mapped:
            cancels.append(
                async_track_state_change_event(
                    self.hass, [mapped[CONF_SLEEP]], self._handle_sleep_change
                )
            )
            hour, minute = _parse_time(
                cfg.get(CONF_SLEEP_FALLBACK_TIME, DEFAULT_SLEEP_FALLBACK_TIME)
            )

            async def _fallback(_now: datetime) -> None:
                await self._async_scheduled(KIND_SLEEP)

            cancels.append(
                async_track_time_change(self.hass, _fallback, hour=hour, minute=minute, second=0)
            )

        if cfg.get(CONF_DAY_ENABLED, True):
            hour, minute = _parse_time(cfg.get(CONF_DAY_TIME, DEFAULT_DAY_TIME))

            async def _day(_now: datetime) -> None:
                await self._async_scheduled(KIND_DAY)

            cancels.append(
                async_track_time_change(self.hass, _day, hour=hour, minute=minute, second=0)
            )

        if cfg.get(CONF_WEEKLY_ENABLED, True):
            hour, minute = _parse_time(cfg.get(CONF_WEEKLY_TIME, DEFAULT_WEEKLY_TIME))
            weekday = WEEKDAYS.index(cfg.get(CONF_WEEKLY_DAY, DEFAULT_WEEKLY_DAY))

            async def _weekly(now: datetime) -> None:
                if dt_util.as_local(now).weekday() == weekday:
                    await self._async_scheduled(KIND_WEEKLY)

            cancels.append(
                async_track_time_change(self.hass, _weekly, hour=hour, minute=minute, second=0)
            )

        @callback
        def _cancel() -> None:
            for cancel in cancels:
                cancel()

        return _cancel
