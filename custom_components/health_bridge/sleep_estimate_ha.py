"""Home Assistant glue for the experimental sleep estimate (Beta).

A "Sleep estimate" config entry links one Health Assistant Link user (required)
with an optional Phone Assistant Link user and an optional bed sensor. The pure
estimator (sleep_estimator.py) is fed from the webhook paths in __init__.py and
re-evaluated only when new data arrives — there is no timer.
"""
from __future__ import annotations

import logging
import time
from collections.abc import Callable
from datetime import datetime, timedelta, timezone
from typing import Any
from zoneinfo import ZoneInfo

from homeassistant.components.binary_sensor import BinarySensorEntity
from homeassistant.components.button import ButtonEntity
from homeassistant.components.sensor import SensorEntity, SensorStateClass
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import PERCENTAGE, EntityCategory
from homeassistant.core import Event, HomeAssistant, State, callback
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.event import async_track_state_change_event
from homeassistant.helpers.storage import Store

from .const import DOMAIN
from .sleep_estimator import MOVEMENT_METRICS, SleepEstimator

_LOGGER = logging.getLogger(__name__)

APP_TYPE_SLEEP_ESTIMATE = "sleep_estimate"
CONF_HEALTH_USER = "health_user"
CONF_PHONE_USER = "phone_user"
CONF_BED_SENSOR = "bed_sensor"
CONF_BED_ON_MEANS_IN_BED = "bed_on_means_in_bed"
NO_PHONE_USER = "__none__"
MANAGERS_KEY = "sleep_estimate_managers"
STORE_VERSION = 1
SAVE_DELAY_S = 30
SEED_DAYS = 8

SLEEP_INPUT_METRICS = frozenset({"heart_rate", "resting_heart_rate", "sleep_details", *MOVEMENT_METRICS})
_ON_STATES = {"on", "true", "occupied", "detected", "home"}


# --------------------------------------------------------------- discovery
def known_health_users(hass: HomeAssistant) -> list[str]:
    """Health Assistant Link users (device identifiers health_bridge_<user>)."""
    users: set[str] = set()
    for device in dr.async_get(hass).devices.values():
        # Other integrations may register identifiers with more than two parts.
        for ident in device.identifiers:
            if (
                len(ident) >= 2
                and ident[0] == DOMAIN
                and isinstance(ident[1], str)
                and ident[1].startswith("health_bridge_")
            ):
                users.add(ident[1].removeprefix("health_bridge_"))
    return sorted(users)


def known_phone_users(hass: HomeAssistant) -> list[str]:
    """Phone Assistant Link users seen by this integration."""
    from .phone_assistant import PAL_POLICY_KEY, PAL_SCREEN_TIME_KEY

    data = hass.data.get(DOMAIN, {})
    users = {p.user_id for p in data.get(PAL_POLICY_KEY, {}).values()}
    users |= {s.user_id for s in data.get(PAL_SCREEN_TIME_KEY, {}).values()}
    return sorted(users)


def _managers(hass: HomeAssistant) -> list["SleepEstimateManager"]:
    return list(hass.data.get(DOMAIN, {}).get(MANAGERS_KEY, {}).values())


# ------------------------------------------------------------- feed hooks
@callback
def async_feed_live(hass: HomeAssistant, user_id: str, values: dict[str, float]) -> None:
    """Called after a live Health Assistant Link sync was applied."""
    now = time.time()
    for manager in _managers(hass):
        if manager.health_user == user_id:
            try:
                manager.feed_live(values, now)
            except Exception:  # never fail a sync because of the estimate
                _LOGGER.exception("Health Bridge: sleep estimate live update failed")


@callback
def async_feed_backfill(
    hass: HomeAssistant, user_id: str, points: dict[str, list[tuple[float, float]]]
) -> None:
    """Called after a backfill batch was committed."""
    now = time.time()
    for manager in _managers(hass):
        if manager.health_user == user_id:
            try:
                manager.feed_backfill(points, now)
            except Exception:
                _LOGGER.exception("Health Bridge: sleep estimate backfill update failed")


@callback
def async_feed_phone(hass: HomeAssistant, phone_user: str) -> None:
    """Called after a Phone Assistant Link push was applied."""
    from .phone_assistant import PAL_POLICY_KEY, PAL_SCREEN_TIME_KEY

    data = hass.data.get(DOMAIN, {})
    items: dict[str, float] = {}
    for policy in data.get(PAL_POLICY_KEY, {}).values():
        if policy.user_id == phone_user:
            items[f"group:{policy.group_id}"] = float(policy.usage_today_minutes or 0)
    for st in data.get(PAL_SCREEN_TIME_KEY, {}).values():
        if st.user_id == phone_user:
            items[f"app:{st.item_id}"] = float(st.usage_today_minutes or 0)
    now = time.time()
    for manager in _managers(hass):
        if manager.phone_user == phone_user:
            try:
                manager.feed_phone(items, now)
            except Exception:
                _LOGGER.exception("Health Bridge: sleep estimate phone update failed")


# ----------------------------------------------------------------- manager
class SleepEstimateManager:
    """Owns one estimator, its persistence, the bed sensor and the entities."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        self.hass = hass
        self.entry = entry
        self.health_user: str = entry.data[CONF_HEALTH_USER]
        phone = entry.options.get(CONF_PHONE_USER, entry.data.get(CONF_PHONE_USER))
        self.phone_user: str | None = None if phone in (None, "", NO_PHONE_USER) else phone
        self.bed_entity: str | None = entry.options.get(CONF_BED_SENSOR) or None
        self.bed_on_means_in_bed: bool = entry.options.get(CONF_BED_ON_MEANS_IN_BED, True)
        self.tz = ZoneInfo(hass.config.time_zone)
        self.store: Store = Store(hass, STORE_VERSION, f"{DOMAIN}.sleep_estimate.{entry.entry_id}")
        # Labelled nights the estimate learns from. Kept apart from the main state
        # (which saves on every sync) because it is larger and changes once a day.
        self.learn_store: Store = Store(
            hass, STORE_VERSION, f"{DOMAIN}.sleep_estimate_learning.{entry.entry_id}"
        )
        self._learning = False
        self.estimator = SleepEstimator(self.tz)
        self.bed_state: str | None = None
        self.result: dict[str, Any] = {}
        self._listeners: set[Callable[[], None]] = set()
        self._unsubs: list[Callable[[], None]] = []

    @property
    def device_info(self) -> DeviceInfo:
        return DeviceInfo(
            identifiers={(DOMAIN, f"sleep_estimate_{self.health_user}")},
            name=f"Sleep Estimate ({self.health_user})",
            manufacturer="Health Bridge",
            model="Sleep estimate (Beta)",
        )

    async def async_load(self) -> None:
        try:
            data = await self.store.async_load()
            if data:
                self.estimator = SleepEstimator.from_dict(self.tz, data)
            self.estimator.load_pool(await self.learn_store.async_load())
        except Exception:
            _LOGGER.exception("Health Bridge: could not restore sleep estimate state; starting fresh")
            self.estimator = SleepEstimator(self.tz)
        self.result = {**self.estimator.last_eval, **self.estimator.learning_status()}
        if not self.estimator.scores:
            self.entry.async_create_background_task(
                self.hass, self._async_seed_history(), "health_bridge_sleep_estimate_seed"
            )
        if self.bed_entity:
            self._set_bed(self.hass.states.get(self.bed_entity))
            self._unsubs.append(
                async_track_state_change_event(self.hass, [self.bed_entity], self._on_bed_event)
            )

    async def async_unload(self) -> None:
        for unsub in self._unsubs:
            unsub()
        self._unsubs.clear()
        await self.store.async_save(self.estimator.to_dict())
        await self.learn_store.async_save(self.estimator.pool_to_dict())

    def add_listener(self, cb: Callable[[], None]) -> Callable[[], None]:
        self._listeners.add(cb)
        return lambda: self._listeners.discard(cb)

    # ---------------------------------------------------------------- bed
    def _set_bed(self, state: State | None) -> None:
        if state is None or state.state in ("unknown", "unavailable"):
            self.bed_state = None
            return
        on = state.state.lower() in _ON_STATES
        in_bed = on if self.bed_on_means_in_bed else not on
        self.bed_state = "in_bed" if in_bed else "empty"

    @callback
    def _on_bed_event(self, event: Event) -> None:
        previous = self.bed_state
        self._set_bed(event.data.get("new_state"))
        if self.bed_state != previous:
            self.evaluate(time.time())

    # --------------------------------------------------------------- feeds
    @callback
    def feed_live(self, values: dict[str, float], now: float) -> None:
        est = self.estimator
        for metric, value in values.items():
            try:
                v = float(value)
            except (TypeError, ValueError):
                continue
            if metric == "heart_rate":
                est.add_hr(now, v, now)
            elif metric == "resting_heart_rate":
                est.add_resting_hr(v, now)
            elif metric in MOVEMENT_METRICS:
                est.add_counter(metric, now, v)
        est.add_sync(now)
        self.evaluate(now)

    @callback
    def feed_backfill(self, points: dict[str, list[tuple[float, float]]], now: float) -> None:
        est = self.estimator
        for metric, series in points.items():
            for t, v in series:
                if metric == "heart_rate":
                    est.add_hr(t, v, now)
                elif metric == "resting_heart_rate":
                    est.add_resting_hr(v, now)
                elif metric in MOVEMENT_METRICS:
                    est.add_counter(metric, t, v)
                elif metric == "sleep_details":
                    est.add_sleep_stage(t, v)
        self.evaluate(now)

    @callback
    def feed_phone(self, items: dict[str, float], now: float) -> None:
        for item, minutes in items.items():
            self.estimator.add_phone(item, now, minutes)
        self.estimator.add_sync(now)
        self.evaluate(now)

    # ------------------------------------------------------------ evaluate
    @callback
    def evaluate(self, now: float) -> None:
        result = dict(self.estimator.evaluate(now, bed_empty=self.bed_state == "empty"))
        result["bed"] = self.bed_state if self.bed_entity else None
        result["phone_assistant_link"] = self.phone_user is not None
        result["evaluated_at"] = self._iso(now)
        result["state_since"] = self._iso(self.estimator.since)
        result["estimated_onset"] = (
            self._iso(self.estimator.onset_estimate) if self.estimator.state == "asleep" else None
        )
        self.estimator.last_eval = result
        self.result = {**result, **self.estimator.learning_status()}
        self.store.async_delay_save(self.estimator.to_dict, SAVE_DELAY_S)
        if self.estimator.needs_learning and not self._learning:
            self._learning = True
            self.entry.async_create_background_task(
                self.hass, self._async_learn(), "health_bridge_sleep_estimate_learn"
            )
        self._notify()

    @callback
    def _notify(self) -> None:
        for cb in list(self._listeners):
            cb()

    async def _async_learn(self) -> None:
        """Re-fit from the labelled nights in a worker thread, then apply."""
        try:
            await self.learn_store.async_save(self.estimator.pool_to_dict())
            snapshot = self.estimator.learning_snapshot()
            result = await self.hass.async_add_executor_job(
                SleepEstimator.compute_learning, snapshot
            )
            self.estimator.apply_learning(result, time.time())
            _LOGGER.info("Health Bridge: sleep estimate learned from %s nights: %s",
                         len(snapshot["pool"]), result["report"])
            self.result = {**self.result, **self.estimator.learning_status()}
            self.store.async_delay_save(self.estimator.to_dict, SAVE_DELAY_S)
            self._notify()
        except Exception:
            _LOGGER.exception("Health Bridge: sleep estimate learning failed")
        finally:
            self._learning = False

    async def _async_seed_history(self) -> None:
        """Score past nights from recorded history. Only reads the recorder."""
        try:
            from homeassistant.components.recorder import get_instance, history

            reg = er.async_get(self.hass)
            asleep_id = reg.async_get_entity_id(
                "binary_sensor", DOMAIN, f"{DOMAIN}_sleep_estimate_asleep_{self.health_user}")
            details_id = reg.async_get_entity_id(
                "sensor", DOMAIN, f"{DOMAIN}_sleep_details_{self.health_user}")
            if not asleep_id or not details_id:
                return
            end = datetime.now(timezone.utc)
            start = end - timedelta(days=SEED_DAYS)

            def _read() -> dict[str, list[State]]:
                return {
                    eid: history.state_changes_during_period(
                        self.hass, start, end, eid, no_attributes=True,
                        include_start_time_state=False,
                    ).get(eid, [])
                    for eid in (asleep_id, details_id)
                }

            found = await get_instance(self.hass).async_add_executor_job(_read)
            transitions, prev = [], None
            for st in found.get(asleep_id, []):
                if st.state not in ("on", "off"):
                    continue
                state = "asleep" if st.state == "on" else "awake"
                if state != prev:
                    transitions.append([st.last_changed.timestamp(), state])
                    prev = state
            # Backfilled stage points carry whole-second sample times; live
            # updates of the same sensor (the latest value repeated) do not.
            stages = []
            for st in found.get(details_id, []):
                if st.last_updated.microsecond:
                    continue
                try:
                    stages.append((st.last_updated.timestamp(), float(st.state)))
                except (TypeError, ValueError):
                    continue
            if not transitions:
                return
            self.estimator.seed_history(transitions, stages, transitions[0][0], time.time())
            _LOGGER.info("Health Bridge: sleep estimate scored %s past nights against Apple Health",
                         len(self.estimator.scores))
            self.store.async_delay_save(self.estimator.to_dict, SAVE_DELAY_S)
            self._notify()
        except Exception:
            _LOGGER.exception("Health Bridge: could not read sleep estimate history")

    @property
    def accuracy(self) -> dict[str, Any]:
        status = self.estimator.accuracy_status()
        for key in ("apple_asleep", "apple_woke", "estimate_asleep", "estimate_woke"):
            if key in status:
                status[key] = self._iso(status[key])
        return status

    async def async_reset_learning(self) -> None:
        """Forget everything learned; back to the shipped settings."""
        self.estimator.reset_learning()
        await self.learn_store.async_save(self.estimator.pool_to_dict())
        await self.store.async_save(self.estimator.to_dict())
        self.result = {**self.result, **self.estimator.learning_status()}
        self._notify()

    def _iso(self, t: float | None) -> str | None:
        return None if t is None else datetime.fromtimestamp(t, self.tz).isoformat()


# ---------------------------------------------------------------- entities
_HIDDEN_ATTRS = {"confidence", "state", "changed"}


class _SleepEntity:
    _attr_has_entity_name = True
    _attr_should_poll = False

    def __init__(self, manager: SleepEstimateManager) -> None:
        self.manager = manager
        self._attr_device_info = manager.device_info

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        self.async_on_remove(self.manager.add_listener(self.async_write_ha_state))


class SleepConfidenceSensor(_SleepEntity, SensorEntity):
    _attr_name = "Sleep confidence"
    _attr_icon = "mdi:sleep"
    _attr_native_unit_of_measurement = PERCENTAGE
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_suggested_display_precision = 0

    def __init__(self, manager: SleepEstimateManager) -> None:
        super().__init__(manager)
        self._attr_unique_id = f"{DOMAIN}_sleep_estimate_confidence_{manager.health_user}"

    @property
    def native_value(self) -> float | None:
        return self.manager.result.get("confidence")

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        return {k: v for k, v in self.manager.result.items() if k not in _HIDDEN_ATTRS}


class AsleepBinarySensor(_SleepEntity, BinarySensorEntity):
    _attr_name = "Asleep"

    def __init__(self, manager: SleepEstimateManager) -> None:
        super().__init__(manager)
        self._attr_unique_id = f"{DOMAIN}_sleep_estimate_asleep_{manager.health_user}"

    @property
    def is_on(self) -> bool | None:
        state = self.manager.result.get("state")
        return None if state is None else state == "asleep"

    @property
    def icon(self) -> str:
        return "mdi:sleep" if self.is_on else "mdi:sleep-off"

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        r = self.manager.result
        return {
            "confidence": r.get("confidence"),
            "state_since": r.get("state_since"),
            "estimated_onset": r.get("estimated_onset"),
            "bed": r.get("bed"),
            "learned_nights": r.get("learned_nights"),
            "personalised": r.get("personalised"),
            "beta": True,
        }


class SleepAccuracySensor(_SleepEntity, SensorEntity):
    """How closely last night's estimate matched Apple Health's sleep record."""

    _attr_name = "Accuracy vs Apple Health"
    _attr_icon = "mdi:bullseye-arrow"
    _attr_native_unit_of_measurement = PERCENTAGE
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_suggested_display_precision = 1

    def __init__(self, manager: SleepEstimateManager) -> None:
        super().__init__(manager)
        self._attr_unique_id = f"{DOMAIN}_sleep_estimate_accuracy_{manager.health_user}"

    @property
    def native_value(self) -> float | None:
        return self.manager.accuracy.get("accuracy")

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        return {k: v for k, v in self.manager.accuracy.items() if k != "accuracy"}


class ResetLearningButton(_SleepEntity, ButtonEntity):
    _attr_name = "Reset sleep learning"
    _attr_icon = "mdi:restore"
    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, manager: SleepEstimateManager) -> None:
        super().__init__(manager)
        self._attr_unique_id = f"{DOMAIN}_sleep_estimate_reset_learning_{manager.health_user}"

    async def async_press(self) -> None:
        await self.manager.async_reset_learning()


def _manager_for(hass: HomeAssistant, entry: ConfigEntry) -> SleepEstimateManager:
    return hass.data[DOMAIN][MANAGERS_KEY][entry.entry_id]


async def async_setup_sleep_sensors(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    manager = _manager_for(hass, entry)
    async_add_entities([SleepConfidenceSensor(manager), SleepAccuracySensor(manager)])


async def async_setup_sleep_buttons(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    async_add_entities([ResetLearningButton(_manager_for(hass, entry))])


async def async_setup_sleep_binary_sensors(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    async_add_entities([AsleepBinarySensor(_manager_for(hass, entry))])


# ------------------------------------------------------------ entry setup
async def async_setup_sleep_entry(hass: HomeAssistant, entry: ConfigEntry, platforms) -> bool:
    manager = SleepEstimateManager(hass, entry)
    await manager.async_load()
    hass.data.setdefault(DOMAIN, {}).setdefault(MANAGERS_KEY, {})[entry.entry_id] = manager
    await hass.config_entries.async_forward_entry_setups(entry, platforms)

    async def _reload_on_options(hass: HomeAssistant, updated: ConfigEntry) -> None:
        await hass.config_entries.async_reload(updated.entry_id)

    entry.async_on_unload(entry.add_update_listener(_reload_on_options))
    return True


async def async_unload_sleep_entry(hass: HomeAssistant, entry: ConfigEntry, platforms) -> bool:
    ok = await hass.config_entries.async_unload_platforms(entry, platforms)
    if ok:
        manager = hass.data.get(DOMAIN, {}).get(MANAGERS_KEY, {}).pop(entry.entry_id, None)
        if manager is not None:
            await manager.async_unload()
    return ok
