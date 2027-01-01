"""Targeted backup before a cleanup and Undo afterwards.

The rows a cleanup is about to delete are saved to a file (undo.py writes
and reads the format); Undo brings them back and reverts what the cleanup
switched off. The coordinator owns the state; this service works on it.
"""

from __future__ import annotations

from collections.abc import Collection
import logging
from pathlib import Path
from typing import TYPE_CHECKING, Any, NotRequired, TypedDict

from homeassistant.exceptions import HomeAssistantError
from homeassistant.util import dt as dt_util
from sqlalchemy import text

from . import database, safety, statistic_move, undo
from .const import (
    CONF_BACKUP_BEFORE_DELETE,
    CONF_TARGETED_BACKUP,
    KEEP_DAYS_MAX,
    is_rule_tier,
    is_tier,
    tier_days,
)
from .errors import raise_if_busy
from .recorder_tasks import async_run_on_recorder
from .statistic_move import ACTION as ACTION_MOVED
from .targets import UNDO_SPACE_MARGIN

# how long Undo waits for a purge of the recorder still running (seconds)
UNDO_PURGE_WAIT = 300

if TYPE_CHECKING:
    from .cleanup import Selection
    from .coordinator import StorageCoordinator
    from .group_rules import Settings
    from .store import LogEntry

_LOGGER = logging.getLogger(__name__)


# the running note of an Undo: what its tail puts back (see async_settings_after_cut)
REVERTS_KEY = "reverts"


class SettingsBack(TypedDict, total=False):
    """The settings an Undo puts back, ``[old, new]`` where nobody changed them since.

    A stop during the Undo leaves them to the next start, which reads them from the note.
    """

    statistics_on: list[str]
    retention: dict[str, list[Any]]
    # a rule per device or integration, or per event type, set by the change
    group_rules: dict[str, list[Any]]
    event_retention: dict[str, list[Any]]
    # entity -> the change took it out of the recording
    excluded: dict[str, bool]
    # every entity whose setting the change made, also one changed since
    entities: list[str]
    # every rule the change set, also one changed again since
    rule_keys: list[str]
    statistics_limits: bool
    # these waited for a notice until the change: [days, rule]
    held: dict[str, list[Any]]


class PutBack(TypedDict):
    """The settings an Undo put back: to what each."""

    statistics_on: list[str]
    retention: dict[str, str]
    # recorded again
    include: list[str]
    group_rules: dict[str, str | None]
    event_retention: dict[str, int | None]
    statistics_limits: bool


class Moved(TypedDict):
    """A move of statistics that Undo takes back."""

    statistic_id: str | None
    target: str | None
    mode: str | None


class Rescued(TypedDict):
    """A rescue whose hours go again."""

    statistics: int
    # the damaged copy they came from
    copy: str | None
    hours: int | None


class OfInflux(TypedDict):
    """Values that go back to InfluxDB."""

    entities: int
    # the times kept there go back too
    times: bool


class Preview(TypedDict):
    """What an Undo would bring back and set back."""

    created: float
    bytes: int
    rows: undo.Rows
    spec: undo.SpecNote
    # when it was undone already
    undone: str | None
    schema: NotRequired[int]
    schema_ok: bool
    schema_changed: bool
    missing: list[str]
    # dead entities to enable again
    enable: list[str]
    statistics_on: list[str]
    retention: dict[str, str]
    # room it needs here, and what there is
    need: int
    free: int
    # settings that stay: the entity would keep less than it does now
    kept_shorter: NotRequired[int]
    # entities whose restored history goes again with the nightly run
    go_again: NotRequired[int]
    group_rules: NotRequired[dict[str, str | None]]
    event_retention: NotRequired[dict[str, int | None]]
    # recorded again
    include: NotRequired[list[str]]
    statistics_limits: NotRequired[bool]
    # event types a rule keeps shorter
    events_go_again: NotRequired[list[str]]
    # one of these when it is no cleanup
    moved: NotRequired[Moved]
    rescued: NotRequired[Rescued]
    influx: NotRequired[OfInflux]


class Undone(TypedDict, total=False):
    """What an Undo did."""

    # rows brought back, and those that were there already
    added: undo.Rows
    skipped: undo.Rows
    recreated: list[str]
    # of a rescue: hours taken out again, and statistics changed since, which stay
    removed: int
    changed: int
    # dead entities enabled again
    enabled: list[str]
    # as in PutBack
    statistics_on: list[str]
    retention: dict[str, str]
    include: list[str]
    group_rules: dict[str, str | None]
    event_retention: dict[str, int | None]
    statistics_limits: bool


def _names(value: Any) -> set[str]:
    """Entity ids from a stored note (anything else is left out)."""
    return {e for e in value if isinstance(e, str)} if isinstance(value, (list, tuple)) else set()


def _waited(back: SettingsBack | undo.Revert) -> dict[str, list[Any]]:
    """Entity -> [days, rule], for those that waited for their notice before the change."""
    return {
        e: [days, rule]
        for e, (days, rule) in _pairs(back.get("held")).items()
        if type(days) is int and 0 < days <= KEEP_DAYS_MAX and isinstance(rule, str)
    }


def _pairs(value: Any) -> dict[str, list[Any]]:
    """``{key: [old, new]}`` from a stored note (anything else is left out)."""
    if not isinstance(value, dict):
        return {}
    return {
        k: list(v)
        for k, v in value.items()
        if isinstance(k, str) and isinstance(v, (list, tuple)) and len(v) == 2
    }


def _details_of(entry: LogEntry | None) -> dict[str, Any]:
    """The details of an entry (none when it is unknown or damaged)."""
    return (entry.get("details") if entry else None) or {}


class UndoService:
    """Targeted backup and Undo for the cleanups of one coordinator."""

    def __init__(self, coordinator: StorageCoordinator) -> None:
        """Initialize."""
        self._c = coordinator

    def planned(self, db_targets: list[str], *, purges_nightly: bool = True) -> bool:
        """Whether a targeted backup replaces the full one for these targets.

        Outdated rows (``purge``) are never in an undo file. While Home
        Assistant's nightly purge would delete them anyway they need no copy,
        so the other targets keep their Undo; with that purge off they need
        the full backup, and so does the whole selection. Attribute rows no
        state uses belong to nobody's history: nothing to bring back.
        """
        saved = [
            t
            for t in db_targets
            if t != "unused_attributes" and not (t == "purge" and purges_nightly)
        ]
        return (
            undo.AVAILABLE
            and bool(self._c.options[CONF_TARGETED_BACKUP])
            and bool(saved)
            and set(saved) <= undo.UNDO_TARGETS
        )

    def spec_for(self, db_targets: list[str], sel: Selection) -> undo.Spec:
        """The rows a cleanup will delete, from the same selection the cleanup uses."""
        spec = undo.Spec()
        statistics: set[str] = set(sel.statistics)
        spec.states.update(dict.fromkeys(sel.orphans))
        statistics.update(i["statistic_id"] for i in sel.unused)
        spec.compiled_again = sorted(
            i["statistic_id"] for i in sel.unused if i["kind"] in ("noise", "time")
        )
        dead = [i["entity_id"] for i in sel.dead]
        spec.states.update(dict.fromkeys(dead))
        statistics.update(dead)
        spec.event_types = [e["event_type"] for e in sel.events]
        spec.events_max_id = sel.events_max_id
        for item in sel.age["items"] if sel.age else []:
            spec.old_statistics[item["statistic_id"]] = item["cutoff"]
        spec.statistics = sorted(statistics)
        return spec

    async def async_spec(
        self,
        db_targets: list[str],
        entity_ids: list[str] | None = None,
        statistic_ids: list[str] | None = None,
        event_types: list[str] | None = None,
    ) -> undo.Spec:
        """The rows the targets would delete, chosen as a cleanup chooses them."""
        sel = await self._c.cleanup.async_select(
            db_targets, entity_ids=entity_ids, statistic_ids=statistic_ids, event_types=event_types
        )
        return self.spec_for(db_targets, sel)

    async def async_protect(
        self,
        spec: undo.Spec,
        delete_bytes: int,
        skip_backup: bool,
        safety_result: safety.Chain,
    ) -> undo.Saved | None:
        """Write the targeted backup; fall back to the full backup if it fails.

        Raises safety.SafetyError when neither is possible but a backup is
        required, so the deletion does not run.
        """
        if spec.empty():
            return None
        try:
            return await self._async_export(spec, delete_bytes)
        except undo.UndoError as err:
            _LOGGER.warning("Targeted backup not possible (%s), using the full backup", err)
            cause = str(err)  # why, for the dialog: too_many, no_space, no_room ...
        except Exception as err:
            _LOGGER.exception("Targeted backup failed, using the full backup")
            cause = type(err).__name__
        if skip_backup:
            # a run nobody confirms (nightly): it goes ahead without Undo, as documented
            return None
        if not self._c.options[CONF_BACKUP_BEFORE_DELETE]:
            # the preview promised Undo, and no backup is wanted instead: stop
            raise safety.SafetyError("undo_failed", cause)
        if not database.in_backup(self._c.hass):
            # a backup of Home Assistant would hold no copy of these rows
            raise safety.SafetyError("backup_without_database", cause)
        self._c.set_busy("safety_backup")
        addon = database.database_addon(self._c.hass)
        backup = await safety.async_recent_backup(self._c.hass, addon=addon)
        if backup is None:
            # the safety chain checked the space without a backup: check
            # again before the fallback fills the disk
            size, _ = await safety.async_backup_size(
                self._c.hass, int(self._c.data["database"]["size"] or 0)
            )
            need = (
                size
                if database.on_server(self._c.hass)
                else safety.space_needed(
                    live_bytes=self._c.live_bytes(),
                    delete_bytes=delete_bytes,
                    backup_bytes=size,
                )
            )
            free = int(self._c.data["disk"]["free"])
            if free < need:
                raise safety.SafetyError("no_space", str(need))
            backup = await safety.async_create_backup(self._c.hass, addon)
        safety_result["backup"] = backup
        return None

    async def _async_export(self, spec: undo.Spec, delete_bytes: int) -> undo.Saved:
        hass = self._c.hass
        config_dir = hass.config.config_dir
        # the safety chain has just refreshed the numbers
        free = int(self._c.data["disk"]["free"])
        # the undo file is written here; on a database server the deletion
        # itself needs room there, not on this disk
        work = (
            0 if database.on_server(hass) else safety.work_space(self._c.live_bytes(), delete_bytes)
        )
        need = work + delete_bytes // 2 + UNDO_SPACE_MARGIN
        if free < need:
            raise undo.UndoError("no_space", str(need))
        self._c.set_busy("undo_export")
        rows = int(await database.async_read(hass, lambda s: undo.count(s, spec)))
        if rows > undo.MAX_ROWS:
            raise undo.UndoError("too_many", str(rows))
        undo_id = undo.new_id()
        path = undo.path_for(config_dir, undo_id)
        info: undo.Exported = await database.async_read_short(
            hass, lambda s: undo.export(s, path, spec)
        )
        if info["bytes"] > undo.MAX_TOTAL_BYTES:
            # larger than all Undo files may be together: it would go at the next prune,
            # and the deletion would have no way back; the full backup takes over
            await hass.async_add_executor_job(lambda: path.unlink(missing_ok=True))
            raise undo.UndoError("too_large", str(info["bytes"]))
        spare = self.undone_ids()
        kept = await hass.async_add_executor_job(
            lambda: undo.kept_bytes(config_dir, without=undo_id, spare=spare)
        )
        if kept + info["bytes"] > undo.MAX_TOTAL_BYTES:
            # room only by pruning an earlier change's file inside its 14 days:
            # that one keeps its way back, this deletion takes the full backup
            await hass.async_add_executor_job(lambda: path.unlink(missing_ok=True))
            raise undo.UndoError("no_room", str(kept + info["bytes"]))
        await hass.async_add_executor_job(lambda: undo.prune(config_dir, keep=undo_id, spare=spare))
        self._c.invalidate("files")
        return {"id": undo_id, "bytes": info["bytes"], "rows": info["rows"]}

    def undone_ids(self) -> set[str]:
        """Undo files of changes already undone: nothing needs them any more."""
        return {
            undo_id
            for undo_id, entry in self._c.store.data.undo_meta.items()
            if isinstance(entry, dict)
            and (entry.get("details") or {}).get("undone")
            and not (entry.get("details") or {}).get("partly")
        }

    async def async_prune(self) -> None:
        """Remove undo files past their age or the size limit (daily)."""
        removed = await self._c.hass.async_add_executor_job(
            undo.prune, self._c.hass.config.config_dir
        )
        if removed:
            _LOGGER.debug("Removed undo files %s", removed)
            self._c.invalidate("files")
        # what Undo knows about a file lives as long as the file
        existing = set(await self.async_available())
        meta = self._c.store.data.undo_meta
        for undo_id in [k for k in meta if k not in existing]:
            meta.pop(undo_id)
        self._c.store.schedule_save()

    async def async_available(self) -> list[str]:
        """Undo ids whose file is still there."""
        return sorted(
            await self._c.hass.async_add_executor_job(undo.existing, self._c.hass.config.config_dir)
        )

    def entry(self, undo_id: str) -> LogEntry | None:
        """The cleanup an undo file belongs to: kept with the file, else in the history."""
        meta = self._c.store.data.undo_meta.get(undo_id)
        if meta is not None:
            return meta
        for entry in reversed(self._c.store.data.history):
            info = _details_of(entry).get("undo")
            if isinstance(info, dict) and info.get("id") == undo_id:
                found: LogEntry = entry
                return found
        return None

    def _details(self, undo_id: str) -> dict[str, Any]:
        """What the activity says about it."""
        return _details_of(self.entry(undo_id))

    def _is_move(self, undo_id: str) -> bool:
        """Whether it moved statistics, also when a restart cut that short."""
        entry = self.entry(undo_id)
        return entry is not None and ACTION_MOVED in (
            entry.get("action"),
            _details_of(entry).get("interrupted_action"),
        )

    def _statistics_of(self, undo_id: str, header: undo.Header) -> tuple[set[str], bool]:
        """Which statistics a change touched, by their id now, and whether it shifted sums."""
        details = self._details(undo_id)
        spec = header.get("spec") or {}
        rescued = spec.get("rescued")
        if rescued is not None:
            # only those it got to and has not taken back
            wrote = {*(details.get("written") or {}), str(details.get("open"))}
            names = {str(i["statistic_id"]) for i in rescued if str(i["metadata_id"]) in wrote}
        elif spec:
            names = {*(spec.get("statistics") or []), *(spec.get("old_statistics") or [])}
        else:
            # the file cannot be read: what the activity knows of it
            moved_by = details.get("moved") or {}
            names = {*(details.get("shifted") or []), *_names([moved_by.get("statistic_id")])}
            names |= _names([moved_by.get("target")])
        since, renamed = float(header.get("created") or 0), self._c.store.data.renamed
        shifts = rescued is not None or bool(details.get("shifted"))
        return {undo.follow(renamed, n, since) for n in names}, self._is_move(undo_id) or shifts

    def _shifted(self, undo_id: str, header: undo.Header, names: set[str]) -> bool:
        """Whether a change raised the sums of one of these statistics."""
        details = self._details(undo_id)
        if (shifted := details.get("shifted")) is not None:
            since, renamed = float(header["created"]), self._c.store.data.renamed
            return any(undo.follow(renamed, str(name), since) in names for name in shifted)
        moved = details.get("moved")
        if not isinstance(moved, dict):
            return True  # cut short: what it did is not known
        return bool(moved.get("adjustment") or moved.get("continuity"))

    async def _async_left(self, details: dict[str, Any]) -> bool:
        """Whether hours an Undo of a rescue had to leave are still there."""
        written = details.get("written") or {}
        if not written:
            return False
        there = await database.async_read(
            self._c.hass,
            lambda s: {str(i) for (i,) in s.execute(text("SELECT id FROM statistics_meta"))},
        )
        return bool(there & set(written))

    async def _async_stuck(self, undo_id: str) -> bool:
        """Whether a change can never be undone: its file is damaged, or the move cannot go back."""
        path = undo.path_for(self._c.hass.config.config_dir, undo_id)
        try:
            await self._c.hass.async_add_executor_job(undo.read_header, path)
        except undo.UndoError:
            return True
        details = self._details(undo_id)
        if details.get("undone") and details.get("written"):
            return True  # a rescue whose hours had changed: they stay
        if (await self.async_later(undo_id) or "").startswith("undo_never"):
            return True
        if not self._is_move(undo_id):
            return False
        moved: Any = details.get("moved")
        if not isinstance(moved, dict):
            return True
        noted: Any = moved
        statistic: statistic_move.Moved = noted
        # "taken" ends as soon as the statistic under the old name is deleted
        why = await database.async_read(
            self._c.hass, lambda s: statistic_move.not_revertible(s, statistic)
        )
        return bool(why == "move_undo_changed")

    async def async_later(self, undo_id: str) -> str | None:
        """The error when a newer change of the same statistics has to be undone first.

        With the time of that change. ``undo_never``: it cannot be undone any
        more, and without that the sums would be wrong for good.

        A rescue and a move raise the sums of a statistic. Hours deleted by age
        before or after that carry the sums of their time: taken back in
        another order, they stand in the statistic with the wrong total.
        """
        config_dir = self._c.hass.config.config_dir

        def heads() -> dict[str, undo.Header]:
            return {
                # the id starts with the second, for a file whose start is damaged too
                i: undo.head(undo.path_for(config_dir, i))
                or {"created": int(i.partition("-")[0]) + 1}
                for i in undo.existing(config_dir)
            }

        found = await self._c.hass.async_add_executor_job(heads)
        own = found.pop(undo_id, None)
        if not own:
            return None
        names, shifts = self._statistics_of(undo_id, own)
        newest_first = sorted(found.items(), key=lambda i: -float(i[1].get("created") or 0))
        for other, header in newest_first:
            if float(header.get("created") or 0) <= float(own.get("created") or 0):
                continue
            details = self._details(other)
            # a rescue that left hours behind is still in the way, while they are there
            if details.get("undone") and not await self._async_left(details):
                continue
            theirs, also = self._statistics_of(other, header)
            shared = names & theirs
            if not (shifts or also) or not shared:
                continue
            when = int(float(header["created"]))
            if not await self._async_stuck(other):
                return f"undo_later:{when}"
            # what never comes back cannot come back in the wrong order; only
            # the sums the newer change raised stay in the way
            if also and self._shifted(other, header, shared):
                return f"undo_never:{when}"
        return None

    async def _async_of_influx(self, path: Path) -> bool:
        """Whether a file holds values of InfluxDB, which go back there."""
        return "influx" in await self._c.hass.async_add_executor_job(undo.head, path)

    async def async_preview(self, undo_id: str) -> Preview:
        """What restoring would bring back and undo."""
        path = undo.path_for(self._c.hass.config.config_dir, undo_id)
        if await self._async_of_influx(path):
            return await self._c.influx.keep.async_undo_preview(undo_id)
        try:
            found = await self._c.hass.async_add_executor_job(undo.describe, path)
        except undo.UndoError as err:
            raise HomeAssistantError(f"undo_{err.reason}") from err
        entry = self.entry(undo_id)
        details = _details_of(entry)
        deleted = details.get("deleted") or {}
        back, kept_shorter, go_again = await self.async_without_shortening(
            self.settings_back(entry, float(found.get("created") or 0))
        )
        # only what Undo records again (an entity the change recorded again stays
        # recorded, and one a "Don't record" rule kept since stays out)
        reverted = {e for key in back["group_rules"] for e in self._members(key)}
        held = set(self._c.store.data.rule_excluded) - reverted
        # restored events of a type a rule keeps shorter (a rule set or changed
        # since, which the Undo leaves): the nightly run deletes the older ones again
        rules = dict(self._c.store.data.event_retention)
        for event_type, (old, _new) in back["event_retention"].items():
            if old is None:
                rules.pop(event_type, None)
            else:
                rules[event_type] = old
        spec = found["spec"] or {}
        restored = spec.get("event_types") or []
        info: Preview = {
            "created": found["created"],
            "schema": found["schema"],
            "schema_changed": found["schema_changed"],
            "schema_ok": found["schema_ok"],
            "missing": found["missing"],
            "spec": spec,
            "rows": found["rows"],
            "bytes": found["bytes"],
            "enable": [
                e for e in deleted.get("dead") or [] if e in self._c.store.data.disabled_dead
            ],
            "undone": details.get("undone"),
            "kept_shorter": kept_shorter,
            "go_again": go_again,
            "statistics_on": back["statistics_on"],
            "retention": {e: old for e, (old, _new) in back["retention"].items()},
            "group_rules": {k: old for k, (old, _new) in back["group_rules"].items()},
            "event_retention": {k: old for k, (old, _new) in back["event_retention"].items()},
            "include": [e for e, flag in back["excluded"].items() if flag and e not in held],
            "statistics_limits": back["statistics_limits"],
            "events_go_again": sorted({t for t in restored if isinstance(t, str) and t in rules}),
            # the rows grow back in the database: on a server that is its disk,
            # not this one (here only the file is read)
            "need": (
                UNDO_SPACE_MARGIN
                if database.on_server(self._c.hass)
                else found["bytes"] * 10 + UNDO_SPACE_MARGIN
            ),
            "free": int(self._c.data["disk"]["free"]),
        }
        moved = details.get("moved")
        if not isinstance(moved, dict) and self._is_move(undo_id):
            # cut short before the write was known to be done: restoring the
            # file would put the old hours back next to the moved ones
            raise HomeAssistantError("move_interrupted")
        if later := await self.async_later(undo_id):
            raise HomeAssistantError(later)
        if entry is not None and entry.get("action") == ACTION_MOVED and isinstance(moved, dict):
            # a move is undone by moving back, not by restoring the file
            info["moved"] = {
                "statistic_id": moved.get("statistic_id"),
                "target": moved.get("target"),
                "mode": moved.get("mode"),
            }
        if spec.pop("rescued", None) is not None:
            # hours that were added go again; the list itself is long
            info["rescued"] = {
                "statistics": len(details.get("written") or {}) + (details.get("open") is not None),
                "copy": details.get("copy"),
                "hours": details.get("hours"),
            }
        return info

    def settings_back(self, entry: LogEntry | None, since: float) -> SettingsBack:
        """The settings an Undo puts back: ``[old, new]`` where nobody changed them since.

        A later choice of the user stays. Entities renamed since the change
        have their settings under the new id.
        """
        details = _details_of(entry)
        noted: Any = details.get("revert") or {}
        revert: undo.Revert = noted
        deleted = details.get("deleted") or {}
        data = self._c.store.data

        def now_id(entity_id: str) -> str:
            return undo.follow(data.renamed, entity_id, since)

        return {
            "statistics_on": [
                e for e in deleted.get("statistics_off") or [] if e in data.stats_off
            ],
            "retention": {
                now_id(e): [old, new]
                for e, (old, new) in (revert.get("retention") or {}).items()
                if self._c.tier_of(now_id(e)) == new
            },
            "group_rules": {
                k: [old, new]
                for k, (old, new) in (revert.get("group_rules") or {}).items()
                if data.group_rules.get(k) == new
            },
            "event_retention": {
                k: [old, new]
                for k, (old, new) in (revert.get("event_retention") or {}).items()
                if data.event_retention.get(k) == new
            },
            "excluded": {
                now_id(e): bool(new)
                for e, (old, new) in (revert.get("excluded") or {}).items()
                if (now_id(e) in data.excluded) == bool(new)
            },
            "entities": sorted(
                {now_id(e) for e in revert.get("retention") or {}}
                | {now_id(e) for e in revert.get("excluded") or {}}
            ),
            "rule_keys": sorted(k for k in revert.get("group_rules") or {} if isinstance(k, str)),
            "statistics_limits": bool(
                "statistics_age" in deleted and data.stats_limits_applied is not None
            ),
            "held": {now_id(e): seen for e, seen in _waited(revert).items()},
        }

    async def async_without_shortening(self, back: SettingsBack) -> tuple[SettingsBack, int, int]:
        """Leave out what would make an entity keep less than it does now, and count.

        Putting back an entity's old tier, or removing a rule, can hand the
        entity to a shorter rule set since (an integration rule of one day,
        say): the next nightly run would then delete history no confirmed
        change deleted. Those settings stay as they are now. Use that cannot
        be read now protects nothing here (the shortening would apply once it
        can be read); a dashboard or history helper reading for longer does.

        Returns the settings to put back, how many stay as they are, and how
        many of the change's entities keep less than the standard afterwards
        (a newer change, a rule, a setting left in place): their restored
        history older than that goes again with the nightly run.
        """
        rules = self._c.group_rules
        view = rules.settings()
        kept = 0
        # these wait for their notice again (_apply_settings): nothing goes unasked
        waits = _waited(back)
        retention: dict[str, list[Any]] = {}
        for entity_id, (old, new) in _pairs(back.get("retention")).items():
            if not is_tier(old):
                continue  # damaged: _apply_settings leaves it out too
            candidate = view.with_entities({entity_id: old}, {})
            # archived ones too: they would go at night
            if entity_id not in waits and any(
                await rules.async_shortened_split(candidate, {entity_id}, strict=True)
            ):
                kept += 1
                continue
            view = candidate
            retention[entity_id] = [old, new]
        group_rules: dict[str, list[Any]] = {}
        for key, (old, new) in _pairs(back.get("group_rules")).items():
            if old is not None and not is_rule_tier(old):
                continue  # damaged: _apply_settings leaves it out too
            candidate = view.with_rule(key, old)
            reached = self._members(key) - waits.keys()
            if any(
                await rules.async_shortened_split(candidate, reached, strict=True, confirms=reached)
            ):
                kept += 1
                continue
            view = candidate
            group_rules[key] = [old, new]
        excluded = back.get("excluded")
        if isinstance(excluded, dict):
            view = view.with_entities({}, {e: False for e, lifted in excluded.items() if lifted})
        tiers = await rules.async_enforced(view, strict=True)
        standard = self._c.standard_days()
        again = 0
        # a rule's entities too: an Undo of a rule per device or integration
        # leaves them to what is in force (the rule kept, a rule set since),
        # also of a rule changed again since (Undo leaves that one as it is)
        keys = set(_pairs(back.get("group_rules"))) | _names(back.get("rule_keys"))
        members = {e for key in keys for e in self._members(key)}
        for entity_id in _names(back.get("entities")) | members:
            if entity_id in view.excluded or self._waits_again(entity_id, waits, view):
                continue
            tier = view.retention.get(entity_id)
            if tier is None and entity_id not in view.optout:
                tier = tiers.get(entity_id)
            days = tier_days(tier)
            if entity_id in waits:  # its history was older than the standard
                again += (standard if days is None else days) < waits[entity_id][0]
            elif days is not None and days < standard:
                again += 1
        return {**back, "retention": retention, "group_rules": group_rules}, kept, again

    @staticmethod
    def _waits_again(entity_id: str, waits: Collection[str], view: Settings) -> bool:
        """Whether its notice comes back: unless a choice for this entity itself is in force."""
        return entity_id in waits and entity_id not in view.own()

    def _members(self, key: str) -> set[str]:
        """The entities a rule key names; none for a key a damaged note holds."""
        try:
            return set(self._c.group_rules.members(key))
        except HomeAssistantError:
            return set()

    def _apply_settings(self, back: SettingsBack) -> PutBack:
        """Put the settings back in memory, each only while it is still as the change left it.

        First in the Undo's tail and at a start after a cut: no step that may
        fail (the package file, the registry) comes before them, so the runs
        that would delete the restored rows again never meet the change's
        settings. A choice made meanwhile (a second browser, an action) stays.
        """
        data = self._c.store.data
        done: PutBack = {
            "statistics_on": [],
            "retention": {},
            "include": [],
            "group_rules": {},
            "event_retention": {},
            "statistics_limits": False,
        }
        statistics_on = _names(back.get("statistics_on"))
        done["statistics_on"] = sorted(statistics_on & set(data.stats_off))
        data.stats_off = sorted(set(data.stats_off) - statistics_on)
        self._c.unused.forget_sweeps(statistics_on)
        for entity_id, (old, new) in _pairs(back.get("retention")).items():
            if is_tier(old) and self._c.tier_of(entity_id) == new:
                self._c.retention.set_tier(entity_id, old, settle=False)
                done["retention"][entity_id] = old
        self._c.retention.settled()
        excluded = back.get("excluded") or {}
        if isinstance(excluded, dict):
            done["include"] = [e for e in data.excluded if excluded.get(e)]
            data.excluded = sorted(e for e in data.excluded if not excluded.get(e))
        for key, (old, new) in _pairs(back.get("group_rules")).items():
            valid = old is None or is_rule_tier(old)
            if valid and data.group_rules.get(key) == new:
                if old is None:
                    data.group_rules.pop(key, None)
                else:
                    data.group_rules[key] = old
                done["group_rules"][key] = old
                self._c.keep_longer.confirm(self._members(key))
        view, waits = self._c.group_rules.settings(), _waited(back)
        self._c.keep_longer.wait_again(
            {e: seen for e, seen in waits.items() if self._waits_again(e, waits, view)}
        )
        if done["group_rules"]:
            self._c.keep_longer.note()
        for event_type, (old, new) in _pairs(back.get("event_retention")).items():
            valid = old is None or (isinstance(old, int) and not isinstance(old, bool))
            if valid and data.event_retention.get(event_type) == new:
                if old is None:
                    data.event_retention.pop(event_type, None)
                else:
                    data.event_retention[event_type] = old
                done["event_retention"][event_type] = old
        if back.get("statistics_limits") and data.stats_limits_applied is not None:
            # the limits stay set but wait for the next confirmed run again
            data.stats_limits_applied = None
            done["statistics_limits"] = True
        self._c.store.schedule_save()
        self._c.invalidate_usage()
        return done

    async def _async_revert_rest(
        self,
        preview: Preview,
        back: SettingsBack,
        undo_id: str,
        result: Undone,
    ) -> PutBack:
        """What the change switched off or set, and the undone mark (under the lock).

        Returns the settings put back.
        """
        # again now: a rule set while the rows came back (no lock for one that
        # deletes nothing) would otherwise take over an entity put back
        try:
            back, _kept, _again = await self.async_without_shortening(back)
        except BaseException:
            # a stop meanwhile: the settings as checked before, not the change's
            self._apply_settings(back)
            raise
        done = self._apply_settings(back)
        if preview["enable"]:
            await self._c.async_enable_dead(preview["enable"])
        if done["statistics_on"]:
            # logged, and the package written (takes effect after a restart)
            await self._c.async_statistics_on(done["statistics_on"])
        await self._c.async_sync_package()
        self.mark_undone(undo_id, partly=bool(result.get("recreated") or result.get("changed")))
        return done

    def mark_undone(self, undo_id: str, *, partly: bool = False) -> None:
        """The activity says that a change was taken back."""
        entry = self.entry(undo_id)
        if entry is not None and not entry["details"].get("undone"):
            entry["details"]["undone"] = dt_util.utcnow().isoformat()
            if partly:
                # rows that stayed in the file (a statistic created anew): it is
                # no spare, it keeps its days like any other
                entry["details"]["partly"] = True
            # after a restart the history holds its own copy of the entry
            for logged in self._c.store.data.history:
                info = (logged.get("details") or {}).get("undo")
                if logged is not entry and isinstance(info, dict) and info.get("id") == undo_id:
                    logged["details"]["undone"] = entry["details"]["undone"]
            # the space is taken again: the running total should say so
            data = self._c.store.data
            data.freed_total = max(data.freed_total - int(entry.get("freed_bytes") or 0), 0)

    async def async_undo(self, undo_id: str) -> Undone:
        """Bring the rows of a cleanup back and revert what it switched off."""
        preview = await self.async_preview(undo_id)
        if "influx" in preview:
            return await self._c.influx.keep.async_undo(undo_id)
        if not preview["schema_ok"]:
            raise HomeAssistantError("undo_schema")
        if preview["free"] < preview["need"]:
            raise HomeAssistantError("undo_no_space")
        raise_if_busy(self._c.lock)
        path = undo.path_for(self._c.hass.config.config_dir, undo_id)
        result: Undone = {}

        def job(instance: Any) -> None:
            renames = [list(r) for r in self._c.store.data.renamed]
            found: undo.Restored = database.run_write(
                instance, lambda s: undo.restore(s, path, renames)
            )
            result["added"] = found["added"]
            result["skipped"] = found["skipped"]
            result["recreated"] = found["recreated"]
            undo.reset_caches(instance)

        async with self._c.lock:
            # a purge that outlasted its wait goes on in batches that re-queue
            # themselves with the old cut-off: rows put back now would be
            # deleted again (and rows not purged yet skipped as "already
            # there"). Undo waits for it, or refuses and changes nothing.
            if not await database.async_wait_idle(self._c.hass, UNDO_PURGE_WAIT):
                raise HomeAssistantError("undo_purge_running")
            self._c.set_busy("undo")
            # what the tail puts back goes into the note first: a stop that
            # cuts the restore off leaves rows back but the change's settings
            # on, and the next start would delete the rows again
            back, _kept, _again = await self.async_without_shortening(
                self.settings_back(self.entry(undo_id), float(preview.get("created") or 0))
            )
            await self._c.store.async_mark_running("undo", {"undo_id": undo_id, REVERTS_KEY: back})
            try:
                if preview.get("moved"):
                    entry = self.entry(undo_id)
                    result["added"] = await self._c.statistic_move.async_revert(entry)
                elif preview.get("rescued"):
                    header = await self._c.hass.async_add_executor_job(undo.describe, path)
                    taken = await self._c.rescue.async_revert(
                        header["spec"]["rescued"],
                        float(header["created"]),
                        self._details(undo_id),
                    )
                    result["removed"], result["changed"] = taken["removed"], taken["changed"]
                elif not await async_run_on_recorder(self._c.hass, job):  # pragma: no cover
                    raise HomeAssistantError("undo_unavailable")
            except Exception as err:
                # rows committed before the failure stay: said in the activity
                # (doing it again is safe, rows already back are skipped), and
                # the settings that would delete them again go back too
                try:
                    checked, _kept, _again = await self.async_without_shortening(back)
                except Exception:  # noqa: BLE001 - the settings as checked before, the failure below
                    _LOGGER.warning("Checking the settings again failed", exc_info=True)
                    checked = back
                except BaseException:
                    # a stop meanwhile: the settings as checked before, not the change's
                    self._apply_settings(back)
                    raise
                self._apply_settings(checked)
                try:
                    await self._c.async_sync_package()
                except OSError:
                    # the settings are back; the panel shows the file as not written
                    _LOGGER.warning("Writing the recorder package file failed", exc_info=True)
                self._c.store.data.running = None
                self._c.store.log(
                    "undo",
                    0,
                    {"undo_id": undo_id, "failed": str(err)[:200] or type(err).__name__},
                )
                await self._c.store.async_save()
                raise
            except BaseException:
                # cut by a stop: the restore may still commit; a run waiting for
                # the lock must not meet the change's settings (the note stays
                # for the next start, putting them back twice changes nothing)
                self._apply_settings(back)
                raise
            finally:
                self._c.influx.archive.rows_came_back()
                self._c.set_busy(None)
            # still under the lock: a reload meanwhile would close the store and
            # lose these, and its start would clear the statistics put back
            try:
                done = await self._async_revert_rest(preview, back, undo_id, result)
            except Exception as err:
                # the rows are back and the settings that would delete them
                # again too (first, in memory); doing it again finishes it
                self._c.store.data.running = None
                self._c.store.log(
                    "undo",
                    0,
                    {
                        "undo_id": undo_id,
                        **result,
                        "failed": str(err)[:200] or type(err).__name__,
                    },
                )
                await self._c.store.async_save()
                raise
            self._c.store.data.running = None
            self._c.store.log("undo", 0, {"undo_id": undo_id, **result})
            await self._c.store.async_save()
        self._c.schedule_reanalysis()
        self._c.invalidate("breakdown")
        await self._c.async_refresh()
        # what was put back, not what the preview offered: a choice made
        # meanwhile stayed
        return {**result, "enabled": preview["enable"], **done}

    async def async_settings_after_cut(self, back: SettingsBack) -> int:
        """At the start after an Undo a stop cut short: the change's settings back.

        The restore may have committed: with the change's settings still on,
        the start sweep, the hourly or the nightly run would delete the rows
        again without asking. Putting a setting back deletes nothing, so this
        is safe also when the restore did not commit; the entry is not marked
        undone (doing the Undo again brings back what is missing).

        Returns how many settings were put back (the activity names it).
        """
        checked, _kept, _again = await self.async_without_shortening(back)
        done = self._apply_settings(checked)
        try:
            await self._c.async_sync_package(automatic=True)
        except OSError:
            # the settings are back; the panel shows the file as not written
            _LOGGER.warning("Writing the recorder package file failed", exc_info=True)
        return (
            len(done["statistics_on"])
            + len(done["retention"])
            + len(done["include"])
            + len(done["group_rules"])
            + len(done["event_retention"])
            + int(bool(done["statistics_limits"]))
        )
