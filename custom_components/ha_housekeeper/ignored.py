"""Decisions about findings: hidden, meant to be so ("keep"), or put off until later ("snooze").

Stored by Housekeeper only; Home Assistant objects stay untouched. Each entry says what was decided
(``kind``), why (``reason``), until when (``until``, optional) and by whom. An entry whose time has
passed no longer hides the finding; it stays so the finding can be shown as due again.
A decision outlives its finding: when the object works again, the entry rests and holds again the
next time, unless its time runs out meanwhile: then it is forgotten, so the finding comes back new
and not as due. ``seen`` is when a full scan last found the finding, so a resting entry can say how long
its finding has been away.
A "later" remembers how bad its finding was (``impact_at``, ``followers_at``); when the scan finds it
worse, the decision is lifted (``worse``) and the finding comes back as due.
"""

from __future__ import annotations

from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers.storage import Store

from .const import IGNORED_STORAGE_KEY, STORAGE_VERSION
from .impact import RANK

SAVE_DELAY = 10
# How findings are rated. A "later" stored under another rating has nothing to compare with.
BASIS = "urgency"
KEEP_REVIEW_DAYS = 90  # "meant to be so" without a time is looked at again after this long
KINDS = ("ignore", "keep", "snooze")
REASON_LIMIT = 200  # characters
SEEN_STEP = timedelta(hours=1)  # "last seen" moves on at most once an hour, so a scan rarely writes
VIAS = ("mcp",)  # how a decision was made when it was not the panel
ITEM_LIMIT = 5000
GONE_DAYS = 30  # an exemption from a rule goes this long after its object was last there
# One entity reads as one or the other, often just across a restart: a decision holds for both.
SAME_DECISION = {
    "entity.state_unavailable": "entity.not_provided",
    "entity.not_provided": "entity.state_unavailable",
}


def _clean(value: Any) -> dict[str, Any] | None:
    """One stored entry in its known shape; an older entry was just the time it was hidden."""
    if isinstance(value, str):
        return {"kind": "ignore", "at": value, "reason": "", "until": None, "by": None}
    if not isinstance(value, dict) or value.get("kind") not in KINDS:
        return None
    until = value.get("until")
    by = value.get("by")
    seen = value.get("seen")
    impact = value.get("impact_at")
    followers = value.get("followers_at")
    worse = value.get("worse")
    return {
        "kind": value["kind"],
        "at": value["at"] if isinstance(value.get("at"), str) else "",
        "reason": str(value.get("reason") or "")[:REASON_LIMIT],
        "until": until if isinstance(until, str) else None,
        "by": by if isinstance(by, str) else None,
        "via": value["via"] if value.get("via") in VIAS else None,
        "seen": seen if isinstance(seen, str) else None,
        "impact_at": impact if impact in RANK else None,
        "followers_at": followers if isinstance(followers, int) and followers >= 0 else None,
        "worse": worse if isinstance(worse, str) else None,
        # The object was critical when this was decided: a finding that is away right now cannot say so again.
        "critical": value.get("critical") is True,
        # The key of the outage whose decision this follow-up was given; it ends with that one.
        "along": along if isinstance(along := value.get("along"), str) else None,
    }


def due(entry: dict[str, Any], now: datetime) -> bool:
    """Whether the time of an entry has passed."""
    if not entry["until"]:
        return False
    try:
        return datetime.fromisoformat(entry["until"]) <= now
    except ValueError:
        return True


class IgnoreStore:
    """Remember which findings are hidden, kept or put off, and why."""

    def __init__(self, hass: HomeAssistant) -> None:
        self._store: Store[dict[str, Any]] = Store(hass, STORAGE_VERSION, IGNORED_STORAGE_KEY)
        self._items: dict[str, dict[str, Any]] = {}
        self._migrated = False
        self._notice: dict[str, Any] | None = None

    async def async_load(self) -> None:
        """Load the decisions; anything of an unknown shape is dropped."""
        data = await self._store.async_load()
        if isinstance(data, dict) and isinstance(data.get("items"), dict):
            cleaned = ((key, _clean(value)) for key, value in data["items"].items())
            self._items = {
                key: entry for key, entry in cleaned if isinstance(key, str) and entry is not None
            }
        if isinstance(data, dict):
            self._migrated = bool(data.get("migrated"))
            notice = data.get("notice")
            if isinstance(notice, dict) and isinstance(notice.get("count"), int):
                self._notice = {"count": notice["count"], "days": KEEP_REVIEW_DAYS}
        if isinstance(data, dict) and data.get("basis") != BASIS:
            # Taken from the next scan on, so that an update alone brings nothing back as "worse".
            for entry in self._items.values():
                entry["impact_at"] = entry["followers_at"] = None
            self._save()
        if not self._migrated:
            self._migrate(datetime.now(UTC))

    def _migrate(self, now: datetime) -> None:
        """Once: remember that the file was looked at.

        An older version let "meant to be so" go without a time, and so does this one: such an entry is
        left as it is (a first 2.0 beta added a review date to each; those dates stay, and so does the note
        about them until it is read).
        """
        self._migrated = True

    @property
    def notice(self) -> dict[str, Any] | None:
        """The one-time note about the review dates just added, until the user has seen it."""
        return self._notice

    def dismiss_notice(self) -> None:
        """The user has read the note."""
        if self._notice is not None:
            self._notice = None
            self._save()

    def is_ignored(self, key: str, now: datetime | None = None) -> bool:
        """Whether a decision hides this finding right now."""
        entry = self._items.get(key)
        return entry is not None and not due(entry, now or datetime.now(UTC))

    def info(self, key: str, now: datetime | None = None) -> dict[str, Any] | None:
        """The decision for a finding that it is hidden by, or None."""
        return self._items[key] if self.is_ignored(key, now) else None

    def is_due(self, key: str, now: datetime | None = None) -> bool:
        """Whether a decision ran out, so the finding is back and wants a new look."""
        entry = self._items.get(key)
        return entry is not None and due(entry, now or datetime.now(UTC))

    def decide(
        self,
        key: str,
        kind: str,
        now: datetime,
        *,
        reason: str = "",
        until: datetime | None = None,
        by: str | None = None,
        via: str | None = None,
        impact: str | None = None,
        followers: int | None = None,
        critical: bool = False,
        along: str | None = None,
    ) -> bool:
        """Record a decision; False when the store is full.

        ``impact`` and ``followers`` say how bad the finding is right now, so a "later" can tell when it gets worse.
        """
        if kind not in KINDS or (key not in self._items and len(self._items) >= ITEM_LIMIT):
            return False
        self._items[key] = {
            "kind": kind,
            "at": now.isoformat(),
            "reason": reason.strip()[:REASON_LIMIT],
            "until": until.isoformat() if until else None,
            "by": by,
            "via": via,
            "seen": now.isoformat(),
            "impact_at": impact if kind == "snooze" and impact in RANK else None,
            "followers_at": followers if kind == "snooze" else None,
            "worse": None,
            "critical": critical,
            "along": along,
        }
        self._save()
        return True

    def carry_over(self, key: str) -> None:
        """Move the decision of the sibling rule to a finding that is there now and has none."""
        rule, _, rest = key.partition("|")
        if rule not in SAME_DECISION or key in self._items:
            return
        other = f"{SAME_DECISION[rule]}|{rest}"
        if other not in self._items:
            return
        self._items[key] = self._items.pop(other)
        for entry in self._items.values():
            if entry.get("along") == other:
                entry["along"] = key
        self._save()

    def take_over(self, key: str, older: str) -> None:
        """Give a finding the decision that was made while it was still a violation of a rule.

        The older one stays until ``forget``, as it may stand for several findings.
        """
        if key not in self._items and older in self._items:
            self._items[key] = dict(self._items[older])
            self._save()

    def forget(self, prefixes: tuple[str, ...]) -> None:
        """Drop the decisions whose key starts with one of these."""
        gone = [key for key in self._items if key.startswith(prefixes)]
        for key in gone:
            del self._items[key]
        if gone:
            self._save()

    def keys(self, prefix: str) -> list[str]:
        """The stored keys that start with this."""
        return [key for key in self._items if key.startswith(prefix)]

    def renamed(self, old: str, new: str) -> None:
        """An entity got another id: what was decided about its violations of rules goes along."""
        moved = False
        for key in self.keys("policy."):
            rule, object_id, *rest = key.split("|")
            if object_id == old:
                self._items["|".join((rule, new, *rest))] = self._items.pop(key)
                moved = True
        if moved:
            self._save()

    def tidy_policies(self, known: Callable[[str, str], bool | None], now: datetime) -> None:
        """Drop the exemptions from rules whose object has been gone for a month.

        ``known`` says of a rule and an object id whether the object is there, or ``None`` when a
        scan cannot tell.
        """
        there, changed = set(), False
        for key in self.keys("policy."):
            rule, object_id, *_ = key.split("|")
            state = known(rule.removeprefix("policy."), object_id)
            if state:
                there.add(key)
            elif state is False:
                entry = self._items[key]
                try:
                    last = datetime.fromisoformat(entry["seen"] or entry["at"])
                except (TypeError, ValueError):
                    last = now
                    entry["seen"], changed = now.isoformat(), True
                if now - last > timedelta(days=GONE_DAYS):
                    del self._items[key]
                    changed = True
        if changed:
            self._save()
        self.note_seen(there, now)

    def linked(self, key: str) -> list[str]:
        """The follow-ups that were given the decision of this finding."""
        return [k for k, entry in self._items.items() if entry.get("along") == key]

    def entries(self) -> dict[str, dict[str, Any]]:
        """Copies of all stored decisions, for the activity record."""
        return {key: dict(entry) for key, entry in self._items.items()}

    def entry(self, key: str) -> dict[str, Any] | None:
        """A copy of the stored decision, whether it holds or has run out; None if there is none."""
        return dict(self._items[key]) if key in self._items else None

    def restore(self, key: str, entry: dict[str, Any] | None) -> None:
        """Put a decision back exactly as it was, or take it away when there was none."""
        if entry is None:
            self._items.pop(key, None)
        elif (cleaned := _clean(entry)) is not None:
            self._items[key] = cleaned
        self._save()

    def set_ignored(self, key: str, ignored: bool, now: datetime) -> None:
        """Hide a finding for good or show it again."""
        if ignored:
            self.decide(key, "ignore", now)
        elif self._items.pop(key, None) is not None:
            self._save()

    def note_seen(self, keys: set[str], now: datetime) -> None:
        """Note that a full scan found these findings: their decisions hold for something that is there."""
        changed = False
        for key in keys & self._items.keys():
            entry = self._items[key]
            try:
                fresh = entry["seen"] and now - datetime.fromisoformat(entry["seen"]) < SEEN_STEP
            except ValueError:
                fresh = False
            if not fresh:
                entry["seen"] = now.isoformat()
                changed = True
        if changed:
            self._save()

    def drop_spent(
        self,
        present: set[str],
        now: datetime,
        unseen: Callable[[str], bool] = lambda key: False,
    ) -> None:
        """Forget the decisions that ran out while their finding is away: a new outage starts fresh, not as due.

        A "later" that still holds forgets how bad its finding was: when it comes back, that is a new outage,
        and ``review`` takes its state as the new start instead of calling it worse than the old one.
        Policy violations and conflicts are not scanned with the findings, so their decisions stay.
        ``unseen`` says of a key that this scan could not judge it: that is no sign that it is away.
        """
        away = [
            key
            for key in self._items
            if key not in present
            and not key.startswith(("policy.", "conflict."))
            and not unseen(key)
        ]
        changed = False
        for key in away:
            entry = self._items[key]
            if due(entry, now):
                del self._items[key]
                changed = True
            elif entry["kind"] == "snooze" and (
                entry["impact_at"] is not None or entry["followers_at"] is not None
            ):
                entry["impact_at"] = entry["followers_at"] = None
                changed = True
        if changed:
            self._save()

    def review(self, current: dict[str, tuple[str, int]], now: datetime) -> list[str]:
        """Lift every "later" whose finding got worse; the keys lifted.

        ``current`` is the impact and the number of follow-ups now. A "later" from before this was kept
        has no earlier value: it takes the present one and is judged from the next scan on.
        """
        lifted: list[str] = []
        changed = False
        for key, (impact, followers) in current.items():
            entry = self._items.get(key)
            if entry is None or entry["kind"] != "snooze" or due(entry, now):
                continue
            if entry["impact_at"] is None or entry["followers_at"] is None:
                entry["impact_at"], entry["followers_at"] = impact, followers
                changed = True
            elif RANK[impact] > RANK[entry["impact_at"]] or followers > entry["followers_at"]:
                entry["until"] = entry["worse"] = now.isoformat()
                lifted.append(key)
                # Its follow-ups were put off because of it, so they come back with it.
                for other in self.linked(key):
                    follow = self._items[other]
                    if follow["kind"] != "snooze" or due(follow, now):
                        continue
                    follow["until"] = follow["worse"] = now.isoformat()
                    lifted.append(other)
                changed = True
        if changed:
            self._save()
        return lifted

    def resting(self, present: set[str]) -> list[dict[str, Any]]:
        """The decisions whose finding is not there right now, with their key; policy violations stay out."""
        return [
            {"key": key, **entry}
            for key, entry in self._items.items()
            if key not in present and not key.startswith(("policy.", "conflict."))
        ]

    def _save(self) -> None:
        self._store.async_delay_save(self._data, SAVE_DELAY)

    def _data(self) -> dict[str, Any]:
        return {
            "items": self._items,
            "migrated": self._migrated,
            "notice": self._notice,
            "basis": BASIS,
        }
