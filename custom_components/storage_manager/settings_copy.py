"""The own rules and settings: earlier states, a file to take along, and loading one.

A state is what a person chose: retention, exclusions, recorder settings,
rules, limits and options. ``SECTIONS`` names all of it, and only what is
named there is ever kept or written to a file: a new option or stored field
(a password, say) does not get into it by itself. Results, histories and
caches stay out, and so do lean copies, disabled entities and single kept
backups, which belong to this installation (see ``NOT_COPIED``).

The last states are kept in a file of their own. A new one is noted when the
settings differ from the last (with every update of the coordinator, and
before a load). What Storage Manager changed itself, by following a rename or
giving a new sensor its kind's rule, does not count as a new state.

Loading replaces the settings by the state's, after a preview. What entities
and event types then keep less of is deleted right away, after the safety
chain and with Undo; when the chain stops, nothing is changed. Limits for
long-term statistics wait for their own confirmation, as always. What a lower
standard, the thinning of backups or the small backups delete later has no
Undo: the preview names it. What this Home Assistant does not have (an
entity, a device, a backup location) is left out and named too. A load needs
the ``token`` of its preview: when it would now do something else, nothing
happens and the new preview comes back.
"""

from __future__ import annotations

from collections.abc import Callable, Collection, Mapping
from dataclasses import dataclass
import hashlib
import json
import logging
import time
from typing import TYPE_CHECKING, Any, NotRequired, TypedDict
import uuid

from homeassistant.core import HomeAssistant, valid_entity_id
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import area_registry as ar
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.recorder import get_instance
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from . import (
    advisor,
    backups,
    config_flow,
    database,
    explorer,
    files,
    influx_archive,
    notifications,
    safety,
    small_backups,
    undo,
)
from .const import (
    CONF_ANALYSIS_HOUR,
    CONF_BACKUP_BEFORE_DELETE,
    CONF_BACKUP_ROTATION,
    CONF_EXTRA_FOLDERS,
    CONF_FORECAST_DAYS,
    CONF_KEEP_DAILY,
    CONF_KEEP_MONTHLY,
    CONF_KEEP_WEEKLY,
    CONF_LOW_SPACE_PERCENT,
    CONF_NIGHTLY_RUN,
    CONF_NIGHTLY_THINNING,
    CONF_NOTIFY_BACKUPS,
    CONF_NOTIFY_DATABASE,
    CONF_NOTIFY_DISK,
    CONF_NOTIFY_SERVICES,
    CONF_REQUIRE_OFFSITE,
    CONF_TARGETED_BACKUP,
    CONF_UPDATE_INTERVAL,
    DEFAULT_OPTIONS,
    HA_DEFAULT_KEEP_DAYS,
    SMALL_EVERY,
    SMALL_KEEP_MAX,
    SMALL_KEEP_MIN,
    STORAGE_KEY,
    TIER_DEFAULT,
    TIER_EXCLUDED,
    TIER_STANDARD,
    VERSION,
    is_rule_tier,
    long_days,
    tier_days,
)
from .errors import raise_if_busy
from .event_retention import EVENT_RETENTION_DAYS
from .group_rules import AREA, CLASS, DEVICE, KINDS, Settings
from .recorder_config import FILTER_KEYS, SETTING_KEYS
from .statistics_age import STATS_KEEP_MONTHS

if TYPE_CHECKING:
    from .coordinator import StorageCoordinator

_LOGGER = logging.getLogger(__name__)

STATES_KEY = f"{STORAGE_KEY}.settings"
STATES_VERSION = 1
SAVE_DELAY = 10
# earlier states kept, besides the one in force
STATES_KEPT = 10
# several changes in a row: a state in force for less goes before older ones do
SHORT = 600

FILE_TYPE = "storage_manager_settings"
FILE_FORMAT = 1
# names a preview lists per line
NAMES_MAX = 50

KEEP_DAYS = "purge_keep_days"
AUTO_PURGE = "auto_purge"

# section -> the fields of ManagerData it holds; "options" are COPIED_OPTIONS
SECTIONS: dict[str, tuple[str, ...]] = {
    "retention": ("retention",),
    "standard_kept": ("group_optout",),
    "excluded": ("excluded",),
    "filters": ("filters",),
    "recorder": ("settings",),
    "group_rules": ("group_rules",),
    "event_retention": ("event_retention",),
    "kind_rules": ("kind_rules",),
    "kind_auto": ("kind_auto",),
    "statistics_limits": ("stats_keep_months", "energy_stats_keep_months"),
    "statistics_forever": ("stats_forever",),
    "statistics_off": ("stats_off",),
    "kept_files": ("kept_files",),
    "small_backups": ("small_backups",),
    "options": (),
}
LISTS = frozenset({"standard_kept", "excluded", "kind_auto", "statistics_forever"}) | {
    "statistics_off",
    "kept_files",
}
# written to the package file: nothing without a packages folder
IN_PACKAGE = ("excluded", "filters", "recorder", "statistics_off")

# by name, not taken from the defaults: a new option is not copied by itself
COPIED_OPTIONS = (
    *(CONF_UPDATE_INTERVAL, CONF_LOW_SPACE_PERCENT, CONF_FORECAST_DAYS, CONF_BACKUP_ROTATION),
    *(CONF_KEEP_DAILY, CONF_KEEP_WEEKLY, CONF_KEEP_MONTHLY, CONF_REQUIRE_OFFSITE),
    *(CONF_ANALYSIS_HOUR, CONF_BACKUP_BEFORE_DELETE, CONF_TARGETED_BACKUP, CONF_NIGHTLY_RUN),
    *(CONF_NIGHTLY_THINNING, CONF_EXTRA_FOLDERS, CONF_NOTIFY_SERVICES),
    *(CONF_NOTIFY_DISK, CONF_NOTIFY_BACKUPS, CONF_NOTIFY_DATABASE),
)
SMALL_KEYS = ("on", "every", "keep", "database", "agents", "addons")

# stored, and on purpose in no state and no file: every field of ManagerData
# is in SECTIONS or here (tests/test_settings_copy.py)
NOT_COPIED = frozenset(
    {
        # results, histories, caches and what a run has to remember
        *("samples", "history", "freed_total", "analysis", "db_samples", "integrity"),
        *("rate_baselines", "baselines_at", "heavy_writers", "purge_backlog", "usage_check"),
        *("outside_folders", "rule_watch", "notified", "running", "undo_meta", "seen_off"),
        *("external_backups", "change_backups", "post_disable", "renamed", "auto_applied"),
        *("stats_off_sweep", "stats_waiting", "entity_refs", "short_refs", "unreadable"),
        # follow from the settings
        *("excluded_written", "package_written", "rule_excluded", "ran_with", "keep_watch"),
        "saved_at",
        *("standard_days", "standard_asked"),
        # a yes that holds for this database only
        "stats_limits_applied",
        # belong to this installation: its entities, backups and notices
        *("lean_templates", "disabled_dead", "kept_backups", "migrated_from"),
        *("dismissed", "attestations", "hidden_checks", "hidden_unseen"),
        # the InfluxDB connected here, the choice for it and what was copied
        "influx",
        # the Grafana found or installed here, with a token of its own
        "grafana",
    }
)


class Device(TypedDict):
    """What a device is recognized by in another Home Assistant (no serial number, no address)."""

    name: str | None
    manufacturer: str | None
    model: str | None


class State(TypedDict):
    """A state of the settings: SECTIONS, and the names its rules need elsewhere."""

    retention: dict[str, str]
    standard_kept: list[str]
    excluded: list[str]
    filters: dict[str, list[str]]
    recorder: dict[str, Any]
    group_rules: dict[str, str]
    event_retention: dict[str, int]
    kind_rules: dict[str, str]
    kind_auto: list[str]
    # "other" and "energy" -> months; None: for ever
    statistics_limits: dict[str, int | None]
    statistics_forever: list[str]
    statistics_off: list[str]
    kept_files: list[str]
    options: dict[str, Any]
    small_backups: small_backups.Settings
    devices: dict[str, Device]
    areas: dict[str, str]


class StoredState(TypedDict):
    """A state as it is kept."""

    id: str
    # when it came into force, was seen last, and ended (missing: in force)
    at: float
    seen: float
    until: NotRequired[float]
    settings: State


class StoredStates(TypedDict):
    """What is in the file of the states."""

    states: list[StoredState]


class Changed(TypedDict):
    """How many settings of a section differ."""

    key: str
    n: int


class NamedChange(Changed):
    """And which."""

    names: list[str]


class Earlier(TypedDict):
    """An earlier state, with what differs from now."""

    id: str
    at: float
    until: float
    changes: list[Changed]


class States(TypedDict):
    """The earlier states, newest first."""

    states: list[Earlier]
    # a load runs
    loading: bool


class Content(TypedDict):
    """What is in a file."""

    type: str
    format: int
    version: str
    saved_at: str
    settings: State


class Export(TypedDict):
    """A file and a name for it."""

    filename: str
    content: Content


class Source(TypedDict):
    """Where the settings to load come from."""

    # state or file
    kind: str
    at: float | None


class LeftOut(TypedDict):
    """What a load leaves out, for one reason."""

    reason: str
    n: int
    names: list[str]


class EventsGone(TypedDict):
    """Rows of an event type that go right away."""

    event_type: str
    days: int | None
    rows: int
    bytes: int


# a shorter standard, or the nightly purge switched on
Standard = TypedDict("Standard", {"from": int, "to": int, "purge_on": bool, "bytes": int})


class Thinned(TypedDict):
    """Local backups the nightly thinning deletes then."""

    # None: nobody knows yet which
    count: int | None
    bytes: int
    # those with no copy elsewhere
    only_here: int
    names: list[str]


class KeepFewer(TypedDict):
    """The small backups kept then."""

    keep: int


class Preview(TypedDict):
    """What a load changes, deletes and leaves out."""

    source: Source
    changes: list[NamedChange]
    left_out: list[LeftOut]
    # right away, after the safety chain
    entities: int
    entity_ids: list[str]
    events: list[EventsGone]
    bytes: int
    safety: safety.ChainPlan | None
    # later, by the runs that follow the settings: for good
    standard: Standard | None
    backups: Thinned | None
    small: KeepFewer | None
    nightly_on: bool
    archived: influx_archive.Later | None
    # only after a confirmation of their own
    statistics_wait: bool
    # what the yes is for
    token: str


class EventsBlocked(TypedDict):
    """An event type whose rows stayed, and why."""

    event_type: str
    reason: str


class Loaded(TypedDict, total=False):
    """How a load went."""

    # True: it is no longer what was shown; "preview" is the new one
    changed: bool
    preview: Preview
    blocked: safety.Blocked | None
    undo: undo.Saved | None
    # Home Assistant goes on with these by itself
    rows_left: int
    events_blocked: list[EventsBlocked]
    # the packages line is not in configuration.yaml
    packages_missing: bool
    restart_required: bool


def _flat(section: str, value: Any) -> dict[str, Any]:
    """A section as name -> value, to compare two of them."""
    if section == "filters":
        return {f"{kind}: {v}": True for kind, values in value.items() for v in values}
    if section in LISTS:
        return dict.fromkeys(value, True)
    return dict(value)


def differences(old: Mapping[str, Any], new: Mapping[str, Any]) -> dict[str, list[str]]:
    """Section -> the names whose setting differs (a section only one of them has: unknown)."""
    out: dict[str, list[str]] = {}
    for section in SECTIONS:
        if section not in old or section not in new:
            continue
        a, b = _flat(section, old[section]), _flat(section, new[section])
        if names := sorted(k for k in a.keys() | b.keys() if a.get(k) != b.get(k)):
            out[section] = names
    return out


def _whole(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _texts(value: Any) -> bool:
    return isinstance(value, list) and all(isinstance(v, str) for v in value)


@dataclass
class _Plan:
    """What a load would set and delete."""

    target: State
    preview: Preview
    by_tier: dict[int, list[str]]
    # event types whose rows go right away
    events: dict[str, int]


class _Fit:
    """A state from elsewhere, fitted to this Home Assistant.

    Every value is checked: a file can come from anywhere. ``left`` collects
    what is left out, by reason.
    """

    def __init__(
        self,
        c: StorageCoordinator,
        raw: Mapping[str, Any],
        now: State,
        follow: Callable[[str], str],
    ) -> None:
        self._c = c
        self._raw = raw
        self._now = now
        self._follow = follow
        self._known = c.known_entities()
        self.left: dict[str, set[str]] = {}
        # a section that is not there or not readable stays as it is now
        self.target: State = now.copy()
        # the same two, for a section by its name
        self._have: Mapping[str, Any] = now
        self._sections: Any = self.target

    def _leave(self, reason: str, name: str) -> None:
        self.left.setdefault(reason, set()).add(name)

    def _take(self, section: str, kind: type) -> Any:
        """The section as it came; None: not there, or not to be understood."""
        if section not in self._raw:
            return None
        value = self._raw[section]
        if isinstance(value, kind):
            return value
        self._leave("not_understood", section)
        return None

    def _entity(self, entity_id: Any, have: Collection[str]) -> str | None:
        """The entity's id here; None when there is none (one that has the setting keeps it)."""
        if not isinstance(entity_id, str) or not valid_entity_id(entity_id):
            self._leave("not_understood", str(entity_id)[:255])
            return None
        found = self._follow(entity_id)
        if found in self._known or found in have:
            return found
        self._leave("entities", entity_id)
        return None

    def _entities(self, section: str) -> None:
        value = self._take(section, list)
        if value is None:
            return
        have = self._have[section]
        self._sections[section] = sorted({e for v in value if (e := self._entity(v, have))})

    def _retention(self) -> None:
        value = self._take("retention", dict)
        if value is None:
            return
        have = self._now["retention"]
        standard, unavailable = self._c.standard_days(), self._c.keep_longer.unavailable()
        out: dict[str, str] = {}
        # what was set for the id an entity has now wins over one it had before
        for entity_id, tier in sorted(value.items(), key=lambda i: self._follow(i[0]) == i[0]):
            if tier_days(tier) is None:
                self._leave("not_understood", entity_id[:255])
                continue
            if (found := self._entity(entity_id, have)) is None:
                continue
            if long_days(tier) > standard and unavailable and have.get(found) != tier:
                self._leave(unavailable, found)
                continue
            out[found] = tier
        self.target["retention"] = out

    def _statistics(self) -> None:
        value = self._take("statistics_forever", list)
        if value is not None:
            there = (self._c.store.data.analysis or {}).get("statistics") or {}
            have = {*self._now["statistics_forever"], *there}
            # an import (``source:id``) has no entity
            imported = {v for v in value if isinstance(v, str) and ":" in v and len(v) <= 255}
            rest = [v for v in value if not (isinstance(v, str) and v in imported)]
            self.target["statistics_forever"] = sorted(
                imported | {e for v in rest if (e := self._entity(v, have))}
            )
        limits = self._take("statistics_limits", dict)
        if limits is not None:
            out = dict(self._now["statistics_limits"])
            for group in out:
                months = limits.get(group)
                if months is None or (_whole(months) and months in STATS_KEEP_MONTHS):
                    out[group] = months
                else:
                    self._leave("not_understood", f"statistics_limits: {group}")
            self.target["statistics_limits"] = out

    def _filters(self) -> None:
        value = self._take("filters", dict)
        if value is None:
            return
        out = {}
        for key in FILTER_KEYS:
            found = value.get(key, [])
            if not _texts(found):
                self._leave("not_understood", f"filters: {key}")
                found = self._now["filters"][key]
            out[key] = sorted({v.strip() for v in found if 0 < len(v.strip()) <= 255})
        self.target["filters"] = out

    def _recorder(self) -> None:
        value = self._take("recorder", dict)
        if value is None:
            return
        out: dict[str, Any] = {}
        for key, (kind, low, high) in SETTING_KEYS.items():
            now, new = self._now["recorder"].get(key), value.get(key)
            if new is not None and not (
                isinstance(new, bool)
                if kind is bool
                else isinstance(new, int) and _whole(new) and low <= new <= high
            ):
                self._leave("not_understood", key)
                new = now
            if key in self._c.locked_settings and new != now:
                # the user's own configuration.yaml sets it
                self._leave("yaml", key)
                new = now
            if new is not None:
                out[key] = new
        self.target["recorder"] = out

    def _device(self, ref: str) -> str | None:
        """The device here: the same id, else the only one of that name, maker and model."""
        registry = dr.async_get(self._c.hass)
        if registry.async_get(ref) is not None:
            return ref
        devices = self._raw.get("devices")
        was = devices.get(ref) if isinstance(devices, dict) else None
        if not isinstance(was, dict) or not was.get("name"):
            return None
        # only a device with entities can follow a rule
        entities = er.async_get(self._c.hass).entities.values()
        found = [
            ref
            for ref in {e.device_id for e in entities if e.device_id}
            if (device := registry.async_get(ref)) is not None and _describe(device) == was
        ]
        return found[0] if len(found) == 1 else None

    def _area(self, ref: str) -> str | None:
        """The area here: the same id, else the one of that name."""
        registry = ar.async_get(self._c.hass)
        if registry.async_get_area(ref) is not None:
            return ref
        areas = self._raw.get("areas")
        was = areas.get(ref) if isinstance(areas, dict) else None
        area = registry.async_get_area_by_name(was) if isinstance(was, str) and was else None
        return area.id if area else None

    def _rule_here(self, key: str) -> tuple[str | None, str, str]:
        """The rule's key here (None: nothing here it names), its name, why it is left out."""
        kind, _, ref = key.partition(":")
        if kind == DEVICE:
            devices = self._raw.get("devices")
            name = _name(devices.get(ref) if isinstance(devices, dict) else None) or ref
            device = self._device(ref)
            return device and f"{DEVICE}:{device}", name, "devices"
        if kind == AREA:
            areas = self._raw.get("areas")
            was = areas.get(ref) if isinstance(areas, dict) else None
            area = self._area(ref)
            return area and f"{AREA}:{area}", was if isinstance(was, str) else ref, "areas"
        if kind == CLASS:  # a kind of sensor is the same everywhere, also before the first one
            return key, ref, "not_understood"
        there = any(e.platform == ref for e in er.async_get(self._c.hass).entities.values())
        return key if there or key in self._now["group_rules"] else None, ref, "integrations"

    def _group_rules(self) -> None:
        value = self._take("group_rules", dict)
        if value is None:
            return
        standard, unavailable = self._c.standard_days(), self._c.keep_longer.unavailable()
        found: dict[str, list[tuple[str, str]]] = {}
        for key, tier in value.items():
            kind, _, ref = key.partition(":")
            if (
                kind not in KINDS
                or not ref
                or not is_rule_tier(tier)
                or (kind in (AREA, CLASS) and not long_days(tier))
            ):
                self._leave("not_understood", key[:255])
                continue
            here, name, reason = self._rule_here(key)
            changes = here is not None and self._now["group_rules"].get(here) != tier
            if here is None:
                self._leave(reason, name)
            elif tier == TIER_EXCLUDED and not self._c.packages.available and changes:
                self._leave("packages", name)
            elif long_days(tier) > standard and unavailable and changes:
                self._leave(unavailable, name)
            else:
                found.setdefault(here, []).append((name, tier))
        out: dict[str, str] = {}
        for here, rules in found.items():
            if len(rules) > 1:  # two devices there, one of that name here
                self._leave("areas" if here.startswith(f"{AREA}:") else "devices", rules[0][0])
            else:
                out[here] = rules[0][1]
        self.target["group_rules"] = out

    def _events(self) -> None:
        value = self._take("event_retention", dict)
        if value is None:
            return
        out: dict[str, int] = {}
        for event_type, days in value.items():
            if (
                not 0 < len(event_type) <= 64
                or event_type in database.PROTECTED_EVENT_TYPES
                or not _whole(days)
                or days not in EVENT_RETENTION_DAYS
            ):
                self._leave("not_understood", event_type[:255])
            else:
                out[event_type] = days
        self.target["event_retention"] = out

    def _kinds(self) -> None:
        rules = self._take("kind_rules", dict)
        if rules is not None:
            out: dict[str, str] = {}
            for kind, value in rules.items():
                if (
                    kind not in advisor.KINDS
                    or value not in advisor.POLICY_VALUES
                    or (value == advisor.EXCLUDED and kind in advisor.KINDS_WITH_STATISTICS)
                ):
                    self._leave("not_understood", kind[:255])
                elif value != advisor.KIND_DEFAULTS[kind]:
                    out[kind] = value
            self.target["kind_rules"] = out
        for section, allowed in (("kind_auto", advisor.KINDS), ("kept_files", files.KEEPABLE)):
            names = self._take(section, list)
            if names is None:
                continue
            for name in names:
                if name not in allowed:
                    self._leave("not_understood", str(name)[:255])
            self._sections[section] = sorted({n for n in names if n in allowed})

    async def _options(self) -> None:
        value = self._take("options", dict)
        if value is None:
            return
        out = dict(self._now["options"])
        services = notifications.targets(self._c.hass)
        for key in COPIED_OPTIONS:
            if key not in value:
                continue
            new = value[key]
            if key in (CONF_EXTRA_FOLDERS, CONF_NOTIFY_SERVICES) and _texts(new):
                new = [
                    name
                    for name in sorted(set(new))
                    if name in out[key] or await self._there(key, name, services)
                ]
            if config_flow.valid_option(key, new, services):
                out[key] = new
            else:
                self._leave("not_understood", key)
        self.target["options"] = out

    async def _there(self, key: str, name: str, services: list[str]) -> bool:
        """A folder or a notify service this Home Assistant has."""
        if key == CONF_NOTIFY_SERVICES:
            there, reason = name in services, "notify"
        else:
            there, reason = "\0" not in name, "folders"
            if there:
                there = not await self._c.hass.async_add_executor_job(explorer.invalid_folder, name)
        if not there:
            self._leave(reason, name)
        return there

    async def _small(self) -> None:
        value = self._take("small_backups", dict)
        if value is None:
            return
        now = self._now["small_backups"]
        have: Mapping[str, Any] = now
        out: Any = dict(now)
        checks: dict[str, Callable[[Any], bool]] = {
            "on": lambda v: isinstance(v, bool),
            "database": lambda v: isinstance(v, bool),
            "every": lambda v: _whole(v) and v in SMALL_EVERY,
            "keep": lambda v: _whole(v) and SMALL_KEEP_MIN <= v <= SMALL_KEEP_MAX,
            "agents": _texts,
            "addons": _texts,
        }
        for key, valid in checks.items():
            if key in value and valid(value[key]):
                out[key] = value[key]
            elif key in value:
                self._leave("not_understood", f"small_backups: {key}")
        manager = backups.backup_manager(self._c.hass)
        agents = set(getattr(manager, "backup_agents", None) or {})
        apps = set((self._c.data or {}).get("addon_names") or {})
        for key, there, reason in (("agents", agents, "places"), ("addons", apps, "apps")):
            for name in set(out[key]) - there - set(have[key]):
                self._leave(reason, name)
            out[key] = sorted(n for n in set(out[key]) if n in there or n in have[key])
        wanted = value.get("agents")
        if wanted and not out["agents"]:
            return  # none of the places is here: they stay as they are
        # none chosen means this device; a choice made here is not taken back to that
        out["agents"] = out["agents"] or now["agents"]
        if out != now and await self._c.small_backups.async_needs_yes(out):
            self._leave("small_counted", "small_backups")
            return
        self.target["small_backups"] = out

    async def async_run(self) -> State:
        self._retention()
        for section in ("standard_kept", "excluded", "statistics_off"):
            self._entities(section)
        self._statistics()
        self._filters()
        self._recorder()
        self._group_rules()
        self._events()
        self._kinds()
        await self._options()
        await self._small()
        # an entity's own retention and "standard" exclude each other
        self.target["standard_kept"] = [
            e for e in self.target["standard_kept"] if e not in self.target["retention"]
        ]
        if not self._c.packages.available:
            changed = differences(self._now, self.target)
            for section in IN_PACKAGE:
                for name in changed.get(section, []):
                    self._leave("packages", name)
                self._sections[section] = self._have[section]
        return self.target


def _describe(device: Any) -> Device:
    return {
        "name": device.name_by_user or device.name,
        "manufacturer": device.manufacturer,
        "model": device.model,
    }


def _name(described: Any) -> str:
    """The name in such a description, also from a file."""
    name = described.get("name") if isinstance(described, dict) else None
    return name[:255] if isinstance(name, str) else ""


def _stored_states(value: Any) -> list[StoredState]:
    """The states as stored; one that is damaged is left out."""
    found = value.get("states") if isinstance(value, dict) else None
    states = [
        s
        for s in (found if isinstance(found, list) else [])
        if isinstance(s, dict)
        and isinstance(s.get("id"), str)
        and all(isinstance(s.get(k), int | float) for k in ("at", "seen"))
        and isinstance(s.get("settings"), dict)
        and all(isinstance(v, list if k in LISTS else dict) for k, v in s["settings"].items())
    ]
    # the last one is in force; one before it without its end is damaged too
    kept: Any = [s for s in states[:-1] if isinstance(s.get("until"), int | float)] + states[-1:]
    whole: list[StoredState] = kept
    return whole


def _store(hass: HomeAssistant) -> Store[StoredStates]:
    return Store(hass, STATES_VERSION, STATES_KEY, private=True)


async def async_remove_store(hass: HomeAssistant) -> None:
    """Delete the states (the integration is removed)."""
    await _store(hass).async_remove()


class SettingsCopy:
    """The last states of the settings, as a file, and loading one."""

    def __init__(self, coordinator: StorageCoordinator) -> None:
        """Keep the coordinator: store, options and the services come from it."""
        self._c = coordinator
        # the coordinator has its hass only after its services are made
        self._file: Store[StoredStates] | None = None
        # oldest first; the last one is in force
        self._states: list[StoredState] = []
        self._closed = False
        self._loading = False

    # ---- the states ---------------------------------------------------------

    async def async_start(self) -> None:
        """Read the states kept and note the one in force."""
        file = _store(self._c.hass)
        self._states = _stored_states(await file.async_load())
        self._file = file
        self.note()

    async def async_close(self) -> None:
        """Write now and take no more (unload): the next instance reads the file."""
        if self._file is None or self._closed:
            return
        self.note()
        self._closed = True
        await self._file.async_save({"states": self._states})

    def current(self) -> State:
        """The settings in force."""
        c = self._c
        data = c.store.data
        lean = self._lean()
        recorder = {
            k: v for k, v in c.recorder_settings.settings_shown().items() if k in SETTING_KEYS
        }
        for key, value in c.locked_settings.items():
            # what the user's own configuration.yaml says counts here as well: a file
            # without it would mean Home Assistant's default elsewhere
            recorder[key] = c.standard_days() if key == KEEP_DAYS else value
        options = {**DEFAULT_OPTIONS, CONF_NIGHTLY_THINNING: False, **c.config_entry.options}
        small = c.small_backups.settings
        state: dict[str, Any] = {
            "retention": dict(data.retention),
            "standard_kept": list(data.group_optout),
            # the original of a lean copy is out only because its copy is here
            "excluded": [e for e in data.excluded if e not in lean],
            "filters": {k: sorted(data.filters.get(k, [])) for k in FILTER_KEYS},
            "recorder": {k: v for k, v in recorder.items() if v is not None},
            "group_rules": dict(data.group_rules),
            "event_retention": dict(data.event_retention),
            "kind_rules": dict(data.kind_rules),
            "kind_auto": sorted(data.kind_auto),
            "statistics_limits": {
                "other": data.stats_keep_months,
                "energy": data.energy_stats_keep_months,
            },
            "statistics_forever": sorted(data.stats_forever),
            "statistics_off": sorted(data.stats_off),
            "kept_files": sorted(data.kept_files),
            "options": {k: options[k] for k in COPIED_OPTIONS},
            "small_backups": {k: v for k, v in small.items() if k in SMALL_KEYS},
        }
        registry = dr.async_get(c.hass)
        state["devices"] = {
            ref: _describe(device)
            for key in data.group_rules
            if (ref := key.removeprefix(f"{DEVICE}:")) != key
            and (device := registry.async_get(ref)) is not None
        }
        areas = ar.async_get(c.hass)
        state["areas"] = {
            ref: area.name
            for key in data.group_rules
            if (ref := key.removeprefix(f"{AREA}:")) != key
            and (area := areas.async_get_area(ref)) is not None
        }
        # a copy of its own: what is stored must not change with the settings
        copied: State = json.loads(json.dumps(state))
        return copied

    def _lean(self) -> set[str]:
        """Entities excluded only because a lean copy stands in for them."""
        lean = self._c.store.data.lean_templates
        return {e for e, copy in lean.items() if copy.get("excluded_by_us")}

    def _by_itself(self, old: StoredState, new: State) -> bool:
        """Only a followed rename or a new sensor's automatic rule lies between."""
        data = self._c.store.data
        auto = set(data.auto_applied)

        def follow(entity_id: str) -> str:
            return undo.follow(data.renamed, entity_id, old["seen"])

        def comparable(state: State, fresh: set[str]) -> dict[str, Any]:
            out: dict[str, Any] = {**state}
            out["retention"] = {
                follow(e): t for e, t in state["retention"].items() if e not in fresh
            }
            for section in ("standard_kept", "excluded", "statistics_forever", "statistics_off"):
                out[section] = {follow(e) for e in out[section] if e not in fresh}
            return out

        was = old["settings"]
        fresh = auto - set(was["retention"]) - set(was["excluded"])
        return not differences(comparable(was, set()), comparable(new, fresh))

    def note(self) -> None:
        """Keep the settings as a new state when they are not the last one."""
        file = self._file
        if file is None or self._closed or self._loading:
            return
        try:
            now = self.current()
        except Exception:  # noqa: BLE001 - logged; the next update tries again
            _LOGGER.warning("The state of the settings could not be noted", exc_info=True)
            return
        at = time.time()
        last = self._states[-1] if self._states else None
        if last is not None:
            if not differences(last["settings"], now):
                return
            if self._by_itself(last, now):
                last["settings"], last["seen"] = now, at
                self._save_soon(file)
                return
            last["until"] = at
        self._states.append({"id": uuid.uuid4().hex[:16], "at": at, "seen": at, "settings": now})
        if len(self._states) > STATES_KEPT + 1:
            # else ten clicks in a row would push out every state from before them
            # (the one before this change always stays)
            short = (i for i, s in enumerate(self._states[:-2]) if s["until"] - s["at"] < SHORT)
            del self._states[next(short, 0)]
        self._save_soon(file)

    def _save_soon(self, file: Store[StoredStates]) -> None:
        file.async_delay_save(lambda: {"states": self._states}, SAVE_DELAY)

    def states(self) -> States:
        """The earlier states, newest first, with what differs from now."""
        self.note()
        now = self.current()
        out: list[Earlier] = [
            {
                "id": state["id"],
                "at": state["at"],
                "until": state["until"],
                "changes": [
                    {"key": k, "n": len(v)} for k, v in differences(state["settings"], now).items()
                ],
            }
            for state in self._states[:-1]
        ]
        # a page opened meanwhile shows that a load runs
        return {"states": out[::-1], "loading": self._loading}

    def export(self) -> Export:
        """The settings in force as the content of a file, and a name for it."""
        when = dt_util.now()
        settings = self.current()
        # the archive is not in the file: without it, the few days it leaves here
        # would delete elsewhere what no InfluxDB has
        for entity_id, tier in self._c.influx.archive.before().items():
            settings["retention"].pop(entity_id, None)
            if tier == TIER_STANDARD:
                settings["standard_kept"] = sorted({*settings["standard_kept"], entity_id})
            elif tier != TIER_DEFAULT:
                settings["retention"][entity_id] = tier
        return {
            "filename": f"storage-manager-settings-{when:%Y-%m-%d}.json",
            "content": {
                "type": FILE_TYPE,
                "format": FILE_FORMAT,
                "version": VERSION,
                "saved_at": when.isoformat(),
                "settings": settings,
            },
        }

    # ---- loading one --------------------------------------------------------

    def _source(
        self, state_id: str | None, content: Any
    ) -> tuple[Mapping[str, Any], Source, Callable[[str], str]]:
        """The settings to load, where they come from, and how their entities are called now."""
        renamed = self._c.store.data.renamed
        if state_id is not None:
            state = next((s for s in self._states[:-1] if s["id"] == state_id), None)
            if state is None:
                raise HomeAssistantError("settings_state_gone")
            return (
                state["settings"],
                {"kind": "state", "at": state["at"]},
                lambda e: undo.follow(renamed, e, state["seen"]),
            )
        if not isinstance(content, dict) or content.get("type") != FILE_TYPE:
            raise HomeAssistantError("settings_file_wrong")
        number, settings = content.get("format"), content.get("settings")
        if isinstance(number, int) and number > FILE_FORMAT:
            raise HomeAssistantError("settings_file_newer")
        if number != FILE_FORMAT or not isinstance(settings, dict):
            raise HomeAssistantError("settings_file_wrong")
        if not any(section in settings for section in SECTIONS):
            raise HomeAssistantError("settings_file_wrong")
        saved = dt_util.parse_datetime(str(content.get("saved_at") or ""))
        known = self._c.known_entities()

        def follow(entity_id: str) -> str:
            # from another Home Assistant, an id that exists here means that entity
            if entity_id in known or saved is None:
                return entity_id
            return undo.follow(renamed, entity_id, saved.timestamp())

        at = saved.timestamp() if saved is not None else None
        return settings, {"kind": "file", "at": at}, follow

    def _standard(self, now: State, target: State) -> Standard | None:
        """A shorter standard, or the nightly purge switched on: later, and without Undo."""
        before, after = now["recorder"], target["recorder"]
        if all(before.get(k) == after.get(k) for k in (KEEP_DAYS, AUTO_PURGE)):
            return None
        if after.get(AUTO_PURGE, True) is False:
            return None
        purge_on = not get_instance(self._c.hass).auto_purge
        days = self._c.standard_days()
        new = int(after.get(KEEP_DAYS) or HA_DEFAULT_KEEP_DAYS)
        if new >= days and not purge_on:
            return None
        size = 0
        if new < days:
            size = max(0, -int(self._c.retention_whatif([new])[0].get("bytes") or 0))
        return {"from": days, "to": new, "purge_on": purge_on, "bytes": size}

    def _thinned(self, now: State, target: State) -> Thinned | None:
        """Local backups the nightly thinning deletes then and does not delete now."""

        def on(options: dict[str, Any]) -> bool:
            keys = (CONF_BACKUP_ROTATION, CONF_NIGHTLY_THINNING, CONF_NIGHTLY_RUN)
            return all(options[k] for k in keys)

        def goes(state: State) -> list[backups.Planned]:
            if not on(state["options"]):
                return []
            numbers = (CONF_KEEP_DAILY, CONF_KEEP_WEEKLY, CONF_KEEP_MONTHLY, CONF_REQUIRE_OFFSITE)
            plan = self._c.emergency.backup_plan(
                options={k: state["options"][k] for k in numbers}, small=state["small_backups"]
            )
            return [p for p in plan if p["action"] == "delete_local"]

        if not on(target["options"]):
            return None
        if not self._c.cached_value("backups"):
            changed = differences(now, target)
            # nobody knows yet which: said, not left out
            if "options" in changed or "small_backups" in changed:
                return {"count": None, "bytes": 0, "only_here": 0, "names": []}
            return None
        already = {p["backup_id"] for p in goes(now)}
        gone = [p for p in goes(target) if p["backup_id"] not in already]
        if not gone:
            return None
        return {
            "count": len(gone),
            "bytes": sum(p["local_size"] for p in gone),
            "only_here": sum(1 for p in gone if not p["remote_agents"]),
            "names": [p["name"] for p in gone][:NAMES_MAX],
        }

    def _names(self, section: str, names: list[str], *states: Mapping[str, Any]) -> list[str]:
        """Names as people know them: a device by its name instead of its id."""
        if section != "group_rules":
            return names[:NAMES_MAX]
        registry = dr.async_get(self._c.hass)
        out = []
        was: Any
        for key in names[:NAMES_MAX]:
            ref = key.partition(":")[2]
            if key.startswith(f"{AREA}:"):
                area = ar.async_get(self._c.hass).async_get_area(ref)
                names_then = [s.get("areas") for s in states]
                was = next((d[ref] for d in names_then if isinstance(d, dict) and ref in d), None)
                out.append(area.name if area else was if isinstance(was, str) else ref)
                continue
            device = registry.async_get(ref) if key.startswith(f"{DEVICE}:") else None
            known = [s.get("devices") for s in states]
            was = next((d[ref] for d in known if isinstance(d, dict) and ref in d), None)
            out.append((device and (device.name_by_user or device.name)) or _name(was) or ref)
        return out

    def _view(self, state: State) -> Settings:
        return Settings(
            rules=dict(state["group_rules"]),
            retention=dict(state["retention"]),
            excluded=frozenset({*state["excluded"], *self._lean_out()}),
            optout=frozenset(state["standard_kept"]),
        )

    def _lean_out(self) -> set[str]:
        return self._lean() & set(self._c.store.data.excluded)

    async def _async_plan(self, state_id: str | None, content: Any) -> _Plan:
        await self._c.async_refresh_locked()
        self.note()
        raw, source, follow = self._source(state_id, content)
        now = self.current()
        fit = _Fit(self._c, raw, now, follow)
        target = await fit.async_run()
        if state_id is None and "retention" in raw:
            # a file has the time from before the archive (export): where it is
            # that one, the archive's own stays
            for entity_id, tier in self._c.influx.archive.before().items():
                kept = entity_id in target["standard_kept"]
                said = TIER_STANDARD if kept else TIER_DEFAULT
                if target["retention"].get(entity_id, said) == tier:
                    target["retention"][entity_id] = now["retention"][entity_id]
                    target["standard_kept"] = [e for e in target["standard_kept"] if e != entity_id]
        changed = differences(now, target)

        rules = self._c.group_rules
        before, after = rules.settings(), self._view(target)
        scope = {
            *before.own(),
            *after.own(),
            *rules.resolve(settings=before),
            *rules.resolve(settings=after),
        }
        # loading a rule ends the notice of all it reaches (_apply)
        confirms = {e for key in changed.get("group_rules", []) for e in rules.members(key)}
        by_tier, waits = await rules.async_shortened_split(
            after, scope | confirms, confirms=confirms
        )
        archived = self._c.influx.archive.later(waits)
        size = self._c.estimate_purge(by_tier)

        events: dict[str, int] = {}
        event_items: list[EventsGone] = []
        for event_type in changed.get("event_retention", []):
            days = target["event_retention"].get(event_type)
            if days is None:
                continue
            shown = await self._c.async_set_event_retention(event_type, days, dry_run=True)
            if shown["rows"]:
                events[event_type] = days
                event_items.append(
                    {
                        "event_type": shown["event_type"],
                        "days": shown["days"],
                        "rows": shown["rows"],
                        "bytes": shown["bytes"],
                    }
                )
                size += shown["bytes"]

        entities = sorted({e for ids in by_tier.values() for e in ids})
        planned = undo.AVAILABLE and bool(self._c.options[CONF_TARGETED_BACKUP])
        deletes = bool(entities or events)
        forever_ends = set(now["statistics_forever"]) - set(target["statistics_forever"])
        small_now, small = now["small_backups"], target["small_backups"]
        preview: Preview = {
            "source": source,
            "changes": [
                {"key": k, "n": len(v), "names": self._names(k, v, now, raw)}
                for k, v in changed.items()
            ],
            "left_out": [
                {"reason": r, "n": len(v), "names": sorted(v)[:NAMES_MAX]}
                for r, v in sorted(fit.left.items())
            ],
            "entities": len(entities),
            "entity_ids": entities[:NAMES_MAX],
            "events": event_items,
            "bytes": size,
            "safety": (
                await self._c.async_safety_plan(delete_bytes=size, undo=planned)
                if deletes
                else None
            ),
            "standard": self._standard(now, target),
            "backups": self._thinned(now, target),
            "small": (
                {"keep": small["keep"]}
                if small["on"]
                and (not small_now["on"] or int(small["keep"]) < int(small_now["keep"]))
                else None
            ),
            "nightly_on": bool(
                target["options"][CONF_NIGHTLY_RUN] and not now["options"][CONF_NIGHTLY_RUN]
            ),
            "archived": archived,
            "statistics_wait": any(target["statistics_limits"].values())
            and ("statistics_limits" in changed or bool(forever_ends)),
            "token": "",
        }
        # what the yes is for: the settings, and what goes (not how many rows by now)
        wanted: Mapping[str, Any] = target
        later = (preview["standard"], preview["backups"])
        meant = {
            "target": {k: wanted[k] for k in SECTIONS},
            "changed": changed,
            "by_tier": by_tier,
            "archived": waits,
            "events": events,
            "later": [part and {**part, "bytes": 0} for part in later],
        }
        text = json.dumps(meant, sort_keys=True, default=str)
        preview["token"] = hashlib.sha256(text.encode()).hexdigest()[:32]
        return _Plan(target=target, preview=preview, by_tier=by_tier, events=events)

    async def async_preview(self, *, state_id: str | None = None, content: Any = None) -> Preview:
        """What loading a state or a file changes, deletes and leaves out."""
        return (await self._async_plan(state_id, content)).preview

    async def async_load(
        self, token: str, *, state_id: str | None = None, content: Any = None
    ) -> Loaded:
        """Load a state or a file, as its preview said."""
        raise_if_busy(self._c.lock)
        if self._loading:
            raise HomeAssistantError("Another cleanup is running")
        plan = await self._async_plan(state_id, content)
        if plan.preview["token"] != token:
            return {"changed": True, "preview": plan.preview}
        if self._loading:  # a second click while the plan was made
            raise HomeAssistantError("Another cleanup is running")
        self._loading = True
        try:
            return await self._async_apply(plan)
        finally:
            self._loading = False
            self.note()

    def _tier(self, state: State, entity_id: str) -> str:
        if tier := state["retention"].get(entity_id):
            return str(tier)
        return TIER_STANDARD if entity_id in state["standard_kept"] else TIER_DEFAULT

    def _save(self, now: State, target: State, waiting: Mapping[str, int]) -> None:
        """Store everything that needs no step of its own (called once the chain passed)."""
        data = self._c.store.data
        changed = differences(now, target)
        touched = {
            *changed.get("retention", []),
            *changed.get("standard_kept", []),
            *changed.get("excluded", []),
        }
        limits = target["statistics_limits"]
        ends = set(now["statistics_forever"]) - set(target["statistics_forever"])
        if "statistics_limits" in changed or ends:
            # the nightly run waits for a confirmed one
            data.stats_limits_applied = None
            data.stats_waiting = []
        data.stats_keep_months, data.energy_stats_keep_months = limits["other"], limits["energy"]
        data.stats_forever = list(target["statistics_forever"])
        data.stats_off = list(target["statistics_off"])
        for entity_id in set(data.stats_off_sweep) - set(data.stats_off):
            del data.stats_off_sweep[entity_id]
        data.excluded = sorted({*target["excluded"], *self._lean_out()})
        # in place: other parts hold on to these
        data.group_rules.clear()
        data.group_rules.update(target["group_rules"])
        for key in changed.get("group_rules", []):
            self._c.keep_longer.confirm(self._c.group_rules.members(key))
        for event_type in changed.get("event_retention", []):
            if event_type in waiting:
                continue  # its rows go first, with a chain of their own
            data.event_retention.pop(event_type, None)
            if days := target["event_retention"].get(event_type):
                data.event_retention[event_type] = days
        data.kept_files = list(target["kept_files"])
        self._c.set_kind_rules({k: target["kind_rules"].get(k) for k in advisor.KINDS})
        self._c.set_kind_auto({k: k in target["kind_auto"] for k in advisor.KINDS})
        for entity_id in touched:
            self._c.retention.set_tier(entity_id, self._tier(target, entity_id), settle=False)
            data.dismissed.pop(entity_id, None)
        self._c.retention.settled()
        self._c.store.schedule_save()

    def _revert(self, now: State, target: State, purged: set[str]) -> undo.Revert:
        """What an Undo has to put back, or the next run deletes the rows again."""
        rules = self._c.group_rules
        tiers = {e: [self._tier(now, e), self._tier(target, e)] for e in purged}
        out = {e: [e in now["excluded"], e in target["excluded"]] for e in purged}
        return {
            "retention": {e: pair for e, pair in tiers.items() if pair[0] != pair[1]},
            "excluded": {e: pair for e, pair in out.items() if pair[0] != pair[1]},
            "group_rules": {
                key: [now["group_rules"].get(key), target["group_rules"].get(key)]
                for key in differences(now, target).get("group_rules", [])
                if purged & set(rules.members(key))
            },
        }

    async def _async_apply(self, plan: _Plan) -> Loaded:
        c, target = self._c, plan.target
        now = self.current()
        changed = differences(now, target)
        events_blocked: list[EventsBlocked] = []
        result: Loaded = {
            "changed": False,
            "blocked": None,
            "undo": None,
            "events_blocked": events_blocked,
            "packages_missing": False,
        }
        purged = {e for ids in plan.by_tier.values() for e in ids}
        details = {
            "source": plan.preview["source"]["kind"],
            "saved_at": plan.preview["source"]["at"],
            "changes": sum(len(v) for v in changed.values()),
        }
        purge = await c.async_purge_now(
            plan.by_tier,
            apply=lambda: self._save(now, target, plan.events),
            action="settings_loaded",
            details=details,
            revert=self._revert(now, target, purged),
        )
        if purge["blocked"]:
            c.store.log("settings_loaded", 0, {**details, "blocked": purge["blocked"]["reason"]})
            return {**result, "blocked": purge["blocked"]}
        result["undo"] = purge["undo"]
        if purge.get("rows_left"):
            result["rows_left"] = purge["rows_left"]
        if not plan.by_tier:
            c.store.log("settings_loaded", 0, details)
        c.invalidate_usage()
        if TIER_EXCLUDED in (*now["group_rules"].values(), *target["group_rules"].values()):
            await c.group_rules.async_refresh_excluded(set(plan.by_tier.get(0, [])))
        if "filters" in changed or "recorder" in changed:
            applied = await c.recorder_settings.async_apply(
                filters=target["filters"],
                settings={
                    k: target["recorder"].get(k) for k in SETTING_KEYS if k not in c.locked_settings
                },
                log=False,
            )
            result["packages_missing"] = applied["packages_missing"]
        else:
            result["packages_missing"] = not await c.async_sync_package()
        for event_type, days in plan.events.items():
            done = await c.async_set_event_retention(event_type, days)
            if done["blocked"]:
                events_blocked.append(
                    {"event_type": event_type, "reason": done["blocked"]["reason"]}
                )
        if "small_backups" in changed:
            small: Any = dict(target["small_backups"])
            if not small["agents"]:
                del small["agents"]  # none chosen: this device
            c.configure_small_backups(small)
        c.invalidate()
        await c.async_refresh()
        result["restart_required"] = c.recorder_status()["restart_required"]
        await c.store.async_save()
        if "options" in changed:
            # last: another hour for the analysis reloads the integration
            entry = c.config_entry
            c.hass.config_entries.async_update_entry(
                entry, options={**entry.options, **target["options"]}
            )
            if c.options_in_place(entry.options):
                await c.async_refresh()
        return result
