DOMAIN = "emergencyapi"
PLATFORMS = ["geo_location", "binary_sensor", "sensor"]

API_BASE_URL = "https://dataquoll.io/api/v1"
# The most records /incidents/nearby answers in one call (the API's MAX_LIMIT). Its default is 100.
NEARBY_LIMIT = 500

DEFAULT_RADIUS_KM = 50
DEFAULT_SCAN_INTERVAL_MINUTES = 10
MIN_SCAN_INTERVAL_MINUTES = 2
MAX_SCAN_INTERVAL_MINUTES = 60

CONF_API_KEY = "api_key"
CONF_RADIUS = "radius"
CONF_SCAN_INTERVAL = "scan_interval"

ATTR_INCIDENT_COUNT = "incident_count"
ATTR_NEAREST_DISTANCE = "nearest_distance"
ATTR_MAX_SEVERITY = "max_severity"
ATTR_MAX_WARNING_LEVEL = "max_warning_level"
ATTR_EVENT_TYPE = "event_type"
ATTR_WARNING_LEVEL = "warning_level"
ATTR_WARNING_LEVEL_STATED = "warning_level_stated"
ATTR_MAX_WARNING_LEVEL_STATED = "max_warning_level_stated"
ATTR_DISTANCE = "distance"
ATTR_LOCATION_PRECISION = "location_precision"
ATTR_NEAREST_LOCATION_PRECISION = "nearest_location_precision"
ATTR_INCOMPLETE = "incomplete"
ATTR_SEVERITY = "severity"
ATTR_SOURCE_STATE = "source_state"
ATTR_SOURCE_AGENCY = "source_agency"
ATTR_STATUS = "status"

SEVERITY_ORDER = {
    "Extreme": 5,
    "Severe": 4,
    "Moderate": 3,
    "Minor": 2,
    "Unknown": 1,
}
