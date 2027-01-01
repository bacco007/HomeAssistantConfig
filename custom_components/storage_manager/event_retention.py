"""Retention per event type.

Home Assistant keeps every event type as long as the standard. A rule here
keeps one type shorter (7, 3 or 1 day). Setting or shortening a rule deletes
what it no longer keeps right away, after a preview and the safety chain
(saved first, Undo in the activity); when the chain stops, the rule is not
set. After that the nightly maintenance deletes what becomes older, in
chunks on the recorder thread like the event cleanup. Nothing runs while the
last integrity check found the database damaged. Each run that deleted rows
is written to the history.
"""

from __future__ import annotations

from collections.abc import Callable
import logging
import time
from typing import TYPE_CHECKING, Any, NotRequired, TypedDict

from homeassistant.exceptions import HomeAssistantError

from . import database, safety, undo
from .const import CONF_TARGETED_BACKUP
from .errors import raise_if_busy
from .store import is_damaged

if TYPE_CHECKING:
    from .coordinator import StorageCoordinator

_LOGGER = logging.getLogger(__name__)

EVENT_RETENTION_DAYS = (1, 3, 7)


class EventRule(TypedDict):
    """A rule for one event type: what setting it deletes now, and how that went."""

    event_type: str
    # None: as long as everything else
    days: int | None
    rows: int
    # an estimate
    bytes: int
    # None: nothing to delete
    safety: safety.ChainPlan | None
    # once it is set (or not: then "blocked" says why)
    blocked: NotRequired[safety.Blocked | None]
    undo: NotRequired[undo.Saved | None]
    # all the rules there are now
    event_retention: NotRequired[dict[str, int]]


class _Deleted(TypedDict):
    """How deleting at once went."""

    blocked: safety.Blocked | None
    rows: int
    undo: undo.Saved | None
    backup: safety.Copy | None


class EventRetention:
    """Rules per event type and the nightly run that enforces them."""

    def __init__(self, coordinator: StorageCoordinator) -> None:
        """Keep the coordinator: hass, store and the lock come from it."""
        self._c = coordinator

    def rules(self) -> dict[str, int]:
        """Event type -> days kept."""
        return dict(self._c.store.data.event_retention)

    def _validate(self, event_type: str, days: int | None) -> None:
        if event_type in database.PROTECTED_EVENT_TYPES:
            raise HomeAssistantError(f"{event_type} cannot have its own retention")
        if days is not None and days not in EVENT_RETENTION_DAYS:
            raise HomeAssistantError(f"Unknown retention {days}")

    def _shorter(self, event_type: str, days: int | None) -> bool:
        previous = self._c.store.data.event_retention.get(event_type)
        return days is not None and (previous is None or days < previous)

    async def async_preview(self, event_type: str, days: int | None) -> EventRule:
        """What setting the rule deletes now: rows, an estimate of bytes, the safety chain."""
        self._validate(event_type, days)
        rows = 0
        if self._shorter(event_type, days):
            before = time.time() - int(days or 0) * 86400
            rows = await database.async_count_events(self._c.hass, event_type, before)
        per_row = 0.0
        for item in (self._c.store.data.analysis or {}).get("events") or []:
            if item.get("event_type") == event_type and item.get("rows"):
                per_row = float(item.get("est_bytes") or 0) / float(item["rows"])
        estimate = int(rows * per_row)
        return {
            "event_type": event_type,
            "days": days,
            "rows": rows,
            "bytes": estimate,
            "safety": (
                await self._c.async_safety_plan(
                    delete_bytes=estimate,
                    undo=undo.AVAILABLE and bool(self._c.options[CONF_TARGETED_BACKUP]),
                )
                if rows
                else None
            ),
        }

    async def async_set(
        self, event_type: str, days: int | None, *, dry_run: bool = False
    ) -> EventRule:
        """Set or remove the rule of one event type; written to the history."""
        preview = await self.async_preview(event_type, days)
        if dry_run:
            return preview
        rules = self._c.store.data.event_retention
        previous = rules.get(event_type)

        def save() -> None:
            if days is None:
                rules.pop(event_type, None)
            else:
                rules[event_type] = days
            self._c.store.schedule_save()

        details: dict[str, Any] = {"event_type": event_type, "days": days, "previous": previous}
        if not preview["rows"]:
            save()
            if previous != days:
                self._c.store.log("event_retention", 0, {**details, "rows": 0})
            return {**preview, "blocked": None, "undo": None, "event_retention": self.rules()}
        purge = await self._async_delete_now(
            event_type, int(days or 0), preview["bytes"], save, details
        )
        if purge["blocked"]:
            return {**preview, "blocked": purge["blocked"], "event_retention": self.rules()}
        self._c.schedule_reanalysis()
        return {
            **preview,
            "blocked": None,
            "undo": purge["undo"],
            "event_retention": self.rules(),
        }

    async def _blocked(self) -> safety.Blocked | None:
        """Why the own SQL must not run now: a damaged database or an unknown schema."""
        if is_damaged(self._c.store.data.integrity):
            return {"reason": "corrupt", "detail": ""}
        if not (await self._c.async_schema())["ok"]:
            return {"reason": "schema_unknown", "detail": ""}
        return None

    async def _async_delete_now(
        self,
        event_type: str,
        days: int,
        estimate: int,
        save: Callable[[], None],
        details: dict[str, Any],
    ) -> _Deleted:
        """Delete what a new rule no longer keeps, after the safety chain.

        One lock from the chain to the end; the rule is saved only once the
        chain passed. The activity gets the entry also when the deletion fails,
        and a restart in the middle keeps the Undo (it is in the running note).
        """
        raise_if_busy(self._c.lock)
        result: _Deleted = {
            "blocked": await self._blocked(),
            "rows": 0,
            "undo": None,
            "backup": None,
        }
        if result["blocked"]:
            return result
        before = time.time() - days * 86400
        async with self._c.lock:
            try:
                max_id = await database.async_max_event_id(self._c.hass)
                planned = undo.AVAILABLE and bool(self._c.options[CONF_TARGETED_BACKUP])
                chain = await self._c.async_safety(skip_backup=planned, delete_bytes=estimate)
                if planned:
                    spec = undo.Spec(
                        event_types=[event_type], events_max_id=max_id, events_before=before
                    )
                    result["undo"] = await self._c.undo.async_protect(spec, estimate, False, chain)
                result["backup"] = chain["backup"]
            except safety.SafetyError as err:
                result["blocked"] = {"reason": err.reason, "detail": err.detail}
                return result
            finally:
                self._c.set_busy(None)
            save()
            info = dict(details)
            if result["undo"]:
                info["undo"] = result["undo"]
                info["revert"] = {
                    "event_retention": {event_type: [details["previous"], details["days"]]}
                }
            if result["backup"]:
                info["backup"] = result["backup"]["name"]
            await self._c.store.async_mark_running("event_retention", info)
            failure: BaseException | None = None
            try:
                result["rows"] = await database.async_delete_events(
                    self._c.hass, [event_type], max_id=max_id, before=before
                )
            except BaseException as err:
                failure = err
                raise
            finally:
                info["rows"] = result["rows"]
                if failure is not None:
                    info["failed"] = str(failure)[:200] or type(failure).__name__
                # note cleared and entry logged together (one with an Undo at once)
                self._c.store.data.running = None
                self._c.store.log("event_retention", estimate, info)
        return result

    async def async_run(self) -> int:
        """Delete events older than their rule; the rows deleted."""
        rules = self._c.store.data.event_retention
        if not rules:
            return 0
        if blocked := await self._blocked():
            _LOGGER.warning("Event retention skipped: %s", blocked["reason"])
            return 0
        rows = 0
        details: dict[str, Any] = {}
        async with self._c.lock:
            # the rules as they are once it is this run's turn: one removed or
            # made longer while it waited holds
            rules = self._c.store.data.event_retention
            if not rules:
                return 0
            by_days: dict[int, list[str]] = {}
            for event_type, days in rules.items():
                by_days.setdefault(days, []).append(event_type)
            now = time.time()

            def write(failed: dict[str, Any]) -> None:
                if rows or failed:
                    told = {"rows": rows, "by_days": details, **failed}
                    self._c.store.log("event_retention_run", 0, told)

            async with self._c.store.async_scheduled(
                "event_retention", {"types": len(rules)}, write
            ):
                for days, types in sorted(by_days.items()):
                    deleted = await database.async_delete_events(
                        self._c.hass, sorted(types), before=now - days * 86400
                    )
                    rows += deleted
                    if deleted:
                        details[str(days)] = sorted(types)
        if rows:
            self._c.schedule_reanalysis()
        return rows
