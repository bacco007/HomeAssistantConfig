"""Account diagnostics without connection, identity or listening data."""


async def async_get_config_entry_diagnostics(hass, entry):
    coordinator = entry.runtime_data
    poller = coordinator.poller
    return {
        "period": poller.settings.period,
        "groups": list(poller.settings.groups),
        "last_attempt": poller.last_refresh,
        "public_token_rejected": poller.auth_failed,
        "storage_failed": coordinator.storage_failed,
        "poll_interval_seconds": coordinator.update_interval.total_seconds(),
        "errors": dict(poller.errors),
        "cached_reports": len(poller.cache),
        "datasets": {
            dataset: {
                "available": dataset in poller.rows,
                "last_success": poller.rows.get(dataset, {}).get("fetched_at"),
            }
            for dataset in poller.keys
        },
    }
