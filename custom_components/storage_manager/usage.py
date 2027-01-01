"""Where is an entity used, and does that use need its recorded history?

Sources:
- automations and scripts (live state only, no history needed)
- UI helpers (config entries): statistics, history_stats and filter read the
  recorder history; all others only follow the live state
- the energy dashboard (needs long-term statistics, so never "don't record")
- storage-mode and YAML dashboards: history-type cards need N days of
  history, statistics cards need long-term statistics
- YAML helpers (statistics, history_stats, filter) found through their
  running entities, so packages and !include files are covered too
- a text scan of the YAML files in the config folder (packages, templates,
  scenes, ...) for literal entity ids, and templates that loop over a whole
  domain (states.sensor, expand(), area_entities(), ...), which no scan can
  resolve to single entities
- programs outside Home Assistant (outside_usage.py): AppDaemon, Node-RED and
  others where their files can be read, and the settings of installed apps

Plausibility check: the number of entities the dashboards, the helpers
(UI and YAML) and the Energy dashboard name is kept. When it falls by more than
30 % at once (a dashboard store not loaded yet, a broken YAML file), the use
counts as unknown and nothing that use protects is cut. A lower number seen
again a day later is taken as real (dashboards deleted on purpose). A slow
decline in small steps is not caught.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass, field
import logging
import math
import re
from typing import TYPE_CHECKING, Any, NotRequired, TypedDict

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import STATE_OFF
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import entity_registry as er

from . import outside_usage
from .grafana_dashboard import UNREAD, Reads

if TYPE_CHECKING:
    from .store import UsageCheck

_LOGGER = logging.getLogger(__name__)

ENTITY_RE = re.compile(r"^[a-z0-9_]+\.[a-z0-9_]+$")

# helper domains whose sensors read the recorder history
HISTORY_READERS = frozenset({"statistics", "history_stats", "filter"})

# plausibility check: a fall below this share of the last accepted number
# makes the use unknown; a lower number seen again after CONFIRM_SECONDS is real
DROP_SHARE = 0.7
# and by at least this many entities: a tiny setup losing one card is no alarm
DROP_MIN = 3
CONFIRM_SECONDS = 24 * 3600

# card types that draw recorded history, with their time-span option and default hours
HISTORY_CARDS: dict[str, tuple[str, float]] = {
    "history-graph": ("hours_to_show", 24),
    "sensor": ("hours_to_show", 24),
    "logbook": ("hours_to_show", 24),
    "map": ("hours_to_show", 0),
    "custom:mini-graph-card": ("hours_to_show", 24),
    "custom:apexcharts-card": ("graph_span", 24),
    "custom:history-explorer-card": ("defaultTimeRange", 24),
}
# card features that draw recorded history of their card's entity, with their option and default hours
HISTORY_FEATURES: dict[str, tuple[str, float]] = {
    "trend-graph": ("hours_to_show", 24),
}
# card types that draw long-term statistics
STATISTICS_CARDS = frozenset({"statistics-graph", "statistic"})

# YAML text scan
YAML_SKIP_DIRS = frozenset(
    {
        "custom_components",
        "deps",
        "backups",
        "tts",
        "www",
        "media",
        "share",
        "ssl",
        "node_modules",
        "__pycache__",
        "blueprints",
        "image",
        "venv",
        ".venv",
    }
)
YAML_SKIP_FILES = frozenset({"secrets.yaml", "automations.yaml", "scripts.yaml"})
YAML_MAX_FILES = 600
YAML_MAX_BYTES = 2_000_000
YAML_REFS_MAX = 10
TOKEN_RE = re.compile(r"(?<![\w.])([a-z_]+\.[a-z0-9_]+)(?![\w])")
DOMAIN_WIDE_RE = re.compile(r"\bstates\.([a-z_]+)(?![a-z0-9_.(\[])")
DYNAMIC_RE = re.compile(
    r"\b(?:expand|area_entities|device_entities|integration_entities|label_entities|"
    r"floor_entities)\s*\(|\bstates\s*\|"
)

# a time span as cards write it: "7d", "48h", "2weeks", "1y", history-explorer's
# "6o" (months), ApexCharts' "12min"; several parts add up ("1d 12h")
SPAN_PART_RE = re.compile(r"(\d+(?:\.\d+)?)\s*([a-z]*)")
SPAN_HOURS = {
    "": 1,
    "s": 1 / 3600, "sec": 1 / 3600, "second": 1 / 3600, "seconds": 1 / 3600,
    "m": 1 / 60, "min": 1 / 60, "mins": 1 / 60, "minute": 1 / 60, "minutes": 1 / 60,
    "h": 1, "hour": 1, "hours": 1,
    "d": 24, "day": 24, "days": 24,
    "w": 168, "week": 168, "weeks": 168,
    "o": 720, "month": 720, "months": 720,
    "y": 8760, "year": 8760, "years": 8760,
}  # fmt: skip
# a span that is set but cannot be read: the card may show any length, so it
# protects from every rule (ten years)
UNKNOWN_SPAN_HOURS = 24 * 3650


class Need(TypedDict):
    """A dashboard card that shows the history of an entity."""

    dashboard: str
    card: str
    # 0: only its long-term statistics
    days: int


class Helper(TypedDict):
    """A helper that uses an entity."""

    domain: str
    title: str


class _Reader(Helper):
    """The same, before it is known whether it counts."""

    # it, or all of its entities, are disabled
    off: NotRequired[bool]


class SwitchedOffUser(TypedDict):
    """A switched-off thing that names an entity: no use today."""

    # automation, script or helper
    type: str
    # of an automation or script
    id: NotRequired[str]
    # of a helper
    domain: NotRequired[str]
    title: NotRequired[str]


class Line(TypedDict):
    """A line in a YAML file."""

    file: str
    line: int


class Uses(TypedDict):
    """What uses an entity, as the panel shows it (see EntityUsage)."""

    automations: list[str]
    scripts: list[str]
    helpers: list[Helper]
    dashboards: list[Need]
    energy: bool
    history_readers: list[Helper]
    min_days: int
    statistics_cards: list[str]
    yaml: list[Line]
    dynamic: list[str]
    dashboard_cards: list[str]
    inactive: list[SwitchedOffUser]
    unknown: bool
    outside: list[outside_usage.Reader]
    unseen: list[str]


@dataclass
class EntityUsage:
    """Where one entity is referenced."""

    automations: list[str] = field(default_factory=list)
    scripts: list[str] = field(default_factory=list)
    helpers: list[Helper] = field(default_factory=list)
    dashboards: list[Need] = field(default_factory=list)
    energy: bool = False
    statistics_cards: list[str] = field(default_factory=list)
    yaml: list[Line] = field(default_factory=list)
    dynamic: list[str] = field(default_factory=list)
    # dashboards that show the entity in any card (titles)
    dashboard_cards: list[str] = field(default_factory=list)
    # dashboards whose custom cards of a kind Storage Manager does not know name it
    custom_cards: list[str] = field(default_factory=list)
    # references from switched-off things, which do not count as use: an
    # automation turned off, a disabled automation or script, a helper whose
    # config entry is disabled or all of whose entities are
    inactive: list[SwitchedOffUser] = field(default_factory=list)
    # dashboards that could not be read: whether they show this entity's
    # history is unknown, so a rule leaves it alone
    unreadable: list[str] = field(default_factory=list)
    # far fewer entities are named than before (see check_plausible): the use
    # of every entity counts as unknown
    implausible: bool = False
    # the Energy dashboard could not be read and this is a total it may read
    energy_unknown: bool = False
    # programs outside Home Assistant that name it
    outside: list[outside_usage.Reader] = field(default_factory=list)
    # installed apps that could use it, but whose files or settings cannot be read
    unseen: list[str] = field(default_factory=list)
    # the Supervisor could not be asked which apps there are
    outside_unknown: bool = False

    @property
    def unknown(self) -> bool:
        """What reads this entity cannot be told now: a rule leaves it alone."""
        return bool(self.unreadable) or self.implausible or self.outside_unknown

    @property
    def outside_history(self) -> bool:
        """A program outside Home Assistant reads its history, or an app's settings name it."""
        return any(
            o["reads"] in (outside_usage.HISTORY, outside_usage.SETTINGS) for o in self.outside
        )

    @property
    def outside_reads(self) -> bool:
        """A program outside Home Assistant is seen to read its history (not only named)."""
        return any(o["reads"] == outside_usage.HISTORY for o in self.outside)

    @property
    def outside_statistics(self) -> bool:
        """Its long-term statistics may be read outside Home Assistant."""
        return any(o["reads"] != outside_usage.VALUE for o in self.outside)

    @property
    def history_readers(self) -> list[Helper]:
        """Helpers that read this entity's recorded history."""
        return [h for h in self.helpers if h["domain"] in HISTORY_READERS]

    @property
    def min_days(self) -> int:
        """History a dashboard needs (0 = none)."""
        return max((d["days"] for d in self.dashboards), default=0)

    def as_dict(self) -> Uses:
        """JSON-serializable form."""
        return {
            "automations": self.automations,
            "scripts": self.scripts,
            "helpers": self.helpers,
            "dashboards": self.dashboards,
            "energy": self.energy,
            "history_readers": self.history_readers,
            "min_days": self.min_days,
            "statistics_cards": self.statistics_cards,
            "yaml": self.yaml,
            "dynamic": self.dynamic,
            "dashboard_cards": self.dashboard_cards,
            "inactive": self.inactive,
            "unknown": self.unknown,
            "outside": self.outside,
            "unseen": self.unseen,
        }

    @property
    def used(self) -> bool:
        """Referenced anywhere at all (domain-wide templates do not count)."""
        return bool(
            self.automations
            or self.scripts
            or self.helpers
            or self.dashboards
            or self.energy
            or self.statistics_cards
            or self.yaml
            or self.dashboard_cards
            or self.outside
        )

    @property
    def needs_statistics(self) -> bool:
        """Long-term statistics of this entity are shown or used somewhere (or may be)."""
        return self.energy or bool(self.statistics_cards) or self.outside_statistics or self.unknown


def _entity_refs(value: Any) -> Iterable[str]:
    """All entity ids inside nested config values."""
    if isinstance(value, str):
        if ENTITY_RE.match(value):
            yield value
    elif isinstance(value, dict):
        for item in value.values():
            yield from _entity_refs(item)
    elif isinstance(value, list | tuple):
        for item in value:
            yield from _entity_refs(item)


def span_hours(value: Any, default: float) -> float:
    """Hours a card's span option asks for ("7d", "48h", "6o", "1y", 24).

    No value: the card's default. A value that cannot be read: UNKNOWN_SPAN_HOURS,
    because the card may show any length of history.
    """
    if value is None:
        return default
    if isinstance(value, bool):
        return UNKNOWN_SPAN_HOURS
    if isinstance(value, int | float):
        return abs(float(value)) if math.isfinite(value) else UNKNOWN_SPAN_HOURS
    text = str(value).strip().lower().lstrip("+-").replace(" ", "")
    parts = SPAN_PART_RE.findall(text)
    if not text or "".join(n + u for n, u in parts) != text:
        return UNKNOWN_SPAN_HOURS
    if len(parts) > 1 and any(not unit for _, unit in parts):
        return UNKNOWN_SPAN_HOURS  # "1h25": which unit is meant cannot be told
    try:
        return sum(float(n) * SPAN_HOURS[unit] for n, unit in parts)
    except KeyError:
        return UNKNOWN_SPAN_HOURS


# keys that shift a card's span back in time: ApexCharts "offset" (span and
# series), history-explorer "defaultTimeOffset"
OFFSET_KEYS = frozenset({"offset", "defaulttimeoffset"})


def _shift_hours(value: Any) -> float:
    """Hours one offset reaches back; an upper-case unit (history-explorer "0D") aligns
    to the start of that unit, which reaches up to one unit further."""
    hours = span_hours(value, 0)
    if isinstance(value, str):
        units = re.findall(r"[A-Za-z]+", value)
        if units and units[-1].isupper() and units[-1].lower() in SPAN_HOURS:
            hours += SPAN_HOURS[units[-1].lower()]
    return hours


def _offset_hours(card: Any) -> float:
    """How much further back than its span a card reads: offsets and a wider span start."""
    if isinstance(card, list):
        return max((_offset_hours(item) for item in card), default=0.0)
    if not isinstance(card, dict):
        return 0.0
    own = max(
        (_shift_hours(v) for k, v in card.items() if str(k).lower() in OFFSET_KEYS), default=0.0
    )
    return max([own, *(_offset_hours(v) for v in card.values() if isinstance(v, dict | list))])


def _start_hours(card: dict[str, Any]) -> float:
    """ApexCharts "span: start: week" draws from the start of that unit: up to one unit back."""
    span = card.get("span")
    start = str(span.get("start") or "").lower() if isinstance(span, dict) else ""
    if not start:
        return 0.0
    # "isoWeek" starts on Monday; a start that cannot be read may reach any length back
    return SPAN_HOURS.get(start, 168.0 if start == "isoweek" else UNKNOWN_SPAN_HOURS)


def _card_entities(card: dict[str, Any]) -> list[str]:
    found: list[str] = []
    entity = card.get("entity")
    if isinstance(entity, str):
        found.append(entity)
    for item in card.get("entities") or []:
        if isinstance(item, str):
            found.append(item)
        elif isinstance(item, dict) and isinstance(item.get("entity"), str):
            found.append(item["entity"])
    return [e for e in found if ENTITY_RE.match(e)]


def walk_cards(config: Any) -> Iterable[dict[str, Any]]:
    """Every card dict in a dashboard config (views, sections, stacks, ...)."""
    if isinstance(config, dict):
        if isinstance(config.get("type"), str):
            yield config
        for value in config.values():
            yield from walk_cards(value)
    elif isinstance(config, list):
        for item in config:
            yield from walk_cards(item)


def dashboard_requirements(config: dict[str, Any], title: str) -> dict[str, Need]:
    """entity_id -> strongest history requirement within one dashboard."""
    result: dict[str, Need] = {}
    for card in walk_cards(config):
        # the card itself, and features on it (a tile's trend graph) that draw its entity's history
        found: list[tuple[str, float]] = []
        spec = HISTORY_CARDS.get(str(card["type"]))
        if spec is not None:
            # a span shifted back (yesterday, last week) reads that much further
            hours = span_hours(card.get(spec[0]), spec[1])
            if hours <= 0 and spec[1] > 0:
                hours = spec[1]  # Home Assistant shows its default for 0 (history graph, sensor)
            hours = max(hours, _start_hours(card)) + _offset_hours(card)
            found.append((str(card["type"]), hours))
        features = card.get("features")
        for feature in features if isinstance(features, list) else []:
            if not isinstance(feature, dict):
                continue
            fspec = HISTORY_FEATURES.get(str(feature.get("type")))
            if fspec is not None:
                found.append((str(feature["type"]), span_hours(feature.get(fspec[0]), fspec[1])))
        # every entity id in the card: custom cards nest them (ApexCharts "series",
        # history-explorer "graphs"); a few more is the safe side
        names = sorted({*_card_entities(card), *_entity_refs(card)}) if found else []
        for kind, hours in found:
            if hours <= 0:
                continue
            days = max(1, math.ceil(min(hours, UNKNOWN_SPAN_HOURS) / 24))
            for entity_id in names:
                current = result.get(entity_id)
                if current is None or days > current["days"]:
                    result[entity_id] = {"dashboard": title, "card": kind, "days": days}
    return result


def dashboard_custom(config: dict[str, Any]) -> set[str]:
    """Entities a custom card names whose kind Storage Manager does not know.

    Whether such a card draws history cannot be told: "don't record" leaves them.
    """
    found: set[str] = set()
    for card in walk_cards(config):
        kind = str(card["type"])
        features = card.get("features")
        custom_feature = isinstance(features, list) and any(
            isinstance(f, dict) and str(f.get("type", "")).startswith("custom:") for f in features
        )
        if (kind.startswith("custom:") and kind not in HISTORY_CARDS) or custom_feature:
            # a custom feature draws for its card's entity
            found.update(_entity_refs(card))
    return found


def dashboard_mentions(config: dict[str, Any]) -> set[str]:
    """Every entity id a dashboard names, in any card or template text."""
    import json  # noqa: PLC0415

    return set(TOKEN_RE.findall(json.dumps(config)))


def dashboard_statistics(config: dict[str, Any], title: str) -> set[str]:
    """Entities whose long-term statistics a dashboard draws."""
    found: set[str] = set()
    for card in walk_cards(config):
        if str(card["type"]) in STATISTICS_CARDS:
            found.update(_card_entities(card))
    return found


def scan_yaml(
    config_dir: str, wanted: set[str]
) -> tuple[dict[str, list[Line]], dict[str, list[str]]]:
    """Literal references in the YAML files of the config folder (blocking).

    Returns entity -> [{"file", "line"}] and domain -> files with templates
    that read every entity of a domain. Automations and scripts are left to
    Home Assistant's own lookups.
    """
    import os  # noqa: PLC0415

    refs: dict[str, list[Line]] = {}
    dynamic: dict[str, list[str]] = {}
    files = 0
    for root, dirs, names in os.walk(config_dir):
        dirs[:] = sorted(d for d in dirs if d not in YAML_SKIP_DIRS and not d.startswith("."))
        for name in sorted(names):
            if not name.endswith((".yaml", ".yml")) or name in YAML_SKIP_FILES:
                continue
            path = os.path.join(root, name)
            files += 1
            if files > YAML_MAX_FILES:
                return refs, dynamic
            try:
                if os.path.getsize(path) > YAML_MAX_BYTES:
                    continue
                with open(path, encoding="utf-8", errors="replace") as handle:
                    lines = handle.read().splitlines()
            except OSError:
                continue
            rel = os.path.relpath(path, config_dir)
            if rel.startswith("packages") and name.startswith("storage_manager"):
                continue  # our own package names every excluded entity
            for number, line in enumerate(lines, start=1):
                if line.lstrip().startswith("#"):
                    continue
                for token in TOKEN_RE.findall(line):
                    if token in wanted:
                        found = refs.setdefault(token, [])
                        if len(found) < YAML_REFS_MAX:
                            found.append({"file": rel, "line": number})
                for domain in DOMAIN_WIDE_RE.findall(line):
                    if rel not in dynamic.setdefault(domain, []):
                        dynamic[domain].append(rel)
                if DYNAMIC_RE.search(line) and rel not in dynamic.setdefault("*", []):
                    dynamic["*"].append(rel)  # a caveat for the panel, not per entity
    return refs, dynamic


def _platform_entities(hass: HomeAssistant, integration: str) -> list[Any]:
    """Running entities of an integration that were set up from YAML."""
    from homeassistant.helpers.entity_platform import (  # noqa: PLC0415
        async_get_platforms,
    )

    out: list[Any] = []
    for platform in async_get_platforms(hass, integration):
        if platform.config_entry is None:
            out.extend(platform.entities.values())
    return out


def yaml_history_readers(hass: HomeAssistant) -> dict[str, list[_Reader]]:
    """YAML helpers that read the recorded history of another entity.

    UI helpers are found through their config entries; YAML ones only
    through their running entities. The attribute names are internal to the
    helpers, so a missing one simply means the helper is not found.
    """
    found: dict[str, list[_Reader]] = {}

    def add(source: Any, domain: str, entity: Any) -> None:
        if isinstance(source, str) and ENTITY_RE.match(source):
            found.setdefault(source, []).append(
                {"domain": domain, "title": str(getattr(entity, "entity_id", None) or domain)}
            )

    for entity in _platform_entities(hass, "statistics"):
        add(getattr(entity, "_source_entity_id", None), "statistics", entity)
    for entity in _platform_entities(hass, "history_stats"):
        stats = getattr(getattr(entity, "coordinator", None), "_history_stats", None)
        add(getattr(stats, "entity_id", None), "history_stats", entity)
    for entity in _platform_entities(hass, "filter"):
        add(getattr(entity, "_entity", None), "filter", entity)
    return found


async def _dashboards(
    hass: HomeAssistant,
) -> tuple[dict[str, list[Need]], dict[str, set[str]], list[str], dict[str, set[str]]]:
    """History needs per entity, the dashboards that name each entity, the
    dashboards that could not be read (their needs are unknown), and the
    dashboards whose custom cards of an unknown kind name each entity."""
    mentions: dict[str, set[str]] = {}
    custom: dict[str, set[str]] = {}
    try:
        from homeassistant.components.lovelace.const import (  # noqa: PLC0415
            LOVELACE_DATA,
            ConfigNotFound,
        )
    except ImportError:  # pragma: no cover
        return {}, mentions, [], custom
    data = hass.data.get(LOVELACE_DATA)
    if data is None:
        return {}, mentions, [], custom
    out: dict[str, list[Need]] = {}
    unreadable: list[str] = []
    for url_path, dashboard in list(data.dashboards.items()):
        try:
            config = await dashboard.async_load(False)
        except ConfigNotFound:
            if getattr(dashboard, "mode", None) == "yaml":
                # a YAML dashboard whose file is gone: what it showed is unknown
                _LOGGER.warning("Dashboard %s has no YAML file", url_path)
                unreadable.append(str(url_path or "Overview"))
            continue  # empty or generated by Home Assistant: no cards of its own
        except Exception as err:  # noqa: BLE001 - counted as unreadable, see below
            # a broken YAML dashboard may show history of anything: what
            # it needs is unknown, so nothing it could read counts as unused
            _LOGGER.warning("Dashboard %s could not be read: %s", url_path, err)
            unreadable.append(str(url_path or "Overview"))
            continue
        title = str(config.get("title") or url_path or "Overview")
        for entity_id in dashboard_mentions(config):
            mentions.setdefault(entity_id, set()).add(title)
        for entity_id in dashboard_custom(config):
            custom.setdefault(entity_id, set()).add(title)
        for entity_id, need in dashboard_requirements(config, title).items():
            out.setdefault(entity_id, []).append(need)
        for entity_id in dashboard_statistics(config, title):
            out.setdefault(entity_id, []).append(
                {"dashboard": title, "card": "statistics", "days": 0}
            )
    return out, mentions, unreadable, custom


async def _energy_entities(hass: HomeAssistant) -> set[str]:
    try:
        from homeassistant.components.energy.data import (  # noqa: PLC0415
            async_get_manager,
        )

        manager = await async_get_manager(hass)
    except Exception as err:  # noqa: BLE001 - energy not set up
        _LOGGER.debug("Energy preferences not available: %s", err)
        return set()
    found: set[str] = set()

    def _collect(value: Any) -> None:
        if isinstance(value, dict):
            for key, item in value.items():
                if key.startswith("stat_") and isinstance(item, str):
                    found.add(item)
                else:
                    _collect(item)
        elif isinstance(value, list):
            for item in value:
                _collect(item)

    _collect(manager.data or {})
    # cost and compensation sensors the energy integration creates itself:
    # the dashboard reads their statistics although no preference names them
    for entry in er.async_get(hass).entities.values():
        if entry.platform == "energy":
            found.add(entry.entity_id)
    return found


class EnergyUnknownError(HomeAssistantError):
    """The energy preferences exist but could not be read."""


async def async_energy_statistics(hass: HomeAssistant) -> set[str]:
    """Statistic ids the energy dashboard reads (configured ones and its cost sensors).

    Raises EnergyUnknownError when the energy integration is loaded but its
    preferences cannot be read: deleting by age must not guess then, or the
    energy statistics would fall under the limit for all others.
    """
    if "energy" in hass.config.components:
        try:
            from homeassistant.components.energy.data import (  # noqa: PLC0415
                async_get_manager,
            )

            await async_get_manager(hass)
        except Exception as err:
            raise EnergyUnknownError(f"Energy preferences not readable: {err}") from err
    return await _energy_entities(hass)


def _is_total(hass: HomeAssistant, entity_id: str) -> bool:
    """A sensor the energy dashboard could read: its statistics have a sum."""
    state = hass.states.get(entity_id)
    return state is not None and state.attributes.get("state_class") in (
        "total",
        "total_increasing",
    )


def _switched_off(hass: HomeAssistant, entity_id: str) -> bool:
    """An automation turned off, or any entity disabled in the registry."""
    entry = er.async_get(hass).async_get(entity_id)
    if entry is not None and entry.disabled_by is not None:
        return True
    state = hass.states.get(entity_id)
    return entity_id.startswith("automation.") and state is not None and state.state == STATE_OFF


def _entry_off(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """A config entry that is disabled, or all of whose entities are."""
    if entry.disabled_by is not None:
        return True
    entities = er.async_entries_for_config_entry(er.async_get(hass), entry.entry_id)
    return bool(entities) and all(e.disabled_by is not None for e in entities)


def _helpers(hass: HomeAssistant) -> dict[str, list[_Reader]]:
    out: dict[str, list[_Reader]] = {}
    for entry in hass.config_entries.async_entries():
        if entry.domain in ("storage_manager",):
            continue
        refs = set(_entity_refs(dict(entry.options))) | set(_entity_refs(dict(entry.data)))
        if not refs:
            continue
        off = _entry_off(hass, entry)
        for entity_id in refs:
            out.setdefault(entity_id, []).append(
                {"domain": entry.domain, "title": entry.title, "off": off}
            )
    return out


def check_plausible(state: UsageCheck, count: int, now: float) -> bool:
    """Whether ``count`` named entities is believable against ``state``, which it updates.

    ``state``: ``base`` (last accepted number), ``low`` and ``low_at`` (a far
    lower number and when it was first seen), ``last`` (the number seen last
    while it is held). Growth and small falls are
    accepted at once. A fall by more than 30 % is not, until the lower
    number is seen again at least CONFIRM_SECONDS later.
    """
    base = state.get("base")
    low, low_at = state.get("low"), state.get("low_at")
    if (
        base is None
        or count >= base * DROP_SHARE
        or base - count < DROP_MIN
        or (
            low is not None
            and low_at is not None
            and now - low_at >= CONFIRM_SECONDS
            and count >= low * DROP_SHARE
        )
    ):
        state["base"] = count
        state.pop("low", None)
        state.pop("low_at", None)
        state.pop("last", None)
        return True
    if low is None or low_at is None or count < low * DROP_SHARE or now < low_at:
        # a clock set back counts the day afresh rather than waiting for the old time
        state["low"], state["low_at"] = count, now
    # the number seen last: the notice names it, not the first low one
    state["last"] = count
    return False


def footprint(
    dashboards: Iterable[str], mentions: Iterable[str], helpers: Iterable[str], energy: set[str]
) -> int:
    """How many entities the dashboards, the helpers (UI and YAML) and the Energy dashboard name."""
    return len({*dashboards, *mentions, *helpers, *energy})


async def async_collect(
    hass: HomeAssistant,
    entity_ids: Iterable[str],
    plausibility: UsageCheck | None = None,
    now: float = 0.0,
    folders: dict[str, float | None] | None = None,
    grafana: Reads | None = None,
) -> dict[str, EntityUsage]:
    """Usage for the given entities (others are skipped for speed).

    ``plausibility``: the state of check_plausible, updated in place; when
    the use is not believable, every entity's use counts as unknown.
    ``folders``: the same for the folders of outside programs (check_folders).
    ``grafana``: the dashboards in Grafana, of which those that read Home
    Assistant's own database count.
    """
    wanted = set(entity_ids)
    dashboards, mentions, unreadable, custom = await _dashboards(hass)
    try:
        energy = await async_energy_statistics(hass)
        energy_unknown = False
    except EnergyUnknownError as err:
        # the energy dashboard is set up but unreadable: every sensor it could
        # read (a total) counts as used, rather than looking unused
        _LOGGER.warning("%s; totals count as used by the energy dashboard", err)
        energy, energy_unknown = set(), True
    helpers = _helpers(hass)
    for entity_id, readers in yaml_history_readers(hass).items():
        helpers.setdefault(entity_id, []).extend(readers)
    implausible = False
    if plausibility is not None:
        count = footprint(dashboards, mentions, helpers, energy)
        base = plausibility.get("base")
        implausible = not check_plausible(plausibility, count, now)
        if implausible and plausibility.get("low_at") == now:
            _LOGGER.warning(
                "Far fewer entities are used than before (%s instead of %s): "
                "rules wait until this is confirmed",
                count,
                base,
            )
    try:
        yaml_refs, dynamic = await hass.async_add_executor_job(
            scan_yaml, hass.config.config_dir, wanted
        )
    except Exception as err:  # noqa: BLE001 - an unreadable config folder is no reason to fail
        _LOGGER.debug("YAML scan failed: %s", err)
        yaml_refs, dynamic = {}, {}
    outside = await outside_usage.async_collect(hass, wanted, folders, now)
    if grafana is not None:
        for entity_id, titles in grafana.database.items():
            for title in titles if entity_id in wanted else ():
                outside.add([entity_id], "Grafana", title, outside_usage.HISTORY)
        if grafana.unknown:
            outside.unseen.append("Grafana")
            # it can be read later: until then nothing is taken for unused
            outside.unknown = outside.unknown or grafana.unknown == UNREAD
    automations_fn = scripts_fn = None
    if "automation" in hass.config.components:
        from homeassistant.components.automation import (  # noqa: PLC0415
            automations_with_entity,
        )

        automations_fn = automations_with_entity
    if "script" in hass.config.components:
        from homeassistant.components.script import scripts_with_entity  # noqa: PLC0415

        scripts_fn = scripts_with_entity

    result: dict[str, EntityUsage] = {}
    for entity_id in wanted:
        automations = sorted(automations_fn(hass, entity_id)) if automations_fn else []
        scripts = sorted(scripts_fn(hass, entity_id)) if scripts_fn else []
        entity_helpers = helpers.get(entity_id, [])
        inactive: list[SwitchedOffUser] = [
            {"type": kind, "id": ref}
            for kind, refs in (("automation", automations), ("script", scripts))
            for ref in refs
            if _switched_off(hass, ref)
        ]
        inactive += [
            {"type": "helper", "domain": h["domain"], "title": h["title"]}
            for h in entity_helpers
            if h.get("off")
        ]
        off_ids = {i["id"] for i in inactive if "id" in i}
        usage = EntityUsage(
            automations=[a for a in automations if a not in off_ids],
            scripts=[s for s in scripts if s not in off_ids],
            helpers=[
                {"domain": h["domain"], "title": h["title"]}
                for h in entity_helpers
                if not h.get("off")
            ],
            inactive=inactive,
            dashboards=[d for d in dashboards.get(entity_id, []) if d["days"]],
            energy=entity_id in energy or (energy_unknown and _is_total(hass, entity_id)),
            energy_unknown=energy_unknown and _is_total(hass, entity_id),
            statistics_cards=sorted(
                {d["dashboard"] for d in dashboards.get(entity_id, []) if not d["days"]}
            ),
            # AppDaemon's apps.yaml is listed with AppDaemon, not a second time as YAML
            yaml=[
                y
                for y in yaml_refs.get(entity_id, [])
                if not any(o["where"] == y["file"] for o in outside.refs.get(entity_id, []))
            ],
            # only templates that loop over the entity's own domain; expand()
            # or area_entities() could reach anything and would flag everything
            dynamic=dynamic.get(entity_id.split(".", 1)[0], []),
            dashboard_cards=sorted(mentions.get(entity_id, set())),
            custom_cards=sorted(custom.get(entity_id, set())),
            unreadable=unreadable,
            implausible=implausible,
            outside=outside.refs.get(entity_id, []),
            unseen=outside.unseen,
            outside_unknown=outside.unknown,
        )
        result[entity_id] = usage
    return result
