"""Aircraft, daily statistics and receiver diagnostic sensors."""
from homeassistant.components.sensor import SensorEntity, SensorStateClass, SensorDeviceClass
from homeassistant.const import EntityCategory, UnitOfLength, UnitOfSpeed
from .entity import ADSBEntity
from .model import legacy_attributes, public_plane


def primary(data):
    return (data.get("primary") or {}).get("flight")


def nearest(data, key):
    value = (data.get("nearest") or {}).get(key)
    return round(value, 1) if isinstance(value, (float, int)) else None


def snapshot(d, key):
    return d.get("daily", {}).get(key)


def snapshot_attrs(d, key):
    return public_plane(snapshot(d, key)) or {}


def label(p):
    return (p.get("flight") or p["hex"]) if p else None


async def async_setup_entry(hass, entry, async_add_entities):
    c = entry.runtime_data
    limit = c.settings["list_limit"]

    def list_attrs(d, key):
        rows = d.get(key, [])
        return {"aircraft": [public_plane(p) for p in rows[:limit]],
                "total": len(rows), "truncated": len(rows) > limit}

    sensors = [
        ADSBSensor(c, "plane_overhead", "Plane Overhead", primary, legacy_attributes_fn,
                   icon="mdi:airplane-alert"),
        ADSBSensor(c, "plane_overhead_detail", "Plane Overhead Detail", primary,
                   lambda d: d.get("details", {}), icon="mdi:airplane-alert", picture=True),
    ]
    for key, name, group in [
        ("aircraft_count", "ADS-B Aircraft Count", "planes"),
        ("aircraft_with_position", "ADS-B Aircraft With Position", "positioned"),
        ("aircraft_nearby", "ADS-B Aircraft Nearby", "nearby"),
        ("aircraft_overhead_count", "ADS-B Aircraft Overhead Count", "overhead"),
        ("aircraft_emergency_count", "ADS-B Aircraft Emergency Count", "emergency"),
        ("aircraft_list", "ADS-B Aircraft List", "planes"),
    ]:
        sensors.append(ADSBSensor(c, key, name, lambda d, g=group: len(d.get(g, [])),
                       (lambda d, g=group: list_attrs(d, g)) if key in
                       ("aircraft_list", "aircraft_nearby", "aircraft_overhead_count", "aircraft_emergency_count") else None,
                       measurement=True))
    for key, name, unit, cls, icon in [
        ("distance", "Distance", UnitOfLength.KILOMETERS, SensorDeviceClass.DISTANCE, "mdi:map-marker-distance"),
        ("altitude", "Altitude", UnitOfLength.FEET, SensorDeviceClass.DISTANCE, "mdi:altimeter"),
        ("speed", "Speed", UnitOfSpeed.KNOTS, SensorDeviceClass.SPEED, "mdi:speedometer"),
        ("bearing", "Bearing", "°", None, "mdi:compass"),
    ]:
        sensors.append(ADSBSensor(c, f"nearest_aircraft_{key}", f"ADS-B Nearest Aircraft {name}",
                       lambda d, k=key: nearest(d, k),
                       lambda d: {"flight": label(d.get("nearest")), "hex": (d.get("nearest") or {}).get("hex")},
                       unit=unit, device_class=cls, icon=icon, measurement=True))
    sensors.append(ADSBSensor(c, "nearest_aircraft", "ADS-B Nearest Aircraft",
                             lambda d: label(d.get("nearest")), lambda d: public_plane(d.get("nearest")) or {}))
    for key, name, field in [
        ("daily_unique_aircraft", "Daily Unique Aircraft", "aircraft"),
        ("daily_unique_flights", "Daily Unique Flights", "flights"),
        ("daily_unique_overhead", "Daily Unique Overhead Aircraft", "overhead"),
    ]:
        sensors.append(ADSBSensor(c, key, f"ADS-B {name}", lambda d, f=field: len(d.get("daily", {}).get(f, [])),
                       lambda d: {"date": d.get("daily", {}).get("day")}, total_increasing=True))
    sensors.extend([
        ADSBSensor(c, "closest_today", "ADS-B Closest Aircraft Today",
                   lambda d: label(snapshot(d, "closest")), lambda d: snapshot_attrs(d, "closest")),
        ADSBSensor(c, "closest_distance_today", "ADS-B Closest Distance Today",
                   lambda d: round(snapshot(d, "closest")["distance"], 1) if snapshot(d, "closest") else None,
                   lambda d: snapshot_attrs(d, "closest"), unit=UnitOfLength.KILOMETERS,
                   device_class=SensorDeviceClass.DISTANCE, measurement=True),
        ADSBSensor(c, "last_overhead", "ADS-B Most Recent Overhead Aircraft",
                   lambda d: label(snapshot(d, "last_overhead")), lambda d: snapshot_attrs(d, "last_overhead")),
        ADSBSensor(c, "receiver_messages", "ADS-B Receiver Messages", lambda d: d.get("messages"),
                   total_increasing=True, diagnostic=True),
        ADSBSensor(c, "adsbdb_status", "ADS-B ADSBdb Status", lambda d: d.get("api_status"),
                   lambda d: {"requests_since_load": d.get("api_requests")}, diagnostic=True),
    ])
    async_add_entities(sensors)


def legacy_attributes_fn(data):
    return legacy_attributes(data.get("primary"))


class ADSBSensor(ADSBEntity, SensorEntity):

    def __init__(self, coordinator, key, name, value, attrs=None, *, unit=None,
                 device_class=None, icon="mdi:airplane", measurement=False,
                 total_increasing=False, diagnostic=False, picture=False):
        super().__init__(coordinator, key, name, icon)
        self.value_fn, self.attrs_fn, self.picture = value, attrs, picture
        if key in ("aircraft_list", "aircraft_nearby", "aircraft_overhead_count", "aircraft_emergency_count"):
            self._unrecorded_attributes = frozenset({"aircraft"})
        elif key == "plane_overhead_detail":
            self._unrecorded_attributes = frozenset({
                "destination_airport", "destination_airport_code", "origin_airport",
                "origin_airport_code", "aircraft_operator", "aircraft_operator_icao",
                "aircraft_operator_iata", "aircraft_operator_callsign", "route_callsign"})
        self._attr_native_unit_of_measurement = unit
        self._attr_device_class = device_class
        if measurement:
            self._attr_state_class = SensorStateClass.MEASUREMENT
        elif total_increasing:
            self._attr_state_class = SensorStateClass.TOTAL_INCREASING
        if diagnostic:
            self._attr_entity_category = EntityCategory.DIAGNOSTIC
        # Explicit object IDs for migration, with normal HA collision handling.
        self.entity_id = f"sensor.{key if key.startswith('plane_') else 'adsb_' + key}"

    @property
    def native_value(self):
        return self.value_fn(self.coordinator.data or {})

    @property
    def extra_state_attributes(self):
        return self.attrs_fn(self.coordinator.data or {}) if self.attrs_fn else None

    @property
    def entity_picture(self):
        if not self.picture:
            return None
        url = (self.coordinator.data or {}).get("details", {}).get("aircraft_photo")
        return url if isinstance(url, str) and url.startswith(("https://", "http://")) else None
