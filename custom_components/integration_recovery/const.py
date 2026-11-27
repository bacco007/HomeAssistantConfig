DOMAIN = "integration_recovery"
NAME = "Integration Recovery"

PLATFORMS = ["sensor", "switch"]

STORAGE_VERSION = 1
STORAGE_KEY = f"{DOMAIN}.storage"

BAD_STATES = {"unavailable", "offline"}
MONITORED_DOMAINS = {"sensor", "binary_sensor"}

CONF_EXCLUDE_LABEL = "exclude_label"
CONF_RELOAD_LABEL = "reload_label"
CONF_SCAN_INTERVAL = "scan_interval"
CONF_FAILURE_DURATION = "failure_duration"
CONF_STARTUP_GRACE = "startup_grace"
CONF_COOLDOWN = "cooldown"
CONF_MAX_ATTEMPTS = "max_attempts"
CONF_VERIFY_DELAY = "verify_delay"
CONF_NOTIFICATIONS = "notifications"

DEFAULT_OPTIONS = {
    CONF_EXCLUDE_LABEL: "monitor_exclude",
    CONF_RELOAD_LABEL: "auto_reload",
    CONF_SCAN_INTERVAL: 300,
    CONF_FAILURE_DURATION: 300,
    CONF_STARTUP_GRACE: 600,
    CONF_COOLDOWN: 7200,
    CONF_MAX_ATTEMPTS: 3,
    CONF_VERIFY_DELAY: 60,
    CONF_NOTIFICATIONS: True,
}

SERVICE_RELOAD = "reload"
SERVICE_RESET_RETRIES = "reset_retries"

MAX_HISTORY = 100

SIGNAL_UPDATE = f"{DOMAIN}_update"