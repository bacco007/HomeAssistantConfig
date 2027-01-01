"""Home Assistant's own database usage report, when the recorder offers it.

Home Assistant 2026.12 and newer measure which entities and statistics use
space in the recorder database (``recorder/database_usage``, the Database
card on the Storage page). Where that
report exists, Storage Manager uses it twice:

- before its own analysis has run once, the report fills the sizes so the
  database map shows at once;
- after each own analysis, its byte figures per entity and per statistic
  replace the own estimates, so the numbers match the ones Home Assistant
  shows itself. The own analysis keeps what the report does not have: rows
  per day, the newest row, attributes and advice.

The module is internal to the recorder: the import is guarded, and without
it, or when it fails, Storage Manager works as before.
"""

from __future__ import annotations

from datetime import datetime
import importlib
import logging
import sys
import time
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers.recorder import get_instance

from .analysis_types import Analysis, EntityInfo

_LOGGER = logging.getLogger(__name__)

LAST_REFRESH = "storage_manager_usage_refreshed"
REFRESH_EVERY = 3600
MODULE = "homeassistant.components.recorder.database_usage"
MISSING_KEY = "storage_manager_usage_module_missing"


async def _async_module(hass: HomeAssistant) -> Any:
    """The recorder's report module, or None in versions without it; looked up once.

    Only in newer Home Assistant versions, so it is looked up by name. A failed
    import searches the file system: in the executor, never in the event loop,
    and not again with every analysis.
    """
    if (module := sys.modules.get(MODULE)) is not None:
        return module
    if hass.data.get(MISSING_KEY):
        return None
    try:
        return await hass.async_add_import_executor_job(importlib.import_module, MODULE)
    except ImportError:
        hass.data[MISSING_KEY] = True
        return None


async def _async_report(hass: HomeAssistant, *, fresh: bool) -> dict[str, Any] | None:
    """The recorder's report; the one it keeps when not fresh. None when there is none.

    Not fresh never starts a scan: a page load must not wait for the whole
    database to be read.
    """
    database_usage = await _async_module(hass)
    if database_usage is None:
        return None
    key = getattr(database_usage, "DATA_DATABASE_USAGE", None)
    cache = hass.data.get(key) if key is not None else None
    if cache is None:
        return None
    if not fresh:
        # the last report, kept for an hour, or nothing
        usage = getattr(cache, "usage", None)
        return dict(usage) if isinstance(usage, dict) else None
    instance = get_instance(hass)
    if getattr(instance, "migration_in_progress", False):
        return None
    # also when the report fails or has no table sizes: at most one scan an hour
    hass.data[LAST_REFRESH] = time.time()
    try:
        report = await cache.async_refresh(get_instance(hass))
    except Exception:  # noqa: BLE001 - an internal API: the own analysis follows anyway
        _LOGGER.debug("The recorder's database usage report is not available", exc_info=True)
        return None
    return report if isinstance(report, dict) else None


def _statistic_bytes(report: dict[str, Any]) -> dict[str, int]:
    """Statistic id -> bytes in both statistics tables; empty without table sizes."""
    sizes: dict[str, int] = {}
    for item in report.get("statistics") or []:
        statistic_id = item.get("statistic_id")
        if not statistic_id or item.get("statistics_bytes") is None:
            continue
        sizes[str(statistic_id)] = int(item.get("statistics_bytes") or 0) + int(
            item.get("statistics_short_term_bytes") or 0
        )
    return sizes


async def async_entity_sizes(hass: HomeAssistant) -> dict[str, EntityInfo] | None:
    """Entity -> {"rows", "est_bytes"} from the recorder's report; None when there is none."""
    report = await _async_report(hass, fresh=False)
    if report is None or report.get("tables") is None:
        # without table sizes the report has no bytes: no figures rather than zeros
        return None
    stats = _statistic_bytes(report)
    sizes: dict[str, EntityInfo] = {}
    for item in report.get("entities") or []:
        entity_id = item.get("entity_id")
        if not entity_id:
            continue
        state_bytes = int(item.get("states_bytes") or 0) + int(item.get("attributes_bytes") or 0)
        sizes[str(entity_id)] = {
            "rows": int(item.get("states") or 0),
            "est_bytes": state_bytes + stats.get(str(entity_id), 0),
            "est_state_bytes": state_bytes,
        }
    return sizes


async def async_adopt(hass: HomeAssistant, result: Analysis) -> bool:
    """Take the byte figures of a fresh report into an own analysis result.

    Only when the recorder could measure its tables: without table sizes the
    report has no bytes, and the own (scaled) estimate stays. Entities and
    statistics the report does not name keep their own estimate. True when
    the figures were taken.
    """
    # the report reads the whole database: at most one fresh report an hour,
    # otherwise the one Home Assistant keeps, when it is newer than this analysis
    now = time.time()
    fresh = now - float(hass.data.get(LAST_REFRESH) or 0) >= REFRESH_EVERY
    report = await _async_report(hass, fresh=fresh)
    if report is None or report.get("tables") is None:
        return False
    started = float(result.get("generated_at") or now) - float(result.get("duration_s") or 0)
    generated = report.get("generated_at")
    stamp = generated.timestamp() if isinstance(generated, datetime) else None
    if stamp is None or stamp < started:
        # from before this analysis (a cleanup may lie in between): rows and bytes would not match
        return False
    entities = {
        str(item["entity_id"]): item
        for item in report.get("entities") or []
        if item.get("entity_id") and item.get("states_bytes") is not None
    }
    stats = _statistic_bytes(report)
    for statistic_id, item in (result.get("statistics") or {}).items():
        if statistic_id in stats:
            item["est_bytes"] = stats[statistic_id]
    for entity_id, info in (result.get("entities") or {}).items():
        stat_part = int(info.get("est_bytes", 0)) - int(info.get("est_state_bytes", 0))
        if entity_id in stats:
            stat_part = stats[entity_id]
        if (core := entities.get(entity_id)) is not None:
            info["est_attr_bytes"] = int(core.get("attributes_bytes") or 0)
            info["est_state_bytes"] = int(core.get("states_bytes") or 0) + info["est_attr_bytes"]
        info["est_bytes"] = int(info.get("est_state_bytes", 0)) + max(stat_part, 0)
    totals = result.setdefault("totals", {})
    totals["sizes_from_recorder"] = True
    totals["calibrated"] = True
    return True
