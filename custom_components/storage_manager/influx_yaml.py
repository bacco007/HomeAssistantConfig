"""What the user's own ``influxdb:`` lines in configuration.yaml mean.

Most people set up InfluxDB there. Since 2026.3 Home Assistant takes over the
connection into its dialog, but reads from YAML which entities are sent, under
which name and how often it tries again. The panel says this in words. The
lines are only read, never changed, and no user, password or token of theirs
gets into an answer.
"""

from __future__ import annotations

from collections.abc import Collection, Mapping
import logging
from typing import Any, TypedDict

from homeassistant.helpers.entityfilter import (
    INCLUDE_EXCLUDE_BASE_FILTER_SCHEMA,
    EntityFilter,
    convert_include_exclude_filter,
)

_LOGGER = logging.getLogger(__name__)

CONNECTION = (
    *("api_version", "host", "path", "port", "ssl", "verify_ssl", "ssl_ca_cert"),
    *("username", "password", "database", "token", "organization", "bucket"),
)
# measurement_attr, and what the panel calls it
NAMED_BY = {"unit_of_measurement": "unit", "domain__device_class": "kind", "entity_id": "entity"}


class Names(TypedDict):
    """What one side of a filter names."""

    domains: list[str]
    entity_globs: list[str]
    entities: list[str]


class Sides(TypedDict):
    """What a filter includes and excludes."""

    include: Names
    exclude: Names


class Own(TypedDict):
    """The user's own lines, and how Home Assistant's connection stands beside them."""

    # as they are in YAML; None: there are none, or they could not be read (then ``filtered``)
    own: dict[str, Any] | None
    filtered: bool
    # connected in Home Assistant's dialog, and whether that runs; None: not known
    dialog: bool
    sending: bool | None


class Meaning(TypedDict):
    """The lines in terms of the panel."""

    # None: Home Assistant does not take the filter
    filter: Sides | None
    total: int
    sent: int | None
    gone: list[str]
    table: str
    table_name: str | None
    # the name for what has no unit or kind; None: the entity's own
    table_else: str | None
    precision: str | None
    exceptions: int
    tags: int
    ignored_attributes: int
    # 0: what InfluxDB misses while it is away is gone after half a minute
    retries: int


def names_connection(own: Mapping[str, Any]) -> bool:
    """Whether the lines say where InfluxDB is, or only what is sent."""
    return any(key in own for key in CONNECTION)


def _names(side: Mapping[str, Any]) -> Names:
    return {
        "domains": list(side["domains"]),
        "entity_globs": list(side["entity_globs"]),
        "entities": list(side["entities"]),
    }


def _filter(own: Mapping[str, Any]) -> tuple[EntityFilter, Sides] | None:
    """Home Assistant's own filter for these lines; None: it would not take them."""
    try:
        checked = INCLUDE_EXCLUDE_BASE_FILTER_SCHEMA(
            {key: own[key] for key in ("include", "exclude") if own.get(key)}
        )
        return convert_include_exclude_filter(checked), {
            "include": _names(checked["include"]),
            "exclude": _names(checked["exclude"]),
        }
    except Exception as err:  # noqa: BLE001 - voluptuous or probatio, by version
        _LOGGER.debug("Home Assistant would not take this InfluxDB filter: %s", err)
        return None


def names(own: Mapping[str, Any]) -> Sides | None:
    """What these lines include and exclude, by kind; None: Home Assistant would not take them."""
    found = _filter(own)
    return found[1] if found else None


def sends(merged: Mapping[str, Any]) -> EntityFilter | None:
    """Whether an entity is sent, by these lines; None: Home Assistant would not take them."""
    found = _filter(merged)
    return found[0] if found else None


def is_empty(filtered: Sides) -> bool:
    """Whether a filter names nothing at all."""
    return not any((*filtered["include"].values(), *filtered["exclude"].values()))


def _count(value: Any) -> int:
    if isinstance(value, dict | list):
        return len(value)
    return 1 if value else 0


def meaning(
    own: Mapping[str, Any],
    present: Collection[str],
    known: Collection[str] | None,
    merged: Mapping[str, Any] | None = None,
) -> Meaning:
    """The lines in terms of the panel.

    ``present``: the entities with a state. ``known``: all there are, also
    without one; None while that cannot be said. ``merged``: with the lines of
    our own file; they decide what is sent.
    """
    found = _filter(own)
    by_kind = found[1] if found else None
    named = {*by_kind["include"]["entities"], *by_kind["exclude"]["entities"]} if by_kind else set()
    one = own.get("override_measurement")
    retries = (merged or own).get("max_retries")
    sends_it = sends(own if merged is None else merged) if found else None
    return {
        "filter": by_kind,
        "total": len(present),
        "sent": sum(map(sends_it, present)) if sends_it else None,
        "gone": sorted(named - set(known)) if known is not None else [],
        "table": "one" if one else NAMED_BY.get(own.get("measurement_attr") or "", "unit"),
        "table_name": str(one) if one else None,
        "table_else": str(rest) if (rest := own.get("default_measurement")) and not one else None,
        "precision": str(own["precision"]) if own.get("precision") else None,
        "exceptions": sum(
            _count(own.get(key))
            for key in ("component_config", "component_config_domain", "component_config_glob")
        ),
        "tags": _count(own.get("tags")) + _count(own.get("tags_attributes")),
        "ignored_attributes": _count(own.get("ignore_attributes")),
        "retries": retries if isinstance(retries, int) else 0,
    }
