"""What the panel is told about InfluxDB (influx.py), and what it asks for.

The times values are kept, the list of entities and the archive have theirs in
their own modules; what is stored is in store.py.
"""

from __future__ import annotations

from typing import TypedDict

from .app_setup import SetupState
from .influx_archive import Status as ArchiveStatus
from .influx_keep import KeepStatus
from .influx_refused import Status as RefusedStatus
from .influx_setup import Suggestion
from .influx_yaml import Meaning
from .network_search import Near
from .store import Filled


class Unreadable(TypedDict):
    """The configuration could not be read."""

    readable: bool


class Lines(Meaning):
    """The user's own ``influxdb:`` lines."""

    readable: bool
    # what the connection in them is worth: used, no_address, taken_over or
    # other; None: they name none
    connection: str | None


class Saving(TypedDict):
    """The switch "send less": what it does, what it saves, what was measured."""

    on: bool
    # ready, or why it cannot be switched
    state: str
    attributes: list[str]
    # the share of the room, as expected
    expected: float | None
    # bytes a day
    before: float | None
    now: float | None
    # when that is known
    measured_at: float | None
    # the lines to write by hand
    yaml: str


class Counted(TypedDict):
    """How many entities are sent, of how many."""

    count: int
    total: int


class Size(TypedDict):
    """The room InfluxDB takes, in bytes."""

    bytes: float
    at: float
    per_day: float | None


class Server(TypedDict):
    """The InfluxDB that is connected."""

    url: str
    database: str
    version: str | None
    # seconds after which it deletes by itself
    keeps: int | None
    # False: it does not say whether it does; ``keeps`` is None then too
    keeps_known: bool
    error: str | None


# how far the copy is: blocks of time, and the two ends of what is copied.
# "from" is a word of Python, hence this form
Progress = TypedDict("Progress", {"done": int, "of": int, "from": float, "at": float})


class CopyStatus(TypedDict):
    """The copy of the statistics."""

    on: bool
    running: bool
    progress: Progress | None
    copied_to: float | None
    checked_at: float | None
    hours: int
    statistics: int
    error: str | None
    # the oldest hour in Home Assistant, and the oldest ever copied
    first: float | None
    since: float | None
    failed_since: float | None


class Named(TypedDict):
    """An area or a label."""

    id: str
    name: str


class ChoiceStatus(TypedDict):
    """The choice, what it means now, and whether Home Assistant follows it."""

    mode: str
    entities: list[str]
    areas: list[str]
    labels: list[str]
    # "all", "active", "by_hand" (a file someone else wrote) or "packages" (no folder for it)
    state: str
    # a filter of the user's own decides what is sent, also with "all"
    own_filter: bool
    count: int | None
    yaml: str | None
    all_areas: list[Named]
    all_labels: list[Named]


class ChoiceCount(TypedDict):
    """What a choice would mean."""

    entities: int
    statistics: int


class Offered(TypedDict):
    """What the page offers while nothing is connected."""

    # beside Home Assistant, at one of its usual names
    near: Near | None
    apps: list[Suggestion]
    can_install: bool
    # room on the disk, in bytes, where the app can be installed
    free: int | None


class Status(Offered):
    """Everything the panel shows about InfluxDB."""

    connected: bool
    # whether Home Assistant's integration runs; None: only YAML, not known
    sending: bool | None
    yaml: Lines | Unreadable | None
    server: Server | None
    sent: Counted | None
    size: Size | None
    sparse: Saving | None
    keep: KeepStatus | None
    archive: ArchiveStatus
    refused: RefusedStatus
    away_since: float | None
    filling: bool
    filled: Filled | None
    setup: SetupState | None
    setup_running: bool
    # what to write by hand where Home Assistant has no dialog for it
    lines: str | None
    copy: CopyStatus
    choice: ChoiceStatus
    # without the dialog the integration reads the filter only at a start
    restart: bool
