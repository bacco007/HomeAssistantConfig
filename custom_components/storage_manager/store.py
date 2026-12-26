"""Persistent state for Storage Manager."""

from __future__ import annotations

from contextvars import ContextVar
from dataclasses import dataclass, field
import time
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from . import advisor
from .const import (
    ALL_TIERS,
    HISTORY_MAX,
    RULE_TIERS,
    SAMPLE_MAX_AGE_DAYS,
    STORAGE_KEY,
    STORAGE_VERSION,
    TIER_DEFAULT,
)

# The panel's id for the WebSocket command now running (set in
# websocket_api._wrap). History entries carry it, so a panel whose answer
# was lost with a dropped connection can tell whether its action ran.
REQUEST_ID: ContextVar[str | None] = ContextVar("storage_manager_request_id", default=None)

SAVE_DELAY = 10
DB_SAMPLE_MAX_AGE_DAYS = 90


def _change_backups_from(history: list[Any]) -> dict[str, float]:
    """Backups named in history entries, with the time of their entry."""
    found: dict[str, float] = {}
    for entry in history:
        details = entry.get("details") if isinstance(entry, dict) else None
        if not isinstance(details, dict):
            continue
        backup = details.get("backup")
        when = dt_util.parse_datetime(str(entry.get("time") or ""))
        if isinstance(backup, str) and backup and when is not None:
            found[backup] = when.timestamp()
    return found


def _mapping(value: Any) -> dict[Any, Any]:
    """A stored mapping, or empty when the stored value is something else (hand edits)."""
    return value if isinstance(value, dict) else {}


def _number(value: Any, kind: type[int] | type[float]) -> Any:
    """A stored number, or 0 when a hand edit left something else."""
    return (
        kind(value) if isinstance(value, int | float) and not isinstance(value, bool) else kind(0)
    )


def _usage_check(value: Any) -> dict[str, Any]:
    """The plausibility state as stored, damaged values left out (a damaged base starts afresh)."""
    raw = _mapping(value)
    out: dict[str, Any] = {}
    for key in ("base", "low", "last"):
        number = raw.get(key)
        if isinstance(number, int) and not isinstance(number, bool) and number >= 0:
            out[key] = number
    low_at = raw.get("low_at")
    if "low" in out and isinstance(low_at, int | float) and not isinstance(low_at, bool):
        out["low_at"] = float(low_at)
    else:
        out.pop("low", None)
    if "low" not in out:
        out.pop("last", None)
    if "base" not in out:
        return {}
    return out


def _notified(value: Any) -> dict[str, float | None]:
    """The announced problems as stored; a plain list (written before the cool-down) means all still there."""
    if isinstance(value, list):
        return {str(p): None for p in value}
    out: dict[str, float | None] = {}
    for problem, gone in _mapping(value).items():
        number = isinstance(gone, int | float) and not isinstance(gone, bool)
        out[str(problem)] = float(gone) if number else None
    return out


def _rule_watch(value: Any) -> dict[str, Any] | None:
    """The rules' notice state as stored; damaged entries are left out, damage as a whole starts afresh."""
    if not isinstance(value, dict):
        return None

    def numbers(raw: Any, kind: type[int] | type[float]) -> dict[str, Any]:
        return {
            str(k): kind(v)
            for k, v in _mapping(raw).items()
            if isinstance(v, int | float) and not isinstance(v, bool) and v >= 0
        }

    return {
        "seen": numbers(value.get("seen"), int),
        "pending": numbers(value.get("pending"), float),
    }


def _sequence(value: Any) -> list[Any]:
    """A stored list, or empty when the stored value is something else."""
    return value if isinstance(value, list) else []


@dataclass
class ManagerData:
    """Everything Storage Manager keeps between restarts."""

    # entity_id -> retention tier (see const.RETENTION_TIERS)
    retention: dict[str, str] = field(default_factory=dict)
    # entities that should not be recorded at all (written to the package file)
    excluded: list[str] = field(default_factory=list)
    # excluded list as it was when the package file was last written (pre-0.2)
    excluded_written: list[str] = field(default_factory=list)
    # domains / entity_globs / event_types excluded through the package
    filters: dict[str, list[str]] = field(default_factory=dict)
    # global recorder settings managed through the package
    settings: dict[str, Any] = field(default_factory=dict)
    # recorder block as it was last written to the package file
    package_written: dict[str, Any] = field(default_factory=dict)
    # [timestamp, used_bytes, total_bytes]
    samples: list[list[float]] = field(default_factory=list)
    # cleanup log
    history: list[dict[str, Any]] = field(default_factory=list)
    freed_total: int = 0
    # cached database analysis (expensive, refreshed daily / on demand)
    analysis: dict[str, Any] | None = None
    migrated_from: list[str] = field(default_factory=list)
    # entity_id -> recommended action the user dismissed
    dismissed: dict[str, str] = field(default_factory=dict)
    # [timestamp, file_bytes, data_bytes] recorded after each analysis
    db_samples: list[list[float]] = field(default_factory=list)
    # last integrity check {"at", "result", "details"}
    integrity: dict[str, Any] | None = None
    # user confirmations for backup protection {key: iso date}
    attestations: dict[str, str] = field(default_factory=dict)
    # kind of sensor -> tier or "off" (see advisor.KINDS); missing = built-in rule
    kind_rules: dict[str, str] = field(default_factory=dict)
    # event_type -> days kept (see event_retention.py)
    event_retention: dict[str, int] = field(default_factory=dict)
    # entities kept at the standard although a device or integration rule reaches them
    group_optout: list[str] = field(default_factory=list)
    # entity renames seen, [old id, new id, time] in order: Undo puts rows under the id they have now
    renamed: list[list[Any]] = field(default_factory=list)
    # backup name -> when a change was made right after it (backup rotation holds it)
    change_backups: dict[str, float] = field(default_factory=dict)
    # "device:<id>" / "integration:<domain>" -> retention tier (see group_rules.py)
    group_rules: dict[str, str] = field(default_factory=dict)
    # kind of sensor -> ISO time from which new entities get its rule automatically
    kind_auto: dict[str, str] = field(default_factory=dict)
    # entities that got their kind's rule automatically (never applied twice)
    auto_applied: list[str] = field(default_factory=list)
    # entity -> [usual rows per day, days seen, last seen] for heavy writer alerts
    rate_baselines: dict[str, list[float]] = field(default_factory=dict)
    baselines_at: float = 0.0
    # entities that currently write far more than usual (None = not checked yet)
    heavy_writers: list[dict[str, Any]] | None = None
    # plausibility of the usage check {"base", "low", "low_at"} (usage.check_plausible)
    usage_check: dict[str, Any] = field(default_factory=dict)
    # rules per device/integration: {"seen": {entity: days the last run kept},
    # "pending": {entity: when a first or shorter cut was noticed}}; None until the first run
    rule_watch: dict[str, Any] | None = None
    # entities a "don't record" rule per device or integration excludes in the package file
    rule_excluded: list[str] = field(default_factory=list)
    # problems announced to the notify services (notifications.py): problem -> None while
    # it lasts, or the time (epoch seconds) it was first seen gone
    notified: dict[str, float | None] = field(default_factory=dict)
    # entities whose long-term statistics are switched off (state_class removed)
    stats_off: list[str] = field(default_factory=list)
    # entities Storage Manager disabled as dead: entity_id -> ISO time
    disabled_dead: dict[str, str] = field(default_factory=dict)
    # months of long-term statistics to keep (None = forever): other / energy dashboard
    stats_keep_months: int | None = None
    energy_stats_keep_months: int | None = None
    # the limits last applied from the panel; the nightly run only follows these
    stats_limits_applied: list[int | None] | None = None
    # a database change in progress; still set after a restart = interrupted
    running: dict[str, Any] | None = None
    # what Undo needs per undo file, kept as long as the file (not the history)
    undo_meta: dict[str, dict[str, Any]] = field(default_factory=dict)
    # lean template copies set up from the panel: original entity_id ->
    # {"attributes", "blocks", "entity_ids", "created", "excluded_by_us"}
    lean_templates: dict[str, dict[str, Any]] = field(default_factory=dict)
    # neighbours watched after disabling dead entities (see watch.py)
    post_disable: list[dict[str, Any]] = field(default_factory=list)
    # automations seen turned off: entity_id -> first seen off (see switched_off.py)
    seen_off: dict[str, float] = field(default_factory=dict)
    # not stored: recorder fields the file held in a shape that could not be
    # read (a hand edit, a damaged file); the start takes them from the
    # package file last written instead of writing it without them
    unreadable: list[str] = field(default_factory=list, compare=False)

    @classmethod
    def from_dict(cls, data: dict[str, Any] | None) -> ManagerData:
        """Build from stored dict, tolerating missing keys."""
        if not data:
            return cls()
        retention = {
            str(k): str(v)
            for k, v in _mapping(data.get("retention")).items()
            if str(v) in ALL_TIERS and str(v) != TIER_DEFAULT
        }
        loaded = cls(
            retention=retention,
            excluded=sorted({str(e) for e in _sequence(data.get("excluded"))}),
            excluded_written=sorted({str(e) for e in _sequence(data.get("excluded_written"))}),
            filters={
                str(k): sorted({str(x) for x in _sequence(v)})
                for k, v in _mapping(data.get("filters")).items()
            },
            settings=dict(_mapping(data.get("settings"))),
            package_written=dict(_mapping(data.get("package_written"))),
            # a hand-edited file: what is not a sample or an entry is left out
            samples=[
                list(s)
                for s in _sequence(data.get("samples"))
                if isinstance(s, (list, tuple)) and len(s) == 3
            ],
            history=[h for h in _sequence(data.get("history")) if isinstance(h, dict)][
                -HISTORY_MAX:
            ],
            freed_total=_number(data.get("freed_total"), int),
            analysis=data.get("analysis"),
            migrated_from=list(_sequence(data.get("migrated_from"))),
            dismissed={str(k): str(v) for k, v in _mapping(data.get("dismissed")).items()},
            db_samples=[
                list(x)
                for x in _sequence(data.get("db_samples"))
                if isinstance(x, (list, tuple)) and len(x) in (3, 4)
            ],
            integrity=data.get("integrity"),
            attestations={str(k): str(v) for k, v in _mapping(data.get("attestations")).items()},
            event_retention={
                str(k): int(v)
                for k, v in _mapping(data.get("event_retention")).items()
                if isinstance(v, int) and v in (1, 3, 7)
            },
            group_optout=sorted({str(e) for e in _sequence(data.get("group_optout"))}),
            change_backups={
                str(k): float(v)
                for k, v in _mapping(data.get("change_backups")).items()
                if isinstance(v, int | float)
            },
            renamed=[
                [str(r[0]), str(r[1]), float(r[2])]
                for r in _sequence(data.get("renamed"))
                if isinstance(r, list) and len(r) == 3 and isinstance(r[2], int | float)
            ],
            group_rules={
                str(k): str(v)
                for k, v in _mapping(data.get("group_rules")).items()
                if str(v) in RULE_TIERS
            },
            kind_rules={
                str(k): str(v)
                for k, v in _mapping(data.get("kind_rules")).items()
                if k in advisor.KINDS and v in advisor.POLICY_VALUES
            },
            kind_auto={
                str(k): str(v)
                for k, v in _mapping(data.get("kind_auto")).items()
                if k in advisor.KINDS and dt_util.parse_datetime(str(v)) is not None
            },
            auto_applied=sorted({str(e) for e in _sequence(data.get("auto_applied"))}),
            rate_baselines={
                str(k): [float(x) for x in v]
                for k, v in _mapping(data.get("rate_baselines")).items()
                if isinstance(v, list)
                and len(v) == 3
                and all(isinstance(x, int | float) for x in v)
            },
            baselines_at=_number(data.get("baselines_at"), float),
            heavy_writers=data.get("heavy_writers"),
            usage_check=_usage_check(data.get("usage_check")),
            rule_watch=_rule_watch(data.get("rule_watch")),
            rule_excluded=sorted({str(e) for e in _sequence(data.get("rule_excluded"))}),
            notified=_notified(data.get("notified")),
            stats_off=sorted({str(e) for e in _sequence(data.get("stats_off"))}),
            disabled_dead={str(k): str(v) for k, v in _mapping(data.get("disabled_dead")).items()},
            stats_keep_months=_months(data.get("stats_keep_months")),
            energy_stats_keep_months=_months(data.get("energy_stats_keep_months")),
            running=data.get("running") if isinstance(data.get("running"), dict) else None,
            undo_meta=(
                {str(k): v for k, v in data["undo_meta"].items() if isinstance(v, dict)}
                if isinstance(data.get("undo_meta"), dict)
                else {}
            ),
            lean_templates=(
                {
                    str(k): v
                    for k, v in data["lean_templates"].items()
                    if isinstance(v, dict) and isinstance(v.get("blocks"), list)
                }
                if isinstance(data.get("lean_templates"), dict)
                else {}
            ),
            post_disable=[
                w
                for w in data.get("post_disable") or []
                if isinstance(w, dict)
                and {"id", "at", "disabled", "watched", "flagged"} <= set(w)
                and isinstance(w["watched"], dict)
            ],
            seen_off={
                str(k): float(v)
                for k, v in _mapping(data.get("seen_off")).items()
                if isinstance(v, int | float)
            },
            stats_limits_applied=(
                [_months(v) for v in data["stats_limits_applied"]]
                if isinstance(data.get("stats_limits_applied"), list)
                and len(data["stats_limits_applied"]) == 2
                else None
            ),
        )
        # present but not readable: different from a field never set
        loaded.unreadable = [
            key
            for key, kind in (("excluded", list), ("filters", dict), ("settings", dict))
            if key in data and not isinstance(data[key], kind)
        ]
        filters = data.get("filters")
        if isinstance(filters, dict) and any(not isinstance(v, list) for v in filters.values()):
            # one filter as text: left out, more would be recorded
            loaded.unreadable.append("filters")
        if "change_backups" not in data:
            # stored by 1.x: the backups made before a change are only in the
            # history; rotation must keep them for the Undo window all the same.
            # The history keeps 50 entries: an older one with a living Undo
            # file is still in undo_meta
            loaded.change_backups = _change_backups_from(
                [*loaded.history, *loaded.undo_meta.values()]
            )
        return loaded

    def as_dict(self) -> dict[str, Any]:
        """Serialize."""
        return {
            "retention": self.retention,
            "excluded": self.excluded,
            "excluded_written": self.excluded_written,
            "filters": self.filters,
            "settings": self.settings,
            "package_written": self.package_written,
            "samples": self.samples,
            "history": self.history,
            "freed_total": self.freed_total,
            "analysis": self.analysis,
            "migrated_from": self.migrated_from,
            "dismissed": self.dismissed,
            "db_samples": self.db_samples,
            "integrity": self.integrity,
            "attestations": self.attestations,
            "kind_rules": self.kind_rules,
            "group_rules": self.group_rules,
            "group_optout": self.group_optout,
            "renamed": self.renamed,
            "change_backups": self.change_backups,
            "event_retention": self.event_retention,
            "kind_auto": self.kind_auto,
            "auto_applied": self.auto_applied,
            "rate_baselines": self.rate_baselines,
            "baselines_at": self.baselines_at,
            "heavy_writers": self.heavy_writers,
            "usage_check": self.usage_check,
            "rule_watch": self.rule_watch,
            "rule_excluded": self.rule_excluded,
            "notified": self.notified,
            "stats_off": self.stats_off,
            "disabled_dead": self.disabled_dead,
            "stats_keep_months": self.stats_keep_months,
            "energy_stats_keep_months": self.energy_stats_keep_months,
            "stats_limits_applied": self.stats_limits_applied,
            "running": self.running,
            "undo_meta": self.undo_meta,
            "lean_templates": self.lean_templates,
            "post_disable": self.post_disable,
            "seen_off": self.seen_off,
        }


def _months(value: Any) -> int | None:
    try:
        months = int(value)
    except TypeError, ValueError:
        return None
    return months if months > 0 else None


ANALYSIS_KEY = f"{STORAGE_KEY}.analysis"
# the analysis is a large cache, rebuilt every night: written seldom, in its own file
ANALYSIS_SAVE_DELAY = 300


class ManagerStore:
    """Wrapper around HA's Store with delayed saving.

    Settings, history and undo information are small and saved soon after
    a change. The database analysis can be megabytes; it lives in its own
    file and is written at most every few minutes (and when HA stops).
    """

    def __init__(self, hass: HomeAssistant) -> None:
        """Initialize."""
        self._store: Store[dict[str, Any]] = Store(hass, STORAGE_VERSION, STORAGE_KEY, private=True)
        self._analysis_store: Store[dict[str, Any]] = Store(
            hass, STORAGE_VERSION, ANALYSIS_KEY, private=True
        )
        self._analysis_due: float | None = None
        # the analysis changed since it was written: only then is its (big) file written again
        self._analysis_dirty = False
        # set by the flush at unload: a late write of this instance would
        # overwrite what the instance after a reload saved
        self._closed = False
        self.data = ManagerData()

    async def async_load(self) -> ManagerData:
        """Load from disk (an analysis in the main file, from before 1.3, moves on)."""
        self.data = ManagerData.from_dict(await self._store.async_load())
        # one from the main file (before 1.3) is written to its own file once
        self._analysis_dirty = self.data.analysis is not None
        stored = await self._analysis_store.async_load()
        if isinstance(stored, dict) and isinstance(stored.get("analysis"), dict):
            self.data.analysis = stored["analysis"]
            self._analysis_dirty = False
        return self.data

    def analysis_changed(self) -> None:
        """The analysis was replaced or changed: its file is written with the next save."""
        self._analysis_dirty = True

    def _main(self) -> dict[str, Any]:
        data = self.data.as_dict()
        data.pop("analysis", None)
        return data

    def _analysis(self) -> dict[str, Any]:
        self._analysis_due = None
        self._analysis_dirty = False
        return {"analysis": self.data.analysis}

    def schedule_save(self) -> None:
        """Save soon (coalesces bursts of changes)."""
        if self._closed:
            return
        self._store.async_delay_save(self._main, SAVE_DELAY)
        if not self._analysis_dirty:
            return  # the hourly and nightly runs change settings, not the analysis
        # a new call would push the delayed write back again and again
        now = time.monotonic()
        if self._analysis_due is None or now > self._analysis_due:
            self._analysis_due = now + ANALYSIS_SAVE_DELAY
            self._analysis_store.async_delay_save(self._analysis, ANALYSIS_SAVE_DELAY)

    async def async_save(self) -> None:
        """Save the small part now."""
        if self._closed:
            return
        await self._store.async_save(self._main())

    async def async_flush(self) -> None:
        """Write both files now (unload, reload): no delayed write stays behind.

        A reload loads the files again; a pending analysis write of the old
        instance would otherwise come later and overwrite newer data.
        """
        if self._closed:
            return
        await self._store.async_save(self._main())
        await self._analysis_store.async_save(self._analysis())

    async def async_close(self) -> None:
        """Write both files and take no more writes (unload).

        Closed first: a change scheduled while the flush awaits would write
        later and overwrite what the next instance saved.
        """
        self._closed = True
        await self._store.async_save(self._main())
        await self._analysis_store.async_save(self._analysis())

    @property
    def closed(self) -> bool:
        """Unloaded: no more writes from this instance."""
        return self._closed

    async def async_remove(self) -> None:
        """Delete both files (the integration is removed)."""
        await self._store.async_remove()
        await self._analysis_store.async_remove()

    async def async_mark_running(self, action: str, details: dict[str, Any]) -> None:
        """Note a database change before it starts (saved at once)."""
        self.data.running = {
            "action": action,
            "started": dt_util.utcnow().isoformat(),
            "details": details,
        }
        if request_id := REQUEST_ID.get():
            self.data.running["request_id"] = request_id
        await self.async_save()

    async def async_clear_running(self) -> None:
        """The change finished (or failed cleanly)."""
        self.data.running = None
        await self.async_save()

    def log_interrupted(self, extra: dict[str, Any] | None = None) -> dict[str, Any] | None:
        """After a start: record a change that a restart cut short (``extra`` goes in its details)."""
        running = self.data.running
        if not running:
            return None
        self.data.running = None
        # what an Undo would put back is for the start, not the activity
        raw = running.get("details")
        details = {k: v for k, v in raw.items() if k != "reverts"} if isinstance(raw, dict) else {}
        self.log(
            "interrupted",
            0,
            {
                "interrupted_action": running.get("action"),
                "started": running.get("started"),
                **details,
                **(extra or {}),
            },
            request_id=running.get("request_id"),
        )
        return running

    # ---- helpers -------------------------------------------------------

    def add_sample(self, used: int, total: int) -> None:
        """Append a disk usage sample and drop old ones."""
        now = dt_util.utcnow().timestamp()
        cutoff = now - SAMPLE_MAX_AGE_DAYS * 86400
        self.data.samples = [s for s in self.data.samples if s[0] >= cutoff]
        self.data.samples.append([now, float(used), float(total)])
        self.schedule_save()

    def add_db_sample(
        self, file_bytes: int | None, data_bytes: int | None, *, live: bool = False
    ) -> None:
        """Remember the database size after an analysis (90 days).

        ``[time, file, data, 1]``: the fourth element marks ``data`` as the
        bytes in use (file without free pages), measured fresh. Older samples
        have three elements and a data value of mixed meaning.
        """
        now = dt_util.utcnow().timestamp()
        cutoff = now - DB_SAMPLE_MAX_AGE_DAYS * 86400
        self.data.db_samples = [s for s in self.data.db_samples if s[0] >= cutoff]
        sample = [now, float(file_bytes or 0), float(data_bytes or 0)]
        if live:
            sample.append(1.0)
        self.data.db_samples.append(sample)
        self.schedule_save()

    def recent(self, limit: int | None, undo_ids: list[str]) -> list[dict[str, Any]]:
        """History entries, newest first: the last ``limit`` and every one Undo can still revert.

        An entry with a living Undo file stays listed after newer ones pushed
        it out of the last ``limit`` (or out of the stored history): Undo is
        only reachable from its entry.
        """
        entries = self.data.history if limit is None else self.data.history[-limit:]
        out = list(entries)

        def undo_of(entry: dict[str, Any]) -> str | None:
            info = (entry.get("details") or {}).get("undo")
            return str(info["id"]) if isinstance(info, dict) and info.get("id") else None

        # by Undo id: after a restart history and undo_meta hold separate copies
        seen = {u for e in out if (u := undo_of(e))}
        for undo_id in undo_ids:
            entry = self.data.undo_meta.get(undo_id)
            if entry is not None and undo_id not in seen:
                out.append(entry)
                seen.add(undo_id)
        out.sort(key=lambda e: str(e.get("time") or ""), reverse=True)
        return out

    def log(
        self,
        action: str,
        freed: int,
        details: dict[str, Any] | None = None,
        *,
        request_id: str | None = None,
    ) -> None:
        """Record a cleanup action (with the panel's request id, if any)."""
        entry: dict[str, Any] = {
            "time": dt_util.utcnow().isoformat(),
            "action": action,
            "freed_bytes": int(max(freed, 0)),
            "details": details or {},
        }
        if request_id := request_id or REQUEST_ID.get():
            entry["request_id"] = request_id
        self.data.history.append(entry)
        undo_info = entry["details"].get("undo")
        if isinstance(undo_info, dict) and undo_info.get("id"):
            # the same entry object: Undo still finds it after the history rolls over
            self.data.undo_meta[str(undo_info["id"])] = entry
        backup = entry["details"].get("backup")
        if isinstance(backup, str) and backup:
            # the backup a change was made after: rotation keeps it for the Undo window,
            # also when the history has rolled over in the meantime
            now = dt_util.utcnow().timestamp()
            self.data.change_backups = {
                k: v for k, v in self.data.change_backups.items() if v >= now - 30 * 86400
            }
            self.data.change_backups[backup] = now
        self.data.history = self.data.history[-HISTORY_MAX:]
        self.data.freed_total += int(max(freed, 0))
        if (isinstance(undo_info, dict) and undo_info.get("id")) or backup:
            # the way back of a change that just ended: on disk at once, not
            # ten seconds later (its running note is already cleared)
            if not self._closed:
                # a write task now: a delayed write (even "0 s") waits behind one pending
                self._store.hass.async_create_task(
                    self._store.async_save(self._main()), eager_start=True
                )
        else:
            self.schedule_save()
