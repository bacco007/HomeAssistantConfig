"""Folder explorer service: scans with progress and cancel, kept across restarts."""

from __future__ import annotations

import asyncio
import threading
import time
from typing import TYPE_CHECKING, Any

from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.storage import Store

from . import explorer
from .const import CONF_EXTRA_FOLDERS, DOMAIN

if TYPE_CHECKING:
    from .coordinator import StorageCoordinator

STORE_VERSION = 1
SAVE_DELAY = 5


class FolderExplorer:
    """Scans the allowed folders one at a time, read-only."""

    def __init__(self, coordinator: StorageCoordinator) -> None:
        """Keep the coordinator: hass and the options come from it."""
        self._c = coordinator
        self._store: Store[dict[str, Any]] | None = None  # made on first use: hass comes later
        # full results of this run (browse everything), compact ones to keep
        self._scans: dict[str, dict[str, Any]] = {}
        self._kept: dict[str, dict[str, Any]] = {}
        self._loaded = False
        self._load_lock = asyncio.Lock()
        self.scanning: str | None = None
        self._progress: dict[str, Any] | None = None
        self._cancel = threading.Event()
        self._closed = False

    async def _async_load(self) -> None:
        async with self._load_lock:
            if self._loaded:
                return
            self._store = _store(self._c.hass)
            stored = await self._store.async_load() or {}
            self._adopt(stored)
            self._loaded = True

    def _adopt(self, stored: Any) -> None:
        scans = stored.get("scans") if isinstance(stored, dict) else None
        if isinstance(scans, dict):
            self._kept = {
                str(root): result
                for root, result in scans.items()
                if isinstance(result, dict) and isinstance(result.get("dirs"), dict)
            }
            self._scans = dict(self._kept)

    async def _async_allowed(self) -> list[str]:
        hass = self._c.hass
        extra = list(self._c.options.get(CONF_EXTRA_FOLDERS) or [])
        return await hass.async_add_executor_job(explorer.roots, hass.config.config_dir, extra)

    async def async_roots(self) -> dict[str, Any]:
        """Folders that may be scanned, with their last scan and the running one."""
        await self._async_load()
        found = await self._async_allowed()
        extra = set(self._c.options.get(CONF_EXTRA_FOLDERS) or [])
        gone = set(self._kept) - set(found)
        if gone:  # a folder taken out of the options: forget its scan
            for root in gone:
                self._kept.pop(root, None)
                self._scans.pop(root, None)
            self._save()
        return {
            "roots": [
                {
                    "path": root,
                    "config": root == found[0],
                    "custom": root in extra,
                    "scanned_at": (self._scans.get(root) or {}).get("scanned_at"),
                    "size": ((self._scans.get(root) or {}).get("dirs") or {})
                    .get(root, {})
                    .get("size"),
                }
                for root in found
            ],
            "scanning": self.scanning,
            "progress": dict(self._progress) if self._progress else None,
        }

    def _report(self, items: int) -> None:
        """Progress from the scan's thread: a plain dict swap, read by the event loop."""
        if self._progress is not None:
            self._progress = {**self._progress, "items": items}

    async def async_scan(self, root: str) -> dict[str, Any]:
        """Scan one of the allowed roots and show its top level."""
        await self._async_load()
        if root not in await self._async_allowed():
            raise HomeAssistantError("folder_not_allowed")
        if self.scanning is not None:
            raise HomeAssistantError("folder_scan_running")
        self.scanning = root
        self._cancel.clear()
        self._progress = {"root": root, "items": 0, "started": time.time()}
        try:
            result: dict[str, Any] = await self._c.hass.async_add_executor_job(
                lambda: explorer.scan(root, progress=self._report, cancel=self._cancel)
            )
        finally:
            self.scanning = None
            self._progress = None
        self._scans[root] = result
        if not result.get("cancelled") or root not in self._kept:
            # a cancelled scan is shown, but doesn't replace a complete one kept
            self._kept[root] = await self._c.hass.async_add_executor_job(explorer.compact, result)
            self._save()
        return explorer.browse(result, root)

    def _save(self) -> None:
        # after the unload the file is the next instance's (or removed)
        if self._store is not None and not self._closed:  # set by the load before every change
            self._store.async_delay_save(lambda: {"scans": self._kept}, SAVE_DELAY)

    async def async_close(self) -> None:
        """The entry unloads: stop a running scan and write the kept scans now.

        The delayed save would otherwise come after the next instance loaded
        the file, or recreate it after the entry was removed.
        """
        self._closed = True
        self.cancel()
        if self._store is not None:
            await self._store.async_save({"scans": self._kept})

    def reopen(self) -> None:
        """The unload failed: scans are kept again."""
        self._closed = False

    def cancel(self) -> dict[str, Any]:
        """Stop the running scan; it returns what it has seen so far."""
        running = self.scanning is not None
        if running:
            self._cancel.set()
        return {"cancelled": running}

    async def async_browse(self, root: str, path: str) -> dict[str, Any]:
        """A folder of the last scan of ``root``; only folders the scan kept."""
        await self._async_load()
        if root not in await self._async_allowed():
            raise HomeAssistantError("folder_not_allowed")
        result = self._scans.get(root)
        if result is None:
            raise HomeAssistantError("folder_not_scanned")
        try:
            return explorer.browse(result, path)
        except KeyError as err:
            raise HomeAssistantError("folder_unknown") from err


def _store(hass: HomeAssistant) -> Store[dict[str, Any]]:
    return Store(hass, STORE_VERSION, f"{DOMAIN}.folders")


async def async_remove_store(hass: HomeAssistant) -> None:
    """Delete the kept scans (the integration is removed)."""
    await _store(hass).async_remove()
