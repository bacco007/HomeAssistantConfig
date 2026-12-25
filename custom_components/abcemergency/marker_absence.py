"""How long each unchanged map marker has been absent from complete checks (#124).

The ledger only measures. ``marker_retirement`` decides which rows may count.
Absence counts only while complete checks repeat: a gap longer than
``MAX_CHECK_GAP``, a clock that moves backwards, or wall time that outruns the
monotonic clock restarts every clock. After a restart, the first complete check
only revalidates the stored times. Nothing becomes due until a second check in
the same process confirms that the clocks agree.

Only times are kept, keyed by registry unique ID. No headline or location is
stored, and the ledger never holds a row that is not a current candidate.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from datetime import UTC, datetime, timedelta

# Owner decision, 23 December 2026: unchanged markers go after 30 days.
RETIRE_AFTER = timedelta(days=30)
# Absence needs repeated evidence. One check a day is the least that counts.
MAX_CHECK_GAP = timedelta(hours=24)
# Five-minute polls would otherwise rewrite the store on every check.
RECORD_INTERVAL = timedelta(hours=1)
# Small clock corrections and scheduling delay; anything larger is a jump.
CLOCK_JUMP_TOLERANCE = timedelta(minutes=5)


def _parse(value: object) -> datetime | None:
    """Return an aware time in UTC, or None for anything else."""
    if not isinstance(value, str):
        return None
    try:
        parsed = datetime.fromisoformat(value)
    except ValueError:
        return None
    return parsed.astimezone(UTC) if parsed.tzinfo is not None else None


class MarkerAbsenceLedger:
    """Absence start times of candidate markers and the last complete check."""

    def __init__(self) -> None:
        """Start with no evidence."""
        self._since: dict[str, datetime] = {}
        self._checked: datetime | None = None
        self._recorded: datetime | None = None
        self._mono: float | None = None
        self.revision = 0

    def __len__(self) -> int:
        """Return the number of rows with a running clock."""
        return len(self._since)

    def since(self, unique_id: str) -> datetime | None:
        """Return when this row's absence started, if it is running."""
        return self._since.get(unique_id)

    def load(self, since: object, checked: object) -> None:
        """Restore stored times. Anything unreadable is dropped, never trusted."""
        self._since = {}
        self._checked = self._recorded = None
        self._mono = None
        if not isinstance(checked, list) or len(checked) != 1:
            return
        last = _parse(checked[0])
        if last is None or not isinstance(since, Mapping):
            return
        # A running clock is never older than this: its row is deleted after
        # 30 days, or restarts after a gap. Anything older is not evidence.
        oldest = last - RETIRE_AFTER - MAX_CHECK_GAP
        for key, value in since.items():
            start = _parse(value)
            if isinstance(key, str) and start is not None and oldest <= start <= last:
                self._since[key] = start
        self._checked = self._recorded = last

    def export(self) -> tuple[dict[str, str], list[str]]:
        """Return the stored form: start times and the recorded check time.

        With no running clock there is nothing to keep, so nothing is stored.
        """
        if self._recorded is None or not self._since:
            return {}, []
        return (
            {key: value.isoformat() for key, value in self._since.items()},
            [self._recorded.isoformat()],
        )

    def observe(self, now: datetime, mono: float, absent: Iterable[str]) -> set[str]:
        """Record one complete check and return the rows absent for 30 days.

        Args:
            now: Wall time of the check (UTC).
            mono: Monotonic time of the check in this process.
            absent: Every candidate row that this check did not list.

        Returns:
            Rows whose absence has run for ``RETIRE_AFTER`` without a break.
        """
        # Subtracting two local times with one tzinfo ignores DST changes.
        now = now.astimezone(UTC)
        absent_ids = set(absent)
        continuous = self._checked is not None and self._continuous(now, mono)
        previous = self._since if continuous else {}
        since = {key: previous.get(key, now) for key in absent_ids}
        if since != self._since:
            self.revision += 1
        self._since = since
        recorded = self._recorded
        if not continuous or recorded is None or not recorded <= now < recorded + RECORD_INTERVAL:
            self._recorded = now
            self.revision += 1
        # Only a second check in this process proves that both clocks agree.
        verified = continuous and self._mono is not None
        self._checked = now
        self._mono = mono
        if not verified:
            return set()
        return {key for key, start in since.items() if now - start >= RETIRE_AFTER}

    def _continuous(self, now: datetime, mono: float) -> bool:
        """Whether this check follows the last one without a gap or a jump."""
        assert self._checked is not None
        wall = now - self._checked
        if wall < -CLOCK_JUMP_TOLERANCE or wall > MAX_CHECK_GAP:
            return False
        if self._mono is None:
            return True
        return abs(wall - timedelta(seconds=mono - self._mono)) <= CLOCK_JUMP_TOLERANCE

    def is_due(self, unique_id: str, now: datetime) -> bool:
        """Whether the row is still due at deletion time on this clock."""
        start = self._since.get(unique_id)
        # Stored times are UTC, so mixed-zone arithmetic below is exact.
        return (
            start is not None
            and self._checked is not None
            and now >= self._checked - CLOCK_JUMP_TOLERANCE
            and now - start >= RETIRE_AFTER
        )

    def forget(self, unique_ids: Iterable[str]) -> None:
        """Drop rows that no longer exist."""
        removed = False
        for key in unique_ids:
            removed |= self._since.pop(key, None) is not None
        if removed:
            self.revision += 1
