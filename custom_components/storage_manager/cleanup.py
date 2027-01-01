"""Cleanups: preview, safety chain, deletion and repack."""

from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from dataclasses import dataclass, field
import logging
import secrets
import time
from typing import TYPE_CHECKING, Any, TypedDict

from homeassistant.core import CoreState
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.hassio import is_hassio
from homeassistant.helpers.recorder import get_instance
from homeassistant.util import dt as dt_util

from . import backups as backup_mod
from . import database, disk, files, repack, safety, statistics_age, undo, unused_attributes
from .const import CONF_BACKUP_BEFORE_DELETE, CONF_BACKUP_ROTATION, CONF_TARGETED_BACKUP
from .dead import Dead
from .emergency import EventType
from .errors import raise_if_busy
from .recorder_tasks import tasks_available
from .targets import (
    ALL_CLEAN_TARGETS,
    DB_DELETE_TARGETS,
    LOG_IDS_MAX,
    Target,
)
from .targets import (
    chosen as _chosen,
)
from .targets import (
    needs_backup as _needs_backup,
)
from .unused_statistics import Unused

if TYPE_CHECKING:
    from .coordinator import StorageCoordinator
    from .influx_archive import Unproven

_LOGGER = logging.getLogger(__name__)

# how long a preview's selection can be confirmed
PLAN_MAX_AGE = 15 * 60


class AgeKept(TypedDict):
    """The old statistics a preview showed."""

    # the limits it was made with
    limits: list[Any]
    # statistic -> rows older than this go
    cutoffs: dict[str, float]


class Chosen(TypedDict, total=False):
    """What a preview showed, by target: a cleanup that confirms it deletes no more."""

    orphans: list[str]
    statistics: list[str]
    unused_statistics: list[str]
    dead: list[str]
    events: list[str]
    backups: list[str]
    files: list[str]
    statistics_age: AgeKept


class AgeDeleted(TypedDict):
    """What the limits for old statistics deleted."""

    rows: int
    statistics: int
    stats_months: int | None
    energy_months: int | None


class Deleted(TypedDict, total=False):
    """What went, for the activity. Undo reads what it switches on again from here."""

    # names, at most LOG_IDS_MAX
    backups: list[str]
    backups_count: int
    # places that did not answer: no backup was deleted
    backups_skipped: list[str]
    entities: list[str]
    statistics: list[str]
    older_than_days: int
    unused_statistics: list[str]
    # every one: Undo switches on what is named here
    statistics_off: list[str]
    dead: list[str]
    event_types: list[str]
    event_rows: int
    statistics_age: AgeDeleted
    unused_attribute_rows: int


class IdsPart(TypedDict):
    """Orphans, or statistics nobody records any more."""

    bytes: int
    items: list[str]


class UnusedPart(TypedDict):
    """Statistics nobody needs."""

    bytes: int
    items: list[Unused]
    # how many are switched off as well
    switch_off: int


class EventsPart(TypedDict):
    """Event types."""

    bytes: int
    rows: int
    items: list[EventType]


class DeadPart(TypedDict):
    """Dead entities."""

    bytes: int
    items: list[Dead]


class BackupCopy(TypedDict):
    """A copy the rotation deletes here."""

    name: str
    date: str
    bytes: int
    # with "only if stored elsewhere" off it may be the last copy
    only_here: bool


class BackupsPart(TypedDict):
    """Backups."""

    bytes: int
    items: list[BackupCopy]


class FileItem(TypedDict):
    """A file category."""

    name: str
    bytes: int
    paths: list[str]


class FilesPart(TypedDict):
    """Files."""

    bytes: int
    items: list[FileItem]


class PurgePart(TypedDict):
    """Outdated rows."""

    bytes: int
    rows: int
    archived: Unproven | None


class AttributesPart(TypedDict):
    """Attribute rows no state uses, as the last analysis measured them."""

    bytes: int
    rows: int


class RepackPart(TypedDict):
    """Making the file smaller."""

    bytes: int
    possible: bool
    # None: not SQLite
    plan: repack.Plan | None


class DockerPart(TypedDict):
    """What the Supervisor cleans up; nobody knows how much before."""

    bytes: None
    possible: bool


class Preview(TypedDict, total=False):
    """What a cleanup would do: a part for each target asked for, and the sum."""

    orphans: IdsPart
    statistics: IdsPart
    unused_statistics: UnusedPart
    events: EventsPart
    dead: DeadPart
    statistics_age: statistics_age.Summary
    backups: BackupsPart
    files: FilesPart
    purge: PurgePart
    unused_attributes: AttributesPart
    repack: RepackPart
    docker: DockerPart
    total: int
    # only when something in the database goes
    safety: safety.ChainPlan
    # confirms exactly this
    plan_id: str


class Cleaned(TypedDict):
    """How a cleanup went."""

    freed: int
    # what the disk says; more than the targets report, or less
    measured: int
    # target -> bytes
    results: dict[str, int]
    errors: list[str]
    blocked: safety.Blocked | None
    backup: safety.Copy | None
    undo: undo.Saved | None


class Shown(TypedDict):
    """The cleanup that runs now."""

    targets: list[str]
    since: str


class KeptFiles(TypedDict):
    """The file categories a person keeps."""

    kept: list[str]


@dataclass
class Selection:
    """What one cleanup deletes, chosen once.

    The preview, the targeted backup and the deletion all use the same
    selection, so the deletion never removes rows the backup did not save.
    """

    orphans: list[str] = field(default_factory=list)
    orphan_bytes: int = 0
    # per item, for the steps of the emergency path
    orphan_sizes: dict[str, int] = field(default_factory=dict)
    statistics: list[str] = field(default_factory=list)
    statistics_bytes: int = 0
    statistics_sizes: dict[str, int] = field(default_factory=dict)
    unused: list[Unused] = field(default_factory=list)
    dead: list[Dead] = field(default_factory=list)
    events: list[EventType] = field(default_factory=list)
    # the newest event when chosen: later events are neither saved nor deleted
    events_max_id: int | None = None
    age: statistics_age.Plan | None = None

    def ids(self) -> Chosen:
        """The chosen ids per target, as a preview keeps them."""
        return {
            "orphans": list(self.orphans),
            "statistics": list(self.statistics),
            "unused_statistics": [i["statistic_id"] for i in self.unused],
            "dead": [i["entity_id"] for i in self.dead],
            "events": [e["event_type"] for e in self.events],
        }


# what the emergency path deletes, one entity at a time and events in chunks
EMERGENCY_TARGETS = frozenset({Target.ORPHANS, Target.EVENTS})


def _freed(results: dict[str, int]) -> int:
    """What the steps freed, each byte once.

    Making the file smaller gives back what the database steps just deleted:
    the larger of the two counts, not their sum.
    """
    outside = sum(int(results.get(t) or 0) for t in ("files", "backups", "docker"))
    repacked = int(results.get("repack") or 0)
    return outside + max(sum(int(v or 0) for v in results.values()) - outside - repacked, repacked)


def _largest_step(sel: Selection) -> int:
    """Bytes of the largest single item (capped at a batch by the caller)."""
    sizes = [*sel.orphan_sizes.values()]
    sizes += [int(e.get("est_bytes") or 0) for e in sel.events]
    return max(sizes, default=0)


def _bound(planned: list[str] | None, valid: list[str]) -> list[str]:
    """Ids of a preview that are still valid; an empty preview stays empty."""
    allowed = set(valid)
    return [i for i in planned or [] if i in allowed]


def _bound_age(current: statistics_age.Plan, planned: AgeKept | None) -> statistics_age.Plan:
    """Old statistics as the preview showed them: its statistics, its cutoffs at most.

    Time moves the cutoffs on; rows that aged past the limit after the
    preview wait for the next run.
    """
    cutoffs = planned["cutoffs"] if planned else {}
    items: list[statistics_age.Item] = [
        {**i, "cutoff": min(float(i["cutoff"]), float(cutoffs[i["statistic_id"]]))}
        for i in current["items"]
        if i["statistic_id"] in cutoffs
    ]
    rows = current["rows"]
    kept = sum(int(i["rows"]) for i in items)
    share = kept / rows if rows else 0.0
    return {
        **current,
        "items": items,
        "rows": kept,
        "bytes": int(current["bytes"] * share),
    }


class CleanupService:
    """Runs the cleanups of one coordinator."""

    def __init__(self, coordinator: StorageCoordinator) -> None:
        """Initialize."""
        self._c = coordinator
        self.running: Shown | None = None
        self._plans: dict[str, tuple[float, frozenset[str], Chosen]] = {}

    async def async_select(
        self,
        targets: list[str],
        *,
        entity_ids: list[str] | None = None,
        statistic_ids: list[str] | None = None,
        event_types: list[str] | None = None,
        plan: Chosen | None = None,
    ) -> Selection:
        """Choose what the targets delete: from a preview's plan, else fresh.

        From a plan, only ids that are still valid stay: never more than
        the preview showed, never something that stopped being an orphan.
        """
        c = self._c
        sel = Selection()
        analysis = c.store.data.analysis or {}
        if {"orphans", "statistics"} & set(targets) and c.hass.state is not CoreState.running:
            # integrations still loading: their entities look deleted
            raise HomeAssistantError("orphans_not_ready")
        if "orphans" in targets:
            valid = c.orphans()["entities"]
            if plan is not None:
                sel.orphans = _bound(plan.get("orphans"), valid)
            else:
                sel.orphans = _chosen(entity_ids if "dead" not in targets else None, valid)
            entities = analysis.get("entities") or {}
            sel.orphan_sizes = {
                e: int(entities[e].get("est_state_bytes", entities[e].get("est_bytes", 0)))
                for e in sel.orphans
                if e in entities
            }
            sel.orphan_bytes = sum(sel.orphan_sizes.values())
        if "statistics" in targets:
            valid = c.orphans()["statistics"]
            sel.statistics = (
                _bound(plan.get("statistics"), valid)
                if plan is not None
                else _chosen(statistic_ids, valid)
            )
            if sel.statistics:
                # asked now: an analysis from before an import, or of an older
                # version of Storage Manager, does not know which were imported
                imported = await database.async_imported_statistics(c.hass, sel.statistics)
                sel.statistics = [s for s in sel.statistics if s not in imported]
            if sel.statistics:
                # the Energy dashboard or a statistics card still shows it (a
                # sensor that did not load, or one to move to its successor)
                usage = await c.async_usage(set(sel.statistics))
                sel.statistics = [
                    s for s in sel.statistics if not (usage.get(s) and usage[s].needs_statistics)
                ]
            known = analysis.get("statistics") or {}
            sel.statistics_sizes = {
                i: int((known.get(i) or {}).get("est_bytes") or 0) for i in sel.statistics
            }
            sel.statistics_bytes = sum(sel.statistics_sizes.values())
        if "unused_statistics" in targets:
            wanted = plan.get("unused_statistics") if plan is not None else statistic_ids
            sel.unused = (
                [] if plan is not None and not wanted else await c.async_unused_selection(wanted)
            )
        if "dead" in targets:
            sel.dead = await c.async_dead_selection(
                plan.get("dead") if plan is not None else entity_ids
            )
        if "events" in targets:
            wanted = plan.get("events") if plan is not None else event_types
            sel.events = [] if plan is not None and not wanted else c.events_selection(wanted)
            if sel.events:
                sel.events_max_id = await database.async_max_event_id(c.hass)
        if "statistics_age" in targets:
            sel.age = await c.async_statistics_age_current()
            if plan is not None:
                sel.age = _bound_age(sel.age, plan.get("statistics_age"))
        return sel

    def _keep_plan(self, targets: list[str], sel: Selection, extra: Chosen) -> str:
        now = time.monotonic()
        self._plans = {k: v for k, v in self._plans.items() if now - v[0] < PLAN_MAX_AGE}
        plan_id = secrets.token_hex(8)
        kept = sel.ids()
        kept.update(extra)
        if sel.age is not None:
            data = self._c.store.data
            kept["statistics_age"] = {
                "limits": [
                    data.stats_keep_months,
                    data.energy_stats_keep_months,
                    list(data.stats_forever),
                ],
                "cutoffs": {i["statistic_id"]: i["cutoff"] for i in sel.age["items"]},
            }
        self._plans[plan_id] = (now, frozenset(targets), kept)
        return plan_id

    def _take_plan(self, plan_id: str, targets: list[str]) -> Chosen:
        """The ids a preview showed, only for the targets it covered.

        It stays until it expires or a cleanup ran with it: a retry after a
        blocked safety chain (without the backup) still deletes only what the
        preview showed.
        """
        found = self._plans.get(plan_id)
        if found is None or time.monotonic() - found[0] >= PLAN_MAX_AGE:
            raise HomeAssistantError("plan_expired")
        if not set(targets) <= found[1]:
            raise HomeAssistantError("plan_targets")
        age = found[2].get("statistics_age")
        data = self._c.store.data
        if (
            "statistics_age" in targets
            and age is not None
            and age["limits"]
            != [
                data.stats_keep_months,
                data.energy_stats_keep_months,
                data.stats_forever,
            ]
        ):
            # the limits changed since the preview: what it showed no longer holds
            raise HomeAssistantError("plan_expired")
        return found[2]

    async def async_preview(
        self,
        targets: list[str],
        *,
        statistic_ids: list[str] | None = None,
        event_types: list[str] | None = None,
        entity_ids: list[str] | None = None,
    ) -> Preview:
        """What a cleanup would do, without doing it.

        The selection is kept under a plan id: confirming the preview with it
        deletes exactly what was shown, as far as it is still valid.
        """
        await self._c.async_refresh()
        data = self._c.data
        preview: Preview = {}
        sel = await self.async_select(
            targets, entity_ids=entity_ids, statistic_ids=statistic_ids, event_types=event_types
        )
        if "unused_statistics" in targets:
            items = sel.unused
            preview["unused_statistics"] = {
                "bytes": sum(i["bytes"] for i in items),
                "items": items,
                "switch_off": sum(1 for i in items if i["kind"] in ("noise", "time")),
            }
        if "events" in targets:
            preview["events"] = {
                "bytes": sum(int(e.get("est_bytes") or 0) for e in sel.events),
                "rows": sum(e["rows"] for e in sel.events),
                "items": sel.events,
            }
        if "dead" in targets:
            preview["dead"] = {"bytes": sum(i["bytes"] for i in sel.dead), "items": sel.dead}
        if sel.age is not None:
            preview["statistics_age"] = {
                "groups": sel.age["groups"],
                "rows": sel.age["rows"],
                "bytes": sel.age["bytes"],
            }
        extra: Chosen = {}
        if "backups" in targets:
            plan = [p for p in self._c.backup_plan() if p["action"] == "delete_local"]
            extra["backups"] = [p["backup_id"] for p in plan]
            preview["backups"] = {
                "bytes": sum(p["local_size"] for p in plan),
                "items": [
                    {
                        "name": p["name"],
                        "date": p["date"],
                        "bytes": p["local_size"],
                        "only_here": not p.get("remote_agents"),
                    }
                    for p in plan
                ],
            }
        if "files" in targets:
            hogs = files.recommended(data["files"]["hogs"] if data["files"] else [])
            extra["files"] = [h["key"] for h in hogs]
            preview["files"] = {
                "bytes": sum(h["size_bytes"] for h in hogs),
                "items": [
                    {"name": h["key"], "bytes": h["size_bytes"], "paths": h["paths"]} for h in hogs
                ],
            }
        if "orphans" in targets:
            preview["orphans"] = {"bytes": sel.orphan_bytes, "items": sel.orphans}
        if "statistics" in targets:
            preview["statistics"] = {"bytes": sel.statistics_bytes, "items": sel.statistics}
        if "purge" in targets:
            obsolete = (self._c.store.data.analysis or {}).get("obsolete") or {}
            preview["purge"] = {
                "bytes": int(obsolete.get("bytes") or 0),
                "rows": int(obsolete.get("states") or 0) + int(obsolete.get("events") or 0),
                "archived": self._c.influx.archive.unproven(),
            }
        if "unused_attributes" in targets:
            preview["unused_attributes"] = self._unused_attributes()
        if "repack" in targets:
            preview["repack"] = {
                "bytes": data["reclaimable"]["repack"],
                "possible": self._c.repack_possible(),
                "plan": data["database"].get("repack"),
            }
        if "docker" in targets:
            preview["docker"] = {"bytes": None, "possible": bool(data["is_hassio"])}
        # by the name of the target: the parts have only their bytes in common
        parts: Any = preview.copy()
        preview["total"] = sum(int(p.get("bytes") or 0) for p in parts.values())
        db_targets: list[str] = [t for t in DB_DELETE_TARGETS if t in targets]
        if db_targets:
            preview["safety"] = await self._c.async_safety_plan(
                delete_bytes=sum(int((parts.get(t) or {}).get("bytes") or 0) for t in db_targets),
                backup_needed=_needs_backup(
                    db_targets, purges_nightly=database.purges_nightly(self._c.hass)
                ),
                undo=self._c.undo.planned(
                    db_targets, purges_nightly=database.purges_nightly(self._c.hass)
                ),
            )
        preview["plan_id"] = self._keep_plan(targets, sel, extra)
        return preview

    async def async_clean(
        self,
        targets: list[str],
        *,
        hog_keys: list[str] | None = None,
        statistic_ids: list[str] | None = None,
        entity_ids: list[str] | None = None,
        skip_backup: bool = False,
        repack_method: str | None = None,
        convert: bool = True,
        event_types: list[str] | None = None,
        plan_id: str | None = None,
        emergency: bool = False,
        automatic: bool = False,
        seen_at: float | None = None,
    ) -> Cleaned:
        """Execute cleanup targets. Returns freed bytes per target.

        Order: what frees space without touching the database first, then
        the safety chain, then deletions in the database, then the repack.
        With ``plan_id`` (from the preview) only what the preview showed goes.

        ``emergency`` (the disk is nearly full): the database targets are
        deleted one entity, statistic or event type at a time, with a work
        space for the largest single step and without a backup or undo; the
        person confirmed that. Only below EMERGENCY_BELOW free space.

        ``automatic``: started by Storage Manager itself (the nightly backup
        thinning), marked so in the history.
        """
        unknown = set(targets) - set(ALL_CLEAN_TARGETS)
        if unknown:
            raise HomeAssistantError(f"Unknown cleanup targets: {', '.join(sorted(unknown))}")
        if emergency:
            if not set(targets) <= EMERGENCY_TARGETS:
                raise HomeAssistantError("emergency_targets")
            if not await database.async_frees_here(self._c.hass):
                # deleting on another machine (or disk) frees nothing here
                raise HomeAssistantError("emergency_server")
        plan = self._take_plan(plan_id, targets) if plan_id is not None else None
        # the entry unloads: stopped, not busy (the nightly run says interrupted)
        raise_if_busy(self._c.lock)
        async with self._c.lock, self._shown(targets):
            await self._c.async_refresh()
            before = self._c.data["disk"]["free"] if self._c.data else 0
            if emergency and (not self._c.last_update_success or before >= safety.EMERGENCY_BELOW):
                # fresh numbers only; with room enough the normal chain with backup applies
                raise HomeAssistantError("emergency_not_needed")
            results: dict[str, int] = {}
            errors: list[str] = []
            deleted: Deleted = {}
            blocked: safety.Blocked | None = None
            safety_result: safety.Chain | None = None
            undo_info: undo.Saved | None = None
            failure: Exception | None = None
            try:
                db_targets: list[str] = [t for t in DB_DELETE_TARGETS if t in targets]
                # chosen once: the backup and the deletion work on the same rows.
                # Chosen before anything goes: a selection that is refused (Home
                # Assistant still starting) must not come after deleted files
                sel = await self.async_select(
                    db_targets,
                    entity_ids=entity_ids,
                    statistic_ids=statistic_ids,
                    event_types=event_types,
                    plan=plan,
                )
                if "backups" in targets:
                    # an older backup may hold the last healthy database: know
                    # whether it is damaged before thinning (the hold reads the
                    # stored result; a fresh one is reused, see integrity_fresh)
                    self._c.set_busy("safety_integrity")
                    await safety.async_integrity(
                        self._c.hass, database.sqlite_path(self._c.hass), self._c.store
                    )
                await self._clean_outside_database(
                    targets, hog_keys, results, errors, plan, seen_at, deleted
                )
                if emergency:
                    # only event types that are no longer recorded
                    sel.events = [e for e in sel.events if e.get("excluded")]
                if db_targets or "repack" in targets:
                    try:
                        # a repack alone uses no table of the recorder
                        schema = await self._c.async_schema() if db_targets else None
                        if schema is not None and not schema["ok"]:
                            # a recorder schema this version does not know: no own SQL
                            raise safety.SafetyError(
                                "schema_unknown",
                                ", ".join(schema["missing"]) or schema.get("error", ""),
                            )
                        if db_targets:
                            estimate = self._delete_estimate(db_targets, sel)
                            nightly = database.purges_nightly(self._c.hass)
                            # no room for a backup or an undo file in an emergency
                            planned = (
                                self._c.undo.planned(db_targets, purges_nightly=nightly)
                                and not emergency
                            )
                            if (
                                not planned
                                and not emergency
                                and not skip_backup
                                and self._c.options[CONF_TARGETED_BACKUP]
                                and not self._c.options[CONF_BACKUP_BEFORE_DELETE]
                                and _needs_backup(db_targets, purges_nightly=nightly)
                            ):
                                # the rows cannot go into an undo file (outdated rows
                                # with the nightly purge off) and no full backup is
                                # wanted instead: stop, as when an undo file fails
                                raise safety.SafetyError("undo_failed", "purge")
                            safety_result = chain = await self._c.async_safety(
                                skip_backup=skip_backup or planned or emergency,
                                delete_bytes=(
                                    min(_largest_step(sel), safety.EMERGENCY_STEP_BYTES)
                                    if emergency
                                    else estimate
                                ),
                                backup_needed=_needs_backup(
                                    db_targets, purges_nightly=database.purges_nightly(self._c.hass)
                                ),
                                emergency=emergency,
                            )
                            if planned:
                                spec = self._c.undo.spec_for(db_targets, sel)
                                undo_info = await self._c.undo.async_protect(
                                    spec, estimate, skip_backup, chain
                                )
                        else:
                            await self._async_require_integrity()
                    except safety.SafetyError as err:
                        blocked = {"reason": err.reason, "detail": err.detail}
                if blocked is None and db_targets:
                    # with what a restart needs to keep Undo reachable
                    note: dict[str, Any] = {"targets": db_targets}
                    if undo_info:
                        note["undo"] = undo_info
                    if backup_now := (safety_result["backup"] if safety_result else None):
                        note["backup"] = backup_now["name"]
                    # the same dict the steps fill: what was switched off or
                    # disabled is saved with the note as it happens
                    note["deleted"] = deleted
                    await self._c.store.async_mark_running("cleanup", note)
                if blocked is None:
                    await self._clean_database(
                        db_targets, sel, results, deleted, steps=emergency, errors=errors
                    )
                    if "unused_statistics" in db_targets:
                        await self._clean_unused_statistics(sel, results, deleted, errors)
                    if "events" in db_targets:
                        if emergency and await self._free_now() < safety.EMERGENCY_MIN_FREE:
                            errors.append("stopped: too little free space for the next step")
                            sel.events = []
                        await self._clean_events(sel, results, deleted)
                    if "dead" in db_targets:
                        await self._clean_dead(sel, results, deleted, errors)
                    if "statistics_age" in db_targets:
                        await self._clean_statistics_age(results, deleted, sel.age)
                    if "unused_attributes" in db_targets:
                        await self._clean_unused_attributes(results, deleted)
                    if db_targets:
                        # a fresh sample for the effect chart and fresh sizes
                        self._c.schedule_reanalysis()
                    if "repack" in targets:
                        await self._clean_repack(repack_method, convert, results, errors)
            except Exception as err:  # noqa: BLE001 - logged with what was done, then raised
                # what was deleted until here, and the backup for undo, must
                # stay in the history
                failure = err
                if deleted or any(t in results for t in DB_DELETE_TARGETS):
                    # the sizes shown follow what went before the error
                    self._c.schedule_reanalysis()
            except BaseException as err:
                # cancelled (Home Assistant stops): no more awaiting, but the
                # entry with its Undo is written before the running note goes
                cut: dict[str, Any] = {"targets": targets, "results": results, "errors": errors}
                cut["failed"] = type(err).__name__
                if deleted:
                    cut["deleted"] = deleted
                if backup_cut := (safety_result["backup"] if safety_result else None):
                    cut["backup"] = backup_cut["name"]
                if undo_info and blocked is None:
                    cut["undo"] = undo_info
                self._c.store.data.running = None
                self._c.store.log("cleanup", _freed(results), cut)
                self._c.store.schedule_save()
                raise
            finally:
                self._c.set_busy(None)
                # the running note stays until the entry that replaces it is
                # logged below: on disk there is always one of them
                if plan_id is not None and blocked is None:
                    # used up: a second run would delete restored rows again
                    self._plans.pop(plan_id, None)

            backup_info = safety_result["backup"] if safety_result else None
            reported = _freed(results)
            details: dict[str, Any] = {"targets": targets, "results": results, "errors": errors}
            if failure is not None:
                details["failed"] = str(failure)[:200] or type(failure).__name__
            if emergency:
                details["emergency"] = True
            if automatic:
                details["automatic"] = True
            if deleted:
                details["deleted"] = deleted
            if backup_info:
                details["backup"] = backup_info["name"]
            if undo_info and blocked is None:
                details["undo"] = undo_info
            if blocked:
                details["blocked"] = blocked["reason"]
            # the Supervisor breakdown is cached for an hour; it changed now
            self._c.invalidate("breakdown")
            try:
                await self._c.async_refresh()
            except BaseException as err:
                # cut short here (an automation stopped, Home Assistant
                # stopping): what was deleted is logged with its Undo
                if reported or results or blocked or failure is not None:
                    self._c.store.data.running = None
                    self._c.store.log(
                        "cleanup",
                        reported,
                        {**details, "failed": str(err)[:200] or type(err).__name__},
                    )
                raise
            after = self._c.data["disk"]["free"] if self._c.data else before
            measured = max(after - before, 0)
            freed = max(measured, reported)
            if freed or results or blocked or failure is not None:
                # note cleared and entry logged together; one with an Undo or a
                # backup is written at once
                self._c.store.data.running = None
                self._c.store.log("cleanup", freed, details)
                self._c.async_set_updated_data(
                    {**self._c.data, "freed_total": self._c.store.data.freed_total}
                )
            elif self._c.store.data.running is not None:
                await self._c.store.async_clear_running()
            if failure is not None:
                raise failure
            return {
                "freed": freed,
                "measured": measured,
                "results": results,
                "errors": errors,
                "blocked": blocked,
                "backup": backup_info,
                "undo": undo_info if blocked is None else None,
            }

    @asynccontextmanager
    async def _shown(self, targets: list[str]) -> AsyncIterator[None]:
        """What runs since when: a panel opened or loaded again meanwhile shows its steps."""
        self.running = {"targets": list(targets), "since": dt_util.utcnow().isoformat()}
        try:
            yield
        finally:
            self.running = None
            self._c.notify()

    async def _free_now(self) -> int:
        """Free space on this disk right now (between the steps of the emergency path)."""
        usage = await self._c.hass.async_add_executor_job(
            disk.local_disk_usage, self._c.hass.config.config_dir
        )
        return int(usage["free"])

    def _delete_estimate(self, db_targets: list[str], sel: Selection) -> int:
        """Bytes the database targets are expected to delete."""
        total = sel.orphan_bytes + sel.statistics_bytes
        total += sum(int(i["bytes"]) for i in sel.unused) + sum(int(i["bytes"]) for i in sel.dead)
        total += sum(int(e.get("est_bytes") or 0) for e in sel.events)
        if sel.age is not None:
            total += int(sel.age["bytes"])
        if "purge" in db_targets:
            obsolete = (self._c.store.data.analysis or {}).get("obsolete") or {}
            total += int(obsolete.get("bytes") or 0)
        if "unused_attributes" in db_targets:
            total += self._unused_attributes()["bytes"]
        return total

    def _unused_attributes(self) -> AttributesPart:
        """Attribute rows no state uses, as the last analysis measured them."""
        totals = (self._c.store.data.analysis or {}).get("totals") or {}
        return {
            "bytes": int(totals.get("loose_attribute_bytes") or 0),
            "rows": int(totals.get("loose_attribute_rows") or 0),
        }

    async def async_keep_files(self, key: str, keep: bool) -> KeptFiles:
        """Keep a file category (a cache wanted offline, say): not recommended, not
        counted as reclaimable and not deleted until the person lets it go again."""
        if key not in files.KEEPABLE:
            raise HomeAssistantError(f"Cannot keep {key}")
        kept = set(self._c.store.data.kept_files)
        (kept.add if keep else kept.discard)(key)
        self._c.store.data.kept_files = sorted(kept)
        self._c.store.schedule_save()
        await self._c.async_refresh()
        return {"kept": self._c.store.data.kept_files}

    async def _clean_outside_database(
        self,
        targets: list[str],
        hog_keys: list[str] | None,
        results: dict[str, int],
        errors: list[str],
        plan: Chosen | None = None,
        seen_at: float | None = None,
        deleted: Deleted | None = None,
    ) -> None:
        deleted = {} if deleted is None else deleted
        if "backups" in targets and not self._c.options.get(CONF_BACKUP_ROTATION):
            # thinning is switched off in the options: also an action asking
            # for it directly deletes no backup
            errors.append("backup rotation is off")
            results["backups"] = 0
        elif "backups" in targets:
            self._c.set_busy("backups")
            # a fresh list: a copy elsewhere may have gone since the last poll
            fresh = await backup_mod.async_list(self._c.hass)
            if fresh is not None and fresh["agent_errors"]:
                # a location did not answer: whether a copy is there is unknown
                errors.append(
                    "backup rotation skipped, not every backup location answered: "
                    + ", ".join(fresh["agent_errors"])
                )
                deleted["backups_skipped"] = fresh["agent_errors"]
                results["backups"] = 0
            else:
                rotation = self._c.backup_plan(fresh) if fresh is not None else []
                if plan is not None:
                    # only copies the preview listed; a backup that arrived since waits
                    shown = set(plan.get("backups") or [])
                    rotation = [p for p in rotation if p["backup_id"] in shown]
                gone: list[str] = []
                freed, errs = await backup_mod.async_apply_rotation(
                    self._c.hass, rotation, gone, is_kept=self._c.is_backup_kept
                )
                if gone:
                    deleted["backups"] = gone[:LOG_IDS_MAX]
                    deleted["backups_count"] = len(gone)
                results["backups"] = freed
                errors += errs
            self._c.invalidate("backups", "breakdown")
        if "files" in targets:
            self._c.set_busy("files")
            scan = self._c.data["files"] if self._c.data else None
            keys = hog_keys or [h["key"] for h in files.recommended(scan["hogs"] if scan else [])]
            if plan is not None:
                shown_keys = set(plan.get("files") or [])
                keys = [k for k in keys if k in shown_keys]
            # the scan the person saw (the panel sends its time): a file
            # changed after it stays, also when a newer scan came meanwhile
            seen = scan["scanned_at"] if scan else None
            if seen_at is not None:
                seen = min(seen_at, seen) if seen is not None else seen_at
            freed = 0
            for key in keys:
                if key not in files.HOGS_BY_KEY:
                    errors.append(f"unknown file category {key}")
                    continue
                # as it is now: also when it was named, or kept after the preview
                if key in self._c.store.data.kept_files:
                    errors.append(f"file category kept: {key}")
                    continue
                freed += await files.async_clean_hog(self._c.hass, key, seen_at=seen)
            results["files"] = freed
            self._c.invalidate("files", "breakdown")
        if "docker" in targets:
            if not is_hassio(self._c.hass):
                errors.append("docker cleanup needs the Supervisor")
            else:
                self._c.set_busy("docker")
                await disk.async_supervisor_repair(self._c.hass)
                results["docker"] = 0
                self._c.invalidate("breakdown")

    async def _async_require_integrity(self) -> None:
        """A repack alone needs no backup, but never runs on a damaged file."""
        self._c.set_busy("safety_integrity")
        result = await safety.async_integrity(
            self._c.hass, database.sqlite_path(self._c.hass), self._c.store
        )
        if result["result"] == safety.RESULT_CORRUPT:
            raise safety.SafetyError("corrupt", "; ".join(result.get("details") or []))
        if result["result"] == safety.RESULT_ERROR:
            # a repack rewrites the whole file: not after a check that could not run
            raise safety.SafetyError("integrity_error", "; ".join(result.get("details") or []))

    async def _clean_database(
        self,
        db_targets: list[str],
        sel: Selection,
        results: dict[str, int],
        deleted: Deleted,
        *,
        steps: bool = False,
        errors: list[str] | None = None,
    ) -> None:
        if "orphans" in db_targets:
            self._c.set_busy("orphans")
            if steps:
                # one entity at a time, the free space read before each: a
                # step needs only its own room, and none starts below the floor
                done: list[str] = []
                for entity_id in sel.orphans:
                    self._c.set_busy(f"orphans:{len(done) * 100 // len(sel.orphans)}")
                    if await self._free_now() < safety.EMERGENCY_MIN_FREE:
                        if errors is not None:
                            errors.append("stopped: too little free space for the next step")
                        break
                    left = await database.async_purge_entities(self._c.hass, [entity_id], 0)
                    await database.async_wait_idle(self._c.hass)
                    done.append(entity_id)
                    if left:
                        # the recorder goes on by itself; the next step waits
                        # for room it does not have yet
                        self._note_purge_left(errors, left)
                        break
                results["orphans"] = sum(sel.orphan_sizes.get(e, 0) for e in done)
                deleted["entities"] = done[:LOG_IDS_MAX]
                self._c.drop_from_analysis(done)
                if len(done) < len(sel.orphans):
                    # what is left must not be deleted by the event step either
                    sel.events = []
            else:
                left = await database.async_purge_entities(self._c.hass, sel.orphans, 0)
                if left:
                    self._note_purge_left(errors, left)
                results["orphans"] = sel.orphan_bytes
                deleted["entities"] = sel.orphans[:LOG_IDS_MAX]
                self._c.drop_from_analysis(sel.orphans)
        if "statistics" in db_targets:
            self._c.set_busy("statistics")
            await database.async_clear_statistics(self._c.hass, sel.statistics)
            results["statistics"] = sel.statistics_bytes
            deleted["statistics"] = sel.statistics[:LOG_IDS_MAX]
            known = (self._c.store.data.analysis or {}).get("statistics") or {}
            for sid in sel.statistics:
                known.pop(sid, None)
            self._c.store.analysis_changed()
        if "purge" in db_targets:
            self._c.set_busy("purge")
            obsolete = (self._c.store.data.analysis or {}).get("obsolete") or {}
            await database.async_purge(self._c.hass)
            await database.async_wait_idle(self._c.hass)
            results["purge"] = int(obsolete.get("bytes") or 0)
            deleted["older_than_days"] = get_instance(self._c.hass).keep_days
            if self._c.store.data.analysis is not None:
                self._c.store.data.analysis["obsolete"] = {
                    **obsolete,
                    "states": 0,
                    "events": 0,
                    "bytes": 0,
                }
                self._c.store.analysis_changed()

    async def _clean_unused_statistics(
        self,
        sel: Selection,
        results: dict[str, int],
        deleted: Deleted,
        errors: list[str],
    ) -> None:
        self._c.set_busy("unused_statistics")
        items = sel.unused
        switch_off = [i["statistic_id"] for i in items if i["kind"] in ("noise", "time")]
        if switch_off:
            data = self._c.store.data
            data.stats_off = sorted({*data.stats_off, *switch_off})
            # they compile until the restart: the sweep clears those hours, no older ones
            data.stats_off_sweep.update(dict.fromkeys(switch_off, time.time()))
            # in the entry at once: Undo after a cut-short run switches them on again.
            # Every one, not a shortened list: Undo switches on what is named here,
            # and the sweep would clear the restored rows of the rest
            deleted["statistics_off"] = list(switch_off)
            # on disk now, not in ten seconds: a crash meanwhile would lose it
            await self._c.store.async_flush()
            if not await self._c.async_sync_package():  # pragma: no cover - checked above
                errors.append("packages_missing")
        ids = [i["statistic_id"] for i in items]
        await database.async_clear_statistics(self._c.hass, ids)
        await database.async_wait_idle(self._c.hass)
        results["unused_statistics"] = sum(i["bytes"] for i in items)
        deleted["unused_statistics"] = ids[:LOG_IDS_MAX]
        if switch_off:
            deleted["statistics_off"] = list(switch_off)
        stats = (self._c.store.data.analysis or {}).get("statistics") or {}
        for sid in ids:
            stats.pop(sid, None)
        self._c.store.analysis_changed()

    @staticmethod
    def _note_purge_left(errors: list[str] | None, left: int) -> None:
        """The purge outlasted the wait: say so instead of looking done."""
        if errors is not None:
            errors.append(f"purge still running: {left} rows left")

    async def _clean_dead(
        self,
        sel: Selection,
        results: dict[str, int],
        deleted: Deleted,
        errors: list[str] | None = None,
    ) -> None:
        """Disable dead entities, then delete their history and statistics."""
        self._c.set_busy("dead")
        items = sel.dead
        ids = [i["entity_id"] for i in items]
        self._c.disable_entities(ids)
        # in the entry at once: Undo after a cut-short run enables them again
        deleted["dead"] = ids
        await self._c.store.async_flush()  # on disk before anything is deleted
        if left := await database.async_purge_entities(self._c.hass, ids, 0):
            self._note_purge_left(errors, left)
        await database.async_clear_statistics(self._c.hass, ids)
        await database.async_wait_idle(self._c.hass)
        results["dead"] = sum(i["bytes"] for i in items)
        deleted["dead"] = ids
        self._c.drop_from_analysis(ids)  # marks the analysis changed
        stats = (self._c.store.data.analysis or {}).get("statistics") or {}
        for entity_id in ids:
            stats.pop(entity_id, None)

    async def _clean_events(
        self,
        sel: Selection,
        results: dict[str, int],
        deleted: Deleted,
    ) -> None:
        items = sel.events
        if not items:
            results["events"] = 0
            return
        self._c.set_busy("events")
        types = [e["event_type"] for e in items]
        rows = await database.async_delete_events(self._c.hass, types, max_id=sel.events_max_id)
        results["events"] = sum(int(e.get("est_bytes") or 0) for e in items) if rows else 0
        deleted["event_types"] = types
        deleted["event_rows"] = rows
        analysis = self._c.store.data.analysis
        if analysis is not None:
            analysis["events"] = [
                e for e in analysis.get("events") or [] if e["event_type"] not in set(types)
            ]
            self._c.store.analysis_changed()

    async def _clean_statistics_age(
        self,
        results: dict[str, int],
        deleted: Deleted,
        plan: statistics_age.Plan | None = None,
    ) -> None:
        self._c.set_busy("statistics_age")
        # the plan the targeted backup was written for, so both use the same cutoffs
        plan = plan if plan is not None else await self._c.async_statistics_age_current()
        rows = await self._c.async_delete_old_statistics(plan)
        data = self._c.store.data
        if data.stats_keep_months or data.energy_stats_keep_months:
            data.stats_limits_applied = [data.stats_keep_months, data.energy_stats_keep_months]
            data.stats_waiting = []  # what is left past the limits is found the next night
            self._c.store.schedule_save()
        results["statistics_age"] = plan["bytes"] if rows else 0
        deleted["statistics_age"] = {
            "rows": rows,
            "statistics": len(plan["items"]),
            "stats_months": data.stats_keep_months,
            "energy_months": data.energy_stats_keep_months,
        }

    async def _clean_unused_attributes(self, results: dict[str, int], deleted: Deleted) -> None:
        """Delete attribute rows no state uses; which ones is decided while deleting."""
        self._c.set_busy("unused_attributes")
        known = self._unused_attributes()
        # the analysis measured what such a row takes in the file; without it
        # (none yet) the length of the attributes counts
        per_row = known["bytes"] / known["rows"] if known["rows"] else 0

        def on_chunk(done: dict[str, int], share: float) -> None:
            # after every chunk: a later one that fails leaves the right numbers
            results["unused_attributes"] = (
                int(done["rows"] * per_row) if per_row else done["length"]
            )
            deleted["unused_attribute_rows"] = done["rows"]
            left = 0 if share >= 1 else max(known["rows"] - done["rows"], 0)
            if totals := (self._c.store.data.analysis or {}).get("totals"):
                totals["loose_attribute_rows"] = left
                totals["loose_attribute_bytes"] = int(left * per_row)
                self._c.store.analysis_changed()
            self._c.set_busy(f"unused_attributes:{int(share * 100)}")

        await unused_attributes.async_delete_unused(self._c.hass, on_chunk=on_chunk)

    async def _clean_repack(
        self,
        method: str | None,
        convert: bool,
        results: dict[str, int],
        errors: list[str],
    ) -> None:
        await self._c.async_refresh()  # free space and free pages after the deletions
        size_before = self._c.data["database"]["size"] or 0
        path = database.sqlite_path(self._c.hass)
        plan = self._c.data["database"].get("repack")
        if path is None or plan is None or not tasks_available():
            if not self._c.repack_possible():
                errors.append("not enough free space for repack")
                return
            self._c.set_busy("repack")
            await database.async_repack(self._c.hass)
            await database.async_wait_idle(self._c.hass)
        else:
            method = method or plan["method"]
            option = plan["options"].get(method or "") if method else None
            if option is None or not option["possible"]:
                errors.append("not enough free space for repack")
                return
            self._c.set_busy("repack")
            await repack.async_repack(
                self._c.hass,
                path,
                method=str(method),
                convert=convert and not plan["incremental_ready"],
                on_progress=self._repack_progress,
            )
        size_after = await database.async_database_size(self._c.hass, self._c.store.data.analysis)
        results["repack"] = max(size_before - (size_after or size_before), 0)
        if self._c.store.data.analysis is not None:
            self._c.store.data.analysis["freelist_bytes"] = 0
            self._c.store.analysis_changed()
        # new size sample for the effect chart and fresh sizes per entity
        self._c.schedule_reanalysis()

    def _repack_progress(self, share: float) -> None:
        self._c.busy = f"repack:{round(share * 100)}"
        self._c.notify()
