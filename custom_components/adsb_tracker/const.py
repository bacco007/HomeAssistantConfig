"""Defaults for ADS-B Aircraft Tracker."""
DOMAIN = "adsb_tracker"
DEFAULT_URL = "http://192.168.1.132/readsb/data/aircraft.json"
DEFAULTS = {
    "scan_interval": 10,
    "nearby_radius": 50.0,
    "overhead_radius": 10.0,
    "max_seen": 60,
    "max_seen_pos": 60,
    "use_home": True,
    "latitude": -31.081265,
    "longitude": 150.941741,
    "enrichment": True,
    "aircraft_cache_hours": 168,
    "route_cache_hours": 6,
    "tracker_count": 0,
    "list_limit": 50,
    "events": True,
}
STORE_VERSION = 1
CACHE_LIMIT = 2000
NEGATIVE_TTL = 900
API_BASE = "https://api.adsbdb.com/v0"
