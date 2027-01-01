"""Constants for Storage Manager."""

from __future__ import annotations

from enum import StrEnum
from typing import Any, Final

DOMAIN: Final = "storage_manager"
NAME: Final = "Storage Manager"
VERSION: Final = "2.2.0"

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

# the small schedule (small_backups.py): hours between two, copies kept
SMALL_EVERY: Final = (1, 2, 3, 4, 6, 8, 12)
SMALL_KEEP_MIN: Final = 2
SMALL_KEEP_MAX: Final = 48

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
# the standard although a rule per device or integration reaches the entity
TIER_STANDARD: Final = "standard"
# a tier can also be any whole number of days, up to this many
KEEP_DAYS_MAX: Final = 3650
# what a rule cuts for the first time, or no longer keeps longer, waits this long
NOTICE_SECONDS: Final = 24 * 3600
# more days than this can be longer than the standard (keep_longer.py)
SHORT_DAYS_MAX: Final = 7
# the recorder's own default when purge_keep_days is not set
HA_DEFAULT_KEEP_DAYS: Final = 10
# what the action set_retention offers (a rule opt-out is set in the panel)
ACTION_TIERS: Final = (TIER_DEFAULT, *RETENTION_TIERS)


def tier_days(tier: Any) -> int | None:
    """Days of history a tier keeps ("drop": 0); None when it names no time of its own."""
    if tier == TIER_DROP:
        return 0
    # only the one way to write a number: "030" or "٣" would be a second key for the same time
    if not isinstance(tier, str) or not (tier.isascii() and tier.isdigit()) or tier[0] == "0":
        return None
    return int(tier) if len(tier) <= 4 and int(tier) <= KEEP_DAYS_MAX else None


def long_days(tier: Any) -> int:
    """Days of a tier that can be longer than the standard (0: a short one, or none)."""
    days = tier_days(tier) or 0
    return days if days > SHORT_DAYS_MAX else 0


def is_tier(tier: Any) -> bool:
    """Whether an entity can have this tier."""
    return tier in (TIER_DEFAULT, TIER_STANDARD) or tier_days(tier) is not None


def is_rule_tier(tier: Any) -> bool:
    """Whether a rule for a group of entities can have this tier."""
    return tier == TIER_EXCLUDED or tier_days(tier) is not None


# Samples for the growth forecast
SAMPLE_INTERVAL_MIN: Final = 60
SAMPLE_MAX_AGE_DAYS: Final = 30
FORECAST_WINDOW_DAYS: Final = 7
FORECAST_MIN_SPAN_HOURS: Final = 12

HISTORY_MAX: Final = 150

# Backup agents that store on the Home Assistant data disk
LOCAL_BACKUP_AGENTS: Final = ("backup.local", "hassio.local")

# Repair issue ids
ISSUE_LOW_SPACE: Final = "low_space"
ISSUE_FORECAST: Final = "disk_full_forecast"
ISSUE_RESTART: Final = "restart_required"
ISSUE_PACKAGES: Final = "packages_missing"
PACKAGES_DOCS: Final = (
    "https://github.com/johnnyh1975/ha_storage-manager/blob/main/docs/configuration.md"
    "#set-up-packages"
)
ISSUE_HEAVY_WRITERS: Final = "heavy_writers"
ISSUE_PURGE_STUCK: Final = "purge_stuck"
ISSUE_DATABASE_DAMAGED: Final = "database_damaged"
ISSUE_SCHEMA: Final = "schema_unknown"
ISSUE_FILE_EDITED: Final = "package_file_edited"
ISSUE_NOT_TAKEN_OVER: Final = "settings_not_taken_over"
ISSUE_THINNING: Final = "nightly_thinning"
ISSUE_USAGE_DROPPED: Final = "usage_dropped"
ISSUE_RULE_NOTICE: Final = "rule_notice"
ISSUE_KEEP_LAPSED: Final = "keep_lapsed"
ISSUE_STATISTICS_WAIT = "statistics_wait"
ISSUE_INFLUX: Final = "influx_failing"
ISSUE_ARCHIVE: Final = "influx_archive"
# one issue per watch: f"{ISSUE_POST_DISABLE}_{watch id}"
ISSUE_POST_DISABLE: Final = "post_disable"

PACKAGE_NAME: Final = "storage_manager"
PACKAGE_FILE: Final = "storage_manager.yaml"
# hass.data: the package file as Home Assistant started with it (kept across reloads)
PACKAGE_AT_START: Final = "storage_manager_package_at_start"
# the same, or what was written last when the file is gone
PACKAGE_DAYS_OURS: Final = "storage_manager_package_days_ours"
PACKAGE_EXPECTED: Final = "storage_manager_package_expected"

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

# start of the row that carries a meter's total on when its old hours go (1 Jan
# 1971 UTC). Home Assistant counts the first hour it finds as use from 0; this
# row takes that place, far from every period anyone looks at
CARRY_TS = 365 * 86400.0
