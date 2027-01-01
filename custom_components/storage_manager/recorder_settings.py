"""Recorder settings and exclusions: the package file Storage Manager writes."""

from __future__ import annotations

import asyncio
from collections.abc import Collection
from fnmatch import fnmatch
import logging
from typing import TYPE_CHECKING, Any, Literal, NotRequired, TypedDict

from homeassistant.core import valid_entity_id
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.recorder import get_instance
from homeassistant.helpers.storage import Store

from . import recorder_config
from .const import HA_DEFAULT_KEEP_DAYS, RETENTION_TIERS
from .keep_longer import Dropped
from .keep_longer import Status as KeepLongerStatus
from .recorder_config import PackagesStatus, YamlFilters

if TYPE_CHECKING:
    from .coordinator import StorageCoordinator
    from .retention import Imported
    from .usage import EntityUsage

_LOGGER = logging.getLogger(__name__)

# where GUI Recorder keeps its exclusions
GUI_RECORDER_STORE = "gui_recorder.data"


class NotTakenOver(TypedDict):
    """What should be in force since the start and is not."""

    days: NotRequired[Dropped]
    # how many excluded entities are recorded all the same
    entities: NotRequired[int]


class ExclusionOrphans(TypedDict):
    """Our exclusions that match nothing that exists any more."""

    entities: list[str]
    domains: list[str]
    entity_globs: list[str]


class InForce(TypedDict):
    """The settings the recorder runs with."""

    purge_keep_days: int
    commit_interval: int
    auto_purge: bool
    auto_repack: bool


class RecorderStatus(TypedDict):
    """Retention, exclusions and settings, and whether a restart is due."""

    packages: PackagesStatus
    excluded_count: int
    rule_excluded_count: int
    core_entity_options: str | None
    retention_count: int
    restart_required: bool
    not_taken_over: NotTakenOver | None
    # the lines that differ: from the start, and from what should be there
    pending_restart: list[str]
    unwritten: list[str]
    file_edited: bool
    yaml_filters: YamlFilters
    keep_days: int
    tiers: dict[str, int]
    filters: dict[str, list[str]]
    exclusion_orphans: ExclusionOrphans
    settings: dict[str, Any]
    # those the user's own YAML sets
    locked_settings: dict[str, Any]
    keep_longer: KeepLongerStatus
    effective_settings: InForce


class SettingsApplied(TypedDict):
    """After changing filters or settings."""

    packages_missing: bool
    restart_required: bool
    status: RecorderStatus


class OrphansRemoved(TypedDict):
    """After dropping the exclusions that match nothing."""

    removed: int
    packages_missing: bool


class Judged(TypedDict):
    """An exclusion of GUI Recorder (see async_gui_recorder_preview)."""

    entity_id: str
    # take, record, unknown, gone or already
    group: str
    reasons: list[str]


class GuiRecorder(TypedDict):
    """GUI Recorder's exclusions."""

    items: list[Judged]


class RecorderSettings:
    """Exclusions, filters and recorder settings, written to the package file."""

    def __init__(self, coordinator: StorageCoordinator) -> None:
        """Keep the coordinator: data, store and hass come from it."""
        self._c = coordinator
        self._package_lock = asyncio.Lock()
        # an automatic write found something of the user's own in the file
        self._write_waits = False

    def desired_block(self) -> dict[str, Any]:
        """The recorder block the package file should contain."""
        data = self._c.store.data
        templates = [
            block
            for entity_id in sorted(data.lean_templates)
            for block in data.lean_templates[entity_id]["blocks"]
        ]
        # own exclusions and those of "don't record" rules per device or integration
        excluded = sorted({*data.excluded, *data.rule_excluded})
        # what the user's own YAML sets is theirs: twice the same key breaks the configuration
        settings = {k: v for k, v in data.settings.items() if k not in self._c.locked_settings}
        if longest := self._c.keep_longer.recorder_setting():
            # entities kept longer: Home Assistant's purge must not take their history
            settings["purge_keep_days"] = max(longest, int(settings.get("purge_keep_days") or 0))
        return recorder_config.build_block(
            excluded, data.filters, settings, data.stats_off, templates
        )

    def not_taken_over(self) -> NotTakenOver | None:
        """What should be in force since the start and is not; None: all is well.

        Home Assistant drops the recorder part of the package file when the
        user's own YAML sets the same key, the file or the packages line can be
        gone, and a future version may keep these settings somewhere else.
        Without a word the entities kept longer would then lose their history,
        and excluded ones would be recorded.
        """
        block, instance = self._c.package_expected, get_instance(self._c.hass)
        out: NotTakenOver = {}
        wanted = recorder_config.block_settings(block).get("purge_keep_days")
        if wanted is not None and int(wanted) != int(instance.keep_days):
            out["days"] = {"wanted": int(wanted), "running": int(instance.keep_days)}
        elif dropped := self._c.keep_longer.dropped():
            out["days"] = dropped
        # an entity the user's own YAML includes by name is recorded all the same
        own = set((self._c.yaml_filters.get("include") or {}).get("entities") or [])
        excluded = [e for e in recorder_config.block_entities(block) if e not in own]
        # without the attribute (a later Home Assistant) this cannot be checked
        recorded = getattr(instance, "entity_filter", lambda _entity_id: False)
        still = [e for e in excluded if recorded is None or recorded(e)]
        if still:
            out["entities"] = len(still)
        return out or None

    def file_edited(self) -> bool:
        """Whether the package file is not the one written: edited, or a crash came between.

        Lines of the user's own beside ours count once an automatic write waits for them.
        """
        return self._c.packages.available and (
            self._write_waits
            or recorder_config.block_items(self._c.package_found)
            != recorder_config.block_items(self._c.store.data.package_written)
        )

    def file_changes(self) -> list[str]:
        """What writing the file again adds (+) and takes out (-), the settings first."""
        found = recorder_config.block_items(self._c.package_found)
        desired = recorder_config.block_items(self.desired_block())
        lines = [f"- {i}" for i in sorted(found - desired)]
        lines += [f"+ {i}" for i in sorted(desired - found)]
        return sorted(lines, key=lambda line: "=" not in line)

    def days_now_and_after(self) -> tuple[int | None, int | None]:
        """Days of history now and with the file written again; None: nothing is deleted.

        For what has no longer time of its own: with one entity kept longer the
        recorder gets the higher number, and the daily run cuts the rest.
        """
        data, instance = self._c.store.data, get_instance(self._c.hass)
        after = {**self._c.locked_settings, **self.desired_block()}
        days = int(after.get("purge_keep_days") or HA_DEFAULT_KEEP_DAYS)
        if self._c.keep_longer.recorder_setting() or days in data.standard_asked:
            days = data.standard_days or data.settings.get("purge_keep_days") or days
        return (
            self._c.standard_days() if instance.auto_purge else None,
            days if after.get("auto_purge", True) else None,
        )

    def forget_sweeps(self) -> None:
        """Statistics switched on again in the file: nothing compiled since is cleared.

        The sweep only clears what came between switching off and the restart.
        """
        off, data = recorder_config.CUSTOMIZE_KEY, self._c.store.data
        for entity_id in set(data.package_written.get(off) or []) - set(
            self._c.package_found.get(off) or []
        ):
            if data.stats_off_sweep.pop(entity_id, None) is not None:
                self._c.store.schedule_save()

    def status(self) -> RecorderStatus:
        """Status of tiers/exclusions/settings incl. pending restart."""
        data = self._c.store.data
        # what a restart changes: the file as it is now against the one at the start,
        # whoever wrote it. What the store says was written can differ for good.
        written = recorder_config.block_items(self._c.package_found)
        at_start = recorder_config.block_items(self._c.package_at_start)
        if not self._c.packages.available:
            # nothing is read from the file: no restart helps, the packages line does
            written = at_start = set()
        desired = recorder_config.block_items(self.desired_block())
        instance = get_instance(self._c.hass)
        return {
            "packages": self._c.packages.as_dict(),
            "excluded_count": len(data.excluded),
            "rule_excluded_count": len(data.rule_excluded),
            "core_entity_options": self._c.core_entity_options,
            "retention_count": len(data.retention),
            "restart_required": written != at_start,
            "not_taken_over": self.not_taken_over(),
            "pending_restart": sorted(written ^ at_start),
            "unwritten": sorted(desired ^ written),
            "file_edited": self.file_edited(),
            "yaml_filters": self._c.yaml_filters,
            "keep_days": self._c.standard_days(),
            "tiers": dict(RETENTION_TIERS),
            "filters": {k: data.filters.get(k, []) for k in recorder_config.FILTER_KEYS},
            "exclusion_orphans": self.exclusion_orphans(),
            "settings": self.settings_shown(),
            "locked_settings": self._c.keep_longer.locked_settings(),
            "keep_longer": self._c.keep_longer.status(),
            "effective_settings": {
                "purge_keep_days": self._c.standard_days(),
                "commit_interval": instance.commit_interval,
                "auto_purge": instance.auto_purge,
                "auto_repack": instance.auto_repack,
            },
        }

    async def async_look_who_waits(self) -> None:
        """Whether an automatic write still waits, with the file as it is now."""
        written = self._c.store.data.package_written
        self._write_waits = (
            self._write_waits
            and self.desired_block() != written
            and not await self._c.hass.async_add_executor_job(
                recorder_config.holds_only, self._c.packages, written
            )
        )

    def _kept_by_hand(self, desired: dict[str, Any], decided: Collection[str]) -> dict[str, Any]:
        """What was set by hand in the file and keeps more history than ``desired``.

        A change in the panel writes the file without a word about it, and
        after the restart the history would be gone. It stays until the repair
        is answered, or until this very setting is changed (``decided``).
        """
        found = self._set_by_hand(decided)
        kept: dict[str, Any] = {}
        days = "purge_keep_days"
        if days in found and found[days] > int(desired.get(days) or HA_DEFAULT_KEEP_DAYS):
            kept[days] = found[days]
        if not found.get("auto_purge", True):
            kept["auto_purge"] = False
        return kept

    def _set_by_hand(self, decided: Collection[str] = ()) -> dict[str, Any]:
        """The settings in the file that nobody chose here and no repair has settled."""
        found = recorder_config.block_settings(self._c.package_found)
        written = recorder_config.block_settings(self._c.store.data.package_written)
        return {
            k: v
            for k, v in found.items()
            if v != written.get(k) and k not in decided and k not in self._c.locked_settings
        }

    def settings_shown(self) -> dict[str, Any]:
        """The settings for the panel's form, with what was set by hand and stays."""
        return {
            **self._c.store.data.settings,
            **self._kept_by_hand(self.desired_block(), ()),
        }

    def _raised_standard(self, desired: dict[str, Any], decided: Collection[str]) -> bool:
        """Take over a number raised by hand when an entity is kept as long or longer.

        The file then gets the entity's number, and the one set by hand would
        be gone from it without a word: everything else would be cut to the
        old standard. It becomes the standard instead.
        """
        data = self._c.store.data
        days = self._set_by_hand(decided).get("purge_keep_days")
        if (
            days is None
            or not self._c.keep_longer.recorder_setting()
            or not int(data.settings.get("purge_keep_days") or HA_DEFAULT_KEEP_DAYS)
            < days
            <= int(desired["purge_keep_days"])
        ):
            return False
        _LOGGER.warning(
            "purge_keep_days: %s was set by hand in the recorder package file; it is "
            "the standard now, and entities with a longer retention keep theirs",
            days,
        )
        data.settings["purge_keep_days"] = data.standard_days = days
        return True

    async def async_sync_package(
        self, *, force: bool = False, automatic: bool = False, decided: Collection[str] = ()
    ) -> bool:
        """Write the package file if it differs. False when packages are missing.

        One write at a time, each with the settings as they are when its turn
        comes: several renames at once (a device renamed with its entities)
        must not write over each other. ``force`` writes also over a file
        edited by hand while nothing changed here; ``automatic`` never does.
        ``decided``: settings the user has just chosen in the panel.
        """
        async with self._package_lock:
            return await self._async_sync_package(force, automatic, decided)

    async def async_add_days(self, days: int) -> bool:
        """Put the number of days an entity needs into the file. False: nothing to write to.

        Nobody was asked: in a file edited by hand only this line comes in, the
        rest waits for the repair.
        """
        async with self._package_lock:
            data, packages = self._c.store.data, self._c.packages
            if self._c.store.closed or not packages.available:
                return False
            run = self._c.hass.async_add_executor_job
            if await run(recorder_config.holds_only, packages, data.package_written) or not (
                await run(recorder_config.add_days, packages, days)
            ):
                return await self._async_sync_package(force=True, automatic=False)
            _LOGGER.warning(
                "purge_keep_days: %s was added to %s, which was edited by hand: without it "
                "the recorder would keep %s days",
                days,
                packages.file,
                HA_DEFAULT_KEEP_DAYS,
            )
            await self._c.async_read_package()
            data.package_written = {**data.package_written, "purge_keep_days": days}
            self._write_waits = self.desired_block() != data.package_written
            self._c.days_to_write = False
            self._c.store.schedule_save()
            return True

    async def _async_sync_package(
        self, force: bool, automatic: bool, decided: Collection[str] = ()
    ) -> bool:
        if self._c.store.closed:
            # unloaded (a reload, the removal): the next instance writes the file
            return False
        data = self._c.store.data
        desired = self.desired_block()
        available = self._c.packages.available
        if (
            not force
            # chosen once more, over what stands in the file
            and not (decided and available)
            and recorder_config.block_items(desired)
            == recorder_config.block_items(data.package_written)
            and desired == data.package_written
        ):
            self._write_waits = False
            return True
        if not available:
            return False
        await self._c.async_read_package()
        if automatic and not await self._c.hass.async_add_executor_job(
            recorder_config.holds_only, self._c.packages, data.package_written
        ):
            self._write_waits = True
            _LOGGER.warning(
                "%s was edited by hand and is not written; see Settings > Repairs",
                self._c.packages.file,
            )
            return True
        if not force and self._raised_standard(desired, decided):
            desired = self.desired_block()
        kept = {} if force else self._kept_by_hand(desired, decided)
        copy = await self._c.hass.async_add_executor_job(
            recorder_config.keep_edited, self._c.packages, {**data.package_written, **kept}
        )
        if copy:
            _LOGGER.warning("The recorder package file was edited by hand; it is kept as %s", copy)
        await self._c.hass.async_add_executor_job(
            recorder_config.write_package, self._c.packages, {**desired, **kept}
        )
        self.forget_sweeps()
        self._write_waits = self._c.days_to_write = False
        # what was kept differs from what counts as written: the repair stays
        self._c.package_found = {**desired, **kept}
        data.package_written = desired
        data.excluded_written = list(data.excluded)
        self._c.store.schedule_save()
        return True

    async def async_apply(
        self,
        *,
        filters: dict[str, list[str]] | None = None,
        settings: dict[str, Any] | None = None,
        log: bool = True,
    ) -> SettingsApplied:
        """Change exclusion filters and/or global recorder settings.

        ``log`` off: the caller writes the activity itself (settings_copy.py).
        """
        data = self._c.store.data
        if filters is not None and (unknown := set(filters) - set(recorder_config.FILTER_KEYS)):
            raise HomeAssistantError(f"Unknown filter {', '.join(sorted(unknown))}")
        before = data.settings.get("purge_keep_days")
        standard = None
        # the form sends all settings: only those that differ from what it showed were chosen
        shown = self.settings_shown()
        decided = frozenset(k for k, v in (settings or {}).items() if v != shown.get(k))
        if settings is not None:
            # all of it is checked before any of it changes
            try:
                settings, standard = self._c.keep_longer.split_standard(settings)
                if (
                    before
                    and "purge_keep_days" not in settings
                    and "purge_keep_days" not in self._c.locked_settings
                ):
                    # a form opened before the number was stored here: not cleared (that is None)
                    settings = {**settings, "purge_keep_days": before}
                settings = recorder_config.validate_settings(settings, set(self._c.locked_settings))
            except ValueError as err:
                raise HomeAssistantError(str(err)) from err
        if filters is not None:
            data.filters = {
                key: sorted({str(v).strip() for v in values if str(v).strip()})
                for key, values in filters.items()
            }
        if settings is not None:
            data.settings = settings
            if standard is not None:
                self._c.keep_longer.set_standard(standard)
            elif "purge_keep_days" in self._c.locked_settings:
                pass  # not set here: the standard is not this setting
            elif data.settings.get("purge_keep_days") != before:
                # only a change of this number, not every save, moves the standard
                self._c.keep_longer.set_standard(data.settings.get("purge_keep_days"))
        self._c.store.schedule_save()
        written = await self.async_sync_package(decided=decided)
        if log:
            self._c.store.log("recorder_changes", 0, {"settings": True})
        await self._c.async_refresh()
        status = self.status()
        return {
            "packages_missing": not written,
            "restart_required": status["restart_required"],
            "status": status,
        }

    def exclusion_orphans(self) -> ExclusionOrphans:
        """Our exclusions that match nothing that exists any more."""
        known = self._c.known_entities()
        data = self._c.store.data
        domains = {e.split(".", 1)[0] for e in known}
        globs = [
            g for g in data.filters.get("entity_globs", []) if not any(fnmatch(e, g) for e in known)
        ]
        return {
            "entities": sorted(e for e in data.excluded if e not in known),
            "domains": sorted(d for d in data.filters.get("domains", []) if d not in domains),
            "entity_globs": sorted(globs),
        }

    async def async_remove_exclusion_orphans(self) -> OrphansRemoved:
        """Drop exclusions that match nothing."""
        orphans = self.exclusion_orphans()
        data = self._c.store.data
        data.excluded = [e for e in data.excluded if e not in orphans["entities"]]
        keys: tuple[Literal["domains", "entity_globs"], ...] = ("domains", "entity_globs")
        for key in keys:
            data.filters[key] = [v for v in data.filters.get(key, []) if v not in orphans[key]]
        self._c.store.schedule_save()
        written = await self.async_sync_package()
        await self._c.async_refresh()
        return {
            "removed": sum(
                map(len, (orphans["entities"], orphans["domains"], orphans["entity_globs"]))
            ),
            "packages_missing": not written,
        }

    # ---- GUI Recorder's exclusions -------------------------------------------

    async def _gui_recorder_excluded(self) -> list[str]:
        store: Store[dict[str, Any]] = Store(self._c.hass, 1, GUI_RECORDER_STORE)
        stored = await store.async_load()
        found = stored.get("excluded_entities") if isinstance(stored, dict) else None
        # a foreign file: only a list of entity ids counts, never the letters of a string
        if not isinstance(found, list):
            return []
        return sorted({e for e in found if isinstance(e, str) and valid_entity_id(e)})

    async def async_gui_recorder_preview(self) -> GuiRecorder:
        """GUI Recorder's exclusions, each judged before the import.

        ``take``: nothing speaks against it. ``record``: Storage Manager
        recommends recording it again, with the reasons (the Energy dashboard,
        a statistics card or a card's history needs it, a history helper reads
        it, a custom card of an unknown kind names it). ``unknown``: its use
        cannot be read now, so nothing is recommended. ``gone``: no such entity
        any more. ``already``: Storage Manager excludes it already.
        """
        excluded = await self._gui_recorder_excluded()
        known = self._c.known_entities()
        data = self._c.store.data
        alive = {e for e in excluded if e in known and e not in data.excluded}
        usage = await self._c.async_usage(alive) if alive else {}
        items: list[Judged] = []
        for entity_id in excluded:
            used = usage.get(entity_id)
            reasons = self._record_reasons(used) if used is not None else []
            if entity_id not in known:
                group = "gone"
            elif entity_id in data.excluded:
                group = "already"
            elif reasons:
                # what is known to need it counts, also while other use cannot be read
                group = "record"
            elif used is not None and used.unknown:
                group = "unknown"
            else:
                group = "take"
            items.append({"entity_id": entity_id, "group": group, "reasons": reasons})
        return {"items": items}

    @staticmethod
    def _record_reasons(used: EntityUsage) -> list[str]:
        """Why recording the entity again is better: what needs its history (known use only)."""
        return [
            reason
            for reason, applies in (
                # an Energy dashboard that cannot be read may need any total
                ("energy_maybe" if used.energy_unknown else "energy", used.energy),
                ("statistics", bool(used.statistics_cards)),
                ("history", used.min_days > 0),
                ("helper", bool(used.history_readers)),
                ("outside", used.outside_statistics),
                ("custom_card", bool(used.custom_cards)),
            )
            if applies
        ]

    async def async_import_gui_recorder(self, entity_ids: list[str]) -> Imported:
        """Take the chosen ones of GUI Recorder's exclusions over (none: the notice goes).

        Only entities GUI Recorder excludes are taken; nothing is deleted.
        """
        excluded = await self._gui_recorder_excluded()
        wanted = set(entity_ids)
        chosen = [e for e in excluded if e in wanted]
        result = await self._c.async_apply_recorder_changes(
            excluded={e: True for e in chosen}, purge_now=False
        )
        data = self._c.store.data
        if "gui_recorder" not in data.migrated_from:
            data.migrated_from.append("gui_recorder")
            self._c.store.schedule_save()
        return {**result, "imported": len(chosen)}

    def mark_migration_seen(self, source: str) -> None:
        """A switch-over notice was read: it does not show again."""
        data = self._c.store.data
        if source not in data.migrated_from:
            data.migrated_from.append(source)
            self._c.store.schedule_save()
