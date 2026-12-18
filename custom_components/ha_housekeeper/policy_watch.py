"""The rules over time: since when an object breaks a rule, how many do per day, and what is new.

After every full scan the rules that are on are evaluated once and compared with the last time.
What was there when a rule was first looked at is never new; the same goes after its limit changed,
after it was off, and after an update of Housekeeper, which may have changed the rule itself.
Only reads; the one thing it can do is a message in Home Assistant, off until it is switched on.
"""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import Any

from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from .const import DOMAIN, PANEL_URL, POLICY_WATCH_STORAGE_KEY, STORAGE_VERSION
from .policies import ESTIMATES, ITEM_LIMIT, RULES, PolicyStore
from .texts import localize, pick

SAVE_DELAY = 30
NEW_DAYS = 7  # how long a violation counts as new, and how long one that went is remembered
KEEP_DAYS = 120  # daily counts kept
SERIES_DAYS = 14  # of them shown as a line
OBJECT_LIMIT = 5000  # a rule with more violations is only counted
LISTED = 5
# Rules that find what nothing uses: they are wrong as soon as a place of use could not be read.
NEEDS_EVERYTHING = frozenset(
    {
        "template_unused",
        "helper_write_only",
        "turn_on_only",
        "battery_no_automation",
        "recorder_unused",
    }
)
NOTIFICATION_ID = f"{DOMAIN}_violations"
TEXTS = {
    "de": (
        "HA Housekeeper: neue Verstöße gegen Regeln",
        "Neue Verstöße: {count}. Betroffen: {names}. [Neue Verstöße öffnen](/{url}?view=policies&tab=violations&filter=new)",
    ),
    "en": (
        "HA Housekeeper: new violations of rules",
        "New violations: {count}. Affected: {names}. [Open the new violations](/{url}?view=policies&tab=violations&filter=new)",
    ),
}
localize("policy_watch.TEXTS", TEXTS)


def signature(rule: str, store: PolicyStore, battery_percent: int) -> str:
    """The settings a rule depends on; when they change, what it finds is no news."""
    parts = [f"{key}={value}" for key, value in store.limits.items() if key.startswith(rule)]
    if rule == "naming_scheme":
        parts += [f"{domain}={prefix}" for domain, prefix in sorted(store.prefixes.items())]
    if rule == "battery_no_automation":
        parts.append(str(battery_percent))
    if rule == "entity_area":  # it leaves the devices to the other rule while that one is on
        parts.append(str("device_area" in store.enabled))
    return "|".join(parts)


def _stamps(value: Any) -> dict[str, str]:
    """Object id -> time; an empty time is "was there before"."""
    if not isinstance(value, dict):
        return {}
    return {
        key: at
        for key, at in value.items()
        if isinstance(at, str) and (not at or dt_util.parse_datetime(at) is not None)
    }


def _clean(value: Any) -> dict[str, Any] | None:
    if not isinstance(value, dict) or not isinstance(value.get("mark"), str):
        return None
    since = value.get("since")
    if not isinstance(since, str) or dt_util.parse_datetime(since) is None:
        return None
    days = value.get("days")
    gone = value.get("gone")
    return {
        "mark": value["mark"],
        "since": since,
        "off": value.get("off") is True,
        "counted": value.get("counted") is True,
        "part": value.get("part") is True,
        "seen": _stamps(value.get("seen")),
        "gone": {
            key: pair
            for key, pair in (gone.items() if isinstance(gone, dict) else ())
            if isinstance(pair, list) and len(pair) == 2 and len(_stamps({"a": pair[0], "b": pair[1]})) == 2 and pair[1]
        },
        "days": {
            day: count
            for day, count in (days.items() if isinstance(days, dict) else ())
            if isinstance(count, int) and not isinstance(count, bool) and dt_util.parse_date(day)
        },
    }  # fmt: skip


class PolicyWatch:
    """What each rule found the last time, and the switch of the message."""

    def __init__(self, hass: HomeAssistant) -> None:
        self._store: Store[dict[str, Any]] = Store(hass, STORAGE_VERSION, POLICY_WATCH_STORAGE_KEY)
        self.rules: dict[str, dict[str, Any]] = {}
        self.notify = False
        self.version: str | None = None

    async def async_load(self) -> None:
        data = await self._store.async_load()
        if not isinstance(data, dict):
            return
        self.notify = data.get("notify") is True
        self.version = data["version"] if isinstance(data.get("version"), str) else None
        rules = data.get("rules")
        for rule, value in rules.items() if isinstance(rules, dict) else ():
            if rule in RULES and (entry := _clean(value)) is not None:
                self.rules[rule] = entry

    def set_notify(self, on: bool) -> None:
        """Switch the message. What is there already was seen by a scan, so it is never announced."""
        if on != self.notify:
            self.notify = on
            self._save()

    def observe(
        self,
        rules: list[Any],
        store: PolicyStore,
        battery_percent: int,
        version: str | None,
        now: datetime,
        complete: bool = True,
    ) -> list[dict[str, Any]]:
        """Take in the uncut result of a full scan; returns the violations that are new with it.

        Violations that are left out are kept in mind, so one that counts again is not new. A scan
        that is not ``complete`` could not read every source: nothing is gone with it.
        """
        stamp, today = now.isoformat(), dt_util.as_local(now).date()
        horizon = (now - timedelta(days=NEW_DAYS)).isoformat()
        oldest = (today - timedelta(days=KEEP_DAYS)).isoformat()
        updated = version != self.version
        fresh: list[dict[str, Any]] = []
        for rule in rules:
            entry = self.rules.get(rule["id"])
            if not rule["enabled"]:
                if entry:
                    entry["off"] = True
                continue
            if rule.get("pending") or rule.get("unread"):
                continue  # not known is not zero
            if not complete and rule["id"] in NEEDS_EVERYTHING:
                continue
            mark = signature(rule["id"], store, battery_percent)
            if entry is None or entry["mark"] != mark:
                entry = self.rules[rule["id"]] = {
                    "mark": mark, "since": stamp, "off": False, "counted": False, "part": not complete,
                    "seen": {}, "gone": {}, "days": {},
                }  # fmt: skip
                silent = True
            else:
                # What a first look missed because a source was out is no news once it is back.
                silent = entry["off"] or entry["counted"] or updated or (entry["part"] and complete)
            entry["off"] = False
            entry["part"] = entry["part"] and not complete
            current = {item["object_id"]: item for item in rule["items"]}
            entry["counted"] = len(current) > OBJECT_LIMIT
            missing = [key for key in entry["seen"] if key not in current]
            if complete or not missing:
                entry["days"][today.isoformat()] = rule["count"]
            entry["days"] = {day: n for day, n in entry["days"].items() if day > oldest}
            if entry["counted"]:
                entry["seen"], entry["gone"] = {}, {}
                continue
            seen, gone = entry["seen"], entry["gone"]
            for object_id, item in current.items():
                if object_id in seen:
                    continue
                back = gone.pop(object_id, None)
                seen[object_id] = back[0] if back else "" if silent else stamp
                if not back and not silent and not item["ignored"]:
                    fresh.append({**item, "rule": rule["id"]})
            for object_id in missing if complete else ():
                first = seen.pop(object_id)
                if not silent:
                    gone[object_id] = [first, stamp]
            entry["gone"] = {key: pair for key, pair in gone.items() if pair[1] >= horizon}
        self.version = version
        self._save()
        return fresh

    @callback
    def renamed(self, old: str, new: str) -> None:
        """An entity got another id: it breaks the rule as long as before."""
        moved = False
        for entry in self.rules.values():
            for part in (entry["seen"], entry["gone"]):
                if old in part:
                    part[new] = part.pop(old)
                    moved = True
        if moved:
            self._save()

    def annotate(self, rules: list[Any], now: datetime) -> None:
        """Add to an uncut result since when each violation is known, and cut it for the panel."""
        horizon = (now - timedelta(days=NEW_DAYS)).isoformat()
        first_day = (dt_util.as_local(now).date() - timedelta(days=SERIES_DAYS)).isoformat()
        for rule in rules:
            entry = self.rules.get(rule["id"])
            if entry and rule["enabled"]:
                days = sorted(entry["days"].items())
                rule["since"] = entry["since"]
                rule["days"] = [[day, count] for day, count in days if day >= first_day]
                rule["fixed"] = sum(pair[1] >= horizon for pair in entry["gone"].values())
                if days:
                    rule["last"] = days[-1][1]
                for item in rule["items"]:
                    if (at := entry["seen"].get(item["object_id"])) is not None:
                        item["since"] = at  # empty: it was there when the rule was first looked at
                        item["new"] = at >= horizon and not item["ignored"]
            rule["new"] = sum(bool(item.get("new")) for item in rule["items"])
            if len(rule["items"]) > ITEM_LIMIT:
                rule["items"].sort(key=lambda item: not item.get("new"))  # the new ones stay in
                del rule["items"][ITEM_LIMIT:]

    def _save(self) -> None:
        self._store.async_delay_save(
            lambda: {"version": self.version, "notify": self.notify, "rules": self.rules},
            SAVE_DELAY,
        )


def async_announce(hass: HomeAssistant, fresh: list[dict[str, Any]]) -> None:
    """One message for the new violations of a scan; rules that only estimate stay quiet."""
    fresh = [item for item in fresh if item["rule"] not in ESTIMATES]
    if not fresh:
        return
    from homeassistant.components import persistent_notification

    title, template = pick(hass, TEXTS)
    names = sorted({str(item["name"]) for item in fresh}, key=str.casefold)
    text = ", ".join(names[:LISTED]) + (", …" if len(names) > LISTED else "")
    persistent_notification.async_create(
        hass,
        template.format(count=len(fresh), names=text, url=PANEL_URL),
        title=title,
        notification_id=NOTIFICATION_ID,
    )
