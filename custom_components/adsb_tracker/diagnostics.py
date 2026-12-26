"""Privacy-preserving diagnostics (no aircraft identifiers, coordinates or URL)."""

async def async_get_config_entry_diagnostics(hass, entry):
    c = entry.runtime_data
    d = c.data or {}
    return {
        "settings": {k: v for k, v in c.settings.items()
                     if k not in ("url", "latitude", "longitude")},
        "receiver_connected": c.last_update_success,
        "last_success": c.last_success,
        "counts": {k: len(d.get(k, [])) for k in
                   ("planes", "positioned", "nearby", "overhead", "emergency")},
        "api_status": d.get("api_status"),
        "api_requests": d.get("api_requests"),
        "aircraft_cache_size": len(c.enrichment.aircraft.items),
        "route_cache_size": len(c.enrichment.route.items),
        "daily_counts": {"aircraft": len(c.daily.aircraft), "flights": len(c.daily.flights),
                         "overhead": len(c.daily.overhead)},
    }
