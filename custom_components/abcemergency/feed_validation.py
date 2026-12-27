"""Validate untrusted ABC search feed rows before state filtering and joining."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import cast

from .const import STATES, Emergency, Feature


def _id(value: object) -> str | None:
    """Accept only an identifiable, nonblank text ID (not a coercible value)."""
    return value if isinstance(value, str) and value.isprintable() and value.strip() else None


def feature_id(raw: object) -> str | None:
    """Read either feature ID location, without overlooking supplied bad IDs."""
    if not isinstance(raw, dict) or not isinstance(properties := raw.get("properties"), dict):
        return None
    outer, nested = _id(raw.get("id")), _id(properties.get("id"))
    if "id" in raw:
        return outer if "id" not in properties or outer == nested else None
    return nested


_PAIR_DISPLAY_KEYS = frozenset(
    {
        "fillColour",
        "fillOpacity",
        "fillOpacityActive",
        "lineColour",
        "lineOpacity",
        "lineStyle",
        "lineWidth",
        "categories",
    }
)


def _same_json(left: object, right: object) -> bool:
    """Compare duplicate evidence without Python's bool/int coercion."""
    if type(left) is not type(right):
        return False
    if isinstance(left, dict) and isinstance(right, dict):
        return left.keys() == right.keys() and all(
            _same_json(value, right[key]) for key, value in left.items()
        )
    if isinstance(left, list) and isinstance(right, list):
        return len(left) == len(right) and all(
            _same_json(a, b) for a, b in zip(left, right, strict=True)
        )
    return left == right


def _complementary_features(rows: list[dict[str, object]]) -> dict[str, object] | None:
    """Choose one metadata representative only for a proven Point/area pair."""
    # The area layer is discarded, not used to infer containment. Check the
    # wire geometry's structure, not Shapely topology of the unused layer.
    geometries = [row.get("geometry") for row in rows]
    if not all(geometry_valid(geometry) for geometry in geometries):
        return None
    kinds = [cast(dict[str, object], geometry)["type"] for geometry in geometries]
    if set(kinds) not in ({"Point", "Polygon"}, {"Point", "MultiPolygon"}):
        return None
    point, area = rows if kinds[0] == "Point" else rows[::-1]
    if not _same_json(
        {key: value for key, value in point.items() if key not in {"geometry", "properties"}},
        {key: value for key, value in area.items() if key not in {"geometry", "properties"}},
    ):
        return None
    point_properties = cast(dict[str, object], point["properties"])
    area_properties = cast(dict[str, object], area["properties"])
    categories = area_properties.get("categories")
    shared_properties = {
        key: value for key, value in point_properties.items() if key not in _PAIR_DISPLAY_KEYS
    }
    if (
        "categories" in point_properties
        or (
            "categories" in area_properties
            and (
                not isinstance(categories, list)
                or len(categories) != 1
                or _id(categories[0]) is None
            )
        )
        or not _same_json(
            shared_properties,
            {key: value for key, value in area_properties.items() if key not in _PAIR_DISPLAY_KEYS},
        )
    ):
        return None
    # These rows describe different map layers, not different warnings. Do not
    # carry layer-specific categories/styles forward as warning-level metadata.
    return {**point, "properties": shared_properties}


@dataclass
class ValidatedFeed:
    """Rows with safe join keys and the uncertainty of omitted data."""

    emergencies: list[Emergency] = field(default_factory=list)
    features: list[Feature] = field(default_factory=list)
    blocked: set[str] = field(default_factory=set)
    conflicting: set[str] = field(default_factory=set)
    unreadable: set[str] = field(default_factory=set)
    unreadable_cards: set[str] = field(default_factory=set)
    # A map-layer representative does not establish complete spatial agreement.
    split_layers: set[str] = field(default_factory=set)
    malformed: bool = False

    def reject(self, incident_id: str | None) -> None:
        """Record uncertainty and quarantine every row for an affected ID."""
        self.malformed = True
        if incident_id is not None:
            self.blocked.add(incident_id)

    def discard_blocked(self) -> None:
        """Remove all affected rows, never select conflicting evidence by order."""
        # An unreadable container is not usable evidence for or against a tier.
        # Require a readable feature for its ID in this response, but do not
        # let the unreadable row invalidate a separate, complete matched pair.
        unresolved = self.unreadable - {row["id"] for row in self.features}
        unusable = self.blocked | self.conflicting
        self.emergencies = [
            row for row in self.emergencies if row["id"] not in unusable | unresolved
        ]
        self.features = [row for row in self.features if row["id"] not in unusable]


def validate_search_feed(response: object) -> ValidatedFeed:
    """Validate containers and individual cards/features without mutating input."""
    feed = ValidatedFeed()
    if not isinstance(response, dict):
        feed.malformed = True
        return feed
    raw_emergencies = response.get("emergencies")
    if not isinstance(raw_emergencies, list):
        feed.malformed = True
    else:
        for raw in raw_emergencies:
            incident_id = _id(raw.get("id")) if isinstance(raw, dict) else None
            if incident_id is None:
                feed.malformed = True
                continue
            assert isinstance(raw, dict)
            cleaned = _safe_card(raw, feed)
            if cleaned is None:
                feed.malformed = True
                # A feature for this ID might describe this omitted card.
                feed.unreadable_cards.add(incident_id)
                continue
            feed.emergencies.append(cleaned)

    raw_features = response.get("features", [])
    if not isinstance(raw_features, list):
        feed.malformed = True
    else:
        feature_rows: dict[str, list[dict[str, object]]] = {}
        for raw in raw_features:
            incident_id = _id(raw.get("id")) if isinstance(raw, dict) else None
            properties = raw.get("properties") if isinstance(raw, dict) else None
            if not isinstance(properties, dict):
                feed.malformed = True
                if incident_id is not None:
                    feed.unreadable.add(incident_id)
                continue
            normalized_id = feature_id(raw)
            if normalized_id is None:
                feed.reject(incident_id)
                feed.reject(_id(properties.get("id")))
                continue
            if not _valid_authority(properties):
                feed.reject(normalized_id)
                continue
            if normalized_id in feed.conflicting:
                continue
            assert isinstance(raw, dict)
            # Compare original metadata before sanitizing display fields. A
            # malformed field must not conceal conflicting source rows.
            row = {**raw, "id": normalized_id}
            rows = feature_rows.setdefault(normalized_id, [])
            if not any(_same_json(row, previous) for previous in rows):
                # Keep at most two distinct representations per ID, even for
                # an arbitrarily long run of duplicates or conflicts.
                if len(rows) == 2:
                    feed.conflicting.add(normalized_id)
                    feed.malformed = True
                else:
                    rows.append(row)
        for incident_id, rows in feature_rows.items():
            if incident_id in feed.conflicting:
                continue
            representative = rows[0] if len(rows) == 1 else _complementary_features(rows)
            if representative is None:
                feed.conflicting.add(incident_id)
                feed.malformed = True
                continue
            if len(rows) > 1:
                feed.split_layers.add(incident_id)
            properties = cast(dict[str, object], representative["properties"])
            safe_properties = _safe_optional_properties(properties, feed)
            feed.features.append(cast(Feature, {**representative, "properties": safe_properties}))
    feed.discard_blocked()
    return feed


def _safe_card(raw: dict[str, object], feed: ValidatedFeed) -> Emergency | None:
    """Reject unreadable core fields, but do not lose a warning for display data."""
    label = raw.get("eventLabelPrepared")
    alert = raw.get("alertLevelInfoPrepared")
    if (
        not isinstance(raw.get("headline"), str)
        or not isinstance(alert, dict)
        or not isinstance(alert.get("text"), str)
        or not isinstance(alert.get("level"), str)
        or not isinstance(label, dict)
        or not isinstance(label.get("labelText"), str)
        or not geometry_valid(raw.get("geometry"))
    ):
        return None
    result = dict(raw)
    if not isinstance(label.get("icon"), str):
        result["eventLabelPrepared"] = {**label, "icon": ""}
        feed.malformed = True
    body = raw.get("cardBody", {})
    if not isinstance(body, dict):
        body = {}
        feed.malformed = True
    safe_body = dict(body)
    if not isinstance(safe_body.get("status"), str | None):
        return None
    for name in ("size", "source", "instructions"):
        if name in safe_body and not isinstance(safe_body[name], str | None):
            safe_body.pop(name)
            feed.malformed = True
    result["cardBody"] = safe_body
    return cast(Emergency, result)


def _valid_authority(properties: dict[str, object]) -> bool:
    """Never drop malformed authority fields and silently enable a tier."""
    state = properties.get("state")
    nested = properties.get("alertLevelInfoPrepared")
    return (
        ("state" not in properties or (isinstance(state, str) and state.lower() in STATES))
        and isinstance(properties.get("alertType"), str | None)
        and isinstance(properties.get("alertLevel"), str | None)
        and (nested is None or (isinstance(nested, dict) and isinstance(nested.get("text"), str)))
    )


def _safe_optional_properties(
    properties: dict[str, object], feed: ValidatedFeed
) -> dict[str, object]:
    """Keep authority intact while omitting unreadable display fields."""
    result = dict(properties)
    for name in ("areaDesc", "textSummary", "orgName", "orgWeb"):
        if not isinstance(result.get(name), str | None):
            result.pop(name)
            feed.malformed = True
    region = result.get("affectedAbcRegion")
    if region is not None and (
        not isinstance(region, dict)
        or not isinstance(region.get("region"), str | None)
        or not isinstance(region.get("brandName"), str | None)
    ):
        result.pop("affectedAbcRegion")
        feed.malformed = True
    return result


def position_valid(value: object) -> bool:
    """Validate coordinates before calculations or Shapely."""
    if not isinstance(value, list) or len(value) < 2:
        return False

    lon, lat = value[0], value[1]
    lon_type, lat_type = type(lon), type(lat)

    # Fast path for ordinary JSON numeric values.
    if (
        (lon_type is int or lon_type is float)
        and (lat_type is int or lat_type is float)
    ):
        return -180 <= lon <= 180 and -90 <= lat <= 90

    # Preserve the original validation for other numeric types.
    return (
        isinstance(lon, int | float)
        and not isinstance(lon, bool)
        and -180 <= lon <= 180
        and isinstance(lat, int | float)
        and not isinstance(lat, bool)
        and -90 <= lat <= 90
    )


def polygon_valid(value: object) -> bool:
    """Validate all polygon rings, including holes."""
    if not isinstance(value, list) or not value:
        return False

    for ring in value:
        if not isinstance(ring, list) or len(ring) < 4:
            return False

        for point in ring:
            if not position_valid(point):
                return False

        if ring[0][:2] != ring[-1][:2]:
            return False

    return True


def geometry_valid(geometry: object) -> bool:
    """Check the known geometry shapes before accessing nested members."""
    if not isinstance(geometry, dict):
        return False
    kind = geometry.get("type")
    coordinates = geometry.get("coordinates")
    if kind == "Point":
        return position_valid(coordinates)
    if kind == "Polygon":
        return polygon_valid(coordinates)
    if kind == "MultiPolygon":
        return (
            isinstance(coordinates, list)
            and bool(coordinates)
            and all(polygon_valid(polygon) for polygon in coordinates)
        )
    if kind == "GeometryCollection":
        members = geometry.get("geometries")
        return (
            isinstance(members, list)
            and bool(members)
            and all(
                isinstance(member, dict)
                and member.get("type") != "GeometryCollection"
                and geometry_valid(member)
                for member in members
            )
        )
    return False
