"""Ready-made template entities for entities whose attributes fill the database.

An entity with large or fast-changing attributes writes a new attribute row
again and again. The usual fix: record a template entity that carries only
the state (and, if needed, one or two attributes as their own entities), and
stop recording the original. This module builds that YAML.
"""

from __future__ import annotations

import re
from typing import Any, TypedDict

from homeassistant.components.sensor import SensorDeviceClass, SensorStateClass
from homeassistant.util import slugify
import yaml

from .compat import BinarySensorDeviceClass

# domains whose state is on/off: a binary sensor fits better than a sensor
BINARY_DOMAINS = frozenset(
    {"binary_sensor", "switch", "light", "fan", "input_boolean", "automation", "siren"}
)
UNIQUE_PREFIX = "storage_manager"
SENSOR_DEVICE_CLASSES = frozenset(str(c) for c in SensorDeviceClass)
SENSOR_STATE_CLASSES = frozenset(str(c) for c in SensorStateClass)
BINARY_DEVICE_CLASSES = frozenset(str(c) for c in BinarySensorDeviceClass)
_SOURCE = re.compile(r"(?:has_value|states|is_state)\('((?:[^'\\]|\\.)+)'")
_ATTRIBUTE = re.compile(r"state_attr\('((?:[^'\\]|\\.)+)', '((?:[^'\\]|\\.)+)'\)")
SUFFIX = {"de": "Verlauf", "en": "history"}


class _Dumper(yaml.SafeDumper):
    """Templates in double quotes and on one line, as people write them."""


def _str(dumper: yaml.SafeDumper, value: str) -> yaml.ScalarNode:
    style = '"' if "{{" in value else None
    return dumper.represent_scalar("tag:yaml.org,2002:str", value, style=style)


_Dumper.add_representer(str, _str)


def _slug(text: str) -> str:
    return slugify(text) or "x"


def _quote(value: str) -> str:
    """An entity id or attribute name inside a Jinja string literal."""
    return value.replace("\\", "\\\\").replace("'", "\\'")


class Parsed(TypedDict):
    """A lean copy: its YAML blocks and the entities it makes."""

    blocks: list[dict[str, Any]]
    # those kept as entities of their own
    attributes: list[str]
    entity_ids: list[str]


class Built(TypedDict):
    """A new lean copy."""

    yaml: str
    entity_ids: list[str]
    blocks: list[dict[str, Any]]


def build(
    entity_id: str,
    *,
    name: str,
    attributes: dict[str, Any],
    extra: list[str],
    language: str,
) -> Built:
    """YAML for a lean copy of ``entity_id`` plus one entity per wanted attribute.

    ``attributes`` are the entity's current state attributes, ``extra`` the
    attribute names to keep as entities of their own. Returns the YAML text
    and the entity ids the new entities will most likely get.
    """
    domain, object_id = entity_id.split(".", 1)
    suffix = SUFFIX.get(language.split("-", 1)[0], SUFFIX["en"])
    source = _quote(entity_id)
    binary = domain in BINARY_DOMAINS
    main_name = f"{name} ({suffix})"
    main: dict[str, Any] = {
        "name": main_name,
        "unique_id": f"{UNIQUE_PREFIX}_{object_id}_state",
    }
    # only classes a template entity accepts: an invalid one (a media player's
    # "tv", a cover's "garage") makes Home Assistant drop the whole block
    device_class = attributes.get("device_class")
    if binary:
        if domain == "binary_sensor" and device_class in BINARY_DEVICE_CLASSES:
            main["device_class"] = device_class
        main["state"] = f"{{{{ is_state('{source}', 'on') }}}}"
    else:
        if attributes.get("unit_of_measurement"):
            main["unit_of_measurement"] = attributes["unit_of_measurement"]
        if device_class in SENSOR_DEVICE_CLASSES:
            main["device_class"] = device_class
        if attributes.get("state_class") in SENSOR_STATE_CLASSES:
            main["state_class"] = attributes["state_class"]
        main["state"] = f"{{{{ states('{source}') }}}}"
    main["availability"] = f"{{{{ has_value('{source}') }}}}"
    sensors: list[dict[str, Any]] = []
    blocks: list[dict[str, Any]] = []
    if binary:
        blocks.append({"binary_sensor": [main]})
    else:
        sensors.append(main)
    new_ids = [f"{'binary_sensor' if binary else 'sensor'}.{_slug(main_name)}"]
    for attribute in extra:
        attr_name = f"{name} {attribute.replace('_', ' ')}"
        quoted = _quote(attribute)
        sensors.append(
            {
                "name": attr_name,
                "unique_id": f"{UNIQUE_PREFIX}_{object_id}_{_slug(attribute)}",
                "state": f"{{{{ state_attr('{source}', '{quoted}') }}}}",
                "availability": f"{{{{ state_attr('{source}', '{quoted}') is not none }}}}",
            }
        )
        new_ids.append(f"sensor.{_slug(attr_name)}")
    if sensors:
        blocks.insert(0, {"sensor": sensors})
    return {"yaml": render(blocks), "entity_ids": new_ids, "blocks": blocks}


def render(blocks: list[dict[str, Any]]) -> str:
    """The ``template:`` YAML for a list of template blocks."""
    return yaml.dump(
        {"template": blocks},
        Dumper=_Dumper,
        sort_keys=False,
        allow_unicode=True,
        default_flow_style=False,
        width=10000,
    )


def unique_ids(blocks: list[dict[str, Any]]) -> list[str]:
    """The unique ids of all entities in a list of template blocks."""
    return [
        str(entity["unique_id"])
        for block in blocks
        for entities in block.values()
        for entity in entities
        if "unique_id" in entity
    ]


def _unquote(value: str) -> str:
    return value.replace("\\'", "'").replace("\\\\", "\\")


def parse(blocks: list[dict[str, Any]]) -> dict[str, Parsed]:
    """Group template blocks written by Storage Manager by their original entity.

    The inverse of ``build`` for a package file whose store was lost: the
    original is read from the templates (``has_value('…')``, ``state_attr('…',
    '…')``). Entities that are not Storage Manager's copies are left out.
    """
    out: dict[str, Parsed] = {}
    # by original and kind of entity: the block of each
    by_kind: dict[tuple[str, str], list[dict[str, Any]]] = {}
    for block in blocks:
        if not isinstance(block, dict):
            continue
        for kind, entities in block.items():
            for entity in entities if isinstance(entities, list) else []:
                if not isinstance(entity, dict) or not str(entity.get("unique_id", "")).startswith(
                    f"{UNIQUE_PREFIX}_"
                ):
                    continue
                text = f"{entity.get('state', '')} {entity.get('availability', '')}"
                attribute = _ATTRIBUTE.search(text)
                match = attribute or _SOURCE.search(text)
                if match is None:
                    continue
                source = _unquote(match.group(1))
                entry = out.setdefault(source, {"blocks": [], "attributes": [], "entity_ids": []})
                if (source, kind) not in by_kind:
                    by_kind[source, kind] = []
                    entry["blocks"].append({kind: by_kind[source, kind]})
                by_kind[source, kind].append(entity)
                if attribute is not None:
                    entry["attributes"].append(_unquote(attribute.group(2)))
                entry["entity_ids"].append(f"{kind}.{_slug(str(entity.get('name', '')))}")
    return out
