"""Home Assistant setup, options and token replacement."""

from datetime import date

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.core import callback
from homeassistant.helpers import selector
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import ApiError, AuthError, Client, clean_url
from .const import DOMAIN
from .model import GROUPS, PERIODS, timezone
from .periods import DEFAULT_PERIODS


def connection_schema(reauth=False):
    token = selector.TextSelector(
        selector.TextSelectorConfig(type=selector.TextSelectorType.PASSWORD)
    )
    if reauth:
        return vol.Schema({vol.Required("token"): token})
    return vol.Schema(
        {
            vol.Required("url"): selector.TextSelector(),
            vol.Required("token"): token,
            vol.Required("verify_ssl", default=True): bool,
        }
    )


def bounded(low, high):
    return vol.All(vol.Coerce(int), vol.Range(min=low, max=high))


def defaults(account):
    period = account.get("preferred_period")
    if period == "day":
        period = "today"
    return {
        "period": period if period in PERIODS else "month",
        "periods": list(DEFAULT_PERIODS),
        "track_limit": 10,
        "artist_limit": 10,
        "ranking": "number",
        "historical_start": "",
        "concurrency": 2,
        "request_timeout": 30,
        "verify_ssl": True,
        "persistent_cache": True,
        "retain_stale": True,
        "diagnostics": True,
        "completed_minutes": 1440,
        "taste_minutes": 1440,
        "ranking_limit": max(1, min(account["rank_limit"], 30)),
        "history_limit": 10,
        "groups": list(GROUPS),
        "active_minutes": 2,
        "idle_minutes": 30,
        "full_minutes": 60,
        "server_timezone": "Europe/Paris",
    }


def migrate_groups(groups):
    return list(
        dict.fromkeys(
            "historical_statistics"
            if key in {"listening_trends", "listening_habits"}
            else key
            for key in groups
        )
    )


def options_schema(settings):
    return vol.Schema(
        {
            vol.Required(
                "periods", default=settings["periods"]
            ): selector.SelectSelector(
                selector.SelectSelectorConfig(
                    options=list(PERIODS), multiple=True, translation_key="period"
                )
            ),
            vol.Required("track_limit", default=settings["track_limit"]): bounded(
                1, 500
            ),
            vol.Required("artist_limit", default=settings["artist_limit"]): bounded(
                1, 500
            ),
            vol.Required("ranking", default=settings["ranking"]): vol.In(
                ("number", "duration")
            ),
            vol.Required("historical_start", default=settings["historical_start"]): str,
            vol.Required("concurrency", default=settings["concurrency"]): bounded(1, 8),
            vol.Required(
                "request_timeout", default=settings["request_timeout"]
            ): bounded(5, 120),
            **{
                vol.Required(key, default=settings[key]): bool
                for key in ("verify_ssl", "persistent_cache", "retain_stale")
            },
            vol.Required("ranking_limit", default=settings["ranking_limit"]): bounded(
                1, 30
            ),
            vol.Required("history_limit", default=settings["history_limit"]): bounded(
                1, 20
            ),
            vol.Required("groups", default=settings["groups"]): selector.SelectSelector(
                selector.SelectSelectorConfig(
                    options=list(GROUPS), multiple=True, translation_key="groups"
                )
            ),
            vol.Required("active_minutes", default=settings["active_minutes"]): bounded(
                1, 60
            ),
            vol.Required("idle_minutes", default=settings["idle_minutes"]): bounded(
                1, 120
            ),
            vol.Required("full_minutes", default=settings["full_minutes"]): bounded(
                1, 1440
            ),
            vol.Required("server_timezone", default=settings["server_timezone"]): str,
        }
    )


class YourSpotifyConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Configure one account on one server."""

    VERSION = 1

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        return YourSpotifyOptionsFlow()

    async def _validate(self, url, token, verify_ssl=True):
        if not token:
            raise AuthError("invalid_auth")
        return await Client(
            async_get_clientsession(self.hass), url, token, verify_ssl=verify_ssl
        ).account()

    async def async_step_user(self, user_input=None):
        errors = {}
        if user_input is not None:
            try:
                url = clean_url(user_input["url"])
            except ValueError:
                errors["url"] = "invalid_url"
            else:
                token = user_input["token"].strip()
                try:
                    verify_ssl = user_input.get("verify_ssl", True)
                    account = await self._validate(url, token, verify_ssl)
                except ApiError as exc:
                    errors["base"] = self._error_key(exc)
                else:
                    await self.async_set_unique_id(f"{url}|{account['id']}")
                    self._abort_if_unique_id_configured()
                    return self.async_create_entry(
                        title=account["name"],
                        data={"url": url, "token": token, "account": account},
                        options={**defaults(account), "verify_ssl": verify_ssl},
                    )
        return self.async_show_form(
            step_id="user", data_schema=connection_schema(), errors=errors
        )

    async def async_step_reauth(self, entry_data):
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(self, user_input=None):
        errors = {}
        entry = self._get_reauth_entry()
        if user_input is not None:
            token = user_input["token"].strip()
            try:
                account = await self._validate(
                    entry.data["url"], token, entry.options.get("verify_ssl", True)
                )
            except ApiError as exc:
                errors["base"] = self._error_key(exc)
            else:
                if account["id"] == entry.data["account"]["id"]:
                    changed = self.hass.config_entries.async_update_entry(
                        entry, data={**entry.data, "token": token, "account": account}
                    )
                    if (
                        not changed
                        or entry.state is not config_entries.ConfigEntryState.LOADED
                    ):
                        self.hass.config_entries.async_schedule_reload(entry.entry_id)
                    return self.async_abort(reason="reauth_successful")
                errors["base"] = "wrong_account"
        return self.async_show_form(
            step_id="reauth_confirm",
            data_schema=connection_schema(reauth=True),
            errors=errors,
        )

    @staticmethod
    def _error_key(exc):
        if isinstance(exc, AuthError):
            return "invalid_auth"
        return (
            exc.code
            if exc.code in ("cannot_connect", "rate_limited")
            else "invalid_response"
        )


class YourSpotifyOptionsFlow(config_entries.OptionsFlow):
    """Adjust reporting and polling."""

    async def async_step_init(self, user_input=None):
        errors = {}
        current = {
            **defaults(self.config_entry.data["account"]),
            **self.config_entry.options,
        }
        current["groups"] = migrate_groups(current["groups"])
        if user_input is not None:
            current.update(user_input)
            if not current["periods"]:
                errors["periods"] = "select_period"
            historical_start = current["historical_start"].strip()
            if historical_start:
                try:
                    if (
                        date.fromisoformat(historical_start).isoformat()
                        != historical_start
                    ):
                        raise ValueError
                except ValueError:
                    errors["historical_start"] = "invalid_date"
            current["historical_start"] = historical_start
            zone = current["server_timezone"].strip()
            if not zone or timezone(zone, "UTC").key != zone:
                errors["server_timezone"] = "invalid_timezone"
            if current["active_minutes"] > min(
                current["idle_minutes"], current["full_minutes"]
            ):
                errors["base"] = "invalid_intervals"
            if current["idle_minutes"] > current["full_minutes"]:
                errors["base"] = "invalid_intervals"
            if not errors:
                current["server_timezone"] = zone
                current.pop("period", None)
                current.pop("diagnostics", None)
                current.pop("completed_minutes", None)
                current.pop("taste_minutes", None)
                return self.async_create_entry(title="", data=current)
        return self.async_show_form(
            step_id="init", data_schema=options_schema(current), errors=errors
        )
