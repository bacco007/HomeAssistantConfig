"""How often a sensor got a value again after it had none, read from the recorder history.

Some sensors have no value by nature while another one has: "online since" while a device is on the network,
"last online" while it is not. Housekeeper counts that itself from the day it runs (``observations``); the
history gives the answer at once.
"""

from __future__ import annotations

from typing import Any

from homeassistant.core import HomeAssistant

from .meter import recorder_ready

CHUNK = 200  # entities per query


def count_returns(
    hass: HomeAssistant,
    entity_ids: list[str],
    start: float,
    min_seconds: float,
    unavailable: bool = False,
) -> dict[str, int]:
    """Blocking: per entity, how often it had a value again after being ``unknown``, since ``start``.

    Only a stretch of ``unknown`` that lasted ``min_seconds`` counts. ``unavailable`` does not: every restart
    leaves it behind, as it can a short ``unknown``, and a sensor that broke after two restarts would pass for
    one that comes and goes. Rows without a state are skipped. An entity the history does not know gets no entry.
    With ``unavailable`` a stretch of ``unavailable`` (or of both in turns) counts too; the caller asks for more
    returns then.
    """
    gap = ("unknown", "unavailable") if unavailable else ("unknown",)
    from homeassistant.components.recorder.db_schema import States, StatesMeta
    from homeassistant.components.recorder.util import session_scope
    from sqlalchemy import select

    found: dict[str, int] = {}
    with session_scope(hass=hass, read_only=True) as session:
        for offset in range(0, len(entity_ids), CHUNK):
            part = entity_ids[offset : offset + CHUNK]
            rows = session.execute(
                select(StatesMeta.entity_id, States.state, States.last_updated_ts)
                .join(StatesMeta, States.metadata_id == StatesMeta.metadata_id)
                .where(StatesMeta.entity_id.in_(part), States.last_updated_ts >= start)
                .order_by(States.metadata_id, States.last_updated_ts)
            ).all()
            unknown_since: dict[str, float] = {}
            for entity_id, state, at in rows:
                if state is None:
                    continue
                found.setdefault(entity_id, 0)
                if state in gap:
                    unknown_since.setdefault(entity_id, at)
                    continue
                since = unknown_since.pop(entity_id, None)
                if since is not None and state != "unavailable" and at - since >= min_seconds:
                    found[entity_id] += 1
    return found


async def read_returns(
    hass: HomeAssistant,
    entity_ids: list[str],
    start: float,
    min_seconds: float,
    unavailable: bool = False,
) -> dict[str, int] | None:
    """The counts of ``count_returns``, or None when the recorder is not running or the read fails."""
    if not entity_ids or not recorder_ready(hass):
        return None
    try:
        from homeassistant.components.recorder import get_instance

        result: dict[str, Any] = await get_instance(hass).async_add_executor_job(
            count_returns, hass, entity_ids, start, min_seconds, unavailable
        )
    except Exception:  # the history is an extra: a scan never fails because of it
        return None
    return {k: int(v) for k, v in result.items()}
