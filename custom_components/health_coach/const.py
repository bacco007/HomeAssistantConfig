"""Constants for the Health Coach integration."""

from __future__ import annotations

from typing import Final

DOMAIN: Final = "health_coach"

# Sensor mapping keys. In a config entry these are either top-level keys of
# ``data`` (the first setup) or the dict ``options["sensors"]`` (after the
# sensors were changed in the options flow, which replaces the whole mapping).
CONF_SLEEP: Final = "sleep_duration"
CONF_DEEP: Final = "deep_sleep"
CONF_REM: Final = "rem_sleep"
CONF_RHR: Final = "resting_heart_rate"
CONF_HRV: Final = "heart_rate_variability"
CONF_SPO2: Final = "blood_oxygen"
CONF_WEIGHT: Final = "weight"
CONF_BODY_FAT: Final = "body_fat"
CONF_LEAN: Final = "lean_body_mass"
CONF_EXERCISE: Final = "exercise_minutes"
CONF_STEPS: Final = "steps"
CONF_DISTANCE: Final = "distance"
CONF_FLIGHTS: Final = "flights_climbed"
CONF_ACTIVE_ENERGY: Final = "active_energy"
CONF_SYSTOLIC: Final = "systolic_blood_pressure"
CONF_DIASTOLIC: Final = "diastolic_blood_pressure"
# Shown on the Health Coach page only; the reports do not use them.
CONF_AWAKE: Final = "awake"
CONF_CORE: Final = "core_sleep"
CONF_RESPIRATORY: Final = "respiratory_rate"
CONF_HEART_RATE: Final = "heart_rate"
CONF_WALKING_HR: Final = "walking_heart_rate"
CONF_VO2: Final = "vo2_max"
CONF_SCALE: Final = "scale_weight"

SENSOR_KEYS: Final = (
    CONF_SLEEP,
    CONF_DEEP,
    CONF_REM,
    CONF_RHR,
    CONF_HRV,
    CONF_SPO2,
    CONF_WEIGHT,
    CONF_BODY_FAT,
    CONF_LEAN,
    CONF_EXERCISE,
    CONF_STEPS,
    CONF_DISTANCE,
    CONF_FLIGHTS,
    CONF_ACTIVE_ENERGY,
    CONF_SYSTOLIC,
    CONF_DIASTOLIC,
    CONF_AWAKE,
    CONF_CORE,
    CONF_RESPIRATORY,
    CONF_HEART_RATE,
    CONF_WALKING_HR,
    CONF_VO2,
    CONF_SCALE,
)

# Added in 0.7.0 and filled in once from the same device on upgrade.
PAGE_ONLY_KEYS: Final = (
    CONF_AWAKE,
    CONF_CORE,
    CONF_RESPIRATORY,
    CONF_HEART_RATE,
    CONF_WALKING_HR,
    CONF_VO2,
)

# Options key that holds the full sensor mapping once it was edited.
CONF_SENSORS: Final = "sensors"

# Delivery settings.
CONF_AI_TASK: Final = "ai_task_entity"  # optional: without it reports are rule based
CONF_HEIGHT: Final = "height_cm"
CONF_NOTIFY_ACTION: Final = "notify_action"
CONF_NOTIFICATION_URL: Final = "notification_url"
CONF_SEND_NOTIFICATION: Final = "send_notification"
CONF_NOTIFICATION_STYLE: Final = "notification_style"
STYLE_AUTO: Final = "auto"  # short for the phone app, full for everything else
STYLE_SUMMARY: Final = "summary"
STYLE_FULL: Final = "full"
NOTIFICATION_STYLES: Final = (STYLE_AUTO, STYLE_SUMMARY, STYLE_FULL)

# Report schedules.
CONF_SLEEP_ENABLED: Final = "sleep_enabled"
CONF_SLEEP_WINDOW_START: Final = "sleep_window_start"
CONF_SLEEP_FALLBACK_TIME: Final = "sleep_fallback_time"
CONF_SLEEP_DELAY: Final = "sleep_delay_minutes"
CONF_DAY_ENABLED: Final = "day_enabled"
CONF_DAY_TIME: Final = "day_time"
CONF_WEEKLY_ENABLED: Final = "weekly_enabled"
CONF_WEEKLY_DAY: Final = "weekly_day"
CONF_WEEKLY_TIME: Final = "weekly_time"

# Config entry version 1 had a single "daily" review.
LEGACY_DAILY_ENABLED: Final = "daily_enabled"
LEGACY_DAILY_TIME: Final = "daily_time"

DEFAULT_HEIGHT_CM: Final = 170
DEFAULT_SLEEP_WINDOW_START: Final = "05:00:00"
DEFAULT_SLEEP_FALLBACK_TIME: Final = "10:00:00"
DEFAULT_SLEEP_DELAY: Final = 10
DEFAULT_DAY_TIME: Final = "21:30:00"
DEFAULT_WEEKLY_DAY: Final = "sun"
DEFAULT_WEEKLY_TIME: Final = "18:00:00"
WEEKDAYS: Final = ("mon", "tue", "wed", "thu", "fri", "sat", "sun")

BASELINE_DAYS: Final = 7

# Service.
SERVICE_GENERATE_REVIEW: Final = "generate_review"
ATTR_KIND: Final = "kind"
ATTR_NOTIFY: Final = "notify"
ATTR_DRY_RUN: Final = "dry_run"
ATTR_CONFIG_ENTRY_ID: Final = "config_entry_id"

# Event fired after every generated report.
EVENT_REVIEW: Final = "health_coach_review"

# Dispatcher signal prefix (suffix: config entry id).
SIGNAL_REVIEW_UPDATED: Final = f"{DOMAIN}_review_updated_"

CONF_PAGE: Final = "page"
PAGE_ADMIN: Final = "admin"
PAGE_EVERYONE: Final = "everyone"
PAGE_OFF: Final = "off"
PAGE_CHOICES: Final = (PAGE_ADMIN, PAGE_EVERYONE, PAGE_OFF)

STORAGE_VERSION: Final = 1
