"""Notifications to phones and other notify services when something needs a look.

The disk almost full or full soon, the backup protection red, the database
damaged, the small backups failing: each is announced once when it starts, to the notify services
chosen in the options, in Home Assistant's language. It is announced again
only after it was gone for a day (COOL_DOWN): a value that wavers at a
threshold does not send a message every update. A problem that could not be
judged this time (the backup list not readable) keeps its state. A restart
does not repeat a message (the announced problems are stored). A problem
counts as announced only when a service took the message: when none did
(the only chosen phone's service registers late), it is tried again at the
next update. A service that fails, hangs (SEND_TIMEOUT)
or is missing does not stop the others. Checks never overlap: one asked for
while another runs is done right after it, so a problem is never sent twice.
"""

from __future__ import annotations

import asyncio
import logging
from typing import TYPE_CHECKING, Any

from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers.translation import async_get_translations
from homeassistant.util import dt as dt_util

from .const import (
    CONF_FORECAST_DAYS,
    CONF_NOTIFY_BACKUPS,
    CONF_NOTIFY_DATABASE,
    CONF_NOTIFY_DISK,
    CONF_NOTIFY_SERVICES,
    DOMAIN,
    PANEL_URL_PATH,
)

if TYPE_CHECKING:
    from .coordinator import StorageCoordinator

_LOGGER = logging.getLogger(__name__)

# notify services that are no phone or channel to choose
NOT_A_TARGET = frozenset({"persistent_notification", "send_message"})
# what is announced, and the option that switches it
PROBLEMS: dict[str, str] = {
    "low_space": CONF_NOTIFY_DISK,
    "disk_forecast": CONF_NOTIFY_DISK,
    "backups": CONF_NOTIFY_BACKUPS,
    "database_damaged": CONF_NOTIFY_DATABASE,
    "small_backups": CONF_NOTIFY_BACKUPS,
}
# a problem gone for this long is announced again when it comes back
COOL_DOWN = 24 * 3600
# the longest one notify service may take
SEND_TIMEOUT = 30


def _gb(value: float) -> str:
    return f"{value / 1024**3:.1f} GB"


def targets(hass: Any) -> list[str]:
    """The notify services there are to choose from (phones, channels)."""
    return sorted(set(hass.services.async_services_for_domain("notify")) - NOT_A_TARGET)


class Notifier:
    """Announces new problems to the chosen notify services."""

    def __init__(self, coordinator: StorageCoordinator) -> None:
        self._c = coordinator
        self._lock = asyncio.Lock()
        self._again = False
        # missing and failing services are named in the log once each, until they take a message
        self._missing: set[str] = set()
        self._failing: set[str] = set()

    def current(self) -> dict[str, dict[str, str]]:
        """The problems that are there now, with the values their message names."""
        data = self._c.data or {}
        if not data:
            return {}
        disk = data.get("disk") or {}
        total = float((data.get("reclaimable") or {}).get("total") or 0)
        # "can free 0.0 GB" helps nobody: then the message only points to the Cleanup tab
        reclaim = {"reclaimable": _gb(total)} if total >= 0.05 * 1024**3 else {}
        found: dict[str, dict[str, str]] = {}
        problems = set(data.get("problems") or [])
        if "low_space" in problems:
            found["low_space"] = {
                "free": _gb(disk.get("free") or 0),
                "percent": f"{100 - float(disk.get('percent_used') or 0):.0f}",
                **reclaim,
            }
        days = (data.get("forecast") or {}).get("days_until_full")
        if days is not None and days < float(self._c.options[CONF_FORECAST_DAYS]):
            # under half a day reads as "about 1", never "about 0"
            found["disk_forecast"] = {"days": str(max(1, round(days))), **reclaim}
        if "backups" in problems:
            found["backups"] = {}
        if "database_damaged" in problems:
            found["database_damaged"] = {}
        if "small_backups" in problems:
            found["small_backups"] = {}
        return found

    async def async_check(self) -> list[str]:
        """Announce what started since the last check; returns what was announced."""
        if self._lock.locked():
            # one check at a time: the running one looks again when it is done
            self._again = True
            return []
        async with self._lock:
            announced = await self._async_check_once()
            while self._again:
                self._again = False
                announced += await self._async_check_once()
        return announced

    async def _async_check_once(self) -> list[str]:
        services = list(self._c.options.get(CONF_NOTIFY_SERVICES) or [])
        now = self.current()
        unknown = set((self._c.data or {}).get("problems_unknown") or [])
        data = self._c.store.data
        before = dict(data.notified)
        state = dict(before)
        stamp = dt_util.utcnow().timestamp()
        for problem, gone in before.items():
            if problem in now:
                state[problem] = None  # there (again within the cool-down: no message)
            elif problem in unknown:
                continue  # not judged this time: as it was
            elif gone is None:
                state[problem] = stamp  # gone: the cool-down starts
            elif stamp - gone >= COOL_DOWN or stamp < gone:
                del state[problem]  # gone for a day (or the clock went back): may come again
        new: list[str] = []
        for problem, values in now.items():
            if problem in state or not services:
                continue
            if not self._c.options.get(PROBLEMS[problem], True):
                continue
            if await self._async_send(services, problem, values):
                state[problem] = None
                new.append(problem)
        if state != before:
            data.notified = state
            self._c.store.schedule_save()
        return new

    async def async_test(self, services: list[str] | None = None) -> list[str]:
        """Send a test message (to ``services``, else those of the options); returns who took it."""
        if services is None:
            services = list(self._c.options.get(CONF_NOTIFY_SERVICES) or [])
        if not services:
            raise ServiceValidationError(
                translation_domain=DOMAIN, translation_key="notify_no_services"
            )
        return await self._async_send(services, "test", {})

    async def _async_send(
        self, services: list[str], problem: str, placeholders: dict[str, str]
    ) -> list[str]:
        title, message = await self._texts(problem, placeholders)
        sent: list[str] = []
        for service in services:
            if not self._c.hass.services.has_service("notify", service):
                if service not in self._missing:
                    self._missing.add(service)
                    _LOGGER.warning("Notify service notify.%s is missing: skipped", service)
                continue
            payload: dict[str, Any] = {"title": title, "message": message}
            if service.startswith("mobile_app_"):
                # the app opens Storage Manager; a later message of the same kind replaces it
                payload["data"] = {"url": f"/{PANEL_URL_PATH}", "tag": f"{DOMAIN}_{problem}"}
            try:
                async with asyncio.timeout(SEND_TIMEOUT):
                    await self._c.hass.services.async_call(
                        "notify", service, payload, blocking=True
                    )
            except Exception:  # noqa: BLE001 - one phone (also one that hangs) must not stop the others
                # tried again at the next update: the reason in full once, then briefly
                if service in self._failing:
                    _LOGGER.debug("Notification to notify.%s failed again", service, exc_info=True)
                else:
                    self._failing.add(service)
                    _LOGGER.warning("Notification to notify.%s failed", service, exc_info=True)
                continue
            self._missing.discard(service)
            self._failing.discard(service)
            sent.append(service)
        return sent

    async def _texts(self, problem: str, placeholders: dict[str, str]) -> tuple[str, str]:
        """Title and message in Home Assistant's language."""
        # Home Assistant fills in English where its language has no text
        texts = await async_get_translations(
            self._c.hass, self._c.hass.config.language, "exceptions", {DOMAIN}
        )

        def text(key: str) -> str:
            value = texts.get(f"component.{DOMAIN}.exceptions.{key}.message", key)
            for name, replacement in placeholders.items():
                value = value.replace("{" + name + "}", replacement)
            return value

        message = text(f"notify_{problem}")
        if problem in ("low_space", "disk_forecast"):
            more = "notify_can_free" if "reclaimable" in placeholders else "notify_open_cleanup"
            message = f"{message} {text(more)}"
        return text(f"notify_{problem}_title"), message
