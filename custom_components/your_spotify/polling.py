"""Per-entry polling policy and cache management."""

import asyncio
from dataclasses import dataclass
from datetime import UTC, timedelta

from .api import ApiError, AuthError
from .model import (
    GROUPS,
    PATHS,
    InvalidPayload,
    iso,
    normalize,
    parse_iso,
    request,
    timezone,
)
from .periods import COMPLETED_PERIODS, REFRESH_MINUTES, SERIES, parts

CACHE_LIMIT = 256


@dataclass(frozen=True)
class Settings:
    period: str
    ranking_limit: int
    history_limit: int
    groups: tuple[str, ...]
    active_minutes: int
    idle_minutes: int
    full_minutes: int
    server_timezone: str
    periods: tuple[str, ...] = ()
    track_limit: int | None = None
    artist_limit: int | None = None
    ranking: str | None = None
    historical_start: str = ""
    concurrency: int = 2
    request_timeout: int = 30
    verify_ssl: bool = True
    persistent_cache: bool = True
    retain_stale: bool = True
    diagnostics: bool = True
    report_timezone: str | None = None
    completed_minutes: int = 1440
    taste_minutes: int = 1440


class Poller:
    def __init__(self, client, settings, account, saved=None):
        self.client = client
        self.settings = settings
        saved = saved or {}
        self.account = {**account, **saved.get("account", {})}
        self.cache = saved.get("datasets", {})
        self.probe = saved.get("probe")
        self.errors = {}
        self.backoff = {}
        self.rate_until = 0
        self.idle = 0
        self.auth_failed = False
        self.changed = False
        self.last_refresh = None
        self.last_success = saved.get("last_success")
        self.keys = {}
        self.rows = {}

    def snapshot(self):
        return {
            "account": self.account,
            "datasets": self.cache,
            "probe": self.probe,
            "last_success": self.last_success,
        }

    @property
    def zone(self):
        return timezone(self.account.get("timezone"), self.settings.server_timezone)

    def scopes(self):
        for group in self.settings.groups:
            for kind in GROUPS[group]:
                if not self.settings.periods or kind in ("history", "on_this_day"):
                    yield kind
                elif kind in SERIES:
                    for period, split in SERIES[kind]:
                        yield f"{kind}__{period}__{split}"
                else:
                    for period in self.settings.periods:
                        yield f"{kind}__{period}"

    def plan(self, now):
        zone = timezone(self.settings.report_timezone, self.zone.key)
        account = self.account
        if self.settings.historical_start:
            local = parse_iso(self.settings.historical_start).replace(tzinfo=zone)
            account = {**account, "first_listened_at": iso(local)}
        limits = {
            "top_tracks": self.settings.track_limit,
            "top_artists": self.settings.artist_limit,
        }
        plan = {}
        for dataset in self.scopes():
            kind, period, split = parts(dataset)
            plan[dataset] = request(
                kind,
                period or self.settings.period,
                now,
                account,
                self.zone if kind == "on_this_day" else zone,
                limits.get(kind) or self.settings.ranking_limit,
                self.settings.history_limit,
                split,
                self.settings.ranking,
            )
        return plan

    def minutes(self, dataset):
        kind, period, split = parts(dataset)
        if split:
            return {"hour": 15, "day": 60, "week": 60, "month": 360, "year": 360}[split]
        if period in COMPLETED_PERIODS:
            return self.settings.completed_minutes
        if kind == "taste":
            return self.settings.taste_minutes
        if kind == "on_this_day":
            return 1440
        if kind == "hours" and period:
            return max(15, REFRESH_MINUTES[period])
        return REFRESH_MINUTES[period] if period else self.settings.full_minutes

    def cached_view(self, now):
        self.keys = {dataset: key for dataset, (key, _) in self.plan(now).items()}
        self.rows = {
            dataset: self.cache[key]
            for dataset, key in self.keys.items()
            if key in self.cache
            and (
                self.settings.retain_stale
                or (dataset not in self.errors and "account" not in self.errors)
            )
        }
        return self.rows

    def interval(self, now):
        minutes = min(
            self.settings.idle_minutes,
            self.settings.active_minutes * 2 ** min(self.idle, 6),
        )
        seconds = minutes * 60
        zones = {self.zone, timezone(self.settings.report_timezone, self.zone.key)}
        midnights = []
        for zone in zones:
            local = now.astimezone(zone)
            tomorrow = (local + timedelta(days=1)).replace(
                hour=0, minute=0, second=0, microsecond=0
            )
            midnights.append((tomorrow.astimezone(UTC) - now).total_seconds())
        if not self.errors and not self.auth_failed:
            for dataset, key in self.keys.items():
                if dataset == "history" or key not in self.cache:
                    continue
                fetched = parse_iso(self.cache[key]["fetched_at"])
                if fetched:
                    due_in = (
                        fetched + timedelta(minutes=self.minutes(dataset)) - now
                    ).total_seconds()
                    if due_in > 0:
                        seconds = min(seconds, due_in)
        if self.rate_until > now.timestamp():
            seconds = max(seconds, min(120 * 60, self.rate_until - now.timestamp()))
        seconds = min(seconds, *midnights)
        return timedelta(seconds=max(1, seconds))

    def _error(self, dataset, error, now):
        self.errors[dataset] = error.code
        if error.retry_after:
            self.rate_until = max(self.rate_until, now.timestamp() + error.retry_after)
        attempts, _ = self.backoff.get(dataset, (0, 0))
        retry = min(1800, self.settings.active_minutes * 60 * 2 ** min(attempts, 5))
        self.backoff[dataset] = (attempts + 1, now.timestamp() + retry)

    def _success(self, dataset):
        self.errors.pop(dataset, None)
        self.backoff.pop(dataset, None)

    async def _account(self, now):
        previous = self.account
        try:
            account = await self.client.account()
            if previous["id"] != account["id"]:
                raise AuthError("wrong_account")
        except AuthError as exc:
            self.auth_failed = True
            self._error("account", exc, now)
            return False
        except ApiError as exc:
            self._error("account", exc, now)
            return False
        self.account = account
        self.last_success = iso(now)
        self.changed |= previous != account
        self._success("account")
        return any(
            previous.get(field) != account.get(field)
            for field in (
                "last_timestamp",
                "last_import",
                "first_listened_at",
                "timezone",
                "week_start",
                "metric",
            )
        )

    async def _fetch(self, dataset, params, now):
        try:
            kind = "history" if dataset == "history_probe" else parts(dataset)[0]
            payload = await self.client.get(f"/spotify/{PATHS[kind]}", params)
            return normalize(
                kind,
                payload,
                now.astimezone(self.zone).date().isoformat(),
                self.account.get("metric", "number"),
            )
        except ApiError as exc:
            self._error(dataset, exc, now)
        except (InvalidPayload, KeyError, TypeError, ValueError, OverflowError):
            self._error(dataset, ApiError("invalid_response"), now)
        return None

    def _record(self, dataset, key, value, now, activity):
        if value is not None:
            self.last_success = iso(now)
            self.cache[key] = {
                "value": value,
                "fetched_at": iso(now),
                "activity": activity,
            }
            self._success(dataset)
            self.changed = True

    async def refresh(self, now, force=False):
        self.changed = False
        self.last_refresh = iso(now)
        if self.auth_failed or now.timestamp() < self.rate_until:
            return self.cached_view(now)
        account_changed = await self._account(now)
        if self.auth_failed or now.timestamp() < self.rate_until:
            return self.cached_view(now)

        plan = self.plan(now)
        history_key, history_params = plan.get(
            "history", (None, {"number": 1, "offset": 0})
        )
        history = await self._fetch(
            "history" if history_key else "history_probe", history_params, now
        )
        if (
            self.errors.get("account") == "cannot_connect"
            and self.errors.get("history" if history_key else "history_probe")
            == "cannot_connect"
        ):
            self.idle = min(self.idle + 1, 6)
            return self.cached_view(now)
        if history is not None:
            newest = [history[0]["played_at"], history[0]["id"]] if history else []
            if newest != self.probe:
                self.probe = newest
                self.changed = True
                account_changed = True
            if history_key:
                self._record("history", history_key, history, now, self.activity)
            else:
                self._success("history_probe")

        self.idle = 0 if force or account_changed or self.errors else self.idle + 1
        activity = self.activity
        pending = []
        for dataset, (key, params) in plan.items():
            if dataset == "history":
                continue
            entry = self.cache.get(key)
            last_fetch = parse_iso(entry["fetched_at"]) if entry else None
            next_attempt = self.backoff.get(dataset, (0, 0))[1]
            kind, period, _ = parts(dataset)
            if kind == "overview" and last_fetch and period not in COMPLETED_PERIODS:
                day_changed = (
                    last_fetch.astimezone(self.zone).date()
                    != now.astimezone(self.zone).date()
                )
            else:
                day_changed = False
            cadence = timedelta(minutes=self.minutes(dataset))
            adaptive = (
                period
                and period not in COMPLETED_PERIODS
                and kind not in {"time_per", "songs_per", "hours", "taste", "calendar"}
            )
            changed_activity = bool(entry and entry.get("activity") != activity)
            reconciliation = cadence * (2 if adaptive else 1)
            due = (
                day_changed
                or not last_fetch
                or now - last_fetch >= reconciliation
                or (not self.settings.periods and changed_activity)
                or (adaptive and changed_activity and now - last_fetch >= cadence)
                or dataset in self.errors
            )
            if force or (now.timestamp() >= next_attempt and due):
                pending.append((dataset, key, params))

        for offset in range(0, len(pending), self.settings.concurrency):
            if now.timestamp() < self.rate_until:
                break
            batch = pending[offset : offset + self.settings.concurrency]
            results = await asyncio.gather(
                *(self._fetch(ds, params, now) for ds, _, params in batch)
            )
            for (dataset, key, _), value in zip(batch, results):
                self._record(dataset, key, value, now, activity)
        if self.errors:
            self.idle = 0
        if len(self.cache) > CACHE_LIMIT:
            protected = {key for key, _ in plan.values()}
            evictable = sorted(
                set(self.cache) - protected,
                key=lambda key: self.cache[key]["fetched_at"],
            )
            for key in evictable[: len(self.cache) - CACHE_LIMIT]:
                del self.cache[key]
        return self.cached_view(now)

    @property
    def activity(self):
        return [
            self.probe,
            self.account.get("last_timestamp"),
            self.account.get("last_import"),
        ]
