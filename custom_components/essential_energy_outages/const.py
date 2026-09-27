"""Constants for Essential Energy outages."""
DOMAIN = "essential_energy_outages"
DEFAULTS = {"latitude": -31.081265, "longitude": 150.941741, "radius_km": 20.0, "scan_interval": 15}
FEEDS = {
    "current": ("[Essential Energy] Outages, Current", "mdi:alert-circle"),
    "future": ("[Essential Energy] Outages, Future", "mdi:alert-box"),
    "cancelled": ("[Essential Energy] Outages, Cancelled", "mdi:alert-circle-check"),
}
BASE_URL = "https://www.essentialenergy.com.au/Assets/kmz/{}.kml"
