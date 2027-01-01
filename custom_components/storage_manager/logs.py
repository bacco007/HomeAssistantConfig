"""Find debug logging that was left switched on."""

from __future__ import annotations

from collections.abc import Mapping
import logging
from pathlib import Path

from homeassistant.core import HomeAssistant

LOG_FILE = "home-assistant.log"
PREFIXES = ("homeassistant.components.", "custom_components.")


def _source(name: str) -> str:
    """Integration domain for an integration logger, else the library name."""
    for prefix in PREFIXES:
        if name.startswith(prefix):
            return name[len(prefix) :].split(".", 1)[0]
    return name.split(".", 1)[0]


def _switched_on(hass: HomeAssistant) -> set[str] | None:
    """The loggers Home Assistant itself set to debug; None when it does not say.

    Its logger integration keeps every level it sets, from the YAML, the button
    and the action, in ``overrides``. That is internal: without it None.
    """
    overrides = getattr(hass.data.get("logger"), "overrides", None)
    if not isinstance(overrides, Mapping):
        return None
    return {str(name) for name, level in overrides.items() if level == logging.DEBUG}


def debug_sources(hass: HomeAssistant, manager: logging.Manager | None = None) -> list[str]:
    """Integrations and libraries whose logger is set to debug explicitly.

    Only loggers with an explicit level count: what the logger integration,
    the "Enable debug logging" button or ``logger.set_level`` set. A library
    counts only when Home Assistant set it: some, such as pyasn1 and scapy, set
    a logger of their own to debug when they load, and write nothing with it.
    "default" stands for the root logger.
    """
    manager = manager or logging.Logger.manager
    switched_on = _switched_on(hass)
    found: set[str] = set()
    if manager.root.level == logging.DEBUG:
        found.add("default")
    for name, logger in list(manager.loggerDict.items()):
        if not isinstance(logger, logging.Logger) or logger.level != logging.DEBUG:
            continue
        if switched_on is None or name.startswith(PREFIXES) or name in switched_on:
            found.add(_source(name))
    return sorted(found)


def log_file_size(config_dir: str) -> int | None:
    """Size of Home Assistant's own log file, None if there is none."""
    path = Path(config_dir) / LOG_FILE
    try:
        return path.stat().st_size
    except OSError:
        return None
