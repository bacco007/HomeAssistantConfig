"""Hazard Watch constants."""
DOMAIN = "hazardwatch"
DEFAULTS = {"latitude": -31.081265, "longitude": 150.941741, "radius_km": 100.0, "scan_interval": 5}
BASE_URL = "https://hazardwatch.gov.au/app-api/alerts"
FEEDS = {"current": ("Current", "mdi:home-flood")}
