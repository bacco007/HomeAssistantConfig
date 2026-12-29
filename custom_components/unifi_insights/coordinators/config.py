# Copyright 2026 UniFi Insights contributors
"""Config coordinator for UniFi Insights - handles slow-changing configuration data."""

from __future__ import annotations

import asyncio
import logging
import time
from collections.abc import Iterator, Mapping
from contextlib import contextmanager
from contextvars import ContextVar
from copy import deepcopy
from dataclasses import dataclass, field, replace
from datetime import UTC, datetime
from http import HTTPStatus
from types import MappingProxyType
from typing import TYPE_CHECKING, Any, Final

from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import issue_registry as ir
from homeassistant.helpers.event import async_call_later
from homeassistant.helpers.update_coordinator import UpdateFailed
from unifi_official_api import (
    UniFiAuthenticationError,
    UniFiConnectionError,
    UniFiError,
    UniFiNotFoundError,
    UniFiResponseError,
    UniFiRuleNotEditableError,
    UniFiTimeoutError,
)

from custom_components.unifi_insights.const import (
    CONF_SITE_IDS,
    DOMAIN,
    SCAN_INTERVAL_CONFIG,
)
from custom_components.unifi_insights.data_transforms import (
    VoucherSettings,
    refresh_latest_voucher,
    voucher_to_record,
)
from custom_components.unifi_insights.probe import is_malformed_response

from .base import (
    CommandFailure,
    UnifiInsightsBaseCoordinator,
    async_create_entry_issue,
    async_execute_command,
)
from .config_sections import (
    SECTION_OUTCOME_FAILED,
    SECTION_OUTCOME_OK,
    SECTION_OUTCOME_UNSUPPORTED,
    WINDOW_1D_MS,
    WINDOW_1H_MS,
    WINDOW_1M_MS,
    WINDOW_1W_MS,
    InternetActivityFetchResult,
    aggregate_internet_activity_windows,
    async_call_site_report,
    async_fetch_site_firewall,
    async_fetch_site_internet_activity,
    async_fetch_site_modern_internet_activity,
    async_fetch_site_routes,
    async_fetch_site_rule_section,
    async_fetch_site_vouchers,
    async_fetch_site_vpn_clients,
    async_fetch_site_vpns,
    async_fetch_site_wan_configs,
    async_fetch_site_wifi_and_links,
    async_gather_reads,
    async_update_site_internet_activity,
    client_links,
    enrich_wifi,
    map_legacy_site_names,
    map_legacy_stats_site_ids,
    rule_display_name,
    verified_legacy_site_name,
    wifi_qr_payload,
)
from .rule_audit import RuleAuditTracker

__all__ = [
    "DEFAULT_NETWORK_READ_CONCURRENCY",
    "WINDOW_1D_MS",
    "WINDOW_1H_MS",
    "WINDOW_1M_MS",
    "WINDOW_1W_MS",
    "StartupSiteView",
    "UnifiInsightsConfigCoordinator",
    "aggregate_internet_activity_windows",
]

if TYPE_CHECKING:
    from collections.abc import Awaitable, Callable, Iterable

    from homeassistant.config_entries import ConfigEntry
    from homeassistant.core import CALLBACK_TYPE, HomeAssistant
    from unifi_official_api.network import UniFiNetworkClient
    from unifi_official_api.network.models import Site
    from unifi_official_api.network.models.voucher import Voucher
    from unifi_official_api.protect import UniFiProtectClient

_LOGGER = logging.getLogger(__name__)

# Shared by the Network readers for one config entry, never by nested gathers.
DEFAULT_NETWORK_READ_CONCURRENCY: Final = 16

# Rule sections fetched through async_fetch_site_rule_section, in fetch order.
_RULE_SECTIONS: tuple[str, ...] = (
    "port_forwards",
    "traffic_rules",
    "nat_rules",
    "static_routes",
)

# A console that is still applying a rule change can reject the list request
# for a few seconds (seen right after static route writes on a UDM). Seconds
# to wait before reading the rules one more time.
RULE_REFRESH_RETRY_DELAY: Final = 15

# Minimum seconds between two on-demand legacy site lookups, so a classic API
# that is down is not asked again on every write.
LEGACY_REMAP_COOLDOWN: Final = 60

# Seconds a detected statistics engine source is trusted before re-probing.
STATS_SOURCE_TTL: Final = 3600.0

# Exponential backoff bounds (seconds) and Repair threshold for persistently
# failing optional config sections (e.g., firewall_rules HTTP 500).
SECTION_BACKOFF_BASE_SECONDS: Final = int(SCAN_INTERVAL_CONFIG.total_seconds())
SECTION_BACKOFF_MAX_SECONDS: Final = 3600
SECTION_REPAIR_FAILURE_THRESHOLD: Final = 2
CONFIG_SECTION_STALE_ISSUE_PREFIX: Final = "config_section_stale_"

# Scoped per-task/refresh bypass so an overlapping poll cannot clear another
# explicit refresh's forced retry request.
_FORCE_SECTION_RETRY: ContextVar[bool] = ContextVar(
    "unifi_insights_force_section_retry", default=False
)


@dataclass(frozen=True, slots=True)
class StartupSiteView:
    """Selected sites and last-good names for startup only, detached from data."""

    sites: Mapping[str, Mapping[str, Any]]
    legacy_site_names: Mapping[str, str]


@dataclass(slots=True)
class _SectionState:
    """Failure and audit results owned by a single section task."""

    failed: set[tuple[str, str]] = field(default_factory=set)
    outcomes: dict[tuple[str, str], str] = field(default_factory=dict)


@dataclass(slots=True)
class _SiteRefresh:
    """One site's collected sections, ready to merge in selected-site order."""

    sections: dict[str, dict[str, Any]]
    voucher_seq: int
    state: _SectionState


@dataclass(slots=True)
class _SectionFailureState:
    """Track consecutive failures and backoff state for one (section, site_id)."""

    consecutive_failures: int
    error_category: str
    status_code: int | None
    first_failed_at: float
    last_failed_at: float
    next_retry_at: float


def _error_status_code(err: BaseException) -> int | None:
    """Return an integer HTTP status code from an exception when present."""
    status = getattr(err, "status_code", None)
    if isinstance(status, int) and not isinstance(status, bool):
        return status
    return None


def _error_category(err: BaseException) -> str:
    """Return a bounded, value-free label for a failed optional-section fetch."""
    status = _error_status_code(err)
    if status is not None:
        return f"{type(err).__name__}({status})"
    return type(err).__name__


def refreshed_latest_vouchers(
    latest: Mapping[str, dict[str, Any]],
    inventory: object,
    site_ids: Iterable[str],
) -> dict[str, dict[str, Any]]:
    """
    Return the latest vouchers with the given sites refreshed from inventory.

    A site whose inventory is missing or malformed keeps its record, so a
    voucher generated in Home Assistant outlives a deselected site or a
    failed fetch. Records of other sites are shared, not copied.
    """
    refreshed = dict(latest)
    if not isinstance(inventory, Mapping):
        return refreshed
    for site_id in site_ids:
        record = refreshed.get(site_id)
        site_inventory = inventory.get(site_id)
        if record is not None and isinstance(site_inventory, Mapping):
            refreshed[site_id] = refresh_latest_voucher(record, site_inventory)
    return refreshed


class UnifiInsightsConfigCoordinator(UnifiInsightsBaseCoordinator):
    """Coordinator for slow-changing configuration data (5 minute updates)."""

    _map_legacy_site_names = staticmethod(map_legacy_site_names)
    _wifi_qr_payload = staticmethod(wifi_qr_payload)
    _enrich_wifi = staticmethod(enrich_wifi)
    _client_links = staticmethod(client_links)

    def __init__(
        self,
        hass: HomeAssistant,
        network_client: UniFiNetworkClient,
        protect_client: UniFiProtectClient | None,
        entry: ConfigEntry,
        *,
        network_available: bool = True,
        innerspace_available: bool = False,
        initial_sites: list[Site] | None = None,
        network_semaphore: asyncio.Semaphore | None = None,
    ) -> None:
        """Initialize the config coordinator."""
        super().__init__(
            hass=hass,
            network_client=network_client,
            protect_client=protect_client,
            entry=entry,
            name="config",
            update_interval=SCAN_INTERVAL_CONFIG,
        )
        self._network_available = network_available
        self._initial_sites = initial_sites
        self._network_read_semaphore = network_semaphore or asyncio.Semaphore(
            DEFAULT_NETWORK_READ_CONCURRENCY
        )
        self._startup_site_handoff: asyncio.Future[StartupSiteView] | None = None
        self._network_confirmed = initial_sites is not None
        self._sites_unauthorized_seen = False
        self._innerspace_available = innerspace_available
        self.data: dict[str, Any] = {
            "sites": {},
            "wifi": {},
            "firewall_rules": {},
            "vouchers": {},
            # Site ID -> the last voucher generated in Home Assistant,
            # refreshed from each committed inventory (ADR-013).
            "latest_vouchers": {},
            "policy_based_routes": {},
            "vpn_clients": {},
            "port_forwards": {},
            "traffic_rules": {},
            "nat_rules": {},
            "static_routes": {},
            "site_vpns": {},
            "wan_configs": {},
            "network_info": {},
            "client_links": {},
            "internet_activity": {},
            "internet_activity_unavailable": set(),
            "internet_activity_status": {},
            "rule_changes": {},
            # Integration site ID -> classic site name, published for every
            # owner that needs it (ADR-010). Last-good on lookup failure.
            "legacy_site_names": {},
            "legacy_mapping_failed": False,
        }
        self._clock: Callable[[], float] = time.monotonic
        self._stats_source: str | None = None
        self._stats_source_expires_at: float = 0.0
        self._stats_site_ids: dict[str, str] = {}
        self._internet_activity_no_data_sites: set[str] = set()
        self._rule_audit = RuleAuditTracker()
        self.available_sites: dict[str, str] = {}
        self._warned_no_selected_sites = False
        self._failed_sections: set[tuple[str, str]] = set()
        self._section_failures: dict[tuple[str, str], _SectionFailureState] = {}
        self._pending_forced_retry = False
        self._voucher_site_request_seq: dict[str, int] = {}
        self._voucher_site_committed_seq: dict[str, int] = {}
        # Per-site settings for the next generated voucher, replaced, never
        # changed in place.
        self._voucher_settings: dict[str, VoucherSettings] = {}
        # Pending one-shot rule refresh retries, keyed by (section, site_id).
        self._rule_refresh_retries: dict[tuple[str, str], CALLBACK_TYPE] = {}
        # One on-demand legacy site lookup at a time, at most once a cooldown.
        self._legacy_remap_lock = asyncio.Lock()
        self._legacy_remap_at: float | None = None

    @property
    def network_read_semaphore(self) -> asyncio.Semaphore:
        """Return this entry's shared budget for individual Network reads."""
        return self._network_read_semaphore

    def arm_startup_site_handoff(self) -> asyncio.Future[StartupSiteView]:
        """Request the next refresh's private view, cancelled on early failure."""
        if self._startup_site_handoff is None or self._startup_site_handoff.done():
            self._startup_site_handoff = asyncio.get_running_loop().create_future()
        return self._startup_site_handoff

    @staticmethod
    def _resolve_startup_sites(
        handoff: asyncio.Future[StartupSiteView] | None,
        sites: dict[str, dict[str, Any]],
        names: dict[str, str],
    ) -> None:
        """Expose detached copies without publishing an incomplete snapshot."""
        if handoff is not None and not handoff.done():
            handoff.set_result(
                StartupSiteView(
                    MappingProxyType(
                        {
                            key: MappingProxyType(deepcopy(site))
                            for key, site in sites.items()
                        }
                    ),
                    MappingProxyType(dict(names)),
                )
            )

    def _section_available(self, section: str, site_id: str) -> bool:
        """Return True if the last refresh fetched the given section for a site."""
        return self.last_update_success and (section, site_id) not in (
            self._failed_sections
        )

    @property
    def network_available(self) -> bool:
        """Return True if the Network application is available on the console."""
        return self._network_available

    @property
    def failed_sections(self) -> frozenset[tuple[str, str]]:
        """Return the (section, site ID) pairs the last refresh failed to fetch."""
        return frozenset(self._failed_sections)

    def wifi_available(self, site_id: str) -> bool:
        """Return True if the last refresh fetched WiFi networks for a site."""
        return self._section_available("wifi", site_id)

    def force_section_retry(self) -> None:
        """Bypass optional-section backoff on the next coordinator refresh."""
        self._pending_forced_retry = True

    @contextmanager
    def section_retry_bypass(self) -> Iterator[None]:
        """Bypass optional-section backoff within the current task context."""
        token = _FORCE_SECTION_RETRY.set(True)
        try:
            yield
        finally:
            _FORCE_SECTION_RETRY.reset(token)

    def section_failure_summary(self) -> list[dict[str, Any]]:
        """Return a privacy-safe, allowlisted summary of failing config sections."""
        if not self._section_failures:
            return []
        now = self._clock()
        site_ids = sorted(
            {
                *self.data.get("sites", {}).keys(),
                *(site_id for _, site_id in self._section_failures),
            }
        )
        site_indices = {site_id: idx for idx, site_id in enumerate(site_ids)}
        summaries: list[dict[str, Any]] = []
        for (section, site_id), state in sorted(
            self._section_failures.items(),
            key=lambda item: (item[0][0], site_indices[item[0][1]]),
        ):
            section_map = self.data.get(section, {})
            stale_data_retained = isinstance(section_map, Mapping) and bool(
                section_map.get(site_id)
            )
            summaries.append(
                {
                    "section": section,
                    "site_index": site_indices[site_id],
                    "error_category": state.error_category,
                    "status_code": state.status_code,
                    "consecutive_failures": state.consecutive_failures,
                    "backoff_active": now < state.next_retry_at,
                    "stale_data_retained": stale_data_retained,
                }
            )
        return summaries

    def _section_repair_issue_id(self) -> str:
        """Return the Repair issue ID for this config entry."""
        return f"{CONFIG_SECTION_STALE_ISSUE_PREFIX}{self.config_entry.entry_id}"

    def _clear_section_repair_issue(self) -> None:
        """Remove any active stale-section Repair issue for this config entry."""
        ir.async_delete_issue(self.hass, DOMAIN, self._section_repair_issue_id())

    def _sync_section_repair_issue(self) -> None:
        """Create, update, or delete the consolidated stale-section Repair issue."""
        issue_id = self._section_repair_issue_id()
        affected_sections = sorted(
            {
                section
                for (section, _), state in self._section_failures.items()
                if state.consecutive_failures >= SECTION_REPAIR_FAILURE_THRESHOLD
            }
        )
        if not affected_sections:
            ir.async_delete_issue(self.hass, DOMAIN, issue_id)
            return
        async_create_entry_issue(
            self.hass,
            self.config_entry.entry_id,
            issue_id,
            severity=ir.IssueSeverity.WARNING,
            translation_key="config_section_stale",
            translation_placeholders={
                "entry_title": self.config_entry.title,
                "sections": ", ".join(affected_sections),
            },
        )

    async def _fetch_optional_section(
        self,
        section: str,
        site_id: str,
        fetch: Callable[[], Awaitable[list[Any]]],
        *,
        outcomes: dict[tuple[str, str], str] | None = None,
        voucher_seq: int | None = None,
    ) -> list[Any] | None:
        """
        Fetch an optional per-site section (WiFi, firewall, or site reports).

        ``outcomes``, when given, records how the fetch ended (``ok``,
        ``unsupported`` or ``failed``) under ``(section, site_id)``. The return
        value alone cannot tell an empty list from an unsupported endpoint.
        """

        def track_failure() -> bool:
            # After the await an overlapping targeted refresh may already have
            # committed a newer inventory. Its retry state belongs to it too.
            return section != "internet_activity" and (
                voucher_seq is None
                or voucher_seq >= self._voucher_site_committed_seq.get(site_id, 0)
            )

        if outcomes is None:
            outcomes = {}
        key = (section, site_id)
        now = self._clock()
        if (
            section != "internet_activity"
            and not _FORCE_SECTION_RETRY.get()
            and (failure := self._section_failures.get(key)) is not None
            and now < failure.next_retry_at
        ):
            remaining = max(0, round(failure.next_retry_at - now))
            _LOGGER.debug(
                "Config coordinator: Skipping %s fetch for site %s during backoff "
                "(category=%s, status=%s, failures=%d, retry_in=%ds)",
                section,
                site_id,
                failure.error_category,
                failure.status_code,
                failure.consecutive_failures,
                remaining,
            )
            outcomes[key] = SECTION_OUTCOME_FAILED
            return None
        try:
            async with self.network_read_semaphore:
                result = await fetch()
        except UniFiAuthenticationError as err:
            if not self._is_unsupported_response(err):
                raise
            unsupported: Exception = err
        except Exception as err:
            if not self._is_unsupported_response(err):
                if track_failure():
                    prev = self._section_failures.get(key)
                    consecutive = (
                        (prev.consecutive_failures + 1) if prev is not None else 1
                    )
                    first_failed_at = prev.first_failed_at if prev is not None else now
                    # Back off starting on the second consecutive failure so a
                    # single transient glitch retries on the next 5-minute poll.
                    delay = (
                        min(
                            SECTION_BACKOFF_BASE_SECONDS * (2 ** (consecutive - 1)),
                            SECTION_BACKOFF_MAX_SECONDS,
                        )
                        if consecutive >= SECTION_REPAIR_FAILURE_THRESHOLD
                        else 0
                    )
                    status_code = _error_status_code(err)
                    error_category = _error_category(err)
                    self._section_failures[key] = _SectionFailureState(
                        consecutive_failures=consecutive,
                        error_category=error_category,
                        status_code=status_code,
                        first_failed_at=first_failed_at,
                        last_failed_at=now,
                        next_retry_at=now + delay,
                    )
                    log = (
                        _LOGGER.debug
                        if key in self._failed_sections
                        else _LOGGER.warning
                    )
                    # A record that failed to parse: the message names its
                    # fields, which the exception's own text leaves out.
                    err_msg: Any = err.message if is_malformed_response(err) else err
                    log(
                        "Config coordinator: Unable to fetch %s for site %s, keeping "
                        "the last known data: %s",
                        section,
                        site_id,
                        err_msg,
                    )
                    _LOGGER.debug(
                        "Config coordinator: Optional section %s failed for site %s "
                        "(category=%s, status=%s, failures=%d, next_retry_in=%ds)",
                        section,
                        site_id,
                        error_category,
                        status_code,
                        consecutive,
                        delay,
                    )
                else:
                    _LOGGER.debug(
                        "Config coordinator: Unable to fetch %s for site %s (%s)",
                        section,
                        site_id,
                        _error_category(err),
                    )
                outcomes[key] = SECTION_OUTCOME_FAILED
                return None
            unsupported = err
        else:
            if track_failure():
                self._section_failures.pop(key, None)
            outcomes[key] = SECTION_OUTCOME_OK
            return result
        if track_failure():
            self._section_failures.pop(key, None)
        _LOGGER.debug(
            "Config coordinator: %s not available for site %s: %s",
            section,
            site_id,
            # Statistics denials (a 403 for a View-Only key) carry
            # transport text; log only the bounded category for them.
            _error_category(unsupported)
            if section == "internet_activity"
            else unsupported,
        )
        outcomes[key] = SECTION_OUTCOME_UNSUPPORTED
        return []

    async def _call_site_report(
        self,
        site_name: str,
        interval: str,
        *,
        start_ms: int,
        end_ms: int,
    ) -> Any:
        """Invoke the Network client site report method for one interval."""
        return await async_call_site_report(
            self.network_client, site_name, interval, start_ms=start_ms, end_ms=end_ms
        )

    async def _async_detect_internet_activity_source(
        self,
    ) -> tuple[str | None, str | None]:
        """Detect statistics engine source mode (LEGACY or MODERN)."""
        now = self._clock()
        if self._stats_source is not None and now < self._stats_source_expires_at:
            return self._stats_source, None

        try:
            async with self.network_read_semaphore:
                source_obj = await self.network_client.stats.get_source()
            source = source_obj.root
            self._stats_source = source
            self._stats_source_expires_at = now + STATS_SOURCE_TTL
            return source, None

        except UniFiAuthenticationError as err:
            if getattr(err, "status_code", None) in (
                HTTPStatus.FORBIDDEN,
                HTTPStatus.FORBIDDEN.value,
            ):
                # A stats-only permission denial is not entry-wide auth
                # failure: report it for this refresh and retry next poll.
                return self._stats_source, "permission_denied"
            # A 401 keeps the coordinator's reauth path: re-raise the
            # library error so the refresh's auth handler runs.
            raise

        except Exception as err:
            if self._is_unsupported_response(err) or getattr(
                err, "status_code", None
            ) in (HTTPStatus.NOT_FOUND, HTTPStatus.NOT_FOUND.value):
                # No statistics engine at all: the console is a legacy one.
                self._stats_source = "LEGACY"
                self._stats_source_expires_at = now + STATS_SOURCE_TTL
                return "LEGACY", None
            if is_malformed_response(err):
                # An unknown label or a bad payload is malformed, never LEGACY.
                return self._stats_source, (
                    None if self._stats_source is not None else "unrecognised_shape"
                )
            # Transient (rate limit, 5xx, timeout, connection): keep the last
            # known source without renewing its expiry, so the next poll
            # retries detection.
            return self._stats_source, (
                None if self._stats_source is not None else "failed"
            )

    async def _fetch_site_internet_activity(
        self,
        *,
        site_id: str,
        site_name: str,
        now_ms: int,
        stats_site_id: str | None = None,
        source: str = "legacy",
    ) -> InternetActivityFetchResult:
        """Fetch site internet activity according to selected source."""
        if source == "modern":
            if not stats_site_id:
                return InternetActivityFetchResult(
                    data=None,
                    status={
                        "source": "modern",
                        "reason": "site_not_resolved",
                        "counts": {},
                    },
                )
            return await async_fetch_site_modern_internet_activity(
                self._fetch_optional_section,
                self.network_client,
                site_id=site_id,
                stats_site_id=stats_site_id,
                now_ms=now_ms,
            )

        return await async_fetch_site_internet_activity(
            self._fetch_optional_section,
            self._call_site_report,
            site_id=site_id,
            site_name=site_name,
            now_ms=now_ms,
        )

    async def _async_fetch_sites(self) -> list[Site]:
        """List sites while distinguishing a missing app from a failed poll."""
        if not self._network_available:
            return []

        if self._initial_sites is not None:
            # Setup already fetched these sites. Reusing them avoids a second
            # availability decision between the probe and the first refresh.
            sites, self._initial_sites = self._initial_sites, None
            return sites

        other_app_available = (
            self.protect_client is not None or self._innerspace_available
        )
        previous_unauthorized = self._sites_unauthorized_seen
        self._sites_unauthorized_seen = False
        try:
            async with self.network_read_semaphore:
                sites = await self.network_client.sites.get_all()
        except (UniFiAuthenticationError, UniFiResponseError) as err:
            if (
                other_app_available
                and not self._network_confirmed
                and not is_malformed_response(err)
                and (
                    isinstance(err, (UniFiNotFoundError, UniFiAuthenticationError))
                    or err.status_code == HTTPStatus.OK
                )
            ):
                self._network_available = False
                _LOGGER.debug(
                    "Config coordinator: Unconfirmed Network unavailable: %s", err
                )
                return []

            if (
                other_app_available
                and isinstance(err, UniFiAuthenticationError)
                and err.status_code == HTTPStatus.UNAUTHORIZED
            ):
                # Both a booting console and a revoked key can return 401.
                # Only consecutive 401s count as persistent rejection.
                self._sites_unauthorized_seen = True
                if not previous_unauthorized:
                    msg = "Retrying Network sites on the next poll after HTTP 401"
                    raise UpdateFailed(msg) from err
            raise

        self._network_confirmed = True
        return sites

    async def _async_prepare_legacy_sites(
        self,
        sites: dict[str, dict[str, Any]],
        all_sites: dict[str, dict[str, Any]],
    ) -> tuple[dict[str, str], dict[str, str], bool]:
        """Resolve current classic names and retain only usable stats identities."""
        try:
            async with self.network_read_semaphore:
                legacy_sites = await self.network_client.sites.get_legacy_all()
            legacy_site_names = self._map_legacy_site_names(sites, legacy_sites)
            stats_site_ids = map_legacy_stats_site_ids(all_sites, legacy_sites)
        except Exception as err:
            # Keep last-good stats IDs only for sites the console still has.
            stats_site_ids = {
                site_id: sid
                for site_id, sid in self._stats_site_ids.items()
                if site_id in all_sites
            }
            _LOGGER.debug(
                "Config coordinator: Unable to fetch legacy site mapping: %s", err
            )
            return {}, stats_site_ids, True
        return legacy_site_names, stats_site_ids, False

    def _next_voucher_request_seq(self, site_id: str) -> int:
        """Order full and targeted inventory reads before dispatch."""
        seq = self._voucher_site_request_seq.get(site_id, 0) + 1
        self._voucher_site_request_seq[site_id] = seq
        return seq

    async def _async_collect_site(
        self,
        site_id: str,
        site: dict[str, Any],
        *,
        legacy_name: str | None,
        legacy_mapping_failed: bool,
        stats_source: str | None,
        stats_site_id: str | None,
        detection_error: str | None,
        now_ms: int,
    ) -> _SiteRefresh:
        """Gather independent sections without sharing mutable outcome maps."""
        states = {
            key: _SectionState()
            for key in (
                "wifi",
                "firewall_rules",
                "vouchers",
                "internet_activity",
                "policy_based_routes",
                *_RULE_SECTIONS,
            )
        }
        activity: dict[str, dict[str, dict[str, int]]] = {}
        statuses: dict[str, dict[str, Any]] = {}

        async def collect_activity() -> None:
            prior = self.data.get("internet_activity", {}).get(site_id)
            failed = states["internet_activity"].failed
            if detection_error is not None:
                statuses[site_id] = {
                    "source": stats_source.lower() if stats_source else "unknown",
                    "reason": detection_error,
                    "counts": {},
                }
                failed.add(("internet_activity", site_id))
                if isinstance(prior, dict) and prior:
                    activity[site_id] = prior
                return
            await async_update_site_internet_activity(
                self._fetch_site_internet_activity,
                site_id=site_id,
                site_data=site,
                legacy_name=legacy_name,
                now_ms=now_ms,
                prior_activity=prior,
                internet_activity_by_site=activity,
                failed_sections=failed,
                internet_activity_status=statuses,
                stats_site_id=stats_site_id,
                source=stats_source.lower() if stats_source else "legacy",
            )

        client = self.network_client
        sem = self.network_read_semaphore
        rule_site_name = verified_legacy_site_name(site)
        rule_fetchers: tuple[Callable[[str], Awaitable[list[Any]]], ...] = (
            client.port_forwards.list_port_forwards,
            client.traffic_rules.list_traffic_rules,
            client.nat_rules.list_nat_rules,
            client.static_routes.list_static_routes,
        )
        voucher_seq = self._next_voucher_request_seq(site_id)
        (
            (wifi, links),
            firewall,
            vouchers,
            _,
            routes,
            vpn_clients,
            vpns,
            wan,
            *rules,
        ) = await async_gather_reads(
            async_fetch_site_wifi_and_links(
                self, site_id, legacy_name, states["wifi"].failed
            ),
            async_fetch_site_firewall(
                self,
                site_id,
                states["firewall_rules"].failed,
                outcomes=states["firewall_rules"].outcomes,
            ),
            async_fetch_site_vouchers(
                self, site_id, states["vouchers"].failed, voucher_seq=voucher_seq
            ),
            collect_activity(),
            async_fetch_site_routes(
                client,
                self._model_to_dict,
                site_id,
                legacy_name,
                outcomes=states["policy_based_routes"].outcomes,
                semaphore=sem,
            ),
            async_fetch_site_vpn_clients(
                client,
                self._model_to_dict,
                site_id,
                legacy_name,
                semaphore=sem,
            ),
            async_fetch_site_vpns(
                client,
                site_id,
                legacy_name,
                legacy_mapping_failed=legacy_mapping_failed,
                prior_site_vpns=self.data.get("site_vpns", {}).get(site_id, {}),
                semaphore=sem,
            ),
            async_fetch_site_wan_configs(
                client,
                self._model_to_dict,
                site_id,
                legacy_name,
                prior=self.data.get("wan_configs", {}).get(site_id, {}),
                legacy_mapping_failed=legacy_mapping_failed,
                semaphore=sem,
            ),
            *(
                async_fetch_site_rule_section(
                    self,
                    section,
                    site_id,
                    rule_site_name,
                    fetch,
                    failed_sections=states[section].failed,
                    outcomes=states[section].outcomes,
                )
                for section, fetch in zip(_RULE_SECTIONS, rule_fetchers, strict=True)
            ),
        )
        merged = _SectionState()
        for state in states.values():
            merged.failed.update(state.failed)
            merged.outcomes.update(state.outcomes)
        sections = {
            "wifi": wifi,
            "client_links": links,
            "firewall_rules": firewall,
            "vouchers": vouchers,
            "internet_activity_status": statuses[site_id],
            "policy_based_routes": routes,
            "vpn_clients": vpn_clients,
            "site_vpns": vpns,
            "wan_configs": wan,
            **dict(zip(_RULE_SECTIONS, rules, strict=True)),
        }
        if site_id in activity:
            sections["internet_activity"] = activity[site_id]
        return _SiteRefresh(sections, voucher_seq, merged)

    async def _async_update_data(self) -> dict[str, Any]:
        """Fetch configuration data from API."""
        force_retry = _FORCE_SECTION_RETRY.get() or self._pending_forced_retry
        self._pending_forced_retry = False
        token = _FORCE_SECTION_RETRY.set(force_retry)
        handoff, self._startup_site_handoff = self._startup_site_handoff, None
        try:
            sites_models = await self._async_fetch_sites()
            site_list = [self._model_to_dict(s) for s in sites_models]
            all_sites: dict[str, dict[str, Any]] = {
                site["id"]: site for site in site_list if site.get("id")
            }
            self.available_sites = {
                site_id: str(
                    site.get("name") or site.get("internalReference") or site_id
                )
                for site_id, site in all_sites.items()
            }
            sites = self._filter_selected_sites(all_sites)

            if not sites:
                self._resolve_startup_sites(handoff, sites, {})
                self._internet_activity_no_data_sites.clear()
                self._stats_site_ids = {}
                self._failed_sections.clear()
                self._section_failures.clear()
                self._clear_section_repair_issue()
                cleared: dict[str, Any] = {
                    **self.data,
                    "sites": sites,
                    "wifi": {},
                    "firewall_rules": {},
                    "vouchers": {},
                    "policy_based_routes": {},
                    "vpn_clients": {},
                    "port_forwards": {},
                    "traffic_rules": {},
                    "nat_rules": {},
                    "static_routes": {},
                    "site_vpns": {},
                    "wan_configs": {},
                    "network_info": {},
                    "client_links": {},
                    "internet_activity": {},
                    "internet_activity_unavailable": set(),
                    "internet_activity_status": {},
                    "legacy_site_names": {},
                    "legacy_mapping_failed": False,
                    "last_update": datetime.now(tz=UTC),
                }
                cleared["rule_changes"] = self._rule_changes(cleared, {})
                self.data = cleared
                self._available = True
                return self.data

            # Nothing is published until every section is fetched: the new
            # sites and sections are kept local and replace the data root
            # once, after the last await (see below). The facade passes the
            # published sections on by reference, so a rebuild during this
            # refresh keeps seeing the previous, consistent set.
            (
                (stats_source, detection_error),
                (legacy_site_names, stats_site_ids, legacy_mapping_failed),
            ) = await async_gather_reads(
                self._async_detect_internet_activity_source(),
                self._async_prepare_legacy_sites(sites, all_sites),
            )
            # The section fetches below use only this cycle's mapping (empty
            # after a failed lookup); the published mapping keeps the last
            # good names of the still-selected sites for command owners and
            # device telemetry.
            published_legacy_site_names = (
                {
                    site_id: name
                    for site_id, name in self.data.get("legacy_site_names", {}).items()
                    if site_id in sites
                }
                if legacy_mapping_failed
                else dict(legacy_site_names)
            )

            self._resolve_startup_sites(
                handoff,
                sites,
                published_legacy_site_names,
            )

            now_ms = int(datetime.now(tz=UTC).timestamp() * 1000)
            results: list[_SiteRefresh] = await async_gather_reads(
                *(
                    self._async_collect_site(
                        site_id,
                        site,
                        legacy_name=legacy_site_names.get(site_id),
                        legacy_mapping_failed=legacy_mapping_failed,
                        stats_source=stats_source,
                        stats_site_id=stats_site_ids.get(site_id),
                        detection_error=detection_error,
                        now_ms=now_ms,
                    )
                    for site_id, site in sites.items()
                )
            )
            sections: dict[str, dict[str, Any]] = {"internet_activity": {}}
            failed_sections: set[tuple[str, str]] = set()
            section_outcomes: dict[tuple[str, str], str] = {}
            for site_id, result in zip(sites, results, strict=True):
                for key, records in result.sections.items():
                    sections.setdefault(key, {})[site_id] = records
                failed_sections.update(result.state.failed)
                section_outcomes.update(result.state.outcomes)

            # Read after the last await, so an inventory a targeted voucher
            # refresh published meanwhile is kept for its site; deselected
            # sites are dropped.
            committed_vouchers = sections["vouchers"]
            for site_id, result in zip(sites, results, strict=True):
                if result.voucher_seq >= self._voucher_site_committed_seq.get(
                    site_id, 0
                ):
                    self._voucher_site_committed_seq[site_id] = result.voucher_seq
                    continue
                committed_vouchers[site_id] = self.data["vouchers"].get(site_id, {})
                if ("vouchers", site_id) in self._failed_sections:
                    failed_sections.add(("vouchers", site_id))
                else:
                    failed_sections.discard(("vouchers", site_id))

            committed: dict[str, Any] = {
                **self.data,
                "sites": sites,
                **sections,
                "latest_vouchers": refreshed_latest_vouchers(
                    self.data.get("latest_vouchers", {}),
                    committed_vouchers,
                    committed_vouchers,
                ),
                "internet_activity_unavailable": {
                    s for sec, s in failed_sections if sec == "internet_activity"
                },
                "legacy_site_names": published_legacy_site_names,
                "legacy_mapping_failed": legacy_mapping_failed,
            }
            for site_id in sites:
                status = sections["internet_activity_status"].get(site_id, {})
                reason = status.get("reason")
                if reason != "ok":
                    if site_id not in self._internet_activity_no_data_sites:
                        self._internet_activity_no_data_sites.add(site_id)
                        _LOGGER.info(
                            "Config coordinator: Internet activity for site %s "
                            "reported no data (%s, reason: %s, counts: %s)",
                            site_id,
                            status.get("source"),
                            reason,
                            status.get("counts"),
                        )
                    else:
                        _LOGGER.debug(
                            "Config coordinator: Internet activity for site %s "
                            "still reported no data (%s, reason: %s, counts: %s)",
                            site_id,
                            status.get("source"),
                            reason,
                            status.get("counts"),
                        )
                elif site_id in self._internet_activity_no_data_sites:
                    self._internet_activity_no_data_sites.discard(site_id)
                    _LOGGER.info(
                        "Config coordinator: Internet activity for site %s "
                        "recovered (%s, counts: %s)",
                        site_id,
                        status.get("source"),
                        status.get("counts"),
                    )
            self._internet_activity_no_data_sites &= set(sites)

            for section, site_id in self._failed_sections - failed_sections:
                if section == "internet_activity":
                    # The no-data tracker above already logged its recovery.
                    continue
                _LOGGER.info(
                    "Config coordinator: %s fetch for site %s recovered",
                    section,
                    site_id,
                )
            self._stats_site_ids = stats_site_ids
            self._failed_sections = failed_sections
            self._section_failures = {
                key: state
                for key, state in self._section_failures.items()
                if key[1] in sites
            }
            self._sync_section_repair_issue()
            committed["rule_changes"] = self._rule_changes(committed, section_outcomes)
            self.data = committed
            self._available = True
            return self.data

        except UniFiAuthenticationError as err:
            self._handle_auth_error(err)
        except UniFiConnectionError as err:
            self._handle_connection_error(err)
        except UniFiTimeoutError as err:
            self._handle_timeout_error(err)
        except UniFiResponseError as err:
            self._handle_response_error(err)
        except UpdateFailed:
            self._available = False
            raise
        except Exception as err:
            self._handle_generic_error(err)
        finally:
            if handoff is not None and not handoff.done():
                # The refresh owns the error. Cancellation also works when
                # startup abandoned the view without awaiting it.
                handoff.cancel()
            _FORCE_SECTION_RETRY.reset(token)

        return self.data  # pragma: no cover

    def _rule_changes(
        self, data: Mapping[str, Any], outcomes: dict[tuple[str, str], str]
    ) -> dict[str, list[dict[str, Any]]]:
        """
        Diff the rule sections against their last authoritative snapshot.

        Runs on the data a refresh is about to commit. A bug in the audit
        must never fail the refresh that every rule switch depends on, so any
        error is logged and the previous change list is kept.
        """
        try:
            return self._rule_audit.process(data, outcomes)
        except Exception:
            _LOGGER.exception("Config coordinator: rule change detection failed")
            previous: dict[str, list[dict[str, Any]]] = self.data.get(
                "rule_changes", {}
            )
            return previous

    async def async_refresh_vouchers(self, site_id: str) -> None:
        """Re-fetch one site's voucher inventory without full config refresh."""
        if site_id not in self.data.get("sites", {}):
            return
        v_seq = self._next_voucher_request_seq(site_id)
        failed: set[tuple[str, str]] = set()
        with self.section_retry_bypass():
            inventory = await async_fetch_site_vouchers(
                self, site_id, failed, voucher_seq=v_seq
            )
        if v_seq >= self._voucher_site_committed_seq.get(site_id, 0):
            self._voucher_site_committed_seq[site_id] = v_seq
            vouchers = {**self.data.get("vouchers", {}), site_id: inventory}
            self.data = {
                **self.data,
                "vouchers": vouchers,
                "latest_vouchers": refreshed_latest_vouchers(
                    self.data.get("latest_vouchers", {}), vouchers, (site_id,)
                ),
            }
            self._failed_sections.discard(("vouchers", site_id))
            self._failed_sections |= failed
            self._sync_section_repair_issue()
            self.async_update_listeners()

    def get_voucher_settings(self, site_id: str) -> VoucherSettings:
        """Return a site's settings for the next voucher, the defaults at first."""
        return self._voucher_settings.setdefault(site_id, VoucherSettings())

    def set_voucher_setting(self, site_id: str, field: str, value: float) -> None:
        """
        Replace a site's voucher settings with one field changed.

        The settings are kept in Home Assistant only and are read when a
        voucher is generated, so listeners are not notified; the number
        entity that set the value writes its own state.
        """
        # Any: the field picks the type; cast_input already rounds an
        # integer field to an int.
        changes: dict[str, Any] = {field: value}
        self._voucher_settings[site_id] = replace(
            self.get_voucher_settings(site_id), **changes
        )

    def _publish_latest_voucher(
        self, site_id: str, record: dict[str, Any] | None
    ) -> None:
        """
        Publish a site's latest voucher copy-on-write, or drop it for None.

        Listeners are notified by the targeted voucher refresh that follows.
        """
        latest = dict(self.data.get("latest_vouchers", {}))
        if record is None:
            latest.pop(site_id, None)
        else:
            latest[site_id] = record
            latest = refreshed_latest_vouchers(
                latest, self.data.get("vouchers", {}), (site_id,)
            )
        self.data = {**self.data, "latest_vouchers": latest}

    async def async_generate_voucher(
        self,
        site_id: str,
        *,
        name: str,
        time_limit_minutes: int,
        count: int = 1,
        tx_rate_limit_kbps: int | None = None,
        rx_rate_limit_kbps: int | None = None,
        data_usage_limit_mbytes: int | None = None,
        authorized_guest_limit: int | None = None,
    ) -> list[Voucher]:
        """Generate voucher(s) for a site and publish the last one as latest."""
        kwargs: dict[str, Any] = {
            "name": name,
            "time_limit_minutes": time_limit_minutes,
            "count": count,
        }
        if tx_rate_limit_kbps is not None:
            kwargs["tx_rate_limit_kbps"] = tx_rate_limit_kbps
        if rx_rate_limit_kbps is not None:
            kwargs["rx_rate_limit_kbps"] = rx_rate_limit_kbps
        if data_usage_limit_mbytes is not None:
            kwargs["data_usage_limit_mbytes"] = data_usage_limit_mbytes
        if authorized_guest_limit is not None:
            kwargs["authorized_guest_limit"] = authorized_guest_limit
        created = await async_execute_command(
            CommandFailure(
                translation_key="command_failed",
                message=f"Unable to generate voucher in site {site_id}",
            ),
            self.network_client.vouchers.create,
            site_id,
            **kwargs,
        )
        vouchers = list(created) if isinstance(created, list) else []
        record = voucher_to_record(vouchers[-1]) if vouchers else None
        if record is not None:
            self._publish_latest_voucher(site_id, record)
        await self._async_refresh_vouchers_after_change(site_id)
        return vouchers

    async def async_delete_voucher(self, site_id: str, voucher_id: str) -> None:
        """Delete a voucher, and drop it as the site's latest voucher."""
        await async_execute_command(
            CommandFailure(
                translation_key="command_failed",
                message=f"Unable to delete voucher {voucher_id}",
            ),
            self.network_client.vouchers.delete,
            site_id,
            voucher_id,
        )
        latest = self.data.get("latest_vouchers", {}).get(site_id)
        if latest is not None and latest.get("id") == voucher_id:
            self._publish_latest_voucher(site_id, None)
        await self._async_refresh_vouchers_after_change(site_id)

    async def _async_refresh_vouchers_after_change(self, site_id: str) -> None:
        """Refresh a site's vouchers after a change; never fail the change."""
        try:
            await self.async_refresh_vouchers(site_id)
        except UniFiAuthenticationError:
            self.config_entry.async_start_reauth(self.hass)
        except (UniFiError, RuntimeError) as err:
            _LOGGER.warning(
                "Unable to refresh the vouchers of site %s after a change: %s",
                site_id,
                err,
            )
        self.async_update_listeners()

    def get_site(self, site_id: str) -> dict[str, Any] | None:
        """Get site data by site ID."""
        sites = self.data.get("sites", {})
        result = sites.get(site_id)
        return result if isinstance(result, dict) else None

    @property
    def legacy_site_names(self) -> Mapping[str, str]:
        """
        Return the published integration site ID -> classic site name mapping.

        The device coordinator reads it on each poll for legacy telemetry
        instead of looking the classic sites up itself (ADR-010).
        """
        mapping: Mapping[str, str] = self.data.get("legacy_site_names", {})
        return mapping

    def resolve_legacy_site_name(self, site_id: str, *, verified_only: bool) -> str:
        """
        Return the classic site name for an integration site ID.

        The single legacy site-name rule (ADR-010), in a fixed order: the
        site's verified ``internalReference``, then (unless ``verified_only``)
        the published ``legacy_site_names`` mapping, then a translated
        ``legacy_site_not_found`` error. It never guesses ``"default"``; a
        real ``"default"`` from either source is returned as is.

        ``verified_only`` is for writes that must not land on a fuzzy match,
        such as the rule families, historical clients and batch forget.
        """
        site_name = verified_legacy_site_name(self.get_site(site_id))
        if site_name is None and not verified_only:
            mapped = self.data.get("legacy_site_names", {}).get(site_id)
            if isinstance(mapped, str) and mapped.strip():
                site_name = mapped
        if site_name is None:
            msg = f"No verified classic site name found for site {site_id}"
            raise HomeAssistantError(
                msg,
                translation_domain=DOMAIN,
                translation_key="legacy_site_not_found",
                translation_placeholders={"site_id": site_id},
            )
        return site_name

    async def async_resolve_legacy_site_name(
        self, site_id: str, *, verified_only: bool
    ) -> str:
        """
        Return the classic site name for a write, remapping once if needed.

        ``resolve_legacy_site_name`` with one recovery step for mapped
        writes: when it fails while the published mapping is flagged as
        failed or lacks the site (for example after a failed lookup in the
        first refresh), the legacy mapping alone is looked up again and the
        resolution retried, so the write does not wait for the next config
        poll. Verified-only writes never read the mapping, so they never
        remap.
        """
        try:
            return self.resolve_legacy_site_name(site_id, verified_only=verified_only)
        except HomeAssistantError:
            if (
                verified_only
                or site_id not in self.data.get("sites", {})
                or not (
                    self.data.get("legacy_mapping_failed")
                    or site_id not in self.data.get("legacy_site_names", {})
                )
            ):
                raise
        await self._async_remap_legacy_sites()
        return self.resolve_legacy_site_name(site_id, verified_only=verified_only)

    async def _async_remap_legacy_sites(self) -> None:
        """
        Look up and publish the legacy site mapping outside the config poll.

        Concurrent callers share one lookup: they queue on the lock and find
        the attempt already made. At most one lookup runs per
        ``LEGACY_REMAP_COOLDOWN`` seconds, so a classic API that is down is
        not asked again on every write. A failed lookup leaves the published
        mapping as it is. The mapping is no entity state, so listeners are
        not notified.
        """
        async with self._legacy_remap_lock:
            now = time.monotonic()
            if (
                self._legacy_remap_at is not None
                and now - self._legacy_remap_at < LEGACY_REMAP_COOLDOWN
            ):
                return
            self._legacy_remap_at = now
            try:
                async with self.network_read_semaphore:
                    legacy_sites = await self.network_client.sites.get_legacy_all()
            except UniFiError as err:
                _LOGGER.debug(
                    "Config coordinator: On-demand legacy site lookup failed: %s",
                    type(err).__name__,
                )
                return
            self.data = {
                **self.data,
                "legacy_site_names": self._map_legacy_site_names(
                    self.data.get("sites", {}), legacy_sites
                ),
                "legacy_mapping_failed": False,
            }

    async def async_set_firewall_rule_enabled(
        self,
        site_id: str,
        rule_id: str,
        *,
        enabled: bool,
    ) -> None:
        """Enable or disable a firewall rule."""
        await async_execute_command(
            CommandFailure(
                translation_key="command_failed",
                message=f"Unable to update firewall rule {rule_id}",
            ),
            self.network_client.firewall.update_rule,
            site_id,
            rule_id,
            enabled=enabled,
        )
        await self._async_after_rule_write(
            "firewall_rules", site_id, rule_id, enabled=enabled
        )

    async def async_set_policy_based_route_enabled(
        self,
        site_id: str,
        route_id: str,
        *,
        enabled: bool,
    ) -> None:
        """Enable or disable a policy-based route (traffic route)."""
        site_name = await self.async_resolve_legacy_site_name(
            site_id, verified_only=False
        )
        await async_execute_command(
            CommandFailure(
                translation_key="command_failed",
                message=f"Unable to update policy-based route {route_id}",
            ),
            self.network_client.routes.update_route,
            site_name,
            route_id,
            enabled=enabled,
        )
        await self._async_after_rule_write(
            "policy_based_routes", site_id, route_id, enabled=enabled
        )

    async def async_set_vpn_client_enabled(
        self,
        site_id: str,
        client_id: str,
        *,
        enabled: bool,
    ) -> None:
        """Enable or disable a VPN client configuration."""
        site_name = await self.async_resolve_legacy_site_name(
            site_id, verified_only=False
        )
        await async_execute_command(
            CommandFailure(
                translation_key="command_failed",
                message=f"Unable to update VPN client {client_id}",
            ),
            self.network_client.vpn_clients.update_vpn_client,
            site_name,
            client_id,
            enabled=enabled,
        )
        await self._async_after_rule_write(
            "vpn_clients", site_id, client_id, enabled=enabled
        )

    async def async_set_port_forward_enabled(
        self, site_id: str, rule_id: str, *, enabled: bool
    ) -> None:
        """Enable or disable a port forwarding rule."""
        await self._async_set_legacy_rule_enabled(
            site_id,
            rule_id,
            enabled=enabled,
            data_key="port_forwards",
            name_field="name",
            label="port forward",
            update=self.network_client.port_forwards.update_port_forward,
            keep_message=True,
        )

    async def async_set_traffic_rule_enabled(
        self, site_id: str, rule_id: str, *, enabled: bool
    ) -> None:
        """Enable or disable a traffic rule."""
        await self._async_set_legacy_rule_enabled(
            site_id,
            rule_id,
            enabled=enabled,
            data_key="traffic_rules",
            name_field="description",
            label="traffic rule",
            update=self.network_client.traffic_rules.update_traffic_rule,
            keep_message=True,
        )

    async def async_set_nat_rule_enabled(
        self, site_id: str, rule_id: str, *, enabled: bool
    ) -> None:
        """Enable or disable a NAT rule."""
        await self._async_set_legacy_rule_enabled(
            site_id,
            rule_id,
            enabled=enabled,
            data_key="nat_rules",
            name_field="description",
            label="NAT rule",
            update=self.network_client.nat_rules.update_nat_rule,
        )

    async def async_set_static_route_enabled(
        self, site_id: str, rule_id: str, *, enabled: bool
    ) -> None:
        """Enable or disable a static route."""
        await self._async_set_legacy_rule_enabled(
            site_id,
            rule_id,
            enabled=enabled,
            data_key="static_routes",
            name_field="name",
            label="static route",
            update=self.network_client.static_routes.update_static_route,
        )

    async def _async_set_legacy_rule_enabled(
        self,
        site_id: str,
        rule_id: str,
        *,
        enabled: bool,
        data_key: str,
        name_field: str,
        label: str,
        update: Callable[..., Awaitable[Any]],
        keep_message: bool = False,
    ) -> None:
        """
        Toggle one rule of a classic or v2 rule family by full-record PUT.

        A rule that no longer exists or that the console manages gets one
        reconciliation refresh, so its switch drops out, and then raises.
        Port forwards and traffic rules keep their established English
        message (``keep_message``).
        """
        rule_data = self.data.get(data_key, {}).get(site_id, {}).get(rule_id, {})
        display_name = rule_display_name(rule_data, rule_id, name_field)
        site_name = self.resolve_legacy_site_name(site_id, verified_only=True)
        msg = f"Unable to update {label} {display_name}"
        placeholders = {"rule_type": label, "rule_name": display_name}
        args = (msg,) if keep_message else ()
        try:
            await update(site_name, rule_id, enabled=enabled)
        except (UniFiNotFoundError, UniFiRuleNotEditableError) as err:
            not_found = isinstance(err, UniFiNotFoundError)
            _LOGGER.warning(
                "%s: %s",
                msg,
                "it no longer exists on the console"
                if not_found
                else "it is managed by the console",
            )
            await self.async_refresh()
            raise HomeAssistantError(
                *args,
                translation_domain=DOMAIN,
                translation_key="network_rule_not_found"
                if not_found
                else "network_rule_console_managed",
                translation_placeholders=placeholders,
            ) from err
        except HomeAssistantError:
            raise
        except Exception as err:
            _LOGGER.exception("%s", msg)
            raise HomeAssistantError(
                *args,
                translation_domain=DOMAIN,
                translation_key="network_rule_update_failed",
                translation_placeholders=placeholders,
            ) from err
        await self._async_after_rule_write(data_key, site_id, rule_id, enabled=enabled)

    async def _async_after_rule_write(
        self, section: str, site_id: str, rule_id: str, *, enabled: bool
    ) -> None:
        """
        Publish a successful rule toggle, then reconcile it (ADR-010).

        The ``enabled`` overlay is copy-on-write: the data root, the section,
        the site map and the rule record are replaced, never mutated, so
        older snapshots keep their contents. Listeners are notified without
        ``async_set_updated_data()``. A poll that started before the write
        may briefly restore the old value until the next refresh.

        The awaited refresh that follows does not fail the write: a recorded
        failure is logged, and an authentication failure starts reauth in
        ``DataUpdateCoordinator``. When the family is still unavailable
        afterwards, one more refresh is scheduled.
        """
        section_data = self.data.get(section)
        site_rules = (
            section_data.get(site_id) if isinstance(section_data, dict) else None
        )
        record = site_rules.get(rule_id) if isinstance(site_rules, dict) else None
        if (
            isinstance(section_data, dict)
            and isinstance(site_rules, dict)
            and isinstance(record, dict)
        ):
            self.data = {
                **self.data,
                section: {
                    **section_data,
                    site_id: {**site_rules, rule_id: {**record, "enabled": enabled}},
                },
            }
            self.async_update_listeners()

        with self.section_retry_bypass():
            await self.async_refresh()
        if not self.last_update_success:
            _LOGGER.debug(
                "Config coordinator: refresh after a %s write failed: %s",
                section,
                self.last_exception,
            )
        # Some families (policy-based routes, VPN clients) report a failed
        # fetch as an empty map rather than a failed section, so the written
        # record going missing is also a reason to retry.
        refreshed = self.data.get(section)
        refreshed_site = refreshed.get(site_id) if isinstance(refreshed, dict) else None
        if not self._section_available(section, site_id) or not (
            isinstance(refreshed_site, dict) and rule_id in refreshed_site
        ):
            self._schedule_rule_refresh_retry(section, site_id)

    def _schedule_rule_refresh_retry(self, section: str, site_id: str) -> None:
        """
        Refresh once more shortly after a refresh that could not read a family.

        Without the second attempt every switch of that family in the site
        stays unavailable until the next scheduled poll, although the change
        itself was applied. A newer retry for the same family and site
        replaces a pending one, and the retry never reschedules itself.
        """
        key = (section, site_id)
        if (cancel := self._rule_refresh_retries.pop(key, None)) is not None:
            cancel()

        async def _async_retry(_now: datetime) -> None:
            self._rule_refresh_retries.pop(key, None)
            with self.section_retry_bypass():
                await self.async_refresh()

        self._rule_refresh_retries[key] = async_call_later(
            self.hass, RULE_REFRESH_RETRY_DELAY, _async_retry
        )

    async def async_update_wifi_network(
        self,
        site_id: str,
        wifi_id: str,
        *,
        enabled: bool,
    ) -> None:
        """Enable or disable a WiFi network, then request a deferred refresh."""
        await async_execute_command(
            CommandFailure(
                translation_key="command_failed",
                message=f"Unable to update WiFi network {wifi_id}",
            ),
            self.network_client.wifi.update,
            site_id,
            wifi_id,
            enabled=enabled,
        )
        self.force_section_retry()
        await self.async_request_refresh()

    async def async_authorize_guest(self, site_id: str, client_id: str) -> None:
        """Authorize guest access for a network client."""
        await async_execute_command(
            CommandFailure(
                translation_key="command_failed",
                message=f"Unable to authorize guest client {client_id}",
            ),
            self.network_client.clients.authorize_guest,
            site_id,
            client_id,
        )

    async def async_unauthorize_guest(self, site_id: str, client_id: str) -> None:
        """Remove guest authorization for a network client."""
        await async_execute_command(
            CommandFailure(
                translation_key="command_failed",
                message=f"Unable to unauthorize guest client {client_id}",
            ),
            self.network_client.clients.unauthorize_guest,
            site_id,
            client_id,
        )

    async def async_shutdown(self) -> None:
        """Cancel pending rule refresh retries, clear repair issues, then shut down."""
        for cancel in self._rule_refresh_retries.values():
            cancel()
        self._rule_refresh_retries.clear()
        self._clear_section_repair_issue()
        await super().async_shutdown()

    def _filter_selected_sites(
        self, sites: dict[str, dict[str, Any]]
    ) -> dict[str, dict[str, Any]]:
        """Narrow sites to the ones selected in options."""
        selected = self.config_entry.options.get(CONF_SITE_IDS)
        if not selected or not sites:
            return sites
        filtered = {
            site_id: site for site_id, site in sites.items() if site_id in selected
        }
        if filtered:
            self._warned_no_selected_sites = False
        elif not self._warned_no_selected_sites:
            self._warned_no_selected_sites = True
            _LOGGER.warning(
                "Config coordinator: none of the selected sites (%s) exist on "
                "the console any more; re-select sites in the integration options",
                ", ".join(selected),
            )
        return filtered

    def get_site_ids(self) -> list[str]:
        """Get all site IDs."""
        return list(self.data.get("sites", {}).keys())
