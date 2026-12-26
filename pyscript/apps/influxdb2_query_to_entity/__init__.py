#!/usr/bin/env python
"""Execute InfluxDB queries without blocking the Home Assistant event loop."""


@pyscript_compile
def _query_influxdb(url, token, org, query):
    """Run the full synchronous client lifecycle in an executor."""
    from influxdb_client import InfluxDBClient

    points = {}
    last_point = None

    # The original client uses a 10-second HTTP timeout by default.
    with InfluxDBClient(url=url, token=token, org=org, timeout=10000) as client:
        response = client.query_api().query(query)
        for table in response:
            for record in table.records:
                last_point = record.get_value()
                points[record.get_time().isoformat()] = last_point

    # Only plain result data crosses back into Pyscript.
    return points, last_point


@service
def influxdb2_query_to_entity(
    query=None, entity_id=None, unit_of_measurement=None, friendly_name=None, icon=None
):
    """yaml
    name: InfluxDB2 query to entity
    description: Home Assistant service to send query InfluxDB and place response points into an entity as attributes in the form of key and value pairs.
    fields:
      query:
        name: Query
        description: InfluxDB query. The Flux query should return records with a timestamp and value.
        example: 'from(bucket: "homeassistant") |> range(start: -30d) |> filter(fn: (r) => r._field == "value") |> limit(n: 10)'
        required: true
        selector:
          text:
      entity_id:
        name: Entity ID
        description: Entity in Home Assistant to create or update
        example: sensor.octopus_electricity_consumption_30days
        required: true
        selector:
          entity:
      unit_of_measurement:
        name: Unit of measurement
        description: If specified, add the entity attribute unit_of_measurement with the value
        example: kWh
        required: false
        selector:
          text:
      friendly_name:
        name: Friendly name
        description: If specified, add the entity attribute friendly_name with the value
        example: Import
        required: false
        selector:
          text:
      icon:
        name: Icon
        description: If specified, add the entity attribute icon with the value
        example: mdi:flash
        required: false
        selector:
          text:"""

    if not query or not entity_id:
        log.error("Both query and entity_id are required")
        return

    url = get_config("url")
    token = get_config("token")
    org = get_config("org")
    if not url or not token or not org:
        log.error("Incomplete InfluxDB configuration; entity left unchanged")
        return

    try:
        points, last_point = task.executor(_query_influxdb, url, token, org, query)
    except Exception as exc:
        # Do not dump query contents, tokens or entire response objects.
        log.error(f"InfluxDB query failed for {entity_id}: {type(exc).__name__}")
        raise

    attributes = {}
    if unit_of_measurement:
        attributes["unit_of_measurement"] = unit_of_measurement
    if friendly_name:
        attributes["friendly_name"] = friendly_name
    if icon:
        attributes["icon"] = icon
    attributes.update(points)

    if last_point is None:
        log.warning(
            f"InfluxDB returned no final value for {entity_id}; setting unknown"
        )
        state.set(entity_id, value="unknown", new_attributes=attributes)
        return

    state.set(entity_id, value=last_point, new_attributes=attributes)


def get_config(name):
    value = pyscript.app_config.get(name)
    if value is None:
        log.error('"' + name + '" is required but not defined in Pyscript config')
    return value


@time_trigger("startup")
def load():
    log.info(f"app has started")
    get_config("url")
    get_config("token")
    get_config("org")
