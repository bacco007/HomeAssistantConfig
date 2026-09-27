"""Normalize Live Traffic GeoJSON without external parsing dependencies."""
import json
from html.parser import HTMLParser
from math import asin, cos, isfinite, radians, sin, sqrt

class FeedError(ValueError):
    """The response is not usable traffic data."""

class _TextParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []
        self.hidden = 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self.hidden += 1
        if tag in ("p", "div", "br", "li", "tr", "h1", "h2"):
            self.parts.append(" ")

    def handle_endtag(self, tag):
        if tag in ("script", "style"):
            self.hidden = max(0, self.hidden - 1)
        if tag in ("p", "div", "li", "tr", "h1", "h2"):
            self.parts.append(" ")

    def handle_data(self, data):
        if not self.hidden:
            self.parts.append(data)

def clean_text(value):
    if value is None:
        return ""
    parser = _TextParser()
    parser.feed(str(value))
    parser.close()
    return " ".join("".join(parser.parts).split())

def distance_km(lat1, lon1, lat2, lon2):
    a, b = radians(lat1), radians(lat2)
    h = sin((b-a)/2)**2 + cos(a)*cos(b)*sin(radians(lon2-lon1)/2)**2
    return 12742.0 * asin(sqrt(max(0.0, min(1.0, h))))

def seconds(value):
    """Preserve Unix seconds, with zero for an absent/invalid optional time."""
    try:
        result = float(value)/1000
        return result if isfinite(result) and result > 0 and not isinstance(value, bool) else 0
    except (TypeError, ValueError, OverflowError):
        return 0

def _invalid_constant(value):
    raise ValueError(f"Invalid JSON numeric constant: {value}")

def parse_feed(content, latitude, longitude, radius_km):
    try:
        source = json.loads(content, parse_constant=_invalid_constant)
    except (ValueError, UnicodeError, RecursionError) as err:
        raise FeedError("Invalid JSON response") from err
    if not isinstance(source, dict) or not isinstance(source.get("features"), list):
        raise FeedError("Response must contain a GeoJSON features list")
    if source.get("type", "FeatureCollection") != "FeatureCollection":
        raise FeedError("Response is not a FeatureCollection")
    bands = {f"Dist {low}-{high}": 0 for low, high in ((0,1),(1,2),(2,5),(5,10),(10,20),(20,50),(50,100))}
    if radius_km > 100:
        bands["Dist >100"] = 0
    data, skipped, valid = [], 0, 0
    for feature in source["features"]:
        try:
            if not isinstance(feature, dict) or not isinstance(feature.get("properties"), dict):
                raise ValueError("Invalid feature")
            props = feature["properties"]
            ended = props.get("ended", False)
            if ended is True or (isinstance(ended, str) and ended.lower() == "true"):
                valid += 1
                continue
            if ended not in (False, None, "false", "False", 0):
                raise ValueError("Invalid ended flag")
            geometry = feature.get("geometry")
            if not isinstance(geometry, dict) or geometry.get("type") != "Point":
                raise ValueError("Expected Point geometry")
            coords = geometry.get("coordinates")
            if not isinstance(coords, list) or len(coords) < 2:
                raise ValueError("Invalid coordinates")
            lon, lat = float(coords[0]), float(coords[1])
            if isinstance(coords[0], bool) or isinstance(coords[1], bool) or not (isfinite(lat) and isfinite(lon) and -90 <= lat <= 90 and -180 <= lon <= 180):
                raise ValueError("Invalid coordinates")
            distance = distance_km(latitude, longitude, lat, lon)
            valid += 1
            if distance > radius_km:
                continue
            roads = props.get("roads")
            road = next((r for r in roads if isinstance(r, dict)), {}) if isinstance(roads,list) else {}
            parts = [clean_text(road.get("mainStreet"))]
            if road.get("crossStreet"):
                parts.extend([clean_text(road.get("locationQualifier")), clean_text(road["crossStreet"])])
            if road.get("secondLocation"):
                parts.append("and " + clean_text(road["secondLocation"]))
            periods = []
            raw_periods = props.get("periods")
            for period in raw_periods if isinstance(raw_periods, list) else []:
                if not isinstance(period, dict):
                    continue
                extent = clean_text(period.get("roadextent")) or "Affected"
                day = clean_text(period.get("fromDay")) or "Every day"
                start = clean_text(period.get("startTime")) or "all day"
                finish = clean_text(period.get("finishTime"))
                label = f"{extent}: {day}, {start}"
                if start.lower() != "all day" and finish:
                    label += f" to {finish}"
                periods.append(label)
            advice = [clean_text(props.get(key)) for key in ("adviceA","adviceB","adviceC")]
            item = {
                "id": feature.get("id", ""), "coord": f"{coords[1]}, {coords[0]}",
                "dist_km": str(round(distance,2)), "displayname": clean_text(props.get("displayName")),
                "starttime": seconds(props.get("start")) or seconds(props.get("created")),
                "endtime": seconds(props.get("end")), "lastupdatetime": seconds(props.get("lastUpdated")),
                "incidenttype": clean_text(props.get("incidentKind")),
                "additionalinfo": props.get("additionalInfo") or [],
                "advice": ", ".join(value for value in advice if value),
                "road": " ".join(part for part in parts if part), "suburb": clean_text(road.get("suburb")),
                "periods": periods or ["Affected: Every day, all day"],
                "otheradvice": clean_text(props.get("otherAdvice")),
                "reportingorg": clean_text(props.get("OrgName")) or "Transport Management Centre",
            }
            data.append(item)
            for boundary, key in zip((1,2,5,10,20,50,100),list(bands)[:7]):
                if distance <= boundary:
                    bands[key] += 1
                    break
            else:
                bands["Dist >100"] += 1
        except (ValueError, TypeError, IndexError, OverflowError):
            skipped += 1
    if source["features"] and not valid:
        raise FeedError("All features are malformed; refusing to report zero incidents")
    return {"data": data, "distances": [bands], "skipped_records": skipped,
            "last_published": seconds(source.get("lastPublished"))}
