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
import probatio as vol

from . import explorer, notifications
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
)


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
                return self.async_create_entry(
                    data=_clean(
                        {
                            **user_input,
                            CONF_EXTRA_FOLDERS: sorted(set(resolved)),
                            # switching the rotation on here, where the options say it
                            # thins out every night, is the yes; any other save keeps
                            # what was (after an update from 1.x: waiting for the yes
                            # in the repair issue)
                            CONF_NIGHTLY_THINNING: _thinning_after_save(
                                self.config_entry.options, user_input
                            ),
                        }
                    )
                )
        return self.async_show_form(
            step_id="init",
            data_schema=_schema(
                {**self.config_entry.options, **(user_input or {})},
                notifications.targets(self.hass),
            ),
            errors=errors,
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
