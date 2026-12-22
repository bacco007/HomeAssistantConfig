"""Disabled private warning attempts. No transport, registration, or automatic retries.

A future fixed-entry caller must supply every completed, policy-qualified snapshot,
including gaps, and a current recipient binding derived from real HA identities.
A bounded journal deliberately holds new identities rather than evicting their replay
fences. This is not a delivery guarantee or a source of official warning status.
"""

from __future__ import annotations

import asyncio
import hashlib
import hmac
import json
import logging
import math
import os
import re
import secrets
from collections.abc import Callable
from contextlib import suppress
from dataclasses import dataclass, replace
from enum import StrEnum
from functools import partial
from pathlib import Path
from stat import S_IMODE, S_ISREG
from time import monotonic
from typing import BinaryIO, cast
from weakref import WeakValueDictionary

# Core ships the untyped package; the isolated hook does not flag that import.
from atomicwrites import AtomicWriter  # type: ignore[import-untyped,unused-ignore]
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.storage import STORAGE_DIR
from homeassistant.util.hass_dict import HassKey

from .const import DOMAIN

_VERSION = 3
_MAX_INCIDENTS = 128
_MAX_ATTEMPTS_PER_REVISION = 16
_MAX_BYTES = 1024 * 1024
_MAX_SEQUENCE = (1 << 53) - 1
_HANDLE_TTL = 300
_HEX = re.compile(r"[0-9a-f]{64}")
_OWNERS: HassKey[dict[str, Attempts]] = HassKey("abcemergency.attempts.owners")
_REMOVALS: HassKey[dict[str, asyncio.Task[None]]] = HassKey("abcemergency.attempts.removals")
_RETIRED: HassKey[WeakValueDictionary[str, ConfigEntry]] = HassKey("abcemergency.attempts.retired")
_LOGGER = logging.getLogger(__name__)


class AttemptsUnavailable(Exception):
    """The private journal cannot safely be opened or removed."""


class Outcome(StrEnum):
    """Local handoff result; even a successful handoff is not delivery."""

    UNKNOWN = "unknown"
    HANDED_OFF = "handed_off"
    FAILED = "failed"


@dataclass(frozen=True, repr=False)
class Warning:
    """Qualified material fields of an individually eligible warning.

    Source time is a positive comparable integer within the issuer/feed identity.
    The provider must supply canonical, nonempty single-line material, including
    a verified actionable link. This module checks shape, not meaning or origin.
    A material change must carry a strictly newer source time.
    ``instructions`` is None only when the qualified search response has none. The
    warning page can still have some, so a consumer must link there and must never
    say that no action is needed. None is material, not a wildcard (#304).
    Tier ``untiered`` means the source published no tier label at all, as for
    Bureau of Meteorology warnings. It is not a lower tier and says nothing about
    urgency. ``headline`` is then required, because it alone can show a change of
    warning class. It must be None for every tiered warning.
    """

    issuer: str
    feed: str
    source_id: str
    source_time: int
    tier: str
    relation: str
    instructions: str | None
    affected_area: str
    action_link: str
    headline: str | None = None


@dataclass(frozen=True, repr=False)
class Snapshot:
    """Complete, eligible fixed-entry observations; None means hold, not a clear.

    The caller supplies a fixed-entry eligibility generation and a deadline in
    the same monotonic clock as the backend. It must invalidate the provider
    synchronously on any unavailable, stale, or unqualified source or policy change.
    """

    generation: str
    valid_until: float
    warnings: tuple[Warning, ...]
    # A fixed binding also requires the exact poll captured during qualification.
    # Never persist it or mix it into the durable recipient/revision generation.
    publication: object | None = None


@dataclass(frozen=True, repr=False)
class Outstanding:
    """Private list row for the authenticated, explicitly bound recipient only."""

    incident_key: str
    revision: int
    outcome: Outcome
    handle: str


@dataclass(frozen=True, repr=False)
class _Record:
    generation: str
    outcome: Outcome


@dataclass(frozen=True, repr=False)
class _Revision:
    material: str
    source_time: int
    number: int
    attempts: dict[str, _Record]
    seen: frozenset[str]
    source: str | None  # Absent only while reading a v1 journal.


@dataclass(frozen=True, repr=False)
class _State:
    key: str
    revisions: dict[str, _Revision]

    def digest(self, label: str, *values: str) -> str:
        data = json.dumps((label, *values), ensure_ascii=True, separators=(",", ":"))
        return hmac.new(bytes.fromhex(self.key), data.encode(), "sha256").hexdigest()


@dataclass(frozen=True, repr=False)
class _Handle:
    incident: str
    revision: int
    attempt: str
    principal: str
    generation: str
    expires: float


def _row(value: object, *keys: str) -> dict[str, object]:
    if not isinstance(value, dict) or set(value) != set(keys):
        raise ValueError
    return cast(dict[str, object], value)


def _hex(value: object) -> str:
    if not isinstance(value, str) or not _HEX.fullmatch(value):
        raise ValueError
    return value


def _index(value: object, maximum: int) -> dict[str, object]:
    if not isinstance(value, dict) or len(value) > maximum:
        raise ValueError
    return {_hex(key): item for key, item in value.items()}


def _number(value: object) -> int:
    if type(value) is not int or not 0 < value <= _MAX_SEQUENCE:
        raise ValueError
    return value


def _unique_pairs(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError
    return result


def _decode(value: object) -> _State:
    root = _row(value, "version", "key", "revisions")
    version = _number(root["version"])
    if version not in (1, 2, _VERSION):
        raise ValueError
    revisions: dict[str, _Revision] = {}
    sources: set[str] = set()
    extra = () if version == 1 else ("source",)
    for incident, item in _index(root["revisions"], _MAX_INCIDENTS).items():
        revision = _row(item, "material", "source_time", "number", "attempts", "seen", *extra)
        source = None if version == 1 else _hex(revision["source"])
        if source is not None:
            if source in sources:
                raise ValueError
            sources.add(source)
        records: dict[str, _Record] = {}
        for scope, record in _index(revision["attempts"], _MAX_ATTEMPTS_PER_REVISION).items():
            fields = _row(record, "generation", "outcome")
            outcome = fields["outcome"]
            if not isinstance(outcome, str):
                raise ValueError
            records[scope] = _Record(_hex(fields["generation"]), Outcome(outcome))
        seen = revision["seen"]
        if not isinstance(seen, list) or len(seen) > len(records):
            raise ValueError
        seen_keys = frozenset(_hex(key) for key in seen)
        if len(seen_keys) != len(seen):
            raise ValueError
        number = _number(revision["number"])
        source_time = _number(revision["source_time"])
        if number > source_time:
            raise ValueError
        revisions[incident] = _Revision(
            _hex(revision["material"]), source_time, number, records, seen_keys, source
        )
    return _State(_hex(root["key"]), revisions)


class _Disk:
    """Strict HA private storage, with synchronous failure visibility.

    Store.async_load may report corruption as missing and Store.async_save may
    defer or absorb writes. Use the same fsync-backed writer as HA's file helper
    without its error logging: even the filename is a stable entry identifier.
    One Home Assistant process must own the config directory.

    The v3 checksum detects accidental damage and misplaced journals. It cannot
    authenticate a config writer, detect a rollback or verify pre-upgrade data.
    Older readers must hold on the unknown version, never reset the journal.
    """

    def __init__(self, path: Path) -> None:
        self.path = path

    def _checksum(self, payload: dict[str, object]) -> str:
        body = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("ascii")
        return hashlib.sha256(self.path.name.encode("ascii") + b"\0" + body).hexdigest()

    def load(self, initialize: bool) -> _State:
        try:
            source = self.path.open("rb")
        except FileNotFoundError:
            if not initialize:
                raise
            state = _State(secrets.token_hex(32), {})
            self.write(state, create=True)
            return state
        with source:
            mode = os.fstat(source.fileno()).st_mode
            if not S_ISREG(mode) or S_IMODE(mode) != 0o600:
                raise ValueError
            data = source.read(_MAX_BYTES + 1)
        if len(data) > _MAX_BYTES:
            raise ValueError
        payload = json.loads(data, object_pairs_hook=_unique_pairs)
        if isinstance(payload, dict) and payload.get("version") == _VERSION:
            checksum = payload.pop("checksum", None)
            state = _decode(payload)
            if checksum != self._checksum(payload):
                raise ValueError
            return state
        state = _decode(payload)
        # v1 lacks source digests. Its existing full reobservation gate must
        # supply them before the first upgrade write. v2 can migrate now.
        if payload["version"] == 2:
            self.write(state)
        return state

    def write(self, data: _State, *, create: bool = False) -> None:
        if create:
            self.path.parent.mkdir(parents=True, exist_ok=True)
        payload: dict[str, object] = {
            "version": _VERSION,
            "key": data.key,
            "revisions": {
                incident: {
                    "source": rev.source,
                    "material": rev.material,
                    "source_time": rev.source_time,
                    "number": rev.number,
                    "attempts": {
                        scope: {"generation": record.generation, "outcome": record.outcome}
                        for scope, record in rev.attempts.items()
                    },
                    "seen": sorted(rev.seen),
                }
                for incident, rev in data.revisions.items()
            },
        }
        payload["checksum"] = self._checksum(payload)
        encoded = json.dumps(payload, separators=(",", ":")).encode("ascii")
        if len(encoded) > _MAX_BYTES:
            raise ValueError
        # Keep the private temporary file's owner-only mode on replacement.
        stream: BinaryIO
        with AtomicWriter(str(self.path), mode="wb", overwrite=True).open() as stream:
            stream.write(encoded)

    def remove(self) -> None:
        self.path.unlink(missing_ok=True)


def _label(value: str) -> bool:
    return bool(value) and len(value) <= 256


def _snapshot_generation(snapshot: Snapshot | None) -> bytes | None:
    """Validate the snapshot type and generation before hashing or equality."""
    if type(snapshot) is not Snapshot or (
        snapshot.publication is not None and type(snapshot.publication) is not object
    ):
        return None
    generation = snapshot.generation
    if type(generation) is not str or not _label(generation):
        return None
    try:
        return generation.encode()
    except UnicodeEncodeError:
        return None


def _finite_deadline(value: float) -> bool:
    if type(value) is not float and type(value) is not int:
        return False
    try:
        return math.isfinite(value)
    except OverflowError:
        return False


def _journal_key(entry_id: str) -> str:
    return "abcemergency.attempts." + hashlib.sha256(entry_id.encode()).hexdigest()


def _disk(hass: HomeAssistant, key: str) -> _Disk:
    return _Disk(Path(hass.config.path(STORAGE_DIR, key)))


async def async_close_entry_journal(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Fence an unloaded entry before draining I/O. Do not delete its journal."""
    owner = hass.data.get(_OWNERS, {}).get(_journal_key(entry.entry_id))
    if owner is not None and owner._entry is entry:
        owner._retire()
        await asyncio.shield(hass.async_create_task(owner.async_close()))


async def async_remove_entry_journal(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Retire and unlink one entry's journal without loading or creating it."""
    key = _journal_key(entry.entry_id)
    removals = hass.data.setdefault(_REMOVALS, {})
    if (task := removals.get(key)) is None:
        # Older HA releases keep the entry registered until the hook returns.
        # Also fence that exact entry if the HA removal caller is cancelled.
        hass.data.setdefault(_RETIRED, WeakValueDictionary())[key] = entry
        owner = hass.data.get(_OWNERS, {}).get(key)
        if owner is not None:
            owner._retire()

        async def unlink() -> None:
            try:
                if owner is not None:
                    await owner.async_close()
                await hass.async_add_executor_job(_disk(hass, key).remove)
            except OSError:
                # Do not include a filename, config entry, or private payload in the log.
                _LOGGER.error("Could not remove the private ABC Emergency attempts journal")
            finally:
                del removals[key]

        task = removals[key] = hass.async_create_task(unlink(), eager_start=False)
    await asyncio.shield(task)


def _typed_warning(warning: Warning) -> bool:
    """Check immutable scalar types before equality (10.0 == 10 == 10+0j)."""
    return (
        type(warning) is Warning
        and type(warning.source_time) is int
        and (warning.instructions is None or type(warning.instructions) is str)
        and (warning.headline is None or type(warning.headline) is str)
        and all(
            type(part) is str
            for part in (
                warning.issuer,
                warning.feed,
                warning.source_id,
                warning.tier,
                warning.relation,
                warning.affected_area,
                warning.action_link,
            )
        )
    )


def _typed_warnings(warnings: tuple[Warning, ...]) -> bool:
    """Bound and type-check before comparing warning claims with published data."""
    return (
        type(warnings) is tuple
        and len(warnings) <= _MAX_INCIDENTS
        and all(map(_typed_warning, warnings))
    )


def _observe(state: _State, warning: Warning) -> tuple[str, str]:
    published = () if warning.instructions is None else (warning.instructions,)
    untiered = warning.tier == "untiered"
    headline = () if warning.headline is None else (warning.headline,)
    if (
        not all(
            _label(part) and part.isprintable() and part == part.strip()
            for part in (warning.issuer, warning.feed, warning.source_id)
        )
        or warning.tier not in {"advice", "watch_and_act", "emergency_warning", "untiered"}
        or untiered is not bool(headline)
        or warning.relation not in {"inside", "nearby"}
        or any(
            not field or len(field) > 16384 or not field.isprintable() or field != field.strip()
            for field in (*published, *headline, warning.affected_area, warning.action_link)
        )
    ):
        raise ValueError
    _number(warning.source_time)
    return (
        state.digest("incident", warning.issuer, warning.feed, warning.source_id),
        state.digest(
            # A separate label keeps absence distinct from any published text.
            # Digests of warnings with instructions are unchanged.
            "material" if published else "material_without_instructions",
            warning.tier,
            warning.relation,
            *published,
            warning.affected_area,
            warning.action_link,
            # Empty for tiered warnings, so their digests are unchanged.
            *headline,
        ),
    )


class Attempts:
    """Per-entry journal. The caller is responsible for authentication and opt-in.

    Call async_refresh for each completed snapshot, including on restore and loss
    of availability. Never use initialize=True on load/reload: it is for the first
    explicit opt-in of a new entry only. Keep one owner per entry until close/remove.
    No user ID, channel, location generation, source ID, or action handle is stored
    in plaintext. These digests are not encryption against local config/backup readers.
    """

    def __init__(
        self,
        hass: HomeAssistant,
        disk: _Disk,
        owner: str,
        entry: ConfigEntry,
        current_snapshot: Callable[[], Snapshot | None],
        is_bound: Callable[[str], tuple[str, ...]],
        clock: Callable[[], float],
    ) -> None:
        self._hass: HomeAssistant = hass
        self._disk: _Disk = disk
        self._owner: str = owner
        self._entry: ConfigEntry = entry
        self._current_snapshot: Callable[[], Snapshot | None] = current_snapshot
        self._channels: Callable[[str], tuple[str, ...]] = is_bound
        self._clock: Callable[[], float] = clock
        self._lock: asyncio.Lock = asyncio.Lock()
        self._state: _State | None = None
        self._active: Snapshot | None = None
        self._visible: dict[str, str] = {}
        self._handles: dict[str, _Handle] = {}
        self._pending: asyncio.Future[object] | None = None
        self._closed: bool = False
        self._failed: bool = False

    @classmethod
    async def async_open(
        cls,
        hass: HomeAssistant,
        entry_id: str,
        *,
        enabled: bool,
        initialize: bool = False,
        current_snapshot: Callable[[], Snapshot | None],
        is_bound: Callable[[str], tuple[str, ...]],
        clock: Callable[[], float] = monotonic,
    ) -> Attempts | None:
        """Open a registered ABC Emergency entry on explicit opt-in.

        Synthetic callers must register a test entry. Registration alone does not
        opt in or authorize recipients. The callbacks must be synchronous and trusted.
        """
        if not enabled:
            return None
        if not _label(entry_id) or hass.is_stopping:
            raise AttemptsUnavailable from None
        owner = _journal_key(entry_id)
        entry = hass.config_entries.async_get_entry(entry_id)
        retired = hass.data.get(_RETIRED)
        if (
            entry is None
            or entry.domain != DOMAIN
            or (retired is not None and retired.get(owner) is entry)
            or owner in hass.data.get(_REMOVALS, {})
        ):
            raise AttemptsUnavailable from None
        owners = hass.data.setdefault(_OWNERS, {})
        if owner in owners:
            raise AttemptsUnavailable from None
        store = owners[owner] = cls(
            hass,
            _disk(hass, owner),
            owner,
            entry,
            current_snapshot,
            is_bound,
            clock,
        )
        try:
            state = await store._io(store._disk.load, initialize)
        except asyncio.CancelledError:
            # No caller gets this owner to close later. Further cancellation
            # must not strand it while the executor finishes the initial load.
            close = hass.async_create_task(store.async_close())
            while not close.done():
                with suppress(asyncio.CancelledError):
                    await asyncio.wait([close])
            close.result()
            raise
        except (OSError, ValueError, TypeError, RecursionError):
            await store.async_close()
            raise AttemptsUnavailable from None
        if not store._is_available():
            await store.async_close()
            raise AttemptsUnavailable from None
        store._state = state
        return store

    async def _io[**P, T](self, func: Callable[P, T], /, *args: P.args, **kwargs: P.kwargs) -> T:
        task = asyncio.ensure_future(
            self._hass.async_add_executor_job(partial(func, *args, **kwargs))
        )
        self._pending = cast(asyncio.Future[object], task)
        # Cancellation cannot cancel the executor. Keep the owner until it finishes.
        result = await asyncio.shield(task)
        self._pending = None
        return result

    async def _finish(self) -> None:
        if self._pending is not None:
            with suppress(OSError, ValueError, TypeError, RecursionError):
                await asyncio.shield(self._pending)
            self._pending = None

    def _hold(self) -> None:
        self._active = None
        self._visible.clear()
        self._handles.clear()

    def _retire(self) -> None:
        self._failed = True
        self._hold()

    def _is_available(self) -> bool:
        return (
            not self._failed
            and not self._hass.is_stopping
            and self._hass.config_entries.async_get_entry(self._entry.entry_id) is self._entry
        )

    @property
    def available(self) -> bool:
        """Whether the journal is open, not whether a warning is eligible."""
        return self._state is not None and self._is_available()

    async def async_close(self) -> None:
        """Invalidate handles and relinquish ownership after any pending I/O."""
        async with self._lock:
            if not self._closed:
                self._retire()
                await self._finish()
                self._state = None
                self._closed = True
                del self._hass.data[_OWNERS][self._owner]

    async def async_remove(self) -> None:
        """Remove private state for a deleted config entry, not on disable/reload."""
        async with self._lock:
            if self._closed:
                return
            self._retire()
            await self._finish()
            try:
                await self._io(self._disk.remove)
            except OSError:
                raise AttemptsUnavailable from None
            self._state = None
            self._closed = True
            del self._hass.data[_OWNERS][self._owner]

    async def _save(self, state: _State) -> bool:
        committed = False
        try:
            await self._io(self._disk.write, state)
            self._state = state
            committed = True
        except (OSError, ValueError):
            return False
        finally:
            if not committed:
                self._failed = True
                self._hold()
        return True

    def _snapshot(self) -> Snapshot | None:
        if not self._is_available():
            return None
        current = self._current_snapshot()
        if (
            current is None
            or _snapshot_generation(current) is None
            or not _finite_deadline(current.valid_until)
            or not current.valid_until > self._clock()
            or not _typed_warnings(current.warnings)
        ):
            return None
        return current

    def _matches(self) -> bool:
        if self._active is None or (current := self._snapshot()) is None or current != self._active:
            self._hold()
            return False
        return True

    async def async_refresh(self) -> bool:
        """Track material revisions; absence and unqualified data never clear a fence."""
        async with self._lock:
            state, current = self._state, self._snapshot()
            if state is None or current is None:
                self._hold()
                return False
            revisions = state.revisions.copy()
            visible: dict[str, str] = {}
            # A bare ID is only a collision alarm, never evidence of equivalence.
            # Do not allow a changed issuer or feed to bypass a durable fence.
            sources = {rev.source: key for key, rev in revisions.items() if rev.source is not None}
            try:
                for warning in current.warnings:
                    incident, material = _observe(state, warning)
                    source = state.digest("source", warning.source_id)
                    if incident in visible or sources.setdefault(source, incident) != incident:
                        raise ValueError
                    visible[incident] = material
                    previous = revisions.get(incident)
                    if previous is None:
                        revisions[incident] = _Revision(
                            material, warning.source_time, 1, {}, frozenset(), source
                        )
                        continue
                    if previous.source not in (None, source):
                        raise ValueError
                    if warning.source_time < previous.source_time or (
                        material != previous.material
                        and warning.source_time == previous.source_time
                    ):
                        raise ValueError
                    if material != previous.material:
                        revisions[incident] = _Revision(
                            material,
                            warning.source_time,
                            previous.number + 1,
                            {},
                            frozenset(),
                            source,
                        )
                    elif warning.source_time > previous.source_time or previous.source is None:
                        revisions[incident] = replace(
                            previous, source_time=warning.source_time, source=source
                        )
                # v1 retained only the fully scoped digest. Until every previous
                # identity can be matched, a new one could be a renamed source.
                if len(revisions) > _MAX_INCIDENTS or any(
                    rev.source is None for rev in revisions.values()
                ):
                    raise ValueError
            except ValueError:
                self._hold()
                return False
            if revisions != state.revisions and not await self._save(
                replace(state, revisions=revisions)
            ):
                return False
            # A new poll can arrive without any intervening call to _matches.
            # Retire its predecessor's callbacks, not the durable attempt.
            if self._active is not None and self._active.publication is not current.publication:
                self._handles.clear()
            self._active, self._visible = current, visible
            self._prune()
            return self._matches()

    def _prune(self) -> None:
        for token, claim in tuple(self._handles.items()):
            if self._lookup(claim) is None:
                del self._handles[token]

    def _lookup(self, claim: _Handle) -> _Revision | None:
        state, active = self._state, self._active
        if state is None or active is None or not claim.expires > self._clock():
            return None
        revision = state.revisions.get(claim.incident)
        if (
            revision is None
            or claim.incident not in self._visible
            or revision.number != claim.revision
            or claim.principal in revision.seen
            or claim.generation != state.digest("generation", active.generation)
        ):
            return None
        return revision

    async def async_attempt(
        self,
        warning: Warning,
        principal: str,
        channel: str,
        handoff: Callable[[], Outcome],
    ) -> Outcome | None:
        """Reserve durably, then revalidate and invoke a local non-blocking handoff.

        Handoff must initiate synchronously, without deferring the eligibility
        decision. No notifier is connected. Async external dispatch needs its own
        qualified adapter. Only a new material revision can replace a fence.
        """
        async with self._lock:
            state = self._state
            if (
                state is None
                or not self._matches()
                or self._active is None
                or not _typed_warning(warning)
                or warning not in self._active.warnings
                or not _label(principal)
                or not _label(channel)
                or channel not in self._channels(principal)
            ):
                return None
            incident, _ = _observe(state, warning)
            revision = state.revisions[incident]
            scope = state.digest("attempt", principal, channel)
            if (
                scope in revision.attempts
                or state.digest("principal", principal) in revision.seen
                or len(revision.attempts) >= _MAX_ATTEMPTS_PER_REVISION
            ):
                return None
            generation = state.digest("generation", self._active.generation)
            unknown = _Record(generation, Outcome.UNKNOWN)
            reserved = self._record(state, incident, revision, scope, unknown)
            if not await self._save(reserved):
                return None
            if not self._matches() or channel not in self._channels(principal):
                return None
            try:
                outcome = handoff()
            except Exception:
                return Outcome.UNKNOWN
            if outcome is not Outcome.HANDED_OFF and outcome is not Outcome.FAILED:
                return Outcome.UNKNOWN
            completed = self._record(
                reserved,
                incident,
                reserved.revisions[incident],
                scope,
                _Record(generation, outcome),
            )
            return outcome if await self._save(completed) else Outcome.UNKNOWN

    @staticmethod
    def _record(
        state: _State, incident: str, revision: _Revision, scope: str, record: _Record
    ) -> _State:
        return replace(
            state,
            revisions={
                **state.revisions,
                incident: replace(revision, attempts={**revision.attempts, scope: record}),
            },
        )

    async def async_list(self, principal: str) -> tuple[Outstanding, ...]:
        """Return only the authenticated caller's current privately bound attempts."""
        async with self._lock:
            state, active = self._state, self._active
            if state is None or active is None or not self._matches() or not _label(principal):
                return ()
            self._prune()
            principal_key = state.digest("principal", principal)
            generation = state.digest("generation", active.generation)
            scopes = {
                state.digest("attempt", principal, channel) for channel in self._channels(principal)
            }
            available = {claim: token for token, claim in self._handles.items()}
            previous = {
                (claim.incident, claim.attempt): claim
                for claim in available
                if claim.principal == principal_key
            }
            rows: list[Outstanding] = []
            for incident in self._visible:
                revision = state.revisions[incident]
                if principal_key in revision.seen:
                    continue
                for scope, record in revision.attempts.items():
                    if (
                        scope not in scopes
                        or record.generation != generation
                        or record.outcome is Outcome.FAILED
                    ):
                        continue
                    claim = previous.get((incident, scope))
                    if claim is None:
                        claim = _Handle(
                            incident,
                            revision.number,
                            scope,
                            principal_key,
                            generation,
                            self._clock() + _HANDLE_TTL,
                        )
                        token = secrets.token_urlsafe(32)
                        self._handles[token] = claim
                    else:
                        token = available[claim]
                    rows.append(Outstanding(incident, revision.number, record.outcome, token))
            return tuple(rows)

    async def async_seen(self, principal: str, handle: str) -> bool:
        """Consume an expiring handle for this authenticated recipient and revision."""
        async with self._lock:
            state = self._state
            if (
                state is None
                or not self._matches()
                or not _label(principal)
                or len(handle) != 43
                or (claim := self._handles.get(handle)) is None
                or claim.principal != state.digest("principal", principal)
                or (revision := self._lookup(claim)) is None
                or not any(
                    state.digest("attempt", principal, channel) == claim.attempt
                    for channel in self._channels(principal)
                )
            ):
                return False
            updated = replace(
                state,
                revisions={
                    **state.revisions,
                    claim.incident: replace(revision, seen=revision.seen | {claim.principal}),
                },
            )
            if not await self._save(updated):
                return False
            self._prune()
            return True
