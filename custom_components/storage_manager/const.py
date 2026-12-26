"""Constants for Storage Manager."""

from __future__ import annotations

from enum import StrEnum
from typing import Any, Final

DOMAIN: Final = "storage_manager"
NAME: Final = "Storage Manager"
VERSION: Final = "2.0.1"

STORAGE_KEY: Final = f"{DOMAIN}.data"
STORAGE_VERSION: Final = 1

PANEL_URL_PATH: Final = "storage-manager"
PANEL_COMPONENT: Final = "storage-manager-panel"
PANEL_ICON: Final = "mdi:harddisk"
PANEL_STATIC_URL: Final = f"/api/{DOMAIN}/static"
PANEL_JS: Final = "storage-manager-panel.js"

# Options
CONF_UPDATE_INTERVAL: Final = "update_interval"
CONF_LOW_SPACE_PERCENT: Final = "low_space_percent"
CONF_FORECAST_DAYS: Final = "forecast_warning_days"
CONF_BACKUP_ROTATION: Final = "backup_rotation"
CONF_KEEP_DAILY: Final = "keep_daily"
CONF_KEEP_WEEKLY: Final = "keep_weekly"
CONF_KEEP_MONTHLY: Final = "keep_monthly"
CONF_REQUIRE_OFFSITE: Final = "require_offsite"
CONF_ANALYSIS_HOUR: Final = "analysis_hour"
CONF_BACKUP_BEFORE_DELETE: Final = "backup_before_delete"
CONF_TARGETED_BACKUP: Final = "targeted_backup"
CONF_NIGHTLY_RUN: Final = "nightly_run"
# the rotation also thins out every night (2.0); off for an update from 1.x
# with the rotation on, until the person agrees (repair issue)
CONF_NIGHTLY_THINNING: Final = "nightly_thinning"
CONF_EXTRA_FOLDERS: Final = "extra_folders"
# notifications to phones and other notify services (notifications.py)
CONF_NOTIFY_SERVICES: Final = "notify_services"
CONF_NOTIFY_DISK: Final = "notify_disk"
CONF_NOTIFY_BACKUPS: Final = "notify_backups"
CONF_NOTIFY_DATABASE: Final = "notify_database"
# not stored: send a test notification once the options are saved
CONF_NOTIFY_TEST: Final = "notify_test"
EVENT_NIGHTLY_RUN: Final = "storage_manager_nightly_run"

DEFAULT_OPTIONS: Final[dict[str, Any]] = {
    CONF_UPDATE_INTERVAL: 15,
    CONF_LOW_SPACE_PERCENT: 15,
    CONF_FORECAST_DAYS: 14,
    CONF_BACKUP_ROTATION: False,
    CONF_KEEP_DAILY: 7,
    CONF_KEEP_WEEKLY: 4,
    CONF_KEEP_MONTHLY: 6,
    CONF_REQUIRE_OFFSITE: True,
    CONF_ANALYSIS_HOUR: 3,
    CONF_BACKUP_BEFORE_DELETE: True,
    CONF_TARGETED_BACKUP: True,
    CONF_NIGHTLY_RUN: True,
    CONF_EXTRA_FOLDERS: [],
    CONF_NOTIFY_SERVICES: [],
    CONF_NOTIFY_DISK: True,
    CONF_NOTIFY_BACKUPS: True,
    CONF_NOTIFY_DATABASE: True,
}


# Retention tiers. Value = keep_days passed to recorder.purge_entities.
# "drop" keeps nothing and runs hourly; numeric tiers run daily.
class Tier(StrEnum):
    """Retention tiers. Values are what actions, the panel and the store use."""

    DEFAULT = "default"
    WEEK = "7"
    THREE_DAYS = "3"
    DAY = "1"
    DROP = "drop"


TIER_DROP: Final = Tier.DROP
TIER_DEFAULT: Final = Tier.DEFAULT
RETENTION_TIERS: Final[dict[str, int]] = {
    Tier.DROP: 0,
    Tier.DAY: 1,
    Tier.THREE_DAYS: 3,
    Tier.WEEK: 7,
}
# a rule per device or integration that records nothing (the package file excludes its entities)
TIER_EXCLUDED: Final = "excluded"
# what a rule per device or integration may set
RULE_TIERS: Final = (*RETENTION_TIERS, TIER_EXCLUDED)
# the standard although a rule per device or integration reaches the entity
TIER_STANDARD: Final = "standard"
ALL_TIERS: Final = (TIER_DEFAULT, TIER_STANDARD, *RETENTION_TIERS)
# what the action set_retention offers (a rule opt-out is set in the panel)
ACTION_TIERS: Final = (TIER_DEFAULT, *RETENTION_TIERS)

# Samples for the growth forecast
SAMPLE_INTERVAL_MIN: Final = 60
SAMPLE_MAX_AGE_DAYS: Final = 30
FORECAST_WINDOW_DAYS: Final = 7
FORECAST_MIN_SPAN_HOURS: Final = 12

HISTORY_MAX: Final = 50

# Backup agents that store on the Home Assistant data disk
LOCAL_BACKUP_AGENTS: Final = ("backup.local", "hassio.local")

# Repair issue ids
ISSUE_LOW_SPACE: Final = "low_space"
ISSUE_FORECAST: Final = "disk_full_forecast"
ISSUE_RESTART: Final = "restart_required"
ISSUE_PACKAGES: Final = "packages_missing"
ISSUE_HEAVY_WRITERS: Final = "heavy_writers"
ISSUE_DATABASE_DAMAGED: Final = "database_damaged"
ISSUE_SCHEMA: Final = "schema_unknown"
ISSUE_THINNING: Final = "nightly_thinning"
ISSUE_USAGE_DROPPED: Final = "usage_dropped"
ISSUE_RULE_NOTICE: Final = "rule_notice"
# one issue per watch: f"{ISSUE_POST_DISABLE}_{watch id}"
ISSUE_POST_DISABLE: Final = "post_disable"

PACKAGE_NAME: Final = "storage_manager"
PACKAGE_FILE: Final = "storage_manager.yaml"
# hass.data: the package file as Home Assistant started with it (kept across reloads)
PACKAGE_AT_START: Final = "storage_manager_package_at_start"

SIGNAL_UPDATED: Final = f"{DOMAIN}_updated"

# where entities are used is read again after this many seconds
USAGE_MAX_AGE: Final = 600

# how long collected values are reused before they are read again (seconds)
BREAKDOWN_MAX_AGE: Final = 3600
ADDONS_MAX_AGE: Final = (
    600  # add-ons are started, stopped and installed more often than disks change
)
FILES_MAX_AGE: Final = 6 * 3600
BACKUPS_MAX_AGE: Final = 3600
ANALYSIS_MAX_AGE: Final = 26 * 3600
# after a stopped or failed analysis the scheduled start waits this long
# (a person can start one any time)
ANALYSIS_PAUSE_AFTER_STOP: Final = 24 * 3600
ANALYSIS_PAUSE_AFTER_FAILURE: Final = 3600
HEALTH_MAX_AGE: Final = 600
# a good schema check is reused this long; a failed one is repeated every time
SCHEMA_MAX_AGE: Final = 3600
STATISTICS_CHECK_MAX_AGE: Final = 6 * 3600
# event types the logbook shows: deleting them removes logbook entries
LOGBOOK_EVENT_TYPES: Final = frozenset(
    {
        "automation_triggered",
        "script_started",
        "logbook_entry",
        "call_service",
        "homeassistant_start",
        "homeassistant_stop",
    }
)
SYSTEM_LOG_EVENT: Final = "system_log_event"
SYSTEM_LOG_MIN_ROWS: Final = 10000

# an entity that recorded within this time is not offered as deleted (orphan):
# an integration retrying its setup has no entity, but is not gone
ORPHAN_QUIET_HOURS: Final = 24

# after Home Assistant has started, rules per device and integration wait
# this long: YAML helpers that read history may still be setting up
RULES_START_GRACE: Final = 600
