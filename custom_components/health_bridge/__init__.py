"""The Health Bridge integration."""
from __future__ import annotations

import hmac
import logging
import dataclasses
import math
import os
import re
import time
from datetime import datetime, timezone
import voluptuous as vol

from aiohttp import web

from homeassistant.const import CONF_TOKEN, Platform
from homeassistant.components import webhook, persistent_notification, frontend
from homeassistant.components.http import HomeAssistantView
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.storage import Store
from homeassistant.config_entries import ConfigEntry

from .const import DOMAIN, METRIC_ATTRIBUTES_MAP, iter_device_entries
from .history_backfill import (
    BACKFILL_PROTOCOL_VERSION,
    BackfillCompatibilityError,
    BackfillEntityNotReadyError,
    BackfillUnavailableError,
    BackfillValidationError,
    TextBackfillPoint,
    async_commit_backfill,
    validate_backfill_series,
)

# Metrics whose history is a state STRING plus per-row attributes rather than a
# numeric series: the sleep clock-boundaries (state = a timestamp) and workouts
# (state = a composite summary). These ride the same atomic backfill commit but
# are built as text points with their own attributes per row.
_TEXT_BACKFILL_METRICS = frozenset({"asleep_time", "wake_time", "last_apple_workout"})

# One logbook entry is fired the first time HA sees a workout's `workout_id`, so
# each workout appears as its own entry in the native Logbook/Activity view even
# when several were logged before a single sync. Workouts pulled in by the 14-day
# history backfill are recorded as "seen" but NOT logged unless they finished
# within this window — otherwise a first backfill would dump a fortnight of
# entries all stamped "now" (a fired event cannot be back-dated). The seen-id set
# is persisted and capped so re-syncs never double-log.
_WORKOUT_LOGBOOK_EVENT = "logbook_entry"
_WORKOUT_LOGBOOK_MAX_AGE_SECONDS = 24 * 3600
_WORKOUT_LOGGED_STORE_KEY = "health_bridge_logged_workouts"
_WORKOUT_LOGGED_STORE_VERSION = 1
_WORKOUT_LOGGED_MAX_IDS = 500

_LOGGER = logging.getLogger(__name__)

CONFIG_SCHEMA = vol.Schema(
    {DOMAIN: vol.Schema({vol.Required(CONF_TOKEN): cv.string})},
    extra=vol.ALLOW_EXTRA,
)

# Built-in Lovelace cards. Bump CARD_VERSION whenever the JS changes so the
# `?v=` query busts the browser cache (same lesson as the promo-site deploy).
CARD_VERSION = "0.5.1"
_CARD_URL = "/health_bridge/health-bridge-cards.js"


class HealthBridgeCardView(HomeAssistantView):
    """Serve the built-in cards bundle with no-store caching.

    Static paths let browsers heuristically cache the module, so during active
    development a same-URL edit could be served stale (or mid-edit/broken),
    showing "custom element doesn't exist". no-store forces a fresh fetch on
    every page load, so edits always appear after a normal refresh.
    """

    requires_auth = False
    url = _CARD_URL
    name = "health_bridge:cards"

    def __init__(self, file_path: str) -> None:
        self._file_path = file_path

    async def get(self, request):
        return web.FileResponse(
            self._file_path,
            headers={
                "Cache-Control": "no-store, max-age=0",
                "Content-Type": "text/javascript",
            },
        )

# --- Sleep helpers / config ---------------------------------------------------
# Add near the top (module-level constant)
_LAST_SYNC_MIN_INTERVAL_SECONDS = 10
_LIVE_PROTOCOL_VERSION = 1
_LIVE_REQUEST_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$")
_AUTH_FAILURE_LIMIT = 12
_AUTH_FAILURE_WINDOW_SECONDS = 60.0
_PLATFORMS = [
    Platform.SENSOR,
    Platform.SWITCH,
    Platform.NUMBER,
    Platform.BINARY_SENSOR,
]
_HAL_PLATFORMS = [Platform.SENSOR, Platform.DEVICE_TRACKER]
_PAL_PLATFORMS = [
    Platform.SENSOR,
    Platform.SWITCH,
    Platform.NUMBER,
    Platform.BINARY_SENSOR,
]


def _entry_id_for_app(hass: HomeAssistant, app_type: str) -> str | None:
    """Return the config entry owned by one app, never whichever loaded last."""
    domain_data = hass.data.get(DOMAIN, {})
    entry_id = domain_data.get("entry_ids", {}).get(app_type)
    if entry_id:
        return entry_id
    # Preserve the original single-entry/YAML path for existing HAL installs.
    if app_type == "health_assistant_link":
        return domain_data.get("entry_id")
    return None


def _repair_health_device_ownership(
    hass: HomeAssistant, health_entry_id: str
) -> None:
    """Move HAL entities off a PAL-owned duplicate created by the old global id."""
    device_registry = dr.async_get(hass)
    entity_registry = er.async_get(hass)
    devices = iter_device_entries(device_registry)

    identifiers = {
        identifier
        for device in devices
        for identifier in device.identifiers
        if identifier[0] == DOMAIN
        and identifier[1].startswith("health_bridge_")
    }
    for identifier in identifiers:
        matching = [device for device in devices if identifier in device.identifiers]
        canonical = next(
            (
                device
                for device in matching
                if device.config_entry_id == health_entry_id
            ),
            None,
        )
        if canonical is None:
            user_id = identifier[1].removeprefix("health_bridge_")
            canonical = device_registry.async_get_or_create(
                config_entry_id=health_entry_id,
                identifiers={identifier},
                name=f"Health Bridge ({user_id})",
                manufacturer="Health Bridge",
                model="Health Tracker",
                sw_version="1.0",
            )

        for wrong_device in matching:
            if (
                wrong_device.id == canonical.id
                or wrong_device.config_entry_id == health_entry_id
            ):
                continue
            moved = 0
            for entity in list(entity_registry.entities.values()):
                if (
                    entity.device_id == wrong_device.id
                    and entity.platform == DOMAIN
                    and entity.config_entry_id == health_entry_id
                ):
                    entity_registry.async_update_entity(
                        entity.entity_id, device_id=canonical.id
                    )
                    moved += 1

            if moved and not any(
                entity.device_id == wrong_device.id
                for entity in entity_registry.entities.values()
            ):
                device_registry.async_remove_device(wrong_device.id)
            if moved:
                _LOGGER.warning(
                    "Health Bridge: repaired %d HAL entities incorrectly owned "
                    "by another Assistant Link entry",
                    moved,
                )


_SLEEP_PLATFORMS = [Platform.SENSOR, Platform.BINARY_SENSOR, Platform.BUTTON]


def _platforms_for_entry(entry: ConfigEntry) -> list[Platform]:
    """Load only the platforms owned by the selected Assistant Link app."""
    if entry.data.get("app_type") == "phone_assistant_link":
        return _PAL_PLATFORMS
    if entry.data.get("app_type") == "sleep_estimate":
        return _SLEEP_PLATFORMS
    return _HAL_PLATFORMS
def _normalize_sleep_to_hours(v):
    """Assume input is seconds; return float hours rounded to 2 decimals."""
    try:
        v = float(v)
    except (TypeError, ValueError):
        return v
    return round(v / 3600.0, 2)

# Sleep metrics that should be stored as HOURS
_SLEEP_HOUR_KEYS = {
    "sleep_duration",
    "sleep_rem_hours",
    "sleep_core_hours",   # Apple's “Core” ≈ light
    "sleep_deep_hours",
    "sleep_awake_hours",
    "sleep_unspecified_hours",
}

# Metrics whose raw value arrives as a 0..1 fraction and must be scaled to a
# 0..100 percentage (and clamped).
_PERCENT_0_1_KEYS = {
    "body_fat_percentage",
    "walking_asymmetry_percentage",
    "walking_double_support_percentage",
    "oxygen_saturation",
    "walking_steadiness",
}


def _normalize_metric_value(metric_name, value):
    """Normalize a raw datapoint value to the sensor's native scale.

    Mirrors exactly the per-metric conversions applied to the live state so that
    back-filled history points sit on the same scale as the current value.
    """
    if value is None:
        return value

    if metric_name in _PERCENT_0_1_KEYS:
        try:
            v = float(value)
        except (TypeError, ValueError):
            return value
        if 0.0 <= v <= 1.0:
            return v * 100.0
        if v < 0.0:
            return 0.0
        if v > 100.0:
            return 100.0
        return value  # already a native 0..100 percentage — leave untouched

    if metric_name in _SLEEP_HOUR_KEYS:
        return _normalize_sleep_to_hours(value)

    return value


_NO_CONVERSION = object()


def _backfill_display_unit_converter(hass, entity_id, metric_name):
    """Return a callable mapping native values to the entity's displayed unit.

    Live states go through SensorEntity, which converts the native unit to the
    unit the user chose for the entity (e.g. m -> km for distance), and that
    displayed unit is what the recorder stores. Backfill writes recorder rows
    directly, so it must apply the same conversion or a 159.69 m reading gets
    stored as 159.69 km. Returns ``None`` when no conversion is needed and
    ``_NO_CONVERSION`` when the units differ but can't be converted (the caller
    skips that metric rather than write history on the wrong scale).
    """
    attrs = METRIC_ATTRIBUTES_MAP.get(metric_name) or {}
    native_unit = attrs.get("native_unit_of_measurement") or attrs.get(
        "unit_of_measurement"
    )
    state = hass.states.get(entity_id)
    display_unit = state.attributes.get("unit_of_measurement") if state else None
    if not native_unit or not display_unit or native_unit == display_unit:
        return None

    try:
        from homeassistant.components.sensor import UNIT_CONVERTERS

        device_class = attrs.get("device_class") or (
            state.attributes.get("device_class") if state else None
        )
        converter = UNIT_CONVERTERS.get(device_class)
        if converter is None:
            return _NO_CONVERSION
        if hasattr(converter, "converter_factory"):
            return converter.converter_factory(native_unit, display_unit)
        return lambda value: converter.convert(value, native_unit, display_unit)
    except Exception:  # noqa: BLE001 - unknown unit pairing / HA API change
        return _NO_CONVERSION


def _parse_epoch(value):
    """Parse a datapoint timestamp (ISO-8601 string or number) to epoch seconds."""
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        try:
            dt = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
        except ValueError:
            return None
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.timestamp()
    return None


async def _async_get_logged_workout_ids(hass: HomeAssistant) -> tuple[Store, list[str]]:
    """Load (once, then cache) the persisted set of already-logged workout ids."""
    data = hass.data.setdefault(DOMAIN, {})
    store = data.get("logged_workout_store")
    if store is None:
        store = Store(hass, _WORKOUT_LOGGED_STORE_VERSION, _WORKOUT_LOGGED_STORE_KEY)
        loaded = await store.async_load() or {}
        ids = [str(i) for i in loaded.get("ids", []) if isinstance(i, (str, int))]
        data["logged_workout_store"] = store
        data["logged_workout_ids"] = ids
    return store, data["logged_workout_ids"]


def _fire_workout_logbook_entry(
    hass: HomeAssistant, entity_id: str, datapoint: dict
) -> None:
    """Fire one native logbook entry for a single workout."""
    workout_type = datapoint.get("workout_type") or "Workout"
    summary = datapoint.get("summary")
    message = f"completed — {summary}" if summary else "completed"
    hass.bus.async_fire(
        _WORKOUT_LOGBOOK_EVENT,
        {
            "name": str(workout_type),
            "message": str(message),
            "entity_id": entity_id,
            "domain": DOMAIN,
        },
    )


async def _async_log_new_workouts(
    hass: HomeAssistant, entity_id: str, datapoints: list
) -> None:
    """Fire a logbook entry for each not-yet-seen workout in ``datapoints``.

    Best-effort: any failure here must never break a live or backfill sync.
    Dedupes by ``workout_id`` against a persisted set, and only logs workouts
    that finished within :data:`_WORKOUT_LOGBOOK_MAX_AGE_SECONDS` so an initial
    history backfill records old workouts as seen without spamming the logbook.
    """
    if not datapoints:
        return
    try:
        store, ids = await _async_get_logged_workout_ids(hass)
    except Exception:  # pragma: no cover - storage is best-effort
        _LOGGER.debug("Health Bridge: could not load logged-workout store", exc_info=True)
        return

    now = time.time()
    seen = set(ids)
    changed = False
    for datapoint in datapoints:
        if not isinstance(datapoint, dict):
            continue
        workout_id = datapoint.get("workout_id")
        if not workout_id:
            continue
        workout_id = str(workout_id)
        if workout_id in seen:
            continue
        seen.add(workout_id)
        ids.append(workout_id)
        changed = True

        end_ts = _parse_epoch(datapoint.get("end_time") or datapoint.get("last_synced"))
        if end_ts is None or (now - end_ts) > _WORKOUT_LOGBOOK_MAX_AGE_SECONDS:
            continue  # remembered as seen, but too old to log honestly
        try:
            _fire_workout_logbook_entry(hass, entity_id, datapoint)
        except Exception:  # pragma: no cover - logbook is best-effort
            _LOGGER.debug(
                "Health Bridge: failed to fire workout logbook entry", exc_info=True
            )

    if not changed:
        return
    if len(ids) > _WORKOUT_LOGGED_MAX_IDS:
        del ids[: len(ids) - _WORKOUT_LOGGED_MAX_IDS]
    try:
        await store.async_save({"ids": ids})
    except Exception:  # pragma: no cover - storage is best-effort
        _LOGGER.debug("Health Bridge: could not persist logged-workout store", exc_info=True)


def _backfill_error(message: str, status: int, code: str) -> web.Response:
    """Return a stable, machine-readable backfill failure response."""
    return web.json_response(
        {
            "ok": False,
            "committed": False,
            "protocol_version": BACKFILL_PROTOCOL_VERSION,
            "error": code,
            "message": message,
        },
        status=status,
    )


def _resolve_backfill_entity_id(
    hass: HomeAssistant, user_id: str, metric_name: str
) -> str | None:
    """Resolve the entity actually registered for a metric without creating it."""
    unique_id = f"{DOMAIN}_{metric_name}_{user_id}"
    registry_entity_id = er.async_get(hass).async_get_entity_id(
        "sensor", DOMAIN, unique_id
    )
    if registry_entity_id:
        return registry_entity_id

    runtime_entity_id = (
        hass.data.get(DOMAIN, {})
        .get("entities", {})
        .get(user_id, {})
        .get(metric_name)
    )
    if runtime_entity_id:
        return runtime_entity_id
    return None


def _prepare_backfill_batch(hass: HomeAssistant, data: dict, user_id: str):
    """Strictly validate and normalize an explicit backfill request."""
    if not isinstance(user_id, str) or not user_id or len(user_id) > 128:
        raise BackfillValidationError("user_id must be a non-empty string")
    if data.get("protocol_version") != BACKFILL_PROTOCOL_VERSION:
        raise BackfillValidationError(
            f"protocol_version must be {BACKFILL_PROTOCOL_VERSION}"
        )

    health_data = data.get("data")
    if not isinstance(health_data, dict) or not health_data:
        raise BackfillValidationError("backfill data must be a non-empty object")

    series_by_entity: dict[str, list[tuple[float, float]]] = {}
    text_series_by_entity: dict[str, list[TextBackfillPoint]] = {}
    daily_total_entities: set[str] = set()
    for metric_name, datapoints in health_data.items():
        if not isinstance(datapoints, list):
            raise BackfillValidationError(
                f"metric '{metric_name}' must contain an array of datapoints"
            )

        is_text = metric_name in _TEXT_BACKFILL_METRICS
        if not is_text:
            attrs = METRIC_ATTRIBUTES_MAP.get(metric_name)
            if not attrs or not attrs.get("state_class"):
                raise BackfillValidationError(
                    f"metric '{metric_name}' is not eligible for numeric history backfill"
                )

        entity_id = _resolve_backfill_entity_id(hass, user_id, metric_name)
        if entity_id is None:
            raise BackfillEntityNotReadyError(
                f"metric '{metric_name}' does not have a live sensor yet"
            )

        if is_text:
            text_series_by_entity[entity_id] = _build_text_backfill_points(
                metric_name, datapoints
            )
            continue

        points: list[tuple[float, float]] = []
        for datapoint in datapoints:
            if not isinstance(datapoint, dict):
                raise BackfillValidationError(
                    f"metric '{metric_name}' contains a malformed datapoint"
                )
            timestamp = _parse_epoch(datapoint.get("timestamp"))
            if timestamp is None:
                raise BackfillValidationError(
                    f"metric '{metric_name}' contains an invalid timestamp"
                )
            try:
                value = float(
                    _normalize_metric_value(metric_name, datapoint.get("value"))
                )
            except (TypeError, ValueError) as exc:
                raise BackfillValidationError(
                    f"metric '{metric_name}' contains a non-numeric value"
                ) from exc
            if not math.isfinite(value):
                raise BackfillValidationError(
                    f"metric '{metric_name}' contains a non-finite value"
                )
            points.append((timestamp, value))

        convert = _backfill_display_unit_converter(hass, entity_id, metric_name)
        if convert is _NO_CONVERSION:
            _LOGGER.warning(
                "Health Bridge: skipping %s backfill; can't convert its native unit "
                "to the unit %s is displayed in",
                metric_name,
                entity_id,
            )
            continue
        if convert is not None:
            points = [(timestamp, float(convert(value))) for timestamp, value in points]

        series_by_entity[entity_id] = points
        if METRIC_ATTRIBUTES_MAP[metric_name].get("state_class") == "total_increasing":
            daily_total_entities.add(entity_id)

    batch = validate_backfill_series(
        data.get("request_id"),
        series_by_entity,
        text_series_by_entity=text_series_by_entity,
    )
    return dataclasses.replace(batch, daily_total_entities=frozenset(daily_total_entities))


def _coerce_iso_utc(value) -> str | None:
    """Normalize an ISO string or epoch number to a UTC ISO-8601 string."""
    epoch = _parse_epoch(value)
    if epoch is None:
        return None
    return datetime.fromtimestamp(epoch, tz=timezone.utc).isoformat()


def _build_text_backfill_points(
    metric_name: str, datapoints: list
) -> list[TextBackfillPoint]:
    """Build back-dated text points (state + per-row attributes) for a metric.

    Workouts reuse the same composite state and full attribute payload as the
    live path; the sleep clock-boundaries reuse the live sensor's timestamp state
    and its ``seconds_since_midnight``/``formatted_time`` attributes so history
    rows are indistinguishable from ones written live.
    """
    # Imported here to avoid a module-load import cycle with the sensor platform.
    from .sensor import _format_seconds_since_midnight, _format_iso_to_local_clock

    points: list[TextBackfillPoint] = []
    for datapoint in datapoints:
        if not isinstance(datapoint, dict):
            raise BackfillValidationError(
                f"metric '{metric_name}' contains a malformed datapoint"
            )

        if metric_name == "last_apple_workout":
            timestamp = _parse_epoch(
                datapoint.get("end_time")
                or datapoint.get("timestamp")
                or datapoint.get("last_synced")
            )
            if timestamp is None:
                raise BackfillValidationError(
                    f"metric '{metric_name}' contains an invalid timestamp"
                )
            state = _compose_workout_state(datapoint)
            if not state:
                raise BackfillValidationError(
                    f"metric '{metric_name}' datapoint is missing a workout type"
                )
            attributes = {k: v for k, v in datapoint.items() if k != "timestamp"}
        else:  # asleep_time / wake_time
            timestamp = _parse_epoch(datapoint.get("timestamp"))
            if timestamp is None:
                raise BackfillValidationError(
                    f"metric '{metric_name}' contains an invalid timestamp"
                )
            state = _coerce_iso_utc(
                datapoint.get("boundary") or datapoint.get("timestamp")
            )
            if state is None:
                raise BackfillValidationError(
                    f"metric '{metric_name}' contains an invalid boundary time"
                )
            attributes = {"recorded_at": state}
            seconds = datapoint.get("value")
            if seconds is not None:
                attributes["seconds_since_midnight"] = seconds
                attributes["formatted_time"] = _format_seconds_since_midnight(seconds)
                attributes["recorded_local_time"] = _format_iso_to_local_clock(state)

        points.append(TextBackfillPoint(timestamp, state, attributes))

    return points


async def _handle_backfill_webhook(
    hass: HomeAssistant, data: dict, user_id: str
) -> web.Response:
    """Commit an explicit backfill request and acknowledge only after commit."""
    try:
        batch = _prepare_backfill_batch(hass, data, user_id)
        result = await async_commit_backfill(hass, batch)
    except BackfillValidationError as exc:
        return _backfill_error(str(exc), 422, "invalid_backfill")
    except BackfillEntityNotReadyError as exc:
        return _backfill_error(str(exc), 503, "entity_not_ready")
    except BackfillCompatibilityError as exc:
        return _backfill_error(str(exc), 409, "unsupported_recorder")
    except BackfillUnavailableError as exc:
        return _backfill_error(str(exc), 503, "recorder_unavailable")
    except Exception:
        _LOGGER.exception(
            "Health Bridge: backfill commit failed request=%s",
            data.get("request_id", "invalid"),
        )
        return _backfill_error(
            "recorder commit failed", 500, "backfill_commit_failed"
        )

    # After the history rows are committed, log any workout the app just taught us
    # about that we haven't logged before (recency-guarded inside the helper so an
    # old-history fill doesn't spam the logbook).
    workout_points = (data.get("data") or {}).get("last_apple_workout")
    if isinstance(workout_points, list) and workout_points:
        entity_id = _resolve_backfill_entity_id(hass, user_id, "last_apple_workout")
        if entity_id:
            await _async_log_new_workouts(hass, entity_id, workout_points)

    _feed_sleep_estimate_backfill(hass, user_id, data.get("data") or {})
    return web.json_response(result.as_dict())


# Metrics the experimental sleep estimate reads (see sleep_estimator.py).
# sleep_details (Apple's stage series) is only the answer key it learns from.
_SLEEP_INPUT_METRICS = frozenset(
    {"heart_rate", "resting_heart_rate", "steps", "active_calories",
     "stand_time", "flights_climbed", "exercise_time", "sleep_details"}
)


def _feed_sleep_estimate_backfill(hass: HomeAssistant, user_id: str, health_data: dict) -> None:
    """Hand committed backfill points for the sleep inputs to the estimator."""
    try:
        points: dict[str, list[tuple[float, float]]] = {}
        for metric_name in _SLEEP_INPUT_METRICS:
            series = health_data.get(metric_name)
            if not isinstance(series, list):
                continue
            out = []
            for dp in series:
                if not isinstance(dp, dict):
                    continue
                ts = _parse_epoch(dp.get("timestamp"))
                try:
                    value = float(_normalize_metric_value(metric_name, dp.get("value")))
                except (TypeError, ValueError):
                    continue
                if ts is not None and math.isfinite(value):
                    out.append((ts, value))
            if out:
                points[metric_name] = out
        if points:
            from .sleep_estimate_ha import async_feed_backfill

            async_feed_backfill(hass, user_id, points)
    except Exception:
        _LOGGER.exception("Health Bridge: sleep estimate backfill feed failed")

# Pretty display names for specific metrics (enforced each sync)
_DISPLAY_NAME_OVERRIDES = {
    "sleep_duration": "Sleep Duration",
    "sleep_rem_hours": "REM Sleep Duration",
    "sleep_core_hours": "Light Sleep Duration",
    "sleep_deep_hours": "Deep Sleep Duration",
    "sleep_awake_hours": "Sleep Awake Duration",
    "sleep_unspecified_hours": "Unspecified Sleep Duration",
    "sleep_details": "Sleep Details",
    "last_sync_time": "Last Sync Time",
    "uv_index": "UV Index",
    "time_in_daylight": "Time in Daylight",
    "uv_exposure_sed": "UV Exposure",
    "asleep_time": "Asleep Time",
    "wake_time": "Wake Time",
    "net_calories": "Net Calories",
    "last_apple_workout": "Last Apple Workout",
    "move_ring": "Move Ring",
    "exercise_ring": "Exercise Ring",
    "stand_ring": "Stand Ring",
}

# Device category (app 2026-12): battery sensors fed from data["device_status"].
# (payload section, sensor metric prefix)
_DEVICE_BATTERY_SECTIONS = (("iphone", "iphone"), ("watch", "apple_watch"))


def _device_history_points(hass, entity_id, history, live_epoch, kind):
    """Back-dated rows for one battery sensor from a section's ``history``.

    Each point is a reading the app logged between sends, at the time it was
    taken. Rows copy the sensor's current attributes so history renders like
    live rows, with that reading's own charging / low power / recorded_at.
    ``kind`` is "level" (every point) or "state" (only where the state
    changed). Points at or after the live reading are left to the live write.
    Returns None when the sensor has no state yet (retried on the next send).
    """
    current = hass.states.get(entity_id)
    if current is None:
        return None
    base_attrs = dict(current.attributes)
    points: list[TextBackfillPoint] = []
    previous_state = None
    for raw in sorted(
        (p for p in history if isinstance(p, dict)),
        key=lambda p: _parse_epoch(p.get("timestamp")) or 0,
    ):
        timestamp = _parse_epoch(raw.get("timestamp"))
        if timestamp is None:
            continue
        state_label = raw.get("battery_state")
        if kind == "level":
            level = raw.get("battery_level")
            if not isinstance(level, (int, float)) or isinstance(level, bool) or not math.isfinite(level):
                continue
            state = str(int(round(level)))
        else:
            if not isinstance(state_label, str) or not state_label:
                continue
            changed = state_label != previous_state
            previous_state = state_label
            if not changed:
                continue
            state = state_label
        if live_epoch is not None and timestamp >= live_epoch - 1.0:
            continue
        attrs = dict(base_attrs)
        for key in ("charging", "low_power_mode"):
            if key in raw:
                attrs[key] = raw[key]
            else:
                attrs.pop(key, None)
        attrs["recorded_at"] = datetime.fromtimestamp(timestamp, tz=timezone.utc).isoformat()
        points.append(TextBackfillPoint(timestamp, state, attrs))
    return points


# Attributes a trail point may carry, copied onto its back-dated tracker row.
_LOCATION_EXTRA_KEYS = ("altitude", "vertical_accuracy", "speed", "course")


def _zone_state_for(hass, latitude, longitude, accuracy):
    """The tracker state Home Assistant would show at a position."""
    from homeassistant.components import zone
    from homeassistant.const import STATE_HOME, STATE_NOT_HOME

    active = zone.async_active_zone(hass, latitude, longitude, accuracy)
    if active is None:
        return STATE_NOT_HOME
    if active.entity_id == zone.ENTITY_ID_HOME:
        return STATE_HOME
    return active.name


def _location_history_points(hass, entity_id, history, live_epoch):
    """Back-dated device tracker rows for the iPhone's location trail.

    Each point is a position the app logged between sends (significant
    moves, arrivals and departures, sync fixes), at the time it was taken.
    The state is the zone Home Assistant would have shown there, so the
    tracker's history reads home / away / zone at the real times. Points at
    or after the live position are left to the live write. Returns None when
    the tracker has no state yet (retried on the next send).
    """
    current = hass.states.get(entity_id)
    if current is None:
        return None
    base_attrs = {
        k: v
        for k, v in current.attributes.items()
        if k not in _LOCATION_EXTRA_KEYS and k not in ("recorded_at", "source")
    }
    points: list[TextBackfillPoint] = []
    for raw in history:
        if not isinstance(raw, dict):
            continue
        timestamp = _parse_epoch(raw.get("timestamp"))
        if timestamp is None:
            continue
        if live_epoch is not None and timestamp >= live_epoch - 1.0:
            continue
        try:
            lat = float(raw["latitude"])
            lon = float(raw["longitude"])
            accuracy = max(0.0, float(raw.get("accuracy") or 0))
        except (KeyError, TypeError, ValueError):
            continue
        if not (math.isfinite(lat) and math.isfinite(lon)) or not (
            -90 <= lat <= 90 and -180 <= lon <= 180
        ):
            continue
        attrs = dict(base_attrs)
        attrs["latitude"] = lat
        attrs["longitude"] = lon
        attrs["gps_accuracy"] = int(round(accuracy))
        for key in _LOCATION_EXTRA_KEYS:
            if raw.get(key) is not None:
                attrs[key] = raw[key]
        if isinstance(raw.get("source"), str):
            attrs["source"] = raw["source"]
        attrs["recorded_at"] = datetime.fromtimestamp(timestamp, tz=timezone.utc).isoformat()
        points.append(
            TextBackfillPoint(timestamp, _zone_state_for(hass, lat, lon, accuracy), attrs)
        )
    return points


def _apply_device_status(hass, user_id, status, device, add_sensor, update_sensor, user_entities):
    """Apply the Device category payload.

    Returns (applied, skipped, history): ``history`` maps sensor entity IDs to
    back-dated rows for the readings logged between sends, or is None when a
    section sent history its sensor can't take yet.
    """
    applied = skipped = 0
    history: dict | None = {}
    entity_registry = er.async_get(hass)

    for section, prefix in _DEVICE_BATTERY_SECTIONS:
        data = status.get(section)
        if not isinstance(data, dict):
            continue
        recorded_at = data.get("recorded_at")
        extra = {k: data[k] for k in ("charging", "low_power_mode") if k in data}
        for suffix, value in (
            ("battery_level", data.get("battery_level")),
            ("battery_state", data.get("battery_state")),
        ):
            if value is None:
                skipped += 1
                continue
            metric_name = f"{prefix}_{suffix}"
            attrs = METRIC_ATTRIBUTES_MAP.get(metric_name, {}).copy()
            suggested_object_id = f"{metric_name}_{user_id}"
            entity_id = f"sensor.{suggested_object_id}"
            entry = entity_registry.async_get(entity_id)
            if entry is None:
                entry = entity_registry.async_get_or_create(
                    domain="sensor",
                    platform=DOMAIN,
                    unique_id=f"{DOMAIN}_{metric_name}_{user_id}",
                    suggested_object_id=suggested_object_id,
                    device_id=device.id,
                    original_name=f"{attrs.get('display_name', metric_name)} ({user_id})",
                )
            if metric_name not in user_entities:
                add_sensor(user_id, metric_name, attrs, value, recorded_at, extra or None)
                user_entities[metric_name] = entry.entity_id
                applied += 1
            elif update_sensor:
                update_sensor(user_id, metric_name, value, recorded_at, extra or None)
                applied += 1
            else:
                skipped += 1

            points_in = data.get("history")
            if isinstance(points_in, list) and points_in and history is not None:
                points = _device_history_points(
                    hass,
                    user_entities.get(metric_name, entry.entity_id),
                    points_in,
                    _parse_epoch(recorded_at),
                    "level" if suffix == "battery_level" else "state",
                )
                if points is None:
                    history = None
                elif points:
                    history[user_entities.get(metric_name, entry.entity_id)] = points

    location = status.get("iphone_location")
    if isinstance(location, dict):
        updater = hass.data.get(DOMAIN, {}).get("update_iphone_location")
        if updater and updater(user_id, location):
            applied += 1
        else:
            skipped += 1

        trail = location.get("history")
        if isinstance(trail, list) and trail and history is not None:
            from .device_tracker import tracker_unique_id

            tracker_entity_id = entity_registry.async_get_entity_id(
                "device_tracker", DOMAIN, tracker_unique_id(user_id)
            )
            points = (
                _location_history_points(
                    hass, tracker_entity_id, trail, _parse_epoch(location.get("recorded_at"))
                )
                if tracker_entity_id
                else None
            )
            if points is None:
                history = None
            elif points:
                history[tracker_entity_id] = points

    return applied, skipped, history


def _device_status_has_history(status) -> bool:
    return any(
        isinstance(status.get(section), dict)
        and isinstance(status[section].get("history"), list)
        and status[section]["history"]
        for section in (*(s for s, _ in _DEVICE_BATTERY_SECTIONS), "iphone_location")
    )


async def _async_commit_device_history(hass, status, history) -> bool:
    """Write the battery readings logged between sends into recorder history.

    Insert-only and idempotent (rows already at a second are kept), so the app
    can resend until this returns True.
    """
    if history is None:
        return False
    if not history:
        return True  # nothing older than the live readings
    try:
        batch = validate_backfill_series(
            f"device-{int(time.time() * 1000)}", {}, text_series_by_entity=history
        )
        await async_commit_backfill(hass, batch)
    except (
        BackfillValidationError,
        BackfillEntityNotReadyError,
        BackfillCompatibilityError,
        BackfillUnavailableError,
    ) as exc:
        _LOGGER.debug("Health Bridge: device history not committed: %s", exc)
        return False
    except Exception:
        _LOGGER.exception("Health Bridge: device history commit failed")
        return False
    return True


# Apple Watch Activity Rings. Their completed value is the sensor state; the
# daily goal and percent-complete travel as per-datapoint attributes and are
# surfaced as state attributes (goal, percent).
_ACTIVITY_RING_METRICS = {"move_ring", "exercise_ring", "stand_ring"}

# --- Setup / teardown ---------------------------------------------------------

async def _load_integration_version(hass: HomeAssistant) -> None:
    """Cache the running integration version so the app can compare it against the
    latest published on GitHub and prompt the user to update when behind."""
    hass.data.setdefault(DOMAIN, {})
    try:
        from homeassistant.loader import async_get_integration
        integration = await async_get_integration(hass, DOMAIN)
        hass.data[DOMAIN]["integration_version"] = str(integration.version)
    except Exception:  # noqa: BLE001 - version is best-effort, never block setup
        hass.data[DOMAIN].setdefault("integration_version", None)


async def async_setup(hass: HomeAssistant, config) -> bool:
    if DOMAIN not in config:
        return True
    token = config[DOMAIN].get(CONF_TOKEN)
    if not token:
        _LOGGER.error("Health Bridge: Token missing in YAML config")
        return False

    hass.data.setdefault(DOMAIN, {})
    hass.data[DOMAIN]["token"] = token
    hass.data[DOMAIN].setdefault("entities", {})
    await _load_integration_version(hass)
    _setup_webhook(hass)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    _LOGGER.debug("Health Bridge: Setting up config entry %s", entry.entry_id)
    app_type = entry.data.get("app_type", "health_assistant_link")
    if app_type == "sleep_estimate":
        # Experimental sleep estimate: no token, no webhook of its own. It is
        # fed by the Health/Phone Assistant Link entries' webhook paths.
        from .sleep_estimate_ha import async_setup_sleep_entry

        return await async_setup_sleep_entry(hass, entry, _SLEEP_PLATFORMS)
    # Older versions used the shared secret itself as the config-entry unique
    # ID. Migrate it to a stable, non-sensitive identifier without changing
    # the entry, entities, device ownership, or either app's protocol.
    desired_unique_id = f"{DOMAIN}:{app_type}"
    unique_id_in_use = any(
        candidate.entry_id != entry.entry_id
        and candidate.unique_id == desired_unique_id
        for candidate in hass.config_entries.async_entries(DOMAIN)
    )
    if entry.unique_id != desired_unique_id and not unique_id_in_use:
        hass.config_entries.async_update_entry(entry, unique_id=desired_unique_id)
    desired_title = (
        "Phone Bridge" if app_type == "phone_assistant_link" else "Health Bridge"
    )
    # Entries created before Phone Bridge had its own title were both named
    # Health Bridge. Rename only integration-owned default titles so a user's
    # custom entry name is never overwritten.
    if entry.title in {"Health Bridge", "Phone Bridge"} and entry.title != desired_title:
        hass.config_entries.async_update_entry(entry, title=desired_title)
    hass.data.setdefault(DOMAIN, {})
    hass.data[DOMAIN]["token"] = entry.data[CONF_TOKEN]
    hass.data[DOMAIN].setdefault("entry_tokens", {})[entry.entry_id] = {
        "app_type": app_type,
        "token": entry.data[CONF_TOKEN],
    }
    hass.data[DOMAIN].setdefault("entry_ids", {})[app_type] = entry.entry_id
    # Keep the legacy key HAL-only. Phone Bridge must never overwrite it.
    if app_type == "health_assistant_link":
        hass.data[DOMAIN]["entry_id"] = entry.entry_id
    hass.data[DOMAIN].setdefault("entities", {})
    await _load_integration_version(hass)

    # Register the dashboard module before restoring the sensor platform. A
    # large entity registry must not delay custom-element availability while
    # browsers reconnect during Home Assistant startup.
    await _register_frontend(hass)

    # Sensor remains the HAL platform. Switch is additive and serves PAL groups.
    await hass.config_entries.async_forward_entry_setups(
        entry, _platforms_for_entry(entry)
    )

    if app_type == "health_assistant_link":
        _repair_health_device_ownership(hass, entry.entry_id)

    if entry.data.get("app_type") == "phone_assistant_link":
        from .phone_assistant import async_setup_pal_services

        async_setup_pal_services(hass)

    _setup_webhook(hass)
    return True


async def _register_frontend(hass: HomeAssistant) -> None:
    """Serve and auto-load the built-in Lovelace cards (no HACS resource needed).

    The static route and extra-JS URL cover the current process. A persistent
    Lovelace module resource is also maintained so reconnecting dashboards know
    about the custom elements during their initial bootstrap after an HA restart.
    Registration remains best-effort: cards must never block integration setup.
    """
    data = hass.data.setdefault(DOMAIN, {})
    if data.get("frontend_registered"):
        return
    try:
        card_file = os.path.join(
            os.path.dirname(__file__), "cards", "health-bridge-cards.js"
        )
        # no-store view (never cached) — edits always load on a normal refresh.
        hass.http.register_view(HealthBridgeCardView(card_file))
        # A version token is still handy for the log/URL; caching is off anyway.
        try:
            token = f"{CARD_VERSION}.{int(os.path.getmtime(card_file))}"
        except OSError:
            token = CARD_VERSION
        resource_url = f"{_CARD_URL}?v={token}"
        # Prefer the storage-backed Lovelace resource: the frontend loads it
        # AFTER its own bootstrap, once the scoped custom-element registry has
        # been installed, so the cards register where Lovelace reads them.
        # add_extra_js_url injects an import into index.html that evaluates
        # DURING bootstrap and can win the race against app.*.js, defining the
        # elements in a registry the frontend later discards. Only fall back to
        # extra-JS when there is no storage resource to carry the cards (YAML
        # mode); the card bundle also self-heals via a registry-swap guard.
        persisted = await _upsert_lovelace_resource(hass, resource_url)
        if not persisted:
            frontend.add_extra_js_url(hass, resource_url)
        data["frontend_registered"] = True
        _LOGGER.info(
            "Health Bridge: registered built-in dashboard cards v%s", CARD_VERSION
        )
    except Exception as exc:  # cards are non-critical; never block setup
        _LOGGER.warning(
            "Health Bridge: could not register dashboard cards: %s", exc, exc_info=True
        )


async def _upsert_lovelace_resource(
    hass: HomeAssistant, resource_url: str
) -> bool:
    """Persist the cards module in Lovelace's resource collection.

    A storage-backed Lovelace resource is present in the next bootstrap payload
    and is loaded by the frontend AFTER it has installed the scoped
    custom-element registry, so the cards register where Lovelace reads them.
    Returns True when such a resource is in place (matched, updated, or
    created); False when the resource collection is unavailable or not
    storage-backed (YAML mode), in which case the caller keeps the
    process-local extra-JS fallback.
    """
    lovelace_data = hass.data.get("lovelace")
    resources = getattr(lovelace_data, "resources", None)
    if resources is None and isinstance(lovelace_data, dict):
        resources = lovelace_data.get("resources")
    if resources is None:
        _LOGGER.debug(
            "Health Bridge: Lovelace resources unavailable; using extra-JS fallback"
        )
        return False

    if not getattr(resources, "loaded", False):
        await resources.async_load()

    for item in resources.async_items():
        existing_url = item.get("url", "")
        if not existing_url.startswith(_CARD_URL):
            continue
        if existing_url != resource_url:
            update_item = getattr(resources, "async_update_item", None)
            if update_item is not None:
                await update_item(
                    item["id"],
                    {"res_type": "module", "url": resource_url},
                )
                _LOGGER.info(
                    "Health Bridge: updated persistent dashboard resource to %s",
                    resource_url,
                )
        return True

    create_item = getattr(resources, "async_create_item", None)
    if create_item is None:
        _LOGGER.debug(
            "Health Bridge: dashboard resources are not storage-backed; using extra-JS fallback"
        )
        return False

    await create_item({"res_type": "module", "url": resource_url})
    _LOGGER.info(
        "Health Bridge: added persistent dashboard resource %s", resource_url
    )
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    if entry.data.get("app_type") == "sleep_estimate":
        from .sleep_estimate_ha import async_unload_sleep_entry

        return await async_unload_sleep_entry(hass, entry, _SLEEP_PLATFORMS)
    # Unload the platform we forwarded in setup — without this, reloading the
    # entry forwards Platform.SENSOR a second time and HA raises
    # "Config entry ... has already been set up!".
    unload_ok = await hass.config_entries.async_unload_platforms(
        entry, _platforms_for_entry(entry)
    )

    if unload_ok:
        domain_data = hass.data.get(DOMAIN, {})
        is_pal_entry = entry.data.get("app_type") == "phone_assistant_link"

        if is_pal_entry:
            from .phone_assistant import async_unload_pal_services

            async_unload_pal_services(hass)

        entry_tokens = domain_data.setdefault("entry_tokens", {})
        entry_tokens.pop(entry.entry_id, None)
        app_type = entry.data.get("app_type", "health_assistant_link")
        entry_ids = domain_data.setdefault("entry_ids", {})
        if entry_ids.get(app_type) == entry.entry_id:
            entry_ids.pop(app_type, None)
        if (
            app_type == "health_assistant_link"
            and domain_data.get("entry_id") == entry.entry_id
        ):
            domain_data.pop("entry_id", None)

        # Keep the shared webhook alive while the other app entry is loaded.
        if not entry_tokens and domain_data.get("webhook_registered"):
            try:
                webhook.async_unregister(hass, "health_bridge")
            except (ValueError, KeyError):
                pass
            domain_data["webhook_registered"] = False

        # Drop only the callbacks owned by this entry. The other Assistant Link
        # app must continue working when one entry is reloaded or removed.
        owned_keys = (
            (
                "pal_policies",
                "ensure_pal_switch",
                "remove_missing_pal_switches",
                "ensure_pal_number",
                "remove_missing_pal_numbers",
                "ensure_pal_binary_sensor",
                "remove_missing_pal_binary_sensors",
                "ensure_pal_status_sensor",
                "remove_missing_pal_status_sensors",
                "pal_push_relay",
            )
            if is_pal_entry
            else (
                "add_sensor",
                "update_sensor",
                "entity_objs",
                "entities",
            )
        )
        for key in owned_keys:
            domain_data.pop(key, None)

        if not entry_tokens:
            domain_data.pop("token", None)

    return unload_ok


async def async_remove_config_entry_device(
    hass: HomeAssistant, config_entry: ConfigEntry, device_entry: dr.DeviceEntry
) -> bool:
    """Allow a Health Bridge device to be removed from the device page."""
    return await async_delete_device_for_entry(hass, config_entry, device_entry.id)


# --- Webhook ------------------------------------------------------------------

def _setup_webhook(hass: HomeAssistant) -> None:
    if hass.data.get(DOMAIN, {}).get("webhook_registered"):
        return

    async def handle_webhook(hass: HomeAssistant, webhook_id: str, request):
        try:
            data = await request.json()
        except Exception as exc:
            _LOGGER.error("Health Bridge: Webhook JSON parse error: %s", exc, exc_info=True)
            return None
        if not isinstance(data, dict):
            return web.json_response(
                {"ok": False, "error": "invalid_payload"}, status=400
            )

        domain_data = hass.data.get(DOMAIN, {})
        received_token = data.get("token")
        user_id = data.get("user_id", "unknown")

        # Normalize: an accidental trailing space (in the app field OR the
        # integration config) must not silently reject every sync.
        received_norm = received_token.strip() if isinstance(received_token, str) else ""
        request_type = data.get("request_type") or "live"
        required_app_type = (
            "phone_assistant_link"
            if request_type == "phone_assistant_link"
            else "health_assistant_link"
        )
        configured_tokens = domain_data.get("entry_tokens", {})
        accepted_tokens = {
            item.get("token", "").strip()
            for item in configured_tokens.values()
            if item.get("app_type", "health_assistant_link") == required_app_type
            and isinstance(item.get("token"), str)
        }
        # Preserve the legacy single-entry/YAML path.
        if not configured_tokens:
            legacy_token = domain_data.get("token")
            if isinstance(legacy_token, str):
                accepted_tokens.add(legacy_token.strip())

        # Authenticate BEFORE touching any state. Reject if no token is
        # configured (can't authenticate) or the token doesn't match, and
        # return HTTP 401 so the client sees a real failure instead of a 200.
        authenticated = bool(received_norm) and any(
            hmac.compare_digest(received_norm, candidate)
            for candidate in accepted_tokens
        )
        if not authenticated:
            remote = request.remote or "unknown"
            now = time.monotonic()
            failures = domain_data.setdefault("auth_failures", {})
            window_started, count = failures.get(remote, (now, 0))
            if now - window_started >= _AUTH_FAILURE_WINDOW_SECONDS:
                window_started, count = now, 0
            count += 1
            failures[remote] = (window_started, count)
            # Bound this process-local cache even under distributed probing.
            if len(failures) > 1024:
                cutoff = now - _AUTH_FAILURE_WINDOW_SECONDS
                for address, (started, _) in list(failures.items()):
                    if started < cutoff:
                        failures.pop(address, None)
            rate_limited = count > _AUTH_FAILURE_LIMIT
            # Privacy-safe diagnostics (never log the secret itself):
            #  stored_present=False -> integration didn't load a token at setup
            #  differing lengths    -> whitespace/typo in one side
            if not rate_limited:
                _LOGGER.warning(
                    "Health Bridge: rejecting payload — token mismatch "
                    "(stored_present=%s stored_len=%d received_len=%d)",
                    bool(accepted_tokens),
                    max((len(token) for token in accepted_tokens), default=0),
                    len(received_norm),
                )
            return web.Response(
                status=429 if rate_limited else 401,
                text="too many authentication failures" if rate_limited else "invalid token",
            )

        # A successful request clears stale failures for that source.
        domain_data.get("auth_failures", {}).pop(request.remote or "unknown", None)

        if request_type == "phone_assistant_link":
            # PAL is an additive protocol on the shared authenticated webhook.
            # HAL live/backfill requests continue below without any changes.
            from .phone_assistant import async_handle_phone_assistant_request

            pal_response = await async_handle_phone_assistant_request(hass, data, user_id)
            if getattr(pal_response, "status", 500) < 300:
                try:
                    from .sleep_estimate_ha import async_feed_phone

                    async_feed_phone(hass, user_id)
                except Exception:
                    _LOGGER.exception("Health Bridge: sleep estimate phone feed failed")
            return pal_response

        if request_type == "backfill":
            return await _handle_backfill_webhook(hass, data, user_id)
        if request_type != "live":
            return web.json_response(
                {"ok": False, "error": "unsupported_request_type"}, status=422
            )

        health_data = data.get("data", {}) or {}
        if not isinstance(health_data, dict):
            return web.json_response(
                {"ok": False, "error": "invalid_health_data"}, status=422
            )

        # New clients require a request-matched acknowledgement. Legacy live
        # payloads remain supported, but an explicitly versioned request must
        # provide valid metadata so a generic HTTP 2xx can never be mistaken
        # for an applied sync.
        request_id = data.get("request_id")
        protocol_version = data.get("protocol_version")
        explicit_live_ack = request_id is not None or protocol_version is not None
        if explicit_live_ack:
            if protocol_version != _LIVE_PROTOCOL_VERSION:
                return web.json_response(
                    {"ok": False, "error": "unsupported_live_protocol"}, status=422
                )
            if not isinstance(request_id, str) or not _LIVE_REQUEST_ID_RE.fullmatch(request_id):
                return web.json_response(
                    {"ok": False, "error": "invalid_request_id"}, status=422
                )

        if "test_connection" in health_data:
            persistent_notification.async_create(
                hass,
                "Health Bridge connection successful!",
                title="Health Bridge",
                notification_id="health_bridge_test_success",
            )
            return web.json_response(
                {
                    "ok": True,
                    "integration_version": hass.data.get(DOMAIN, {}).get("integration_version"),
                    "backfill_protocol": BACKFILL_PROTOCOL_VERSION,
                    "backfill_ack": "committed",
                    "statistics_policy": "history_only",
                }
            )

        if not health_data:
            _LOGGER.debug("Health Bridge: Webhook had no health data")
            return web.json_response(
                {"ok": False, "error": "empty_health_data"}, status=422
            )

        # Ensure device exists
        device_registry = dr.async_get(hass)
        device = device_registry.async_get_or_create(
            config_entry_id=_entry_id_for_app(hass, "health_assistant_link"),
            identifiers={(DOMAIN, f"health_bridge_{user_id}")},
            name=f"Health Bridge ({user_id})",
            manufacturer="Health Bridge",
            model="Health Tracker",
            sw_version="1.0",
        )

        # Callbacks from the sensor platform (sensor.py)
        add_sensor = hass.data.get(DOMAIN, {}).get("add_sensor")
        update_sensor = hass.data.get(DOMAIN, {}).get("update_sensor")
        if not add_sensor:
            _LOGGER.warning("Health Bridge: sensor platform not ready (no add_sensor); dropping payload")
            return web.json_response(
                {"ok": False, "error": "sensor_platform_not_ready"}, status=503
            )

        entity_registry = er.async_get(hass)
        user_entities = hass.data[DOMAIN]["entities"].setdefault(user_id, {})

        # Medications (iOS 26+) arrive as an array of per-medication dicts — not
        # {timestamp, value} datapoints — so handle them before the generic loop.
        # One TEXT sensor per medication: state = pending/partial/taken, and every
        # other field (taken, scheduled, dose_taken, unit, summary…) as attributes.
        health_data = dict(health_data)
        received_entities = len(health_data)
        applied_entities = 0
        skipped_entities = 0
        medications = health_data.pop("medications", None)
        if isinstance(medications, list):
            for med in medications:
                if not isinstance(med, dict):
                    continue
                med_id = med.get("id")
                state = med.get("state")
                if not med_id or state is None:
                    continue

                metric_name = f"medication_{med_id}"
                med_attrs = {k: v for k, v in med.items() if k not in ("id", "state")}
                display = med.get("name") or str(med_id).replace("_", " ").title()

                unique_id = f"{DOMAIN}_{metric_name}_{user_id}"
                suggested_object_id = f"{metric_name}_{user_id}"
                entity_id = f"sensor.{suggested_object_id}"

                entry = entity_registry.async_get(entity_id)
                if entry is None:
                    entry = entity_registry.async_get_or_create(
                        domain="sensor",
                        platform=DOMAIN,
                        unique_id=unique_id,
                        suggested_object_id=suggested_object_id,
                        device_id=device.id,
                        original_name=f"Medication: {display} ({user_id})",
                    )

                if metric_name not in user_entities:
                    # Empty attrs => plain text sensor (no device_class/state_class/unit).
                    add_sensor(user_id, metric_name, {}, state, None, med_attrs)
                    user_entities[metric_name] = entry.entity_id
                    applied_entities += 1
                elif update_sensor:
                    update_sensor(user_id, metric_name, state, None, med_attrs)
                    applied_entities += 1
                else:
                    skipped_entities += 1
        elif medications is not None:
            skipped_entities += 1

        # Device category: iPhone / Apple Watch battery sensors and the iPhone
        # device tracker. Sent on its own, so it answers without moving
        # Last Sync Time (that marks health data, not a plug-in event).
        device_status = health_data.pop("device_status", None)
        if isinstance(device_status, dict):
            dev_applied, dev_skipped, dev_history = _apply_device_status(
                hass, user_id, device_status, device,
                add_sensor, update_sensor, user_entities,
            )
            applied_entities += dev_applied
            skipped_entities += dev_skipped
            history_committed = None
            if _device_status_has_history(device_status):
                history_committed = await _async_commit_device_history(
                    hass, device_status, dev_history
                )
            if not health_data and medications is None:
                response = {
                    "ok": dev_applied > 0,
                    "applied": dev_applied > 0,
                    "integration_version": hass.data.get(DOMAIN, {}).get("integration_version"),
                    "request_type": "device_status",
                    "updated_entities": dev_applied,
                    "skipped_entities": dev_skipped,
                }
                if history_committed is not None:
                    response["history_committed"] = history_committed
                return web.json_response(
                    response,
                    status=200 if dev_applied > 0 else 422,
                )
        elif device_status is not None:
            skipped_entities += 1

        workout_datapoints: list | None = None
        sleep_inputs: dict[str, float] = {}
        for metric_name, datapoints in health_data.items():
            if not datapoints:
                skipped_entities += 1
                continue

            # Workouts arrive as an array sorted oldest→newest. The last one sets
            # the sensor's current state (a human-readable composite); every field
            # is kept as an attribute so automations/cards read clean values. The
            # whole array is logged (one logbook entry per new workout) after the
            # loop, so two workouts synced together each get their own entry.
            extra_attrs = None
            if metric_name == "last_apple_workout":
                workout_datapoints = list(datapoints)
                payload = datapoints[-1] or {}
                latest_value = _compose_workout_state(payload)
                latest_timestamp = payload.get("last_synced") or payload.get("end_time")
                extra_attrs = dict(payload)
            else:
                latest_value = datapoints[-1].get("value")
                latest_timestamp = datapoints[-1].get("timestamp")
                # Activity Rings carry their daily goal + percent-complete alongside
                # the completed value; surface both as state attributes.
                if metric_name in _ACTIVITY_RING_METRICS:
                    ring_dp = datapoints[-1]
                    ring_attrs = {}
                    if ring_dp.get("goal") is not None:
                        ring_attrs["goal"] = ring_dp.get("goal")
                    if ring_dp.get("percent") is not None:
                        ring_attrs["percent"] = ring_dp.get("percent")
                    if ring_attrs:
                        extra_attrs = ring_attrs

            if latest_value is None:
                skipped_entities += 1
                continue

            # Normalize to the sensor's native scale (percent 0..1 -> 0..100 and
            # clamp; sleep seconds -> hours). The same helper feeds the history
            # back-fill below so current value and history stay on one scale.
            latest_value = _normalize_metric_value(metric_name, latest_value)
            if metric_name in _SLEEP_INPUT_METRICS:
                sleep_inputs[metric_name] = latest_value

            # Attributes from const map; ensure native unit key present if legacy key used
            attrs = METRIC_ATTRIBUTES_MAP.get(metric_name, {}).copy()
            if "native_unit_of_measurement" not in attrs and "unit_of_measurement" in attrs:
                attrs["native_unit_of_measurement"] = attrs["unit_of_measurement"]

            unique_id = f"{DOMAIN}_{metric_name}_{user_id}"
            suggested_object_id = f"{metric_name}_{user_id}"
            entity_id = f"sensor.{suggested_object_id}"

            # --- Ensure the registry entry exists
            entry = entity_registry.async_get(entity_id)
            if entry is None:
                entry = entity_registry.async_get_or_create(
                    domain="sensor",
                    platform=DOMAIN,
                    unique_id=unique_id,
                    suggested_object_id=suggested_object_id,
                    device_id=device.id,
                    original_name=f"{_DISPLAY_NAME_OVERRIDES.get(metric_name, metric_name.replace('_', ' ').title())} ({user_id})",
                )

            # --- Ensure runtime entity exists and update
            if metric_name not in user_entities:
                # Create runtime entity via sensor platform
                add_sensor(
                    user_id,
                    metric_name,
                    attrs,
                    latest_value,
                    latest_timestamp,
                    extra_attrs,
                )
                user_entities[metric_name] = entry.entity_id
                applied_entities += 1
            else:
                if update_sensor:
                    update_sensor(
                        user_id,
                        metric_name,
                        latest_value,
                        latest_timestamp,
                        extra_attrs,
                    )
                    applied_entities += 1
                else:
                    skipped_entities += 1

        # Fire one native logbook entry per new workout the live sync delivered.
        if workout_datapoints:
            entity_id = f"sensor.last_apple_workout_{user_id}"
            await _async_log_new_workouts(hass, entity_id, workout_datapoints)

        if applied_entities == 0:
            _LOGGER.warning(
                "Health Bridge: live request %s applied no entities (received=%d skipped=%d)",
                request_id or "legacy", received_entities, skipped_entities,
            )
            return web.json_response(
                {
                    "ok": False,
                    "applied": False,
                    "error": "no_entities_applied",
                    "request_type": "live",
                    "protocol_version": _LIVE_PROTOCOL_VERSION,
                    "request_id": request_id,
                    "received_entities": received_entities,
                    "updated_entities": 0,
                    "skipped_entities": skipped_entities,
                },
                status=422,
            )

        # This is a commit marker, not an attempt marker: move it only after at
        # least one runtime entity accepted a value.
        last_sync_updated = _update_last_sync_time_entity(hass, user_id=user_id)
        try:
            from .sleep_estimate_ha import async_feed_live

            async_feed_live(hass, user_id, sleep_inputs)
        except Exception:
            _LOGGER.exception("Health Bridge: sleep estimate live feed failed")
        return web.json_response(
            {
                "ok": True,
                "applied": True,
                "integration_version": hass.data.get(DOMAIN, {}).get("integration_version"),
                "request_type": "live",
                "protocol_version": _LIVE_PROTOCOL_VERSION,
                "request_id": request_id,
                "received_entities": received_entities,
                "updated_entities": applied_entities,
                "skipped_entities": skipped_entities,
                "last_sync_updated": last_sync_updated,
            }
        )

    webhook.async_register(hass, DOMAIN, "Health Bridge", "health_bridge", handle_webhook)
    hass.data.setdefault(DOMAIN, {})
    hass.data[DOMAIN]["webhook_registered"] = True
    _LOGGER.info("Health Bridge webhook registered")


# --- Helpers ------------------------------------------------------------------

def _compose_workout_state(payload: dict) -> str | None:
    """Build the workout sensor's state: '<Type> · <duration> · <distance?> ·
    <energy?> · <avg HR?>'. Optional fields are included only when present, so
    it degrades gracefully across every workout type (a strength session simply
    has no distance). Returns None if there's no workout type to key on."""
    workout_type = payload.get("workout_type")
    if not workout_type:
        return None

    parts: list[str] = [str(workout_type)]

    duration = payload.get("duration_min")
    if duration is not None:
        parts.append(f"{int(round(float(duration)))} min")

    distance_km = payload.get("distance_km")
    if distance_km:
        parts.append(f"{distance_km} km")

    energy = payload.get("active_energy_kcal")
    if energy:
        parts.append(f"{int(round(float(energy)))} kcal")

    avg_hr = payload.get("average_heart_rate_bpm")
    if avg_hr:
        parts.append(f"{int(round(float(avg_hr)))} bpm")

    return " · ".join(parts)


async def async_delete_device_for_entry(
    hass: HomeAssistant, config_entry: ConfigEntry, device_id: str
) -> bool:
    """Delete a Health Bridge device and clean up its entities/runtime state."""
    device_registry = dr.async_get(hass)
    entity_registry = er.async_get(hass)

    device = device_registry.async_get(device_id)
    if device is None:
        return False

    user_id = _get_user_id_from_device(device)

    for entity_entry in list(er.async_entries_for_device(entity_registry, device_id)):
        hass.states.async_remove(entity_entry.entity_id)
        entity_registry.async_remove(entity_entry.entity_id)

    device_registry.async_remove_device(device_id)

    domain_data = hass.data.get(DOMAIN, {})
    if user_id is not None:
        domain_data.get("entities", {}).pop(user_id, None)
        domain_data.get("entity_objs", {}).pop(user_id, None)

    return True


def _get_user_id_from_device(device: dr.DeviceEntry) -> str | None:
    """Extract the Health Bridge user id from a device registry entry."""
    for domain, identifier in device.identifiers:
        if domain == DOMAIN and identifier.startswith("health_bridge_"):
            return identifier.removeprefix("health_bridge_")
    return None

def _update_last_sync_time_entity(hass: HomeAssistant, user_id: str) -> bool:
    """Create/update per-user last_sync_time entity, but only if ≥10s since last update."""
    try:
        metric_name = "last_sync_time"
        unique_id = f"{DOMAIN}_{metric_name}_{user_id}"
        suggested_object_id = f"{metric_name}_{user_id}"
        entity_id = f"sensor.{suggested_object_id}"

        # --- Smoothing: skip if last update was < threshold ago
        prev_state = hass.states.get(entity_id)
        now = datetime.now(timezone.utc)
        if prev_state is not None:
            last_updated = prev_state.last_updated
            # Ensure tz-aware for subtraction
            if last_updated.tzinfo is None:
                last_updated = last_updated.replace(tzinfo=timezone.utc)
            elapsed = (now - last_updated).total_seconds()
            if elapsed < _LAST_SYNC_MIN_INTERVAL_SECONDS:
                _LOGGER.debug(
                    "Health Bridge: Skipping last_sync_time update for %s (%.2fs < %ds)",
                    user_id, elapsed, _LAST_SYNC_MIN_INTERVAL_SECONDS
                )
                return False

        # We’re past the smoothing window (or no previous state) — proceed.
        ent_reg = er.async_get(hass)
        dev_reg = dr.async_get(hass)

        # Ensure device exists
        device = dev_reg.async_get_or_create(
            config_entry_id=_entry_id_for_app(hass, "health_assistant_link"),
            identifiers={(DOMAIN, f"health_bridge_{user_id}")},
            name=f"Health Bridge ({user_id})",
            manufacturer="Health Bridge",
            model="Health Tracker",
            sw_version="1.0",
        )

        # Ensure registry entry exists
        if ent_reg.async_get(entity_id) is None:
            ent_reg.async_get_or_create(
                domain="sensor",
                platform=DOMAIN,
                unique_id=unique_id,
                suggested_object_id=suggested_object_id,
                device_id=device.id,
                original_name=f"{_DISPLAY_NAME_OVERRIDES.get(metric_name, 'Last Sync Time')} ({user_id})",
            )

        # Route through the sensor platform so last_sync_time is a real,
        # restorable entity (survives Core restarts) — not a bare state write,
        # which would leave no live entity object after startup.
        domain_data = hass.data.get(DOMAIN, {})
        add_sensor = domain_data.get("add_sensor")
        update_sensor = domain_data.get("update_sensor")
        user_entities = domain_data.setdefault("entities", {}).setdefault(user_id, {})
        attrs = METRIC_ATTRIBUTES_MAP.get(metric_name, {}).copy()

        if metric_name in user_entities:
            if update_sensor:
                update_sensor(user_id, metric_name, now)
                return True
        elif add_sensor:
            add_sensor(user_id, metric_name, attrs, now)
            user_entities[metric_name] = entity_id
            return True
        return False
    except Exception as exc:
        _LOGGER.error(
            "Health Bridge: Failed to update last_sync_time for %s: %s",
            user_id, exc, exc_info=True
        )
        return False
