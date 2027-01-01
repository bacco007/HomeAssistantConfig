"""Small backups between the daily ones, and the action that creates a backup.

Home Assistant has one schedule for backups. A second one here makes small
ones every few hours: the configuration and, when chosen, the database and
single add-ons. They keep their own number of copies and never
take the place of a full backup in the rotation.

- Only a backup made and found in the list right now lets older ones go, per
  location: a failed backup deletes nothing, and a location that did not get
  the new one keeps all it has.
- The backup manager does one thing at a time. A small backup running at the
  moment of Home Assistant's own would make that one fail, so it waits.
- Switching them on in the panel is the consent for deleting the older ones.
- The action deletes nothing unless it is told a number to keep. Then only
  backups of the same ``series`` go, by the same rules.
- The MariaDB add-on is part of a backup only as an add-on, and a database
  elsewhere is in none: "with the database" is never claimed for those.
"""

from __future__ import annotations

from collections.abc import Awaitable, Callable, Iterable
from datetime import datetime, timedelta
from fnmatch import fnmatchcase
import hashlib
import json
import logging
from typing import TYPE_CHECKING, Any, TypedDict
import uuid

from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import instance_id
from homeassistant.helpers.hassio import is_hassio
from homeassistant.util import dt as dt_util

from . import addons as addons_mod
from . import backups as backup_mod
from . import database, external_backups, safety
from .const import DOMAIN, NAME
from .store import SmallState

if TYPE_CHECKING:
    from .coordinator import StorageCoordinator

_LOGGER = logging.getLogger(__name__)


class Settings(TypedDict):
    """The settings of the small schedule."""

    on: bool
    # hours between two, and the copies kept
    every: int
    keep: int
    database: bool
    # where they go, and the add-ons in them
    agents: list[str]
    addons: list[str]


class Place(TypedDict):
    """A backup location."""

    id: str
    name: str
    local: bool


class Status(Settings):
    """Settings, places and the last result."""

    # Home Assistant has its backup integration
    available: bool
    places: list[Place]
    # a database elsewhere is in no backup of Home Assistant
    database_possible: bool
    database_addon: str | None
    # without the key of the automatic backups they are stored readable
    encrypted: bool
    # as in store.SmallState
    last: str | None
    size: int | None
    error: str | None
    detail: str | None
    failed_at: str | None
    gone_addons: list[str] | None


class CountedStatus(Status):
    """The same, with the app that counts them among its own backups."""

    counted_by: external_backups.CountedBy | None


class Made(TypedDict):
    """A backup that was made and found in the list."""

    backup_id: str
    name: str
    date: str
    size: int
    locations: list[str]
    failed_locations: list[str]
    # Home Assistant goes on when an add-on or a folder could not be saved
    missing_addons: list[str]
    missing_folders: list[str]


class SmallMade(Made):
    """A small one."""

    # chosen add-ons that are removed since
    gone_addons: list[str]
    # places left out: it would lie there readable
    no_key: list[str]


class Created(Made):
    """The answer of the action ``create_backup``."""

    # false: the recorder's history is not in it (left out, or stored elsewhere)
    database: bool
    addons: list[str]
    folders: list[str]
    not_found: list[str]
    # older ones of the series that went
    deleted: list[str]


DEFAULTS: Settings = {
    "on": False,
    "every": 4,
    "keep": 12,
    "database": False,
    "agents": [],
    "addons": [],
}
# failed this many times in a row (it tries once an hour): worth a message
FAILURES_TO_REPORT = 3
# the tick comes once an hour: a few minutes early still count as "due"
SLACK = timedelta(minutes=10)
# no small backup this close before Home Assistant's own
AHEAD_OF_SCHEDULE = timedelta(minutes=60)
SPACE_MIN = 1024**3
SPACE_FACTOR = 2
ERROR_LENGTH = 200
# the settings of an app are asked for again after this many seconds
APP_MAX_AGE = 60

META_ID = "storage_manager.id"
# the action's names -> the Supervisor's; it always adds "ssl" itself
FOLDERS = {"share": "share", "media": "media", "local_addons": "addons/local"}


class BackupError(HomeAssistantError):
    """A backup that could not be made; ``reason`` is a key the panel knows."""

    def __init__(self, reason: str, detail: str = "") -> None:
        """Keep the reason, and what Home Assistant said."""
        super().__init__(
            translation_domain=DOMAIN,
            translation_key=f"backup_{reason}",
            translation_placeholders={"detail": detail},
        )
        self.reason = reason
        self.detail = detail


async def async_create(
    hass: HomeAssistant,
    *,
    agent_ids: list[str],
    name: str,
    kind: str,
    database: bool,
    password: str | None,
    addons: list[str] | None = None,
    folders: list[str] | None = None,
    series: str | None = None,
    asked: str = "",
) -> Made:
    """Create a backup and find it in the list; BackupError when it is not there."""
    manager = backup_mod.backup_manager(hass)
    if manager is None:
        raise BackupError("unavailable")
    if not agent_ids:
        raise BackupError("no_location")
    if str(getattr(manager, "state", "idle")) != "idle":
        raise BackupError("busy")
    mark = uuid.uuid4().hex
    try:
        await manager.async_create_backup(
            agent_ids=agent_ids,
            extra_metadata={
                safety.BACKUP_META_KEY: kind,
                META_ID: mark,
                **({backup_mod.META_SERIES: series} if series else {}),
                **({backup_mod.META_ASKED: asked} if asked else {}),
            },
            include_addons=addons or None,
            include_all_addons=False,
            include_database=database,
            include_folders=_folders(folders),
            include_homeassistant=True,
            name=name,
            password=password,
        )
    except Exception as err:  # noqa: BLE001 - reported as the reason
        raise BackupError("failed", str(err)[:ERROR_LENGTH]) from err
    listed, _errors = await manager.async_get_backups()
    for backup in listed.values():
        if (backup.extra_metadata or {}).get(META_ID) != mark:
            continue
        failed = sorted(set(getattr(backup, "failed_agent_ids", None) or []))
        stored = sorted(set(backup.agents) - set(failed))
        got = _slugs(backup)
        if stored and backup.homeassistant_included and (backup.database_included or not database):
            return {
                "backup_id": backup.backup_id,
                "name": backup.name,
                "date": backup.date,
                "size": max((s.size for s in backup.agents.values()), default=0),
                "locations": stored,
                "failed_locations": sorted(set(failed) | (set(agent_ids) - set(stored))),
                "missing_addons": sorted(set(addons or []) - got),
                "missing_folders": _names(getattr(backup, "failed_folders", None) or []),
            }
    raise BackupError("not_verified")


def _folders(names: list[str] | None) -> list[Any] | None:
    if not names:
        return None
    from homeassistant.components.backup import Folder  # noqa: PLC0415

    return [Folder(FOLDERS[n]) for n in names]


def _names(folders: Iterable[Any]) -> list[str]:
    """The Supervisor's folders by the action's names."""
    values = {str(getattr(f, "value", f)) for f in folders}
    known = {value: name for name, value in FOLDERS.items()}
    return sorted(known.get(value, value) for value in values)


def is_small(backup: Any) -> bool:
    """Made by the small schedule."""
    meta = getattr(backup, "extra_metadata", None) or {}
    return bool(meta.get(safety.BACKUP_META_KEY) == backup_mod.SMALL)


async def async_thin(
    hass: HomeAssistant,
    match: Callable[[Any], bool],
    keep: int,
    made: Made,
    *,
    damaged: Callable[[], Awaitable[bool]],
    is_kept: Callable[[str], bool],
    lost: Iterable[str] = (),
) -> tuple[list[str], int]:
    """Per location that got the new one: the copies beyond ``keep`` go.

    Returns their names and the bytes that frees on this device.

    Only backups this installation made that ``match`` count and go: another
    Home Assistant may store its own in the same place. The one just ``made``
    always stays, also beside older ones with a date in the future. With a
    damaged database (asked only when one that holds it would go) those that
    hold it stay: an older one may be the last healthy one. ``lost`` are
    add-ons that no new backup holds any more (removed since): the newest
    copy of each stays. Those a person keeps (``is_kept``, asked right before
    each goes) stay at every location.
    """
    manager = backup_mod.backup_manager(hass)
    if manager is None:
        return [], 0
    local = backup_mod.local_agent_ids(manager)
    freed = 0
    listed, _errors = await manager.async_get_backups()
    own = await instance_id.async_get(hass)
    ours = [
        (when, b)
        for b in listed.values()
        if b.backup_id != made["backup_id"]
        and (b.extra_metadata or {}).get(backup_mod.META_INSTANCE) == own
        and match(b)
        and (when := dt_util.parse_datetime(str(b.date))) is not None
    ]
    ours.sort(key=lambda item: item[0], reverse=True)
    with_database = _holds_database(hass)
    stays: set[str] = set()
    for slug in lost:
        holds = (b for _when, b in ours if slug in _slugs(b))
        if (last := next(holds, None)) is not None:
            stays.add(last.backup_id)
    gone: dict[str, list[str]] = {}
    put_aside = await backup_mod.async_damage_times(hass)
    for agent_id in made["locations"]:
        here = [b for _when, b in ours if agent_id in b.agents]
        stays |= backup_mod.before_damage(
            ((w, b.backup_id) for w, b in ours if agent_id in b.agents and with_database(b)),
            put_aside,
        )
        for backup in here[max(0, keep - 1) :]:
            if backup.backup_id not in stays:
                gone.setdefault(backup.backup_id, []).append(agent_id)
    holding = [backup_id for backup_id in gone if with_database(listed[backup_id])]
    if holding and await damaged():
        for backup_id in holding:
            del gone[backup_id]
    deleted: list[str] = []
    for backup_id, agent_ids in gone.items():
        if is_kept(backup_id):
            continue
        sizes = {a: int(getattr(listed[backup_id].agents[a], "size", 0) or 0) for a in agent_ids}
        try:
            errors = await manager.async_delete_backup(backup_id, agent_ids=agent_ids)
        except Exception as gone_now:  # noqa: BLE001 - the new one is made; the rest can still go
            # a location that signed out since the list was read
            errors = dict.fromkeys(agent_ids, gone_now)
        for agent_id, err in errors.items():
            _LOGGER.warning("Old backup not deleted at %s: %s", agent_id, err)
        if done := set(agent_ids) - set(errors):
            deleted.append(listed[backup_id].name)
            freed += sum(sizes[a] for a in done if a in local)
    return deleted, freed


def _slugs(backup: Any) -> set[str]:
    return {str(getattr(a, "slug", "")) for a in getattr(backup, "addons", None) or []}


def _holds_database(hass: HomeAssistant) -> Callable[[Any], bool]:
    """Whether a backup holds the recorder's data: as a file, or as its add-on."""
    addon = database.database_addon(hass)
    if addon is None:
        return lambda b: bool(b.database_included)
    return lambda b: addon in _slugs(b)


def _app_sees(agents: list[str]) -> bool:
    """Whether a backup app sees them: this device or a network storage, no cloud."""
    return any(a.startswith("hassio.") for a in agents)


class SmallBackups:
    """The second schedule."""

    def __init__(self, coordinator: StorageCoordinator) -> None:
        """Keep the coordinator: store, options and disk come from it."""
        self._c = coordinator

    @property
    def settings(self) -> Settings:
        """The settings, with the defaults for what was never set."""
        stored = self._c.store.data.small_backups
        return {
            "on": stored.get("on", DEFAULTS["on"]),
            "every": stored.get("every", DEFAULTS["every"]),
            "keep": stored.get("keep", DEFAULTS["keep"]),
            "database": stored.get("database", DEFAULTS["database"]),
            "agents": stored.get("agents", DEFAULTS["agents"]),
            "addons": stored.get("addons", DEFAULTS["addons"]),
        }

    @property
    def on(self) -> bool:
        """Whether they are switched on."""
        return bool(self.settings["on"])

    def status(self) -> Status:
        """Settings, places and the last result for the panel and the checks."""
        manager = backup_mod.backup_manager(self._c.hass)
        stored = self._c.store.data.small_backups
        places: list[Place] = []
        if manager is not None:
            local = backup_mod.local_agent_ids(manager)
            places = [
                {"id": agent_id, "name": getattr(agent, "name", ""), "local": agent_id in local}
                for agent_id, agent in sorted((manager.backup_agents or {}).items())
            ]
        settings = self.settings
        possible = database.in_backup(self._c.hass)
        settings["database"] = settings["database"] and possible
        if not settings["agents"]:
            settings["agents"] = self._agents(manager)
        return {
            "available": manager is not None,
            **settings,
            "places": places,
            "database_possible": possible,
            "database_addon": database.database_addon(self._c.hass),
            "encrypted": safety.backup_password(manager) is not None,
            "last": stored.get("last"),
            "size": stored.get("size"),
            "error": stored.get("error"),
            "detail": stored.get("detail"),
            "failed_at": stored.get("failed_at"),
            "gone_addons": stored.get("gone_addons"),
        }

    async def async_status(self, *, fresh: bool = False) -> CountedStatus:
        """The same, with the app that would count them among its own (``counted_by``).

        ``fresh``: ask the app now. The person may just have changed its setting.
        """
        before = self._c.cached_value("counted_by")
        if fresh:
            self._c.invalidate("counted_by")
        counted_by: external_backups.CountedBy | None = await self._c.cached(
            "counted_by", APP_MAX_AGE, lambda: external_backups.async_counts_ours(self._c.hass)
        )
        if counted_by != before:
            self._c.invalidate("health")  # its check says the same
        return {**self.status(), "counted_by": counted_by}

    async def async_configure(self, changes: SmallState, *, accept_counted: bool = False) -> Status:
        """Change the settings; with a yes first where another app counts the backups.

        That app then deletes older full backups for the small ones, for good.
        So switching them on where it sees them, or moving them there, needs
        ``accept_counted``; what already runs there only warns.
        """
        if not accept_counted and await self.async_needs_yes(changes):
            raise HomeAssistantError("small_counted")
        return self.configure(changes)

    async def async_needs_yes(self, changes: SmallState | Settings) -> bool:
        """Whether these changes start small backups where another app counts them."""
        manager = backup_mod.backup_manager(self._c.hass)
        on = changes.get("on", self.on)
        agents = changes.get("agents") or self._agents(manager)
        starts = on and _app_sees(agents) and not (self.on and _app_sees(self._agents(manager)))
        return bool(starts and (await self.async_status(fresh=True))["counted_by"])

    def _agents(self, manager: Any) -> list[str]:
        """Where they go: the chosen places that exist, else this device."""
        if manager is None:
            return []
        available = set(manager.backup_agents or {})
        chosen = self.settings["agents"]
        if found := [a for a in chosen if a in available]:
            return found
        local = backup_mod.local_agent_ids(manager)
        # nothing chosen yet: this device. Chosen places that are gone: nowhere.
        return [] if chosen else sorted(a for a in available if a in local)[:1]

    def configure(self, changes: SmallState) -> Status:
        """Change the settings; the next tick follows them."""
        agents = changes.get("agents")
        if agents is not None:
            manager = backup_mod.backup_manager(self._c.hass)
            known = set(getattr(manager, "backup_agents", None) or {})
            # one chosen before may be away for now
            if not agents or set(agents) - known - set(self.settings["agents"]):
                raise BackupError("no_location")
        if changes.get("on") and not self.on:
            # a new start: failures from before are not its own
            changes = {**changes, "error": None, "detail": None, "failed_at": None, "failures": 0}
        self._c.store.data.small_backups.update(changes)
        self._c.store.schedule_save()
        self._c.invalidate("backups", "backup_info", "health")
        return self.status()

    @property
    def failing(self) -> bool:
        """Switched on, and failed several times in a row."""
        failures = int(self._c.store.data.small_backups.get("failures") or 0)
        return self.on and failures >= FAILURES_TO_REPORT

    @property
    def last(self) -> datetime | None:
        """When the last one was stored."""
        return dt_util.parse_datetime(self._c.store.data.small_backups.get("last") or "")

    def _due(self, now: datetime) -> bool:
        stored = self._c.store.data.small_backups
        tried = dt_util.parse_datetime(str(stored.get("tried") or ""))
        last = max((w for w in (self.last, tried) if w is not None), default=None)
        # a time ahead: the clock was set back
        return (
            last is None
            or last > now + SLACK
            or now - last >= timedelta(hours=self.settings["every"]) - SLACK
        )

    def _waits(self, manager: Any, now: datetime) -> bool:
        """Something else needs the backup manager now or soon; the next hour will do."""
        if str(getattr(manager, "state", "idle")) != "idle" or self._c.lock.locked():
            return True
        schedule = getattr(getattr(manager.config, "data", None), "schedule", None)
        upcoming = getattr(schedule, "next_automatic_backup", None)
        return (
            isinstance(upcoming, datetime) and timedelta(0) <= upcoming - now <= AHEAD_OF_SCHEDULE
        )

    async def async_tick(self, now: datetime) -> bool:
        """Once an hour: make a backup when one is due. True when one was made."""
        manager = backup_mod.backup_manager(self._c.hass)
        if not self.on or manager is None or self._c.lock.closed:
            return False
        if not self._due(now) or self._waits(manager, now):
            return False
        try:
            await self.async_run()
        except BackupError as err:
            _LOGGER.warning("Small backup not made: %s %s", err.reason, err.detail)
            return False
        return True

    async def async_run(self) -> SmallMade:
        """Make one now and let the oldest go; the result stays for the panel."""
        stored = self._c.store.data.small_backups
        try:
            made = await self._async_make()
        except BackupError as err:
            stored["error"] = err.reason
            stored["detail"] = err.detail
            stored["failed_at"] = dt_util.utcnow().isoformat()
            stored["failures"] = int(stored.get("failures") or 0) + 1
            if err.reason == "not_verified":
                # it may be there all the same: the next one at its time, not
                # every hour one more that nothing deletes
                stored["tried"] = dt_util.utcnow().isoformat()
            raise
        else:
            stored["last"] = made["date"]
            stored["size"] = made["size"]
            stored["gone_addons"] = made["gone_addons"]
            stored.pop("tried", None)
            if missing := made["missing_addons"] or made["failed_locations"]:
                # made, but without an app, or not everywhere it should be
                stored["error"] = (
                    "apps"
                    if made["missing_addons"]
                    else "no_key"
                    if set(missing) <= set(made["no_key"])
                    else "location"
                )
                stored["detail"] = ", ".join(missing)
                stored["failed_at"] = dt_util.utcnow().isoformat()
                stored["failures"] = int(stored.get("failures") or 0) + 1
            else:
                stored.update({"error": None, "detail": None, "failed_at": None, "failures": 0})
            # no complete one goes for one that is not, and none after a reload meanwhile:
            # nobody would write down what went
            if not made["missing_addons"] and not self._c.lock.closed:
                deleted, freed = await async_thin(
                    self._c.hass,
                    is_small,
                    self.settings["keep"],
                    made,
                    damaged=lambda: async_damaged(self._c),
                    is_kept=self._c.is_backup_kept,
                    lost=made["gone_addons"],
                )
                if deleted:
                    self._c.store.log_daily("small_backups", freed, len(deleted))
            return made
        finally:
            self._c.store.schedule_save()
            self._c.invalidate("backups", "backup_info", "health")

    async def _async_make(self) -> SmallMade:
        hass = self._c.hass
        manager = backup_mod.backup_manager(hass)
        if manager is None:
            raise BackupError("unavailable")
        free = int(((self._c.data or {}).get("disk") or {}).get("free") or 0)
        size = int(self._c.store.data.small_backups.get("size") or 0)
        if free < max(SPACE_MIN, size * SPACE_FACTOR):
            raise BackupError("no_space")
        now = dt_util.now()
        wanted = set(self.settings["addons"])
        with_database = self.settings["database"] and database.in_backup(hass)
        if with_database and (addon := database.database_addon(hass)):
            wanted.add(addon)
        gone: set[str] = set()
        if wanted and (installed := await addons_mod.async_installed(hass)) is not None:
            # an add-on removed since must not end the backups
            gone = wanted - {a["slug"] for a in installed}
        agent_ids = self._agents(manager)
        password = safety.backup_password(manager)
        readable: set[str] = set()
        if password is None:
            # Home Assistant uploads it as it is: only this device then
            readable = away_from_here(manager, agent_ids)
            agent_ids = [a for a in agent_ids if a not in readable]
            if readable and not agent_ids:
                raise BackupError("no_key", ", ".join(sorted(readable)))
        made = await async_create(
            hass,
            agent_ids=agent_ids,
            name=f"{NAME} small {now.strftime('%Y-%m-%d %H:%M')}",
            kind=backup_mod.SMALL,
            database=with_database,
            password=password,
            addons=sorted(wanted - gone),
        )
        # a chosen place that is not there now (signed out, a share offline) got none
        away = set(self.settings["agents"]) - set(agent_ids)
        return {
            **made,
            "failed_locations": sorted({*made["failed_locations"], *away}),
            "gone_addons": sorted(gone),
            "no_key": sorted(readable),
        }


def away_from_here(manager: Any, agent_ids: Iterable[str]) -> set[str]:
    """Those of the locations that are not on this device."""
    return set(agent_ids) - backup_mod.local_agent_ids(manager)


async def async_damaged(coordinator: StorageCoordinator) -> bool:
    """Whether the database is damaged: older backups may be the healthy copy then.

    Asked right before older ones go; a clean result of the last days counts.
    A check that failed counts as damaged, as it does before every deletion;
    one that ran out of time does not (a large file on a slow card would never
    let a backup go), unless damage was known before.
    """
    hass = coordinator.hass
    found = await safety.async_integrity(hass, database.sqlite_path(hass), coordinator.store)
    return found["result"] in (safety.RESULT_CORRUPT, safety.RESULT_ERROR)


# ----------------------------------------------------------------------
# the action
# ----------------------------------------------------------------------


def pick(names: Iterable[str], installed: list[addons_mod.Installed]) -> tuple[set[str], list[str]]:
    """The add-ons meant by names, slugs or slugs with wildcards; and what meant none."""
    found: set[str] = set()
    missing: list[str] = []
    for name in names:
        wanted = name.strip().casefold()
        hits = {
            a["slug"]
            for a in installed
            if a["name"].casefold() == wanted or fnmatchcase(a["slug"].casefold(), wanted)
        }
        found |= hits
        if not hits:
            missing.append(name)
    return found, missing


def places(names: Iterable[str], manager: Any) -> tuple[list[str], list[str]]:
    """The locations meant by id or name; and what meant none."""
    agents = dict(manager.backup_agents or {})
    found: list[str] = []
    missing: list[str] = []
    for name in names:
        wanted = name.strip().casefold()
        hits = [
            agent_id
            for agent_id, agent in agents.items()
            if wanted in (agent_id.casefold(), str(getattr(agent, "name", "")).casefold())
        ]
        found.extend(h for h in hits if h not in found)
        if not hits:
            missing.append(name)
    return found, missing


def _asked(data: dict[str, Any]) -> str:
    """What the call wants in the backup, the same text for the same wish.

    Not what is in it: an app installed later must not make another kind.
    """
    lists = ("include_addons", "include_folders", "exclude_addons", "exclude_folders")
    wish = [
        bool(data["include_database"]),
        *(sorted(data[k]) if k in data else None for k in lists),
    ]
    return hashlib.sha256(json.dumps(wish).encode()).hexdigest()[:12]


async def async_create_from_action(
    coordinator: StorageCoordinator, data: dict[str, Any]
) -> Created:
    """The action ``create_backup``: everything, minus what is excluded.

    What is excluded or listed but not there is reported in the answer
    instead of stopping the backup: an add-on removed last week must not end
    the backups. Nothing is deleted, except older backups of the same
    ``series`` when ``keep`` says how many stay, and none while an add-on
    that should be in it was not found.
    """
    hass = coordinator.hass
    keep, series = data.get("keep"), data.get("series")
    if keep is not None and not series:
        # without a name two automations would delete each other's backups
        raise BackupError("no_series")
    manager = backup_mod.backup_manager(hass)
    if manager is None:
        raise BackupError("unavailable")
    not_found: list[str] = []
    installed = await addons_mod.async_installed(hass)
    chosen_addons: list[str] = []
    chosen_folders: list[str] = []
    lost: list[str] = []
    asked = any(
        data.get(k)
        for k in ("include_addons", "include_folders", "exclude_addons", "exclude_folders")
    )
    with_database = data["include_database"] and database.in_backup(hass)
    database_addon = database.database_addon(hass)
    if installed is not None:
        only = "include_addons" in data or "include_folders" in data
        picked = {a["slug"] for a in installed}
        # the add-on with the database follows include_database, unless it is named
        follows = {a for a in picked if a == database_addon}
        if only:
            picked, lost = pick(data.get("include_addons", []), installed)
            not_found += lost
            if with_database:
                picked |= follows
        elif not with_database:
            picked -= follows
        out, missing = pick(data.get("exclude_addons", []), installed)
        not_found += missing
        chosen_addons = sorted(picked - out)
        folders = data.get("include_folders", [] if only else list(FOLDERS))
        chosen_folders = [f for f in folders if f not in data.get("exclude_folders", [])]
    elif is_hassio(hass):
        # the Supervisor does not answer: a backup without the add-ons would look
        # complete, and older complete ones would go for it
        raise BackupError("supervisor")
    elif asked:
        raise BackupError("no_supervisor")
    if database_addon is not None:
        with_database = database_addon in chosen_addons
    away: set[str] = set()  # places of the automatic backups that are not there now
    if locations := data.get("locations"):
        agent_ids, missing = places(locations, manager)
        not_found += missing
    else:
        agent_ids = safety.backup_targets(manager)[0]
        away = safety.backup_locations(manager) - set(agent_ids)
    password = safety.backup_password(manager)
    if password is None and (readable := away_from_here(manager, agent_ids)):
        # it would lie there with every password in the configuration readable
        raise BackupError("no_key", ", ".join(sorted(readable)))
    made = await async_create(
        hass,
        agent_ids=agent_ids,
        name=data.get("name") or f"Backup {dt_util.now().strftime('%Y-%m-%d %H:%M')}",
        kind=backup_mod.CHOSEN,
        database=data["include_database"],
        password=password,
        addons=chosen_addons,
        folders=chosen_folders,
        series=series,
        asked=_asked(data),
    )
    deleted: list[str] = []
    # no complete one goes for one that is not
    if keep is not None and not (made["missing_addons"] or made["missing_folders"] or lost):
        deleted, freed = await async_thin(
            hass,
            lambda b: (b.extra_metadata or {}).get(backup_mod.META_SERIES) == series,
            keep,
            made,
            damaged=lambda: async_damaged(coordinator),
            is_kept=coordinator.is_backup_kept,
        )
        if deleted:
            coordinator.store.log_daily("backup_series", freed, len(deleted), series=series)
    if not_found:
        _LOGGER.warning("Backup made, but nothing is called %s", ", ".join(not_found))
    return {
        **made,
        "failed_locations": sorted({*made["failed_locations"], *away}),
        "database": with_database and database_addon not in made["missing_addons"],
        "addons": chosen_addons,
        "folders": [f for f in chosen_folders if f not in made["missing_folders"]],
        "not_found": not_found,
        "deleted": deleted,
    }
