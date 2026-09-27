"""Parse KML while preserving the original PyScript attribute contract."""
from math import asin, cos, isfinite, radians, sin, sqrt
from xml.etree.ElementTree import ParseError
from bs4 import BeautifulSoup
from defusedxml.ElementTree import fromstring
from defusedxml.common import DefusedXmlException

class FeedError(ValueError):
    """The response cannot be interpreted as an outage feed."""

def distance_km(lat1, lon1, lat2, lon2):
    a, b = radians(lat1), radians(lat2)
    h = sin((b-a)/2)**2 + cos(a)*cos(b)*sin(radians(lon2-lon1)/2)**2
    return 6371.0 * 2 * asin(sqrt(max(0.0, min(1.0, h))))

def parse_feed(content, latitude, longitude, radius_km):
    """Return filtered incidents, distance bands, and malformed-record count."""
    content = content[content.find(b"<"):] if b"<" in content else content
    try:
        root = fromstring(content)
    except (ParseError, DefusedXmlException, ValueError) as err:
        raise FeedError("Invalid KML response") from err
    for element in root.iter():
        element.tag = element.tag.rsplit("}", 1)[-1]
    if root.tag != "kml" or root.find("Document") is None:
        raise FeedError("Response is not a KML Document")
    records = root.findall(".//Placemark")
    outages, skipped = [], 0
    bands = {"Dist 0-1": 0, "Dist 1-2": 0, "Dist 2-5": 0, "Dist 5-10": 0, "Dist 10-20": 0}
    if radius_km > 20:
        bands["Dist >20"] = 0
    for mark in records:
        try:
            raw = mark.findtext(".//Point/coordinates", "").strip().split()[0]
            lon_text, lat_text = raw.split(",")[:2]
            lat, lon = float(lat_text), float(lon_text)
            if not (isfinite(lat) and isfinite(lon) and -90 <= lat <= 90 and -180 <= lon <= 180):
                raise ValueError("Invalid coordinates")
            distance = distance_km(latitude, longitude, lat, lon)
            soup = BeautifulSoup(mark.findtext("description", ""), "html.parser")
            # Preserve the two original layouts; ignore formatting-only whitespace.
            values = list(soup.stripped_strings)
            if len(values) == 11:
                start, end, impact, reason, updated = [values[i] for i in (2,4,6,8,10)]
            elif len(values) >= 10:
                start, impact, reason, updated = [values[i] for i in (2,5,7,9)]
                end = ""
            else:
                raise ValueError("Incomplete description")
            if distance > radius_km:
                continue
            for limit, key in zip((1,2,5,10,20), list(bands)[:5]):
                if distance <= limit:
                    bands[key] += 1
                    break
            else:
                bands["Dist >20"] += 1
            outages.append({"id": mark.get("id") or mark.findtext("id", ""),
                "coord": f"{lat_text}, {lon_text}", "dist_km": str(round(distance, 2)),
                "starttime": start, "endtime": end, "customers_impacted": impact,
                "reason": reason, "lastupdate": updated})
        except (ValueError, IndexError, TypeError):
            skipped += 1
    if records and skipped == len(records):
        raise FeedError("All placemarks are malformed; refusing to report zero outages")
    return {"data": outages, "distances": [bands], "skipped_records": skipped}
