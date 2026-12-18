"""Constants for HA Housekeeper."""

from typing import Final

DOMAIN: Final = "ha_housekeeper"
NAME: Final = "HA Housekeeper"

PANEL_URL: Final = "ha-housekeeper"
PANEL_ELEMENT: Final = "ha-housekeeper-panel"
FRONTEND_URL: Final = "/ha_housekeeper/ha-housekeeper-panel.js"
CARDS_URL: Final = "/ha_housekeeper/ha-housekeeper-cards.js"
LOGO_URL: Final = "/ha_housekeeper/logo.png"
FONTS_URL: Final = "/ha_housekeeper/fonts"
I18N_URL: Final = "/ha_housekeeper/i18n"

STORAGE_KEY: Final = f"{DOMAIN}.observations"
IGNORED_STORAGE_KEY: Final = f"{DOMAIN}.ignored"
EXCEPTIONS_STORAGE_KEY: Final = f"{DOMAIN}.exceptions"
HISTORY_STORAGE_KEY: Final = f"{DOMAIN}.history"
PREFLIGHT_STORAGE_KEY: Final = (
    f"{DOMAIN}.preflight"  # removed feature: the file is deleted on start
)
POLICIES_STORAGE_KEY: Final = f"{DOMAIN}.policies"
REPLIES_STORAGE_KEY: Final = f"{DOMAIN}.replies"
ATTEST_STORAGE_KEY: Final = f"{DOMAIN}.attest"
EVENT_AI_CHANGE: Final = f"{DOMAIN}_ai_change"  # fired for every change made through AI access
EVENTS_STORAGE_KEY: Final = f"{DOMAIN}.events"
RUNS_STORAGE_KEY: Final = f"{DOMAIN}.runs"
CHANGES_STORAGE_KEY: Final = f"{DOMAIN}.config_changes"
MARKS_STORAGE_KEY: Final = f"{DOMAIN}.marks"
GOALS_STORAGE_KEY: Final = f"{DOMAIN}.goals"
CRITERIA_STORAGE_KEY: Final = f"{DOMAIN}.criteria"
COVERAGE_STORAGE_KEY: Final = f"{DOMAIN}.coverage"
REFACTOR_STORAGE_KEY: Final = f"{DOMAIN}.refactor"
PROTECTION_STORAGE_KEY: Final = f"{DOMAIN}.protection"
SIGNALS_STORAGE_KEY: Final = f"{DOMAIN}.signals"
ENTRY_STATES_STORAGE_KEY: Final = f"{DOMAIN}.entry_states"
AUTO_PAUSE_STORAGE_KEY: Final = f"{DOMAIN}.auto_pause"
REMINDERS_STORAGE_KEY: Final = f"{DOMAIN}.reminders"
NOTES_STORAGE_KEY: Final = f"{DOMAIN}.notes"
ACTIVITY_STORAGE_KEY: Final = f"{DOMAIN}.activity"
OFTEN_STORAGE_KEY: Final = f"{DOMAIN}.often"
BATTERY_STORAGE_KEY: Final = f"{DOMAIN}.batteries"
WINDOW_STORAGE_KEY: Final = f"{DOMAIN}.window"  # removed feature: the file is deleted on start
NOTIFY_STORAGE_KEY: Final = f"{DOMAIN}.notify"
HINTS_STORAGE_KEY: Final = f"{DOMAIN}.hints"
BACKUP_AUTO_STORAGE_KEY: Final = f"{DOMAIN}.backup_auto"
MCP_STORAGE_KEY: Final = f"{DOMAIN}.mcp"
STALE_STORAGE_KEY: Final = f"{DOMAIN}.stale"
MQTT_SILENT_STORAGE_KEY: Final = f"{DOMAIN}.mqtt_silent"
SCAN_HEALTH_STORAGE_KEY: Final = f"{DOMAIN}.scan_health"
MONITOR_STORAGE_KEY: Final = f"{DOMAIN}.monitor"
LOAD_STORAGE_KEY: Final = f"{DOMAIN}.load"
FIRST_SEEN_STORAGE_KEY: Final = f"{DOMAIN}.first_seen"
ACCESS_STATE_STORAGE_KEY: Final = f"{DOMAIN}.access_state"
WORK_STORAGE_KEY: Final = f"{DOMAIN}.work"
VISITS_STORAGE_KEY: Final = f"{DOMAIN}.visits"
FIRST_CLEANUP_STORAGE_KEY: Final = f"{DOMAIN}.first_cleanup"
WATCH_STORAGE_KEY: Final = f"{DOMAIN}.watch"
POLICY_WATCH_STORAGE_KEY: Final = f"{DOMAIN}.policy_watch"
STARTS_STORAGE_KEY: Final = f"{DOMAIN}.starts"
STORAGE_VERSION: Final = 1

CONF_MIN_UNAVAILABLE_DAYS: Final = (
    "min_unavailable_days"  # replaced by the four below, read as a fallback
)
CONF_OUTAGE_INFO_MINUTES: Final = "outage_info_minutes"
CONF_OUTAGE_LOW_HOURS: Final = "outage_low_hours"
CONF_OUTAGE_MEDIUM_HOURS: Final = "outage_medium_hours"
CONF_OUTAGE_HIGH_HOURS: Final = "outage_high_hours"
DEFAULT_MIN_UNAVAILABLE_DAYS: Final = 7
DEFAULT_OUTAGE_INFO_MINUTES: Final = 15
DEFAULT_OUTAGE_LOW_HOURS: Final = 4
DEFAULT_OUTAGE_MEDIUM_HOURS: Final = 24
DEFAULT_OUTAGE_HIGH_HOURS: Final = 168
CONF_SCAN_INTERVAL_HOURS: Final = "scan_interval_hours"
DEFAULT_SCAN_INTERVAL_HOURS: Final = 6
CONF_UNUSED_AUTOMATION_DAYS: Final = "unused_automation_days"
DEFAULT_UNUSED_AUTOMATION_DAYS: Final = 90
CONF_LOW_BATTERY_PERCENT: Final = "low_battery_percent"
DEFAULT_LOW_BATTERY_PERCENT: Final = 20
CONF_STALE_HOURS: Final = "stale_hours"
DEFAULT_STALE_HOURS: Final = 48
CONF_MQTT_SILENT_DAYS: Final = "mqtt_silent_days"
DEFAULT_MQTT_SILENT_DAYS: Final = 30
CONF_HISTORY_DAYS: Final = "history_days"
CONF_ORPHAN_STAT_DAYS: Final = "orphan_stat_days"
DEFAULT_ORPHAN_STAT_DAYS: Final = (
    2  # a statistic without an entity counts as orphaned after this long
)
DEFAULT_HISTORY_DAYS: Final = 30
CONF_WATCH_HOURS: Final = "watch_hours"
DEFAULT_WATCH_HOURS: Final = 24
CONF_OUTAGE_SCANS: Final = "outage_scan_mode"
OUTAGE_SCAN_MODES: Final = ("auto", "interval", "off")
DEFAULT_OUTAGE_SCANS: Final = "auto"
CONF_COMES_GOES: Final = "hide_comes_and_goes"
DEFAULT_COMES_GOES: Final = True
CONF_REFRESH_VIEWS: Final = "refresh_recorder_views"
DEFAULT_REFRESH_VIEWS: Final = True
CONF_SHOW_IN_SIDEBAR: Final = "show_in_sidebar"
DEFAULT_SHOW_IN_SIDEBAR: Final = True
JOURNAL_STORAGE_KEY: Final = f"{DOMAIN}.journal"
# Earliest point at which a quarantined entity may be removed (a later step, preview only today).
QUARANTINE_DAYS: Final = 14
IGNORE_LABEL: Final = "housekeeper_ignore"
CRITICAL_LABEL: Final = "housekeeper_critical"
KEEP_LABEL: Final = "housekeeper_keep"
# Allowed range (min, max) per option, shared by the options flow and the panel command.
OPTION_LIMITS: Final = {
    CONF_OUTAGE_INFO_MINUTES: (5, 1440),
    CONF_OUTAGE_LOW_HOURS: (1, 720),
    CONF_OUTAGE_MEDIUM_HOURS: (2, 2160),
    CONF_OUTAGE_HIGH_HOURS: (3, 8760),
    CONF_UNUSED_AUTOMATION_DAYS: (0, 3650),
    CONF_SCAN_INTERVAL_HOURS: (0, 720),
    CONF_LOW_BATTERY_PERCENT: (1, 100),
    CONF_STALE_HOURS: (0, 8760),
    CONF_MQTT_SILENT_DAYS: (0, 365),
    CONF_HISTORY_DAYS: (1, 365),
    CONF_ORPHAN_STAT_DAYS: (0, 90),
    CONF_WATCH_HOURS: (0, 168),
}
# While Home Assistant is still starting, entities of slow integrations have no state yet.
# Scans in this window are preliminary: they change no stored observations, issues or history.
WARMUP_SECONDS: Final = 300
# The warm-up ends earlier: this long after no integration is loading any more (WARMUP_SECONDS stays the cap).
WARMUP_SETTLE_SECONDS: Final = 60
# An integration that is loading for less than this long does not restart the buffer (late, short set-ups are common).
WARMUP_BLIP_SECONDS: Final = 15
# How many titles of loading integrations the start notice can list (it shows the first few and unfolds the rest).
WARMUP_NAMES: Final = 60
# Version of the WebSocket reply contract; raise it when a field is renamed or removed.
API_SCHEMA: Final = 1
SIGNAL_SCAN_COMPLETE: Final = f"{DOMAIN}_scan_complete"
SIGNAL_SCAN_STARTED: Final = f"{DOMAIN}_scan_started"
# A cleanup plan starts or ends; the activity sensor follows it.
SIGNAL_PLAN_ACTIVITY: Final = f"{DOMAIN}_plan_activity"
SIGNAL_MONITOR_DEFINITIONS: Final = f"{DOMAIN}_monitor_definitions"
SIGNAL_AUTO_PAUSE: Final = f"{DOMAIN}_auto_pause"
SIGNAL_MONITOR_EVENT: Final = f"{DOMAIN}_monitor_event"

# Undo data kept in the journal for a rewritten YAML file: files up to MAX_FILE_BACKUP are kept
# whole (byte-exact undo); one plan keeps at most MAX_PLAN_SNAPSHOTS of such copies.
MAX_FILE_BACKUP: Final = 512 * 1024
MAX_PLAN_SNAPSHOTS: Final = 2 * 1024 * 1024

# Domains whose entities say "unknown" until something happens to them; that is no lost value.
NO_VALUE_DOMAINS: Final = frozenset({"button", "input_button", "scene", "event", "notify"})

# Objects that exist only to carry a finding: they are listed nowhere and leave with it.
LOOSE_TYPES: Final = ("config_file", "assistant", "intent")
