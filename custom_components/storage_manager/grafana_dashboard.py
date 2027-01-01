"""The dashboard Storage Manager creates in Grafana, and what other dashboards read.

Pure functions: a dashboard as Grafana's JSON, and the entities named in one.
InfluxQL only, which InfluxDB 1, 2 and 3 all answer.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field
import re
from typing import Any

from .influx_client import MEASUREMENT, TAG

UID = "storage_manager"
# what the panel shows on its own page: the long-term statistics
LONG_PANEL = 3
INFLUX = "influxdb"
# in the names of the kinds of data source that can read Home Assistant's database
DATABASES = ("sql", "postgres", "maria")

# the words in the dashboard, in the language of the panel that creates it
WORDS = (
    *("title", "entity", "last", "values", "long"),
    *("mean", "highest", "lowest", "used", "value", "states"),
)

ENTITY_RE = re.compile(r"(?<![\w.])([a-z_]+\.[a-z0-9_]+)(?!\w)")
# a name as a value of its own: 'power', "power", /^power$/ or the whole text
NAME_RE = re.compile(r"['\"/^]+([a-z0-9_]+)['\"/$]+")
WHOLE_RE = re.compile(r"[a-z0-9_]+")
# words of the query languages and of Home Assistant's own columns, never an entity here
COMMON = frozenset({"entity_id", "domain", "value", "time", "state", "mean", "name", "influxdb"})

# Grafana gives every text the same colour: the usual states of Home Assistant by
# their meaning, all others by their first letter, so that most differ
STATES = {
    "gray": ("off", "unavailable", "unknown", "idle", "standby", "not_home"),
    "orange": ("heat", "heating", "on", "open", "playing", "charging", "discharging"),
    "blue": ("cool", "cooling", "closed", "locked", "docked", "paused"),
    "green": ("auto", "home", "eco", "cleaning", "running"),
    "purple": ("heat_cool", "dry", "drying"),
    "yellow": ("fan_only", "fan", "sunny"),
}
LETTERS = {
    "green": "a-c",
    "orange": "d-f",
    "blue": "g-l",
    "purple": "m-p",
    "yellow": "q-s",
    "red": "t-z",
}


def _colors() -> list[dict[str, Any]]:
    """What a text looks like; the words themselves stay."""

    def look(color: str) -> dict[str, str]:
        return {"color": "#8e8e8e" if color == "gray" else color}

    known = {state: look(color) for color, states in STATES.items() for state in states}
    return [
        {"type": "value", "options": known},
        *(
            {"type": "regex", "options": {"pattern": f"/^[{letters}]/i", "result": look(color)}}
            for color, letters in LETTERS.items()
        ),
    ]


def dashboard(source: str, words: Mapping[str, str], entity: str, since: str) -> dict[str, Any]:
    """The dashboard: one entity to choose, its values and its long-term statistics.

    Every chart follows the time chosen at the top and sums up over long ones.
    ``entity``: the object id shown first. ``since``: the time shown first.
    """
    where = {"type": INFLUX, "uid": source}

    def ask(query: str, alias: str, ref: str = "A") -> dict[str, Any]:
        return {
            "refId": ref,
            "datasource": where,
            "rawQuery": True,
            "query": query,
            "alias": alias,
            "resultFormat": "time_series",
        }

    def line(name: str, **custom: Any) -> dict[str, Any]:
        return {
            "matcher": {"id": "byName", "options": name},
            "properties": [
                {"id": "color", "value": {"mode": "fixed", "fixedColor": custom.pop("color")}},
                *({"id": f"custom.{k}", "value": v} for k, v in custom.items()),
            ],
        }

    def chart(number: int, title: str, place: Mapping[str, int], asked: Any, looks: Any) -> Any:
        return {
            "id": number,
            "title": title,
            "type": "timeseries",
            "datasource": where,
            "gridPos": place,
            "targets": asked,
            "fieldConfig": {
                "defaults": {
                    "decimals": 1,
                    "custom": {"lineWidth": 2, "fillOpacity": 0, "spanNulls": True},
                },
                "overrides": looks,
            },
            "options": {
                "legend": {
                    "showLegend": True,
                    "displayMode": "list",
                    "placement": "bottom",
                },
                "tooltip": {"mode": "multi"},
            },
        }

    # by domain: sensor.plug and switch.plug share the name InfluxDB knows them by
    by, domain = 'GROUP BY "domain"', "$tag_domain"
    slices = 'GROUP BY time($__interval), "domain" fill(none)'
    # The entity comes from the address of the page, so from any link. As a regular
    # expression Grafana escapes all of it: it can neither end the text it stands in
    # nor begin another statement, where Grafana may write to InfluxDB
    chosen = "${entity:regex}"
    values = f'/.*/ WHERE "entity_id" =~ /^{chosen}$/ AND $timeFilter'
    # the id with its domain or source in front: sensor.power, energy:power
    hours = f'"{MEASUREMENT}" WHERE "{TAG}" =~ /[.:]{chosen}$/ AND $timeFilter'

    def of_hours(what: str) -> str:
        return f"SELECT {what} FROM {hours} GROUP BY time($__interval) fill(none)"

    mean, high, low, used = (words[k] for k in ("mean", "highest", "lowest", "used"))
    return {
        "uid": UID,
        "title": words["title"],
        "tags": ["storage-manager"],
        "timezone": "browser",
        "schemaVersion": 39,
        "time": {"from": since, "to": "now"},
        "templating": {
            "list": [
                {
                    "name": "entity",
                    "label": words["entity"],
                    "type": "query",
                    "datasource": where,
                    # live values and statistics: some have only one of the two
                    "query": f'SHOW TAG VALUES WITH KEY IN ("entity_id", "{TAG}")',
                    "regex": "/^(?:[^.:]+[.:])?(.+)$/",
                    "refresh": 1,
                    "sort": 1,
                    "multi": False,
                    "includeAll": False,
                    "current": {"text": entity, "value": entity},
                }
            ]
        },
        "panels": [
            {
                "id": 1,
                "title": words["last"],
                "type": "stat",
                "datasource": where,
                "gridPos": {"x": 0, "y": 0, "w": 6, "h": 6},
                "targets": [ask(f'SELECT last("value") FROM {values} {by}', domain)],
                "fieldConfig": {"defaults": {"decimals": 1}, "overrides": []},
                "options": {
                    "reduceOptions": {"calcs": ["lastNotNull"]},
                    "colorMode": "none",
                    "graphMode": "none",
                },
            },
            chart(
                2,
                words["values"],
                {"x": 6, "y": 0, "w": 18, "h": 6},
                [ask(f'SELECT mean("value") FROM {values} {slices}', domain)],
                [],
            ),
            chart(
                LONG_PANEL,
                words["long"],
                {"x": 0, "y": 6, "w": 24, "h": 7},
                [
                    ask(of_hours('mean("mean")'), mean),
                    ask(of_hours('max("max")'), high, "B"),
                    ask(of_hours('min("min")'), low, "C"),
                    # a meter has no mean: what it counted, as bars
                    ask(of_hours('difference(last("sum"))'), used, "D"),
                ],
                [
                    line(mean, color="blue"),
                    line(high, color="orange", lineWidth=1, fillBelowTo=low, fillOpacity=12),
                    line(low, color="purple", lineWidth=1),
                    line(used, color="green", drawStyle="bars", fillOpacity=70),
                ],
            ),
            {
                # "heating": Home Assistant sends a text as a state, without a value
                "id": 4,
                "title": words["states"],
                "type": "state-timeline",
                "datasource": where,
                "gridPos": {"x": 0, "y": 13, "w": 24, "h": 5},
                "targets": [ask(f'SELECT last("state"::string) FROM {values} {slices}', domain)],
                "fieldConfig": {
                    "defaults": {
                        "custom": {"fillOpacity": 60, "lineWidth": 0},
                        "color": {"mode": "fixed", "fixedColor": "#8e8e8e"},
                        "mappings": _colors(),
                    },
                    "overrides": [],
                },
                "options": {
                    "mergeValues": True,
                    "showValue": "auto",
                    "rowHeight": 0.8,
                    "legend": {
                        "showLegend": True,
                        "displayMode": "list",
                        "placement": "bottom",
                    },
                },
            },
        ],
    }


def _strings(value: Any) -> Iterable[str]:
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for item in value.values():
            yield from _strings(item)
    elif isinstance(value, list):
        for item in value:
            yield from _strings(item)


def _source_type(value: Any, types: Mapping[str, str], inherited: str) -> str:
    """The kind of database behind a panel's or a query's data source."""
    if isinstance(value, dict):
        named = types.get(str(value.get("uid")))
        return named or str(value.get("type") or "") or inherited
    if isinstance(value, str):  # old dashboards: by name
        return types.get(value, inherited)
    return inherited


def _named(part: Any, known: Mapping[str, set[str]]) -> set[str]:
    """The entities a query names: whole ids, and object ids where it asks for ``entity_id``."""
    texts = list(_strings(part))
    found = {token for text in texts for token in ENTITY_RE.findall(text)}
    if any("entity_id" in text for text in texts):
        names = {name for text in texts for name in NAME_RE.findall(text)}
        names |= {text for text in texts if WHOLE_RE.fullmatch(text)}
        for name in names - COMMON:
            found |= known.get(name, set())
    return found


# not read yet, but it can be; and: it cannot be told at all
UNREAD, CLOSED = "unread", "closed"


@dataclass(frozen=True)
class Reads:
    """Entity -> the dashboards that read it: from InfluxDB, and from Home Assistant's database."""

    influx: dict[str, list[str]] = field(default_factory=dict)
    database: dict[str, list[str]] = field(default_factory=dict)
    # None: these are all. Else others may read them too: UNREAD or CLOSED
    unknown: str | None = None


def by_name(wanted: Iterable[str]) -> dict[str, set[str]]:
    """Object id -> the entities that have it."""
    found: dict[str, set[str]] = {}
    for entity_id in wanted:
        found.setdefault(entity_id.partition(".")[2], set()).add(entity_id)
    return found


def read_by(
    board: Mapping[str, Any],
    known: set[str],
    types: Mapping[str, str],
    names: Mapping[str, set[str]],
) -> tuple[set[str], set[str]]:
    """The known entities a dashboard names: in queries of InfluxDB, and of a database.

    A database can be Home Assistant's own; Prometheus and others never are.

    ``types``: data source, by uid and by name -> its kind; "" for the default one.
    ``names``: ``by_name`` of the known ones.
    """
    influx: set[str] = set()
    other: set[str] = set()

    def note(part: Any, kind: str) -> None:
        if kind == INFLUX:
            influx.update(_named(part, names) & known)
        elif not kind or any(word in kind for word in DATABASES):
            other.update(_named(part, names) & known)

    def walk(panels: Any) -> None:
        for panel in panels if isinstance(panels, list) else []:
            if not isinstance(panel, dict):
                continue
            kind = _source_type(panel.get("datasource"), types, types.get("", ""))
            for target in panel.get("targets") or []:
                if isinstance(target, dict):
                    note(
                        {k: v for k, v in target.items() if k != "datasource"},
                        _source_type(target.get("datasource"), types, kind),
                    )
            walk(panel.get("panels"))

    walk(board.get("panels"))
    for row in board.get("rows") or []:  # dashboards from before Grafana 5
        if isinstance(row, dict):
            walk(row.get("panels"))
    templating = board.get("templating")
    for variable in (templating.get("list") if isinstance(templating, dict) else None) or []:
        if isinstance(variable, dict):
            kind = _source_type(variable.get("datasource"), types, types.get("", ""))
            # the value chosen last counts too: the panels ask for it
            note({"q": "entity_id", "v": variable.get("current"), "o": variable.get("query")}, kind)
    return influx, other
