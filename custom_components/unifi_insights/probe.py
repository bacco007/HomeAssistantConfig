# Copyright 2026 UniFi Insights contributors
"""
Classify what a console's Network and Protect APIs say about a set of credentials.

Setup (``__init__.py``) and the config flow both need to answer the same
question for each application - is it usable, absent, rejecting the key, or
temporarily unreachable - and each used to answer it with its own broad
``except Exception``. That turned server errors and timeouts into "this
console has no Network/Protect", and a camera-free NVR probe into a crash.
"""

from __future__ import annotations

import asyncio
import json
import logging
from dataclasses import dataclass, field
from enum import StrEnum
from http import HTTPStatus
from typing import TYPE_CHECKING, Any, Final, TypeGuard

from unifi_official_api import (
    UniFiAPIError,
    UniFiAuthenticationError,
    UniFiConnectionError,
    UniFiNotFoundError,
    UniFiRateLimitError,
    UniFiResponseError,
    UniFiTimeoutError,
)

if TYPE_CHECKING:
    from collections.abc import Awaitable, Callable
    from contextlib import AbstractAsyncContextManager

    from unifi_official_api.access import UniFiAccessClient
    from unifi_official_api.access.models import AccessDoor
    from unifi_official_api.carrier_fabric import UniFiCarrierFabricClient
    from unifi_official_api.drive import (
        DriveStorageInfo,
        DriveSystemInfo,
        UniFiDriveClient,
    )
    from unifi_official_api.innerspace import (
        InnerSpaceAccessPoint,
        InnerSpaceFloorPlan,
        InnerSpaceInventoryDevice,
        InnerSpaceProject,
        InnerSpaceSwitch,
        UniFiInnerSpaceClient,
    )
    from unifi_official_api.network import UniFiNetworkClient
    from unifi_official_api.protect import (
        Camera,
        ProtectListResult,
        UniFiProtectClient,
    )

_LOGGER = logging.getLogger(__name__)


class ProbeStatus(StrEnum):
    """Outcome of probing one UniFi application."""

    # The application answered with data this integration can use.
    AVAILABLE = "available"
    # The application answered successfully but has nothing to offer
    # (no Network sites, or Protect without an NVR).
    EMPTY = "empty"
    # The console does not expose this application: 404, another 4xx, a
    # redirect, or a 2xx web-UI page instead of JSON.
    UNSUPPORTED = "unsupported"
    # The key was rejected (401/403).
    AUTH_FAILED = "auth_failed"
    # Connection failure, timeout, 408, 5xx or rate limiting - worth retrying.
    UNREACHABLE = "unreachable"
    # Anything else, e.g. a payload that failed to parse.
    ERROR = "error"


@dataclass(frozen=True, slots=True)
class InnerSpaceProbePayload:
    """One-use InnerSpace records captured during startup probing."""

    project: InnerSpaceProject | None = None
    floor_plans: list[InnerSpaceFloorPlan] | None = None
    access_points: list[InnerSpaceAccessPoint] | None = None
    switches: list[InnerSpaceSwitch] | None = None
    inventory: list[InnerSpaceInventoryDevice] | None = None


@dataclass
class ProbeResult:
    """Result of probing one UniFi application."""

    status: ProbeStatus
    error: Exception | None = None
    sites: list[Any] = field(default_factory=list)
    org_id: str | None = None
    missing_scope: bool = False
    drive_system_info: DriveSystemInfo | None = None
    drive_storage: DriveStorageInfo | None = field(default=None, repr=False)
    protect_cameras: ProtectListResult[Camera] | None = field(default=None, repr=False)
    innerspace_payload: InnerSpaceProbePayload | None = field(default=None, repr=False)
    access_doors: list[AccessDoor] | None = field(default=None, repr=False)
    # Sanitised failure detail (see describe_error). Only the InnerSpace
    # probe sets these; they never hold messages, bodies, or URLs.
    endpoint: str | None = None
    http_status: int | None = None
    error_type: str | None = None
    error_category: str | None = None


@dataclass(frozen=True)
class ErrorDetail:
    """Sanitised description of a failed request, safe for logs and diagnostics."""

    http_status: int | None
    error_type: str
    error_category: str


# Library exception classes whose names may appear in diagnostics; any other
# exception is reported as "other".
_ERROR_TYPE_NAMES: Final = frozenset(
    {
        "UniFiAuthenticationError",
        "UniFiConnectionError",
        "UniFiNotFoundError",
        "UniFiRateLimitError",
        "UniFiResponseError",
        "UniFiTimeoutError",
    }
)


def _is_malformed_json_response(err: object) -> TypeGuard[UniFiResponseError]:
    """
    Return True for a 2xx response whose body is truncated or malformed JSON.

    Recognizes an attached JSON-looking body (starting with ``{`` or ``[``
    after optional UTF-8 BOM and whitespace) or a ``json.JSONDecodeError``
    cause on a non-HTML body (including clients like Access that strip the
    raw body from the exception while retaining ``__cause__.doc``).
    """
    if not isinstance(err, UniFiResponseError) or isinstance(
        err, (UniFiNotFoundError, UniFiAPIError)
    ):
        return False
    if not (HTTPStatus.OK <= err.status_code < HTTPStatus.MULTIPLE_CHOICES):
        return False
    body = err.response_body
    if body is not None:
        stripped = body.lstrip("\ufeff \t\r\n")
        if stripped.startswith(("{", "[")):
            return True
        return isinstance(
            err.__cause__, json.JSONDecodeError
        ) and not stripped.startswith("<")
    cause = err.__cause__
    if isinstance(cause, json.JSONDecodeError):
        return not cause.doc.lstrip("\ufeff \t\r\n").startswith("<")
    return False


def is_malformed_response(err: object) -> TypeGuard[UniFiResponseError]:
    """
    Return True for a 2xx response whose JSON payload failed to parse or validate.

    ``unifi-official-api`` raises ``UniFiResponseError`` with status 200 and
    no response body for a record that fails validation (it raised pydantic's
    ``ValidationError`` before 3.0.0); its message names the failing fields
    only. ``UniFiNotFoundError`` with status 200 - no record at all - is not
    malformed, and a 2xx HTML/web-UI page stays an unsupported answer.
    """
    if _is_malformed_json_response(err):
        return True
    return (
        isinstance(err, UniFiResponseError)
        and not isinstance(err, (UniFiNotFoundError, UniFiAPIError))
        and err.status_code == HTTPStatus.OK
        and err.response_body is None
    )


def classify_error(err: Exception) -> ProbeStatus:
    """Map an exception raised while probing an application to a status."""
    if isinstance(err, UniFiAuthenticationError):
        return ProbeStatus.AUTH_FAILED
    if isinstance(err, (UniFiConnectionError, UniFiTimeoutError, UniFiRateLimitError)):
        return ProbeStatus.UNREACHABLE
    if isinstance(err, UniFiResponseError):
        if (
            err.status_code >= HTTPStatus.INTERNAL_SERVER_ERROR
            or err.status_code == HTTPStatus.REQUEST_TIMEOUT
        ):
            return ProbeStatus.UNREACHABLE
        if _is_malformed_json_response(err):
            return ProbeStatus.ERROR
        return ProbeStatus.UNSUPPORTED
    return ProbeStatus.ERROR


def describe_error(err: BaseException) -> ErrorDetail:
    """
    Describe a request failure from its exception class and status code only.

    The message, ``str(err)``, ``repr(err)``, and the response body can carry
    hosts, identifiers, or console text, so none of them is read. For a 2xx
    ``UniFiResponseError`` only the presence of a body is checked, to tell a
    web page in place of JSON from a record that failed to parse.
    """
    status_code = getattr(err, "status_code", None)
    http_status = status_code if isinstance(status_code, int) else None
    name = type(err).__name__
    error_type = name if name in _ERROR_TYPE_NAMES else "other"
    category: str
    if isinstance(err, UniFiAuthenticationError):
        category = (
            "forbidden" if http_status == HTTPStatus.FORBIDDEN else "authentication"
        )
    elif isinstance(err, UniFiRateLimitError):
        category = "rate_limited"
    elif isinstance(err, UniFiTimeoutError):
        category = "timeout"
    elif isinstance(err, UniFiConnectionError):
        category = "connection"
    elif isinstance(err, UniFiNotFoundError):
        category = "not_found"
    elif isinstance(err, UniFiResponseError):
        if is_malformed_response(err):
            category = "malformed_response"
        elif http_status is not None and http_status < HTTPStatus.BAD_REQUEST:
            category = "non_json_response"
        else:
            category = "http_error"
    else:
        category = "unexpected"
    return ErrorDetail(http_status, error_type, category)


def _failed_probe(status: ProbeStatus, err: Exception, endpoint: str) -> ProbeResult:
    """Build a failed probe result carrying sanitised failure detail."""
    detail = describe_error(err)
    return ProbeResult(
        status,
        err,
        endpoint=endpoint,
        http_status=detail.http_status,
        error_type=detail.error_type,
        error_category=detail.error_category,
    )


def is_forbidden(result: ProbeResult) -> bool:
    """
    Return True when a probe proves the key was refused with HTTP 403.

    A 401 is not a permission restriction, and a 403 that the library did not
    raise as ``UniFiAuthenticationError`` is not counted either.
    """
    return (
        result.status is ProbeStatus.AUTH_FAILED
        and isinstance(result.error, UniFiAuthenticationError)
        and result.error.status_code == HTTPStatus.FORBIDDEN
    )


def is_transient_error(err: Exception) -> bool:
    """Return True for errors that should be retried rather than reported."""
    return classify_error(err) is ProbeStatus.UNREACHABLE


async def async_probe_network(client: UniFiNetworkClient) -> ProbeResult:
    """Probe the Network application by listing sites."""
    try:
        # A console without the Network application answers with its HTML
        # page; that is the UNSUPPORTED answer, not a fault worth a warning.
        sites = await client.sites.get_all(expected_unsupported=True)
    except Exception as err:
        status = classify_error(err)
        _LOGGER.debug("Network API probe: %s (%r)", status, err)
        return ProbeResult(status, err)
    if not sites:
        _LOGGER.debug("Network API probe: no sites")
        return ProbeResult(ProbeStatus.EMPTY)
    return ProbeResult(ProbeStatus.AVAILABLE, sites=list(sites))


async def async_probe_protect(client: UniFiProtectClient) -> ProbeResult:
    """
    Probe the Protect application.

    Cameras are listed first. An empty camera list is valid - an NVR with no
    cameras adopted yet - so the NVR endpoint decides: an NVR record means
    Protect is usable, a successful response without one means it is empty.
    """
    try:
        # Likewise for a console without the Protect application (#196).
        cameras_result = await client.cameras.get_all_result(expected_unsupported=True)
    except Exception as err:
        status = classify_error(err)
        _LOGGER.debug("Protect API probe (cameras): %s (%r)", status, err)
        return ProbeResult(status, err)
    if cameras_result.records:
        return ProbeResult(ProbeStatus.AVAILABLE, protect_cameras=cameras_result)

    try:
        nvr = await client.nvr.get()
    except Exception as err:
        # A successful answer without an NVR record means Protect is empty;
        # one whose NVR record fails to parse is an error, not "unsupported".
        if isinstance(err, UniFiNotFoundError) and err.status_code == HTTPStatus.OK:
            _LOGGER.debug("Protect API probe: no cameras and no NVR")
            return ProbeResult(ProbeStatus.EMPTY, err)
        status = (
            ProbeStatus.ERROR if is_malformed_response(err) else classify_error(err)
        )
        _LOGGER.debug("Protect API probe (nvr): %s (%r)", status, err)
        return ProbeResult(status, err)
    if not nvr:
        _LOGGER.debug("Protect API probe: no cameras and no NVR")
        return ProbeResult(ProbeStatus.EMPTY)
    _LOGGER.debug("Protect API probe: NVR found with no cameras")
    return ProbeResult(ProbeStatus.AVAILABLE, protect_cameras=cameras_result)


async def async_probe_innerspace(client: UniFiInnerSpaceClient) -> ProbeResult:
    """
    Probe the InnerSpace application.

    Returns ``ProbeStatus.AVAILABLE`` when the project endpoint returns a
    usable project or when any floor-plan, access-point, switch, or inventory
    endpoint returns records. Returns ``ProbeStatus.EMPTY`` when the
    endpoints succeed with no usable records.
    """
    try:
        project = await client.get_project(expected_unsupported=True)
    except Exception as err:
        # A project that fails to parse is an error, not "unsupported".
        status = (
            ProbeStatus.ERROR if is_malformed_response(err) else classify_error(err)
        )
        result = _failed_probe(status, err, "project")
        # Sanitised fields only: the library message is generic and misleading
        # for a 403 that another application accepted (#470).
        _LOGGER.debug(
            "InnerSpace API probe (project): %s (status=%s, type=%s, category=%s)",
            status,
            result.http_status,
            result.error_type,
            result.error_category,
        )
        return result

    if (
        (project.project is not None and bool(project.project.id))
        or bool(project.plans)
        or bool(project.products)
    ):
        return ProbeResult(
            ProbeStatus.AVAILABLE,
            innerspace_payload=InnerSpaceProbePayload(project=project),
        )

    fallback_tasks: list[asyncio.Task[Any]] = []
    try:
        fp_task = asyncio.create_task(client.list_floor_plans())
        fallback_tasks.append(fp_task)
        ap_task = asyncio.create_task(client.list_access_points())
        fallback_tasks.append(ap_task)
        sw_task = asyncio.create_task(client.list_switches())
        fallback_tasks.append(sw_task)
        inv_task = asyncio.create_task(client.list_inventory())
        fallback_tasks.append(inv_task)
        fp_res, ap_res, sw_res, inv_res = await asyncio.gather(
            fp_task,
            ap_task,
            sw_task,
            inv_task,
            return_exceptions=True,
        )
    except BaseException:
        for task in fallback_tasks:
            task.cancel()
        await asyncio.gather(*fallback_tasks, return_exceptions=True)
        raise

    settled: tuple[tuple[str, list[Any] | BaseException], ...] = (
        ("floor_plans", fp_res),
        ("access_points", ap_res),
        ("switches", sw_res),
        ("inventory", inv_res),
    )
    for _, outcome in settled:
        if isinstance(outcome, BaseException) and not isinstance(outcome, Exception):
            raise outcome

    for label, outcome in settled:
        if isinstance(outcome, Exception):
            status = classify_error(outcome)
            result = _failed_probe(status, outcome, label)
            _LOGGER.debug(
                "InnerSpace API probe (%s): %s (status=%s, type=%s, category=%s)",
                label,
                status,
                result.http_status,
                result.error_type,
                result.error_category,
            )
            return result
        if outcome:
            return ProbeResult(
                ProbeStatus.AVAILABLE,
                innerspace_payload=InnerSpaceProbePayload(
                    project=project,
                    floor_plans=(
                        None if isinstance(fp_res, BaseException) else list(fp_res)
                    ),
                    access_points=(
                        None if isinstance(ap_res, BaseException) else list(ap_res)
                    ),
                    switches=(
                        None if isinstance(sw_res, BaseException) else list(sw_res)
                    ),
                    inventory=(
                        None if isinstance(inv_res, BaseException) else list(inv_res)
                    ),
                ),
            )

    _LOGGER.debug("InnerSpace API probe: no project or device records")
    return ProbeResult(ProbeStatus.EMPTY)


async def async_probe_access(client: UniFiAccessClient) -> ProbeResult:
    """
    Probe the UniFi Access developer API by listing doors.

    Access is optional and never gates setup, so every failure is a status
    rather than an exception: a rejected token is AUTH_FAILED (401/403), a
    missing console API or web page is UNSUPPORTED, and a connection or server
    failure is UNREACHABLE. An empty door list is EMPTY, and any door means
    AVAILABLE.
    """
    try:
        doors = await client.doors.get_all()
    except Exception as err:
        status = classify_error(err)
        _LOGGER.debug("Access API probe: %s (%r)", status, err)
        return ProbeResult(status, err)
    if not doors:
        _LOGGER.debug("Access API probe: no doors")
        return ProbeResult(ProbeStatus.EMPTY, access_doors=[])
    return ProbeResult(ProbeStatus.AVAILABLE, access_doors=list(doors))


async def async_probe_with_client[ClientT](
    client_context: AbstractAsyncContextManager[ClientT],
    probe: Callable[[ClientT], Awaitable[ProbeResult]],
) -> ProbeResult:
    """
    Open a short-lived API client, probe with it, and close it.

    Errors raised while opening or closing the client are classified like
    errors from the probe itself.
    """
    try:
        async with client_context as client:
            return await probe(client)
    except Exception as err:
        status = classify_error(err)
        _LOGGER.debug("API probe client error: %s (%r)", status, err)
        return ProbeResult(status, err)


async def async_probe_carrier_fabric(
    client: UniFiCarrierFabricClient,
) -> ProbeResult:
    """
    Probe the Carrier Fabric application.

    Queries service plans and a single subscriber page (limit=1) to verify
    required API key scopes. Discovers and returns org_id if available.
    """
    try:
        plans = await client.service_plans.get_all()
    except Exception as err:
        status = classify_error(err)
        missing_scope = isinstance(err, UniFiAuthenticationError) and (
            err.status_code == HTTPStatus.FORBIDDEN
            or getattr(err, "api_error_code", None) == "insufficient_scope"
        )
        _LOGGER.debug("Carrier Fabric API probe (service plans): %s (%r)", status, err)
        return ProbeResult(status, err, missing_scope=missing_scope)

    org_id: str | None = None
    for plan in plans:
        if plan.org_id:
            org_id = plan.org_id
            break

    try:
        subscribers = await client.subscribers.get_all(limit=1)
    except Exception as err:
        status = classify_error(err)
        missing_scope = isinstance(err, UniFiAuthenticationError) and (
            err.status_code == HTTPStatus.FORBIDDEN
            or getattr(err, "api_error_code", None) == "insufficient_scope"
        )
        _LOGGER.debug("Carrier Fabric API probe (subscribers): %s (%r)", status, err)
        return ProbeResult(status, err, org_id=org_id, missing_scope=missing_scope)

    if org_id is None:
        for subscriber in subscribers:
            if subscriber.org_id:
                org_id = subscriber.org_id
                break

    if not plans and not subscribers:
        _LOGGER.debug("Carrier Fabric API probe: no plans and no subscribers")
        return ProbeResult(ProbeStatus.EMPTY, org_id=org_id)

    return ProbeResult(ProbeStatus.AVAILABLE, org_id=org_id)


async def async_probe_drive(client: UniFiDriveClient) -> ProbeResult:
    """
    Probe the UniFi Drive application via its storage proxy endpoint.

    ``/api/system`` exists on every UniFi OS console, so Drive availability is
    confirmed against ``GET /proxy/drive/api/v2/storage`` first. Once Drive is
    confirmed present, ``/api/system`` is fetched best-effort for 3rd-fallback
    console MAC identity.
    """
    try:
        storage = await client.get_storage()
    except Exception as err:
        status = (
            ProbeStatus.ERROR if is_malformed_response(err) else classify_error(err)
        )
        _LOGGER.debug("Drive API probe (storage): %s (%r)", status, err)
        return ProbeResult(status, err)

    system_info: DriveSystemInfo | None = None
    try:
        system_info = await client.get_system_info()
    except Exception as err:
        _LOGGER.debug("Drive API probe (system): %s (%r)", classify_error(err), err)

    return ProbeResult(
        ProbeStatus.AVAILABLE,
        drive_system_info=system_info,
        drive_storage=storage,
    )
