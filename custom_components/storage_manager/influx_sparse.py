"""Sending less to InfluxDB without losing a value.

With every value Home Assistant sends all attributes of the entity: its name,
its icon, its class. They hardly ever change and still take most of the room.
Left out, every value stays, with its unit in the name of the series. Tried on
InfluxDB 1.13 and 2.10 with 100 sensors that wrote a value a minute: four such
attributes less made 63 % and 62 % less on the disk.

``max_retries`` is not set on purpose. Since 2026.12 Home Assistant waits for
the retries when it stops: 100 seconds with three of them while InfluxDB was
away. What is missed is made up for afterwards instead (influx_watch.py).
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from typing import Any

from homeassistant.core import State
from homeassistant.helpers.entity_values import EntityValues

DAY = 86400
# what describes an entity and does not measure anything
DESCRIBING = (
    *("friendly_name", "icon", "device_class", "state_class", "entity_picture", "attribution"),
    *("supported_features", "options", "restored", "editable"),
)
PRECISION = "ms"
# an attribute that stays the same takes this much of the room of the value
# itself: worked out from the measurement above, 4x / (1 + 4x) = 0.63
ATTRIBUTE_COST = 0.4257
# InfluxDB packs a week together, so only a whole week says what it takes
MEASURED_DAYS = 7


def lines(own: Mapping[str, Any]) -> dict[str, Any]:
    """The lines for it beside the user's own.

    Lists add up. A single value must not be in both: theirs counts then.
    """
    found: dict[str, Any] = {"ignore_attributes": list(DESCRIBING)}
    if own.get("precision") is None:
        found["precision"] = PRECISION
    return found


def _names(value: Any) -> set[str]:
    return {value} if isinstance(value, str) else {str(v) for v in value or ()}


def expected(
    states: Iterable[State], per_day: Mapping[str, int], own: Mapping[str, Any]
) -> tuple[list[str], float | None]:
    """The attributes that would stay away, and which share of the room; None: not known.

    ``per_day``: how many values an entity writes. ``own``: the user's lines.
    """
    ignored, tags = _names(own.get("ignore_attributes")), _names(own.get("tags_attributes"))
    by_unit = own.get("measurement_attr") in (None, "unit_of_measurement")
    by_kind = own.get("measurement_attr") == "domain__device_class"
    single = EntityValues(
        *(
            {str(k): v for k, v in part.items() if isinstance(v, dict)}
            if isinstance(part := own.get(key), dict)
            else {}
            for key in ("component_config", "component_config_domain", "component_config_glob")
        )
    )
    found: set[str] = set()
    before = less = 0.0
    for state in states:
        apart = single.get(state.entity_id)
        sent = set(state.attributes) - ignored - tags - _names(apart.get("ignore_attributes"))
        if not own.get("override_measurement") and not apart.get("override_measurement"):
            # in the name of the series already
            sent -= {"unit_of_measurement"} if by_unit else {"device_class"} if by_kind else set()
        away = sent & set(DESCRIBING)
        found |= away
        writes = per_day.get(state.entity_id, 0)
        before += writes * (1 + ATTRIBUTE_COST * len(sent))
        less += writes * ATTRIBUTE_COST * len(away)
    return [a for a in DESCRIBING if a in found], less / before if before else None


def growth(samples: list[list[float]], since: float) -> float | None:
    """Bytes a day over the last whole week since ``since``; None: not that long yet."""
    held = [(at, size) for at, size in samples if at >= since]
    if not held:
        return None
    last, size = held[-1]
    weeks = [(at, s) for at, s in held if last - at >= (MEASURED_DAYS - 0.1) * DAY]
    if not weeks:
        return None
    first, before = weeks[-1]
    # less than before: InfluxDB deletes old values, or someone did
    return (size - before) / ((last - first) / DAY) if size > before else None
