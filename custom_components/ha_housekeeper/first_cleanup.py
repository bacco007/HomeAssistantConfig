"""The cleanup ("Aufräumen"): five stages through the open findings, and where the house stands.

The stages are cut from the urgency (see ``urgency.py``), with no outline of their own: (1) "look
now", (2) "is this normal for you?": the suggestions for marks (the panel's card) and the devices
that are off for good with no use found, (3) "when you get to it", (4) "Unneeded" as a cleanup round, (5) the rest that can wait, put off together.
What is still watched is in none of them. One record for the whole house, not per
user: when it began, the stage, how many findings were open then, which stages are done.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any, Final

from homeassistant.core import HomeAssistant
from homeassistant.helpers.storage import Store

from .const import FIRST_CLEANUP_STORAGE_KEY, STORAGE_VERSION
from .finding_topics import UNNEEDED
from .urgency import follows_cause

SAVE_DELAY = 10
STAGES: Final = (1, 2, 3, 4, 5)
REST_STAGES: Final = (4, 5)  # what can be put off together: nothing in them is urgent
OFFER_MIN: Final = 10  # open findings from which the cleanup is offered
OFFER_AGAIN: Final = 10  # after "not now", this many more open findings bring the offer back
LATER_DAYS: Final = 90  # default time for the rest put off in stage 5
BULK_LIMIT: Final = 1000  # findings put off in one step
# How the stages are cut. A record from an older cut keeps its decisions, but the stages that now hold
# something else (1, 2, 3, 5) are open again.
CUT: Final = "urgency"
RECUT_STAGES: Final = (1, 2, 3, 5)
LOG_ACTIONS: Final = (
    "keep",
    "later",
    "hidden",
    "skip",
    "mark",
    "nothanks",
    "later_all",
    "pick",
    "fixed",
    "limit",
    "ran",
    "rule",
)
LOG_LIMIT: Final = 300  # entries of the history kept
LOG_KEYS_LIMIT: Final = (
    5000  # keys the entries of the history name in all; the oldest entries go first
)


def stage_keys(snapshot: dict[str, Any]) -> dict[int, list[str]]:
    """The keys of the open findings in each stage; stage 2 holds the devices that are off for good or of a kind
    people switch off, beside the suggestions of the panel's own card.

    A finding lands in one stage only. A follow-up goes with its outage and is in none, and what is
    still watched is in none either.
    """
    # A follow-up goes with a finding further up, as the list and the sensor count it. Under a cause without a
    # finding of its own (a missing target, an integration that failed just now) each stands for itself.
    by_id = {cause["id"]: cause for cause in snapshot.get("causes", []) if "id" in cause}
    stages: dict[int, list[str]] = {1: [], 2: [], 3: [], 4: [], 5: []}
    for finding in snapshot.get("findings", []):
        key = finding["key"]
        if finding.get("ignored") or finding.get("watching") or follows_cause(finding, by_id):
            continue
        urgency = finding.get("urgency")
        # A device nothing uses that is off for good, or of a kind people switch off: "is this normal?" One in use
        # stays among those to look at, so the short way does not pass it by.
        if (
            finding.get("rule_id") == "device.down"
            and urgency == "whenever"
            and (finding.get("long_off") or finding.get("switch_off"))
        ):
            stages[2].append(key)
        elif finding.get("topic") == UNNEEDED:
            stages[4].append(key)
        elif urgency == "now":
            stages[1].append(key)
        elif urgency == "soon":
            stages[3].append(key)
        else:
            stages[5].append(key)
    return stages


def _text(value: Any, limit: int) -> str | None:
    return value[:limit] if isinstance(value, str) and value else None


def _plan(value: Any) -> dict[str, Any] | None:
    """The request of a plan a card marked (a few short fields such as kind and object_id); anything else is dropped."""
    if not isinstance(value, dict):
        return None
    plan = {
        str(k)[:40]: v[:400] if isinstance(v, str) else v
        for k, v in list(value.items())[:10]
        if isinstance(v, str | bool | int)
    }
    return plan if isinstance(plan.get("kind"), str) else None


def clean_entry(value: Any) -> dict[str, Any] | None:
    """One entry of the history of the tour (what was decided on a card); anything of an unknown shape is dropped."""
    if not isinstance(value, dict):
        return None
    entry_id, action, stage = _text(value.get("id"), 40), value.get("action"), value.get("stage")
    if not entry_id or action not in LOG_ACTIONS or stage not in STAGES:
        return None
    entry: dict[str, Any] = {
        "id": entry_id,
        "at": _text(value.get("at"), 40) or "",
        "stage": stage,
        "action": action,
    }
    for field in ("key", "name", "object", "label"):
        if text := _text(value.get(field), 400):
            entry[field] = text
    if plan := _plan(value.get("plan")):
        entry["plan"] = plan
    for field, limit in (("keys", BULK_LIMIT), ("targets", 200)):
        items = value.get(field)
        if isinstance(items, list):
            entry[field] = [t for item in items[:limit] if (t := _text(item, 400))]
    count = value.get("n")
    if isinstance(count, int) and 0 <= count <= BULK_LIMIT * 10:
        entry["n"] = count
    return entry


def _weight(entry: dict[str, Any]) -> int:
    """What an entry weighs in the store: the keys and the objects it names."""
    return len(entry.get("keys", [])) + len(entry.get("targets", []))


def _trim(log: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """The newest entries within the limits."""
    log = log[-LOG_LIMIT:]
    while len(log) > 1 and sum(_weight(e) for e in log) > LOG_KEYS_LIMIT:
        log = log[1:]
    return log


def _count(value: Any) -> int:
    return value if isinstance(value, int) and 0 <= value <= 1_000_000 else 0


def _clean_last(value: Any) -> dict[str, Any] | None:
    """The pass before this one, kept to be read: when it ran, its figures and its history."""
    if not isinstance(value, dict) or not isinstance(value.get("ended_at"), str):
        return None
    log = value.get("log")
    return {
        "started_at": _text(value.get("started_at"), 40) or "",
        "ended_at": value["ended_at"][:40],
        "closed": value.get("closed") is True,
        "cards_done": _count(value.get("cards_done")),
        "cards_left": _count(value.get("cards_left")),
        "findings": _count(value.get("findings")),
        "log": _trim([e for item in log if (e := clean_entry(item))])
        if isinstance(log, list)
        else [],
    }


def _clean(value: Any) -> dict[str, Any]:
    if not isinstance(value, dict):
        value = {}
    done = value.get("done")
    stage = value.get("stage")
    count = value.get("start_count")
    log = value.get("log")
    if isinstance(done, list) and value.get("cut") != CUT:
        done = [s for s in done if s not in RECUT_STAGES]
    return {
        "cut": CUT,
        "started_at": value["started_at"] if isinstance(value.get("started_at"), str) else None,
        "finished_at": value["finished_at"] if isinstance(value.get("finished_at"), str) else None,
        # The pass was closed by hand while cards were still open; they wait for the next one.
        "closed_at": value["closed_at"] if isinstance(value.get("closed_at"), str) else None,
        # How many cards were left open then, for the history.
        "closed_open": left
        if isinstance(left := value.get("closed_open"), int) and left >= 0
        else 0,
        "stage": stage if stage in STAGES else 1,
        "start_count": count if isinstance(count, int) and count >= 0 else 0,
        "done": sorted(s for s in set(done) if s in STAGES) if isinstance(done, list) else [],
        "dismissed": value.get("dismissed") is True,
        # How many findings were open when the offer was declined.
        "dismissed_open": at
        if isinstance(at := value.get("dismissed_open"), int) and at >= 0
        else None,
        # Only the important stages (1 and 3) are gone through.
        "short": value.get("short") is True,
        # The offer to treat released follow-ups like their outage was answered.
        "released_seen": value.get("released_seen") is True,
        "log": _trim([e for item in log if (e := clean_entry(item))])
        if isinstance(log, list)
        else [],
        # How many of the oldest entries were let go, so the history can say it is not complete.
        "log_dropped": dropped
        if isinstance(dropped := value.get("log_dropped"), int) and dropped > 0
        else 0,
        "last": _clean_last(value.get("last")),
    }


class FirstCleanupStore:
    """Remember how far the cleanup of the house has come."""

    def __init__(self, hass: HomeAssistant) -> None:
        self._store: Store[dict[str, Any]] = Store(hass, STORAGE_VERSION, FIRST_CLEANUP_STORAGE_KEY)
        self._state: dict[str, Any] = _clean({})

    async def async_load(self) -> None:
        """Load the record; anything of an unknown shape is dropped."""
        self._state = _clean(await self._store.async_load())

    def _save(self) -> None:
        self._store.async_delay_save(lambda: dict(self._state), SAVE_DELAY)

    def state(self) -> dict[str, Any]:
        return {**self._state, "done": list(self._state["done"]), "log": list(self._state["log"])}

    @property
    def running(self) -> bool:
        return bool(self._state["started_at"]) and not self._state["finished_at"]

    @property
    def started(self) -> bool:
        """Whether the tour was begun, also when it is finished: its pages can still be gone back to."""
        return bool(self._state["started_at"])

    def offered(self, open_count: int, complete: bool = True) -> bool:
        """Whether the offer shows: not begun, enough findings open, and after "not now" enough more.

        A "not now" without a count takes the first one of a ``complete`` scan: a preliminary one
        lacks whole kinds of findings.
        """
        s = self._state
        if s["started_at"] or open_count < OFFER_MIN:
            return False
        if not s["dismissed"]:
            return True
        if s["dismissed_open"] is None:
            if not complete:
                return False
            s["dismissed_open"] = open_count
            self._save()
        return open_count >= s["dismissed_open"] + OFFER_AGAIN

    def begin(self, open_count: int, now: datetime, short: bool = False) -> None:
        """Start the cleanup, or start it over when it was finished."""
        if self.running:
            return
        self._state = {
            **_clean({}),
            "started_at": now.isoformat(),
            "start_count": open_count,
            **self._declined(),
            "short": short,
        }
        self._save()

    def _declined(self) -> dict[str, Any]:
        """What a "not now" leaves behind, and the pass before; they outlive the tour."""
        return {key: self._state[key] for key in ("dismissed", "dismissed_open", "last")}

    def archive(self, now: datetime, figures: dict[str, Any] | None = None) -> None:
        """Put a finished pass aside as the last one and stand before a new one; nothing is decided or lost."""
        s = self._state
        # The panel asks only at the end page; a short pass ends there without every stage done.
        if not s["started_at"]:
            return
        figures = figures or {}
        last = _clean_last(
            {
                "started_at": s["started_at"],
                "ended_at": s["closed_at"] or s["finished_at"] or now.isoformat(),
                "closed": bool(s["closed_at"]),
                "cards_done": figures.get("cards_done"),
                "cards_left": s["closed_open"] if s["closed_at"] else figures.get("cards_left"),
                "findings": figures.get("findings"),
                "log": s["log"],
            }
        )
        self._state = {
            **_clean({}),
            **{k: s[k] for k in ("dismissed", "dismissed_open")},
            "last": last,
        }
        self._save()

    def set_short(self, short: bool) -> None:
        """Go through the important stages only, or through all of them; what was done stays."""
        if self.started:
            self._state["short"] = short
            self._save()

    def reset(self) -> None:
        """Drop the tour back to where it was before it began; the decisions made in it stay."""
        self._state = {**_clean({}), **self._declined()}
        self._save()

    def log_add(self, value: Any) -> None:
        """Put a decision of the tour into the history, so it can be undone from any browser."""
        if (entry := clean_entry(value)) and all(
            e["id"] != entry["id"] for e in self._state["log"]
        ):
            grown = [*self._state["log"], entry]
            self._state["log"] = _trim(grown)
            self._state["log_dropped"] += len(grown) - len(self._state["log"])
            self._save()

    def log_remove(self, entry_id: str) -> None:
        """Take an entry out of the history (it was undone)."""
        self._state["log"] = [e for e in self._state["log"] if e["id"] != entry_id]
        self._save()

    def log_unskip(self, stage: int) -> None:
        """Show the skipped cards of a stage again: its skips leave the history."""
        self._state["log"] = [
            e for e in self._state["log"] if not (e["stage"] == stage and e["action"] == "skip")
        ]
        self._save()

    def released_seen(self) -> None:
        """The offer about follow-ups of outages decided earlier was answered; it does not come again."""
        if self.started:
            self._state["released_seen"] = True
            self._save()

    def dismiss(self, open_count: int | None) -> None:
        """ "Not now": the offer goes until more findings are open, the button stays."""
        self._state["dismissed"] = True
        self._state["dismissed_open"] = open_count
        self._save()

    def set_stage(self, stage: int, done: bool | None, now: datetime) -> None:
        """Go to a stage, and mark it done or open again."""
        if stage not in STAGES or not self.started:
            return
        self._state["stage"] = stage
        if done is not None:
            marked = set(self._state["done"])
            if done:
                marked.add(stage)
            else:
                marked.discard(stage)
            self._state["done"] = sorted(marked)
        if len(self._state["done"]) == len(STAGES):
            self._state["finished_at"] = self._state["finished_at"] or now.isoformat()
        else:
            self._state["finished_at"] = None
            self._state["closed_at"] = None
            self._state["closed_open"] = 0
        self._save()

    def close(self, now: datetime, open_cards: int = 0) -> None:
        """End the pass with cards still open: every stage counts as done, nothing is decided."""
        if not self.started:
            return
        self._state["done"] = sorted(STAGES)
        self._state["finished_at"] = self._state["finished_at"] or now.isoformat()
        if not self._state["closed_at"]:
            self._state["closed_at"] = now.isoformat()
            self._state["closed_open"] = max(0, open_cards)
        self._save()
