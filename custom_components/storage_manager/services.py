"""Actions of Storage Manager."""

from __future__ import annotations

from typing import Any, cast

from homeassistant.core import (
    HomeAssistant,
    ServiceCall,
    ServiceResponse,
    SupportsResponse,
    callback,
)
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.service import async_register_admin_service

from . import errors
from .compat import vol
from .const import ACTION_TIERS, DOMAIN
from .coordinator import StorageCoordinator
from .small_backups import FOLDERS, async_create_from_action
from .targets import ALL_CLEAN_TARGETS

ENSURE_LIST = vol.EnsureList() if hasattr(vol, "EnsureList") else cv.ensure_list

SERVICE_CLEANUP = "cleanup"
SERVICE_ANALYZE = "analyze_database"
SERVICE_SET_RETENTION = "set_retention"
SERVICE_RUN_NIGHTLY = "run_nightly"
SERVICE_TEST_NOTIFICATION = "send_test_notification"
SERVICE_CREATE_BACKUP = "create_backup"

# dead entities need an explicit selection: only the panel offers them
SERVICE_TARGETS = tuple(t for t in ALL_CLEAN_TARGETS if t not in ("dead", "statistics_age"))

CLEANUP_SCHEMA = vol.Schema(
    {
        vol.Optional("targets"): vol.All(ENSURE_LIST, [vol.In(SERVICE_TARGETS)]),
        vol.Optional("dry_run", default=False): cv.boolean,
    }
)
RETENTION_SCHEMA = vol.Schema(
    {
        vol.Required("entity_id"): cv.entity_ids,
        vol.Required("tier"): vol.In(ACTION_TIERS),
        vol.Optional("purge_now", default=True): cv.boolean,
    }
)


_NAMES = vol.All(ENSURE_LIST, [cv.string])
_FOLDERS = vol.All(ENSURE_LIST, [vol.In(list(FOLDERS))])
BACKUP_SCHEMA = vol.Schema(
    {
        vol.Optional("name"): cv.string,
        vol.Optional("include_addons"): _NAMES,
        vol.Optional("include_folders"): _FOLDERS,
        vol.Optional("exclude_addons"): _NAMES,
        vol.Optional("exclude_folders"): _FOLDERS,
        vol.Optional("include_database", default=True): cv.boolean,
        vol.Optional("locations"): _NAMES,
        vol.Optional("series"): vol.All(cv.string, vol.Length(min=1, max=100)),
        vol.Optional("keep"): vol.All(vol.Coerce(int), vol.Range(min=1, max=100)),
    }
)


def _coordinator(hass: HomeAssistant) -> StorageCoordinator:
    entries = hass.config_entries.async_loaded_entries(DOMAIN)
    if not entries:
        raise ServiceValidationError(translation_domain=DOMAIN, translation_key="not_loaded")
    return cast(StorageCoordinator, entries[0].runtime_data)


@callback
def async_setup_services(hass: HomeAssistant) -> None:
    """Register actions."""

    async def _cleanup(call: ServiceCall) -> ServiceResponse:
        coordinator = _coordinator(hass)
        targets: list[str] = call.data.get("targets") or coordinator.safe_targets()
        with errors.for_people():
            if call.data["dry_run"]:
                preview = await coordinator.async_preview(targets)
                # the action selects when it runs: a plan id would be of no use here
                preview.pop("plan_id", None)
                shown: Any = {"dry_run": True, **preview}
                return dict(shown)
            result: Any = await coordinator.async_clean(targets)
        if blocked := result["blocked"]:
            # nothing was deleted: an automation must not take this for done
            raise await errors.async_blocked(hass, blocked, what="cleanup_blocked")
        return {"dry_run": False, **result}

    async def _analyze(call: ServiceCall) -> ServiceResponse:
        coordinator = _coordinator(hass)
        with errors.for_people():
            result = await coordinator.async_run_analysis()
        top = sorted(result["entities"].items(), key=lambda kv: kv[1]["est_bytes"], reverse=True)[
            :20
        ]
        totals: dict[str, Any] = {**result["totals"]}
        return {
            "generated_at": result["generated_at"],
            "duration_s": result["duration_s"],
            "totals": totals,
            "top_entities": [
                {
                    "entity_id": eid,
                    "est_bytes": info["est_bytes"],
                    "rows": info["rows"],
                    "rows_24h": info["rows_24h"],
                }
                for eid, info in top
            ],
        }

    async def _set_retention(call: ServiceCall) -> None:
        coordinator = _coordinator(hass)
        with errors.for_people():
            result = await coordinator.async_apply_recorder_changes(
                retention={eid: call.data["tier"] for eid in call.data["entity_id"]},
                purge_now=call.data["purge_now"],
            )
        if blocked := result.get("blocked"):
            # nothing was changed: an automation must not take this for done
            raise await errors.async_blocked(hass, blocked, what="retention_blocked")

    # every action deletes, rewrites or copies data: administrators only
    async_register_admin_service(
        hass,
        DOMAIN,
        SERVICE_CLEANUP,
        _cleanup,
        schema=CLEANUP_SCHEMA,
        supports_response=SupportsResponse.OPTIONAL,
    )
    async_register_admin_service(
        hass, DOMAIN, SERVICE_ANALYZE, _analyze, supports_response=SupportsResponse.OPTIONAL
    )
    async_register_admin_service(
        hass, DOMAIN, SERVICE_SET_RETENTION, _set_retention, schema=RETENTION_SCHEMA
    )

    async def _run_nightly(call: ServiceCall) -> ServiceResponse:
        answer: Any = await _coordinator(hass).async_nightly("action")
        summary: ServiceResponse = answer
        return summary

    async_register_admin_service(
        hass, DOMAIN, SERVICE_RUN_NIGHTLY, _run_nightly, supports_response=SupportsResponse.OPTIONAL
    )

    async def _create_backup(call: ServiceCall) -> ServiceResponse:
        answer: Any = await async_create_from_action(_coordinator(hass), dict(call.data))
        response: ServiceResponse = answer
        return response

    async_register_admin_service(
        hass,
        DOMAIN,
        SERVICE_CREATE_BACKUP,
        _create_backup,
        schema=BACKUP_SCHEMA,
        supports_response=SupportsResponse.OPTIONAL,
    )

    async def _test_notification(call: ServiceCall) -> ServiceResponse:
        sent: list[Any] = list(await _coordinator(hass).async_send_test_notification())
        return {"sent": sent}

    async_register_admin_service(
        hass,
        DOMAIN,
        SERVICE_TEST_NOTIFICATION,
        _test_notification,
        supports_response=SupportsResponse.OPTIONAL,
    )
