"""The entity list and the detail sheet: rows, usage, raw rows, writers, templates."""

from __future__ import annotations

import logging
import time
from typing import TYPE_CHECKING, NotRequired, TypedDict

from homeassistant.const import STATE_UNAVAILABLE
from homeassistant.core import HomeAssistant, State
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import (
    area_registry as ar,
)
from homeassistant.helpers import (
    device_registry as dr,
)
from homeassistant.helpers import (
    entity_registry as er,
)
from homeassistant.loader import async_get_loaded_integration
from homeassistant.util import dt as dt_util

from . import (
    advisor,
    database,
    estimate,
    recorder_config,
    recorder_usage,
    template_builder,
)
from . import usage as usage_mod
from .advice import EntityAdvice, InboxGroup, InboxItem, build_inbox
from .analysis_types import EntityInfo, EventInfo
from .const import (
    RETENTION_TIERS,
    TIER_EXCLUDED,
    USAGE_MAX_AGE,
)
from .emergency import EventType
from .group_rules import NamedBy, protects, rule_days, sensor_class
from .keep_longer import Status as KeepLongerStatus
from .outside_usage import VALUE
from .targets import changes_database

if TYPE_CHECKING:
    from .coordinator import StorageCoordinator

_LOGGER = logging.getLogger(__name__)


class Page(TypedDict):
    """Stored rows, newest first."""

    kind: str
    rows: list[database.StateRow] | list[database.StatisticRow]
    # where the next page starts; None: this is the last
    next: float | None


class WritingEntity(TypedDict):
    """An entity that wrote in the period."""

    entity_id: str
    name: str
    rows: int
    bytes: int


class WrittenEvents(TypedDict):
    """An event type written in the period."""

    event_type: str
    rows: int
    bytes: int


class Period(TypedDict):
    """Who wrote in a period."""

    start: float
    end: float
    states: list[WritingEntity]
    events: list[WrittenEvents]
    # rows older than the retention are gone: the period may be partly empty
    complete_from: float


class Detail(database.EntityDetail):
    """The detail sheet of one entity."""

    usage: usage_mod.Uses | None
    advice: EntityAdvice | None
    info: EntityInfo
    # size, rows and rate come from the analysis; the rest is read now
    analysis_at: float | None
    keep_days: int


class Switch(TypedDict):
    """What reads the original's history and has to use its lean copy instead."""

    # dashboard, statistics_card, helper, outside or energy
    type: str
    dashboard: NotRequired[str]
    card: NotRequired[str]
    days: NotRequired[int]
    domain: NotRequired[str]
    title: NotRequired[str]
    app: NotRequired[str]
    where: NotRequired[str]
    reads: NotRequired[str]


class Template(template_builder.Built):
    """A lean copy, not written yet."""

    switch: list[Switch]
    # ids another entity has already
    taken: list[str]
    packages: bool


class Group(NamedBy):
    """The rule an entity follows."""

    # what uses it needs more: the rule does not cut; and that is only for want of knowing
    protected: bool
    unknown: bool


class Row(TypedDict):
    """One entity in the list."""

    entity_id: str
    name: str
    domain: str
    integration: str | None
    area: str | None
    # what a rule for an area or a kind of sensor goes by: the registry only
    area_id: str | None
    sensor_class: str | None
    device: str | None
    device_id: str | None
    rows: int
    rows_24h: int
    # also without states: a broken device, its history long gone
    stat_rows: int
    attr_only: int
    est_bytes: int
    est_state_bytes: int
    # what each shorter tier frees: the panel adds up what is chosen
    frees: dict[str, int]
    oldest: float | None
    newest: float | None
    tier: str
    # the rule of its device or integration, when it has none of its own
    group: Group | None
    # the rule that would apply without its own setting
    rule: str | None
    # rules that name it but lose: to its own setting, or to the device's rule
    overridden: list[NamedBy]
    # its own setting came from the automatic rule for its kind of sensor
    auto: bool
    excluded: bool
    # a "don't record" rule of its device or integration excludes it
    rule_excluded: bool
    recorded: bool
    excluded_by_yaml: bool
    orphan: bool
    # one of the largest that make up most of the history
    top: bool
    advice: EntityAdvice | None
    used: str | None
    disabled: bool
    unavailable: bool
    defined_in: str


class Listing(TypedDict):
    """The list of entities, the largest first, and what the panel shows with it."""

    rows: list[Row]
    disabled_used: int
    analysis_at: float | None
    # what the byte figures are worth (analysis_types.Totals)
    calibrated: bool
    estimated_sizes: bool
    scaled_to_file: bool
    sizes_from_recorder: bool
    dialect: str | None
    loose_attribute_bytes: int
    events: list[EventInfo]
    table_sizes: dict[str, int]
    keep_days: int
    keep_longer: KeepLongerStatus
    packages_available: bool
    yaml_filters: recorder_config.YamlFilters
    group_rules: dict[str, str]
    # analysis, recorder (Home Assistant's own report) or None
    size_source: str | None
    event_retention: dict[str, int]
    total_bytes: int
    top_count: int
    rest_count: int
    rest_bytes: int
    inbox: list[InboxItem | InboxGroup]
    inbox_saving: int
    kinds: list[advisor.Kind]
    event_types: list[EventType]
    dismissed_count: int
    size_history: list[list[float]]
    # when something changed what the database holds
    changes: list[str]
    integration_names: dict[str, str]


class Hidden(TypedDict):
    """The apps whose notice is hidden."""

    hidden: list[str]


def _integration_names(hass: HomeAssistant, domains: set[str]) -> dict[str, str]:
    """Display names of loaded integrations (custom ones have no translated title)."""
    names: dict[str, str] = {}
    for domain in domains:
        try:
            names[domain] = async_get_loaded_integration(hass, domain).name
        except Exception as err:  # noqa: BLE001 - not loaded: the panel falls back to the key
            _LOGGER.debug("No name for integration %s: %s", domain, err)
            continue
    return names


def _group(
    group: NamedBy | None, usage: usage_mod.EntityUsage | None, standard: int
) -> Group | None:
    """The rule an entity follows; protected as the retention runs judge it."""
    if group is None:
        return None
    if (rule_days(group["tier"]) or 0) >= standard:
        return {**group, "protected": False, "unknown": False}  # cuts nothing to protect from
    if usage is None or usage.unknown:
        return {**group, "protected": True, "unknown": True}
    protected = protects(usage, group["tier"], standard)
    return {**group, "protected": protected, "unknown": False}


def _used_flag(entity_usage: usage_mod.EntityUsage | None) -> str | None:
    """yes / dynamic / no for the usage facet (None: not known)."""
    if entity_usage is None:
        return None
    if entity_usage.used:
        return "yes"
    return "dynamic" if entity_usage.dynamic else "no"


def _defined_in(entry: er.RegistryEntry | None, state: State | None) -> str:
    """Where an entity comes from: ui, yaml, yaml_no_id or gone."""
    if entry is not None:
        return "ui" if entry.config_entry_id else "yaml"
    return "yaml_no_id" if state is not None else "gone"


class EntityList:
    """The entity list and the detail sheet: rows, usage, raw rows, writers, templates."""

    def __init__(self, coordinator: StorageCoordinator) -> None:
        """Keep the coordinator: hass, store and the shared data come from it."""
        self._c = coordinator
        self._usage: dict[str, usage_mod.EntityUsage] = {}
        self._usage_at = 0.0

    async def async_raw_rows(
        self, entity_id: str, kind: str, before: float | None, limit: int
    ) -> Page:
        """A page of stored rows, newest first, with the cursor for the next page."""
        rows = await database.async_raw_rows(self._c.hass, entity_id, kind, before, limit + 1)
        more = len(rows) > limit
        rows = rows[:limit]
        return {
            "kind": kind,
            "rows": rows,
            "next": rows[-1]["ts"] if more and rows else None,
        }

    async def async_writers(self, start: float, end: float) -> Period:
        """Who wrote in a period, with the bytes estimated from the analysis."""
        if end <= start:
            raise HomeAssistantError("Empty period")
        found = await database.async_writers(self._c.hass, start, end)
        analysis = self._c.store.data.analysis or {}
        entities = analysis.get("entities") or {}
        events = {e["event_type"]: e for e in analysis.get("events") or []}
        states_meta = self._c.hass.states

        def per_row(size: int, rows: int) -> float:
            return size / rows if rows else 0.0

        def state_row(entity_id: str) -> float:
            info = entities.get(entity_id) or {}
            return per_row(estimate.state_bytes(info), info.get("rows") or 0)

        def event_row(event_type: str) -> float:
            info = events.get(event_type) or {}
            return per_row(info.get("est_bytes") or 0, info.get("rows") or 0)

        writers: list[WritingEntity] = []
        for entity_id, rows in found["states"]:
            state = states_meta.get(entity_id)
            writers.append(
                {
                    "entity_id": entity_id,
                    "name": (state.name if state is not None else None) or entity_id,
                    "rows": rows,
                    "bytes": int(rows * state_row(entity_id)),
                }
            )
        event_rows: list[WrittenEvents] = [
            {
                "event_type": event_type,
                "rows": rows,
                "bytes": int(rows * event_row(event_type)),
            }
            for event_type, rows in found["events"]
        ]
        # the recorder purges rows older than its keep_days every night
        oldest = time.time() - self._c.standard_days() * 86400
        return {
            "start": start,
            "end": end,
            "states": writers,
            "events": event_rows,
            "complete_from": oldest,
        }

    async def async_entity_detail(self, entity_id: str) -> Detail:
        """Detail sheet data for one entity."""
        detail = await database.async_entity_detail(self._c.hass, entity_id)
        usage = (await self.async_usage({entity_id})).get(entity_id)
        advice = (await self._c.async_advice()).get(entity_id)
        analysis = self._c.store.data.analysis or {}
        info = (analysis.get("entities") or {}).get(entity_id, {})
        return {
            **detail,
            "usage": usage.as_dict() if usage else None,
            "advice": advice,
            "info": info,
            "analysis_at": analysis.get("generated_at"),
            "keep_days": self._c.standard_days(),
        }

    async def async_attribute_template(
        self, entity_id: str, attributes: list[str], language: str | None = None
    ) -> Template:
        """YAML for a template entity that records only what is needed.

        Also lists what reads the original's history and would have to use
        the new entity instead; automations only need the current state and
        can keep using the original.
        """
        state = self._c.hass.states.get(entity_id)
        if state is None:
            raise HomeAssistantError(f"Unknown entity {entity_id}")
        unknown = [a for a in attributes if a not in state.attributes]
        if unknown:
            raise HomeAssistantError(f"Unknown attributes: {', '.join(unknown)}")
        result = template_builder.build(
            entity_id,
            name=state.name or entity_id,
            attributes=dict(state.attributes),
            extra=attributes,
            language=language or self._c.hass.config.language or "en",
        )
        usage = (await self.async_usage({entity_id})).get(entity_id)
        switch: list[Switch] = []
        if usage is not None:
            switch += [
                {
                    "type": "dashboard",
                    "dashboard": d["dashboard"],
                    "card": d["card"],
                    "days": d["days"],
                }
                for d in usage.dashboards
            ]
            switch += [{"type": "statistics_card", "dashboard": d} for d in usage.statistics_cards]
            switch += [
                {"type": "helper", "domain": h["domain"], "title": h["title"]}
                for h in usage.history_readers
            ]
            switch += [
                {"type": "outside", "app": o["app"], "where": o["where"], "reads": o["reads"]}
                for o in usage.outside
                if o["reads"] != VALUE
            ]
            if usage.energy:
                switch.append({"type": "energy"})
        taken = [e for e in result["entity_ids"] if self._c.hass.states.get(e) is not None]
        return {
            **result,
            "switch": switch,
            "taken": taken,
            "packages": self._c.packages.available,
        }

    async def async_entity_rows(self) -> Listing:
        """All entities with recording info and advice, sorted by size."""
        hass = self._c.hass
        if self._c.keep_longer.by_hand or self._c.days_to_write:
            await self._c.async_refresh_locked()  # the line may have changed since
        ent_reg = er.async_get(hass)
        dev_reg = dr.async_get(hass)
        area_reg = ar.async_get(hass)
        analysis = self._c.store.data.analysis or {}
        stats = analysis.get("entities") or {}
        # before the own analysis has run once: the recorder's report, where there is one
        source = "analysis" if stats else None
        if not stats and (sizes := await recorder_usage.async_entity_sizes(hass)):
            stats, source = sizes, "recorder"
        data = self._c.store.data
        advice = await self._c.async_advice()
        top = advisor.mark_top({e: int(i.get("est_bytes", 0)) for e, i in stats.items()})
        statistics = (data.analysis or {}).get("statistics") or {}
        ids = (
            set(hass.states.async_entity_ids())
            | set(stats)
            | set(data.retention)
            | set(data.excluded)
        )
        known = self._c.known_entities()
        # disabled entities that something switched on still uses: listed too,
        # an automation or a card naming them no longer works
        disabled = {e.entity_id for e in ent_reg.entities.values() if e.disabled_by is not None}
        try:
            usage = await self.async_usage(ids | disabled)
        except Exception:  # noqa: BLE001 - the list works without the usage facet
            _LOGGER.debug("Usage for the entity list not available", exc_info=True)
            usage = {}
        ids |= {e for e in disabled if (u := usage.get(e)) is not None and u.used}
        groups = self._c.group_rules.resolve()
        # rules that reach an entity with its own setting: the panel offers "standard"
        reaching = self._c.group_rules.resolve(own_too=True)
        # every rule that names an entity: those that do not apply are overridden
        named = self._c.group_rules.reaching()
        auto = set(data.auto_applied)
        rule_excluded = set(data.rule_excluded)
        rows: list[Row] = []
        for entity_id in ids:
            entry = ent_reg.async_get(entity_id)
            state = hass.states.get(entity_id)
            device = dev_reg.async_get(entry.device_id) if entry and entry.device_id else None
            area_id = (entry.area_id if entry else None) or (device.area_id if device else None)
            area = area_reg.async_get_area(area_id) if area_id else None
            info = stats.get(entity_id) or {}
            rule = groups.get(entity_id)
            would = reaching.get(entity_id)
            name = None
            if state is not None:
                name = state.attributes.get("friendly_name")
            if not name and entry:
                name = entry.name or entry.original_name
            excluded_by_us = entity_id in data.excluded
            recorded = recorder_config.is_recorded(hass, entity_id)
            rows.append(
                {
                    "entity_id": entity_id,
                    "name": name or entity_id,
                    "domain": entity_id.split(".", 1)[0],
                    "integration": entry.platform if entry else None,
                    "area": area.name if area else None,
                    "area_id": area.id if area and entry else None,
                    "sensor_class": sensor_class(entry) if entry else None,
                    "device": (device.name_by_user or device.name) if device else None,
                    "rows": info.get("rows", 0),
                    "rows_24h": info.get("rows_24h", 0),
                    "stat_rows": int((statistics.get(entity_id) or {}).get("rows", 0)),
                    "attr_only": info.get("attr_only", 0),
                    "est_bytes": info.get("est_bytes", 0),
                    "est_state_bytes": info.get("est_state_bytes", info.get("est_bytes", 0)),
                    "frees": {
                        tier: estimate.freed_bytes(info, days)
                        for tier, days in (*RETENTION_TIERS.items(), (TIER_EXCLUDED, 0))
                    }
                    if info.get("rows")
                    else {},
                    "oldest": info.get("oldest"),
                    "tier": self._c.tier_of(entity_id),
                    "group": _group(rule, usage.get(entity_id), self._c.standard_days()),
                    "rule": would["rule"] if would else None,
                    "overridden": [
                        r
                        for r in named.get(entity_id, [])
                        if rule is None or r["rule"] != rule["rule"]
                    ],
                    "auto": entity_id in auto,
                    "device_id": entry.device_id if entry else None,
                    "excluded": excluded_by_us,
                    "rule_excluded": entity_id in rule_excluded,
                    "recorded": recorded,
                    "excluded_by_yaml": (not recorded)
                    and entity_id not in self._c.excluded_at_start,
                    "orphan": entity_id not in known,
                    "top": entity_id in top,
                    "advice": advice.get(entity_id),
                    "newest": info.get("newest"),
                    "used": _used_flag(usage.get(entity_id)),
                    "disabled": entry is not None and entry.disabled_by is not None,
                    "unavailable": state is not None and state.state == STATE_UNAVAILABLE,
                    "defined_in": _defined_in(entry, state),
                }
            )
        rows.sort(key=lambda r: (r["est_bytes"], r["rows"]), reverse=True)
        total = sum(r["est_bytes"] for r in rows) or 0
        rest = [r for r in rows if not r["top"]]
        inbox = build_inbox(rows)
        return {
            "rows": rows,
            "disabled_used": sum(1 for r in rows if r["disabled"] and r["used"] == "yes"),
            "analysis_at": analysis.get("generated_at"),
            "calibrated": (analysis.get("totals") or {}).get("calibrated", False),
            "estimated_sizes": (analysis.get("totals") or {}).get("estimated_sizes", True),
            "scaled_to_file": (analysis.get("totals") or {}).get("scaled_to_file", False),
            "sizes_from_recorder": (analysis.get("totals") or {}).get("sizes_from_recorder", False),
            "dialect": analysis.get("dialect"),
            "loose_attribute_bytes": (analysis.get("totals") or {}).get("loose_attribute_bytes", 0),
            "events": analysis.get("events") or [],
            "table_sizes": analysis.get("table_sizes") or {},
            "keep_days": self._c.standard_days(),
            "keep_longer": self._c.keep_longer.status(),
            "packages_available": self._c.packages.available,
            "yaml_filters": self._c.yaml_filters,
            "group_rules": self._c.group_rules.rules(),
            "size_source": source,
            "event_retention": self._c.event_retention.rules(),
            "total_bytes": total,
            "top_count": len(top),
            "rest_count": len(rest),
            "rest_bytes": sum(r["est_bytes"] for r in rest),
            "inbox": inbox,
            "inbox_saving": sum(a["saving"] for a in inbox),
            "kinds": self._c.advice.kinds,
            "event_types": self._c.events_overview(),
            "dismissed_count": len(data.dismissed),
            "size_history": data.db_samples,
            "changes": [h["time"] for h in data.history if changes_database(h)],
            "integration_names": _integration_names(
                hass, {r["integration"] or r["domain"] for r in rows}
            ),
        }

    def usage_unknown(self) -> bool:
        """The last read of the use could not tell everything (a dashboard unreadable, the lock)."""
        return any(u.unknown for u in self._usage.values())

    def usage_unseen(self) -> list[str]:
        """Apps that may use entities, but whose files or settings cannot be read.

        Those whose notice was hidden are left out; the detail sheet names them all.
        """
        hidden = self._c.store.data.hidden_unseen
        return sorted({n for u in self._usage.values() for n in u.unseen if n not in hidden})

    async def async_hide_unseen(self, names: list[str]) -> Hidden:
        """Hide the notice about these apps; another app shows it again."""
        data = self._c.store.data
        data.hidden_unseen = sorted({*data.hidden_unseen, *names})
        self._c.store.schedule_save()
        await self._c.async_refresh()
        return {"hidden": data.hidden_unseen}

    async def async_usage(self, entity_ids: set[str]) -> dict[str, usage_mod.EntityUsage]:
        """Usage of entities, cached for USAGE_MAX_AGE seconds."""
        missing = entity_ids - set(self._usage)
        if missing or time.time() - self._usage_at > USAGE_MAX_AGE:
            check = self._c.store.data.usage_check
            folders = self._c.store.data.outside_folders
            before = (dict(check), dict(folders))
            every = entity_ids | set(self._usage)
            grafana = await self._c.grafana.async_readers(every)
            self._usage = await usage_mod.async_collect(
                self._c.hass, every, check, dt_util.utcnow().timestamp(), folders, grafana
            )
            self._usage_at = time.time()
            if (check, folders) != before:
                self._c.store.schedule_save()
        return self._usage
