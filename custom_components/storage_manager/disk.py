"""Disk usage, Supervisor breakdown and growth forecast."""

from __future__ import annotations

import logging
import math
import shutil
from typing import Any, TypedDict

from homeassistant.core import HomeAssistant
from homeassistant.helpers.hassio import is_hassio

from .const import FORECAST_MIN_SPAN_HOURS, FORECAST_WINDOW_DAYS

_LOGGER = logging.getLogger(__name__)

# Friendly ids of the Supervisor's disk usage tree (v1 and v2 terminology)
KNOWN_CATEGORIES = {
    "system": "system",
    "homeassistant": "homeassistant",
    "addons_data": "apps_data",
    "apps_data": "apps_data",
    "addons_config": "apps_config",
    "apps_config": "apps_config",
    "media": "media",
    "share": "share",
    "backup": "backup",
    "ssl": "ssl",
}


class Usage(TypedDict):
    """The disk that holds the configuration."""

    total: int
    used: int
    free: int


class Node(TypedDict):
    """A folder or category in the Supervisor's disk usage tree."""

    id: str
    label: str
    used_bytes: int
    total_bytes: int | None
    # the largest first
    children: list[Node]


class Forecast(TypedDict):
    """How the disk fills; None where nobody can say (see forecast)."""

    # bytes a day, with the range of two standard errors
    growth_per_day: int | None
    growth_low: int | None
    growth_high: int | None
    days_until_full: float | None
    days_full_min: float | None
    days_full_max: float | None
    # the time the samples cover
    span_days: float | None


def local_disk_usage(path: str) -> Usage:
    """Return total/used/free for the filesystem holding path (blocking)."""
    usage = shutil.disk_usage(path)
    return {"total": usage.total, "used": usage.total - usage.free, "free": usage.free}


async def async_supervisor_breakdown(hass: HomeAssistant) -> Node | None:
    """Return the Supervisor's disk usage tree, or None when not available.

    Uses max_depth=2 so the add-on data folder lists one child per add-on.
    """
    if not is_hassio(hass):
        return None
    try:
        # Imported lazily: hassio is only an after_dependency.
        from homeassistant.components.hassio import (  # noqa: PLC0415
            get_supervisor_client,
        )

        client = get_supervisor_client(hass)
        usage = await client.host.get_disk_usage(max_depth=2)
    except Exception as err:  # noqa: BLE001 - Supervisor may be busy/older
        _LOGGER.debug("Supervisor disk usage not available: %s", err)
        return None

    def _convert(node: Any) -> Node:
        children = [_convert(c) for c in (node.children or [])]
        children.sort(key=lambda c: c["used_bytes"], reverse=True)
        node_id = str(node.id)
        return {
            "id": KNOWN_CATEGORIES.get(node_id, node_id),
            "label": node.label,
            "used_bytes": int(node.used_bytes or 0),
            "total_bytes": int(node.total_bytes) if node.total_bytes else None,
            "children": children,
        }

    return _convert(usage)


async def async_supervisor_repair(hass: HomeAssistant) -> None:
    """Ask the Supervisor to prune unused Docker images, containers and builds."""
    from homeassistant.components.hassio import (  # noqa: PLC0415
        get_supervisor_client,
    )

    await get_supervisor_client(hass).supervisor.repair()


def forecast(samples: list[list[float]], now_ts: float) -> Forecast:
    """Linear regression over recent samples.

    Returns growth per day (bytes) and days until the disk is full,
    None when there is not enough data or usage is not growing. The
    range (``growth_low``/``growth_high``, ``days_full_min``/
    ``days_full_max``) is two standard errors of the slope either way;
    ``days_full_max`` is None while the slow end does not grow.
    """
    window_start = now_ts - FORECAST_WINDOW_DAYS * 86400
    points = [(s[0], s[1]) for s in samples if s[0] >= window_start]
    result: Forecast = {
        "growth_per_day": None,
        "days_until_full": None,
        "growth_low": None,
        "growth_high": None,
        "days_full_min": None,
        "days_full_max": None,
        "span_days": None,
    }
    if len(points) < 3:
        return result
    span_h = (points[-1][0] - points[0][0]) / 3600
    if span_h < FORECAST_MIN_SPAN_HOURS:
        return result

    n = len(points)
    mean_x = sum(p[0] for p in points) / n
    mean_y = sum(p[1] for p in points) / n
    var_x = sum((p[0] - mean_x) ** 2 for p in points)
    if var_x == 0:
        return result
    cov = sum((p[0] - mean_x) * (p[1] - mean_y) for p in points)
    slope_per_s = cov / var_x
    growth_per_day = slope_per_s * 86400
    result["growth_per_day"] = int(growth_per_day)
    result["span_days"] = round(span_h / 24, 1)

    # two standard errors of the slope: the band the forecast draws
    intercept = mean_y - slope_per_s * mean_x
    residual = sum((p[1] - (intercept + slope_per_s * p[0])) ** 2 for p in points)
    spread = 2 * math.sqrt(residual / max(n - 2, 1) / var_x) * 86400
    result["growth_low"] = int(growth_per_day - spread)
    result["growth_high"] = int(growth_per_day + spread)

    total = samples[-1][2]
    used = samples[-1][1]
    free = max(total - used, 0)

    def _days(growth: float) -> float | None:
        # ignore noise below 1 MiB/day
        return round(free / growth, 1) if growth > 1024 * 1024 else None

    result["days_until_full"] = _days(growth_per_day)
    result["days_full_min"] = _days(growth_per_day + spread)
    result["days_full_max"] = _days(growth_per_day - spread)
    return result
