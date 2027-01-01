"""Config and options flow for Storage Manager."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlow,
)
from homeassistant.core import callback
from homeassistant.helpers import selector

from . import explorer, notifications
from .compat import vol
from .const import (
    CONF_ANALYSIS_HOUR,
    CONF_BACKUP_BEFORE_DELETE,
    CONF_BACKUP_ROTATION,
    CONF_EXTRA_FOLDERS,
    CONF_FORECAST_DAYS,
    CONF_KEEP_DAILY,
    CONF_KEEP_MONTHLY,
    CONF_KEEP_WEEKLY,
    CONF_LOW_SPACE_PERCENT,
    CONF_NIGHTLY_RUN,
    CONF_NIGHTLY_THINNING,
    CONF_NOTIFY_BACKUPS,
    CONF_NOTIFY_DATABASE,
    CONF_NOTIFY_DISK,
    CONF_NOTIFY_SERVICES,
    CONF_NOTIFY_TEST,
    CONF_REQUIRE_OFFSITE,
    CONF_TARGETED_BACKUP,
    CONF_UPDATE_INTERVAL,
    DEFAULT_OPTIONS,
    DOMAIN,
    NAME,
    PANEL_URL_PATH,
)
from .errors import human_size

# what decides which local copies go
THINNING_NUMBERS = (CONF_KEEP_DAILY, CONF_KEEP_WEEKLY, CONF_KEEP_MONTHLY, CONF_REQUIRE_OFFSITE)


def _number(minimum: int, maximum: int, unit: str | None = None) -> selector.NumberSelector:
    config = selector.NumberSelectorConfig(
        min=minimum, max=maximum, step=1, mode=selector.NumberSelectorMode.BOX
    )
    if unit:
        config["unit_of_measurement"] = unit
    return selector.NumberSelector(config)


def _schema(options: dict[str, Any], services: list[str] | None = None) -> vol.Schema:
    o = {**DEFAULT_OPTIONS, **options}
    # the notify services there are, and those chosen before (a phone may be gone)
    chosen = list(o.get(CONF_NOTIFY_SERVICES) or [])
    choices = sorted({*(services or []), *chosen})
    return vol.Schema(
        {
            vol.Required(CONF_LOW_SPACE_PERCENT, default=o[CONF_LOW_SPACE_PERCENT]): _number(
                1, 50, "%"
            ),
            vol.Required(CONF_FORECAST_DAYS, default=o[CONF_FORECAST_DAYS]): _number(1, 90, "d"),
            vol.Required(
                CONF_BACKUP_ROTATION, default=o[CONF_BACKUP_ROTATION]
            ): selector.BooleanSelector(),
            vol.Required(CONF_KEEP_DAILY, default=o[CONF_KEEP_DAILY]): _number(1, 60),
            vol.Required(CONF_KEEP_WEEKLY, default=o[CONF_KEEP_WEEKLY]): _number(0, 52),
            vol.Required(CONF_KEEP_MONTHLY, default=o[CONF_KEEP_MONTHLY]): _number(0, 36),
            vol.Required(
                CONF_REQUIRE_OFFSITE, default=o[CONF_REQUIRE_OFFSITE]
            ): selector.BooleanSelector(),
            vol.Required(
                CONF_BACKUP_BEFORE_DELETE, default=o[CONF_BACKUP_BEFORE_DELETE]
            ): selector.BooleanSelector(),
            vol.Required(
                CONF_TARGETED_BACKUP, default=o[CONF_TARGETED_BACKUP]
            ): selector.BooleanSelector(),
            vol.Required(CONF_NIGHTLY_RUN, default=o[CONF_NIGHTLY_RUN]): selector.BooleanSelector(),
            vol.Required(CONF_UPDATE_INTERVAL, default=o[CONF_UPDATE_INTERVAL]): _number(
                5, 240, "min"
            ),
            vol.Required(CONF_ANALYSIS_HOUR, default=o[CONF_ANALYSIS_HOUR]): _number(0, 23, "h"),
            vol.Optional(
                CONF_EXTRA_FOLDERS, default=list(o.get(CONF_EXTRA_FOLDERS) or [])
            ): selector.TextSelector(selector.TextSelectorConfig(multiple=True)),
            vol.Optional(CONF_NOTIFY_SERVICES, default=chosen): selector.SelectSelector(
                selector.SelectSelectorConfig(
                    options=choices, multiple=True, mode=selector.SelectSelectorMode.DROPDOWN
                )
            ),
            vol.Required(CONF_NOTIFY_DISK, default=o[CONF_NOTIFY_DISK]): selector.BooleanSelector(),
            vol.Required(
                CONF_NOTIFY_BACKUPS, default=o[CONF_NOTIFY_BACKUPS]
            ): selector.BooleanSelector(),
            vol.Required(
                CONF_NOTIFY_DATABASE, default=o[CONF_NOTIFY_DATABASE]
            ): selector.BooleanSelector(),
            # not stored: a test message once the options are saved
            vol.Optional(CONF_NOTIFY_TEST, default=False): selector.BooleanSelector(),
        }
    )


def valid_option(key: str, value: Any, services: list[str]) -> bool:
    """Whether the form would take this value (settings_copy.py loads options from a file)."""
    if type(value) is not type(DEFAULT_OPTIONS.get(key, False)):
        return False
    field = next((s for k, s in _schema({}, services).schema.items() if str(k) == key), None)
    if field is None:
        return key == CONF_NIGHTLY_THINNING  # stored beside the form
    try:
        field(value)
    except vol.Invalid:
        return False
    return True


def _clean(user_input: dict[str, Any]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for key, value in user_input.items():
        out[key] = int(value) if isinstance(value, float) else value
    return out


def _thinning_after_save(before: Mapping[str, Any], chosen: Mapping[str, Any]) -> bool:
    """The nightly thinning after the options were saved."""
    was_on = bool(before.get(CONF_BACKUP_ROTATION))
    if chosen.get(CONF_BACKUP_ROTATION) and not was_on:
        return True  # switched on now, with the text that says what it does
    # without the key the options come from 1.x: no yes yet (see BackupThinning.paused)
    return bool(before.get(CONF_NIGHTLY_THINNING, False))


class StorageManagerConfigFlow(ConfigFlow, domain=DOMAIN):
    """Single-instance config flow."""

    VERSION = 1
    # 2: the rotation also thins out every night (see async_migrate_entry)
    MINOR_VERSION = 2

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Confirm setup."""
        await self.async_set_unique_id(DOMAIN)
        self._abort_if_unique_id_configured()
        if user_input is not None:
            return self.async_create_entry(title=NAME, data={}, options=dict(DEFAULT_OPTIONS))
        return self.async_show_form(step_id="user")

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        """Options."""
        return StorageManagerOptionsFlow()


class StorageManagerOptionsFlow(OptionsFlow):
    """Thresholds, backup rotation and schedule."""

    def __init__(self) -> None:
        """Nothing chosen yet."""
        self._chosen: dict[str, Any] = {}
        # the options when the question about the thinning was asked
        self._asked_with: dict[str, Any] = {}
        self._thinning: dict[str, str] = {}

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Manage options."""
        errors: dict[str, str] = {}
        if user_input is not None:
            folders = [
                f.strip().rstrip("/") or "/"
                for f in user_input.get(CONF_EXTRA_FOLDERS) or []
                if f.strip()
            ]
            for folder in folders:
                reason = await self.hass.async_add_executor_job(explorer.invalid_folder, folder)
                if reason is not None:
                    errors[CONF_EXTRA_FOLDERS] = f"folder_{reason}"
                    break
            test = bool(user_input.pop(CONF_NOTIFY_TEST, False))
            if not errors and test:
                errors = await self._test(list(user_input.get(CONF_NOTIFY_SERVICES) or []))
            if not errors:
                resolved = [
                    await self.hass.async_add_executor_job(explorer.resolve, f) for f in folders
                ]
                self._chosen = _clean(
                    {
                        **user_input,
                        CONF_EXTRA_FOLDERS: sorted(set(resolved)),
                        # switching the rotation on here, with the question that
                        # says what goes, is the yes; any other save keeps what was
                        # (after an update from 1.x: waiting for the yes in the
                        # repair issue)
                        CONF_NIGHTLY_THINNING: _thinning_after_save(
                            self.config_entry.options, user_input
                        ),
                    }
                )
                self._asked_with = dict(self.config_entry.options)
                if self._deletes_more():
                    return await self.async_step_thinning()
                return self.async_create_entry(data=self._chosen)
        return self._form(user_input or {}, errors)

    def _form(self, chosen: dict[str, Any], errors: dict[str, str]) -> ConfigFlowResult:
        """All options, with what was entered so far."""
        return self.async_show_form(
            step_id="init",
            data_schema=_schema(
                {**self.config_entry.options, **chosen}, notifications.targets(self.hass)
            ),
            errors=errors,
        )

    def _deletes_more(self) -> bool:
        """Whether the nightly thinning starts with these options, or takes more copies."""
        before, chosen = self.config_entry.options, self._chosen
        if not (chosen.get(CONF_BACKUP_ROTATION) and chosen[CONF_NIGHTLY_THINNING]):
            return False
        coordinator = getattr(self.config_entry, "runtime_data", None)
        plan, now = None, set()
        if coordinator is not None and coordinator.cached_value("backups"):
            plan = coordinator.thinning_preview(
                {k: chosen[k] for k in THINNING_NUMBERS if k in chosen}
            )
            now = {(b["name"], b["date"]) for b in coordinator.thinning_preview({})["backups"]}
        self._thinning = {
            "count": str(plan["count"]) if plan else "?",
            "size": human_size(plan["bytes"], self.hass.config.language) if plan else "?",
            "only_here": str(plan["only_here"]) if plan else "?",
            "panel": f"/{PANEL_URL_PATH}",
        }
        if not (before.get(CONF_BACKUP_ROTATION) and before.get(CONF_NIGHTLY_THINNING)):
            return True
        if plan is not None:
            return any((b["name"], b["date"]) not in now for b in plan["backups"])
        # the backups are not read yet: ask whenever fewer copies may stay
        old, new = ({**DEFAULT_OPTIONS, **o} for o in (before, chosen))
        return any(new[k] < old[k] for k in THINNING_NUMBERS)

    async def async_step_thinning(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Say what goes for good before the nightly thinning starts or takes more."""
        if user_input is not None:
            if dict(self.config_entry.options) != self._asked_with:
                # saved elsewhere (the panel) while the question was open
                return self._form({}, {"base": "options_changed"})
            shown = self._thinning
            if not self._deletes_more() or shown == self._thinning:
                return self.async_create_entry(data=self._chosen)
            # other backups by now: the question again, with the new numbers
        return self.async_show_form(
            step_id="thinning", data_schema=vol.Schema({}), description_placeholders=self._thinning
        )

    async def _test(self, services: list[str]) -> dict[str, str]:
        """Send the test message to the chosen services; an error when none took it."""
        if not services:
            return {CONF_NOTIFY_SERVICES: "notify_no_services"}
        coordinator = getattr(self.config_entry, "runtime_data", None)
        if coordinator is None:
            return {"base": "notify_not_loaded"}
        sent = await coordinator.notifier.async_test(services)
        return {} if sent else {CONF_NOTIFY_SERVICES: "notify_test_failed"}
