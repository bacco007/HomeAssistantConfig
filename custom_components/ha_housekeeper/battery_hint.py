"""Whether a silent device most likely has an empty battery: its last battery reading was low.

A device that runs on a battery and goes quiet has, more often than not, run flat. Home Assistant no
longer shows the battery then, so the last reading of each battery entity is kept (see
``ObservationStore.remember_batteries``): the level of a sensor in percent, and whether a binary sensor
"battery low" was on or a sensor that reports a word said "low". An outage of the device or of one of its entities gets ``battery_hint`` while the
lowest level was at or below the threshold of the batteries page (``{level, at}``), or else while a
"battery low" flag was on (``{level: None, low: True, at}``).
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any, Final

from .battery_kind import excluded
from .hygiene import battery_level, battery_word

RULES: Final = frozenset(
    {
        "device.down",
        "device.mqtt_silent",
        "entity.state_unavailable",
        "entity.state_unknown",
        "entity.stale",
    }
)

# A battery reading: a level in percent, or whether a "battery low" flag is on.
Reading = float | bool


def battery_sensors(objects: list[dict[str, Any]]) -> dict[str, list[str]]:
    """Per device: its battery sensors (in percent or reporting a word) and its binary sensors "battery low"."""
    by_device: dict[str, list[str]] = {}
    for item in objects:
        if (
            item["object_type"] == "entity"
            and item.get("device_class") == "battery"
            and item["object_id"].partition(".")[0] in ("sensor", "binary_sensor")
            and item.get("device_id")
        ):
            by_device.setdefault(item["device_id"], []).append(item["object_id"])
    return by_device


def reading(item: dict[str, Any]) -> Reading | None:
    """What a battery entity reports now: its level, its flag, or None when it reports neither."""
    level, flagged = battery_level(item)
    if level is not None:
        return level
    if flagged:
        return True
    # A binary sensor that is off, or a word like "high", says "not low"; one that is unavailable says nothing.
    if item.get("status") != "active" or excluded(item):
        return None
    if item["object_id"].startswith("binary_sensor.") and item.get("state") == "off":
        return False
    return False if battery_word(item) == "ok" else None


def apply_battery_hints(
    objects: list[dict[str, Any]],
    findings: list[dict[str, Any]],
    last: Callable[[str], tuple[Reading, str] | None],
    threshold: int,
) -> None:
    """Set ``battery_hint`` on the outages of a device whose battery was low when last seen."""
    entities = {o["object_id"]: o for o in objects if o["object_type"] == "entity"}
    sensors = battery_sensors(objects)
    for finding in findings:
        finding.pop("battery_hint", None)
        if finding["rule_id"] not in RULES:
            continue
        device = (
            finding["object_id"]
            if finding["rule_id"].startswith("device.")
            else (entities.get(finding["object_id"]) or {}).get("device_id")
        )
        levels: list[tuple[float, str]] = []
        flags: list[str] = []
        for entity_id in sensors.get(device or "", []):
            now = reading(entities[entity_id])
            seen = (now, "") if now is not None else last(entity_id)
            if seen is None:
                continue
            value, at = seen
            if isinstance(value, bool):
                if value:
                    flags.append(at)
            else:
                levels.append((value, at))
        lowest = min(levels) if levels else None
        if lowest is not None and lowest[0] <= threshold:
            finding["battery_hint"] = {"level": round(lowest[0]), "at": lowest[1] or None}
        elif flags:
            finding["battery_hint"] = {"level": None, "low": True, "at": flags[0] or None}


def battery_levels(objects: list[dict[str, Any]]) -> tuple[dict[str, Reading], set[str]]:
    """The readings the battery entities report now, and every battery entity there is."""
    present = {s for ids in battery_sensors(objects).values() for s in ids}
    entities = {o["object_id"]: o for o in objects if o["object_type"] == "entity"}
    levels: dict[str, Reading] = {}
    for entity_id in present:
        if (now := reading(entities[entity_id])) is not None:
            levels[entity_id] = now
    return levels, present
