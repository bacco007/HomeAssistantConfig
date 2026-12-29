# Copyright 2026 UniFi Insights contributors
"""Standalone UniFi Drive coordinator for local UNAS/Drive monitoring."""

from __future__ import annotations

import asyncio
import hashlib
import logging
import re
from collections.abc import Mapping
from datetime import UTC, datetime
from typing import TYPE_CHECKING, Any, Final, cast
from urllib.parse import urlparse

from homeassistant.const import CONF_API_KEY, CONF_HOST
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import issue_registry as ir
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from unifi_official_api import (
    UniFiAuthenticationError,
    UniFiConnectionError,
    UniFiTimeoutError,
)
from unifi_official_api.drive import (
    DriveDeviceInfo,
    DriveFanControl,
    DriveNetworkIO,
    DriveStorageInfo,
    DriveSystemInfo,
)

from custom_components.unifi_insights.console_identity import (
    normalize_console_namespace,
)
from custom_components.unifi_insights.const import (
    CONF_CONSOLE_ID,
    DOMAIN,
    DRIVE_DEVICE_PREFIX,
    MAX_CONSECUTIVE_MISSING_POLLS,
    SCAN_INTERVAL_DRIVE,
)
from custom_components.unifi_insights.data_transforms import (
    drive_non_empty_str,
    drive_status_is_problem,
)

from .base import UNREACHABLE_UPDATE_ERROR, async_create_entry_issue

if TYPE_CHECKING:
    from collections.abc import Awaitable

    from homeassistant.config_entries import ConfigEntry
    from homeassistant.core import HomeAssistant
    from unifi_official_api.drive import UniFiDriveClient

_LOGGER = logging.getLogger(__name__)

DRIVE_POOL_FAILED_STATUSES: Final = frozenset(
    {
        "failed",
        "failing",
        "error",
        "critical",
        "offline",
        "corrupted",
        "crashed",
        "missing",
        "fault",
        "faulted",
    }
)

_DRIVE_STORAGE_COLLECTIONS: Final = ("pools", "disks", "cache_slots")
_MAX_REPAIR_LABEL_LEN: Final = 48
_MIN_SENSITIVE_LABEL_LEN: Final = 3
_MIN_PRINTABLE_ORD: Final = 32
_REPAIR_MAC_RE: Final = re.compile(
    r"\b[0-9A-Fa-f]{2}(?:[:-][0-9A-Fa-f]{2}){5}\b|\b[0-9A-Fa-f]{12}\b"
)
_REPAIR_IPV4_RE: Final = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")
_REPAIR_IPV6_RE: Final = re.compile(r"(?:[0-9A-Fa-f]{0,4}:){2,7}[0-9A-Fa-f]{0,4}")
_REPAIR_HOSTNAME_RE: Final = re.compile(
    r"[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?\.[A-Za-z]{2,}"
)


def _resolve_optional_read[ModelT: (DriveNetworkIO, DriveFanControl)](
    result: object,
    model_type: type[ModelT],
    label: str,
) -> tuple[bool, dict[str, Any]]:
    """Isolate optional Drive endpoint results without failing core telemetry."""
    if isinstance(result, model_type):
        return True, result.model_dump()
    if isinstance(result, Exception):
        _LOGGER.debug(
            "Drive coordinator: optional %s unavailable (%s)",
            label,
            type(result).__name__,
        )
    return False, {}


def _collect_sensitive_drive_values(
    entry: ConfigEntry,
    storage: Mapping[str, Any],
    system_info: Mapping[str, Any],
) -> set[str]:
    """Collect sensitive strings that must never appear in Repair labels."""
    sensitive: set[str] = set()

    def _add(raw: object) -> None:
        if text := drive_non_empty_str(raw):
            lowered = text.lower()
            if len(lowered) >= _MIN_SENSITIVE_LABEL_LEN:
                sensitive.add(lowered)

    host = drive_non_empty_str(entry.data.get(CONF_HOST))
    if host:
        _add(host)
        parsed = urlparse(host)
        if parsed.hostname:
            _add(parsed.hostname)
    _add(entry.data.get(CONF_CONSOLE_ID))
    _add(system_info.get("mac"))
    _add(system_info.get("normalized_mac"))
    _add(system_info.get("name"))
    _add(system_info.get("shortname"))

    disks = storage.get("disks")
    if isinstance(disks, list):
        for disk in disks:
            if isinstance(disk, Mapping):
                _add(disk.get("serial"))
                _add(disk.get("serialNumber"))
                _add(disk.get("serial_number"))
    return sensitive


def _is_safe_repair_label(value: str, *, sensitive_values: set[str]) -> bool:
    """Return True when a Repair label is free of sensitive identifiers."""
    if not value or len(value) > _MAX_REPAIR_LABEL_LEN:
        return False
    if any(ord(ch) < _MIN_PRINTABLE_ORD for ch in value):
        return False
    if any(token in value for token in ("://", "@", "/", "\\")):
        return False
    if (
        _REPAIR_MAC_RE.search(value)
        or _REPAIR_IPV4_RE.search(value)
        or _REPAIR_IPV6_RE.search(value)
        or _REPAIR_HOSTNAME_RE.search(value)
    ):
        return False
    lowered = value.lower()
    return not any(secret in lowered for secret in sensitive_values)


def _safe_drive_bay_label(
    disk: Mapping[str, Any], index: int, sensitive_values: set[str]
) -> str:
    """Return a safe bay label for a failing disk without leaking identity data."""
    bay = disk.get("bay")
    if isinstance(bay, int) and not isinstance(bay, bool) and bay >= 0:
        return f"Bay {bay}"
    if isinstance(bay, str):
        cleaned = bay.strip()
        if cleaned and _is_safe_repair_label(
            cleaned, sensitive_values=sensitive_values
        ):
            if cleaned.isdigit():
                return f"Bay {cleaned}"
            if cleaned.lower().startswith(("bay ", "slot ")):
                return cleaned
            return f"Bay {cleaned}"
    return f"Disk {index}"


def _safe_drive_pool_label(
    pool: Mapping[str, Any], index: int, sensitive_values: set[str]
) -> str:
    """Return a safe pool label without leaking serials, MACs, IPs, or hosts."""
    if (name := drive_non_empty_str(pool.get("name"))) and _is_safe_repair_label(
        name, sensitive_values=sensitive_values
    ):
        return name
    number = pool.get("number")
    if isinstance(number, int) and not isinstance(number, bool) and number >= 0:
        return f"Storage Pool {number}"
    return f"Storage Pool {index}"


def _drive_repair_issue_id(entry_id: str, kind: str, fault_key: str) -> str:
    """Return a deterministic, entry-scoped, identifier-free Repair issue ID."""
    digest = hashlib.sha256(f"{kind}:{fault_key}".encode()).hexdigest()[:12]
    return f"drive_{entry_id}_{kind}_{digest}"


def drive_ready_signal(entry_id: str) -> str:
    """Return the entry-scoped signal sent when Drive is added after setup."""
    return f"{DOMAIN}_{entry_id}_drive_ready"


def drive_pool_key(pool: Mapping[str, Any]) -> str | None:
    """Return a stable, non-empty identifier key for a Drive storage pool."""
    if pool_id := drive_non_empty_str(pool.get("id")):
        return pool_id
    number = pool.get("number")
    if isinstance(number, int) and not isinstance(number, bool):
        return f"number_{number}"
    if name := drive_non_empty_str(pool.get("name")):
        return f"name_{name}"
    return None


def drive_disk_key(disk: Mapping[str, Any]) -> str | None:
    """Return a stable, non-empty identifier key for a Drive physical disk."""
    if disk_id := drive_non_empty_str(disk.get("id")):
        return disk_id
    bay = disk.get("bay")
    if isinstance(bay, int) and not isinstance(bay, bool):
        return f"bay_{bay}"
    if bay_str := drive_non_empty_str(bay):
        return f"bay_{bay_str}"
    if name := drive_non_empty_str(disk.get("name")):
        return f"name_{name}"
    return None


def drive_storage_records(storage: object, key: str) -> list[Mapping[str, Any]]:
    """Return the mapping records in ``storage[key]``, or none when malformed."""
    records = storage.get(key) if isinstance(storage, Mapping) else None
    return (
        [r for r in records if isinstance(r, Mapping)]
        if isinstance(records, list)
        else []
    )


def drive_active_child_identifiers(
    hub_identifier: str, storage: Mapping[str, Any]
) -> set[str]:
    """Return all active Drive pool and disk child device identifiers."""
    pools = {
        f"{hub_identifier}_pool_{key}"
        for pool in drive_storage_records(storage, "pools")
        if (key := drive_pool_key(pool))
    }
    disks = {
        f"{hub_identifier}_disk_{key}"
        for disk in drive_storage_records(storage, "disks")
        if (key := drive_disk_key(disk))
    }
    return pools | disks


def _system_info_to_dict(system_info: DriveSystemInfo | None) -> dict[str, Any]:
    """Serialize ``DriveSystemInfo`` to a normalized plain dict."""
    if not isinstance(system_info, DriveSystemInfo):
        return {}
    return {
        "mac": system_info.mac,
        "normalized_mac": system_info.normalized_mac,
        "name": system_info.name,
        "shortname": system_info.shortname,
        "device_state": system_info.device_state,
        "cloud_connected": system_info.cloud_connected,
    }


def resolve_drive_hub_id(
    entry: ConfigEntry, system_info: Mapping[str, Any] | None = None
) -> str:
    """Resolve a stable, credential-free identifier for the Drive hub device."""
    credentials = (entry.data.get(CONF_API_KEY),)
    for candidate in (
        entry.data.get(CONF_CONSOLE_ID),
        system_info.get("normalized_mac") if isinstance(system_info, Mapping) else None,
        entry.unique_id,
    ):
        namespace = normalize_console_namespace(candidate, credentials=credentials)
        if namespace is not None:
            return namespace
    return entry.entry_id


class UnifiInsightsDriveCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Standalone coordinator for local UniFi Drive storage and device telemetry."""

    config_entry: ConfigEntry

    def __init__(
        self,
        hass: HomeAssistant,
        entry: ConfigEntry,
        client: UniFiDriveClient,
        *,
        initial_system_info: DriveSystemInfo | None = None,
        initial_storage: DriveStorageInfo | None = None,
    ) -> None:
        """Initialize the UniFi Drive coordinator."""
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=f"{DOMAIN}_drive",
            update_interval=SCAN_INTERVAL_DRIVE,
        )
        self.client = client
        self._system_info: DriveSystemInfo | None = (
            initial_system_info
            if isinstance(initial_system_info, DriveSystemInfo)
            else None
        )
        self._initial_system_info: DriveSystemInfo | None = self._system_info
        self._initial_storage: DriveStorageInfo | None = (
            initial_storage if isinstance(initial_storage, DriveStorageInfo) else None
        )
        self._unavailable_logged = False
        self._active_repair_issue_ids: set[str] = set()
        self._empty_collection_polls: dict[str, int] = {}
        self.data = self._empty_snapshot()

    def _settle_collection(
        self,
        key: str,
        reply: list[Any],
        previous: list[Any],
        *,
        reported: bool,
        has_saved_children: bool,
    ) -> list[Any]:
        """
        Return one storage collection to publish.

        Only a non-empty list is a full inventory, and only that removes child
        devices (see ``_async_update_data``). An empty one never does: the
        library turns a ``null`` collection into ``[]``, so an incomplete
        reply looks the same as a console with nothing in it.

        When there is something to lose (an earlier inventory, or child
        devices saved in the registry, as after a restart) the previous
        inventory stays published until the collection has come back empty on
        ``MAX_CONSECUTIVE_MISSING_POLLS`` polls in a row. Even then the child
        devices are kept: their entities become unavailable and the user can
        delete them. A reply that leaves the collection out is no evidence and
        restarts the count.
        """
        if reply:
            self._empty_collection_polls.pop(key, None)
            return reply
        if not reported:
            self._empty_collection_polls.pop(key, None)
            return list(previous)
        if not previous and not has_saved_children:
            self._empty_collection_polls.pop(key, None)
            return []
        polls = self._empty_collection_polls.get(key, 0) + 1
        if polls >= MAX_CONSECUTIVE_MISSING_POLLS:
            self._empty_collection_polls.pop(key, None)
            return []
        self._empty_collection_polls[key] = polls
        _LOGGER.debug(
            "%s: Drive reported no %s (%d of %d); keeping the previous inventory",
            self.name,
            key,
            polls,
            MAX_CONSECUTIVE_MISSING_POLLS,
        )
        return list(previous)

    def _saved_child_collections(self, hub_identifier: str) -> set[str]:
        """Return the collections (pools, disks) with child devices in the registry."""
        prefixes = {
            "pools": f"{hub_identifier}_pool_",
            "disks": f"{hub_identifier}_disk_",
        }
        return {
            key
            for device in dr.async_entries_for_config_entry(
                dr.async_get(self.hass), self.config_entry.entry_id
            )
            for domain, identifier in device.identifiers
            if domain == DOMAIN
            for key, prefix in prefixes.items()
            if identifier.startswith(prefix)
        }

    def _empty_snapshot(self) -> dict[str, Any]:
        """Return an empty Drive coordinator snapshot."""
        return {
            "system_info": _system_info_to_dict(self._system_info),
            "device_info": {},
            "storage": {"pools": [], "disks": [], "cache_slots": []},
            "network_io": {},
            "fan_control": {},
            "network_io_available": False,
            "fan_control_available": False,
            "last_update": None,
        }

    @property
    def network_io_available(self) -> bool:
        """Return True when the latest poll obtained valid network-io telemetry."""
        return bool(
            isinstance(self.data, Mapping) and self.data.get("network_io_available")
        )

    @property
    def fan_control_available(self) -> bool:
        """Return True when the latest poll obtained valid fan-control telemetry."""
        return bool(
            isinstance(self.data, Mapping) and self.data.get("fan_control_available")
        )

    @property
    def hub_id(self) -> str:
        """Return the stable hub namespace for this Drive entry."""
        system_info = (
            self.data.get("system_info") if isinstance(self.data, dict) else None
        )
        return resolve_drive_hub_id(self.config_entry, system_info)

    @property
    def hub_identifier(self) -> str:
        """Return the Home Assistant device identifier for the Drive hub."""
        return f"{DRIVE_DEVICE_PREFIX}{self.hub_id}"

    async def _async_update_data(self) -> dict[str, Any]:
        """Poll core and isolated optional UniFi Drive endpoints."""
        seeded_storage, self._initial_storage = self._initial_storage, None
        seeded_system_info, self._initial_system_info = (
            self._initial_system_info,
            None,
        )
        keys: list[str] = []
        coros: list[Awaitable[Any]] = []
        results: dict[str, Any] = {}

        if seeded_storage is not None:
            results["storage"] = seeded_storage
        else:
            keys.append("storage")
            coros.append(self.client.get_storage())

        keys.append("device_info")
        coros.append(self.client.get_device_info())

        if seeded_system_info is not None:
            results["system_info"] = seeded_system_info
        else:
            keys.append("system_info")
            coros.append(self.client.get_system_info())

        keys.append("network_io")
        coros.append(self.client.get_network_io())
        keys.append("fan_control")
        coros.append(self.client.get_fan_control())

        gathered = await asyncio.gather(*coros, return_exceptions=True)
        results.update(zip(keys, gathered, strict=True))

        storage_result = results["storage"]
        device_result = results["device_info"]
        system_info_result = results["system_info"]
        network_io_result = results["network_io"]
        fan_control_result = results["fan_control"]

        # Never swallow task cancellation or process exit signals.
        for result in (
            storage_result,
            device_result,
            system_info_result,
            network_io_result,
            fan_control_result,
        ):
            if isinstance(result, BaseException) and not isinstance(result, Exception):
                raise result

        # Auth rejections (401/403 JSON) on core reads take precedence over
        # transient errors.
        for result in (storage_result, device_result):
            if isinstance(result, UniFiAuthenticationError):
                msg = f"UniFi Drive authentication failed ({type(result).__name__})"
                raise ConfigEntryAuthFailed(
                    msg,
                    translation_domain=DOMAIN,
                    translation_key="invalid_auth",
                ) from result

        for result in (storage_result, device_result):
            if isinstance(result, BaseException):
                is_unreachable = isinstance(
                    result, (UniFiConnectionError, UniFiTimeoutError)
                )
                ha_logs_unreachable = (
                    is_unreachable and UNREACHABLE_UPDATE_ERROR is not UpdateFailed
                )
                if not self._unavailable_logged:
                    self._unavailable_logged = True
                    if not ha_logs_unreachable:
                        _LOGGER.info(
                            "UniFi Drive is unavailable (%s)", type(result).__name__
                        )
                msg = f"Error fetching UniFi Drive data ({type(result).__name__})"
                if is_unreachable:
                    raise UNREACHABLE_UPDATE_ERROR(msg) from result
                raise UpdateFailed(msg) from result

        if isinstance(system_info_result, DriveSystemInfo):
            self._system_info = system_info_result
        else:
            _LOGGER.debug(
                "Drive coordinator: optional system info unavailable (%s)",
                type(system_info_result).__name__,
            )

        if self._unavailable_logged:
            self._unavailable_logged = False
            _LOGGER.info("UniFi Drive is back online")

        system_dict = _system_info_to_dict(self._system_info)
        hub_identifier = (
            f"{DRIVE_DEVICE_PREFIX}"
            f"{resolve_drive_hub_id(self.config_entry, system_dict)}"
        )
        previous_storage = (
            self.data.get("storage") if isinstance(self.data, Mapping) else None
        )
        # Exceptions were raised above, so the core reads are the models now.
        storage = cast("DriveStorageInfo", storage_result)
        storage_dict: dict[str, Any] = storage.model_dump()
        saved_children = self._saved_child_collections(hub_identifier)
        for key in _DRIVE_STORAGE_COLLECTIONS:
            previous = (
                previous_storage.get(key)
                if isinstance(previous_storage, Mapping)
                else None
            )
            storage_dict[key] = self._settle_collection(
                key,
                storage_dict.get(key) or [],
                previous if isinstance(previous, list) else [],
                reported=key in storage.model_fields_set,
                has_saved_children=key in saved_children,
            )

        device_dict = (
            device_result.model_dump()
            if isinstance(device_result, DriveDeviceInfo)
            else {}
        )
        network_io_available, network_io_dict = _resolve_optional_read(
            network_io_result, DriveNetworkIO, "network-io"
        )
        fan_control_available, fan_control_dict = _resolve_optional_read(
            fan_control_result, DriveFanControl, "fan-control"
        )

        # Only a collection the console listed with items removes child devices.
        self._cleanup_stale_child_devices(
            hub_identifier,
            storage_dict,
            clean_pools=bool(storage.pools),
            clean_disks=bool(storage.disks),
        )
        self._sync_repair_issues(storage_dict, system_dict)

        return {
            "system_info": system_dict,
            "device_info": device_dict,
            "storage": storage_dict,
            "network_io": network_io_dict,
            "fan_control": fan_control_dict,
            "network_io_available": network_io_available,
            "fan_control_available": fan_control_available,
            "last_update": datetime.now(tz=UTC),
        }

    def _cleanup_stale_child_devices(
        self,
        hub_identifier: str,
        storage: Mapping[str, Any],
        *,
        clean_pools: bool = True,
        clean_disks: bool = True,
    ) -> None:
        """
        Remove Drive pool/disk child devices no longer reported by the console.

        Runs only after a successful core Drive refresh so temporary outages
        never purge live child devices, and leaves hub and non-Drive devices
        untouched. Only collections actually reported by the API are cleaned.
        """
        if not clean_pools and not clean_disks:
            return
        dev_reg = dr.async_get(self.hass)
        active_identifiers = drive_active_child_identifiers(hub_identifier, storage)
        pool_prefix = f"{hub_identifier}_pool_"
        disk_prefix = f"{hub_identifier}_disk_"
        prefixes = tuple(
            prefix
            for enabled, prefix in (
                (clean_pools, pool_prefix),
                (clean_disks, disk_prefix),
            )
            if enabled
        )

        for device in dr.async_entries_for_config_entry(
            dev_reg, self.config_entry.entry_id
        ):
            child_identifiers = [
                identifier
                for domain, identifier in device.identifiers
                if domain == DOMAIN and identifier.startswith(prefixes)
            ]
            if not child_identifiers:
                continue
            if not any(
                identifier in active_identifiers for identifier in child_identifiers
            ):
                kind = (
                    "pool" if child_identifiers[0].startswith(pool_prefix) else "disk"
                )
                _LOGGER.info(
                    "%s: removing stale Drive %s child device", self.name, kind
                )
                dev_reg.async_remove_device(device.id)

    def _sync_repair_issues(
        self, storage: Mapping[str, Any], system_info: Mapping[str, Any]
    ) -> None:
        """Create, update, or delete non-persistent Repair issues for Drive faults."""
        entry_id = self.config_entry.entry_id
        sensitive_values = _collect_sensitive_drive_values(
            self.config_entry, storage, system_info
        )
        desired: dict[str, tuple[str, ir.IssueSeverity, dict[str, str]]] = {}

        disks = storage.get("disks")
        if isinstance(disks, list):
            for idx, disk in enumerate(disks, start=1):
                if not isinstance(disk, Mapping):
                    continue
                if not (
                    drive_status_is_problem(disk.get("status"))
                    or drive_status_is_problem(disk.get("smart_status"))
                ):
                    continue
                fault_key = drive_disk_key(disk) or f"index_{idx}"
                issue_id = _drive_repair_issue_id(entry_id, "disk", fault_key)
                desired[issue_id] = (
                    "drive_disk_failing",
                    ir.IssueSeverity.ERROR,
                    {"bay": _safe_drive_bay_label(disk, idx, sensitive_values)},
                )

        pools = storage.get("pools")
        if isinstance(pools, list):
            for idx, pool in enumerate(pools, start=1):
                if not isinstance(pool, Mapping):
                    continue
                status = pool.get("status")
                if not drive_status_is_problem(status):
                    continue
                fault_key = drive_pool_key(pool) or f"index_{idx}"
                issue_id = _drive_repair_issue_id(entry_id, "pool", fault_key)
                is_failed = (
                    isinstance(status, str)
                    and status.strip().lower() in DRIVE_POOL_FAILED_STATUSES
                )
                desired[issue_id] = (
                    "drive_pool_failed" if is_failed else "drive_pool_degraded",
                    ir.IssueSeverity.ERROR if is_failed else ir.IssueSeverity.WARNING,
                    {"pool": _safe_drive_pool_label(pool, idx, sensitive_values)},
                )

        for stale_issue_id in self._active_repair_issue_ids - desired.keys():
            ir.async_delete_issue(self.hass, DOMAIN, stale_issue_id)

        for issue_id, (translation_key, severity, placeholders) in desired.items():
            async_create_entry_issue(
                self.hass,
                entry_id,
                issue_id,
                severity=severity,
                translation_key=translation_key,
                translation_placeholders=placeholders,
            )

        self._active_repair_issue_ids = set(desired)

    def _clear_repair_issues(self) -> None:
        """Delete all active Drive Repair issues owned by this coordinator."""
        for issue_id in self._active_repair_issue_ids:
            ir.async_delete_issue(self.hass, DOMAIN, issue_id)
        self._active_repair_issue_ids.clear()

    async def async_shutdown(self) -> None:
        """Clear Drive Repair issues when the entry unloads or shuts down."""
        self._clear_repair_issues()
        await super().async_shutdown()
