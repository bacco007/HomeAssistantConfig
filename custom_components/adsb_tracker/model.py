"""Receiver normalization, geometry, daily statistics and transitions (no HA dependency)."""
from __future__ import annotations

from math import atan2, cos, degrees, isfinite, radians, sin, sqrt
import re
from typing import Any

HEX = re.compile(r"~?[0-9a-f]{6}\Z")
ICAO = re.compile(r"[0-9a-f]{6}\Z")
CALLSIGN = re.compile(r"[A-Z0-9]{1,12}\Z")


def number(value: Any) -> float | None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    return value if isfinite(value) else None


def first_number(raw, *keys):
    for key in keys:
        if (val := number(raw.get(key))) is not None:
            return val
    return None


def clean(value):
    return value.strip() if isinstance(value, str) and value.strip() else None


def geometry(lat, lon, home_lat, home_lon):
    """Surface distance in km and initial bearing from home."""
    a, b = radians(home_lat), radians(lat)
    dlat, dlon = b - a, radians(lon - home_lon)
    h = sin(dlat / 2)**2 + cos(a) * cos(b) * sin(dlon / 2)**2
    distance = 6371.0088 * 2 * atan2(sqrt(max(0, h)), sqrt(max(0, 1-h)))
    bearing = (degrees(atan2(sin(dlon)*cos(b), cos(a)*sin(b)-sin(a)*cos(b)*cos(dlon)))+360)%360
    return distance, bearing


def normalize(raw, home, max_seen, max_seen_pos):
    if not isinstance(raw, dict):
        return None
    hex_id = (clean(raw.get("hex")) or "").lower()
    if not HEX.fullmatch(hex_id):
        return None
    seen, seen_pos = number(raw.get("seen")), number(raw.get("seen_pos"))
    if seen is not None and (seen < 0 or seen > max_seen):
        return None
    lat, lon = number(raw.get("lat")), number(raw.get("lon"))
    valid = (lat is not None and lon is not None and -90 <= lat <= 90
             and -180 <= lon <= 180 and (seen_pos is None or 0 <= seen_pos <= max_seen_pos))
    distance, bearing = geometry(lat, lon, *home) if valid else (None, None)
    altitude = first_number(raw, "alt_baro", "altitude", "alt_geom")
    ground = raw.get("ground") is True or raw.get("alt_baro") == "ground" or raw.get("altitude") == "ground"
    flight = clean(raw.get("flight"))
    return {
        "hex": hex_id, "flight": flight.upper() if flight else None,
        "squawk": clean(raw.get("squawk")), "lat": lat if valid else None,
        "lon": lon if valid else None, "distance": distance, "bearing": bearing,
        "altitude": "ground" if ground else altitude, "ground": ground,
        "speed": first_number(raw, "gs", "speed"), "track": number(raw.get("track")),
        "vert_rate": first_number(raw, "baro_rate", "vert_rate", "geom_rate"),
        "seen": seen, "seen_pos": seen_pos, "emergency": clean(raw.get("emergency")),
        "registration": clean(raw.get("r")), "icao_type": clean(raw.get("t")),
        "description": clean(raw.get("desc")), "owner": clean(raw.get("ownOp")),
        "rssi": number(raw.get("rssi")), "accuracy": number(raw.get("rc")),
        "source": clean(raw.get("type")),
    }


def parse_receiver(payload, home, settings):
    if not isinstance(payload, dict) or not isinstance(payload.get("aircraft"), list):
        raise ValueError("Receiver response must contain an aircraft array")
    by_hex = {}
    for row in payload["aircraft"]:
        p = normalize(row, home, settings["max_seen"], settings["max_seen_pos"])
        if p is None:
            continue
        old = by_hex.get(p["hex"])
        if old is None or (p["seen"] if p["seen"] is not None else float("inf")) < (
                old["seen"] if old["seen"] is not None else float("inf")):
            by_hex[p["hex"]] = p
    return sorted(by_hex.values(), key=lambda p: (
        p["distance"] is None, p["distance"] if p["distance"] is not None else 0, p["hex"]))


def public_plane(plane):
    if plane is None:
        return None
    p = dict(plane)
    for key in ("distance", "bearing"):
        if p[key] is not None:
            p[key] = round(p[key], 1)
    return p


def legacy_attributes(p):
    names = {"Speed":"speed", "Track":"track", "Altitude":"altitude", "Squawk":"squawk",
             "Lat":"lat", "Long":"lon", "Vertical rate":"vert_rate", "Time since seen":"seen",
             "Time since position change":"seen_pos", "Hex":"hex", "Emergency":"emergency",
             "Distance":"distance"}
    p = public_plane(p)
    attrs = {label: p.get(key) if p else None for label, key in names.items()}
    if p:
        attrs.update({"Bearing": p["bearing"], "latitude": p["lat"], "longitude": p["lon"],
                      "registration": p["registration"], "on_ground": p["ground"]})
        if p["distance"] is None:
            attrs["Distance"] = 999  # legacy sentinel only
    return attrs


def is_emergency(p):
    return (p["emergency"] or "").lower() not in ("", "none", "no_emergency") or p["squawk"] in ("7500", "7600", "7700")


def in_radius(p, radius):
    return p["distance"] is not None and p["distance"] <= radius


def detail_attributes(p, aircraft=None, route=None):
    """Keep names identical to the Node-RED detail sensor."""
    a, r = aircraft or {}, route or {}
    origin, dest, airline = (r.get(k) if isinstance(r.get(k), dict) else {}
                             for k in ("origin", "destination", "airline"))
    p = p or {}
    return {
        "aircraft": a.get("type") or p.get("description"),
        "aircraft_rego": a.get("registration") or p.get("registration"),
        "aircraft_rego_country": a.get("registered_owner_country_name"),
        "aircraft_owner": a.get("registered_owner") or p.get("owner"),
        "aircraft_photo": a.get("url_photo"), "aircraft_icao": a.get("icao_type") or p.get("icao_type"),
        "destination_airport": dest.get("name"), "destination_airport_code": dest.get("icao_code"),
        "origin_airport": origin.get("name"), "origin_airport_code": origin.get("icao_code"),
        "aircraft_operator": airline.get("name"), "aircraft_operator_icao": airline.get("icao"),
        "aircraft_operator_iata": airline.get("iata"), "aircraft_operator_callsign": airline.get("callsign"),
        "hex": p.get("hex"), "route_callsign": r.get("callsign"),
    }


class Daily:
    def __init__(self, saved=None):
        saved = saved if isinstance(saved, dict) else {}
        self.day = saved.get("day")
        self.aircraft = set(saved.get("aircraft", []))
        self.flights = set(saved.get("flights", []))
        self.overhead = set(saved.get("overhead", []))
        self.closest = saved.get("closest")
        self.last_overhead = saved.get("last_overhead")

    def update(self, day, planes, overhead, timestamp):
        before = self.dump()
        if day != self.day:
            self.day = day
            self.aircraft.clear()
            self.flights.clear()
            self.overhead.clear()
            self.closest = None
            self.last_overhead = None
        for p in planes:
            self.aircraft.add(p["hex"])
            if p["flight"]:
                self.flights.add(p["flight"])
        for p in overhead:
            self.overhead.add(p["hex"])
        if planes and planes[0]["distance"] is not None:
            p = planes[0]
            if self.closest is None or p["distance"] < self.closest["distance"]:
                self.closest = {**p, "timestamp": timestamp}
        if overhead:
            self.last_overhead = {**overhead[0], "timestamp": timestamp}
        return before != self.dump()

    def dump(self):
        return {"day": self.day, "aircraft": sorted(self.aircraft),
                "flights": sorted(self.flights), "overhead": sorted(self.overhead),
                "closest": self.closest, "last_overhead": self.last_overhead}


class Transitions:
    def __init__(self):
        self.previous = None

    def reset(self):
        self.previous = None

    def update(self, planes, nearby, overhead):
        current = {p["hex"]: p for p in planes}
        groups = (current, {p["hex"]: p for p in nearby}, {p["hex"]: p for p in overhead},
                  {p["hex"]: p for p in planes if is_emergency(p)})
        previous, self.previous = self.previous, groups
        if previous is None:
            return []
        result = []
        for old, new, enter, leave in zip(previous, groups,
                ("aircraft_detected", "aircraft_entered_nearby", "aircraft_entered_overhead", "aircraft_emergency"),
                ("aircraft_lost", "aircraft_left_nearby", "aircraft_left_overhead", "aircraft_emergency_cleared")):
            result.extend((enter, public_plane(new[k])) for k in sorted(new.keys()-old.keys()))
            result.extend((leave, public_plane(old[k])) for k in sorted(old.keys()-new.keys()))
        return result
