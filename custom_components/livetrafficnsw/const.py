"""Live Traffic NSW configuration and feed definitions."""
DOMAIN = "livetrafficnsw"
DEFAULTS = {"latitude": -31.081265, "longitude": 150.941741, "radius_km": 100.0, "scan_interval": 5}
BASE_URL = "https://www.livetraffic.com/traffic/hazards/{}.json"
FEEDS = {'majorevents': ('Major Events', 'mdi:party-popper', 'majorevent'), 'incidentslga': ('Incidents (LGA)', 'mdi:road-variant', 'regional/lga-incidents'), 'roadwork': ('Roadwork', 'mdi:dump-truck', 'roadwork'), 'incidents': ('Incidents', 'mdi:road-variant', 'incident'), 'flood': ('Flood', 'mdi:home-flood', 'flood'), 'alpine': ('Alpine', 'mdi:snowflake-alert', 'alpine'), 'fire': ('Fire', 'mdi:fire-alert', 'fire')}
