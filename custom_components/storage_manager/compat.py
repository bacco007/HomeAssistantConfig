"""What differs between the Home Assistant versions Storage Manager runs on."""

from __future__ import annotations

from importlib import import_module
from typing import TYPE_CHECKING

from homeassistant.const import MAJOR_VERSION, MINOR_VERSION

if TYPE_CHECKING:
    from homeassistant.components.binary_sensor.const import BinarySensorDeviceClass
    from homeassistant.components.http.server import StaticPathConfig
    import probatio as vol
else:
    # these moved to modules of their own after 2025.12; the old place still
    # has them in the newer versions
    from homeassistant.components.binary_sensor import BinarySensorDeviceClass
    from homeassistant.components.http import StaticPathConfig

    # Home Assistant validates with probatio since 2026.9, with voluptuous
    # before. It must be the one Home Assistant uses itself: the other may be
    # installed too, and its schemas and errors mean nothing to Home Assistant.
    vol = import_module("probatio" if (MAJOR_VERSION, MINOR_VERSION) >= (2026, 9) else "voluptuous")

__all__ = ["BinarySensorDeviceClass", "StaticPathConfig", "vol"]
