"""Attribute rows no state points at any more: measured by the analysis, deleted here.

Home Assistant's own purge deletes an attribute row only together with the
last state that used it. One that lost its states another way (an external
tool, an interrupted migration, an old recorder version) is never looked at
again, neither by the nightly purge nor by a repack. Home Assistant 2026.12
lists their size as "Without a known entity or statistic".

No history hangs on these rows, so nothing is lost and there is nothing an
Undo could bring back. Whether a row is unused is decided again right before
it is deleted, on the recorder thread and after the recorder committed what it
holds, never from the analysis.
"""

from __future__ import annotations

import asyncio
from collections.abc import Callable
import logging
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.recorder import session_scope
from sqlalchemy import bindparam, text
from sqlalchemy.orm import Session

from .recorder_tasks import async_run_on_recorder

_LOGGER = logging.getLogger(__name__)

# attribute rows looked at per recorder task: state writes go on in between
CHUNK = 4000

Q_BOUNDS = text("SELECT MIN(attributes_id), MAX(attributes_id) FROM state_attributes")
# the last id of the next chunk: ids can have large gaps, so a chunk is a
# number of rows, not a range of ids
Q_CHUNK_END = text(
    "SELECT MAX(attributes_id) FROM (SELECT attributes_id FROM state_attributes "
    "WHERE attributes_id > :after AND attributes_id <= :last "
    "ORDER BY attributes_id LIMIT :n) chunk"
)
Q_UNUSED = text(
    "SELECT sa.attributes_id, LENGTH(sa.shared_attrs) FROM state_attributes sa "
    "WHERE sa.attributes_id > :after AND sa.attributes_id <= :upto "
    "AND NOT EXISTS (SELECT 1 FROM states s WHERE s.attributes_id = sa.attributes_id)"
)
Q_DELETE = text("DELETE FROM state_attributes WHERE attributes_id IN :ids").bindparams(
    bindparam("ids", expanding=True)
)


def delete_chunk(
    session: Session, after: int, last: int, limit: int, ids: set[int]
) -> tuple[int | None, int]:
    """Delete the unused rows among the next ``limit`` attribute rows.

    Fills ``ids`` with the ids it deletes, before it deletes them. Returns the
    last id looked at (None: no rows left) and the length of the attributes.
    """
    upto = session.execute(Q_CHUNK_END, {"after": after, "last": last, "n": limit}).scalar()
    if upto is None:
        return None, 0
    rows = session.execute(Q_UNUSED, {"after": after, "upto": int(upto)}).all()
    ids.update(int(attributes_id) for attributes_id, _ in rows)
    if ids:
        session.execute(Q_DELETE, {"ids": sorted(ids)})
    return int(upto), sum(int(length or 0) for _, length in rows)


def evict(instance: Any, ids: set[int]) -> None:
    """Make the recorder forget the deleted rows (recorder thread).

    It keeps recently used attributes in a cache: without this the next state
    with the same attributes would point at a row that is gone.
    """
    manager = getattr(instance, "state_attributes_manager", None)
    if manager is None or not ids:
        return
    try:
        manager.evict_purged(ids)
    except Exception:  # noqa: BLE001 - an older recorder: drop the whole cache
        _LOGGER.debug("evict_purged failed, resetting the attributes cache", exc_info=True)
        manager.reset()


async def async_delete_unused(
    hass: HomeAssistant,
    *,
    chunk: int = CHUNK,
    on_chunk: Callable[[dict[str, int], float], None] | None = None,
) -> dict[str, int]:
    """Delete every attribute row no state uses, in chunks on the recorder thread.

    Rows written after the start are not looked at. Returns the number of
    rows deleted and the length of their attributes; ``on_chunk`` gets the same
    so far, with the share done, after every chunk.
    """
    bounds: list[tuple[int, int]] = []

    def read_bounds(instance: Any) -> None:
        with session_scope(session=instance.get_session(), read_only=True) as session:
            low, high = session.execute(Q_BOUNDS).one()
        if low is not None:
            bounds.append((int(low), int(high)))

    if not await async_run_on_recorder(hass, read_bounds):  # pragma: no cover
        raise HomeAssistantError("Recorder tasks are not available")
    total = {"rows": 0, "length": 0}
    if not bounds:
        return total
    first, last = bounds[0]
    after = first - 1
    while True:
        done: list[tuple[int | None, int, int]] = []

        def job(instance: Any, start: int = after, out: list[Any] = done) -> None:
            ids: set[int] = set()
            try:
                with session_scope(session=instance.get_session()) as session:
                    upto, length = delete_chunk(session, start, last, chunk, ids)
            finally:
                # also when the commit reports an error: it may have gone
                # through, and forgetting a row that is still there is harmless
                evict(instance, ids)
            out.append((upto, len(ids), length))

        if not await async_run_on_recorder(hass, job):  # pragma: no cover
            raise HomeAssistantError("Recorder tasks are not available")
        upto, rows, length = done[0]
        total["rows"] += rows
        total["length"] += length
        # no rows left counts as the end
        after = last if upto is None else upto
        if on_chunk is not None:
            on_chunk(total, (after - first + 1) / (last - first + 1))
        if after >= last:
            return total
        await asyncio.sleep(0)
