"""Deleting one automation from its YAML file: what the preview shows.

Only an automation that Housekeeper already reports as unused or switched off for long, that
lives in ``automations.yaml`` and whose file is small enough to be saved whole may be deleted.
Writing, reloading and undo are the cleanup plan's job.
"""

from __future__ import annotations

from collections.abc import Iterable
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.util.yaml import dump

from .const import MAX_FILE_BACKUP
from .references import YAML_FILES, SourceError, find_yaml_item, load_file, load_source


async def preview(hass: HomeAssistant, snapshot: dict[str, Any], entity_id: str) -> dict[str, Any]:
    """The source of one automation, or the reason it cannot be deleted."""
    try:
        loaded = await load_source(hass, snapshot, f"automation:{entity_id}")
    except SourceError as err:
        return {"error": str(err), "fingerprint": None}
    if loaded["file_bytes"] > MAX_FILE_BACKUP:
        return {"error": "file_too_large", "fingerprint": None}
    return {
        "error": None,
        "fingerprint": loaded["hash"],
        "source": loaded["source"],
        "text": dump(loaded["item"])[:4000],
    }


async def deletable_ids(hass: HomeAssistant, automation_ids: Iterable[str]) -> set[str]:
    """Of these automation IDs, the ones the preview can show: in ``automations.yaml``, which is readable and small enough."""
    path = hass.config.path(YAML_FILES["automation"])
    try:
        data, text = await hass.async_add_executor_job(load_file, path)
    except (
        Exception
    ):  # a missing or unreadable file, invalid YAML, a file with tags: none can be deleted  # noqa: BLE001
        return set()
    if len(text.encode("utf-8")) > MAX_FILE_BACKUP:
        return set()
    return {i for i in automation_ids if find_yaml_item("automation", data, str(i)) is not None}
