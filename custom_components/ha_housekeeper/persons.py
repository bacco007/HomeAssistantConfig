"""Who belongs to which account, phone and device tracker; the accounts and their tokens.

The chain is proven, not guessed: a person names its account and its trackers, an entry of the
companion app names the account it was signed in with, and the registry says which phone a tracker
belongs to. Only IDs, names and whether a phone still reports are read. Never where somebody is:
no state, no zone, no coordinates, no address.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Iterable, Mapping
from datetime import datetime
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.util import dt as dt_util
from homeassistant.util import slugify

from .cleanup import USAGE_RELATIONS
from .entry_name import entry_name
from .policy_rules import ACCOUNT_DAYS, COMPANION_DAYS, companion_idle
from .sensitive_fields import account_facts, accounts, long_lived_tokens

PHONE_DOMAIN = "mobile_app"
VIEW_DEPTH = 60


def viewer_groups(config: Any) -> list[tuple[str, set[str]]]:
    """Which parts of a dashboard only some accounts see: (title of the view, the account IDs).

    Read are ``visible`` of a view and the condition ``user`` of views, sections and cards.
    """
    found: list[tuple[str, set[str]]] = []

    def ids(values: Any) -> set[str]:
        rows = values if isinstance(values, list) else [values]
        return {v for v in rows if isinstance(v, str)}

    def limits(condition: Any, depth: int = 0) -> list[set[str]]:
        """The accounts a condition lets through, one set for each limit; empty when it limits none."""
        if not isinstance(condition, Mapping) or depth > VIEW_DEPTH:
            return []
        kind, parts = condition.get("condition"), condition.get("conditions")
        if kind == "user":
            return [users] if (users := ids(condition.get("users"))) else []
        parts = [limits(part, depth + 1) for part in parts] if isinstance(parts, list) else []
        if kind == "and":
            return [users for part in parts for users in part]
        if kind == "or" and parts and all(parts):  # one way in without an account is open to all
            return [set[str]().union(*(set.intersection(*part) for part in parts))]
        return []  # "not" keeps accounts out and lets every other one in

    def walk(node: Any, view: str, depth: int) -> None:
        if depth > VIEW_DEPTH:
            return
        if isinstance(node, Mapping):
            if isinstance(node.get("condition"), str):
                found.extend((view, users) for users in limits(node))
                return
            for child in node.values():
                walk(child, view, depth + 1)
        elif isinstance(node, list):
            for child in node:
                walk(child, view, depth + 1)

    views = config.get("views") if isinstance(config, Mapping) else None
    for index, view in enumerate(views if isinstance(views, list) else []):
        if not isinstance(view, Mapping):
            continue
        title = str(view.get("title") or view.get("path") or index + 1)
        visible = view.get("visible")
        if isinstance(visible, list):
            users = {v["user"] for v in visible if isinstance(v, Mapping) and _text(v.get("user"))}
            if users:
                found.append((title, users))
        walk(view, title, 0)
    return found


def _text(value: Any) -> bool:
    return isinstance(value, str) and bool(value)


def _used_by(edges: Iterable[dict[str, Any]], entity_ids: set[str]) -> dict[str, dict[str, int]]:
    """How many automations, scripts, dashboards and so on use each entity, by their type."""
    users: dict[str, set[str]] = {}
    for edge in edges:
        kind, _, entity_id = edge["target"].partition(":")
        if kind == "entity" and entity_id in entity_ids and edge["relation"] in USAGE_RELATIONS:
            users.setdefault(entity_id, set()).add(edge["source"])
    return {
        entity_id: dict(Counter(source.partition(":")[0] for source in sources))
        for entity_id, sources in users.items()
    }


def phones(
    hass: HomeAssistant, snapshot: dict[str, Any], now: datetime, limit: int
) -> dict[str, dict[str, Any]]:
    """Every entry of the companion app with its account, whether it reports and who notifies it.

    ``state``: ``off`` (switched off), ``quiet`` (nothing for at least ``days``), ``ok`` or
    ``unknown`` (Housekeeper watches none of its sensors, so it cannot say). The days are whole
    ones and only given from the limit on.
    """
    objects = snapshot.get("objects", [])
    idle = companion_idle(
        {o["object_id"]: o for o in objects if o["object_type"] == "device"},
        {o["object_id"]: o for o in objects if o["object_type"] == "entity"},
        now,
    )
    callers = snapshot.get("action_calls") or {}
    direct: dict[str, set[str]] = {}
    for edge in snapshot.get("edges", []):
        if edge["target"].startswith("device:") and edge["relation"] in USAGE_RELATIONS:
            direct.setdefault(edge["target"][7:], set()).add(edge["source"])
    devices = dr.async_get(hass)
    result = {}
    for entry in hass.config_entries.async_entries(PHONE_DOMAIN):
        device = next(iter(dr.async_entries_for_config_entry(devices, entry.entry_id)), None)
        days = idle.get(device.id) if device else None
        off = bool(entry.disabled_by or (device and device.disabled_by))
        state = "off" if off else "unknown" if days is None else "quiet" if days >= limit else "ok"
        name = slugify(f"{PHONE_DOMAIN}_{entry.data.get('device_name') or entry.title}")
        action = f"notify.{name}"
        sources = callers.get(action, [])
        result[entry.entry_id] = {
            "entry_id": entry.entry_id,
            "device_id": device.id if device else None,
            "name": (device and (device.name_by_user or device.name)) or entry_name(hass, entry),
            "account_id": entry.data.get("user_id"),
            "state": state,
            "days": days if state == "quiet" else None,
            "notify": action if sources or hass.services.has_service("notify", name) else None,
            "notify_used": len(sources),
            # Who names the phone as a device: Housekeeper cannot rewrite that, only point to it.
            "device_users": sorted(direct.get(device.id, ())) if device else [],
        }
    return result


def _phone_keys(hass: HomeAssistant, device_id: str) -> dict[tuple[str, str], str]:
    """The entities of a phone by what they measure: (domain, the app's own name) -> entity ID."""
    device = dr.async_get(hass).async_get(device_id)
    entries = (
        hass.config_entries.async_get_entry(entry_id)
        for entry_id in (device.config_entries if device else ())
    )
    entry = next((e for e in entries if e is not None and e.domain == PHONE_DOMAIN), None)
    if entry is None:
        return {}
    prefix, own = f"{entry.data.get('webhook_id')}_", entry.data.get("device_id")
    keys = {}
    for entity in er.async_entries_for_config_entry(er.async_get(hass), entry.entry_id):
        if entity.unique_id == own:  # the tracker and the notification of the phone itself
            keys[(entity.domain, "")] = entity.entity_id
        elif entity.unique_id.startswith(prefix):
            keys[(entity.domain, entity.unique_id[len(prefix) :])] = entity.entity_id
    return keys


def phone_matches(hass: HomeAssistant, old_id: str, new_id: str) -> dict[str, str]:
    """Which entity of the new phone is the same as one of the old phone; empty for other devices.

    The companion app names its sensors the same on every phone, so this is proven, not guessed.
    """
    new = _phone_keys(hass, new_id)
    old = _phone_keys(hass, old_id) if new else {}
    return {entity_id: new[key] for key, entity_id in old.items() if key in new}


def _flags(
    row: dict[str, Any], mine: list[dict[str, Any]], account: dict[str, Any] | None, gone: bool
) -> list[str]:
    """What stands out about a person, the most important first."""
    flags = []
    if any(tracker["finding"] for tracker in row["trackers"]):
        flags.append("tracker")
    if gone:
        flags.append("account_gone")
    if account is not None and not account["active"] and row["used"]:
        flags.append("account_off")
    quiet = {phone["entry_id"] for phone in mine if phone["state"] == "quiet"}
    if quiet and any(phone["state"] == "ok" for phone in mine):
        flags.append("old_phone")
    elif row["trackers"] and all(tracker["phone"] in quiet for tracker in row["trackers"]):
        flags.append("silent")
    return flags


async def persons_report(
    hass: HomeAssistant,
    snapshot: dict[str, Any] | None,
    viewers: Iterable[tuple[str, str, set[str]]] = (),
    limit: int = COMPANION_DAYS,
    login_days: int = ACCOUNT_DAYS,
    token_days: int = ACCOUNT_DAYS,
) -> dict[str, Any]:
    """Persons with account, phones and trackers, the accounts, the tokens, and the dashboard views
    that are only shown to accounts which no longer exist. Read-only."""
    snapshot = snapshot or {}
    try:
        facts = await account_facts(hass)
        known = {user.id for user in await hass.auth.async_get_users()}
    except Exception:  # noqa: BLE001 - no readable accounts, the persons still show
        facts, known = None, set()
    people = None if facts is None else {user["id"]: user for user in accounts(facts, login_days)}
    by_entry = phones(hass, snapshot, dt_util.utcnow(), limit)
    states = hass.states.async_all("person")
    used = _used_by(snapshot.get("edges", []), {state.entity_id for state in states})
    findings = {
        (f["object_id"], f.get("affected_object")): f["key"]
        for f in snapshot.get("findings", [])
        if f["rule_id"] == "entity.missing_tracker" and not f.get("ignored") and f.get("key")
    }
    registry = er.async_get(hass)
    rows = []
    for state in states:
        account_id = state.attributes.get("user_id")
        trackers = []
        for tracker in dict.fromkeys(state.attributes.get("device_trackers") or []):
            entity = registry.async_get(tracker)
            entry_id = entity.config_entry_id if entity else None
            trackers.append(
                {
                    "entity_id": tracker,
                    "present": entity is not None or hass.states.get(tracker) is not None,
                    "phone": entry_id if entry_id in by_entry else None,
                    "finding": findings.get((state.entity_id, tracker)),
                }
            )
        linked = {tracker["phone"] for tracker in trackers}
        mine = [
            phone
            for entry_id, phone in by_entry.items()
            if entry_id in linked or (account_id and phone["account_id"] == account_id)
        ]
        row: dict[str, Any] = {
            "entity_id": state.entity_id,
            "name": state.name,
            "yaml": state.attributes.get("editable") is False,
            "account_id": account_id,
            "trackers": trackers,
            "phones": [phone["entry_id"] for phone in mine],
            "used": used.get(state.entity_id, {}),
        }
        gone = people is not None and bool(account_id) and account_id not in known
        row["flags"] = _flags(row, mine, (people or {}).get(account_id), gone)
        rows.append(row)
    rows.sort(key=lambda row: str(row["name"]).lower())
    return {
        "persons": rows,
        "phones": list(by_entry.values()),
        "quiet_days": limit,
        "token_days": token_days,
        "accounts": None if people is None else list(people.values()),
        "tokens": None if facts is None else long_lived_tokens(facts, token_days),
        "hidden_views": []
        if people is None
        else [
            {"dashboard": dashboard, "view": view}
            for dashboard, view in dict.fromkeys(
                (dashboard, view) for dashboard, view, users in viewers if not users & known
            )
        ],
    }
