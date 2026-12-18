"""Every custom integration Home Assistant found in ``custom_components``, and whether it is loaded.

The config entries only name integrations that are set up in the interface. One that was installed
and never set up, or that is set up in YAML, has none. "Loaded" is what Home Assistant says itself
(``hass.config.components``); a platform such as ``demo.sensor`` counts for ``demo`` as well.
"""

from __future__ import annotations

from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.loader import async_get_custom_components


async def custom_installed(
    hass: HomeAssistant, hacs: dict[str, dict[str, Any]] | None = None
) -> list[dict[str, Any]] | None:
    """Domain, name, version and state of each custom integration; ``None`` when it cannot be read."""
    try:
        found = await async_get_custom_components(hass)
        loaded = {part for name in hass.config.components for part in name.split(".")}
        return [
            {
                "domain": domain,
                "name": integration.name or domain,
                "version": str(integration.version) if integration.version else None,
                "documentation": integration.documentation,
                "loaded": domain in loaded,
                "hacs": (hacs or {}).get(domain),
            }
            for domain, integration in sorted(found.items())
        ]
    except Exception:  # noqa: BLE001 - the list is an extra, the scan goes on without it
        return None
