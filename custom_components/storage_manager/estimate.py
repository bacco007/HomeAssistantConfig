"""What an entity's state history takes, and how much of it a shorter retention keeps.

The one place for this estimate: the recommendations, the previews, the
forecasts and the figures shown after a purge all use it. The purge itself
goes by the date of each row, not by these numbers.
"""

from __future__ import annotations

import time

from .analysis_types import EntityInfo

DAY = 86400


def state_bytes(info: EntityInfo) -> int:
    """Bytes of the states alone; an analysis without that figure has only the total."""
    return int(info.get("est_state_bytes", info.get("est_bytes", 0)) or 0)


def _time(value: object) -> float | None:
    if isinstance(value, int | float) and not isinstance(value, bool) and value > 0:
        return float(value)
    return None


def since(info: EntityInfo) -> float | None:
    """The time of the first row; after a purge, until the next analysis, where it cut.

    ``cut_from`` is a key of its own: ``oldest`` stays what was read from the
    database, others decide by it (the notice before a rule cuts).
    """
    oldest = _time(info.get("oldest"))
    if oldest is None:
        return None
    return max(oldest, _time(info.get("cut_from")) or 0.0)


def rate(info: EntityInfo) -> float:
    """Rows a day: the average over its history (a door writes on some days only), else today's."""
    start = since(info)
    if start is None:
        return float(info.get("rows_24h") or 0)
    return int(info.get("rows") or 0) / max(1.0, (time.time() - start) / DAY)


def kept_share(info: EntityInfo, days: float) -> float:
    """The part (0 to 1) of an entity's rows that is left with this many days.

    Its rows count as spread evenly from the first to the newest: of an entity
    that stopped writing before the days kept, nothing is left.
    """
    rows = int(info.get("rows") or 0)
    if rows <= 0 or days <= 0:
        return 0.0
    now = time.time()
    first, cutoff = since(info), now - days * DAY
    if first is None:
        return min(rate(info) * days / rows, 1.0)
    last = min(_time(info.get("newest")) or now, now)
    if first >= cutoff:
        return 1.0
    if last <= cutoff:
        return 0.0
    return (last - cutoff) / (last - first)


def freed_bytes(info: EntityInfo, days: float) -> int:
    """Bytes gone when one entity's history is cut to this many days."""
    if not info.get("rows"):
        return 0
    return int(state_bytes(info) * (1 - kept_share(info, days)))


def grown_bytes(info: EntityInfo, days: float) -> int:
    """Bytes that many days more add, once they have passed, at the average rate."""
    rows = int(info.get("rows") or 0)
    if not rows:
        return 0
    return int(state_bytes(info) / rows * rate(info) * days)
