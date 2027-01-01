"""Repair issues and fix flows."""

from __future__ import annotations

from abc import abstractmethod
from typing import TYPE_CHECKING, Any, cast

from homeassistant.components.repairs import RepairsFlow
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import issue_registry as ir
from homeassistant.util import dt as dt_util

from . import errors as errors_mod
from . import purge_watch, recorder_config
from .cleanup import Preview
from .const import (
    CONF_FORECAST_DAYS,
    CONF_LOW_SPACE_PERCENT,
    CONF_NIGHTLY_THINNING,
    DOMAIN,
    ISSUE_ARCHIVE,
    ISSUE_DATABASE_DAMAGED,
    ISSUE_FILE_EDITED,
    ISSUE_FORECAST,
    ISSUE_HEAVY_WRITERS,
    ISSUE_INFLUX,
    ISSUE_KEEP_LAPSED,
    ISSUE_LOW_SPACE,
    ISSUE_NOT_TAKEN_OVER,
    ISSUE_PACKAGES,
    ISSUE_POST_DISABLE,
    ISSUE_PURGE_STUCK,
    ISSUE_RESTART,
    ISSUE_RULE_NOTICE,
    ISSUE_SCHEMA,
    ISSUE_STATISTICS_WAIT,
    ISSUE_THINNING,
    ISSUE_USAGE_DROPPED,
    PACKAGES_DOCS,
    PANEL_URL_PATH,
)
from .recorder_config import packages_snippet
from .recorder_settings import NotTakenOver
from .store import is_damaged

if TYPE_CHECKING:
    # typing only: Home Assistant 2025.12 does not have it yet
    from homeassistant.components.repairs import RepairsFlowResult

    from .coordinator import StorageCoordinator


def _gb(value: float) -> str:
    return f"{value / 1024**3:.1f}"


def _missing_settings(gone: NotTakenOver) -> str:
    """The recorder settings that are not in force, by their names in the YAML."""
    lines = []
    if days := gone.get("days"):
        lines.append(f"- *purge_keep_days*: {days['wanted']} → {days['running']}")
    if gone.get("entities"):
        lines.append(f"- *exclude*: {gone['entities']}")
    return "\n".join(lines)


# backups named in the repair form; the rest are counted
NAMED_BACKUPS = 5
# the same for the lines of an edited package file
NAMED_CHANGES = 20


@callback
def async_update_issues(hass: HomeAssistant, coordinator: StorageCoordinator) -> None:
    """Create or delete issues from the latest data."""
    data = coordinator.data
    if not data:
        return
    disk = data["disk"]
    free_pct = 100 - disk["percent_used"]
    reclaim = _gb(data["reclaimable"]["total"])

    if free_pct < float(coordinator.options[CONF_LOW_SPACE_PERCENT]):
        ir.async_create_issue(
            hass,
            DOMAIN,
            ISSUE_LOW_SPACE,
            is_fixable=True,
            severity=ir.IssueSeverity.ERROR if free_pct < 5 else ir.IssueSeverity.WARNING,
            translation_key=ISSUE_LOW_SPACE,
            translation_placeholders={
                "free": _gb(disk["free"]),
                "percent": f"{free_pct:.0f}",
                "reclaimable": reclaim,
            },
        )
    else:
        ir.async_delete_issue(hass, DOMAIN, ISSUE_LOW_SPACE)

    days = data["forecast"]["days_until_full"]
    if days is not None and days < float(coordinator.options[CONF_FORECAST_DAYS]):
        ir.async_create_issue(
            hass,
            DOMAIN,
            ISSUE_FORECAST,
            is_fixable=True,
            severity=ir.IssueSeverity.WARNING,
            translation_key=ISSUE_FORECAST,
            translation_placeholders={
                "days": f"{days:.0f}",
                "growth": f"{(data['forecast']['growth_per_day'] or 0) / 1024**2:.0f}",
                "reclaimable": reclaim,
            },
        )
    else:
        ir.async_delete_issue(hass, DOMAIN, ISSUE_FORECAST)

    recorder = data["recorder"]
    if recorder["restart_required"]:
        ir.async_create_issue(
            hass,
            DOMAIN,
            ISSUE_RESTART,
            is_fixable=True,
            severity=ir.IssueSeverity.WARNING,
            translation_key=ISSUE_RESTART,
            translation_placeholders={
                "count": str(recorder_config.change_count(recorder["pending_restart"]))
            },
        )
    else:
        ir.async_delete_issue(hass, DOMAIN, ISSUE_RESTART)

    if recorder["file_edited"]:
        ir.async_create_issue(
            hass,
            DOMAIN,
            ISSUE_FILE_EDITED,
            is_fixable=True,
            severity=ir.IssueSeverity.WARNING,
            translation_key=ISSUE_FILE_EDITED,
        )
    else:
        ir.async_delete_issue(hass, DOMAIN, ISSUE_FILE_EDITED)

    if recorder["not_taken_over"]:
        ir.async_create_issue(
            hass,
            DOMAIN,
            ISSUE_NOT_TAKEN_OVER,
            is_fixable=False,
            severity=ir.IssueSeverity.ERROR,
            translation_key=ISSUE_NOT_TAKEN_OVER,
            translation_placeholders={"settings": _missing_settings(recorder["not_taken_over"])},
        )
    else:
        ir.async_delete_issue(hass, DOMAIN, ISSUE_NOT_TAKEN_OVER)

    if recorder["unwritten"] and not recorder["packages"]["available"]:
        ir.async_create_issue(
            hass,
            DOMAIN,
            ISSUE_PACKAGES,
            is_fixable=True,
            severity=ir.IssueSeverity.WARNING,
            translation_key=ISSUE_PACKAGES,
            translation_placeholders={"snippet": packages_snippet(), "docs": PACKAGES_DOCS},
        )
    else:
        ir.async_delete_issue(hass, DOMAIN, ISSUE_PACKAGES)

    integrity = coordinator.store.data.integrity
    if integrity and is_damaged(integrity):
        details = list(integrity.get("details") or [])
        ir.async_create_issue(
            hass,
            DOMAIN,
            ISSUE_DATABASE_DAMAGED,
            is_fixable=False,
            severity=ir.IssueSeverity.ERROR,
            translation_key=ISSUE_DATABASE_DAMAGED,
            translation_placeholders={"details": "; ".join(details[:3]) or "-"},
            learn_more_url="https://www.home-assistant.io/integrations/recorder/#handling-disk-corruption-and-hardware-failures",
        )
    else:
        ir.async_delete_issue(hass, DOMAIN, ISSUE_DATABASE_DAMAGED)

    schema = coordinator.schema
    # columns missing: a repair; a check that could not run is retried with
    # every update and shown in the panel only
    if schema is not None and not schema["ok"] and schema["missing"]:
        ir.async_create_issue(
            hass,
            DOMAIN,
            ISSUE_SCHEMA,
            is_fixable=False,
            severity=ir.IssueSeverity.WARNING,
            translation_key=ISSUE_SCHEMA,
            translation_placeholders={
                "missing": ", ".join(schema["missing"][:8]),
                "version": str(schema.get("version") or "-"),
            },
        )
    else:
        ir.async_delete_issue(hass, DOMAIN, ISSUE_SCHEMA)

    if coordinator.thinning_paused():
        # from 1.x with the rotation on: nightly thinning waits for a yes
        ir.async_create_issue(
            hass,
            DOMAIN,
            ISSUE_THINNING,
            is_fixable=True,
            severity=ir.IssueSeverity.WARNING,
            translation_key=ISSUE_THINNING,
        )
    else:
        ir.async_delete_issue(hass, DOMAIN, ISSUE_THINNING)

    writers = coordinator.store.data.heavy_writers or []
    if writers:
        ir.async_create_issue(
            hass,
            DOMAIN,
            ISSUE_HEAVY_WRITERS,
            is_fixable=False,
            severity=ir.IssueSeverity.WARNING,
            translation_key=ISSUE_HEAVY_WRITERS,
            translation_placeholders={
                "count": str(len(writers)),
                "entities": ", ".join(
                    f"{w['entity_id']}: {w['before'] if w['before'] is not None else '–'}"
                    f" → {w['per_day']} /24 h"
                    for w in writers[:5]
                ),
            },
        )
    else:
        ir.async_delete_issue(hass, DOMAIN, ISSUE_HEAVY_WRITERS)

    purge = coordinator.purge_watch.status()
    cause = purge.get("cause") if purge else None
    # a damaged database has an issue of its own, which says what to do
    if purge and purge["state"] == purge_watch.STUCK and cause != purge_watch.DAMAGED:
        ir.async_create_issue(
            hass,
            DOMAIN,
            ISSUE_PURGE_STUCK,
            is_fixable=False,
            severity=ir.IssueSeverity.WARNING,
            translation_key=f"{ISSUE_PURGE_STUCK}_{cause}" if cause else ISSUE_PURGE_STUCK,
            translation_placeholders={
                "days": str(purge["days"]),
                "keep": str(purge["keep_days"]),
            },
        )
    else:
        ir.async_delete_issue(hass, DOMAIN, ISSUE_PURGE_STUCK)

    check = coordinator.store.data.usage_check
    if "low" in check:
        ir.async_create_issue(
            hass,
            DOMAIN,
            ISSUE_USAGE_DROPPED,
            is_fixable=False,
            severity=ir.IssueSeverity.WARNING,
            translation_key=ISSUE_USAGE_DROPPED,
            translation_placeholders={
                "now": str(check.get("last", check["low"])),
                "before": str(check["base"]),
            },
        )
    else:
        ir.async_delete_issue(hass, DOMAIN, ISSUE_USAGE_DROPPED)

    waiting = coordinator.group_rules.waiting()
    if waiting:
        ir.async_create_issue(
            hass,
            DOMAIN,
            ISSUE_RULE_NOTICE,
            is_fixable=False,
            severity=ir.IssueSeverity.WARNING,
            translation_key=ISSUE_RULE_NOTICE,
            translation_placeholders={
                "count": str(len(waiting)),
                "entities": ", ".join(entity_id for entity_id, _ in waiting[:5])
                + (", …" if len(waiting) > 5 else ""),
            },
        )
    else:
        ir.async_delete_issue(hass, DOMAIN, ISSUE_RULE_NOTICE)

    lapsed = [item for item in coordinator.keep_longer.lapsed() if not item["let"]]
    if lapsed:
        ir.async_create_issue(
            hass,
            DOMAIN,
            ISSUE_KEEP_LAPSED,
            is_fixable=False,
            severity=ir.IssueSeverity.WARNING,
            translation_key=ISSUE_KEEP_LAPSED,
            translation_placeholders={
                "count": str(sum(len(item["entity_ids"]) for item in lapsed)),
                "names": ", ".join(item["name"] for item in lapsed[:5])
                + (", …" if len(lapsed) > 5 else ""),
                "panel": f"/{PANEL_URL_PATH}#rules",
            },
        )
    else:
        ir.async_delete_issue(hass, DOMAIN, ISSUE_KEEP_LAPSED)

    old = coordinator.store.data.stats_waiting
    if old:
        ir.async_create_issue(
            hass,
            DOMAIN,
            ISSUE_STATISTICS_WAIT,
            is_fixable=False,
            severity=ir.IssueSeverity.WARNING,
            translation_key=ISSUE_STATISTICS_WAIT,
            translation_placeholders={
                "count": str(len(old)),
                "statistics": ", ".join(old[:5]) + (", …" if len(old) > 5 else ""),
            },
        )
    else:
        ir.async_delete_issue(hass, DOMAIN, ISSUE_STATISTICS_WAIT)

    if coordinator.influx.failing_long():
        ir.async_create_issue(
            hass,
            DOMAIN,
            ISSUE_INFLUX,
            is_fixable=False,
            severity=ir.IssueSeverity.WARNING,
            translation_key=ISSUE_INFLUX,
            translation_placeholders={"panel": f"/{PANEL_URL_PATH}#database"},
        )
    else:
        ir.async_delete_issue(hass, DOMAIN, ISSUE_INFLUX)

    archive = coordinator.influx.archive
    if archive.failing_long():
        deadline = archive.deadline()
        ir.async_create_issue(
            hass,
            DOMAIN,
            ISSUE_ARCHIVE,
            is_fixable=False,
            severity=ir.IssueSeverity.WARNING,
            translation_key=ISSUE_ARCHIVE if deadline else f"{ISSUE_ARCHIVE}_held",
            translation_placeholders={
                "panel": f"/{PANEL_URL_PATH}#database",
                "date": dt_util.as_local(dt_util.utc_from_timestamp(deadline)).date().isoformat()
                if deadline
                else "",
            },
        )
    else:
        ir.async_delete_issue(hass, DOMAIN, ISSUE_ARCHIVE)

    _post_disable_issues(hass, coordinator)


def _post_disable_ids(hass: HomeAssistant) -> set[str]:
    """Issue ids of the post-disable hints that exist now."""
    prefix = f"{ISSUE_POST_DISABLE}_"
    return {
        issue_id
        for (domain, issue_id) in ir.async_get(hass).issues
        if domain == DOMAIN and issue_id.startswith(prefix)
    }


@callback
def _post_disable_issues(hass: HomeAssistant, coordinator: StorageCoordinator) -> None:
    """One hint per watch with a failed neighbour; gone when it works again."""
    wanted = set()
    for watch in coordinator.data.get("post_disable") or []:
        issue_id = f"{ISSUE_POST_DISABLE}_{watch['id']}"
        wanted.add(issue_id)
        ir.async_create_issue(
            hass,
            DOMAIN,
            issue_id,
            is_fixable=True,
            severity=ir.IssueSeverity.WARNING,
            translation_key=ISSUE_POST_DISABLE,
            translation_placeholders={
                "integration": str(watch["title"]),
                "disabled": coordinator.watch.names(watch["disabled"]),
                "failed": coordinator.watch.names(watch["failed"]),
            },
            data={"watch": watch["id"]},
        )
    for issue_id in _post_disable_ids(hass) - wanted:
        ir.async_delete_issue(hass, DOMAIN, issue_id)


@callback
def async_clear_issues(hass: HomeAssistant) -> None:
    """Delete all issues of this integration."""
    for issue_id in (
        ISSUE_LOW_SPACE,
        ISSUE_FORECAST,
        ISSUE_RESTART,
        ISSUE_PACKAGES,
        ISSUE_FILE_EDITED,
        ISSUE_NOT_TAKEN_OVER,
        ISSUE_DATABASE_DAMAGED,
        ISSUE_HEAVY_WRITERS,
        ISSUE_ARCHIVE,
        ISSUE_INFLUX,
        ISSUE_PURGE_STUCK,
        ISSUE_SCHEMA,
        ISSUE_STATISTICS_WAIT,
        ISSUE_THINNING,
        ISSUE_USAGE_DROPPED,
        ISSUE_RULE_NOTICE,
        ISSUE_KEEP_LAPSED,
        *_post_disable_ids(hass),
    ):
        ir.async_delete_issue(hass, DOMAIN, issue_id)


def _failed(flow: RepairsFlow, err: HomeAssistantError) -> RepairsFlowResult:
    """The action did not work: say why in the dialog, not as an error page."""
    try:
        with errors_mod.for_people():  # a short key becomes its text
            raise err
    except HomeAssistantError as shown:
        message = str(shown)
    return flow.async_abort(reason="failed", description_placeholders={"error": message})


def _coordinator(hass: HomeAssistant) -> StorageCoordinator | None:
    entries = hass.config_entries.async_loaded_entries(DOMAIN)
    return cast("StorageCoordinator", entries[0].runtime_data) if entries else None


class AskFirstFlow(RepairsFlow):
    """A repair that shows its question before it does anything.

    Home Assistant opens a flow with the issue's id as the input of the first
    step. Taken for the answer, opening the repair would already carry it out.
    """

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> RepairsFlowResult:
        """The question when opened, then the answer to it."""
        return await self.async_ask(None if "issue_id" in (user_input or {}) else user_input)

    @abstractmethod
    async def async_ask(self, user_input: dict[str, Any] | None) -> RepairsFlowResult:
        """None: show the form; otherwise it was confirmed."""


class CleanupRepairFlow(RepairsFlow):
    """Offer the safe cleanup with a preview."""

    def __init__(self) -> None:
        """Initialize."""
        self._preview: Preview = {}
        self._targets: list[str] = []

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> RepairsFlowResult:
        """Show preview."""
        coordinator = _coordinator(self.hass)
        if coordinator is None:
            return self.async_abort(reason="not_loaded")
        self._targets = coordinator.safe_targets()
        try:
            self._preview = await coordinator.async_preview(self._targets)
        except HomeAssistantError as err:
            return _failed(self, err)
        return await self.async_step_confirm()

    async def async_step_confirm(
        self, user_input: dict[str, Any] | None = None
    ) -> RepairsFlowResult:
        """Run cleanup after confirmation."""
        coordinator = _coordinator(self.hass)
        if coordinator is None:
            return self.async_abort(reason="not_loaded")
        if not self._preview.get("total"):
            return self.async_abort(
                reason="nothing_to_clean",
                description_placeholders={"panel": f"/{PANEL_URL_PATH}"},
            )
        if user_input is not None:
            try:
                # only what this form summed up: a backup or a file that came
                # since waits for the next time
                await coordinator.async_clean(self._targets, plan_id=self._preview.get("plan_id"))
            except HomeAssistantError as err:
                if str(err) != "plan_expired":
                    return _failed(self, err)
                # left open too long: the numbers again, then the question again
                return await self.async_step_init()
            return self.async_create_entry(data={})
        language = self.hass.config.language
        backups = self._preview.get("backups", {})
        items = backups.get("items", [])
        # every backup that goes is named (up to a few), with its date
        names = ", ".join(f"{b['name']} ({str(b['date'])[:10]})" for b in items[:NAMED_BACKUPS])
        if len(items) > NAMED_BACKUPS:
            names += f" … (+{len(items) - NAMED_BACKUPS})"
        return self.async_show_form(
            step_id="confirm",
            description_placeholders={
                "free": errors_mod.human_size(coordinator.data["disk"]["free"], language),
                "percent": f"{100 - coordinator.data['disk']['percent_used']:.0f}",
                "backups": errors_mod.human_size(backups.get("bytes", 0), language),
                "backup_count": str(len(items)),
                "backup_names": names or "–",
                "files": errors_mod.human_size(
                    self._preview.get("files", {}).get("bytes", 0), language
                ),
                "panel": f"/{PANEL_URL_PATH}",
            },
        )


class RestartRepairFlow(AskFirstFlow):
    """Restart Home Assistant to apply recorder exclusions."""

    async def async_ask(self, user_input: dict[str, Any] | None) -> RepairsFlowResult:
        """Confirm restart."""
        if user_input is not None:
            try:
                await self.hass.services.async_call("homeassistant", "restart", {}, blocking=False)
            except HomeAssistantError as err:
                return _failed(self, err)
            return self.async_create_entry(data={})
        coordinator = _coordinator(self.hass)
        pending = coordinator.recorder_status()["pending_restart"] if coordinator else []
        count = recorder_config.change_count(pending)
        return self.async_show_form(step_id="init", description_placeholders={"count": str(count)})


class FileEditedRepairFlow(AskFirstFlow):
    """Write the package file again after an edit by hand: shown first, never on its own."""

    def __init__(self) -> None:
        """Nothing shown yet."""
        self._shown: dict[str, str] | None = None

    async def async_ask(self, user_input: dict[str, Any] | None) -> RepairsFlowResult:
        """Show what changes; on confirm, write the file."""
        coordinator = _coordinator(self.hass)
        if coordinator is None:
            return self.async_abort(reason="not_loaded")
        # as the file is now: it can have been edited since the start
        await coordinator.async_look_at_package()
        if (file := coordinator.packages.file) is None:
            return self.async_abort(reason="no_packages")
        settings = coordinator.recorder_settings
        if not settings.file_edited() and not settings.file_changes():
            await coordinator.async_refresh()
            return self.async_abort(reason="as_written")
        now, then = settings.days_now_and_after()
        changes = settings.file_changes()
        # the settings come first, and the number of days has a line of its own
        lines = changes[:NAMED_CHANGES]
        if len(changes) > NAMED_CHANGES:
            lines.append(f"… (+{len(changes) - NAMED_CHANGES})")
        placeholders = {
            "changes": "\n".join(lines) or "–",
            "file": file.name,
            "now": "∞" if now is None else str(now),
            "then": "∞" if then is None else str(then),
        }
        if user_input is None or placeholders != self._shown:
            # first, or not what was confirmed any more: the question again
            errors = {"base": "changed"} if user_input is not None else {}
            self._shown = placeholders
            return self.async_show_form(
                step_id="init", description_placeholders=placeholders, errors=errors
            )
        try:
            await coordinator.async_rewrite_package()
        except (HomeAssistantError, OSError) as err:
            return _failed(self, HomeAssistantError(str(err)))
        return self.async_create_entry(data={})


class ThinningRepairFlow(AskFirstFlow):
    """Agree that the rotation thins out local backups every night (from 1.x)."""

    async def async_ask(self, user_input: dict[str, Any] | None) -> RepairsFlowResult:
        """Say what goes every night; on confirm, switch it on."""
        coordinator = _coordinator(self.hass)
        if coordinator is None:
            return self.async_abort(reason="not_loaded")
        if user_input is not None:
            entry = coordinator.config_entry
            self.hass.config_entries.async_update_entry(
                entry, options={**entry.options, CONF_NIGHTLY_THINNING: True}
            )
            return self.async_create_entry(data={})
        plan = coordinator.thinning_preview({})
        return self.async_show_form(
            step_id="init",
            description_placeholders={
                "count": str(plan["count"]),
                "only_here": str(plan["only_here"]),
                "panel": f"/{PANEL_URL_PATH}",
            },
        )


class PackagesRepairFlow(AskFirstFlow):
    """Show the packages include for the user to add; never edit their YAML.

    configuration.yaml is the user's file: an append can break a layout with
    anchors, !include splits or comments. The flow shows the lines, and once
    they are there it writes Storage Manager's own package file.
    """

    async def async_ask(self, user_input: dict[str, Any] | None) -> RepairsFlowResult:
        """Show the lines; on confirm, check they are there."""
        errors: dict[str, str] = {}
        if user_input is not None:
            coordinator = _coordinator(self.hass)
            if coordinator is not None:
                try:
                    await coordinator.async_look_at_package()
                    if coordinator.packages.available:
                        await coordinator.async_apply_recorder_changes(purge_now=False)
                        return self.async_create_entry(data={})
                except (HomeAssistantError, OSError) as err:
                    return _failed(self, HomeAssistantError(str(err)))
            errors["base"] = "not_found"
        return self.async_show_form(
            step_id="init",
            description_placeholders={"snippet": packages_snippet(), "docs": PACKAGES_DOCS},
            errors=errors,
        )


class PostDisableRepairFlow(AskFirstFlow):
    """A neighbour failed after disabling: enable the entities again."""

    def __init__(self, watch_id: str) -> None:
        """Remember which watch the hint belongs to."""
        self._watch_id = watch_id

    async def async_ask(self, user_input: dict[str, Any] | None) -> RepairsFlowResult:
        """Show what is disabled and what failed; on confirm enable it again."""
        coordinator = _coordinator(self.hass)
        if coordinator is None:
            return self.async_abort(reason="not_loaded")
        watch = next((w for w in coordinator.watch.summary() if w["id"] == self._watch_id), None)
        if watch is None:
            return self.async_abort(reason="watch_gone")
        if user_input is not None:
            try:
                await coordinator.async_watch_enable(self._watch_id)
            except HomeAssistantError as err:
                return _failed(self, err)
            return self.async_create_entry(data={})
        return self.async_show_form(
            step_id="init",
            description_placeholders={
                "integration": str(watch["title"]),
                "disabled": coordinator.watch.names(watch["disabled"]),
                "failed": coordinator.watch.names(watch["failed"]),
            },
        )


async def async_create_fix_flow(
    hass: HomeAssistant, issue_id: str, data: dict[str, Any] | None
) -> RepairsFlow:
    """Create a fix flow for an issue."""
    if issue_id == ISSUE_RESTART:
        return RestartRepairFlow()
    if issue_id == ISSUE_FILE_EDITED:
        return FileEditedRepairFlow()
    if issue_id == ISSUE_PACKAGES:
        return PackagesRepairFlow()
    if issue_id == ISSUE_THINNING:
        return ThinningRepairFlow()
    if issue_id.startswith(f"{ISSUE_POST_DISABLE}_"):
        return PostDisableRepairFlow(str((data or {}).get("watch") or ""))
    return CleanupRepairFlow()
