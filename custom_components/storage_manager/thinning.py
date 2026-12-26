"""Thin out local backup copies on their own, every night.

With the backup rotation switched on in the options, the nightly run applies
the rotation plan: the local copies the plan no longer keeps go. The plan
already keeps the only copy of a backup while ``require_offsite`` is on, and
holds every backup while the last integrity check found the database
damaged. Each run is written to the history (the panel's activity), marked
as automatic. Switching the rotation on in the options is the consent.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from .const import CONF_BACKUP_ROTATION, CONF_NIGHTLY_THINNING

if TYPE_CHECKING:
    from .coordinator import StorageCoordinator


class BackupThinning:
    """Apply the backup rotation plan without asking, when the options say so."""

    def __init__(self, coordinator: StorageCoordinator) -> None:
        """Keep the coordinator: options, plan and cleanup come from it."""
        self._c = coordinator

    def paused(self) -> bool:
        """The rotation is on from 1.x, where it ran only in a cleanup: not every night
        until the person agrees (the repair issue, or switching the rotation off and on).

        Without the key the options were written by 1.x: every way 2.0 switches the
        rotation on writes it. That holds after a round trip too (back to 1.9.1,
        options saved there, forward again), when no migration runs any more.
        """
        return bool(self._c.options[CONF_BACKUP_ROTATION]) and not self._c.options.get(
            CONF_NIGHTLY_THINNING, False
        )

    def due_if_on(self) -> int:
        """How many local copies the nightly thinning would delete once agreed."""
        return sum(1 for p in self._c.backup_plan() if p["action"] == "delete_local")

    def due(self) -> int:
        """How many local copies the plan would delete now (0 with the rotation off)."""
        if not self._c.options[CONF_BACKUP_ROTATION] or self.paused():
            return 0
        return sum(1 for p in self._c.backup_plan() if p["action"] == "delete_local")

    async def async_run(self, errors: list[str] | None = None) -> int:
        """Delete the local copies the plan no longer keeps; the bytes freed.

        A copy that could not be deleted, or a stop of the safety chain, goes
        into ``errors`` (the nightly event reports them).
        """
        if not self.due():
            return 0
        result = await self._c.async_clean(["backups"], automatic=True)
        if errors is not None:
            errors.extend(f"backups: {e}" for e in result.get("errors") or [])
            if blocked := result.get("blocked"):
                errors.append(f"backups: blocked ({blocked.get('reason')})")
        return int((result.get("results") or {}).get("backups") or 0)
