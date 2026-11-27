from __future__ import annotations

import asyncio
import logging

from datetime import datetime, timedelta, timezone

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError

from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.helpers.event import async_track_time_interval
from homeassistant.helpers.storage import Store

from .const import (
    DOMAIN,
    BAD_STATES,
    MONITORED_DOMAINS,
    DEFAULT_OPTIONS,
    STORAGE_VERSION,
    STORAGE_KEY,
    MAX_HISTORY,
    SIGNAL_UPDATE,
    CONF_EXCLUDE_LABEL,
    CONF_RELOAD_LABEL,
    CONF_SCAN_INTERVAL,
    CONF_FAILURE_DURATION,
    CONF_STARTUP_GRACE,
    CONF_COOLDOWN,
    CONF_MAX_ATTEMPTS,
    CONF_VERIFY_DELAY,
    CONF_NOTIFICATIONS,
)

_LOGGER = logging.getLogger(__name__)


def utcnow():
    return datetime.now(timezone.utc)


def timestamp():
    return utcnow().isoformat()


def elapsed(value):

    if not value:
        return float("inf")

    try:
        parsed = datetime.fromisoformat(value)

        if parsed.tzinfo is None:
            parsed = parsed.replace(
                tzinfo=timezone.utc
            )

        return max(
            0,
            (utcnow() - parsed).total_seconds(),
        )

    except (TypeError, ValueError):
        return float("inf")


class RecoveryManager:

    def __init__(
        self,
        hass: HomeAssistant,
        entry: ConfigEntry,
    ):

        self.hass = hass
        self.entry = entry

        self.options = {
            **DEFAULT_OPTIONS,
            **entry.options,
        }

        self.store = Store(
            hass,
            STORAGE_VERSION,
            STORAGE_KEY,
        )

        self.enabled = False

        self.records = {}
        self.history = []
        self.issues = {}

        self.total_attempts = 0
        self.total_successes = 0
        self.total_failures = 0

        self.last_reload = None
        self.last_success = None
        self.last_scan = None

        self.error = ""

        self.started_at = utcnow()

        self._unsubscribe = None
        self._task = None
        self._lock = asyncio.Lock()
        self._stopping = False
        self._active_entry = None

    async def async_initialize(self):

        saved = await self.store.async_load() or {}

        self.enabled = saved.get("enabled", False)

        self.records = saved.get("records", {})
        self.history = saved.get("history", [])

        self.total_attempts = saved.get(
            "total_attempts", 0
        )

        self.total_successes = saved.get(
            "total_successes", 0
        )

        self.total_failures = saved.get(
            "total_failures", 0
        )

        self.last_reload = saved.get("last_reload")
        self.last_success = saved.get("last_success")

    async def async_save(self):

        await self.store.async_save({
            "enabled": self.enabled,
            "records": self.records,
            "history": self.history,
            "total_attempts": self.total_attempts,
            "total_successes": self.total_successes,
            "total_failures": self.total_failures,
            "last_reload": self.last_reload,
            "last_success": self.last_success,
        })

    @callback
    def publish(self):

        async_dispatcher_send(
            self.hass,
            SIGNAL_UPDATE,
        )

    async def async_start(self):

        self._stopping = False

        if self._unsubscribe:
            self._unsubscribe()

        self._unsubscribe = async_track_time_interval(
            self.hass,
            self._scheduled_scan,
            timedelta(
                seconds=self.options[
                    CONF_SCAN_INTERVAL
                ]
            ),
        )

        self._scheduled_scan()

    async def async_stop(self):

        self._stopping = True

        if self._unsubscribe:
            self._unsubscribe()
            self._unsubscribe = None

        if self._task and not self._task.done():
            self._task.cancel()

            try:
                await self._task
            except asyncio.CancelledError:
                pass

        async with self._lock:
            await self.async_save()

    async def async_update_options(self):

        self.options = {
            **DEFAULT_OPTIONS,
            **self.entry.options,
        }

        await self.async_start()

    @callback
    def _scheduled_scan(self, _now=None):

        if self._stopping:
            return

        if self._task and not self._task.done():
            return

        self._task = self.hass.async_create_task(
            self.async_scan()
        )

    async def async_set_enabled(self, enabled):

        self.enabled = bool(enabled)

        await self.async_save()

        self.publish()

        if self.enabled:
            self._scheduled_scan()

    def get_record(self, entry_id):

        return self.records.setdefault(
            entry_id,
            {
                "attempts": 0,
                "last_attempt": None,
                "last_success": None,
                "last_result": None,
                "exhausted_notified": False,
            },
        )

    def entry_name(self, entry_id):

        entry = self.hass.config_entries.async_get_entry(
            entry_id
        )

        if entry:
            return entry.title

        return entry_id

    def collect_issues(self):

        registry = er.async_get(self.hass)

        excluded_label = self.options[
            CONF_EXCLUDE_LABEL
        ]

        reload_label = self.options[
            CONF_RELOAD_LABEL
        ]

        issues = {}

        for state in self.hass.states.async_all():

            if state.domain not in MONITORED_DOMAINS:
                continue

            if state.state not in BAD_STATES:
                continue

            entity = registry.async_get(
                state.entity_id
            )

            if entity is None:
                continue

            if entity.platform == DOMAIN:
                continue

            if entity.disabled_by is not None:
                continue

            labels = set(entity.labels or [])

            if excluded_label in labels:
                continue

            entry_id = entity.config_entry_id

            if entry_id == self.entry.entry_id:
                continue

            config_entry = (
                self.hass.config_entries.async_get_entry(
                    entry_id
                )
                if entry_id
                else None
            )

            key = (
                entry_id
                if config_entry
                else f"platform:{entity.platform}"
            )

            if key not in issues:

                issues[key] = {
                    "entry_id": (
                        entry_id
                        if config_entry
                        else None
                    ),
                    "name": (
                        config_entry.title
                        if config_entry
                        else entity.platform
                    ),
                    "integration": entity.platform,
                    "entities": [],
                    "eligible_entities": [],
                    "eligible": False,
                }

            duration = max(
                0,
                (
                    utcnow() - state.last_changed
                ).total_seconds(),
            )

            detail = {
                "entity_id": state.entity_id,
                "state": state.state,
                "duration": int(duration),
                "auto_reload": reload_label in labels,
            }

            issues[key]["entities"].append(detail)

            if config_entry and reload_label in labels:

                issues[key]["eligible"] = True

                if duration >= self.options[
                    CONF_FAILURE_DURATION
                ]:
                    issues[key][
                        "eligible_entities"
                    ].append(state.entity_id)

        return issues

    def get_status(self, key, issue):

        if not issue["eligible"]:
            return "monitor_only"

        if self._active_entry == key:
            return "reloading"

        if not self.enabled:
            return "disabled"

        record = self.records.get(key, {})

        if record.get("attempts", 0) >= self.options[
            CONF_MAX_ATTEMPTS
        ]:
            return "exhausted"

        if elapsed(
            self.started_at.isoformat()
        ) < self.options[CONF_STARTUP_GRACE]:
            return "startup_grace"

        if elapsed(
            record.get("last_attempt")
        ) < self.options[CONF_COOLDOWN]:
            return "cooldown"

        if not issue["eligible_entities"]:
            return "waiting"

        return "pending"

    def get_details(self):

        details = []

        for key, issue in self.issues.items():

            record = self.records.get(key, {})

            since_attempt = elapsed(
                record.get("last_attempt")
            )

            remaining = max(
                0,
                self.options[CONF_COOLDOWN]
                - since_attempt,
            )

            details.append({
                "entry_id": issue["entry_id"],
                "name": issue["name"],
                "integration": issue["integration"],
                "status": self.get_status(key, issue),
                "entity_count": len(issue["entities"]),
                "entities": issue["entities"],
                "eligible": issue["eligible"],
                "attempts": record.get("attempts", 0),
                "max_attempts": self.options[
                    CONF_MAX_ATTEMPTS
                ],
                "cooldown_remaining": int(remaining),
                "last_attempt": record.get(
                    "last_attempt"
                ),
                "last_result": record.get(
                    "last_result"
                ),
            })

        return sorted(
            details,
            key=lambda item: (
                item["name"].lower(),
                item["entry_id"] or "",
            ),
        )

    async def async_scan(self):

        if self._lock.locked() or self._stopping:
            return

        async with self._lock:

            try:
                self.error = ""
                self.last_scan = timestamp()

                self.issues = self.collect_issues()

                changed = False

                # Reset consecutive attempts when all
                # monitored issues for an entry disappear.
                for entry_id, record in self.records.items():

                    if entry_id not in self.issues:

                        if record.get("attempts", 0):

                            record["attempts"] = 0
                            record["exhausted_notified"] = False
                            record["last_result"] = (
                                "available"
                            )

                            changed = True

                if changed:
                    await self.async_save()

                self.publish()

                if not self.enabled:
                    return

                # Only one automatic reload per scan.
                # Avoid simultaneous integration reloads.
                for key, issue in self.issues.items():

                    if not self.enabled:
                        break

                    if self.get_status(
                        key, issue
                    ) != "pending":
                        continue

                    await self._async_reload(
                        key,
                        issue["eligible_entities"],
                        manual=False,
                    )

                    break

            except asyncio.CancelledError:
                raise

            except Exception as err:

                self.error = str(err)

                _LOGGER.exception(
                    "Integration recovery scan failed"
                )

            finally:
                self.publish()

    async def async_manual_reload(self, entry_id):

        if entry_id == self.entry.entry_id:
            raise HomeAssistantError(
                "Integration Recovery cannot reload itself"
            )

        if not self.hass.config_entries.async_get_entry(
            entry_id
        ):
            raise HomeAssistantError(
                "Unknown configuration entry"
            )

        if self._lock.locked():
            raise HomeAssistantError(
                "Another recovery operation is running"
            )

        async with self._lock:

            self.issues = self.collect_issues()

            issue = self.issues.get(entry_id, {})

            targets = [
                entity["entity_id"]
                for entity in issue.get("entities", [])
            ]

            await self._async_reload(
                entry_id,
                targets,
                manual=True,
            )

    async def _async_reload(
        self,
        entry_id,
        targets,
        manual=False,
    ):

        entry = self.hass.config_entries.async_get_entry(
            entry_id
        )

        if not entry:
            return

        if entry_id == self.entry.entry_id:
            return

        record = self.get_record(entry_id)

        self._active_entry = entry_id

        record["attempts"] += 1
        record["last_attempt"] = timestamp()
        record["last_result"] = "reloading"

        self.last_reload = record["last_attempt"]

        self.total_attempts += 1

        # Persist before reload so a restart cannot
        # bypass the cooldown or retry limit.
        try:
            await self.async_save()
        except Exception:
            self._active_entry = None
            raise

        self.publish()

        _LOGGER.warning(
            "Reloading %s (%s), attempt %s",
            entry.title,
            entry.domain,
            record["attempts"],
        )

        success = False
        error = ""
        remaining = []

        try:
            result = await (
                self.hass.config_entries.async_reload(
                    entry_id
                )
            )

            if result is False:
                raise RuntimeError(
                    "Home Assistant reported reload failure"
                )

            await asyncio.sleep(
                self.options[CONF_VERIFY_DELAY]
            )

            for entity_id in targets:

                state = self.hass.states.get(entity_id)

                if (
                    state is None
                    or state.state in BAD_STATES
                    or state.state == "unknown"
                ):
                    remaining.append(entity_id)

            # A successful reload with no monitored
            # targets cannot verify entity recovery.
            success = not remaining

            if remaining:
                error = (
                    f"{len(remaining)} monitored "
                    "entities remain unavailable"
                )

        except asyncio.CancelledError:

            record["last_result"] = "interrupted"

            self._active_entry = None

            await self.async_save()

            raise

        except Exception as err:

            error = str(err)

            _LOGGER.exception(
                "Failed to reload %s",
                entry.title,
            )

        self._active_entry = None

        self.issues = self.collect_issues()

        attempt_number = record["attempts"]

        if success:

            self.total_successes += 1

            record["last_success"] = timestamp()
            self.last_success = record["last_success"]

            record["last_result"] = (
                "recovered" if targets else "reloaded"
            )

            # Only reset when the affected entry has
            # no remaining eligible offline entities.
            current = self.issues.get(entry_id, {})

            still_eligible = any(
                entity["auto_reload"]
                for entity in current.get(
                    "entities", []
                )
            )

            if not still_eligible:
                record["attempts"] = 0
                record["exhausted_notified"] = False

            _LOGGER.info(
                "Reload successful for %s",
                entry.title,
            )

            await self._dismiss_notification(entry_id)

        else:

            self.total_failures += 1

            record["last_result"] = "failed"

            exhausted = (
                record["attempts"]
                >= self.options[CONF_MAX_ATTEMPTS]
            )

            if exhausted:

                record["last_result"] = "exhausted"

                if not record["exhausted_notified"]:

                    await self._notify(
                        entry_id,
                        entry.title,
                        (
                            "Automatic recovery has exhausted "
                            f"{record['attempts']} attempts.\n\n"
                            f"{error}"
                        ),
                    )

                    record["exhausted_notified"] = True

            else:

                await self._notify(
                    entry_id,
                    entry.title,
                    (
                        f"Recovery attempt {attempt_number} "
                        f"was unsuccessful.\n\n{error}"
                    ),
                )

        self.history.insert(
            0,
            {
                "timestamp": timestamp(),
                "entry_id": entry_id,
                "name": entry.title,
                "integration": entry.domain,
                "attempt": attempt_number,
                "manual": manual,
                "success": success,
                "result": record["last_result"],
                "error": error,
                "remaining_entities": remaining,
            },
        )

        self.history = self.history[:MAX_HISTORY]

        await self.async_save()

        self.publish()

    async def async_reset_retries(
        self,
        entry_id=None,
    ):

        async with self._lock:

            if entry_id:

                targets = [entry_id]

            else:

                targets = list(self.records)

            for target in targets:

                record = self.get_record(target)

                record["attempts"] = 0
                record["last_attempt"] = None
                record["last_result"] = "reset"
                record["exhausted_notified"] = False

                await self._dismiss_notification(target)

            await self.async_save()

            self.publish()

    async def _notify(
        self,
        entry_id,
        name,
        message,
    ):

        if not self.options[CONF_NOTIFICATIONS]:
            return

        try:

            await self.hass.services.async_call(
                "persistent_notification",
                "create",
                {
                    "title": f"Integration Recovery: {name}",
                    "message": message,
                    "notification_id": (
                        f"{DOMAIN}_{entry_id}"
                    ),
                },
                blocking=True,
            )

        except Exception:

            _LOGGER.exception(
                "Could not create recovery notification"
            )

    async def _dismiss_notification(self, entry_id):

        try:

            await self.hass.services.async_call(
                "persistent_notification",
                "dismiss",
                {
                    "notification_id": (
                        f"{DOMAIN}_{entry_id}"
                    ),
                },
                blocking=True,
            )

        except Exception:

            _LOGGER.debug(
                "Could not dismiss recovery notification",
                exc_info=True,
            )