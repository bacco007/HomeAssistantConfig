"""What the analysis of the recorder database found, as database.py builds it and the store keeps it.

Every key may be missing: an analysis saved by an older version is read again
after an update and lacks what came later, and a size report of the recorder
fills only a few. So it is read with ``get``.
"""

from __future__ import annotations

from typing import TypedDict


class EntityInfo(TypedDict, total=False):
    """The state history of one entity."""

    rows: int
    rows_24h: int
    # characters of the states and of the attributes (shared ones by share)
    state_len: int
    attr_len: float
    # rows only written because an attribute changed
    attr_only: int
    # the first and the last row as read from the database
    oldest: float | None
    newest: float | None
    # where a purge since the analysis cut (estimate.py)
    cut_from: float
    # rows of its long-term statistics, both tables
    stat_rows: int
    est_attr_bytes: int
    # with the attributes
    est_state_bytes: int
    # with the statistics too
    est_bytes: int


class StatisticInfo(TypedDict, total=False):
    """One long-term statistic, both tables together."""

    source: str
    rows: int
    last: float | None
    # filled by an import, not by the entity of that name
    imported: bool
    est_bytes: int


class EventInfo(TypedDict, total=False):
    """The rows of one event type."""

    event_type: str
    rows: int
    est_bytes: int


class Obsolete(TypedDict, total=False):
    """Rows older than the retention, which the next purge deletes."""

    states: int
    events: int
    bytes: int
    keep_days: int
    # the oldest state or event, whether it is due or not
    oldest: float | None


class Totals(TypedDict, total=False):
    """The tables as a whole, and what the byte figures are worth."""

    state_rows: int
    statistic_rows: int
    event_rows: int
    calibrated: bool
    estimated_sizes: bool
    scaled_to_file: bool
    table_sizes_error: str | None
    # Home Assistant measured the bytes itself (recorder_usage.py)
    sizes_from_recorder: bool
    # attribute rows: used by several entities, used by no state
    shared_attribute_rows: int
    loose_attribute_rows: int
    loose_attribute_bytes: int


class Analysis(TypedDict, total=False):
    """One run of the analysis."""

    generated_at: float
    duration_s: float
    dialect: str
    entities: dict[str, EntityInfo]
    statistics: dict[str, StatisticInfo]
    events: list[EventInfo]
    # they are kept for a day: measured when
    table_sizes: dict[str, int]
    table_sizes_at: float
    # SQLite only
    freelist_bytes: int | None
    obsolete: Obsolete
    totals: Totals


class Progress(TypedDict):
    """How far a running analysis is."""

    # the table it reads, or "recorder" for Home Assistant's own report
    phase: str
    # 0 to 1
    share: float


class Amount(TypedDict):
    """How many of something there are, and their bytes."""

    count: int
    bytes: int
