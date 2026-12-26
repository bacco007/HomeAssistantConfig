"""Where an incident is, and how far it is from home, worked out here.

DataQuoll's /incidents/nearby sends no `properties.distance`, so before v1.0.5 every distance read as unknown. The
point of a feature is the geometry's own point for a Point. For any other geometry it is the point DataQuoll
publishes in `location.latitude` and `location.longitude` (the agency's point for an area, or the average of its
outline), else a centroid of the geometry. A record at precision `state` has no place smaller than its state, so it
has no point here (no map pin). The distance is the great-circle (haversine) distance in km from the home point the
coordinator sends to the API. A record at precision `state`, `lga` or `postcode` gets no distance and is never the
nearest: its point is the centre of a whole state, council area or postcode, so a distance to 0.1 km would claim a
place the agency never gave. `locality`, `street` and every other precision keep theirs. Pure Python, no Home
Assistant import, so tests/test_distance.py runs on its own.
"""
from __future__ import annotations

import math

EARTH_RADIUS_KM = 6371.0088  # IUGG mean Earth radius

# location.precision values whose point is no place of the incident's own: no map pin.
NO_POINT_PRECISIONS = ("state",)
# location.precision values whose point is the centre of a large area: no distance, never the nearest.
NO_DISTANCE_PRECISIONS = ("state", "lga", "postcode")


def haversine_km(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    """Great-circle distance in km between two points given in decimal degrees."""
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = phi2 - phi1
    dlmb = math.radians(lng2 - lng1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlmb / 2) ** 2
    return 2 * EARTH_RADIUS_KM * math.asin(min(1.0, math.sqrt(a)))


def _number(value) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def _lat_lng(lat, lng) -> tuple[float, float] | None:
    if _number(lat) and _number(lng) and -90 <= lat <= 90 and -180 <= lng <= 180:
        return (float(lat), float(lng))
    return None


def _ring_points(ring) -> list[tuple[float, float]]:
    points = []
    for c in ring or []:
        if isinstance(c, (list, tuple)) and len(c) >= 2:
            point = _lat_lng(c[1], c[0])
            if point:
                points.append(point)
    return points


def _average(points: list[tuple[float, float]]) -> tuple[float, float] | None:
    if not points:
        return None
    return (sum(p[0] for p in points) / len(points), sum(p[1] for p in points) / len(points))


def extract_centroid(geometry) -> tuple[float, float] | None:
    """A (lat, lng) for a GeoJSON geometry: a Point's own point, the average of a Polygon's outer ring, of every
    MultiPolygon outer ring, or the first GeometryCollection member that gives one. None for null or anything else."""
    if not isinstance(geometry, dict):
        return None
    geom_type = geometry.get("type", "")
    if geom_type == "GeometryCollection":
        for g in geometry.get("geometries") or []:
            result = extract_centroid(g)
            if result:
                return result
        return None
    coords = geometry.get("coordinates")
    if not coords:
        return None
    if geom_type == "Point":
        if isinstance(coords, (list, tuple)) and len(coords) >= 2:
            return _lat_lng(coords[1], coords[0])
        return None
    if geom_type == "Polygon":
        return _average(_ring_points(coords[0]))
    if geom_type == "MultiPolygon":
        points = []
        for polygon in coords:
            if polygon:
                points.extend(_ring_points(polygon[0]))
        return _average(points)
    return None


def feature_point(feature: dict) -> tuple[float, float] | None:
    """The (lat, lng) of a feature, or None when it has no usable point."""
    props = feature.get("properties") or {}
    location = props.get("location") or {}
    if location.get("precision") in NO_POINT_PRECISIONS:
        return None
    geometry = feature.get("geometry")
    if isinstance(geometry, dict) and geometry.get("type") == "Point":
        return extract_centroid(geometry)
    published = _lat_lng(location.get("latitude"), location.get("longitude"))
    if published:
        return published
    return extract_centroid(geometry)


def location_precision(feature: dict) -> str | None:
    """The record's published location.precision, or None."""
    location = (feature.get("properties") or {}).get("location") or {}
    precision = location.get("precision")
    return precision if isinstance(precision, str) else None


def _raw_distance_km(feature: dict, home_lat, home_lng) -> float | None:
    if location_precision(feature) in NO_DISTANCE_PRECISIONS:
        return None
    home = _lat_lng(home_lat, home_lng)
    point = feature_point(feature)
    if home is None or point is None:
        return None
    return haversine_km(home[0], home[1], point[0], point[1])


def feature_distance_km(feature: dict, home_lat, home_lng) -> float | None:
    """km from home to the feature's point, rounded to 0.1 km, or None when either point is missing or the precision
    is state, lga or postcode."""
    km = _raw_distance_km(feature, home_lat, home_lng)
    return None if km is None else round(km, 1)


def nearest_feature(features: list[dict], home_lat, home_lng) -> tuple[float, dict] | None:
    """(km rounded to 0.1, feature) for the nearest feature that has a point, or None when none has one. Compared
    before rounding; an exact tie keeps the API's order."""
    best = None
    for f in features:
        km = _raw_distance_km(f, home_lat, home_lng)
        if km is not None and (best is None or km < best[0]):
            best = (km, f)
    return None if best is None else (round(best[0], 1), best[1])
