"""RB05 room preferences observed in MyDyson MQTT exchanges.

Keep this protocol separate from HA entities. Unknown formats fail closed rather
than overwriting room preferences with guessed defaults.
"""

from __future__ import annotations

import copy
import json
import logging
import math
from typing import Any

_LOGGER = logging.getLogger(__name__)

MODE_CODES = {
    "vacuum_only": 0,
    "vacuum_and_mop": 1,
    "mop_only": 2,
    "vacuum_then_mop": 3,
}

# Other per-room settings, decoded by changing one MyDyson setting at a time
# and reading the room preferences back (RB05, 2026-10). Values are written
# into the same row as the cleaning mode; settings not listed are preserved.
VACUUM_POWER_CODES = {"auto": 0, "boost": 1, "quiet": 2, "quick": 3}
HYDRATION_CODES = {"very_low": 99, "low": 0, "medium": 1, "high": 2}
WASH_REPETITION_CODES = {1: 0, 2: 1}

# Setting name -> (room row index, option -> code)
ROOM_SETTINGS: dict[str, tuple[int, dict[Any, int]]] = {
    "cleaning_mode": (3, MODE_CODES),
    "vacuum_power": (4, VACUUM_POWER_CODES),
    "hydration": (5, HYDRATION_CODES),
    "wash_repetitions": (6, WASH_REPETITION_CODES),
}

# Preferences are only written while the robot is docked or finished.
# A docked robot with a full battery reports INACTIVE_DISCHARGING.
IDLE_STATES = frozenset(
    {
        "INACTIVE_CHARGING",
        "INACTIVE_CHARGED",
        "INACTIVE_DISCHARGING",
        "FULL_CLEAN_FINISHED",
    }
)


def target_rectangle_points(rectangle: Any) -> list[dict[str, float]]:
    """Validate a rectangle in robot metres and return its ordered corners."""
    if not isinstance(rectangle, list | tuple) or len(rectangle) != 4:
        raise ValueError("Rectangle must contain four coordinates")
    try:
        valid = all(
            not isinstance(value, bool)
            and isinstance(value, int | float)
            and math.isfinite(value)
            for value in rectangle
        )
    except OverflowError as err:
        raise ValueError("Rectangle coordinates must be finite numbers") from err
    if not valid:
        raise ValueError("Rectangle coordinates must be finite numbers")
    xmin, ymin, xmax, ymax = rectangle
    if xmin >= xmax or ymin >= ymax:
        raise ValueError("Rectangle must have positive width and height")
    return [
        {"x": xmin, "y": ymin},
        {"x": xmin, "y": ymax},
        {"x": xmax, "y": ymax},
        {"x": xmax, "y": ymin},
    ]


def validate_preferences(data: dict[str, Any]) -> list[list[Any]]:
    """Validate the captured response layout before reading or writing it."""
    rows = data.get("room")
    if not isinstance(rows, list) or not rows:
        raise ValueError("No room preferences returned")
    ids = set()
    for row in rows:
        if (
            not isinstance(row, list)
            or len(row) != 12
            or type(row[0]) is not int
            or row[0] in ids
            or not isinstance(row[1], str)
            or type(row[3]) is not int
        ):
            raise ValueError("Unrecognized RB05 room preference format")
        ids.add(row[0])
    return rows


def room_name(row: list[Any]) -> str:
    """Return a room's display name, decoding MyDyson's JSON-encoded labels."""
    if not row[1].startswith("{"):
        return row[1]
    label = json.loads(row[1])
    if not isinstance(label, dict) or not isinstance(label.get("name"), str):
        raise ValueError("Unrecognized encoded room name")
    return label["name"]


def decode_room_settings(row: list[Any]) -> dict[str, Any]:
    """Return a row's known settings; unknown codes are reported as None."""
    decoded: dict[str, Any] = {}
    for setting, (index, codes) in ROOM_SETTINGS.items():
        reverse = {code: option for option, code in codes.items()}
        decoded[setting] = reverse.get(row[index])
    return decoded


def _normalize_settings(value: Any) -> dict[str, Any]:
    """Accept a bare cleaning mode or a mapping of settings, and validate it."""
    settings = {"cleaning_mode": value} if isinstance(value, str) else value
    if not isinstance(settings, dict) or not settings:
        raise ValueError(f"Invalid room settings: {value}")
    normalized: dict[str, Any] = {}
    for setting, option in settings.items():
        if setting not in ROOM_SETTINGS:
            raise ValueError(f"Unknown room setting: {setting}")
        if setting == "wash_repetitions" and isinstance(option, str):
            option = int(option) if option.strip().isdigit() else option
        if option not in ROOM_SETTINGS[setting][1]:
            raise ValueError(f"Unknown {setting}: {option}")
        normalized[setting] = option
    return normalized


def resolve_room_settings(
    preferences: dict[str, Any], room_settings: dict[Any, Any]
) -> dict[int, dict[str, Any]]:
    """Map room ids or display names to validated settings; unknown rooms fail."""
    rows = validate_preferences(preferences)
    by_id = {row[0]: row for row in rows}
    by_name: dict[str, int] = {}
    for row in rows:
        by_name.setdefault(room_name(row).casefold(), row[0])
    resolved: dict[int, dict[str, Any]] = {}
    for key, value in room_settings.items():
        settings = _normalize_settings(value)
        text = str(key).strip()
        if text.isdigit() and int(text) in by_id:
            room_id = int(text)
        elif text.casefold() in by_name:
            room_id = by_name[text.casefold()]
        else:
            raise ValueError(f"Unknown room: {key}")
        resolved[room_id] = settings
    return resolved


def resolve_room_modes(
    preferences: dict[str, Any], room_modes: dict[Any, str]
) -> dict[int, str]:
    """Map room ids or display names to mode options; unknown rooms fail."""
    for option in room_modes.values():
        if option not in MODE_CODES:
            raise ValueError(f"Unknown cleaning mode: {option}")
    return {
        room_id: settings["cleaning_mode"]
        for room_id, settings in resolve_room_settings(preferences, room_modes).items()
    }


def settings_match(row: list[Any], settings: dict[str, Any]) -> bool:
    """True when a read-back row carries every requested setting."""
    return all(
        row[ROOM_SETTINGS[name][0]] == ROOM_SETTINGS[name][1][option]
        for name, option in settings.items()
    )


def room_settings_payload(
    map_id: int, preferences: dict[str, Any], changes: dict[int, dict[str, Any]]
) -> dict[str, Any]:
    """Change listed settings of listed rooms; everything else is preserved."""
    rows = copy.deepcopy(validate_preferences(preferences))
    if any(row[11] != 0 for row in rows):
        raise ValueError("Unsupported RB05 preference flags")
    if "uv_switch" not in preferences and preferences.get("material") == []:
        # The RB07 reports prefer_on 0, an empty material list and no UV
        # settings. MyDyson still writes prefer_type 1 with UV on for every
        # room (captured 2026-11), so write what the app writes.
        uv = [[row[0], 1] for row in rows]
    else:
        # prefer_on is not checked: since the RB05 Matter firmware
        # (RB05PR.01.109.6314, 2026-12) the robot reports 0 after every run and
        # MyDyson writes the rows again before each start.
        uv = preferences.get("uv_switch")
        if not isinstance(uv, list) or any(
            not isinstance(item, list) or len(item) != 2 for item in uv
        ):
            raise ValueError("Missing or malformed UV preferences")
    if unknown := set(changes) - {row[0] for row in rows}:
        raise ValueError(f"Unknown room ids: {sorted(unknown)}")
    for row in rows:
        # MyDyson sends eleven fields, normalizes response field 2 to zero,
        # and converts encoded room labels to their display names.
        row.pop()
        row[2] = 0
        for setting, option in changes.get(row[0], {}).items():
            index, codes = ROOM_SETTINGS[setting]
            row[index] = codes[option]
        row[1] = room_name(row)
    return {
        "map_id": map_id,
        "prefer_type": 1,
        "room_preference": rows,
        "uv_switch": copy.deepcopy(uv),
    }


def room_modes_payload(
    map_id: int, preferences: dict[str, Any], room_modes: dict[int, str]
) -> dict[str, Any]:
    """Change listed rooms on this map; other rooms keep their current mode."""
    return room_settings_payload(
        map_id,
        preferences,
        {room_id: {"cleaning_mode": mode} for room_id, mode in room_modes.items()},
    )


def mode_payload(
    map_id: int, preferences: dict[str, Any], option: str
) -> dict[str, Any]:
    """Change all rooms on this map, preserving unrelated writable fields."""
    rows = validate_preferences(preferences)
    return room_modes_payload(map_id, preferences, {row[0]: option for row in rows})


async def read_preferences(device: Any) -> tuple[int, dict[str, Any]]:
    """Read preferences for the robot's unambiguous current map."""
    maps = await device.send_jdm_command("service.get_map_list", {})
    current = [m for m in maps.get("map_list", []) if m.get("cur") is True]
    if len(current) != 1 or type(current[0].get("id")) is not int:
        raise ValueError("No unambiguous current RB05 map")
    map_id = current[0]["id"]
    preferences = await device.send_jdm_command(
        "service.get_preference", {"map_id": map_id}
    )
    validate_preferences(preferences)
    plan = get_room_plan(device)
    await plan.async_load()
    return map_id, plan.fill_missing(map_id, preferences)


async def arm_room_preferences(device: Any) -> bool:
    """Re-send the robot's current room rows just before a START.

    Since the RB05 Matter firmware the robot uses its per-room rows only for a
    run that follows a ``service.set_preference`` (it then reports
    ``custom_type`` 1); after each run it falls back to the whole-home setting.
    MyDyson, and the robot's own Matter handling, write the rows right before
    every start (captured 2026-12-06), so do the same. Returns True when the
    rows were written; a failure is logged and the start goes ahead.
    """
    try:
        map_id, preferences = await read_preferences(device)
        payload = get_room_plan(device).apply(
            map_id, room_settings_payload(map_id, preferences, {})
        )
    except (RuntimeError, ValueError, TimeoutError) as err:
        _LOGGER.warning("Could not read room settings before the start: %s", err)
        return False
    try:
        await device.send_jdm_command("service.set_preference", payload)
    except RuntimeError as err:
        # Some RB05 replies use a non-zero code on success.
        _LOGGER.debug("set_preference reply before start: %s", err)
    except TimeoutError as err:
        _LOGGER.warning("Room settings not confirmed before the start: %s", err)
        return False
    return True


class RoomPlan:
    """The room rows HA last wrote, per map.

    Since the Matter firmware the robot does not keep them: a Matter start
    replaces the list with just that run's rooms, and MyDyson rewrites it
    before each of its own starts. HA keeps its own copy and sends it again
    before each START it makes.
    """

    def __init__(self, hass: Any, serial: str) -> None:
        """Create an empty plan; ``async_load`` fills it from storage."""
        self._store: Any = None
        from homeassistant.core import HomeAssistant

        if isinstance(hass, HomeAssistant):
            from homeassistant.helpers.storage import Store

            self._store = Store(hass, 1, f"hass_dyson.room_plan.{serial}")
        self._plans: dict[str, dict[str, dict[str, Any]]] = {}
        self._loaded = False

    async def async_load(self) -> None:
        """Load the stored plan once."""
        if self._loaded:
            return
        self._loaded = True
        if self._store is not None:
            stored = await self._store.async_load()
            if isinstance(stored, dict):
                self._plans = stored

    def remember(self, payload: dict[str, Any]) -> None:
        """Record the rows of a set_preference HA sent."""
        rows = payload.get("room_preference")
        map_id = payload.get("map_id")
        if map_id is None or not isinstance(rows, list):
            return
        uv = {
            str(item[0]): item[1]
            for item in payload.get("uv_switch") or []
            if isinstance(item, list) and len(item) == 2
        }
        plan = self._plans.setdefault(str(map_id), {})
        for row in rows:
            if isinstance(row, list) and len(row) == 11 and type(row[0]) is int:
                plan[str(row[0])] = {"row": list(row), "uv": uv.get(str(row[0]))}
        if self._store is not None:
            self._store.async_delay_save(lambda: self._plans, 2)

    def rooms(self, map_id: int) -> dict[str, dict[str, Any]]:
        """Planned rooms of one map."""
        return self._plans.get(str(map_id), {})

    def fill_missing(self, map_id: int, preferences: dict[str, Any]) -> dict[str, Any]:
        """Add planned rooms the robot's reply no longer lists."""
        planned = self.rooms(map_id)
        present = {row[0] for row in preferences["room"]}
        missing = [entry for key, entry in planned.items() if int(key) not in present]
        if not missing:
            return preferences
        filled = copy.deepcopy(preferences)
        for entry in missing:
            filled["room"].append([*entry["row"], 0])
            if isinstance(filled.get("uv_switch"), list) and entry["uv"] is not None:
                filled["uv_switch"].append([entry["row"][0], entry["uv"]])
        return filled

    def apply(self, map_id: int, payload: dict[str, Any]) -> dict[str, Any]:
        """Put the planned settings into a set_preference payload."""
        planned = self.rooms(map_id)
        if not planned:
            return payload
        out = copy.deepcopy(payload)
        uv = {item[0]: item for item in out.get("uv_switch") or []}
        for row in out["room_preference"]:
            entry = planned.get(str(row[0]))
            if entry is None:
                continue
            row[3:10] = entry["row"][3:10]
            if entry["uv"] is not None and row[0] in uv:
                uv[row[0]][1] = entry["uv"]
        return out


def get_room_plan(device: Any) -> RoomPlan:
    """Return the one room plan of this robot."""
    plan = getattr(device, "_spot_scrub_room_plan", None)
    if not isinstance(plan, RoomPlan):
        plan = RoomPlan(
            getattr(device, "hass", None), str(getattr(device, "serial_number", ""))
        )
        device._spot_scrub_room_plan = plan
    return plan
