"""Join Hazard Watch alerts and geographic points defensively."""
import json
from math import asin, cos, isfinite, radians, sin, sqrt

class FeedError(ValueError):
    """The endpoint did not return a usable feed."""

def distance_km(lat1, lon1, lat2, lon2):
    a,b=radians(lat1),radians(lat2)
    h=sin((b-a)/2)**2+cos(a)*cos(b)*sin(radians(lon2-lon1)/2)**2
    return 12742*asin(sqrt(max(0.0,min(1.0,h))))

def _identifier(value):
    return value if isinstance(value,str) and value.strip() else None

def _points(geometry, depth=0):
    if not isinstance(geometry,dict) or depth > 16:
        return
    if geometry.get('type')=='Point':
        coords=geometry.get('coordinates')
        if isinstance(coords,list) and len(coords)>=2:
            try:
                lon,lat=float(coords[0]),float(coords[1])
                if not isinstance(coords[0],bool) and not isinstance(coords[1],bool) and isfinite(lon) and isfinite(lat) and -180<=lon<=180 and -90<=lat<=90:
                    yield lon,lat
            except (ValueError,TypeError,OverflowError):
                pass
    elif geometry.get('type')=='GeometryCollection':
        geometries=geometry.get('geometries')
        if isinstance(geometries,list):
            # Prefer the original script's second geometry if it is a Point.
            ordered=list(geometries)
            if len(ordered)>1 and isinstance(ordered[1],dict) and ordered[1].get('type')=='Point':
                ordered.insert(0,ordered.pop(1))
            for part in ordered:
                yield from _points(part,depth+1)

def _info(value):
    if isinstance(value,dict):
        return value
    if isinstance(value,list):
        records=[v for v in value if isinstance(v,dict)]
        return next((v for v in records if str(v.get('language','')).lower().startswith('en')),records[0] if records else {})
    return {}

def _parameters(value):
    if isinstance(value,dict):
        return value
    if isinstance(value,list):
        return {v['valueName']:v.get('value') for v in value if isinstance(v,dict) and isinstance(v.get('valueName'),str)}
    return {}

def _unknown(value):
    return 'Unknown' if value is None or value=='' else value

def _details(identifier,alert):
    info=_info(alert.get('info')); params=_parameters(info.get('parameter'))
    result={'identifier':identifier,'hazard_sent':alert.get('sent'),'hazard_status':alert.get('status'),'hazard_msgtype':alert.get('msgType')}
    for target,key in {'hazard_eventtype':'event','hazard_responsetype':'responseType','hazard_severity':'severity','hazard_urgency':'urgency','hazard_sender':'senderName'}.items():
        result[target]=_unknown(info.get(key))
    for target,key in {'hazard_warninglevel':'AustralianWarningSystem:WarningLevel','hazard_warningaction':'AustralianWarningSystem:CallToAction','hazard_location':'AffectedLocation','hazard_nextupdate':'NextUpdateDate'}.items():
        result[target]=_unknown(params.get(key))
    return result

def _invalid_constant(value):
    raise ValueError('Invalid JSON numeric constant')

def parse_feed(content,latitude,longitude,radius_km):
    try:
        source=json.loads(content,parse_constant=_invalid_constant)
    except (ValueError,UnicodeError,RecursionError) as err:
        raise FeedError('Invalid JSON response') from err
    if not isinstance(source,dict) or not isinstance(source.get('alerts'),list) or not isinstance(source.get('geojson'),dict):
        raise FeedError('Response must contain alerts and geojson')
    geojson=source['geojson']; features=geojson.get('features')
    if not isinstance(features,list) or geojson.get('type','FeatureCollection')!='FeatureCollection':
        raise FeedError('Invalid GeoJSON feature collection')
    locations={}; skipped=0; valid_features=0
    for feature in features:
        if not isinstance(feature,dict) or not isinstance(feature.get('properties'),dict):
            skipped+=1; continue
        identifier=_identifier(feature['properties'].get('alertIdentifier'))
        point=next(_points(feature.get('geometry')),None)
        if not identifier or point is None:
            skipped+=1; continue
        valid_features+=1
        lon,lat=point
        distance=distance_km(latitude,longitude,lat,lon)
        if distance<=radius_km and (identifier not in locations or distance<locations[identifier][0]):
            locations[identifier]=(distance,{'identifier':identifier,'coord_lng':lon,'coord_lat':lat,'distance_to_locn':round(distance,2)})
    if features and not valid_features:
        raise FeedError('All geographic features are malformed or lack supported points')
    alerts={}; skipped_alerts=0
    for alert in source['alerts']:
        if not isinstance(alert,dict) or not (identifier:=_identifier(alert.get('identifier'))):
            skipped_alerts+=1; continue
        # Last duplicate wins, matching the original merge behavior.
        alerts[identifier]=alert
    if source['alerts'] and not alerts:
        raise FeedError('All alert records are malformed')
    # Preserve alert order, then append locations without a matching alert.
    ordered=[identifier for identifier in alerts if identifier in locations]
    ordered.extend(identifier for identifier in locations if identifier not in alerts)
    data=[{**_details(identifier,alerts.get(identifier,{})),**locations[identifier][1]} for identifier in ordered]
    return {'data':data,'skipped_records':skipped,'skipped_alerts':skipped_alerts,
            'unmatched_locations':sum(identifier not in alerts for identifier in locations)}
