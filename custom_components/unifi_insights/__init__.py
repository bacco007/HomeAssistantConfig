# Copyright 2026 UniFi Insights contributors
"""The UniFi Insights integration."""

from __future__ import annotations

import asyncio
import copy
import logging
from dataclasses import dataclass, field
from datetime import timedelta
from functools import partial
from http import HTTPStatus
from types import MappingProxyType
from typing import TYPE_CHECKING, Any, Final, TypeAlias, TypeIs
from urllib.parse import unquote

import homeassistant.helpers.config_validation as cv
from homeassistant.config_entries import ConfigEntry, ConfigEntryState
from homeassistant.const import CONF_API_KEY, CONF_HOST, CONF_VERIFY_SSL, Platform
from homeassistant.core import CALLBACK_TYPE, callback
from homeassistant.exceptions import ConfigEntryAuthFailed, ConfigEntryNotReady
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.device_registry import CONNECTION_NETWORK_MAC
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.helpers.event import async_call_later
from homeassistant.util.hass_dict import HassKey
from unifi_official_api import (
    ApiKeyAuth,
    ConnectionType,
    LocalAuth,
    UniFiConnectionError,
    UniFiError,
    UniFiTimeoutError,
)
from unifi_official_api.access import UniFiAccessClient
from unifi_official_api.carrier_fabric.client import UniFiCarrierFabricClient
from unifi_official_api.drive import UniFiDriveClient
from unifi_official_api.innerspace import UniFiInnerSpaceClient
from unifi_official_api.network import UniFiNetworkClient
from unifi_official_api.protect import UniFiProtectClient

from .access_webhook import (
    async_remove_access_webhook,
    async_setup_access_webhook,
    async_unload_access_webhook,
)
from .availability_policy import optional_devices_from_options
from .console_identity import (
    async_rekey_drive_records,
    build_cloud_site_id,
    is_console_device,
    normalize_console_namespace,
    normalize_mac,
    resolve_console_identity,
    resolve_console_namespace,
    resolve_drive_console_identity,
)
from .const import (
    CARRIER_FABRIC_REQUEST_TIMEOUT,
    CLIENT_DEVICE_PREFIX,
    CONF_ACCESS_PORT,
    CONF_ACCESS_TOKEN,
    CONF_ACCESS_WEBHOOK,
    CONF_ACCESS_WEBHOOK_ENDPOINT_ID,
    CONF_ACCESS_WEBHOOK_ID,
    CONF_ACCESS_WEBHOOK_SECRET,
    CONF_CARRIER_ORG_ID,
    CONF_CLIENT_CONTROL,
    CONF_CONNECTION_TYPE,
    CONF_CONSOLE_ID,
    CONF_CONSOLE_NAME,
    CONF_GROUP_DEVICES_BY_UPLINK,
    CONF_OPTIONAL_DEVICES,
    CONF_SITE_IDS,
    CONF_TRACK_CLIENTS,
    CONF_TRACK_WIFI_CLIENTS,
    CONF_TRACK_WIRED_CLIENTS,
    CONF_TRACKED_CLIENTS,
    CONNECTION_TYPE_CARRIER_FABRIC,
    CONNECTION_TYPE_LOCAL,
    DEFAULT_ACCESS_PORT,
    DEFAULT_ACCESS_WEBHOOK,
    DEFAULT_API_HOST,
    DEFAULT_CLIENT_CONTROL,
    DEFAULT_GROUP_DEVICES_BY_UPLINK,
    DEFAULT_TRACK_CLIENTS,
    DOMAIN,
    DRIVE_DEVICE_PREFIX,
    INNERSPACE_DEVICE_PREFIX,
    INNERSPACE_FLOOR_PLAN_PREFIX,
    MOBILITY_DEVICE_PREFIX,
    MOBILITY_WORKSPACE_PREFIX,
    SITE_MANAGER_ISP_DEVICE_PREFIX,
)
from .const import (
    CONNECTION_TYPE_REMOTE as CONNECTION_TYPE_REMOTE,
)
from .coordinators import (
    UnifiInsightsCarrierFabricCoordinator,
    UnifiInsightsConfigCoordinator,
    UnifiInsightsDeviceCoordinator,
    UnifiInsightsDriveCoordinator,
    UnifiInsightsFacadeCoordinator,
    UnifiInsightsInnerSpaceCoordinator,
    UnifiInsightsMobilityCoordinator,
    UnifiInsightsProtectCoordinator,
    UnifiInsightsSiteManagerCoordinator,
)
from .coordinators.access import (
    UnifiInsightsAccessCoordinator,
    resolve_access_namespace,
)
from .coordinators.drive import drive_active_child_identifiers, drive_ready_signal
from .coordinators.innerspace import floor_plan_has_device
from .coordinators.mobility import (
    ACCESS_UNKNOWN,
    async_hand_over_mobility,
    async_setup_mobility,
)
from .coordinators.site_manager import (
    async_acquire_site_manager,
    async_release_site_manager,
)
from .coordinators.startup import (
    AccessStartup,
    async_close_access,
    async_refresh_initial_data,
)
from .data_transforms import nested_dict, tracked_client_macs
from .data_transforms import normalize_mac as canonical_mac
from .frontend import (
    async_reconcile_device_groups_panel,
    async_register_frontend,
    async_unregister_frontend,
)
from .probe import (
    ProbeResult,
    ProbeStatus,
    async_probe_access,
    async_probe_carrier_fabric,
    async_probe_drive,
    async_probe_innerspace,
    async_probe_network,
    async_probe_protect,
)
from .services import async_setup_services
from .topology import async_load_node_keys, async_remove_node_key
from .websocket_api import (
    async_end_device_group_streams,
    async_refresh_policy_streams,
    async_register_websocket_commands,
)

if TYPE_CHECKING:
    from collections.abc import Callable, Coroutine, Mapping
    from datetime import datetime

    from aiohttp import ClientSession
    from homeassistant.core import HomeAssistant
    from homeassistant.helpers.device_registry import DeviceEntry


@dataclass
class UnifiInsightsData:
    """Runtime data for UniFi Insights integration (Platinum multi-coordinator)."""

    config_coordinator: UnifiInsightsConfigCoordinator
    device_coordinator: UnifiInsightsDeviceCoordinator
    protect_coordinator: UnifiInsightsProtectCoordinator | None
    network_client: UniFiNetworkClient
    protect_client: UniFiProtectClient | None
    innerspace_coordinator: UnifiInsightsInnerSpaceCoordinator | None = None
    innerspace_client: UniFiInnerSpaceClient | None = None
    innerspace_probe: dict[str, str | int | bool | None] = field(default_factory=dict)
    site_manager_coordinator: UnifiInsightsSiteManagerCoordinator | None = None
    site_manager_fingerprint: str | None = None
    # Only the remote entry that owns its cloud key's Mobility data has one.
    mobility_coordinator: UnifiInsightsMobilityCoordinator | None = None
    access_client: UniFiAccessClient | None = None
    access_coordinator: UnifiInsightsAccessCoordinator | None = None
    drive_client: UniFiDriveClient | None = None
    drive_coordinator: UnifiInsightsDriveCoordinator | None = None
    # Facade coordinator for backward compatibility with entity classes
    _facade_coordinator: UnifiInsightsFacadeCoordinator | None = None
    # What the last successful setup applied (see _applied_options), so an
    # option change that only touches device grouping or the availability
    # policy is applied in place.
    applied_data: dict[str, Any] | None = None
    applied_options: dict[str, Any] | None = None
    group_devices_by_uplink: bool = False
    # Optional device ids by site (ADR-019). Replace it, never change it in
    # place: the card streams detect a new policy by object identity.
    optional_devices: Mapping[str, frozenset[str]] = field(
        default_factory=lambda: MappingProxyType({})
    )

    @property
    def coordinator(self) -> UnifiInsightsFacadeCoordinator:
        """
        Return facade coordinator for backward compatibility.

        This property provides a unified view combining data from all
        specialized coordinators, ensuring existing entity classes
        continue to work without modifications.
        """
        if self._facade_coordinator is None:
            msg = "Facade coordinator not initialized"
            raise RuntimeError(msg)
        return self._facade_coordinator


# Use TypeAlias for proper mypy validation (Python 3.10+ style)
UnifiInsightsConfigEntry: TypeAlias = ConfigEntry[UnifiInsightsData]  # noqa: UP040


@dataclass
class CarrierFabricData:
    """Runtime data for UniFi Carrier Fabric integration."""

    client: UniFiCarrierFabricClient
    coordinator: UnifiInsightsCarrierFabricCoordinator


CarrierFabricConfigEntry: TypeAlias = ConfigEntry[CarrierFabricData]  # noqa: UP040

CARRIER_FABRIC_PLATFORMS: list[Platform] = [Platform.SENSOR]

PLATFORMS: list[Platform] = [
    Platform.ALARM_CONTROL_PANEL,
    Platform.SENSOR,
    Platform.BINARY_SENSOR,
    Platform.BUTTON,
    Platform.CAMERA,
    Platform.COVER,
    Platform.DEVICE_TRACKER,
    Platform.EVENT,
    Platform.IMAGE,
    Platform.LIGHT,
    Platform.LOCK,
    Platform.SWITCH,
    Platform.SELECT,
    Platform.MEDIA_PLAYER,
    Platform.NUMBER,
    Platform.UPDATE,
    Platform.SIREN,
]

# Add CONFIG_SCHEMA definition
CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)

_LOGGER = logging.getLogger(__name__)


async def async_setup(hass: HomeAssistant, config: dict) -> bool:  # noqa: ARG001
    """Set up the UniFi Insights component."""
    # Register service actions at component setup so they are available (and
    # validatable) even when no config entry is loaded (Quality Scale:
    # action-setup).
    await async_setup_services(hass)
    # The topology WebSocket commands, like service actions, are registered
    # once per Home Assistant instance, not once per config entry. Their node
    # id keys are loaded first so the handlers can read them synchronously.
    await async_load_node_keys(hass)
    async_register_websocket_commands(hass)
    # The card bundle is served the same way: once per instance.
    await async_register_frontend(hass)
    return True


# Setup attempts to retry before falling back when the probes are not
# conclusive (see _raise_for_setup_probes). Home Assistant waits 5 s, 10 s,
# then 20 s between attempts (doubling, capped), so the budget lasts at least
# ~35 s from the first incomplete answer, longer if earlier retries while the
# console was unreachable have already raised the backoff.
SETUP_PROBE_RETRIES = 3
_SETUP_PROBE_ATTEMPTS: HassKey[dict[str, dict[str, int]]] = HassKey(
    f"{DOMAIN}_setup_probe_attempts"
)
# One application usable while the other is temporarily unreachable.
_PARTIAL = "partial"
# Nothing usable and nothing more specific than "absent" or "empty".
_INCONCLUSIVE = "inconclusive"


def _clear_setup_probe_attempts(hass: HomeAssistant, entry_id: str) -> None:
    """Forget an entry's setup retry budget."""
    hass.data.get(_SETUP_PROBE_ATTEMPTS, {}).pop(entry_id, None)


# Gaps between Drive re-checks after setup loaded without Drive, each counted
# from the previous one: checks at about 1, 5 and 20 minutes, which covers a
# console still starting Drive or finishing an update.
DRIVE_REDISCOVERY_DELAYS: Final = (
    timedelta(minutes=1),
    timedelta(minutes=4),
    timedelta(minutes=15),
)


@callback
def _async_schedule_drive_rediscovery(
    hass: HomeAssistant,
    entry: UnifiInsightsConfigEntry,
    client_factory: Callable[[], UniFiDriveClient],
) -> None:
    """
    Re-check Drive a few times after setup and add it in place once it answers.

    Setup loads without Drive when, with another application already working,
    the Drive proxy answers with the UniFi OS web page or stays unreachable
    after the setup retries. A console without Drive always answers that way,
    so setup does not wait on it; a console still starting Drive answers that
    way only for a while. These quiet re-checks tell the two apart.

    The first time Drive answers and its coordinator refreshes, the Drive
    coordinator and client join ``entry.runtime_data`` and the sensor
    platforms add the Drive entities from ``drive_ready_signal``. The entry
    is not reloaded, so the working applications are never interrupted.
    After the last re-check nothing more is scheduled. Unloading the entry
    stops the re-checks, including one already running.
    """
    cancel: CALLBACK_TYPE | None = None
    stopped = False
    attempt = 0

    async def async_try_add_drive() -> bool:
        """Probe Drive and attach it to the entry; return True when attached."""
        client = client_factory()
        coordinator: UnifiInsightsDriveCoordinator | None = None
        try:
            probe = await async_probe_drive(client)
            if probe.status is ProbeStatus.AVAILABLE and not stopped:
                coordinator = UnifiInsightsDriveCoordinator(
                    hass,
                    entry,
                    client=client,
                    initial_storage=probe.drive_storage,
                    initial_system_info=probe.drive_system_info,
                )
                await coordinator.async_refresh()
        finally:
            if stopped or coordinator is None or not coordinator.last_update_success:
                if coordinator is not None:
                    await coordinator.async_shutdown()
                await _async_close_drive(client)
                coordinator = None
        if coordinator is None:
            return False
        entry.runtime_data.drive_client = client
        entry.runtime_data.drive_coordinator = coordinator
        _LOGGER.info("UniFi Drive is now available on this console; adding it")
        async_dispatcher_send(hass, drive_ready_signal(entry.entry_id), coordinator)
        return True

    async def recheck(_now: datetime) -> None:
        nonlocal attempt, cancel
        cancel = None
        if await async_try_add_drive() or stopped:
            return
        attempt += 1
        if attempt < len(DRIVE_REDISCOVERY_DELAYS):
            _LOGGER.debug("UniFi Drive still not available")
            cancel = async_call_later(hass, DRIVE_REDISCOVERY_DELAYS[attempt], recheck)
            return
        _LOGGER.debug(
            "UniFi Drive not available after %d re-checks; reload the entry to "
            "check again",
            attempt,
        )

    @callback
    def stop() -> None:
        nonlocal stopped
        stopped = True
        if cancel is not None:
            cancel()

    cancel = async_call_later(hass, DRIVE_REDISCOVERY_DELAYS[0], recheck)
    entry.async_on_unload(stop)


def _innerspace_key_accepted_elsewhere(
    innerspace_probe: ProbeResult,
    network_probe: ProbeResult,
    protect_probe: ProbeResult,
) -> bool:
    """
    Return True when InnerSpace refused a key that Network or Protect accepts.

    The library raises the same error for every 403, so the only evidence that
    the key itself is valid is another application on the same entry (#470).
    """
    # Callers only reach this with Network or Protect usable today; the last
    # clause keeps the rule true on its own if that ever changes.
    return (
        innerspace_probe.status is ProbeStatus.AUTH_FAILED
        and innerspace_probe.http_status == HTTPStatus.FORBIDDEN
        and ProbeStatus.AVAILABLE in (network_probe.status, protect_probe.status)
    )


def _drive_html_on_active_console(
    drive_probe: ProbeResult | None,
    *,
    other_available: bool,
) -> bool:
    """
    Return True when Drive returned a UniFi OS HTML/redirect page on an active console.

    ``UniFiDriveClient`` classifies ``2xx`` HTML pages and ``3xx`` web-UI
    redirects as ``UniFiConnectionError``. On consoles without UniFi Drive
    installed (such as a UDM-Pro running Network/Protect), the proxy returns
    the UniFi OS web UI HTML page for ``/proxy/drive/api/v2/storage``; once
    another application on the same console already answered with JSON, treat
    that HTML/redirect response as unsupported rather than retrying setup.
    """
    if (
        not other_available
        or drive_probe is None
        or drive_probe.status is not ProbeStatus.UNREACHABLE
        or not isinstance(drive_probe.error, UniFiConnectionError)
    ):
        return False
    detail = str(drive_probe.error).lower()
    return "html response" in detail or "redirect" in detail


def _raise_for_setup_probes(
    hass: HomeAssistant,
    entry_id: str,
    network_probe: ProbeResult,
    protect_probe: ProbeResult,
    innerspace_probe: ProbeResult | None = None,
    *,
    drive_probe: ProbeResult | None = None,
) -> None:
    """
    Decide from Network, Protect, InnerSpace, and Drive probes whether setup continues.

    - No application usable and one temporarily unreachable (connection,
      timeout, 408, 429, 5xx): retry setup for as long as that lasts. These
      retries don't use up either budget below, so a console that was
      unreachable while rebooting still gets them once it answers.
    - At least one usable and another temporarily unreachable: retry up to
      SETUP_PROBE_RETRIES times, so a console still starting doesn't silently
      lose that application, then load without it rather than keeping the
      working one offline too.
    - None usable and a key rejected (401/403): reauth.
    - InnerSpace refused with 403 while Network or Protect is usable: the key
      is not rejected, so log one INFO line and load without InnerSpace
      (#470). An InnerSpace 401 or error keeps its WARNING.
    - None usable and nothing more specific (no sites, no NVR, no supported
      application, an unparseable response): retry up to SETUP_PROBE_RETRIES
      times - applications still starting answer this way - then reauth as
      before.
    Each budget is counted separately per entry and cleared when the entry
    loads, reauth starts, or the entry is unloaded or removed. Network-only
    consoles (Protect absent), Protect-only consoles (Network absent or
    rejecting the key), InnerSpace-only consoles, and camera-free NVRs load
    immediately.
    """
    budgets: dict[str, int] = hass.data.setdefault(
        _SETUP_PROBE_ATTEMPTS, {}
    ).setdefault(entry_id, {})
    probes: dict[str, ProbeResult] = {
        "Network": network_probe,
        "Protect": protect_probe,
    }
    if innerspace_probe is not None:
        probes["InnerSpace"] = innerspace_probe
    if drive_probe is not None:
        probes["Drive"] = drive_probe
    available = [
        name for name, probe in probes.items() if probe.status is ProbeStatus.AVAILABLE
    ]
    drive_html_absent = _drive_html_on_active_console(
        drive_probe,
        other_available=any(name != "Drive" for name in available),
    )
    unreachable = [
        (name, probe.error)
        for name, probe in probes.items()
        if probe.status is ProbeStatus.UNREACHABLE
        and not (name == "Drive" and drive_html_absent)
    ]

    def retry(msg: str, err: Exception | None, budget: str | None) -> None:
        if budget is not None:
            budgets[budget] = budgets.get(budget, 0) + 1
        _LOGGER.warning(msg)
        raise ConfigEntryNotReady(msg) from err

    def budget_left(budget: str) -> bool:
        return budgets.get(budget, 0) < SETUP_PROBE_RETRIES

    if unreachable and not available:
        name, err = unreachable[0]
        retry(f"Error communicating with UniFi {name} API: {err}", err, None)

    if unreachable and budget_left(_PARTIAL):
        name, err = unreachable[0]
        retry(f"UniFi {name} API is temporarily unavailable: {err}", err, _PARTIAL)

    if available:
        _clear_setup_probe_attempts(hass, entry_id)
        for name, probe in probes.items():
            if name == "Drive" and drive_html_absent:
                _LOGGER.debug(
                    "UniFi Drive proxy returned an HTML/redirect page while another "
                    "application is active; treating Drive as not installed on this "
                    "console"
                )
                continue
            if name == "InnerSpace" and _innerspace_key_accepted_elsewhere(
                probe, network_probe, protect_probe
            ):
                _LOGGER.info(
                    "InnerSpace refused the request with HTTP 403; the same API key "
                    "works for Network or Protect so the key is not rejected; "
                    "Floorplan is unavailable on this entry; diagnostics contain "
                    "the details"
                )
                continue
            if probe.status in (
                ProbeStatus.UNREACHABLE,
                ProbeStatus.AUTH_FAILED,
                ProbeStatus.ERROR,
            ):
                _LOGGER.warning(
                    "UniFi %s API could not be validated (%s), continuing "
                    "without %s support: %s",
                    name,
                    probe.status,
                    name,
                    probe.error,
                )
        return

    if any(probe.status is ProbeStatus.AUTH_FAILED for probe in probes.values()):
        _clear_setup_probe_attempts(hass, entry_id)
        msg = "Invalid API key or unable to connect to UniFi API"
        _LOGGER.warning(msg)
        raise ConfigEntryAuthFailed(msg)

    if budget_left(_INCONCLUSIVE):
        first_err = (
            network_probe.error
            or protect_probe.error
            or (innerspace_probe.error if innerspace_probe is not None else None)
            or (drive_probe.error if drive_probe is not None else None)
        )
        retry(
            "No Network sites, Protect NVR, InnerSpace project, or UniFi Drive "
            "found on console yet, retrying in case it is still starting",
            first_err,
            _INCONCLUSIVE,
        )

    _clear_setup_probe_attempts(hass, entry_id)
    msg = (
        "No Network sites, Protect NVR, InnerSpace project, or UniFi Drive "
        "found on console"
    )
    _LOGGER.error(msg)
    raise ConfigEntryAuthFailed(msg)


# Re-exported under its original private name: the config flow and this module
# must agree on what a console is, so the definition lives in one place now.
_is_console_device = is_console_device


async def _async_setup_carrier_fabric_entry(
    hass: HomeAssistant, entry: CarrierFabricConfigEntry
) -> bool:
    """Set up UniFi Carrier Fabric integration from a config entry."""
    _LOGGER.info("Setting up UniFi Carrier Fabric integration")
    api_key = entry.data[CONF_API_KEY]
    session = async_get_clientsession(hass)
    auth = ApiKeyAuth(api_key=api_key)
    client = UniFiCarrierFabricClient(
        auth=auth, session=session, timeout=CARRIER_FABRIC_REQUEST_TIMEOUT
    )

    # Register client cleanup via entry.async_on_unload BEFORE anything can fail
    entry.async_on_unload(client.close)

    # Probe
    probe_res = await async_probe_carrier_fabric(client)
    if probe_res.status is ProbeStatus.AUTH_FAILED:
        msg = f"Carrier Fabric authentication failed: {probe_res.error}"
        raise ConfigEntryAuthFailed(msg) from probe_res.error
    if probe_res.status is ProbeStatus.UNREACHABLE:
        msg = f"Carrier Fabric API unreachable: {probe_res.error}"
        raise ConfigEntryNotReady(msg) from probe_res.error
    if probe_res.status in (ProbeStatus.ERROR, ProbeStatus.UNSUPPORTED):
        msg = f"Carrier Fabric API probe failed ({probe_res.status}): {probe_res.error}"
        raise ConfigEntryNotReady(msg) from probe_res.error

    if probe_res.org_id and not entry.data.get(CONF_CARRIER_ORG_ID):
        hass.config_entries.async_update_entry(
            entry,
            data={**entry.data, CONF_CARRIER_ORG_ID: probe_res.org_id},
        )

    # Coordinator
    coordinator = UnifiInsightsCarrierFabricCoordinator(hass, client, entry)
    await coordinator.async_config_entry_first_refresh()

    entry.runtime_data = CarrierFabricData(client=client, coordinator=coordinator)

    # Forward ONLY sensor platform
    await hass.config_entries.async_forward_entry_setups(
        entry, CARRIER_FABRIC_PLATFORMS
    )

    # Register options reload listener (deviation 8)
    entry.async_on_unload(entry.add_update_listener(async_reload_entry))
    _LOGGER.info("UniFi Carrier Fabric integration setup completed successfully")
    return True


def _is_carrier_fabric_entry(
    entry: UnifiInsightsConfigEntry | CarrierFabricConfigEntry,
) -> TypeIs[CarrierFabricConfigEntry]:
    """Narrow the entry using the same connection discriminator as setup."""
    return bool(
        entry.data.get(CONF_CONNECTION_TYPE, CONNECTION_TYPE_LOCAL)
        == CONNECTION_TYPE_CARRIER_FABRIC
    )


async def async_setup_entry(
    hass: HomeAssistant, entry: UnifiInsightsConfigEntry | CarrierFabricConfigEntry
) -> bool:
    """Set up UniFi Insights from a config entry."""
    _LOGGER.info("Setting up UniFi Insights integration")
    await async_register_frontend(hass)

    # Determine connection type (default to local for backward compatibility)
    connection_type = entry.data.get(CONF_CONNECTION_TYPE, CONNECTION_TYPE_LOCAL)
    if _is_carrier_fabric_entry(entry):
        return await _async_setup_carrier_fabric_entry(hass, entry)

    applied_data = copy.deepcopy(dict(entry.data))
    applied_options = copy.deepcopy(_applied_options(entry.options))
    # Platforms read the options while they set up, so a change that is not
    # applied in place needs a reload when it is seen during setup, even if it
    # is reverted before the end.
    options_watch = _SetupOptionsWatch(applied_options)
    entry.async_on_unload(entry.add_update_listener(options_watch))
    is_local = connection_type == CONNECTION_TYPE_LOCAL

    # Get Home Assistant's aiohttp session for efficient connection pooling
    # (Platinum requirement)
    verify_ssl = entry.data.get(CONF_VERIFY_SSL, False) if is_local else True
    websession = async_get_clientsession(hass, verify_ssl=verify_ssl)

    try:
        if is_local:
            _LOGGER.debug(
                "Initializing UniFi API clients (LOCAL) with host: %s",
                entry.data.get(CONF_HOST, DEFAULT_API_HOST),
            )

            # Create authentication object for local connection
            auth: LocalAuth | ApiKeyAuth = LocalAuth(
                api_key=entry.data[CONF_API_KEY],
                verify_ssl=verify_ssl,
            )

            # Initialize UniFi Network API client with injected websession
            network_client = UniFiNetworkClient(
                auth=auth,
                base_url=entry.data.get(CONF_HOST, DEFAULT_API_HOST),
                connection_type=ConnectionType.LOCAL,
                timeout=30,
                session=websession,
            )
        else:
            _LOGGER.debug(
                "Initializing UniFi API clients (REMOTE) with console_id: %s",
                entry.data.get(CONF_CONSOLE_ID),
            )

            # Create authentication object for remote connection
            auth = ApiKeyAuth(api_key=entry.data[CONF_API_KEY])

            # Initialize UniFi Network API client for remote connection
            network_client = UniFiNetworkClient(
                auth=auth,
                connection_type=ConnectionType.REMOTE,
                console_id=entry.data.get(CONF_CONSOLE_ID),
                timeout=30,
                session=websession,
            )

        # Initialize UniFi Protect API client
        if is_local:
            _LOGGER.debug("Initializing UniFi Protect API client (LOCAL)")
            protect_api = UniFiProtectClient(
                auth=auth,
                base_url=entry.data.get(CONF_HOST, DEFAULT_API_HOST),
                connection_type=ConnectionType.LOCAL,
                timeout=30,
                session=websession,
            )
            _LOGGER.debug("Initializing UniFi InnerSpace API client (LOCAL)")
            innerspace_api = UniFiInnerSpaceClient(
                auth=auth,
                base_url=entry.data.get(CONF_HOST, DEFAULT_API_HOST),
                connection_type=ConnectionType.LOCAL,
                timeout=30,
                session=websession,
            )
            _LOGGER.debug("Initializing UniFi Drive API client (LOCAL)")
            local_drive_factory = partial(
                UniFiDriveClient,
                auth=auth,
                base_url=entry.data.get(CONF_HOST, DEFAULT_API_HOST),
                timeout=30,
                session=websession,
            )
            drive_client_factory: Callable[[], UniFiDriveClient] | None = (
                local_drive_factory
            )
            drive_api: UniFiDriveClient | None = local_drive_factory()
        else:
            _LOGGER.debug("Initializing UniFi Protect API client (REMOTE)")
            protect_api = UniFiProtectClient(
                auth=auth,
                connection_type=ConnectionType.REMOTE,
                console_id=entry.data.get(CONF_CONSOLE_ID),
                timeout=30,
                session=websession,
            )
            _LOGGER.debug("Initializing UniFi InnerSpace API client (REMOTE)")
            innerspace_api = UniFiInnerSpaceClient(
                auth=auth,
                connection_type=ConnectionType.REMOTE,
                console_id=entry.data.get(CONF_CONSOLE_ID),
                timeout=30,
                session=websession,
            )
            drive_client_factory = None
            drive_api = None

        # Probe Network, Protect, InnerSpace, and (local) Drive applications.
        # Each result says whether the application is usable, absent, rejecting
        # the key, or temporarily unreachable.
        _LOGGER.debug(
            "Validating Network, Protect, InnerSpace, and Drive API connections"
        )
        (
            network_probe,
            protect_probe,
            innerspace_probe,
            drive_probe,
        ) = await _async_probe_startup_applications(
            network_client,
            protect_api,
            innerspace_api,
            drive_api,
        )
        network_available = network_probe.status is ProbeStatus.AVAILABLE
        protect_available = protect_probe.status is ProbeStatus.AVAILABLE
        innerspace_available = innerspace_probe.status is ProbeStatus.AVAILABLE
        drive_available = (
            drive_probe is not None and drive_probe.status is ProbeStatus.AVAILABLE
        )
        # Capture bounded evidence before closing an unused client.
        innerspace_probe_record: dict[str, str | int | bool | None] = {
            "status": innerspace_probe.status.value,
            "endpoint": innerspace_probe.endpoint,
            "http_status": innerspace_probe.http_status,
            "error_type": innerspace_probe.error_type,
            "error_category": innerspace_probe.error_category,
            "key_accepted_elsewhere": _innerspace_key_accepted_elsewhere(
                innerspace_probe, network_probe, protect_probe
            ),
        }
        sites = network_probe.sites
        if network_available:
            _LOGGER.info(
                "Network API validated successfully, found %d sites", len(sites)
            )
        protect_client: UniFiProtectClient | None = None
        if protect_available:
            _LOGGER.info("UniFi Protect API validated successfully")
            protect_client = protect_api
        innerspace_client: UniFiInnerSpaceClient | None = None
        if innerspace_available:
            _LOGGER.info("UniFi InnerSpace API validated successfully")
            innerspace_client = innerspace_api
        else:
            await _async_close_innerspace(innerspace_api)
        drive_client: UniFiDriveClient | None = None
        if drive_available and drive_api is not None:
            _LOGGER.info("UniFi Drive API validated successfully")
            drive_client = drive_api
        elif drive_api is not None:
            await _async_close_drive(drive_api)

        try:
            _raise_for_setup_probes(
                hass,
                entry.entry_id,
                network_probe,
                protect_probe,
                innerspace_probe=innerspace_probe,
                drive_probe=drive_probe,
            )
        except BaseException:
            if drive_client is not None:
                await _async_close_drive(drive_client)
            raise

    # Probe failures are classified in _raise_for_setup_probes; these catch
    # anything raised while building the clients.
    except UniFiConnectionError as err:
        _LOGGER.warning("Connection error: %s", err)
        msg = f"Error communicating with UniFi API: {err}"
        raise ConfigEntryNotReady(msg) from err
    except UniFiTimeoutError as err:
        _LOGGER.warning("Timeout error: %s", err)
        msg = f"Timeout connecting to UniFi API: {err}"
        raise ConfigEntryNotReady(msg) from err

    # Create multi-coordinator architecture (Platinum compliance)
    _LOGGER.debug("Creating multi-coordinator architecture")

    # 1. Config coordinator - slow updates (5 minutes) for sites, WiFi
    config_coordinator = UnifiInsightsConfigCoordinator(
        hass=hass,
        network_client=network_client,
        protect_client=protect_client,
        entry=entry,
        network_available=network_available,
        innerspace_available=innerspace_available,
        initial_sites=sites if network_available else None,
    )

    # 2. Device coordinator - fast updates (30 seconds) for devices, stats
    device_coordinator = UnifiInsightsDeviceCoordinator(
        hass=hass,
        network_client=network_client,
        protect_client=protect_client,
        entry=entry,
        config_coordinator=config_coordinator,
    )

    # 3. Protect coordinator - fast updates (30 seconds) + WebSocket for events
    # WebSocket site_id: LOCAL consoles ignore site_id for the Protect REST/WS
    # paths, so "default" is fine. REMOTE (cloud connector) routing uses the
    # console_id embedded in the path, but if the Network API returned sites
    # for this console, prefer the first real site id over the placeholder.
    protect_site_id = "default"
    if not is_local and network_available and sites and sites[0].id:
        protect_site_id = sites[0].id

    protect_coordinator: UnifiInsightsProtectCoordinator | None = None
    if protect_client:
        protect_coordinator = UnifiInsightsProtectCoordinator(
            hass=hass,
            network_client=network_client,
            protect_client=protect_client,
            entry=entry,
            site_id=protect_site_id,
            initial_cameras=protect_probe.protect_cameras,
        )

    # 4. InnerSpace coordinator - slow updates (5 minutes) for floor plans & inventory
    innerspace_coordinator: UnifiInsightsInnerSpaceCoordinator | None = None
    if innerspace_client:
        innerspace_coordinator = UnifiInsightsInnerSpaceCoordinator(
            hass=hass,
            network_client=network_client,
            protect_client=protect_client,
            innerspace_client=innerspace_client,
            entry=entry,
            device_coordinator=device_coordinator,
            protect_coordinator=protect_coordinator,
            initial_payload=innerspace_probe.innerspace_payload,
        )

    # 5. Drive coordinator - fast updates (30 seconds) for local UNAS/Drive
    drive_coordinator: UnifiInsightsDriveCoordinator | None = None
    if drive_client:
        drive_coordinator = UnifiInsightsDriveCoordinator(
            hass=hass,
            entry=entry,
            client=drive_client,
            initial_storage=(
                drive_probe.drive_storage if drive_probe is not None else None
            ),
            initial_system_info=(
                drive_probe.drive_system_info if drive_probe is not None else None
            ),
        )
        entry.async_on_unload(drive_coordinator.async_shutdown)

    # Access identities need the console namespace. An entry that has one sets
    # Access up fully during the refreshes below; otherwise only the probe runs
    # there, and the coordinator waits for the console identity.
    access = AccessStartup()
    prepare_access: Callable[[], Coroutine[Any, Any, object]] | None = None
    if is_local and entry.data.get(CONF_ACCESS_TOKEN):
        prepare_access = partial(
            _async_connect_access
            if resolve_access_namespace(entry) is None
            else _async_setup_access,
            hass,
            entry,
            websession,
            verify_ssl=verify_ssl,
            access=access,
        )

    # Fetch initial data together; config stays the mandatory gate.
    _LOGGER.debug("Fetching initial data from coordinators")
    try:
        await async_refresh_initial_data(
            config_coordinator,
            device_coordinator,
            [
                coordinator
                for coordinator in (
                    protect_coordinator,
                    innerspace_coordinator,
                    drive_coordinator,
                )
                if coordinator is not None
            ],
            access=access,
            prepare_access=prepare_access,
        )
    except BaseException:
        if drive_client is not None:
            await _async_close_drive(drive_client)
        raise

    # Discover and update console identity if needed (backward compatibility)
    console_id = entry.data.get(CONF_CONSOLE_ID)
    console_name = entry.data.get(CONF_CONSOLE_NAME)
    console_mac: str | None = None

    if protect_coordinator and protect_coordinator.data:
        nvrs = protect_coordinator.data.get("nvrs", {})
        if isinstance(nvrs, dict) and nvrs:
            first_nvr = next(iter(nvrs.values()), None)
            if isinstance(first_nvr, dict):
                console_mac = normalize_mac(first_nvr.get("mac"))
                if not console_name:
                    console_name = first_nvr.get("name")

    if not console_mac and device_coordinator and device_coordinator.data:
        devices_by_site = device_coordinator.data.get("devices", {})
        if isinstance(devices_by_site, dict):
            console_mac, found_name = resolve_console_identity(
                dev_data
                for site_devices in devices_by_site.values()
                if isinstance(site_devices, dict)
                for dev_data in site_devices.values()
            )
            if not console_name:
                console_name = found_name

    # 3rd fallback: Drive /api/system MAC only when neither Network nor Protect
    # yielded one, preserving every existing console's unique_id.
    if not console_mac and drive_coordinator and drive_coordinator.data:
        drive_mac, drive_name = resolve_drive_console_identity(
            drive_coordinator.data.get("system_info")
        )
        console_mac = drive_mac
        if not console_name:
            console_name = drive_name

    if (
        is_local
        and normalize_console_namespace(
            console_id, credentials=(entry.data.get(CONF_API_KEY),)
        )
        is None
    ):
        console_mac = normalize_console_namespace(
            console_mac, credentials=(entry.data.get(CONF_API_KEY),)
        )
        if console_mac:
            console_id = console_mac
        else:
            # A site ID may be shared across consoles. Use the actual local
            # endpoint until hardware identity is available; without a safe
            # endpoint, retain legacy rows and defer namespaced discovery.
            console_id = normalize_console_namespace(
                entry.data.get(CONF_HOST),
                credentials=(entry.data.get(CONF_API_KEY),),
            )

    updates: dict[str, Any] = {}
    new_data = dict(entry.data)
    if console_id and new_data.get(CONF_CONSOLE_ID) != console_id:
        new_data[CONF_CONSOLE_ID] = applied_data[CONF_CONSOLE_ID] = console_id
        updates["data"] = new_data
    if console_name and new_data.get(CONF_CONSOLE_NAME) != console_name:
        new_data[CONF_CONSOLE_NAME] = applied_data[CONF_CONSOLE_NAME] = console_name
        updates["data"] = new_data

    target_unique_id = console_id or entry.unique_id
    if target_unique_id and target_unique_id != entry.unique_id:
        existing_entry = hass.config_entries.async_entry_for_domain_unique_id(
            DOMAIN, target_unique_id
        )
        if not existing_entry or existing_entry.entry_id == entry.entry_id:
            updates["unique_id"] = target_unique_id

    if console_name and entry.title in (
        "UniFi Insights (Local)",
        "UniFi Insights (Cloud)",
    ):
        updates["title"] = f"UniFi - {console_name}"

    if updates:
        if (
            "data" in updates
            and console_id
            and resolve_console_namespace(entry) is not None
        ):
            async_rekey_drive_records(hass, entry, console_id)
        hass.config_entries.async_update_entry(entry, **updates)

    # Start the real-time Protect WebSocket subscription (additive to the
    # 30s poll above, which stays as the fallback - see
    # UnifiInsightsProtectCoordinator.async_start_websocket). Registered for
    # on-unload cleanup immediately so a setup failure later in this
    # function (e.g. platform forwarding below) can't leak the background
    # task - HA still runs async_on_unload callbacks when setup fails.
    if protect_coordinator:
        await protect_coordinator.async_start_websocket()
        entry.async_on_unload(protect_coordinator.async_stop_websocket)

    if access.client is not None and access.coordinator is None:
        await _async_start_access(hass, entry, access, access.client)
    access_coordinator = access.coordinator

    site_manager_fingerprint: str | None = None
    site_manager_coordinator: UnifiInsightsSiteManagerCoordinator | None = None
    mobility_coordinator: UnifiInsightsMobilityCoordinator | None = None
    if not is_local:
        site_manager_fingerprint, account = await async_acquire_site_manager(
            hass, entry.data[CONF_API_KEY], entry.entry_id, websession
        )
        site_manager_coordinator = account.coordinator
        # Mobility is not part of the facade: its polls do not update
        # console entities, and its outages do not affect their availability.
        mobility_coordinator = async_setup_mobility(hass, entry, websession)

    try:
        # The facade aggregates the optional account snapshot separately.
        facade_coordinator = UnifiInsightsFacadeCoordinator(
            hass=hass,
            network_client=network_client,
            protect_client=protect_client,
            entry=entry,
            config_coordinator=config_coordinator,
            device_coordinator=device_coordinator,
            protect_coordinator=protect_coordinator,
            innerspace_client=innerspace_client,
            innerspace_coordinator=innerspace_coordinator,
            site_manager_coordinator=site_manager_coordinator,
        )

        entry.runtime_data = UnifiInsightsData(
            config_coordinator=config_coordinator,
            device_coordinator=device_coordinator,
            protect_coordinator=protect_coordinator,
            network_client=network_client,
            protect_client=protect_client,
            innerspace_coordinator=innerspace_coordinator,
            innerspace_client=innerspace_client,
            site_manager_coordinator=site_manager_coordinator,
            innerspace_probe=innerspace_probe_record,
            site_manager_fingerprint=site_manager_fingerprint,
            mobility_coordinator=mobility_coordinator,
            access_client=access.client,
            access_coordinator=access_coordinator,
            drive_client=drive_client,
            drive_coordinator=drive_coordinator,
            _facade_coordinator=facade_coordinator,
        )

        if access_coordinator:
            entry.async_on_unload(lambda: async_unload_access_webhook(hass, entry))
            await async_setup_access_webhook(hass, entry, access_coordinator)
            # The webhook can persist receiver state during setup.
            for key in (
                CONF_ACCESS_WEBHOOK_ENDPOINT_ID,
                CONF_ACCESS_WEBHOOK_ID,
                CONF_ACCESS_WEBHOOK_SECRET,
            ):
                if key in entry.data:
                    applied_data[key] = entry.data[key]
                else:
                    applied_data.pop(key, None)

        _LOGGER.debug("Setting up platforms: %s", PLATFORMS)
        await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
        if access_coordinator:
            await access_coordinator.async_start_websocket()
        entry.runtime_data.applied_data = applied_data
        entry.runtime_data.applied_options = applied_options
        entry.runtime_data.group_devices_by_uplink = _grouping_option(entry.options)
    except BaseException:
        if drive_client is not None:
            await _async_close_drive(drive_client)
        if site_manager_fingerprint:
            await async_release_site_manager(
                hass, site_manager_fingerprint, entry.entry_id
            )
        raise

    # No update listener runs before this point, so a grouping toggle saved
    # while the panel is reconciled is applied here, in place, until the
    # option stops changing. The listener is added with no await after it.
    enabled = entry.runtime_data.group_devices_by_uplink
    while True:
        await async_reconcile_device_groups_panel(hass, entry.entry_id, enabled=enabled)
        if (latest := _grouping_option(entry.options)) == enabled:
            break
        entry.runtime_data.group_devices_by_uplink = enabled = latest
        if not enabled:
            async_end_device_group_streams(hass, entry.entry_id)
    # Read after the last await, so a policy saved at any time during setup is
    # in effect. No card stream exists before the entry is loaded.
    entry.runtime_data.optional_devices = optional_devices_from_options(entry.options)
    entry.async_on_unload(entry.add_update_listener(async_reload_entry))
    # Update listeners could not apply changes while platforms were being set up.
    # Home Assistant queues the reload behind the current setup lock. Grouping
    # and the availability policy were read after the platforms were set up, so
    # a change to only those needs no reload: a reload would reconcile rows
    # they must leave alone.
    if entry.data != applied_data or options_watch.changed:
        hass.config_entries.async_schedule_reload(entry.entry_id)
    # Drive answered with the web page or stayed unreachable while another
    # application loaded: it may still be starting, so check again later.
    if (
        drive_client is None
        and drive_client_factory is not None
        and drive_probe is not None
        and drive_probe.status is ProbeStatus.UNREACHABLE
    ):
        _async_schedule_drive_rediscovery(hass, entry, drive_client_factory)
    _LOGGER.info("UniFi Insights integration setup completed successfully")
    return True


async def _async_setup_access(
    hass: HomeAssistant,
    entry: UnifiInsightsConfigEntry,
    session: ClientSession,
    *,
    verify_ssl: bool,
    access: AccessStartup,
) -> None:
    """
    Set up optional Access without changing the existing application gate.

    A transient outage keeps the coordinator. Its poll listeners discover door
    entities on a later good poll, so no reload is needed. Rejected credentials
    and unsupported or unexpected probe answers close the client. A 401 during
    the first refresh also closes it.
    """
    await _async_connect_access(
        hass, entry, session, verify_ssl=verify_ssl, access=access
    )
    if access.client is not None:
        await _async_start_access(hass, entry, access, access.client)


async def _async_connect_access(
    _hass: HomeAssistant,
    entry: UnifiInsightsConfigEntry,
    session: ClientSession,
    *,
    verify_ssl: bool,
    access: AccessStartup,
) -> None:
    """Create and probe the Access client; keep it only if Access may be used."""
    # Cleanup also runs if a later setup step fails. HA runs on_unload callbacks
    # as concurrent tasks, so the close must follow the coordinator shutdown
    # inside one coroutine rather than as a separate callback.
    entry.async_on_unload(access.async_close)
    try:
        access.client = UniFiAccessClient(
            token=entry.data[CONF_ACCESS_TOKEN],
            host=entry.data.get(CONF_HOST, DEFAULT_API_HOST),
            port=entry.data.get(CONF_ACCESS_PORT, DEFAULT_ACCESS_PORT),
            verify_ssl=verify_ssl,
            session=session,
        )
        result = await async_probe_access(access.client)
    except UniFiError as err:
        await _async_abandon_access(access, err)
        return
    if result.status not in (
        ProbeStatus.AVAILABLE,
        ProbeStatus.EMPTY,
        ProbeStatus.UNREACHABLE,
    ):
        _LOGGER.warning(
            "UniFi Access is unavailable (%s); other applications remain active",
            result.status,
        )
        await access.async_close()
        return
    access.initial_doors = result.access_doors


async def _async_start_access(
    hass: HomeAssistant,
    entry: UnifiInsightsConfigEntry,
    access: AccessStartup,
    client: UniFiAccessClient,
) -> None:
    """Create the Access coordinator, once the console namespace is settled."""
    initial_doors, access.initial_doors = access.initial_doors, None
    try:
        coordinator = UnifiInsightsAccessCoordinator(
            hass,
            entry,
            client,
            initial_doors=initial_doors,
        )
        access.coordinator = coordinator
        # Not async_config_entry_first_refresh: that raises on failure and would
        # discard the coordinator. The failed snapshot stays empty and unavailable.
        await coordinator.async_refresh()
    except UniFiError as err:
        await _async_abandon_access(access, err)
        return
    if coordinator.auth_failed:
        await access.async_close()
    elif not coordinator.last_update_success and coordinator.namespace is None:
        # Entities need a namespace-backed listener to poll and recover.
        _LOGGER.warning(
            "UniFi Access is unavailable and has no console identity; "
            "other applications remain active"
        )
        await access.async_close()
    elif not coordinator.last_update_success:
        _LOGGER.warning(
            "UniFi Access is unreachable at startup; its door entities appear "
            "when the console responds"
        )


async def _async_abandon_access(access: AccessStartup, err: UniFiError) -> None:
    """Give up on optional Access after an unexpected client error."""
    _LOGGER.warning(
        "UniFi Access setup failed (%s); other applications remain active",
        type(err).__name__,
    )
    await access.async_close()


async def _async_close_innerspace(client: UniFiInnerSpaceClient) -> None:
    """Close an unused InnerSpace client without blocking setup or teardown."""
    try:
        await client.close()
    except Exception as err:
        _LOGGER.debug("Error closing unused InnerSpace client: %s", err)


async def _async_probe_startup_applications(
    network_client: UniFiNetworkClient,
    protect_api: UniFiProtectClient,
    innerspace_api: UniFiInnerSpaceClient,
    drive_api: UniFiDriveClient | None,
) -> tuple[ProbeResult, ProbeResult, ProbeResult, ProbeResult | None]:
    """Probe startup applications concurrently, draining tasks on error."""
    tasks: list[asyncio.Task[ProbeResult]] = []
    try:
        tasks.append(asyncio.create_task(async_probe_network(network_client)))
        tasks.append(asyncio.create_task(async_probe_protect(protect_api)))
        tasks.append(asyncio.create_task(async_probe_innerspace(innerspace_api)))
        if drive_api is not None:
            tasks.append(asyncio.create_task(async_probe_drive(drive_api)))
        results = await asyncio.gather(*tasks)
    except BaseException:
        for task in tasks:
            task.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)
        await _async_close_innerspace(innerspace_api)
        if drive_api is not None:
            await _async_close_drive(drive_api)
        raise

    return (
        results[0],
        results[1],
        results[2],
        results[3] if drive_api is not None else None,
    )


async def _async_close_drive(client: UniFiDriveClient) -> None:
    """Close the Drive client without blocking setup failure or teardown."""
    try:
        await client.close()
    except Exception as err:
        _LOGGER.debug("Error closing Drive client (%s)", type(err).__name__)


def _async_unregister_frontend_if_last(
    hass: HomeAssistant,
    entry: UnifiInsightsConfigEntry | CarrierFabricConfigEntry,
) -> None:
    """Remove YAML-mode extra JS URLs when no other entry remains active."""
    if not any(
        other.entry_id != entry.entry_id
        and other.state in {ConfigEntryState.LOADED, ConfigEntryState.SETUP_IN_PROGRESS}
        for other in hass.config_entries.async_entries(DOMAIN)
    ):
        async_unregister_frontend(hass)


async def async_unload_entry(
    hass: HomeAssistant, entry: UnifiInsightsConfigEntry | CarrierFabricConfigEntry
) -> bool:
    """Unload a config entry."""
    _LOGGER.debug("Unloading UniFi Insights config entry")
    _clear_setup_probe_attempts(hass, entry.entry_id)

    is_carrier_fabric = (
        entry.data.get(CONF_CONNECTION_TYPE) == CONNECTION_TYPE_CARRIER_FABRIC
    )
    if is_carrier_fabric or isinstance(entry.runtime_data, CarrierFabricData):
        unload_ok = await hass.config_entries.async_unload_platforms(
            entry, CARRIER_FABRIC_PLATFORMS
        )
        if unload_ok:
            _async_unregister_frontend_if_last(hass, entry)
        return unload_ok

    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)

    # Only tear down the API clients once the platforms are gone; closing them
    # first would leave loaded entities behind with dead clients if a platform
    # failed to unload.
    if unload_ok and isinstance(entry.runtime_data, UnifiInsightsData):
        data = entry.runtime_data
        _LOGGER.debug("Closing API clients")
        if data.access_coordinator:
            await data.access_coordinator.async_shutdown()
        await async_unload_access_webhook(hass, entry)
        if data.access_client:
            await async_close_access(data.access_client)
        # Stop the WebSocket (and await its background task) *before*
        # closing the client below - stopping it after would leave the
        # loop trying to use an already-closed session for whatever
        # brief window passes before entry.async_on_unload's registered
        # copy of this same call runs (see async_setup_entry - that
        # registration is the safety net for a setup failure that
        # happens after the WebSocket starts but before this function
        # ever runs; async_stop_websocket() is idempotent so running it
        # twice on a normal unload is harmless).
        if data.protect_coordinator:
            await data.protect_coordinator.async_stop_websocket()
        if data.protect_client:
            # Close Protect client (await the async close)
            try:
                await data.protect_client.close()
            except Exception as err:
                _LOGGER.debug("Error closing Protect client: %s", err)

        # Close InnerSpace client (await the async close)
        if data.innerspace_client:
            try:
                await data.innerspace_client.close()
            except Exception as err:
                _LOGGER.debug("Error closing InnerSpace client: %s", err)

        # Shutdown Drive coordinator and close Drive client
        if data.drive_coordinator:
            await data.drive_coordinator.async_shutdown()
        if data.drive_client:
            await _async_close_drive(data.drive_client)

        # Close Network client (await the async close)
        try:
            await data.network_client.close()
        except Exception as err:
            _LOGGER.debug("Error closing Network client: %s", err)

        if data.site_manager_fingerprint:
            await async_release_site_manager(
                hass, data.site_manager_fingerprint, entry.entry_id
            )

        # A disabled owner will not come back to poll Mobility; a reload or a
        # Home Assistant restart will, so those keep it.
        if data.mobility_coordinator and entry.disabled_by is not None:
            async_hand_over_mobility(hass, entry)

    if unload_ok:
        await async_reconcile_device_groups_panel(hass, entry.entry_id, enabled=False)
        _async_unregister_frontend_if_last(hass, entry)
    return unload_ok


async def async_remove_config_entry_device(
    hass: HomeAssistant,
    entry: UnifiInsightsConfigEntry | CarrierFabricConfigEntry,
    device_entry: DeviceEntry,
) -> bool:
    """
    Allow deleting a device the integration no longer provides.

    Deselecting a site in options stops it being polled, so its devices can
    never come back and would otherwise sit unavailable with no way to remove
    them. Devices of a site deleted on the console are allowed too, once a
    successful refresh no longer lists that site and Protect reports no
    camera or NVR on them. WiFi devices carry no site
    id, so they are allowed once no polled site serves that network any more.
    Mobility routers and workspaces are allowed once Mobility no longer
    reports them, and InnerSpace devices and floor plans once InnerSpace no
    longer reports them. A client's own device is allowed once it holds no
    entity, enabled or disabled. Everything else is refused: devices of
    polled sites are live, and Protect devices are not site-scoped.
    """
    runtime_data = getattr(entry, "runtime_data", None)
    if runtime_data is None:
        return False

    if isinstance(runtime_data, CarrierFabricData):
        for domain, identifier in device_entry.identifiers:
            if domain != DOMAIN:
                continue
            if identifier == entry.unique_id:
                # Organisation device: refuse removal
                return False
            if identifier.startswith("carrier_subscriber_"):
                sub_id = identifier.removeprefix("carrier_subscriber_")
                coord_subs = runtime_data.coordinator.data.get("subscribers", {})
                return sub_id not in coord_subs
        return False

    for domain, identifier in device_entry.identifiers:
        if domain == DOMAIN and identifier.startswith(SITE_MANAGER_ISP_DEVICE_PREFIX):
            return _is_stale_cloud_site_identifier(
                entry, identifier, runtime_data.coordinator.data.get("site_manager")
            )

    config_coordinator = runtime_data.config_coordinator
    polled = config_coordinator.get_site_ids()
    deselected = set(config_coordinator.available_sites) - set(polled)
    if any(
        domain == DOMAIN
        and (
            any(
                _is_site_scoped_identifier(identifier, site_id)
                for site_id in deselected
            )
            or _is_stale_wifi_identifier(identifier, config_coordinator, polled)
            or _is_stale_mobility_identifier(
                identifier, runtime_data.mobility_coordinator
            )
            or _is_stale_drive_identifier(identifier, runtime_data.drive_coordinator)
            or _is_stale_innerspace_identifier(
                identifier, runtime_data.innerspace_coordinator
            )
        )
        for domain, identifier in device_entry.identifiers
    ):
        return True
    if _is_empty_client_device(hass, device_entry):
        return True
    return _is_deleted_site_device(
        entry, config_coordinator, polled, device_entry
    ) and not _has_live_protect_counterpart(
        runtime_data.protect_coordinator, device_entry
    )


# Device identifier families that are not site-scoped. A new family must be
# added here, or its devices could be taken for those of a deleted site.
_NON_SITE_IDENTIFIER_PREFIXES: Final = (
    "wifi_",
    CLIENT_DEVICE_PREFIX,
    "protect_",
    "access_",
    INNERSPACE_DEVICE_PREFIX,
    DRIVE_DEVICE_PREFIX,
    MOBILITY_DEVICE_PREFIX,
    "carrier_",
    SITE_MANAGER_ISP_DEVICE_PREFIX,
)


def _is_deleted_site_device(
    entry: ConfigEntry[Any],
    config_coordinator: UnifiInsightsConfigCoordinator,
    polled: list[str],
    device_entry: DeviceEntry,
) -> bool:
    """
    Return True if a device belongs to a site the console no longer reports.

    A deleted site's ID is in no site list, and site and device IDs may both
    contain underscores, so the site cannot be read back from the identifier.
    Instead every identifier of this integration must have the
    ``{site}_{device}`` shape, match no site the console reports and belong to
    no other identifier family. Only a successful refresh that listed at least
    one site is trusted, as automatic cleanup does. Automatic cleanup still
    keeps these devices: a partial site list looks the same as a deleted
    site (#391).
    """
    if (
        not config_coordinator.last_update_success
        or not config_coordinator.available_sites
    ):
        return False
    known_sites = set(config_coordinator.available_sites) | set(polled)
    identifiers = [
        identifier
        for domain, identifier in device_entry.identifiers
        if domain == DOMAIN
    ]
    controller = {entry.unique_id, entry.entry_id}
    return bool(identifiers) and all(
        "_" in identifier.strip("_")
        and identifier not in controller
        and not identifier.startswith(_NON_SITE_IDENTIFIER_PREFIXES)
        and not any(
            _is_site_scoped_identifier(identifier, site_id) for site_id in known_sites
        )
        for identifier in identifiers
    )


def _has_live_protect_counterpart(
    protect_coordinator: UnifiInsightsProtectCoordinator | None,
    device_entry: DeviceEntry,
) -> bool:
    """
    Return True if Protect still reports a camera or NVR on this device.

    A camera or NVR matched to a Network device by MAC joins that device and
    adds no ``protect_`` identifier, so only its MAC connection shows that
    Protect entities live on it.
    """
    if protect_coordinator is None or not protect_coordinator.data:
        return False
    macs = {
        canonical_mac(value)
        for kind, value in device_entry.connections
        if kind == CONNECTION_NETWORK_MAC
    } - {None}
    if not macs:
        return False
    for collection in ("cameras", "nvrs"):
        records = protect_coordinator.data.get(collection)
        if not isinstance(records, dict):
            continue
        if any(
            isinstance(record, dict) and canonical_mac(record.get("mac")) in macs
            for record in records.values()
        ):
            return True
    return False


def _is_stale_cloud_site_identifier(
    entry: ConfigEntry[Any], identifier: str, data: Mapping[str, Any] | None
) -> bool:
    """Allow deletion only after both cloud collections confirm absence."""
    if data is None:
        return False
    _, _, encoded_site_id = identifier.removeprefix(
        SITE_MANAGER_ISP_DEVICE_PREFIX
    ).partition(":")
    site_id = unquote(encoded_site_id)
    if not site_id or build_cloud_site_id(entry, site_id) != identifier:
        return False
    for name in ("sites", "isp_metrics"):
        if (nested_dict(data, "collections", name) or {}).get("available") is not True:
            return False
    return (
        nested_dict(data, "sites", site_id) is None
        and nested_dict(data, "isp_metrics", entry.data[CONF_CONSOLE_ID], site_id)
        is None
    )


def _is_stale_mobility_identifier(
    identifier: str, coordinator: UnifiInsightsMobilityCoordinator | None
) -> bool:
    """
    Return True if a Mobility router or workspace is no longer reported.

    An entry without a Mobility coordinator no longer owns its key's Mobility
    data, so devices it created earlier can never update again. Otherwise only
    a successful poll that answered for the key is proof a device is gone.
    """
    if not identifier.startswith(MOBILITY_DEVICE_PREFIX):
        return False
    if coordinator is None:
        return True
    data = coordinator.data
    if not coordinator.last_update_success or data["access"] == ACCESS_UNKNOWN:
        return False
    if identifier.startswith(MOBILITY_WORKSPACE_PREFIX):
        workspace_id = identifier.removeprefix(MOBILITY_WORKSPACE_PREFIX)
        return workspace_id not in data["workspaces"]
    return identifier.removeprefix(MOBILITY_DEVICE_PREFIX) not in data["devices"]


def _is_stale_innerspace_identifier(
    identifier: str, coordinator: UnifiInsightsInnerSpaceCoordinator | None
) -> bool:
    """
    Return True if an InnerSpace device or floor plan is no longer reported.

    An entry without an InnerSpace coordinator can never update the devices it
    made earlier. Otherwise only a successful poll is proof one is gone. A
    floor plan only has a device while it has an image
    (`floor_plan_has_device`, shared with the automatic cleanup).
    """
    if not identifier.startswith(INNERSPACE_DEVICE_PREFIX):
        return False
    if coordinator is None:
        return True
    data = coordinator.data
    if not coordinator.last_update_success or not isinstance(data, dict):
        return False
    records = data.get("devices")
    if not isinstance(records, dict):
        return False
    # A record id may itself start with ``floor_plan_``: the identifier is then
    # ambiguous, and a live record keeps the device either way.
    if identifier.removeprefix(INNERSPACE_DEVICE_PREFIX) in records:
        return False
    if not identifier.startswith(INNERSPACE_FLOOR_PLAN_PREFIX):
        return True
    floor_plans = data.get("floor_plans")
    if not isinstance(floor_plans, dict):
        return False
    plan = floor_plans.get(identifier.removeprefix(INNERSPACE_FLOOR_PLAN_PREFIX))
    return not floor_plan_has_device(plan)


def _is_empty_client_device(hass: HomeAssistant, device_entry: DeviceEntry) -> bool:
    """
    Return True for a client's own device that holds no entity.

    Every identifier of this integration must be a ``client_`` one, and no
    entity of any entry, enabled or disabled, may belong to the device: a
    tracker that is only disabled still lives there.
    """
    identifiers = [
        identifier
        for domain, identifier in device_entry.identifiers
        if domain == DOMAIN
    ]
    if not identifiers or not all(
        identifier.startswith(CLIENT_DEVICE_PREFIX) for identifier in identifiers
    ):
        return False
    return not er.async_entries_for_device(
        er.async_get(hass), device_entry.id, include_disabled_entities=True
    )


def _is_stale_drive_identifier(
    identifier: str, coordinator: UnifiInsightsDriveCoordinator | None
) -> bool:
    """Return True if a Drive pool or disk child device is no longer reported."""
    if not identifier.startswith(DRIVE_DEVICE_PREFIX):
        return False
    if coordinator is None:
        return True
    hub_identifier = coordinator.hub_identifier
    if not identifier.startswith(
        (f"{hub_identifier}_pool_", f"{hub_identifier}_disk_")
    ):
        return False
    if not coordinator.last_update_success or not isinstance(coordinator.data, dict):
        return False
    storage = coordinator.data.get("storage")
    if not isinstance(storage, dict):
        return False
    return identifier not in drive_active_child_identifiers(hub_identifier, storage)


def _is_stale_wifi_identifier(
    identifier: str,
    config_coordinator: UnifiInsightsConfigCoordinator,
    polled: list[str],
) -> bool:
    """
    Return True if a ``wifi_{id}`` device is served by no polled site.

    The WiFi device id has no site in it, so the only proof it is gone is that
    every polled site's WiFi list was fetched and none of them has the id. A
    failed fetch keeps the previous data, so it is refused rather than trusted.
    """
    if not identifier.startswith("wifi_"):
        return False
    wifi_id = identifier.removeprefix("wifi_")
    if not config_coordinator.last_update_success:
        return False
    wifi_by_site = config_coordinator.data.get("wifi", {})
    return all(
        config_coordinator.wifi_available(site_id)
        and wifi_id not in wifi_by_site.get(site_id, {})
        for site_id in polled
    )


def _is_site_scoped_identifier(identifier: str, site_id: str) -> bool:
    """
    Return True if a device identifier belongs to the given site.

    Only the exact formats built for site-scoped devices match: network
    devices (``{site}_{device}``), the per-site firewall, route and VPN
    devices, and the ``site_{site}`` device that holds a gateway-less site's
    client count. A loose suffix check would also match a Protect or WiFi id that
    merely ends in the site id; WiFi devices are handled by
    ``_is_stale_wifi_identifier`` instead.
    """
    return identifier.startswith(f"{site_id}_") or identifier in {
        f"firewall_policies_{site_id}",
        f"policy_based_routes_{site_id}",
        f"vpn_clients_{site_id}",
        f"site_{site_id}",
    }


async def async_remove_entry(
    hass: HomeAssistant, entry: UnifiInsightsConfigEntry | CarrierFabricConfigEntry
) -> None:
    """Forget per-entry setup state when an entry is deleted."""
    _clear_setup_probe_attempts(hass, entry.entry_id)
    await async_remove_node_key(hass, entry.entry_id)
    await async_reconcile_device_groups_panel(hass, entry.entry_id, enabled=False)
    async_hand_over_mobility(hass, entry)
    if entry.data.get(CONF_ACCESS_TOKEN):
        await async_remove_access_webhook(hass, entry)


class _SetupOptionsWatch:
    """
    Record whether an options update changed an option that needs a reload.

    Registered as an update listener when setup starts, since Home Assistant
    calls update listeners for every update. Each update is checked when it
    happens, so a value changed and then restored during setup still counts.
    """

    def __init__(self, applied_options: dict[str, Any]) -> None:
        """Watch for options that differ from what setup applied."""
        self._applied_options = applied_options
        self.changed = False

    def __call__(
        self, _hass: HomeAssistant, entry: ConfigEntry
    ) -> Coroutine[Any, Any, None]:
        """Check the update now; the returned coroutine has nothing to do."""
        if _applied_options(entry.options) != self._applied_options:
            self.changed = True
        return asyncio.sleep(0)


def _grouping_option(options: Mapping[str, Any]) -> bool:
    """Return the device grouping option, defaulting to off."""
    return bool(
        options.get(CONF_GROUP_DEVICES_BY_UPLINK, DEFAULT_GROUP_DEVICES_BY_UPLINK)
    )


def _applied_options(options: Mapping[str, Any]) -> dict[str, Any]:
    """
    Return the effective options that only a reload applies.

    Device grouping and the availability policy are left out: they change how
    devices are shown, so they are applied in place (ADR-016, ADR-019).

    Each option setup reads is resolved to the value setup uses, so a missing
    option and its explicit default compare equal: the two tracking options
    fall back to the legacy ``track_clients`` (itself defaulting to off), an
    empty or missing site filter means every site, and an empty or missing
    Tracked clients filter means every client of the enabled types. Any
    other key is kept as stored, so an unknown change still differs.
    """
    effective = {
        key: value
        for key, value in options.items()
        if key
        not in (CONF_GROUP_DEVICES_BY_UPLINK, CONF_OPTIONAL_DEVICES, CONF_TRACK_CLIENTS)
    }
    legacy_tracking = options.get(CONF_TRACK_CLIENTS, DEFAULT_TRACK_CLIENTS)
    effective[CONF_TRACK_WIFI_CLIENTS] = options.get(
        CONF_TRACK_WIFI_CLIENTS, legacy_tracking
    )
    effective[CONF_TRACK_WIRED_CLIENTS] = options.get(
        CONF_TRACK_WIRED_CLIENTS, legacy_tracking
    )
    effective[CONF_CLIENT_CONTROL] = options.get(
        CONF_CLIENT_CONTROL, DEFAULT_CLIENT_CONTROL
    )
    effective[CONF_ACCESS_WEBHOOK] = bool(
        options.get(CONF_ACCESS_WEBHOOK, DEFAULT_ACCESS_WEBHOOK)
    )
    effective[CONF_SITE_IDS] = list(options.get(CONF_SITE_IDS) or [])
    effective[CONF_TRACKED_CLIENTS] = sorted(tracked_client_macs(options))
    return effective


@callback
def _async_apply_options_in_place(
    hass: HomeAssistant, entry: UnifiInsightsConfigEntry
) -> bool:
    """
    Apply a presentation-only option change; return whether no reload is needed.

    Setup reconciles entities and devices against the options (trackers,
    client buttons, ports), so reloading for device grouping or the
    availability policy risks changing rows for nothing. The change is
    applied in place only when the entry is loaded and both its data and
    every other effective option match what setup applied; anything else
    returns False for a reload. Runs synchronously, so overlapping update
    callbacks each see the entry as it is now. Turning grouping off ends the
    entry's open panel streams; a new policy is sent to the open Site Health
    and topology card streams.
    """
    runtime = getattr(entry, "runtime_data", None)
    if (
        entry.state is not ConfigEntryState.LOADED
        or not isinstance(runtime, UnifiInsightsData)
        or runtime.applied_data is None
        or runtime.applied_options is None
        or dict(entry.data) != runtime.applied_data
        or _applied_options(entry.options) != runtime.applied_options
    ):
        return False
    enabled = _grouping_option(entry.options)
    if enabled != runtime.group_devices_by_uplink:
        runtime.group_devices_by_uplink = enabled
        if not enabled:
            async_end_device_group_streams(hass, entry.entry_id)
    optional_devices = optional_devices_from_options(entry.options)
    if optional_devices != runtime.optional_devices:
        runtime.optional_devices = optional_devices
        async_refresh_policy_streams(hass, entry.entry_id)
    return True


async def async_reload_entry(
    hass: HomeAssistant, entry: UnifiInsightsConfigEntry | CarrierFabricConfigEntry
) -> None:
    """
    Apply an entry update.

    In place when only device grouping or the availability policy changed,
    else with a reload.
    """
    if not _is_carrier_fabric_entry(entry) and _async_apply_options_in_place(
        hass, entry
    ):
        await async_reconcile_device_groups_panel(
            hass, entry.entry_id, enabled=_grouping_option(entry.options)
        )
        return
    await hass.config_entries.async_reload(entry.entry_id)


async def async_migrate_entry(hass: HomeAssistant, config_entry: ConfigEntry) -> bool:
    """Migrate old entry to separate console identity from transport credentials."""
    _LOGGER.debug(
        "Migrating entry %s from version %s.%s",
        config_entry.entry_id,
        config_entry.version,
        config_entry.minor_version,
    )

    if config_entry.version > 1:
        # Cannot downgrade from higher major version
        return False

    if config_entry.version == 1:
        new_data = dict(config_entry.data)
        new_unique_id = config_entry.unique_id

        # Remote migration: ensure unique_id is the console_id
        if (
            new_data.get(CONF_CONNECTION_TYPE) == CONNECTION_TYPE_REMOTE
            or new_data.get(CONF_CONNECTION_TYPE) == CONNECTION_TYPE_LOCAL
        ):
            console_id = new_data.get(CONF_CONSOLE_ID)
            if console_id and new_unique_id != console_id:
                existing = hass.config_entries.async_entry_for_domain_unique_id(
                    DOMAIN, console_id
                )
                if not existing or existing.entry_id == config_entry.entry_id:
                    new_unique_id = console_id

        hass.config_entries.async_update_entry(
            config_entry,
            data=new_data,
            unique_id=new_unique_id,
            version=1,
            minor_version=2,
        )

    _LOGGER.info(
        "Migration of entry %s to version %s.%s successful",
        config_entry.entry_id,
        config_entry.version,
        config_entry.minor_version,
    )
    return True
