"""The overview the coordinator builds with every update: the panel's first page and the sensors."""

from __future__ import annotations

from typing import TypedDict

from .addons import Sizes
from .analysis_types import Amount, Obsolete, Progress
from .database import Engine, Schema
from .disk import Forecast, Node, Usage
from .emergency import SystemLog
from .files import Scan
from .lean_templates import Copy
from .purge_watch import PurgeStatus
from .recorder_settings import RecorderStatus
from .repack import Plan as RepackPlan
from .store import Integrity, Writer
from .watch import Hint


class Disk(Usage):
    """The disk that holds the configuration."""

    percent_used: float


class Database(TypedDict):
    """The recorder database. What only an analysis knows is None without one, not 0."""

    size: int | None
    dialect: str | None
    engine: Engine
    # None: not checked yet
    schema: Schema | None
    keep_days: int
    analysis_at: float | None
    analysis_running: bool
    analysis_progress: Progress | None
    freelist_bytes: int
    orphan_entities: int | None
    orphan_entity_bytes: int | None
    orphan_statistics: int | None
    orphan_statistic_bytes: int | None
    obsolete: Obsolete | None
    unused_attribute_rows: int | None
    # None: not SQLite
    repack: RepackPlan | None
    integrity: Integrity | None


class Backups(TypedDict):
    """The backups Home Assistant knows."""

    # they could be read
    available: bool
    count: int
    local_count: int
    local_total: int
    # small ones at each location
    small: dict[str, int]
    rotation_enabled: bool
    thinning_paused: bool
    # what the rotation deletes, or would if it were on
    deletable_bytes: int
    deletable_count: int
    # every copy with no other location, whatever keeps it (or not)
    only_local_count: int


class Reclaimable(TypedDict):
    """The bytes a cleanup gets back, by part."""

    backups: int
    files: int
    orphans: int
    unused_attributes: int
    repack: int
    total: int
    # parts not known yet: they count as 0
    unknown: list[str]


class Logging(TypedDict):
    """Home Assistant's log."""

    # integrations and libraries that log everything
    debug: list[str]
    log_bytes: int | None


class Overview(TypedDict):
    """Everything together (StorageCoordinator._async_update_data)."""

    updated_at: str
    is_hassio: bool
    disk: Disk
    breakdown: Node | None
    addon_names: dict[str, str]
    addons: Sizes | None
    lean_templates: dict[str, Copy]
    forecast: Forecast
    database: Database
    backups: Backups
    # None: not looked at yet
    files: Scan | None
    reclaimable: Reclaimable
    recorder: RecorderStatus
    # the disk is nearly full: the panel offers the emergency path
    emergency: bool
    retention_potential: Amount | None
    logging: Logging
    # None: not checked yet
    heavy_writers: list[Writer] | None
    nightly_purge: PurgeStatus | None
    unused_statistics: Amount | None
    dead_entities: Amount | None
    switched_off: Amount | None
    post_disable: list[Hint]
    # for the problem sensor: what needs a look now (see problems())
    problems: list[str]
    # problems that could not be judged this time (notifications keep their state)
    problems_unknown: list[str]
    # where entities are used cannot all be read now: lists offer less (panel note)
    usage_unknown: bool
    # apps that may read history, but cannot be looked into (panel note)
    usage_unseen: list[str]
    system_log: SystemLog | None
    freed_total: int
    # what runs now
    busy: str | None
    # what the overview suggests, counted for automations
    open_recommendations: list[str]
