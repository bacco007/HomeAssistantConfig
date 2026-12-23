"""Geospatial helper functions for ABC Emergency.

This module provides point-in-polygon detection for containment checking
of emergency incident zones. Uses Shapely's prepared geometries for
efficient repeated containment checks.
"""

from __future__ import annotations

import logging
import math
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any, NamedTuple

from shapely.geometry import MultiPoint, Point, Polygon
from shapely.prepared import prep
from shapely.validation import explain_validity

if TYPE_CHECKING:
    from .const import StoredPolygon
    from .models import EmergencyIncident

_LOGGER = logging.getLogger(__name__)


def stored_polygon_to_shapely(poly_data: StoredPolygon) -> Polygon:
    """Convert stored polygon data to Shapely Polygon.

    Args:
        poly_data: Stored polygon data with outer_ring and optional inner_rings.

    Returns:
        Shapely Polygon object.
    """
    # Shapely uses (x, y) which is (longitude, latitude)
    shell = [(coord[0], coord[1]) for coord in poly_data["outer_ring"]]
    holes = None
    inner_rings = poly_data.get("inner_rings")
    if inner_rings is not None:
        holes = [[(coord[0], coord[1]) for coord in ring] for ring in inner_rings]
    return Polygon(shell, holes)


def _build_prepared_polygons(polygons: list[StoredPolygon]) -> list[Any]:
    """Build prepared Shapely polygon objects for efficient containment checks.

    Args:
        polygons: List of stored polygon data.

    Returns:
        List of prepared Shapely geometries (PreparedGeometry objects).
    """
    prepared = []
    for poly_data in polygons:
        try:
            polygon = stored_polygon_to_shapely(poly_data)
            if polygon.is_valid:
                prepared.append(prep(polygon))
        except Exception:
            # Skip malformed polygons
            _LOGGER.debug("Skipping malformed polygon during preparation")
            continue
    return prepared


def get_prepared_polygons(incident: EmergencyIncident) -> list[Any]:
    """Get prepared Shapely polygons for an incident, creating cache if needed.

    This function lazily creates and caches prepared polygon geometries on
    the incident object for efficient repeated containment checks.

    Args:
        incident: Emergency incident to get prepared polygons for.

    Returns:
        List of prepared Shapely geometries. Empty list if no valid polygons.
    """
    # A cached result is valid only while the current ring coordinates match.
    prepared = incident._prepared_polygons
    polygons = incident.polygons or []
    if prepared is not None and incident._prepared_polygon_source == polygons:
        return prepared

    prepared = _build_prepared_polygons(polygons)
    incident._prepared_polygons = prepared
    incident._prepared_polygon_source = polygons
    return prepared


def point_in_polygons(
    latitude: float,
    longitude: float,
    polygons: list[StoredPolygon] | None,
) -> bool:
    """Check if a geographic point is inside any of the given polygons.

    Note: For repeated checks on the same incident, prefer using
    point_in_incident() which uses cached prepared geometries.

    Args:
        latitude: Point latitude (y-coordinate).
        longitude: Point longitude (x-coordinate).
        polygons: List of stored polygon data, or None.

    Returns:
        True if point is inside any polygon, False otherwise.
    """
    if not polygons:
        return False

    point = Point(longitude, latitude)  # Shapely: (x, y) = (lon, lat)

    for poly_data in polygons:
        try:
            polygon = stored_polygon_to_shapely(poly_data)
            if polygon.is_valid and polygon.contains(point):
                return True
        except Exception:
            # Skip malformed polygons - log but don't crash
            _LOGGER.debug("Skipping malformed polygon during containment check")
            continue

    return False


_EXCLUSION_MARGIN_KM = 10.0
# Slightly short on purpose. A degree of latitude is 110.57 km at the equator and
# longer elsewhere, so a boundary never measures further away than it really is.
_KM_PER_DEGREE = 110.5


@dataclass(frozen=True)
class ExclusionHull:
    """Convex hull of one self-intersecting ring. Only ever rules a point out.

    Whatever area such a ring was meant to enclose, it lies inside this hull. A
    point inside the hull or its margin proves nothing (#253).
    """

    ring: tuple[tuple[float, float], ...]

    def clears(self, latitude: float, longitude: float) -> bool:
        """Return whether the point is more than the margin away, on the ground."""
        offsets = [(lon - longitude + 180) % 360 - 180 for lon, _ in self.ring]
        if max(offsets) - min(offsets) >= 180:
            return False
        # Measure around the point. Use the narrower degree of longitude at the
        # far edge of the margin, so any error makes the boundary look closer.
        poleward = min(abs(latitude) + _EXCLUSION_MARGIN_KM / _KM_PER_DEGREE, 90.0)
        east_km = _KM_PER_DEGREE * math.cos(math.radians(poleward))
        hull = Polygon(
            [
                (offset * east_km, (lat - latitude) * _KM_PER_DEGREE)
                for offset, (_, lat) in zip(offsets, self.ring, strict=True)
            ]
        )
        return bool(hull.distance(Point(0, 0)) > _EXCLUSION_MARGIN_KM)


def _exclusion_hull(poly_data: StoredPolygon) -> ExclusionHull | None:
    """Return a hull only for a plain self-intersecting ring with a real extent."""
    # A hole can hide a second fault behind the one that is reported first.
    if poly_data.get("inner_rings"):
        return None
    points = [(float(point[0]), float(point[1])) for point in poly_data["outer_ring"]]
    longitudes = [lon for lon, _ in points]
    if (
        not all(math.isfinite(lon) and math.isfinite(lat) for lon, lat in points)
        or any(abs(lon) > 180 or abs(lat) > 90 for lon, lat in points)
        or max(longitudes) - min(longitudes) >= 180
    ):
        return None
    reason = explain_validity(Polygon(points))
    if not reason.startswith(("Self-intersection", "Ring Self-intersection")):
        return None
    # Fewer than three distinct, non-collinear positions give a point or a line.
    hull = MultiPoint(points).convex_hull
    if not isinstance(hull, Polygon) or not hull.area > 0:
        return None
    return ExclusionHull(tuple((float(lon), float(lat)) for lon, lat, *_ in hull.exterior.coords))


def prepare_incident_geometry(incident: EmergencyIncident) -> list[Any]:
    """Build or retrieve prepared geometry for one incident, off the event loop."""
    prepared = get_prepared_polygons(incident)
    incident._exclusion_hulls = []
    if len(prepared) != len(incident.polygons or []):
        for poly_data in incident.polygons or []:
            try:
                if stored_polygon_to_shapely(poly_data).is_valid:
                    continue
                hull = _exclusion_hull(poly_data)
            except Exception:
                _LOGGER.debug("Skipping exclusion hull for malformed polygon")
                continue
            if hull is not None:
                incident._exclusion_hulls.append(hull)
    return prepared


def boundary_settled(incident: EmergencyIncident) -> bool:
    """Return whether every part is prepared or has an exclusion hull."""
    return len(incident._prepared_polygons or []) + len(incident._exclusion_hulls) == len(
        incident.polygons or []
    )


def point_in_incident(
    latitude: float,
    longitude: float,
    incident: EmergencyIncident,
) -> bool:
    """Check if a geographic point is inside an incident's polygons.

    This function uses cached prepared geometries for efficient repeated
    containment checks on the same incident.

    Args:
        latitude: Point latitude (y-coordinate).
        longitude: Point longitude (x-coordinate).
        incident: Emergency incident to check against.

    Returns:
        True if point is inside any of the incident's polygons, False otherwise.
    """
    return check_incident_containment(latitude, longitude, incident)[0]


class BoundaryCheck(NamedTuple):
    """One incident against one point.

    Attributes:
        contains: A valid part contains the point.
        failed: At least one part could not be resolved for this point.
        rejected: Parts that are unusable for containment, resolved or not.
        retry: The failure is not settled, so prepare the geometry again.
    """

    contains: bool
    failed: bool
    rejected: int
    retry: bool


def check_incident_boundary(
    latitude: float, longitude: float, incident: EmergencyIncident
) -> BoundaryCheck:
    """Check every part, preserving independent positives."""
    if not incident.has_polygon:
        return BoundaryCheck(False, False, 0, False)
    prepared_polys = get_prepared_polygons(incident)
    point = Point(longitude, latitude)  # Shapely: (x, y) = (lon, lat)
    missing = len(incident.polygons or []) - len(prepared_polys)
    contains = False
    errors = 0
    for prepared in prepared_polys:
        try:
            if prepared.contains(point):
                contains = True
                break
        except Exception:
            _LOGGER.debug("Error during prepared geometry containment check")
            errors += 1
    near = False
    retry = bool(errors) or (not prepared_polys and not incident.polygons)
    if missing:
        # A valid part whose preparation failed has no hull, so it stays unresolved.
        if len(incident._exclusion_hulls) != missing:
            retry = True
        else:
            try:
                near = not all(
                    hull.clears(latitude, longitude) for hull in incident._exclusion_hulls
                )
            except Exception:
                _LOGGER.debug("Error during exclusion hull check")
                retry = True
    return BoundaryCheck(contains, retry or near, missing + errors, retry)


def check_incident_containment(
    latitude: float, longitude: float, incident: EmergencyIncident
) -> tuple[bool, bool]:
    """Return (verified match, boundary failure), preserving independent positives."""
    result = check_incident_boundary(latitude, longitude, incident)
    return result.contains, result.failed
