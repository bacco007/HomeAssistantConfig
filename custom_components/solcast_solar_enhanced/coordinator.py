"""DataUpdateCoordinator for Solcast Solar Enhanced."""

from __future__ import annotations

import logging
import math
import os
import statistics
import time
from collections import Counter, deque
from datetime import UTC, datetime, timedelta
from typing import TYPE_CHECKING, Any, Literal, NamedTuple

from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import STATE_OFF, STATE_ON, STATE_UNAVAILABLE, STATE_UNKNOWN
from homeassistant.core import CALLBACK_TYPE, HomeAssistant, State, callback
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import entity_registry as er, issue_registry as ir
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.event import async_track_time_change
from homeassistant.helpers.storage import Store
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from .const import (
    APPORTION_AZIMUTH_TOL,
    BASE_DOMAIN,
    BASE_GRANULAR_ALL_KEY,
    BATTERY_MODE_NET,
    CAPACITY_DC_SUSPECT_RATIO,
    CLEAR_DIFFUSE_SHARE,
    CONF_ALBEDO,
    CONF_AUTO_DAMPENING,
    CONF_AUTO_TUNING,
    CONF_AZIMUTH,
    CONF_BATTERY_CHARGE_SENSOR,
    CONF_BATTERY_ENABLED,
    CONF_BATTERY_MODE,
    CONF_BATTERY_NET_SENSOR,
    CONF_BATTERY_REVERSE_SIGN,
    CONF_BATTERY_STAT_SENSOR,
    CONF_CAPACITY_KW,
    CONF_CLIPPING_THRESHOLD,
    CONF_CLOUD_MAX_INCLUDE,
    CONF_CLOUD_THRESHOLD,
    CONF_DAMPENING_GATE,
    CONF_DB_ENABLED,
    CONF_DB_RETENTION_DAYS,
    CONF_EXPORT_LIMIT_KW,
    CONF_GENERATION_POWER_SENSOR,
    CONF_GRID_POWER_EXPORT_POSITIVE,
    CONF_GRID_POWER_SENSOR,
    CONF_GRID_VOLTAGE_SENSOR,
    CONF_INVERTER_LIMITED_SENSOR,
    CONF_INVERTER_TEMP_SENSOR,
    CONF_KT_THRESHOLD,
    CONF_LATITUDE,
    CONF_LONGITUDE,
    CONF_MPPT1_CURRENT_SENSOR,
    CONF_MPPT1_VOLTAGE_SENSOR,
    CONF_MPPT2_CURRENT_SENSOR,
    CONF_MPPT2_VOLTAGE_SENSOR,
    CONF_OPENMETEO_ENABLED,
    CONF_OWM_API_KEY,
    CONF_OWM_ENABLED,
    CONF_PV_ACTUAL_INPUT_MODE,
    CONF_PV_ACTUAL_SENSOR,
    CONF_PV_EXPORT_INPUT_MODE,
    CONF_PV_EXPORT_SENSOR,
    CONF_SITE_AUTODISCOVER,
    CONF_SITE_GROUPS,
    CONF_SITE_TOPOLOGY,
    CONF_SUNPOS_DAMPENING,
    CONF_TILT,
    CURTAILMENT_UNKNOWN,
    DAMPENING_GATE_AZIMUTH_TOL,
    DAMPENING_GATE_MIN_RECORDS,
    DAMPENING_GATE_TILT_TOL,
    DAMPENING_INTERVAL_HOURS,
    DB_RETENTION_MIN_RECOMMENDED_DAYS,
    DEFAULT_ALBEDO,
    DEFAULT_CAPACITY_KW,
    DEFAULT_CLIPPING_THRESHOLD,
    DEFAULT_CLOUD_MAX_INCLUDE,
    DEFAULT_CLOUD_THRESHOLD,
    DEFAULT_DAMPENING_GATE,
    DEFAULT_DB_ENABLED,
    DEFAULT_DB_FILENAME,
    DEFAULT_DB_RETENTION_DAYS,
    DEFAULT_EXPORT_LIMIT_KW,
    DEFAULT_KT_THRESHOLD,
    DEFAULT_OPENMETEO_ENABLED,
    DEFAULT_PV_INPUT_MODE,
    DEFAULT_SITE_AUTODISCOVER,
    DEFAULT_SITE_ID,
    DEFAULT_SUNPOS_DAMPENING,
    DOMAIN,
    ENERGY_DT_MAX_FRACTION,
    ENERGY_DT_MIN_FRACTION,
    EXPORT_PEAK_WINDOW_S,
    GATE_LOW_SUN_ELEVATION,
    HALF_HOUR_REFRESH_OFFSET_SECONDS,
    HOURLY_FACTOR_COUNT,
    ISSUE_BASE_AUTO_DAMPEN,
    ISSUE_CAPACITY_LOOKS_DC,
    ISSUE_DAMPENING_GATED_LEGACY,
    ISSUE_GRANULAR_CONFLICT,
    ISSUE_ORIENTATION_DIVERGED,
    ISSUE_OWM_REQUIRED,
    ISSUE_SCHEMA_TOO_NEW,
    ISSUE_STEP_INPUT_SLOW,
    KT_GHI_CS_FLOOR,
    KT_ZENITH_MAX,
    MAX_MPPT_TRACKERS,
    NIGHT_ZENITH_DEG,
    OFFMPP_CURRENT_RATIO,
    OFFMPP_MIN_RUN_S,
    OFFMPP_REF_MAX_AGE_S,
    OFFMPP_VOLTAGE_RATIO,
    OPENMETEO_CATCHUP_S,
    PUSH_FACTOR_COUNT,
    SHADING_INTERVAL_HOURS,
    STEP_INPUT_CHECK_SLOTS,
    STEP_INPUT_MAX_GAP_S,
    STORAGE_VERSION,
    TUNING_INTERVAL_HOURS,
    UPDATE_INTERVAL_MINUTES,
    VMODEL_FORGET,
    VMODEL_SAVE_DELAY_S,
    GateFlag,
)
from .load_advisory import CONFIDENCE_HORIZON_HOURS, RECENT_BIAS_LOOKBACK_S, compute_confidence
from .models import (
    ConfidenceResult,
    CoordinatorData,
    DampeningResult,
    DcPairs,
    DcTelemetry,
    DiscoveredSite,
    MpptTracker,
    SiteGroup,
    SiteString,
    StoredIrradiance,
    StoreRecord,
    TuningResult,
)
from .pv_tuning import (
    clearsky_ghi,
    cos_incidence,
    normalize_epoch,
    panel_azimuth_to_internal,
    panel_azimuth_to_solcast,
    run_tuning,
    solar_position,
)
from .shading_dampening import average_slot_pairs, compute_dampening, compute_sunpos_dampening
from .shading_geometry import analyse_shading
from .slot_gate import Samples, SourceKind, counter_power, dc_power, measure_slot
from .solcast_api import OpenMeteoClient, OWMClient
from .sqlite_store import SCHEMA_KNOWN, SqliteStore
from .step_measures import StepMeasures, measure_steps
from .vmodel import SlotVoltage, VoltageModel, evaluate_slot

if TYPE_CHECKING:
    from collections.abc import Iterable, Mapping

    from homeassistant.config_entries import ConfigEntry

_LOGGER = logging.getLogger(__name__)


class _SlotReductions(NamedTuple):
    """One slot's reductions of the batched recorder samples, built in the executor."""

    pv_export_max: float
    total_dc: tuple[float, float, float, float]
    site_dc: dict[str, tuple[float, float, float, float]]
    total_vmed: tuple[float, float]
    site_vmed: dict[str, tuple[float, float]]
    total_imed: tuple[float, float]
    site_imed: dict[str, tuple[float, float]]


def _worst_inverter(results: list[SlotVoltage]) -> SlotVoltage:
    """Combine each inverter's voltage-model result for the property row.

    Like ``dc_offmpp_min``, the worst inverter stands for the property, so limiting
    on any one shows. Only inverters whose model was ready count; the row is unknown
    until at least one is.
    """
    ready = [r for r in results if r["ready"]]
    if not ready:
        return {"vexcess_s": -1.0, "vratio_p50": -1.0, "vratio_p90": -1.0, "ready": False}
    return {
        "vexcess_s": max(r["vexcess_s"] for r in ready),
        "vratio_p50": max(r["vratio_p50"] for r in ready),
        "vratio_p90": max(r["vratio_p90"] for r in ready),
        "ready": True,
    }


# The coordinator is carried on the entry itself (``entry.runtime_data``) rather
# than in ``hass.data``; this alias is what makes that access typed at every use
# site. Lazily evaluated (PEP 695), so the TYPE_CHECKING-only ConfigEntry import
# above is enough.
type SolcastEnhancedConfigEntry = ConfigEntry[SolcastEnhancedCoordinator]


def _azimuth_spread(azimuths: list[float]) -> float:
    """Largest shortest-arc difference (degrees) between any pair of azimuths.

    Wrap-aware, so 350° and 10° read as 20° apart, not 340°.
    """
    spread = 0.0
    for i in range(len(azimuths)):
        for j in range(i + 1, len(azimuths)):
            d = abs(azimuths[i] - azimuths[j]) % 360.0
            spread = max(spread, min(d, 360.0 - d))
    return spread


def _as_entity_list(value: Any) -> list[str]:
    """Normalise a stored entity field to a list of entity ids.

    Accepts a list (the multi-entity form), a bare string (the single-entity form
    kept by entries written before multi-entity support) or ``None``.
    """
    if not value:
        return []
    if isinstance(value, str):
        return [value]
    return [e for e in value if e]


def _site_groups(opts: Mapping[str, Any]) -> list[SiteGroup]:
    """The configured measurement groups (``CONF_SITE_GROUPS``), typed for the readers."""
    groups: list[SiteGroup] = opts.get(CONF_SITE_GROUPS) or []
    return groups


def is_empty_night_slot(zenith: float, values: Iterable[float]) -> bool:
    """Whether a slot has nothing worth storing: the sun is down and every value is zero.

    Every estimator query requires ``pv_actual > 0``, so such a row is never read,
    and night slots are over half of all rows. Any non-zero value keeps the slot:
    twilight generation, overnight battery export or charge, and a forecast that
    starts before the sun clears the horizon.

    Args:
        zenith: Solar zenith at the slot midpoint, in degrees.
        values: The slot's measured and forecast values, property-wide and per site.

    Returns:
        True when the slot should not be written.
    """
    return zenith >= NIGHT_ZENITH_DEG and all(v <= 0 for v in values)


def _is_number(value: str) -> bool:
    """Whether a state string is a reading, not ``unavailable``, ``unknown`` or empty."""
    try:
        float(value)
    except (TypeError, ValueError):
        return False
    return True


def _sum_series(series: list[list[tuple[float, float]]]) -> list[tuple[float, float]]:
    """Several held-value series summed on their merged timeline (from when all have a value)."""
    times = sorted({t for s in series for t, _ in s})
    idx = [0] * len(series)
    current: list[float | None] = [None] * len(series)
    out: list[tuple[float, float]] = []
    for t in times:
        for n, s in enumerate(series):
            while idx[n] < len(s) and s[idx[n]][0] <= t:
                current[n] = s[idx[n]][1]
                idx[n] += 1
        if all(v is not None for v in current):
            out.append((t, sum(v for v in current if v is not None)))
    return out


def base_integration_available(hass: HomeAssistant) -> bool:
    """True when the base Solcast integration is present and running.

    Base 4.6.0 dropped ``hass.data[BASE_DOMAIN]`` entirely in favour of
    ``entry.runtime_data``, so probing ``hass.data`` alone reports a perfectly
    healthy install as missing (issue #64). A loaded config entry is the reliable
    signal, with the ``hass.data`` probe kept as the fallback for older bases.

    Deliberately *not* used here: ``hass.services.has_service(BASE_DOMAIN, ...)``.
    The base registers stub actions in ``async_setup`` that only raise "integration
    not loaded", so its services exist even when nothing is running.
    """
    for entry in hass.config_entries.async_entries(BASE_DOMAIN):
        if entry.state is ConfigEntryState.LOADED or getattr(entry, "runtime_data", None) is not None:
            return True
    return hass.data.get(BASE_DOMAIN) is not None


def _is_base_rooftop(registry: er.EntityRegistry, entity_id: str) -> bool:
    """Whether ``entity_id`` belongs to the base integration.

    The base's ``RooftopSensor`` has never set ``has_entity_name``, so its entity id
    is whatever Home Assistant derived at creation time: ``sensor.<site>`` on cores
    before 2026.4, and the device-prefixed ``sensor.solcast_pv_forecast_<site>`` on
    later ones. Ids persist in the registry, so a base installed on an older core
    keeps the unprefixed form forever — matching on the ``solcast`` substring dropped
    every one of those rooftops and left the sites step silently skipped. The entity
    registry's ``platform`` is the authoritative owner, independent of naming; the
    substring is kept only for states with no registry entry at all.
    """
    reg_entry = registry.async_get(entity_id)
    if reg_entry is not None:
        return reg_entry.platform == BASE_DOMAIN
    return "solcast" in entity_id


def discover_sites(hass: HomeAssistant) -> list[DiscoveredSite]:
    """Discover Solcast sites from the base integration's RooftopSensors.

    Each site sensor exposes ``resource_id`` plus orientation/capacity attributes.
    Rooftops are identified by their entity-registry platform, never by entity id
    (see :func:`_is_base_rooftop`). Returns a list of normalised site dicts; empty
    if none found. Shared by the coordinator and the config flow.
    """
    sites: list[DiscoveredSite] = []
    try:
        registry = er.async_get(hass)
        for state in hass.states.async_all("sensor"):
            attrs = state.attributes
            resource_id = attrs.get("resource_id")
            if not resource_id or not _is_base_rooftop(registry, state.entity_id):
                continue

            def _f(key: str, attrs: Mapping[str, Any] = attrs) -> float:
                try:
                    return float(attrs.get(key, 0) or 0)
                except (ValueError, TypeError):
                    return 0.0

            sites.append(
                {
                    "resource_id": str(resource_id),
                    "name": attrs.get("name") or state.name,
                    "capacity": _f("capacity"),
                    "capacity_dc": _f("capacity_dc"),
                    "tilt": _f("tilt"),
                    "azimuth": _f("azimuth"),
                    "compass_degrees": _f("compass_degrees"),
                    "entity_id": state.entity_id,
                }
            )
    except Exception as exc:  # noqa: BLE001
        _LOGGER.debug("Site discovery failed: %s", exc)
    return sites


# Which of a tracker's two sensors a median is read from.
type _SensorRole = Literal["voltage_sensor", "current_sensor"]


def _estimator_attributes(sunpos_enabled: bool, table: list[DampeningResult]) -> dict[str, Any]:
    """Say which dampening estimator built a slot table, and how much of it.

    With the sun-position estimator on, a slot the history does not cover yet falls
    back to the standard estimate, so ``sun_position_slots`` is how many of the
    daytime slots it actually drove.
    """
    attrs: dict[str, Any] = {"estimator": "sun_position" if sunpos_enabled else "standard"}
    if sunpos_enabled:
        attrs["sun_position_slots"] = sum(1 for s in table if s.get("source") == "sun_position")
    return attrs


class SolcastEnhancedCoordinator(DataUpdateCoordinator[CoordinatorData]):
    """Coordinator that orchestrates all enhanced features."""

    def __init__(self, hass: HomeAssistant, entry: SolcastEnhancedConfigEntry) -> None:
        """Initialise the coordinator (refreshes are wall-clock driven, not interval)."""
        # No free-running interval: refreshes are driven by a wall-clock listener
        # (see async_setup) so each cycle fires on the :00/:30 half-hour grid
        # rather than drifting from HA's boot time. This keeps the energy-counter
        # measurement window aligned with Solcast's half-hour slots.
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name="solcast_solar_enhanced",
            update_interval=None,
        )
        self._entry = entry
        self._opts = {**entry.data, **entry.options}

        self._db: SqliteStore | None = None
        self._owm: OWMClient | None = None
        self._openmeteo: OpenMeteoClient | None = None
        # Latest plane-of-array irradiance components (GHI/DNI/DHI), stored with
        # each DB row to feed transposition-based tuning. None until first fetch /
        # when Open-Meteo is disabled or unreachable.
        self._irradiance: dict[str, float | None] = {"ghi": None, "dni": None, "dhi": None}

        # Weather defaults to *unknown* (None), not 0. Without OWM there is no
        # cloud data; a 0 here would read as perfectly clear sky and be trusted by
        # the tuning/dampening clear-sky filters. None is fail-safe: the sensors
        # show "unavailable" and the stored record is excluded (see the DB-write
        # coercion below and the OWM-required repair issue in async_setup).
        self._weather: dict[str, Any] = {"temp": None, "clouds": None, "description": "unavailable"}
        self._tuning_result: TuningResult | None = None
        self._site_tuning_results: dict[str, TuningResult] = {}
        # Geometric shading advisory (read-only — never pushed to the base).
        self._shading_result: dict[str, Any] | None = None
        self._site_shading_results: dict[str, dict[str, Any]] = {}
        self._dampening_table: list[DampeningResult] = []
        # Recent (epoch, pv_actual, pv_estimate) daylight slots driving the
        # short-horizon forecast-confidence advisory (item 3). Bounded; older than
        # the lookback window is ignored at compute time.
        self._recent_bias: deque[tuple[int, float, float]] = deque(maxlen=16)
        self._confidence: ConfidenceResult = compute_confidence([])
        # Per-site visibility state (multi-site): each configured array's retained
        # dampening curve and its own recent-bias confidence, surfaced on per-site
        # sensors. Keyed by Solcast resource_id.
        self._site_dampening_tables: dict[str, list[DampeningResult]] = {}
        self._site_recent_bias: dict[str, deque[tuple[int, float, float]]] = {}
        self._site_confidence: dict[str, ConfidenceResult] = {}
        # Latest measured generation per array (avg kW over the just-completed
        # half-hour) plus its forecast, surfaced on a per-site PV Power sensor.
        # Keyed by Solcast resource_id; empty until a multi-site cycle runs.
        self._site_output: dict[str, dict[str, float]] = {}
        self._last_dampening_ts: float = 0.0
        self._last_tuning_ts: float = 0.0
        self._last_shading_ts: float = 0.0
        self._last_prune_ts: float = 0.0
        self._db_record_count: int = 0
        # Freshness/coverage diagnostics surfaced on the Database Records sensor.
        self._db_latest_period_end: str | None = None
        self._db_sites: list[str] = []
        self._base_status: str = "not_detected"
        # Cached entity_id of the base integration's forecast-today sensor. The
        # base names its sensors via translation, so the English object_id is
        # wrong on non-English installs (issue #41); this is resolved by the
        # untranslated ``detailedForecast`` attribute instead. Re-resolved if the
        # cached entity disappears.
        self._base_forecast_entity_id: str | None = None
        # The last dampening run found the base's automatic dampening on and pushed nothing.
        self._base_auto_dampen_blocked: bool = False
        # Latest captured per-MPPT DC telemetry (Phase 2), surfaced on a diagnostic
        # sensor so users can confirm their string sensors are wired and data is
        # landing. None until a cycle with DC sensors configured runs.
        self._dc_telemetry: DcTelemetry | None = None
        # Per-tracker off-MPP reference: entity_id -> (median over the last healthy
        # slot, that slot's period-end epoch). In memory only, so after a restart
        # the slot's own median serves until the next healthy slot.
        self._offmpp_ref: dict[str, tuple[float, float]] = {}
        # What the latest '_total' row captured for inverter-side curtailment, for
        # the diagnostics download. Empty until a cycle with the store enabled runs.
        self._curtailment_capture: dict[str, Any] = {}
        # True while a tuned orientation diverges materially from the configured
        # (Solcast) one. Advisory only — dampening is still pushed; this drives the
        # warning and the repair issue. Per-site aware: set if *any* target diverges
        # this cycle. Surfaced on the Dampening sensor.
        self._orientation_advisory: bool = False
        # Which dampening estimator the last cycle ran (CONF_SUNPOS_DAMPENING).
        self._sunpos_enabled: bool = False
        # Which targets the last cycle actually pushed, and which of those have a
        # diverged orientation. A target is DEFAULT_SITE_ID for the property-wide
        # curve (however many base sites it went to) or a resource_id for a per-site
        # push. Needed by the current-hour dampening sensors, which report what the
        # base is really applying — hence also the factor count each target was
        # last pushed at, since an hourly push applies the mean of two slots.
        self._dampening_pushed: set[str] = set()
        self._pushed_factor_count: dict[str, int] = {}
        self._orientation_advisory_targets: set[str] = set()

        # Discovered Solcast sites (multiple arrays on one property), each:
        # {resource_id, name, capacity, capacity_dc, tilt, azimuth, entity_id}.
        self._sites: list[DiscoveredSite] = []

        # Energy-counter baselines: {key: {"value": kwh, "epoch": int}}.
        # Persisted across restarts so energy-delta readings survive a reload.
        self._store: Store[dict[str, Any]] = Store(hass, STORAGE_VERSION, f"{DOMAIN}_{entry.entry_id}_energy_baseline")
        self._energy_baselines: dict[str, Any] = {}
        self._baselines_dirty: bool = False

        # Learned per-tracker MPP voltage (vmodel.py), persisted so a restart keeps
        # the training, plus the newest slot's gate measures for diagnostics.
        self._vmodel_store: Store[dict[str, Any]] = Store(hass, STORAGE_VERSION, f"{DOMAIN}_{entry.entry_id}_vmodel")
        self._vmodel = VoltageModel()
        self._vmodel_last_decay = 0
        self._gate_latest: dict[str, Any] = {}
        # Median sample gap per step input over recent daylight slots, for the
        # "updates too slowly" repair issue (``_check_step_inputs``).
        self._step_input_gaps: dict[str, deque[float]] = {}

        # Unsubscribe handle for the half-hour wall-clock refresh listener.
        self._unsub_timer: CALLBACK_TYPE | None = None

    # ------------------------------------------------------------------
    # Setup / teardown
    # ------------------------------------------------------------------

    async def async_setup(self) -> None:
        """Initialise DB and OWM connections."""
        opts = self._opts

        # Restore energy-counter baselines from disk (if any).
        try:
            stored = await self._store.async_load()
            if isinstance(stored, dict):
                self._energy_baselines = stored
        except Exception as exc:  # noqa: BLE001
            _LOGGER.debug("Could not load energy baselines: %s", exc)
        try:
            stored_model = await self._vmodel_store.async_load()
            if isinstance(stored_model, dict):
                self._vmodel = VoltageModel.from_dict(stored_model.get("model"))
                self._vmodel_last_decay = int(stored_model.get("last_decay", 0) or 0)
        except Exception as exc:  # noqa: BLE001
            _LOGGER.debug("Could not load the voltage model: %s", exc)

        if opts.get(CONF_DB_ENABLED, DEFAULT_DB_ENABLED):
            self._db = SqliteStore(self.hass, self.hass.config.path(DEFAULT_DB_FILENAME))
            ok = await self._db.async_connect()
            if not ok:
                _LOGGER.warning("DB connection failed — DB features disabled for this session")
                self._db = None
            else:
                # One-time, silent repair of azimuth values written before the
                # hour-angle wrap fix; gated by PRAGMA user_version so it runs once.
                await self._db.async_migrate(
                    float(opts.get(CONF_LATITUDE, -37.9)),
                    float(opts.get(CONF_LONGITUDE, 145.0)),
                )
        self._check_schema_not_newer()

        if opts.get(CONF_OWM_ENABLED) and opts.get(CONF_OWM_API_KEY):
            self._owm = OWMClient(
                api_key=opts[CONF_OWM_API_KEY],
                latitude=float(opts.get(CONF_LATITUDE, -37.9)),
                longitude=float(opts.get(CONF_LONGITUDE, 145.0)),
                session=async_get_clientsession(self.hass),
            )

        # Open-Meteo irradiance collection (keyless, additive). Stores GHI/DNI/DHI
        # alongside each row for transposition-based tuning; does not yet replace
        # OWM as the cloud source, so it raises no repair issue of its own.
        if opts.get(CONF_OPENMETEO_ENABLED, DEFAULT_OPENMETEO_ENABLED):
            self._openmeteo = OpenMeteoClient(
                latitude=float(opts.get(CONF_LATITUDE, -37.9)),
                longitude=float(opts.get(CONF_LONGITUDE, 145.0)),
                session=async_get_clientsession(self.hass),
            )

        # Surface a repair issue when the cloud-driven features are enabled but NO
        # weather source is available — neither Open-Meteo nor OWM. Open-Meteo is
        # keyless and on by default, so this normally never fires; it only triggers
        # if the user has disabled Open-Meteo and not configured OWM. Without a
        # cloud source every record's cover is unknown (excluded) and
        # tuning/dampening stay inert — fail loud, not silent. Re-evaluated on every
        # reload, so enabling either source clears the issue.
        if (
            not self._owm
            and not self._openmeteo
            and (opts.get(CONF_AUTO_TUNING, True) or opts.get(CONF_AUTO_DAMPENING, True))
        ):
            ir.async_create_issue(
                self.hass,
                DOMAIN,
                ISSUE_OWM_REQUIRED,
                is_fixable=False,
                severity=ir.IssueSeverity.WARNING,
                translation_key=ISSUE_OWM_REQUIRED,
            )
        else:
            ir.async_delete_issue(self.hass, DOMAIN, ISSUE_OWM_REQUIRED)

        # Drive refreshes from the wall clock at :00/:30 + a small offset, so the
        # measurement window aligns to Solcast's half-hour grid instead of drifting
        # from HA's boot time. The offset lets boundary energy-counter states post
        # before we read the delta (counters update on their own cadence).
        self._unsub_timer = async_track_time_change(
            self.hass,
            self._handle_timed_refresh,
            minute=(0, 30),
            second=HALF_HOUR_REFRESH_OFFSET_SECONDS,
        )

    @callback
    def _handle_timed_refresh(self, now: datetime) -> None:
        """Wall-clock-aligned refresh trigger (fires at :00/:30 each hour)."""
        self.hass.async_create_task(self.async_request_refresh())

    async def async_teardown(self) -> None:
        """Close DB pool and cancel the refresh timer."""
        if self._unsub_timer is not None:
            self._unsub_timer()
            self._unsub_timer = None
        if self._db:
            await self._db.async_close()
            self._db = None
        # Clear repair issues on unload (a reload re-creates them if still
        # applicable via async_setup / the next dampening run).
        ir.async_delete_issue(self.hass, DOMAIN, ISSUE_OWM_REQUIRED)
        ir.async_delete_issue(self.hass, DOMAIN, ISSUE_ORIENTATION_DIVERGED)
        # Retire the pre-1.10.0b8 'dampening gated' issue if one is still open.
        ir.async_delete_issue(self.hass, DOMAIN, ISSUE_DAMPENING_GATED_LEGACY)
        ir.async_delete_issue(self.hass, DOMAIN, ISSUE_GRANULAR_CONFLICT)
        ir.async_delete_issue(self.hass, DOMAIN, ISSUE_BASE_AUTO_DAMPEN)
        ir.async_delete_issue(self.hass, DOMAIN, ISSUE_CAPACITY_LOOKS_DC)
        ir.async_delete_issue(self.hass, DOMAIN, ISSUE_SCHEMA_TOO_NEW)

    def _store_too_new(self) -> bool:
        """Whether the database was written by a newer release (opened read-only)."""
        return bool(self._db is not None and getattr(self._db, "newer_schema", False))

    def _check_schema_not_newer(self) -> None:
        """Raise or clear the repair issue for a database written by a newer release."""
        if not self._store_too_new():
            ir.async_delete_issue(self.hass, DOMAIN, ISSUE_SCHEMA_TOO_NEW)
            return
        assert self._db is not None  # Narrowed by _store_too_new.
        ir.async_create_issue(
            self.hass,
            DOMAIN,
            ISSUE_SCHEMA_TOO_NEW,
            is_fixable=False,
            severity=ir.IssueSeverity.ERROR,
            translation_key=ISSUE_SCHEMA_TOO_NEW,
            translation_placeholders={"found": str(self._db.schema_version), "known": str(SCHEMA_KNOWN)},
        )

    # ------------------------------------------------------------------
    # Main update
    # ------------------------------------------------------------------

    async def _async_update_data(self) -> CoordinatorData:
        try:
            return await self._do_update()
        except Exception as exc:
            raise UpdateFailed(f"Update failed: {exc}") from exc

    async def _do_update(self) -> CoordinatorData:
        opts = self._opts = {**self._entry.data, **self._entry.options}
        now_epoch = normalize_epoch(time.time())
        # Slot timestamp for the stored row, snapped to the nearest :00/:30
        # boundary so rows align to Solcast's half-hour grid and the
        # (period_end_epoch, site) unique key coalesces repeated writes within one
        # slot. Real wall-clock ``now_epoch`` is still used for energy-counter
        # delta timing and the tuning/dampening interval timers.
        period_epoch = self._snap_to_half_hour(now_epoch)
        # A refresh in the second half of a slot (a restart, a reload, a manual
        # refresh) snaps forward to a slot that has not finished. The store keeps
        # the first row it gets for a slot, so writing now would lock in a partial
        # reading and discard the complete one due at the boundary.
        slot_complete = period_epoch <= now_epoch

        # Detect base integration. Note the two distinct probes: availability is a
        # config-entry question (see ``base_integration_available``), while the
        # legacy in-memory forecast dict only ever lived in ``hass.data``.
        base_coord = self._get_base_coordinator()
        new_status = "connected" if self._base_integration_available() else "not_detected"
        if new_status != self._base_status:
            _LOGGER.debug("Base integration status: %s -> %s", self._base_status, new_status)
        self._base_status = new_status

        # Discover Solcast sites (multiple arrays on one property).
        if opts.get(CONF_SITE_AUTODISCOVER, DEFAULT_SITE_AUTODISCOVER):
            self._sites = self._discover_sites()

        # Read PV sensors. Supports both averaged-power sensors and cumulative
        # energy counters (delta over the actual elapsed interval → average kW).
        pv_actual, pv_actual_start = self._read_pv_value(
            opts.get(CONF_PV_ACTUAL_SENSOR, ""),
            opts.get(CONF_PV_ACTUAL_INPUT_MODE, DEFAULT_PV_INPUT_MODE),
            "pv_actual",
            now_epoch,
        )
        pv_export, _ = self._read_pv_value(
            opts.get(CONF_PV_EXPORT_SENSOR, ""),
            opts.get(CONF_PV_EXPORT_INPUT_MODE, DEFAULT_PV_INPUT_MODE),
            "pv_export",
            now_epoch,
        )
        # Per-site measured generation (multi-site). Empty unless groups are
        # configured. Reads here so energy baselines advance in one save below.
        site_actuals = self._read_site_actuals(opts, now_epoch)
        # When no whole-system generation sensor is configured (e.g. a pure
        # microinverter setup with only per-array sensors), derive the property
        # total by summing the per-site measured generation, so the aggregate
        # '_total' row — which drives aggregate tuning and dampening — is not left
        # at zero. A configured page-1 sensor always takes precedence.
        if not opts.get(CONF_PV_ACTUAL_SENSOR) and site_actuals:
            pv_actual, summed_start = self._sum_site_actuals(site_actuals)
            if summed_start:
                pv_actual_start = summed_start
        # Before the save: a charge-energy counter sets its baseline here too.
        battery_charge = self._read_battery(opts, now_epoch)
        if self._baselines_dirty:
            await self._save_baselines()

        await self._fetch_weather_sources(period_epoch)

        # Solar position at the interval *midpoint* (period_end − 15 min), the
        # representative sun position for a value averaged across the half-hour —
        # matched geometrically against the dampening slots, which also use their
        # midpoint.
        lat = float(opts.get(CONF_LATITUDE, -37.9))
        lon = float(opts.get(CONF_LONGITUDE, 145.0))
        az, zen = solar_position(period_epoch - 900, lat, lon)

        # Forecast data from base integration. forecast_now/today drive the
        # sensors; the in-memory pv_estimate keys are only a fallback for the DB
        # row (see below) since newer base versions don't expose them.
        forecast_now, forecast_today, pv_estimate, pv_est10, pv_est90 = self._read_forecast_from_base(base_coord)

        # Persist to DB
        if self._db and opts.get(CONF_DB_ENABLED, DEFAULT_DB_ENABLED):
            period_end = datetime.fromtimestamp(period_epoch, tz=UTC).isoformat()
            start_epoch = pv_actual_start if pv_actual_start else period_epoch - 1800
            period_start = datetime.fromtimestamp(start_epoch, tz=UTC).isoformat()
            # Forecast slots are bucketed on clean half-hour boundaries, so the
            # lookup keys off the snapped slot start (period_end − 30 min), not the
            # drifting measured start used for the avg-kW math. Prefer the
            # documented property-wide detailedForecast slot; fall back to the base
            # coordinator's in-memory estimate only when the attribute is absent.
            slot_start_epoch = period_epoch - 1800

            # Phase-2 per-MPPT DC telemetry capture (off-MPP curtailment detection
            # groundwork). Aggregated over the just-completed slot from recorder
            # history — max voltage (most off-MPP) / min current (most throttled) —
            # so curtailment that happened mid-slot, not just at the boundary, is
            # caught; falls back to the instantaneous read when no history exists.
            # Up to MAX_MPPT_TRACKERS paired trackers, kept per-tracker (not
            # aggregated across trackers) for a later Vmp-band calibrator. The
            # '_total' row uses the property-wide trackers; per-site rows use their
            # own. Banked now (cannot be backfilled); nothing acts on it yet.
            dc_entities = self._collect_dc_entities(opts)
            # The export meter rides along in the same batched recorder query: its
            # interval PEAK is what tells the curtailment gates whether export ever
            # touched the limit, which the half-hour mean they have today cannot
            # (issue #86). Property-wide, so it is replicated onto the per-site rows
            # exactly as ``pv_export`` already is.
            export_entity = str(opts.get(CONF_PV_EXPORT_SENSOR, "") or "")
            # Grid voltage and inverter temperature ride the same batch: both are
            # optional curtailment inputs reduced over the slot like the DC series.
            grid_v_entity = str(opts.get(CONF_GRID_VOLTAGE_SENSOR, "") or "")
            temp_entity = str(opts.get(CONF_INVERTER_TEMP_SENSOR, "") or "")
            samples = await self._interval_samples(
                dc_entities | self._gate_entities(opts) | {e for e in (export_entity, grid_v_entity, temp_entity) if e},
                slot_start_epoch,
                period_epoch,
            )
            curtailment, site_offmpp = await self._capture_curtailment(opts, samples, slot_start_epoch, period_epoch)
            reduced = await self.hass.async_add_executor_job(self._reduce_slot_samples, opts, samples, export_entity)
            pv_export_max, total_dc, site_dc = reduced.pv_export_max, reduced.total_dc, reduced.site_dc
            total_vmed, site_vmed = reduced.total_vmed, reduced.site_vmed
            total_imed, site_imed = reduced.total_imed, reduced.site_imed
            # Surface the latest reading on the diagnostic sensor (None when no DC
            # sensors are configured, so the entity stays unavailable rather than
            # reporting a misleading 0).
            self._dc_telemetry = self._dc_telemetry_summary(total_dc, site_dc) if dc_entities else None

            t_est, t_est10, t_est90 = self._total_forecast_for_period(slot_start_epoch)
            if (t_est, t_est10, t_est90) != (0.0, 0.0, 0.0):
                pv_estimate, pv_est10, pv_est90 = t_est, t_est10, t_est90
                _LOGGER.debug("Forecast estimate from detailedForecast slot: %s", t_est)
            elif pv_estimate:
                _LOGGER.debug("Forecast estimate from base coordinator: %s", pv_estimate)
            elif zen < 90:
                # Daylight slot with no forecast from either source — the symptom
                # of an empty/unparsed detailedForecast attribute.
                _LOGGER.debug(
                    "No forecast estimate for daylight slot %s (zenith %.1f) from "
                    "either detailedForecast or base coordinator",
                    period_end,
                    zen,
                )
            # Decided once for the whole slot, so the '_total' row and the per-site
            # rows never disagree about whether a slot exists. Only the inserts (and
            # the undampened-forecast lookups that feed them) are skipped: sensors,
            # baselines and the confidence buffers below still update every cycle.
            write_rows = slot_complete and not is_empty_night_slot(
                zen,
                (
                    pv_actual,
                    pv_export,
                    pv_export_max,
                    pv_estimate,
                    pv_est90,
                    battery_charge,
                    *(kw for kw, _start in site_actuals.values()),
                ),
            )
            if not slot_complete:
                _LOGGER.debug("Slot %s is still in progress; not written", period_end)
            elif not write_rows:
                _LOGGER.debug("Night slot %s has nothing to record; not written", period_end)
            # Record-only slot gate (schema v2). Skipped with the row: nothing to judge at night.
            self._maybe_decay_vmodel(now_epoch)
            gate_prop, gate_shade = (
                await self._async_slot_gate(opts, samples, slot_start_epoch, period_epoch, zen, export_entity)
                if write_rows
                else ({}, {})
            )
            # Coerce unknown weather to the excluded sentinel for the NOT NULL
            # columns (used by both the aggregate and per-site rows below).
            temp_db, clouds_db, desc_db = self._weather_for_storage()
            record: StoreRecord = {
                "period_end": period_end,
                "period_end_epoch": period_epoch,
                "period_start": period_start,
                # Phase 1: still one aggregate row per cycle, tagged with the
                # default site. Per-site rows arrive once per-site measurement +
                # forecast mapping lands (phase 2).
                "site": DEFAULT_SITE_ID,
                "pv_actual": round(pv_actual, 4),
                "pv_export": round(pv_export, 4),
                "pv_export_max": round(pv_export_max, 4),
                "pv_estimate": round(pv_estimate, 4),
                "pv_estimate10": round(pv_est10, 4),
                "pv_estimate90": round(pv_est90, 4),
                "azimuth": round(az, 5),
                "zenith": round(zen, 5),
                "temp": temp_db,
                "clouds": clouds_db,
                "description": desc_db,
                "battery_charge": round(battery_charge, 4),
                "dc_voltage1": total_dc[0],
                "dc_current1": total_dc[1],
                "dc_voltage2": total_dc[2],
                "dc_current2": total_dc[3],
                "dc_vmed1": total_vmed[0],
                "dc_vmed2": total_vmed[1],
                "dc_imed1": total_imed[0],
                "dc_imed2": total_imed[1],
                # The forecast before our own dampening — the shading ratio's real
                # denominator (issue #50). 0 when the base can't supply it.
                "pv_estimate_undampened": round(
                    await self._fetch_undampened_estimate(DEFAULT_SITE_ID, slot_start_epoch) if write_rows else 0.0,
                    4,
                ),
                **self._irradiance_for_storage(),
                **curtailment,
                **gate_prop,
            }
            if write_rows:
                await self._db.async_insert_record(record)

            # Feed the short-horizon confidence advisory (item 3): record this
            # completed daylight slot's measured-vs-forecast pair and recompute how
            # well recent output is tracking the forecast. Daylight only (a non-zero
            # estimate); night/no-forecast slots carry no signal.
            if slot_complete and pv_estimate > 0:
                self._recent_bias.append((period_epoch, round(pv_actual, 4), round(pv_estimate, 4)))
            self._confidence = compute_confidence(
                [(a, e) for (ep, a, e) in self._recent_bias if period_epoch - ep <= RECENT_BIAS_LOOKBACK_S]
            )

            # Per-site rows (multi-site). The property-wide '_total' row above
            # remains the source for aggregate tuning/dampening; per-site rows are
            # additive and only ever read with an explicit site filter (never
            # summed), so the property-wide export is replicated here to drive each
            # site's export-limit clip exclusion. battery stays on '_total' only.
            for site_id, (site_kw, site_start) in site_actuals.items():
                s_start = site_start if site_start else period_epoch - 1800
                s_dc = site_dc.get(site_id, (0.0, 0.0, 0.0, 0.0))
                s_vmed = site_vmed.get(site_id, (0.0, 0.0))
                s_imed = site_imed.get(site_id, (0.0, 0.0))
                # Match the forecast on the snapped slot boundary (as above), while
                # period_start below keeps the real per-site measurement window.
                s_est, s_est10, s_est90 = self._site_forecast_for_period(site_id, slot_start_epoch)
                if write_rows:
                    await self._db.async_insert_record(
                        {
                            "period_end": period_end,
                            "period_end_epoch": period_epoch,
                            "period_start": datetime.fromtimestamp(s_start, tz=UTC).isoformat(),
                            "site": site_id,
                            "pv_actual": round(site_kw, 4),
                            "pv_export": round(pv_export, 4),
                            "pv_export_max": round(pv_export_max, 4),
                            "pv_estimate": round(s_est, 4),
                            "pv_estimate10": round(s_est10, 4),
                            "pv_estimate90": round(s_est90, 4),
                            "azimuth": round(az, 5),
                            "zenith": round(zen, 5),
                            "temp": temp_db,
                            "clouds": clouds_db,
                            "description": desc_db,
                            "battery_charge": 0.0,
                            "dc_voltage1": s_dc[0],
                            "dc_current1": s_dc[1],
                            "dc_voltage2": s_dc[2],
                            "dc_current2": s_dc[3],
                            "dc_vmed1": s_vmed[0],
                            "dc_vmed2": s_vmed[1],
                            "dc_imed1": s_imed[0],
                            "dc_imed2": s_imed[1],
                            "pv_estimate_undampened": round(
                                await self._fetch_undampened_estimate(site_id, slot_start_epoch), 4
                            ),
                            # Irradiance is property-wide weather: same values on every site.
                            **self._irradiance_for_storage(),
                            # Curtailment inputs are property-wide too, except the off-MPP
                            # minutes, which come from the inverter this array feeds.
                            **curtailment,
                            "dc_offmpp_min": site_offmpp.get(site_id, CURTAILMENT_UNKNOWN),
                            "shade_dip_s": gate_shade.get(site_id, CURTAILMENT_UNKNOWN),
                        }
                    )

                # Surface this array's measured generation (and its forecast) for
                # the per-site PV Power sensor.
                self._site_output[site_id] = {
                    "pv_actual": round(site_kw, 4),
                    "pv_estimate": round(s_est, 4),
                }

                # Per-site confidence advisory: track this array's measured-vs-
                # forecast bias the same way as the property total. Needs the
                # per-site forecast that apportionment now supplies.
                buf = self._site_recent_bias.setdefault(site_id, deque(maxlen=16))
                if slot_complete and s_est > 0:
                    buf.append((period_epoch, round(site_kw, 4), round(s_est, 4)))
                self._site_confidence[site_id] = compute_confidence(
                    [(a, e) for (ep, a, e) in buf if period_epoch - ep <= RECENT_BIAS_LOOKBACK_S]
                )

            self._db_record_count = await self._db.async_get_record_count()
            # Diagnostics: newest slot written (an unwritten night slot leaves it on
            # the last real row) + sites seen in the store.
            if write_rows:
                self._db_latest_period_end = period_end
            self._db_sites = await self._db.async_get_sites()

        # History retention (daily) — independent of auto-tuning, so it still
        # bounds the table when only logging is enabled.
        retention_days = int(opts.get(CONF_DB_RETENTION_DAYS, DEFAULT_DB_RETENTION_DAYS) or 0)
        if self._db and retention_days > 0 and now_epoch - self._last_prune_ts >= TUNING_INTERVAL_HOURS * 3600:
            if retention_days < DB_RETENTION_MIN_RECOMMENDED_DAYS:
                _LOGGER.warning(
                    "History retention is set to %d days — seasonal dampening uses a "
                    "cross-year window and works best with at least ~%d days of history.",
                    retention_days,
                    DB_RETENTION_MIN_RECOMMENDED_DAYS,
                )
            removed = await self._db.async_prune(retention_days)
            self._last_prune_ts = float(now_epoch)
            if removed:
                _LOGGER.info(
                    "Pruned %d record(s) older than %d days from history.",
                    removed,
                    retention_days,
                )

        # PV tuning (daily)
        if opts.get(CONF_AUTO_TUNING, True):
            elapsed_tuning = now_epoch - self._last_tuning_ts
            if elapsed_tuning >= TUNING_INTERVAL_HOURS * 3600:
                await self._run_tuning(opts)
                self._last_tuning_ts = float(now_epoch)

        # Geometric shading advisory (daily). Read-only: it never feeds the push.
        if now_epoch - self._last_shading_ts >= SHADING_INTERVAL_HOURS * 3600:
            await self._run_shading_advisory(opts)
            self._last_shading_ts = float(now_epoch)

        # Dampening (every 6 hours, or as soon as a blocked push can go through)
        if opts.get(CONF_AUTO_DAMPENING, True) and self._dampening_due(now_epoch):
            await self._run_dampening(opts, now_epoch, lat, lon)
            self._last_dampening_ts = float(now_epoch)

        # Per-cycle summary — the at-a-glance "is it working?" line. One row per
        # half-hour update when debug logging is enabled for the component.
        _LOGGER.debug(
            "Update %s: base=%s pv_actual=%.3fkW pv_export=%.3fkW est=%.3fkW "
            "clouds=%s%% battery=%.3f sites=%d db_rows=%s",
            datetime.fromtimestamp(period_epoch, tz=UTC).isoformat(),
            self._base_status,
            pv_actual,
            pv_export,
            pv_estimate,
            self._weather.get("clouds"),
            battery_charge,
            len(self._sites),
            self._db_record_count,
        )

        return {
            "pv_actual": pv_actual,
            "pv_export": pv_export,
            "battery_charge": battery_charge,
            "forecast_now": forecast_now,
            "forecast_today": forecast_today,
            "weather": self._weather,
            "tuning": self._tuning_result,
            "dampening_table": self._dampening_table,
            "orientation_diverged": self._orientation_advisory,
            "db_records": self._db_record_count,
            "db_latest_period_end": self._db_latest_period_end,
            "db_sites": self._db_sites,
            "base_status": self._base_status,
            "dc_telemetry": self._dc_telemetry,
        }

    # ------------------------------------------------------------------
    # PV Tuning
    # ------------------------------------------------------------------

    def _clearsky_gate_kwargs(self, opts: dict[str, Any]) -> dict[str, Any]:
        """Clear-sky gate kwargs for ``async_get_records_for_tuning``.

        Prefer the measured clearness index (Kt) when Open-Meteo irradiance is
        enabled; otherwise fall back to the OWM total-cloud gate.
        """
        if opts.get(CONF_OPENMETEO_ENABLED, DEFAULT_OPENMETEO_ENABLED):
            return {
                "kt_threshold": float(opts.get(CONF_KT_THRESHOLD, DEFAULT_KT_THRESHOLD)),
                "kt_zenith_max": KT_ZENITH_MAX,
                "kt_ghi_cs_floor": KT_GHI_CS_FLOOR,
            }
        return {"cloud_max": int(opts.get(CONF_CLOUD_THRESHOLD, DEFAULT_CLOUD_THRESHOLD))}

    def _tuning_cloud_threshold(self, opts: dict[str, Any]) -> int:
        """Cloud threshold passed to ``run_tuning``'s internal cloud filter.

        When the SQL Kt gate already selected clear-sky rows, the in-tuning cloud
        re-filter is redundant and would wrongly drop them when OWM is absent (then
        ``clouds`` is the 100% sentinel). A value above 100 disables it.
        """
        if opts.get(CONF_OPENMETEO_ENABLED, DEFAULT_OPENMETEO_ENABLED):
            return 101
        return int(opts.get(CONF_CLOUD_THRESHOLD, DEFAULT_CLOUD_THRESHOLD))

    async def _run_tuning(self, opts: dict[str, Any]) -> None:
        if not self._db:
            return
        # Aggregate tuning operates on the property-wide '_total' rows so it never
        # double-counts the additive per-site rows. Pull the most recent *clear-sky*
        # rows (filter in SQL before the LIMIT) so tuning fits orientation-relevant
        # data spanning all seasons, not just a recent cloudy window.
        records = await self._db.async_get_records_for_tuning(site=DEFAULT_SITE_ID, **self._clearsky_gate_kwargs(opts))
        if not records:
            _LOGGER.debug("PV tuning skipped: no usable records yet")
            return
        # Prefer the base integration's property-wide export limit; fall back to
        # the manual option when the base hasn't set one.
        export_limit = self._resolve_export_limit(opts)
        albedo = float(opts.get(CONF_ALBEDO, DEFAULT_ALBEDO))
        result = await self.hass.async_add_executor_job(
            run_tuning,
            records,
            # Inverter AC rating (Solcast's discovered `capacity`, summed across
            # sites) — the clipping ceiling is compared against AC on both sides.
            self._capacity_kw(opts),
            self._tuning_cloud_threshold(opts),
            float(opts.get(CONF_CLIPPING_THRESHOLD, DEFAULT_CLIPPING_THRESHOLD)),
            export_limit,
            # Azimuth is held fixed at the configured value (not tuned — it is
            # non-identifiable here). CONF_AZIMUTH is in the Solcast/base convention
            # (West-positive); convert to the internal solar frame the tuner uses.
            panel_azimuth_to_internal(opts.get(CONF_AZIMUTH, 0.0)),
            albedo,
        )
        if result:
            self._tuning_result = result
            _LOGGER.debug("PV tuning result: %s", result)

        # Per-site tuning (multi-site): tune each individually-measured array.
        await self._run_site_tuning(opts, export_limit)

    async def _run_site_tuning(self, opts: dict[str, Any], export_limit: float) -> None:
        """Tune tilt/azimuth per individually-measured site.

        Each configured site (single-site group, or a DC-apportioned string) is
        tuned against its own ``site``-filtered rows, seeded from the Solcast
        orientation discovered for that site. Results are keyed by resource_id and
        surfaced via ``tuning_extra['per_site']``.
        """
        groups = _site_groups(opts)
        site_ids = self._configured_site_ids(groups)
        if not self._db or not site_ids:
            return
        cloud_threshold = self._tuning_cloud_threshold(opts)
        gate_kwargs = self._clearsky_gate_kwargs(opts)
        clipping_threshold = float(opts.get(CONF_CLIPPING_THRESHOLD, DEFAULT_CLIPPING_THRESHOLD))
        by_id = {s["resource_id"]: s for s in self._sites}
        results: dict[str, TuningResult] = {}
        for site_id in site_ids:
            records = await self._db.async_get_records_for_tuning(site=site_id, **gate_kwargs)
            if not records:
                continue
            site = by_id.get(site_id, {})
            capacity = self._capacity_kw(opts, site)
            # Azimuth fixed at this site's configured orientation (not tuned).
            fixed_az = self._site_azimuth_seed(site, opts)
            albedo = float(opts.get(CONF_ALBEDO, DEFAULT_ALBEDO))
            result = await self.hass.async_add_executor_job(
                run_tuning,
                records,
                float(capacity),
                cloud_threshold,
                clipping_threshold,
                export_limit,
                float(fixed_az),
                albedo,
            )
            if result:
                result["resource_id"] = site_id
                result["name"] = site.get("name")
                results[site_id] = result
        if results:
            self._site_tuning_results = results
            _LOGGER.debug("Per-site tuning results: %s", results)

    async def _run_shading_advisory(self, opts: dict[str, Any]) -> None:
        """Fit the geometric shading sky map for the property and each configured array.

        Advisory only — the result is surfaced on sensors and in diagnostics and is
        never pushed to the base integration. See ``shading_geometry`` for why the
        single-array fit is not accurate enough below ~15 deg elevation to divide a
        forecast by.
        """
        if not self._db:
            return
        albedo = float(opts.get(CONF_ALBEDO, DEFAULT_ALBEDO))
        records = await self._db.async_get_records_for_shading(site=DEFAULT_SITE_ID)
        if records:
            result = await self.hass.async_add_executor_job(
                analyse_shading,
                records,
                float(opts.get(CONF_TILT, 20.0)),
                panel_azimuth_to_internal(opts.get(CONF_AZIMUTH, 0.0)),
                albedo,
            )
            if result:
                self._shading_result = result
                _LOGGER.debug("Shading advisory: %s", result)

        groups = _site_groups(opts)
        by_id = {s["resource_id"]: s for s in self._sites}
        results: dict[str, dict[str, Any]] = {}
        for site_id in self._configured_site_ids(groups):
            site_records = await self._db.async_get_records_for_shading(site=site_id)
            if not site_records:
                continue
            tilt, azimuth = self._site_orientation_seed(site_id, opts)
            result = await self.hass.async_add_executor_job(
                analyse_shading,
                site_records,
                tilt,
                azimuth,
                albedo,
            )
            if result:
                result["resource_id"] = site_id
                result["name"] = by_id.get(site_id, {}).get("name")
                results[site_id] = result
        if results:
            self._site_shading_results = results
            _LOGGER.debug("Per-site shading advisory: %s", results)

    @staticmethod
    def _configured_site_ids(groups: list[SiteGroup]) -> list[str]:
        """All resource_ids that are individually measured (thus tunable)."""
        ids: list[str] = []
        seen: set[str] = set()
        for group in groups:
            for s in group.get("strings") or []:
                sid: str | None = s.get("site")
                if sid and sid not in seen:
                    seen.add(sid)
                    ids.append(sid)
            sid = group.get("site")
            if sid and sid not in seen:
                seen.add(sid)
                ids.append(sid)
        return ids

    @staticmethod
    def _site_azimuth_seed(site: DiscoveredSite, opts: dict[str, Any]) -> float:
        """Panel-azimuth seed in the tuner's frame (0=N, 90=E), mapped to ±180.

        Solcast ``compass_degrees`` is already 0=N/90=E (0–360); the raw Solcast
        ``azimuth`` is north-zero/east-negative, so compass = (−azimuth) mod 360.
        """
        compass = site.get("compass_degrees")
        if not compass:
            az = site.get("azimuth")
            compass = (-float(az)) % 360 if az is not None and az not in (0, 0.0) else None
        if compass is None:
            # Manual CONF_AZIMUTH is in the Solcast convention — convert to the
            # internal frame, matching the base-derived branch above.
            return panel_azimuth_to_internal(opts.get(CONF_AZIMUTH, 0.0))
        compass = float(compass) % 360
        return compass - 360 if compass > 180 else compass

    # ------------------------------------------------------------------
    # Dampening convergence gate
    # ------------------------------------------------------------------

    def _weather_for_storage(self) -> tuple[float, int, str]:
        """Coerce weather for the NOT NULL DB columns.

        Unknown (``None`` — no OWM, or a failed fetch) becomes the *excluded*
        100%-cloud / 0 °C sentinel so a record written without cloud data can never
        pass the clear-sky filter as clear. Used by both the aggregate ``_total``
        and per-site rows.
        """
        w_temp = self._weather.get("temp")
        w_clouds = self._weather.get("clouds")
        temp = round(w_temp, 2) if w_temp is not None else 0.0
        clouds = 100 if w_clouds is None else int(w_clouds)
        return temp, clouds, self._weather.get("description") or "unavailable"

    def _irradiance_for_storage(self) -> StoredIrradiance:
        """Round GHI/DNI/DHI for the NOT NULL columns.

        Unknown (no Open-Meteo or a failed fetch) is stored as 0 — for a daytime row
        that reads as "no irradiance" and is simply skipped by the transposition tuner.
        """

        def _stored(key: str) -> float:
            value = self._irradiance.get(key)
            return round(value, 2) if value is not None else 0.0

        return {"dhi": _stored("dhi"), "dni": _stored("dni"), "ghi": _stored("ghi")}

    @staticmethod
    def _angle_diff(a: float, b: float) -> float:
        """Smallest signed difference a−b on the circle, in (−180, 180]."""
        return ((a - b + 180.0) % 360.0) - 180.0

    def _orientation_diverged(
        self, tuning_result: TuningResult | None, seed_tilt: float, seed_az: float
    ) -> dict[str, float] | None:
        """Return divergence info when confident tuning disagrees with the configured orientation.

        Confident here means the tuned tilt/azimuth differs materially from the
        configured (Solcast) one; otherwise returns ``None``.
        This is the dampening gate's trigger: a confident tuned tilt/azimuth that
        disagrees with the configured site means the Solcast forecast is built on
        the wrong geometry, so its actual/estimate ratio mixes orientation error
        with shading. Holding dampening neutral until they agree keeps the curve
        meaning "shading" (the notebook 3.4b tuned-estimate prerequisite).
        """
        if not tuning_result:
            return None
        if int(tuning_result.get("n_records", 0)) < DAMPENING_GATE_MIN_RECORDS:
            return None  # not enough clear-sky data to trust the divergence
        if not tuning_result.get("tilt_identifiable", True):
            # The whole advisory rests on the tuned tilt. When the fit could not
            # determine one, telling the user their Solcast orientation is wrong is
            # worse than saying nothing — it invites them to apply a noise-driven
            # number to a correctly configured site.
            return None
        d_tilt = abs(float(tuning_result["tilt"]) - seed_tilt)
        d_az = abs(self._angle_diff(float(tuning_result["azimuth"]), seed_az))
        if d_tilt > DAMPENING_GATE_TILT_TOL or d_az > DAMPENING_GATE_AZIMUTH_TOL:
            return {"tilt_delta": round(d_tilt, 1), "azimuth_delta": round(d_az, 1)}
        return None

    def _site_orientation_seed(self, site_id: str, opts: dict[str, Any]) -> tuple[float, float]:
        """Return a site's (tilt, azimuth) seed in the tuner frame.

        Matches the seeds used by ``_run_site_tuning`` so the gate compares like with like.
        """
        site = next((s for s in self._sites if s.get("resource_id") == site_id), None)
        if site is None:
            return float(opts.get(CONF_TILT, 20.0)), float(opts.get(CONF_AZIMUTH, 0.0))
        tilt = site.get("tilt") or float(opts.get(CONF_TILT, 20.0))
        return float(tilt), self._site_azimuth_seed(site, opts)

    # ------------------------------------------------------------------
    # Dampening
    # ------------------------------------------------------------------

    async def _run_dampening(self, opts: dict[str, Any], now_epoch: int, lat: float, lon: float) -> None:
        # Cheap config sanity check on the same 6-hourly cadence as the granular
        # conflict check, and for the same reason: the failure is otherwise silent.
        self._check_capacity_is_ac(opts)

        # A downgrade: the history is in a layout this release can't be sure it reads.
        # Pushing would send factors built from whatever it could read (possibly
        # nothing, which is a neutral curve), undoing what the newer release pushed.
        # Leave the base's factors as they are until a newer version is back.
        if self._store_too_new():
            self._dampening_pushed.clear()
            return

        self._sunpos_enabled = bool(opts.get(CONF_SUNPOS_DAMPENING, DEFAULT_SUNPOS_DAMPENING))
        # Aggregate table (drives the dampening sensors) — property-wide '_total' rows.
        self._dampening_table = await self._compute_dampening_slots(opts, now_epoch, lat, lon, DEFAULT_SITE_ID)

        # The base integration rejects manual set_dampening while its own
        # automatic dampening is enabled (ServiceValidationError). Skip the push
        # in that case — this integration can't drive dampening until the base's
        # auto-dampening is turned off.
        if self._read_base_auto_dampen():
            # Nothing reaches the base this cycle, so no target counts as pushed.
            self._dampening_pushed.clear()
            self._orientation_advisory_targets.clear()
            if not self._base_auto_dampen_blocked:
                _LOGGER.warning(
                    "Base integration has automatic dampening enabled — skipping "
                    "dampening push. Turn off 'automatic dampening' in the Solcast "
                    "PV Forecast integration to let Solcast Solar Enhanced apply its "
                    "factors (or disable auto dampening here)."
                )
            self._base_auto_dampen_blocked = True
            ir.async_create_issue(
                self.hass,
                DOMAIN,
                ISSUE_BASE_AUTO_DAMPEN,
                is_fixable=False,
                severity=ir.IssueSeverity.WARNING,
                translation_key=ISSUE_BASE_AUTO_DAMPEN,
            )
            return
        self._base_auto_dampen_blocked = False
        ir.async_delete_issue(self.hass, DOMAIN, ISSUE_BASE_AUTO_DAMPEN)

        # Orientation-divergence check — **advisory only**. When a tuned orientation
        # disagrees materially with the configured one, warn (log + repair issue) but
        # still push the measured curve. It used to hold the target at a neutral 1.0,
        # which turned out to be the wrong trade: the trigger is the tuned tilt, and
        # tilt is frequently non-identifiable from this data (it is only ~1-2%
        # distinguishable from a change in the fitted capacity scale, which the fit
        # absorbs, so the estimate can swing tens of degrees on noise). Suppressing a
        # sound measurement on the strength of an unsound one is backwards, and the
        # failure is silent and asymmetric: a false trigger costs the user *all*
        # shading correction, while a missed one only leaves the curve carrying some
        # orientation error — which, since factors are clamped to [0, 1], can still
        # only pull an over-forecast down. Disable the warning with CONF_DAMPENING_GATE.
        warn_on = opts.get(CONF_DAMPENING_GATE, DEFAULT_DAMPENING_GATE)
        any_diverged = False
        self._dampening_pushed.clear()
        self._pushed_factor_count.clear()
        self._orientation_advisory_targets.clear()

        site_ids = self._configured_site_ids(_site_groups(opts))
        # Every push names its site: one per configured array (multi-site), or, with
        # no site groups, the property-wide curve sent to each Solcast site the base
        # knows about. A push with no site would land in the base's hourly
        # damp00..23 options (24 factors) or its 'all' key (48), and an 'all' entry
        # silently shadows every per-site entry should arrays be configured later.
        push_ids = site_ids or [s["resource_id"] for s in self._sites if s.get("resource_id")]
        if not push_ids:
            # Nothing discovered (auto-discovery off, or no rooftop sensors), so there
            # is no site to name: fall back to the base's hourly global factors.
            if warn_on and self._property_orientation_diverged(opts):
                any_diverged = True
            hourly = average_slot_pairs([s["factor"] for s in self._dampening_table])
            if await self._push_dampening(hourly):
                self._dampening_pushed.add(DEFAULT_SITE_ID)
                self._pushed_factor_count[DEFAULT_SITE_ID] = HOURLY_FACTOR_COUNT
            self._finish_orientation_advisory(any_diverged)
            return

        # Guard the push against a base granular table that would make it
        # meaningless or harmful. Either way the user gets a repair issue, because
        # both failures are otherwise completely silent.
        table = self._read_base_granular_factors()
        conflict = self._granular_conflict(table, push_ids)
        if conflict == "length_mismatch":
            # The sites we don't manage already disagree on factor count (or hold a
            # count the base rejects), so the base will discard the *entire* table and
            # fall back to its traditional hourly factors — dampening off for every
            # site. Adding ours cannot help, so don't.
            _LOGGER.warning(
                "Base granular dampening table has sites with mismatched factor counts; "
                "the base will discard the whole table and disable dampening for every "
                "site. Skipping the push — make every site in solcast-dampening.json "
                "use the same number of factors (24 or 48)."
            )
            self._raise_granular_issue()
            return
        if conflict == "all_key":
            # An 'all' entry shadows every per-site entry in the base's lookup, so
            # our factors are ignored. Still push: it is harmless, and it means the
            # correct factors are already in place the moment 'all' is removed.
            _LOGGER.warning(
                "Base granular dampening table contains an '%s' entry, which takes "
                "precedence over every per-site entry — the per-site factors being "
                "pushed are currently ignored by the base. Remove it to let per-site "
                "dampening take effect.",
                BASE_GRANULAR_ALL_KEY,
            )
            self._raise_granular_issue()
        else:
            ir.async_delete_issue(self.hass, DOMAIN, ISSUE_GRANULAR_CONFLICT)

        count = self._push_factor_count(table, push_ids)

        if not site_ids:
            # Property-wide curve: one table, one orientation check, every base site.
            if warn_on and self._property_orientation_diverged(opts):
                any_diverged = True
            factors = self._factors_for_push(self._dampening_table, count)
            pushed_any = False
            for rid in push_ids:
                pushed_any = await self._push_dampening(factors, site=rid) or pushed_any
            if pushed_any:
                self._dampening_pushed.add(DEFAULT_SITE_ID)
                self._pushed_factor_count[DEFAULT_SITE_ID] = count
            self._finish_orientation_advisory(any_diverged)
            return

        # Multi-site: a curve per array. The property-wide '_total' curve is never
        # pushed alongside, since it would be a second, conflicting set for the same
        # Solcast sites.
        for site_id in site_ids:
            slots = await self._compute_dampening_slots(opts, now_epoch, lat, lon, site_id)
            self._site_dampening_tables[site_id] = slots
            if warn_on:
                seed_tilt, seed_az = self._site_orientation_seed(site_id, opts)
                div = self._orientation_diverged(self._site_tuning_results.get(site_id), seed_tilt, seed_az)
                if div:
                    any_diverged = True
                    self._orientation_advisory_targets.add(site_id)
                    _LOGGER.warning(
                        "Tuned tilt for site %s diverges from the configured Solcast "
                        "orientation (Δtilt %.0f°). Dampening is still being applied; "
                        "check the Tuned Tilt sensor's fit quality before acting on it.",
                        site_id,
                        div["tilt_delta"],
                    )
            if await self._push_dampening(self._factors_for_push(slots, count), site=site_id):
                self._dampening_pushed.add(site_id)
                self._pushed_factor_count[site_id] = count

        self._finish_orientation_advisory(any_diverged)

    def _property_orientation_diverged(self, opts: dict[str, Any]) -> bool:
        """Check the property-wide tuned orientation against the configured one, and log it.

        Args:
            opts: Merged entry data and options.

        Returns:
            True when the advisory fires for the property-wide target.
        """
        div = self._orientation_diverged(
            self._tuning_result,
            float(opts.get(CONF_TILT, 20.0)),
            # Compare in the internal frame the tuned result is stored in.
            panel_azimuth_to_internal(opts.get(CONF_AZIMUTH, 0.0)),
        )
        if not div:
            return False
        self._orientation_advisory_targets.add(DEFAULT_SITE_ID)
        _LOGGER.warning(
            "Tuned tilt diverges from the configured Solcast orientation "
            "(Δtilt %.0f°). Dampening is still being applied; check the "
            "Tuned Panel Tilt sensor's fit quality before acting on it.",
            div["tilt_delta"],
        )
        return True

    def _finish_orientation_advisory(self, any_diverged: bool) -> None:
        """Raise or clear the orientation-divergence repair issue for this cycle."""
        self._orientation_advisory = any_diverged
        if any_diverged:
            ir.async_create_issue(
                self.hass,
                DOMAIN,
                ISSUE_ORIENTATION_DIVERGED,
                is_fixable=False,
                severity=ir.IssueSeverity.WARNING,
                translation_key=ISSUE_ORIENTATION_DIVERGED,
            )
        else:
            ir.async_delete_issue(self.hass, DOMAIN, ISSUE_ORIENTATION_DIVERGED)

    async def _compute_dampening_slots(
        self,
        opts: dict[str, Any],
        now_epoch: int,
        lat: float,
        lon: float,
        site: str,
    ) -> list[DampeningResult]:
        """Compute the 48 half-hour dampening slots for one site (or '_total').

        The slot grid is built on **local** time-of-day so slot index ``i`` maps to
        the local half-hour the base integration applies ``damp_factor[i]`` to (its
        ``dampen.py`` converts each forecast period to the site timezone before
        indexing). Each local slot time is converted to its UTC instant for
        ``solar_position``. Building the array on UTC instead would shift the whole
        dampening curve by the site's UTC offset for non-UTC users.
        """
        # Clipping ceiling for *this* target. A per-site curve must be clipped at
        # that array's own inverter AC rating: passing the property-wide total puts
        # the threshold at roughly the sum of every array, which no single array can
        # reach, so the filter is dead for per-site dampening regardless of whether
        # the value is AC or DC (issue #59).
        site_meta = next((s for s in self._sites if s.get("resource_id") == site), None)
        capacity_kw = self._capacity_kw(opts, site_meta)
        cloud_threshold = int(opts.get(CONF_CLOUD_THRESHOLD, DEFAULT_CLOUD_THRESHOLD))
        cloud_max_include = int(opts.get(CONF_CLOUD_MAX_INCLUDE, DEFAULT_CLOUD_MAX_INCLUDE))
        clipping_threshold = float(opts.get(CONF_CLIPPING_THRESHOLD, DEFAULT_CLIPPING_THRESHOLD))
        # Clear-sky basis for the per-record quality weight. Prefer measured Kt when
        # Open-Meteo irradiance is on (the cloud field is unreliable); fall back to
        # the OWM cloud bands otherwise. Mirrors the tuning gate's preference.
        use_kt = bool(opts.get(CONF_OPENMETEO_ENABLED, DEFAULT_OPENMETEO_ENABLED))
        kt_threshold = float(opts.get(CONF_KT_THRESHOLD, DEFAULT_KT_THRESHOLD)) if use_kt else None
        clear_sky_basis = "kt" if use_kt else "cloud"
        use_sunpos = bool(opts.get(CONF_SUNPOS_DAMPENING, DEFAULT_SUNPOS_DAMPENING))
        # Export limit for curtailment-aware forecast clipping — prefer the base's
        # site_export_limit, fall back to the manual option (0 = disabled). Same
        # source the tuner uses, so dampening and tuning agree on the ceiling.
        export_limit = self._resolve_export_limit(opts)

        tz = dt_util.get_time_zone(self.hass.config.time_zone) or UTC
        now_local = datetime.fromtimestamp(now_epoch, tz=tz)
        slot_results: list[DampeningResult] = []

        # All 48 slots share the same calendar day (only the time-of-day varies),
        # so the day-of-year window query is identical across them. Fetch the
        # records once instead of re-running the full-table strftime scan per slot.
        slot_doy = now_local.timetuple().tm_yday
        records: list[StoreRecord] = []
        if self._db:
            records = await self._db.async_get_records_for_dampening(slot_doy, site=site)

        for slot in range(48):
            hour, minute = divmod(slot * 30, 60)
            slot_local = now_local.replace(hour=hour, minute=minute, second=0, microsecond=0)
            slot_epoch = int(slot_local.timestamp())

            # Sun position at the slot midpoint (+15 min), matching the stored
            # records' midpoint convention for geometric weighting.
            az_slot, zen_slot = solar_position(slot_epoch + 900, lat, lon)

            # Night slots — factor = 1.0
            if zen_slot >= 90:
                slot_results.append(
                    {
                        "factor": 1.0,
                        "alpha": 0.0,
                        "source": "night",
                        "clear_sky_basis": clear_sky_basis,
                        "quality_records": 0.0,
                        "avg_quality": 0.0,
                        "clipped_excluded": 0,
                        "forecast_clipped": 0,
                        "export_capped": 0,
                        "undampened_records": 0,
                    }
                )
                continue

            slot_kwargs: dict[str, Any] = {
                "records": records,
                "capacity_kw": capacity_kw,
                "cloud_threshold": cloud_threshold,
                "cloud_max_include": cloud_max_include,
                "clipping_threshold": clipping_threshold,
                "target_zenith": zen_slot,
                "target_azimuth": az_slot,
                "export_limit_kw": export_limit,
                "kt_threshold": kt_threshold,
            }
            # Opt-in sun-position estimator (issue #91). It returns None where this
            # sun position has not been seen often enough, and that slot keeps the
            # standard estimate — so the winter sun sinking below anything recorded
            # degrades to today's behaviour rather than to no dampening at all.
            slot_result = compute_sunpos_dampening(**slot_kwargs) if use_sunpos else None
            if slot_result is None:
                slot_result = compute_dampening(**slot_kwargs)
            slot_results.append(slot_result)

        return slot_results

    async def _push_dampening(self, factors: list[float], site: str | None = None) -> bool:
        """Push factors to the base integration's ``set_dampening`` service.

        The base expects ``damp_factor`` as a comma-separated string of 24 (hourly)
        or 48 (half-hourly) values, with an optional ``site`` (resource_id) to
        target a single site.

        Args:
            factors: 24 or 48 factors, indexed by local hour or half-hour.
            site: Solcast resource_id to target, or None for the base's global
                hourly factors.

        Returns:
            True when the base accepted the push.
        """
        try:
            # The base integration's set_dampening only accepts factors in
            # [0.0, 1.0]: dampening can attenuate a forecast, never boost it. A
            # computed factor > 1.0 means the measured output exceeds the Solcast
            # forecast for that slot (the forecast under-predicts) — we cannot ask
            # Solcast to boost, so clamp to 1.0 (no dampening). The unclamped value
            # is kept in the dampening sensor attributes for diagnostics.
            clamped = [min(1.0, max(0.0, f)) for f in factors]
            n_clamped = sum(1 for c, f in zip(clamped, factors, strict=True) if c != f)
            if n_clamped:
                _LOGGER.debug(
                    "Clamped %d dampening factor(s) outside [0,1] before push%s "
                    "(forecast under-/over-shoots those slots)",
                    n_clamped,
                    f" for site {site}" if site else "",
                )
            damp_factor = ",".join(f"{round(c, 4)}" for c in clamped)
            data: dict[str, Any] = {"damp_factor": damp_factor}
            if site:
                data["site"] = site
            # blocking=True so a base-side ServiceValidationError surfaces here
            # and is handled, rather than leaking into Home Assistant's core log.
            await self.hass.services.async_call(BASE_DOMAIN, "set_dampening", data, blocking=True)
            _LOGGER.debug(
                "Pushed %d dampening factors%s",
                len(factors),
                f" for site {site}" if site else " (global)",
            )
        except Exception as exc:  # noqa: BLE001
            _LOGGER.warning("Failed to push dampening factors: %s", exc)
            return False
        return True

    @staticmethod
    def _factors_for_push(slots: list[DampeningResult], count: int) -> list[float]:
        """The slot table's factors at the resolution being pushed.

        Args:
            slots: The 48 half-hour slot results, indexed by local half-hour.
            count: 48 to push each slot as-is, or 24 to push hourly means.

        Returns:
            ``count`` factors in the base's local-time indexing.
        """
        factors = [float(s["factor"]) for s in slots]
        if count == HOURLY_FACTOR_COUNT:
            return average_slot_pairs(factors)
        return factors + [1.0] * (PUSH_FACTOR_COUNT - len(factors))

    # ------------------------------------------------------------------
    # Forced service methods
    # ------------------------------------------------------------------

    async def async_force_pv_tuning(self) -> None:
        """Run PV tuning immediately (service handler)."""
        opts = {**self._entry.data, **self._entry.options}
        await self._run_tuning(opts)
        self.async_set_updated_data(self.data or {})

    async def async_force_dampening_update(self) -> None:
        """Recompute and push dampening immediately (service handler)."""
        opts = {**self._entry.data, **self._entry.options}
        now_epoch = normalize_epoch(time.time())
        lat = float(opts.get(CONF_LATITUDE, -37.9))
        lon = float(opts.get(CONF_LONGITUDE, 145.0))
        await self._run_dampening(opts, now_epoch, lat, lon)
        self.async_set_updated_data(self.data or {})

    async def async_force_fetch_weather(self) -> None:
        """Refresh every configured weather/irradiance source immediately.

        Raises:
            ServiceValidationError: If neither Open-Meteo nor OpenWeatherMap is
                enabled, so the action reports that there is nothing to fetch
                instead of appearing to succeed while doing nothing.
        """
        if not self._owm and not self._openmeteo:
            raise ServiceValidationError(translation_domain=DOMAIN, translation_key="no_weather_source")
        await self._fetch_weather_sources(self._snap_to_half_hour(normalize_epoch(time.time())))
        self.async_set_updated_data(self.data or {})

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    async def _fetch_weather_sources(self, period_epoch: int) -> None:
        """Refresh ``_weather`` and ``_irradiance`` from the configured sources.

        Args:
            period_epoch: Slot end (Unix epoch, snapped to the half-hour) that the
                irradiance mean should cover.
        """
        if self._owm:
            self._weather = await self._owm.async_fetch()

        # Open-Meteo irradiance is taken as the half-hour mean over [period_start,
        # period_end) — the average of the two 15-min preceding-mean samples that
        # tile the period — so it matches pv_actual (also a half-hour average)
        # rather than a single point sample. Stored as-is; None on miss (fail-safe).
        if self._openmeteo:
            # Recent daylight slots whose own request failed ride on this one: the
            # response already spans OPENMETEO_PAST_DAYS, so filling them costs nothing.
            missed = await self._slots_missing_irradiance(period_epoch)
            intervals = await self._openmeteo.async_get_intervals([period_epoch, *missed])
            fetched = intervals[period_epoch]
            self._irradiance = {k: fetched.get(k) for k in ("ghi", "dni", "dhi")}
            # Open-Meteo also supplies cloud cover + temperature. Use it as the
            # weather source when OWM is not configured (the keyless default), so
            # tuning/dampening get clear-sky data without an API key. OWM, when
            # configured, keeps precedence (set just above) for back-compatibility.
            # A failed request reads as unknown, exactly as a failed OWM fetch does:
            # keeping the last reading would store it as this slot's weather.
            if self._owm is None:
                self._weather = self._openmeteo_weather(fetched)
            if missed:
                await self._fill_missed_weather({e: intervals[e] for e in missed})

    @staticmethod
    def _openmeteo_weather(fetched: dict[str, Any]) -> dict[str, Any]:
        """The ``_weather`` payload for an Open-Meteo interval; all unknown when the request failed."""
        clouds, temp = fetched.get("clouds"), fetched.get("temp")
        if clouds is None and temp is None:
            return {"temp": None, "clouds": None, "description": "unavailable"}
        return {
            "temp": temp,
            "clouds": int(clouds) if clouds is not None else None,
            "description": "open-meteo",
        }

    async def _slots_missing_irradiance(self, period_epoch: int) -> list[int]:
        """Stored daylight slots before this one, within reach of the response, with no irradiance."""
        if not self._db or not self._opts.get(CONF_DB_ENABLED, DEFAULT_DB_ENABLED):
            return []
        return await self._db.async_get_slots_missing_irradiance(period_epoch - OPENMETEO_CATCHUP_S, period_epoch)

    async def _fill_missed_weather(self, intervals: dict[int, dict[str, Any]]) -> None:
        """Write a later response's values onto slots stored while Open-Meteo was failing.

        Clouds and temperature go in only when Open-Meteo is the weather source: with
        OWM configured they came from OWM and are not this response's to replace. A
        slot the response still has no positive GHI for is left for a later cycle.
        """
        assert self._db is not None  # Only called with slots the store returned.
        values: dict[int, dict[str, float | None]] = {}
        for epoch, got in intervals.items():
            ghi = got.get("ghi")
            if ghi is None or ghi <= 0:
                continue
            row: dict[str, float | None] = {k: got.get(k) for k in ("ghi", "dni", "dhi")}
            if self._owm is None:
                weather = self._openmeteo_weather(got)
                row["clouds"], row["temp"] = weather["clouds"], weather["temp"]
            values[epoch] = row
        filled = await self._db.async_fill_weather(values, None if self._owm else "open-meteo")
        if filled:
            _LOGGER.debug("Filled Open-Meteo weather on %d slot(s) stored while it was unavailable", filled)

    def _get_base_coordinator(self) -> Any | None:
        """The base's legacy in-memory forecast holder, or ``None``.

        Only older base versions published a ``forecast_now``/``forecast_today`` dict
        under ``hass.data[BASE_DOMAIN]``; 4.6.0 removed ``hass.data`` altogether and
        its ``entry.runtime_data`` coordinator carries a differently shaped ``.data``
        (``siteinfo``/``forecasts``). Returning that here would hand
        ``_read_forecast_from_base`` a truthy dict with none of the keys it wants and
        zero out the sensors, so this stays a legacy-only lookup and modern bases
        take the documented ``detailedForecast`` fallback. Use
        ``_base_integration_available`` to ask whether the base is *there*.
        """
        return self.hass.data.get(BASE_DOMAIN)

    def _base_integration_available(self) -> bool:
        """True when the base Solcast integration is present and running."""
        return base_integration_available(self.hass)

    @staticmethod
    def _snap_to_half_hour(epoch: int) -> int:
        """Round a Unix epoch (UTC) to the nearest :00/:30 half-hour boundary.

        Solcast forecasts are bucketed on half-hour boundaries (in UTC), so
        snapping the stored ``period_end`` aligns each row to a clean slot and
        lets the ``(period_end_epoch, site)`` unique key coalesce repeated writes
        that fall in the same slot (e.g. a poll shortly after a restart).
        """
        return ((int(epoch) + 900) // 1800) * 1800

    def _discover_sites(self) -> list[DiscoveredSite]:
        """Discover Solcast sites from the base integration's RooftopSensors."""
        return discover_sites(self.hass)

    @property
    def sites(self) -> list[DiscoveredSite]:
        """Discovered Solcast sites (empty when single-site / not detected)."""
        return self._sites

    def _read_site_actuals(self, opts: dict[str, Any], now_epoch: int) -> dict[str, tuple[float, int | None]]:
        """Compute each site's measured generation (average kW) from the group config.

        Config model — ``opts[CONF_SITE_GROUPS]`` is a list of measurement groups::

            {
              "ac_sensor": "sensor.inverter_ac_power",
              "ac_mode": "auto",                 # optional power/energy mode
              "site": "<resource_id>",           # single-site group (no DC split)
              "strings": [                        # optional: DC-ratio apportionment
                {"site": "<rid>", "dc_sensors": ["sensor.mppt1"], "dc_mode": "auto"},
                {"site": "<rid>", "dc_sensors": ["sensor.mppt2", "sensor.mppt3"]},
              ],
            }

        For an apportioned group the measured AC is split across its sites by each
        string's share of total DC: ``ac_kw × dc_i / Σ dc``. An array whose DC is
        measured on several MPPTs lists them all and they are summed, which is exact
        because only the ratio is used. ``dc_sensors`` supersedes the single
        ``dc_sensor`` key, still read for entries written before multi-entity
        support. Returns a mapping of ``resource_id → (pv_actual_kw,
        interval_start_epoch)``; empty when no groups are configured.
        """
        out: dict[str, tuple[float, int | None]] = {}
        groups = _site_groups(opts)
        for gi, group in enumerate(groups):
            ac_sensor = group.get("ac_sensor")
            if not ac_sensor:
                continue
            ac_kw, ac_start = self._read_pv_value(
                ac_sensor,
                group.get("ac_mode", DEFAULT_PV_INPUT_MODE),
                f"group{gi}:ac",
                now_epoch,
            )
            strings = group.get("strings") or []
            if strings:
                dc_vals: dict[str, float] = {}
                for s in strings:
                    site: str | None = s.get("site")
                    dc_sensors = _as_entity_list(s.get("dc_sensors") or s.get("dc_sensor"))
                    if not site or not dc_sensors:
                        continue
                    # The first tracker keeps the unsuffixed baseline key so an
                    # entry upgraded from the single-sensor form does not orphan
                    # its stored energy baseline.
                    dc_vals[site] = sum(
                        self._read_pv_value(
                            dc_sensor,
                            s.get("dc_mode", DEFAULT_PV_INPUT_MODE),
                            f"group{gi}:dc:{site}" if j == 0 else f"group{gi}:dc:{site}:{j}",
                            now_epoch,
                        )[0]
                        for j, dc_sensor in enumerate(dc_sensors)
                    )
                total_dc = sum(dc_vals.values())
                for site, val in dc_vals.items():
                    frac = (val / total_dc) if total_dc > 0 else 0.0
                    out[site] = (ac_kw * frac, ac_start)
            else:
                site = group.get("site")
                if site:
                    out[site] = (ac_kw, ac_start)
        return out

    @staticmethod
    def _sum_site_actuals(site_actuals: dict[str, tuple[float, int | None]]) -> tuple[float, int | None]:
        """Sum per-site generation into a property total for the ``_total`` row.

        Returns ``(total_kw, earliest_start_epoch)``; the start is the earliest
        non-``None`` per-site interval start (``None`` when every site read is an
        averaged-power reading, which carries no start). Used to populate the
        aggregate row when no whole-system generation sensor is configured.
        """
        total = sum(kw for kw, _ in site_actuals.values())
        starts = [s for _, s in site_actuals.values() if s]
        return total, (min(starts) if starts else None)

    def _read_numeric_state(self, entity_id: str | None) -> float | None:
        """Read a plain numeric sensor state (e.g. DC volts / amps).

        Returns ``None`` when the entity is unset, missing, or non-numeric — the
        caller treats that as "no telemetry" rather than a zero reading.
        """
        if not entity_id:
            return None
        state = self.hass.states.get(entity_id)
        if state is None or state.state in (None, "", "unknown", "unavailable"):
            return None
        try:
            return float(state.state)
        except (TypeError, ValueError):
            return None

    @staticmethod
    def _mppt_list_from_opts(opts: dict[str, Any]) -> list[MpptTracker]:
        """Property-wide / single-inverter MPPT pairs from the flat site-step keys."""
        return [
            {
                "voltage_sensor": opts.get(CONF_MPPT1_VOLTAGE_SENSOR),
                "current_sensor": opts.get(CONF_MPPT1_CURRENT_SENSOR),
            },
            {
                "voltage_sensor": opts.get(CONF_MPPT2_VOLTAGE_SENSOR),
                "current_sensor": opts.get(CONF_MPPT2_CURRENT_SENSOR),
            },
        ]

    @staticmethod
    def _property_mppt_list(opts: dict[str, Any]) -> list[MpptTracker]:
        """MPPT pairs for the ``_total`` row's stored DC columns, capped at ``MAX_MPPT_TRACKERS``.

        The row has two voltage/current column pairs, so this keeps the first two of
        ``_property_trackers``: on a system with more trackers than columns, the first
        two rather than none. Only the stored columns take the cap; everything that
        judges the trackers together uses ``_property_trackers``.
        """
        return SolcastEnhancedCoordinator._property_trackers(opts)[:MAX_MPPT_TRACKERS]

    @staticmethod
    def _property_trackers(opts: dict[str, Any]) -> list[MpptTracker]:
        """Every MPPT pair on the property, falling back to the per-array trackers.

        The flat ``CONF_MPPT*`` keys only exist for a single-array system; the sites
        step clears them when a multi-array config is saved, because each array then
        maps its own trackers. Without a fallback the ``_total`` row's DC columns are
        permanently zero on every multi-array install — the telemetry is collected
        per site and simply never reaches the aggregate row.

        So: use the flat keys when any is set, otherwise gather the configured
        arrays' trackers in order. Not capped: a three-MPPT inverter is common at
        8-10 kW, and a test that needs every tracker to agree must see all of them
        (issue #109: the third string never reached the voltage model).
        """
        flat = SolcastEnhancedCoordinator._mppt_list_from_opts(opts)
        if any(m.get("voltage_sensor") or m.get("current_sensor") for m in flat):
            return flat
        collected: list[MpptTracker] = []
        for group in _site_groups(opts):
            for cfg in (group, *(group.get("strings") or [])):
                for m in cfg.get("mppts") or []:
                    if m.get("voltage_sensor") or m.get("current_sensor"):
                        collected.append(m)
        return collected

    def _collect_dc_entities(self, opts: dict[str, Any]) -> set[str]:
        """Return every configured MPPT voltage/current entity.

        Collected for one batched history query per cycle.
        """
        ids: set[str] = set()

        def _add(mppts: list[MpptTracker] | None) -> None:
            for m in mppts or []:
                for entity_id in (m.get("voltage_sensor"), m.get("current_sensor")):
                    if entity_id:
                        ids.add(entity_id)

        _add(self._mppt_list_from_opts(opts))
        for group in _site_groups(opts):
            _add(group.get("mppts"))
            for s in group.get("strings") or []:
                _add(s.get("mppts"))
        return ids

    async def _interval_samples(
        self, entity_ids: set[str], start_epoch: int, end_epoch: int
    ) -> dict[str, list[tuple[float, float]]]:
        """Recorded ``(epoch, value)`` samples per entity over ``[start, end]``.

        One batched ``get_significant_states`` (all states, no attributes) run on
        the recorder executor. Returns ``{}`` when the recorder is unavailable or
        errors — callers then fall back to the instantaneous state, so capture
        degrades gracefully rather than failing.

        Timestamps are carried because a cumulative energy counter only becomes a
        power series through its successive deltas (see ``_interval_peak_kw``);
        reducers that only need the values project them off with
        ``_interval_values``.
        """
        raw = await self._recorder_states(entity_ids, start_epoch, end_epoch)
        if not raw:
            return {}
        # A slot of 1 Hz inputs is ~12k states: converting them is CPU work, so it
        # runs in the executor rather than holding the event loop.
        return await self.hass.async_add_executor_job(self._states_to_samples, raw)

    @classmethod
    def _states_to_samples(cls, raw: dict[str, list[Any]]) -> dict[str, list[tuple[float, float]]]:
        """Recorded states as time-ordered ``(epoch, value)`` pairs, skipping non-numeric ones."""
        out: dict[str, list[tuple[float, float]]] = {}
        for eid, states in raw.items():
            vals: list[tuple[float, float]] = []
            for st in states:
                try:
                    value = float(st.state)
                except (TypeError, ValueError):
                    continue  # 'unknown'/'unavailable' between real readings
                vals.append((cls._state_epoch(st), value))
            if vals:
                vals.sort(key=lambda pair: pair[0])
                out[eid] = vals
        return out

    async def _recorder_states(self, entity_ids: set[str], start_epoch: int, end_epoch: int) -> dict[str, list[Any]]:
        """Raw recorded states per entity over ``[start, end]``, or ``{}`` when the recorder can't answer.

        One batched ``get_significant_states`` (all states, no attributes) run on
        the recorder executor.
        """
        ids = [e for e in entity_ids if e]
        if not ids:
            return {}
        try:
            from homeassistant.components.recorder import (  # type: ignore[attr-defined]  # noqa: PLC0415
                get_instance,
                history,
            )
        except ImportError:
            return {}
        start = datetime.fromtimestamp(start_epoch, tz=UTC)
        end = datetime.fromtimestamp(end_epoch, tz=UTC)

        def _job() -> dict[str, Any]:
            return history.get_significant_states(
                self.hass,
                start,
                end,
                entity_ids=ids,
                significant_changes_only=False,
                no_attributes=True,
            )

        try:
            raw = await get_instance(self.hass).async_add_executor_job(_job)
        except Exception as exc:  # noqa: BLE001 — recorder may be disabled/not ready
            _LOGGER.debug("Interval history unavailable: %s", exc)
            return {}
        return dict(raw or {})

    @staticmethod
    def _state_epoch(state: Any) -> float:
        """A recorded state's ``last_updated`` as an epoch, or 0.0 when it carries none."""
        ts = getattr(state, "last_updated_timestamp", None)
        if ts is None:
            last_updated = getattr(state, "last_updated", None)
            ts = last_updated.timestamp() if last_updated is not None else 0.0
        return float(ts)

    async def _interval_on_fraction(self, entity_id: str, start_epoch: int, end_epoch: int) -> float:
        """Time-weighted share of ``[start, end]`` a binary_sensor spent ``on`` (0-1).

        Each recorded state holds until the next one. Time spent ``unknown`` or
        ``unavailable`` is left out of the denominator, so a sensor that dropped out
        mid-slot is judged on the time it did report. With no recorder history the
        current state stands for the whole slot. Returns ``CURTAILMENT_UNKNOWN``
        when the entity is unset or never reported ``on`` or ``off``.
        """
        if not entity_id:
            return CURTAILMENT_UNKNOWN
        raw = await self._recorder_states({entity_id}, start_epoch, end_epoch)
        timeline = sorted(
            ((max(float(start_epoch), self._state_epoch(st)), st.state) for st in raw.get(entity_id) or []),
            key=lambda pair: pair[0],
        )
        if not timeline:
            current = self.hass.states.get(entity_id)
            if current is not None and current.state in (STATE_ON, STATE_OFF):
                return 1.0 if current.state == STATE_ON else 0.0
            return CURTAILMENT_UNKNOWN
        on = known = 0.0
        for k, (ts, state) in enumerate(timeline):
            nxt = timeline[k + 1][0] if k + 1 < len(timeline) else float(end_epoch)
            span = max(0.0, min(nxt, float(end_epoch)) - ts)
            if state == STATE_ON:
                on += span
                known += span
            elif state == STATE_OFF:
                known += span
        if known <= 0:
            return CURTAILMENT_UNKNOWN
        return round(on / known, 4)

    async def _capture_curtailment(
        self,
        opts: dict[str, Any],
        samples: dict[str, list[tuple[float, float]]],
        start_epoch: int,
        end_epoch: int,
    ) -> tuple[StoreRecord, dict[str, float]]:
        """Reduce the slot's inverter-side curtailment inputs for the store.

        Record-only: nothing reads these columns yet. Returns the property-wide
        columns for the ``_total`` row (the per-site rows reuse them) and each
        array's off-MPP minutes, taken from the inverter that array feeds.

        Args:
            opts: The merged entry data and options.
            samples: The slot's batched recorder samples (DC, export, grid voltage,
                inverter temperature).
            start_epoch: The slot start.
            end_epoch: The slot end (period end).

        Returns:
            ``(columns, site_offmpp)``, with unknown inputs carrying their sentinels.
        """
        grid_v_entity = str(opts.get(CONF_GRID_VOLTAGE_SENSOR, "") or "")
        temp_entity = str(opts.get(CONF_INVERTER_TEMP_SENSOR, "") or "")
        limited_entity = str(opts.get(CONF_INVERTER_LIMITED_SENSOR, "") or "")
        export_limit = self._resolve_export_limit(opts)
        (grid_v_max, grid_v_med, temp_max), offmpp_total, site_offmpp = await self.hass.async_add_executor_job(
            self._reduce_curtailment, opts, samples, start_epoch, end_epoch
        )
        columns: StoreRecord = {
            "grid_v_max": grid_v_max,
            "grid_v_med": grid_v_med,
            "inverter_temp_max": temp_max,
            "inverter_limited": await self._interval_on_fraction(limited_entity, start_epoch, end_epoch),
            # 0 kW means "no limit configured" until a dynamic limit can be told
            # apart from a disabled one, so it is stamped as unknown.
            "export_limit": round(export_limit, 3) if export_limit > 0 else CURTAILMENT_UNKNOWN,
            "dc_offmpp_min": offmpp_total if offmpp_total is not None else CURTAILMENT_UNKNOWN,
        }
        self._curtailment_capture = {
            "inputs": {
                CONF_GRID_VOLTAGE_SENSOR: grid_v_entity or None,
                CONF_INVERTER_TEMP_SENSOR: temp_entity or None,
                CONF_INVERTER_LIMITED_SENSOR: limited_entity or None,
            },
            "period_end_epoch": end_epoch,
            "total": dict(columns),
            "site_offmpp_min": dict(site_offmpp),
        }
        return columns, site_offmpp

    def _reduce_curtailment(
        self,
        opts: dict[str, Any],
        samples: dict[str, list[tuple[float, float]]],
        start_epoch: int,
        end_epoch: int,
    ) -> tuple[tuple[float, float, float], float | None, dict[str, float]]:
        """The sample-walking half of ``_capture_curtailment``, run in the executor.

        Returns:
            ``((grid_v_max, grid_v_med, inverter_temp_max), dc_offmpp_min for '_total'
            or None when unknown, {site: off-MPP minutes})``.
        """
        hist = self._values_only(samples)
        grid_v_entity = str(opts.get(CONF_GRID_VOLTAGE_SENSOR, "") or "")
        temp_entity = str(opts.get(CONF_INVERTER_TEMP_SENSOR, "") or "")
        offmpp_total: float | None = None
        site_offmpp: dict[str, float] = {}
        for trackers, sites in self._offmpp_tracker_sets(opts):
            minutes = self._offmpp_minutes(trackers, samples, start_epoch, end_epoch)
            if minutes is None:
                continue
            # '_total' takes the worst inverter, so curtailment on any one shows.
            offmpp_total = minutes if offmpp_total is None else max(offmpp_total, minutes)
            for site in sites:
                site_offmpp[site] = minutes
        extremes = (
            round(self._interval_extreme(grid_v_entity, "max", hist) or 0.0, 2),
            round(self._interval_median(grid_v_entity, hist) or 0.0, 2),
            round(self._interval_extreme(temp_entity, "max", hist) or 0.0, 2),
        )
        return extremes, offmpp_total, site_offmpp

    @staticmethod
    def _offmpp_tracker_sets(opts: dict[str, Any]) -> list[tuple[list[MpptTracker], list[str]]]:
        """Each inverter's full set of paired DC trackers, with the sites it feeds.

        An inverter-side limit moves every tracker at once, so the off-MPP test
        needs all of an inverter's trackers together, not the two per array the
        other DC columns keep. A site group is one inverter: its own trackers plus
        every apportioned string's. The flat single-array keys form one more set,
        feeding any site whose group maps no trackers of its own. Only trackers
        with both a voltage and a current sensor count.
        """

        def _paired(mppts: list[MpptTracker] | None) -> list[MpptTracker]:
            return [m for m in mppts or [] if m.get("voltage_sensor") and m.get("current_sensor")]

        sets: list[tuple[list[MpptTracker], list[str]]] = []
        uncovered: list[str] = []
        for group in _site_groups(opts):
            trackers: list[MpptTracker] = []
            sites: list[str] = []
            for cfg in (group, *(group.get("strings") or [])):
                trackers += _paired(cfg.get("mppts"))
                if site := cfg.get("site"):
                    sites.append(site)
            if trackers:
                sets.append((trackers, sites))
            else:
                uncovered += sites
        flat = _paired(SolcastEnhancedCoordinator._mppt_list_from_opts(opts))
        if flat:
            sets.append((flat, uncovered))
        return sets

    def _offmpp_minutes(
        self,
        trackers: list[MpptTracker],
        samples: dict[str, list[tuple[float, float]]],
        start_epoch: int,
        end_epoch: int,
    ) -> float | None:
        """Minutes in the slot that every tracker was off-MPP in the same sample.

        Each recorded value holds until the next one, so the trackers' series are
        walked on one merged timeline. Off-MPP means voltage above
        ``OFFMPP_VOLTAGE_RATIO`` times the reference and current below
        ``OFFMPP_CURRENT_RATIO`` times it, on every tracker at once. Runs shorter
        than ``OFFMPP_MIN_RUN_S`` are dropped as MPPT scans. A slot that was not
        mostly off-MPP refreshes the remembered references.

        Returns:
            Minutes off-MPP, 0.0 for a tracker set that was not generating, or
            ``None`` when any tracker has no recorded history (unknown).
        """
        series: list[tuple[list[tuple[float, float]], float, bool]] = []
        medians: list[tuple[str, float, str, float]] = []
        for m in trackers:
            v_id, i_id = str(m.get("voltage_sensor")), str(m.get("current_sensor"))
            v, i = samples.get(v_id), samples.get(i_id)
            if not v or not i:
                return None
            v_med = statistics.median(x for _, x in v)
            i_med = statistics.median(x for _, x in i)
            medians.append((v_id, v_med, i_id, i_med))
            v_ref = self._offmpp_reference(v_id, v_med, end_epoch, prefer_lower=True)
            i_ref = self._offmpp_reference(i_id, i_med, end_epoch, prefer_lower=False)
            if v_ref <= 0 or i_ref <= 0:
                return 0.0  # Nothing generating: no operating point to judge against.
            series.append((v, OFFMPP_VOLTAGE_RATIO * v_ref, True))
            series.append((i, OFFMPP_CURRENT_RATIO * i_ref, False))

        start, end = float(start_epoch), float(end_epoch)
        times = sorted({start} | {min(max(ts, start), end) for s, _, _ in series for ts, _ in s})
        cursor = [0] * len(series)
        current: list[float | None] = [None] * len(series)
        total = run = 0.0
        for k, t in enumerate(times):
            for n, (s, _, _) in enumerate(series):
                while cursor[n] < len(s) and s[cursor[n]][0] <= t:
                    current[n] = s[cursor[n]][1]
                    cursor[n] += 1
            span = (times[k + 1] if k + 1 < len(times) else end) - t
            off = all(
                value is not None and (value > limit if above else value < limit)
                for value, (_, limit, above) in zip(current, series, strict=True)
            )
            if off:
                run += span
                continue
            if run >= OFFMPP_MIN_RUN_S:
                total += run
            run = 0.0
        if run >= OFFMPP_MIN_RUN_S:
            total += run

        # The slot's medians are still the operating point unless the trackers sat
        # off-MPP for half of it or more, so only then are they kept as references.
        if total < (end - start) / 2:
            for v_id, v_med, i_id, i_med in medians:
                if v_med > 0 and i_med > 0:
                    self._offmpp_ref[v_id] = (v_med, end)
                    self._offmpp_ref[i_id] = (i_med, end)
        return round(total / 60.0, 2)

    def _offmpp_reference(self, entity_id: str, slot_median: float, end_epoch: int, *, prefer_lower: bool) -> float:
        """The operating point a tracker's samples are judged against.

        The slot's median, tightened by the remembered healthy median when it is
        younger than ``OFFMPP_REF_MAX_AGE_S``: the lower voltage and the higher
        current. Curtailment can only push the slot's voltage median up and its
        current median down, so tightening never hides a curtailed slot.
        """
        remembered = self._offmpp_ref.get(entity_id)
        if remembered is None or remembered[0] <= 0 or end_epoch - remembered[1] > OFFMPP_REF_MAX_AGE_S:
            return slot_median
        return min(slot_median, remembered[0]) if prefer_lower else max(slot_median, remembered[0])

    async def _interval_values(self, entity_ids: set[str], start_epoch: int, end_epoch: int) -> dict[str, list[float]]:
        """Recorded numeric values per entity over ``[start, end]``, timestamps dropped."""
        samples = await self._interval_samples(entity_ids, start_epoch, end_epoch)
        return self._values_only(samples)

    @staticmethod
    def _values_only(samples: dict[str, list[tuple[float, float]]]) -> dict[str, list[float]]:
        """Project ``_interval_samples`` output down to bare value lists."""
        return {eid: [v for _, v in pairs] for eid, pairs in samples.items()}

    def _reduce_slot_samples(
        self, opts: dict[str, Any], samples: dict[str, list[tuple[float, float]]], export_entity: str
    ) -> _SlotReductions:
        """Reduce the slot's batched samples to the stored DC and export columns.

        Runs in the executor: a slot of 1 Hz inputs is ~12k samples, too many to walk
        on the event loop.
        """
        hist = self._values_only(samples)
        # The property-wide trackers: the flat config keys on a single-array
        # system, the arrays' own trackers otherwise (see _property_mppt_list).
        property_mppts = self._property_mppt_list(opts)
        return _SlotReductions(
            pv_export_max=self._interval_peak_kw(
                export_entity,
                str(opts.get(CONF_PV_EXPORT_INPUT_MODE, DEFAULT_PV_INPUT_MODE)),
                samples,
            ),
            total_dc=self._read_mppt_telemetry(property_mppts, hist) or (0.0, 0.0, 0.0, 0.0),
            site_dc=self._read_site_dc_telemetry(opts, hist),
            # Median operating voltage and current per tracker (reductions of the
            # same per-sec series): the shading-mechanism pair; forward-only.
            total_vmed=self._read_mppt_vmed(property_mppts, hist),
            site_vmed=self._read_site_vmed(opts, hist),
            total_imed=self._read_mppt_imed(property_mppts, hist),
            site_imed=self._read_site_imed(opts, hist),
        )

    def _interval_peak_kw(
        self,
        entity_id: str,
        configured_mode: str,
        samples: dict[str, list[tuple[float, float]]],
    ) -> float:
        """Peak instantaneous power over the interval, in kW (0.0 when unknown).

        The companion to ``_read_pv_value``'s interval *mean*, and the answer to
        issue #86: an export limit only ever binds instantaneously, so a slot that
        was capped for ten of thirty minutes averages out well below the limit and
        both curtailment gates read it as uncapped. Reduction depends on how the
        sensor reports:

        - **Averaged power** (``kW``/``W``): the recorded values are already power,
          so the peak is their maximum. A heavily smoothed ``mean_linear`` helper
          still under-reports the true peak, but strictly less than the half-hour
          mean does.
        - **Cumulative energy** (``Wh``/``kWh``/``MWh`` — the recommended input): the
          values are a monotonic counter whose maximum is meaningless as a power
          figure. Power comes from ``Δenergy / Δt`` — but **not** between adjacent
          samples. A counter is a staircase whose steps are its resolution, and the
          time between two adjacent ticks is reporting jitter rather than power:
          on the live store a 10 Wh tick logged 0.33 s after the previous one read
          as 108 kW on an 8 kW system, and 13 of the first 15 slots cleared the
          export limit. Each sample is instead differenced against the latest
          sample at least ``EXPORT_PEAK_WINDOW_S`` earlier, which bounds the
          quantisation error to ``resolution / window`` while a capped episode of
          at least that length still registers at the limit exactly.

        Returns ``0.0`` — the "unknown" sentinel the stored column uses — when the
        recorder gave nothing, the entity is unset, or no delta was usable (for a
        counter, that includes a series too short to span the window).
        """
        if not entity_id:
            return 0.0
        pairs = samples.get(entity_id) or []
        if not pairs:
            return 0.0
        state = self.hass.states.get(entity_id)
        if state is None:
            return 0.0
        mode = self._resolve_input_mode(state, configured_mode)

        if mode.startswith("power"):
            return max([0.0, *(self._to_kw(v, mode) for _, v in pairs)])

        series = [(ts, self._to_kwh(max(0.0, raw), mode)) for ts, raw in pairs]
        peak = 0.0
        anchor = 0  # Latest index at least a window behind the sample being judged.
        for i in range(1, len(series)):
            ts, kwh = series[i]
            while anchor + 1 < i and series[anchor + 1][0] <= ts - EXPORT_PEAK_WINDOW_S:
                anchor += 1
            prev_ts, prev_kwh = series[anchor]
            dt = ts - prev_ts
            if dt < EXPORT_PEAK_WINDOW_S:
                continue  # Not yet a full window into the series.
            # A counter reset needs no branch of its own: it makes the delta
            # negative, and a negative candidate can never raise a maximum that
            # starts at 0.0.
            peak = max(peak, (kwh - prev_kwh) / (dt / 3600.0))
        return peak

    def _interval_extreme(self, entity_id: str | None, mode: str, hist: dict[str, list[float]]) -> float | None:
        """Return the extreme reading over the interval, or ``None`` if unreadable.

        ``max`` (voltage) or ``min`` (current) over the interval's recorded values
        plus the current instantaneous reading. Max-voltage / min-current catch a
        mid-slot off-MPP excursion that a single boundary sample would miss.
        """
        if not entity_id:
            return None
        vals = list(hist.get(entity_id, ()))
        inst = self._read_numeric_state(entity_id)
        if inst is not None:
            vals.append(inst)
        if not vals:
            return None
        return max(vals) if mode == "max" else min(vals)

    def _interval_median(self, entity_id: str | None, hist: dict[str, list[float]]) -> float | None:
        """Median recorded value over the interval — the representative operating point.

        Unlike ``_interval_extreme``'s max-V/min-I (off-MPP curtailment capture), the
        median is the value the tracker held for most of the slot — the operating
        voltage that separates uniform dimming (holds near Vmp) from a bypass/partial
        shadow (collapses). Falls back to the instantaneous read when no history exists.
        """
        if not entity_id:
            return None
        vals = hist.get(entity_id)
        if vals:
            return statistics.median(vals)
        return self._read_numeric_state(entity_id)

    def _read_mppt_vmed(self, mppts: list[MpptTracker] | None, hist: dict[str, list[float]]) -> tuple[float, float]:
        """Per-tracker median operating voltage ``(vmed1, vmed2)`` over the slot, zero-filled.

        Forward-only groundwork for the shading-mechanism classifier; a tracker with
        no voltage sensor (or none configured) reads 0.0.
        """
        return self._read_median_pair(mppts, hist, "voltage_sensor")

    def _read_site_vmed(self, opts: dict[str, Any], hist: dict[str, list[float]]) -> dict[str, tuple[float, float]]:
        """Per-site median operating voltage ``site → (vmed1, vmed2)``; sites with no DC V absent."""
        return self._read_site_median(opts, hist, "voltage_sensor")

    def _read_mppt_imed(self, mppts: list[MpptTracker] | None, hist: dict[str, list[float]]) -> tuple[float, float]:
        """Per-tracker median operating current ``(imed1, imed2)`` over the slot, zero-filled.

        The companion to :meth:`_read_mppt_vmed`, and the representative counterpart
        to ``dc_current*``'s interval *minimum*. The minimum exists to catch the
        most-throttled instant for off-MPP curtailment detection; as a shading
        measure it is unusable, because a single passing cloud pins the whole slot
        near zero and the damage is worst at low sun. Together, a held voltage with
        a fallen current is a shadow lying evenly across every module; a voltage
        that falls too is bypass-diode conduction.
        """
        return self._read_median_pair(mppts, hist, "current_sensor")

    def _read_site_imed(self, opts: dict[str, Any], hist: dict[str, list[float]]) -> dict[str, tuple[float, float]]:
        """Per-site median operating current ``site → (imed1, imed2)``; sites with no DC I absent."""
        return self._read_site_median(opts, hist, "current_sensor")

    def _read_median_pair(
        self, mppts: list[MpptTracker] | None, hist: dict[str, list[float]], key: _SensorRole
    ) -> tuple[float, float]:
        """Median of one sensor role over the slot for each tracker, zero-filled."""
        pairs = list(mppts or [])[:MAX_MPPT_TRACKERS]
        out: list[float] = []
        for i in range(MAX_MPPT_TRACKERS):
            m = pairs[i] if i < len(pairs) else {}
            out.append(round(self._interval_median(m.get(key), hist) or 0.0, 3))
        return out[0], out[1]

    def _read_site_median(
        self, opts: dict[str, Any], hist: dict[str, list[float]], key: _SensorRole
    ) -> dict[str, tuple[float, float]]:
        """Per-site median of one sensor role; sites with no such sensor are absent."""
        out: dict[str, tuple[float, float]] = {}

        def _capture(site: str | None, cfg: SiteGroup | SiteString) -> None:
            if not site:
                return
            vm = self._read_median_pair(cfg.get("mppts"), hist, key)
            if any(vm):
                out[site] = vm

        for group in _site_groups(opts):
            _capture(group.get("site"), group)
            for s in group.get("strings") or []:
                _capture(s.get("site"), s)
        return out

    def _read_mppt_telemetry(
        self, mppts: list[MpptTracker] | None, hist: dict[str, list[float]]
    ) -> tuple[float, float, float, float] | None:
        """Aggregate up to ``MAX_MPPT_TRACKERS`` paired (voltage, current) trackers.

        Aggregated over the interval (max V / min I per ``hist``).
        Returns a flat ``(v1, i1, v2, i2)`` tuple, zero-filled and padded to
        ``MAX_MPPT_TRACKERS`` pairs, or ``None`` when no tracker sensor is
        *configured* at all (so a site without DC telemetry stays absent). A
        configured-but-unreadable sensor yields 0.0 (e.g. amps at night), a real
        value — pairs are kept per-tracker (not aggregated across trackers) so a
        later Vmp-band calibrator can learn each string.
        """
        pairs = list(mppts or [])[:MAX_MPPT_TRACKERS]
        if not any(m.get("voltage_sensor") or m.get("current_sensor") for m in pairs):
            return None
        flat: list[float] = []
        for i in range(MAX_MPPT_TRACKERS):
            m = pairs[i] if i < len(pairs) else {}
            v = self._interval_extreme(m.get("voltage_sensor"), "max", hist)
            c = self._interval_extreme(m.get("current_sensor"), "min", hist)
            flat.extend([round(v or 0.0, 3), round(c or 0.0, 3)])
        return tuple(flat)  # type: ignore[return-value]

    @staticmethod
    def _dc_telemetry_summary(
        total: tuple[float, float, float, float],
        sites: dict[str, tuple[float, float, float, float]],
    ) -> DcTelemetry:
        """Shape the captured DC telemetry for the diagnostic sensor."""

        def _pairs(t: tuple[float, float, float, float]) -> DcPairs:
            return {
                "mppt1_voltage": t[0],
                "mppt1_current": t[1],
                "mppt2_voltage": t[2],
                "mppt2_current": t[3],
            }

        # max_voltage spans the property-wide trackers AND every per-site tracker,
        # so the diagnostic stays meaningful for multi-site systems (where the flat
        # property-wide MPPT fields are unset — each array maps its own trackers).
        voltages = [total[0], total[2]]
        for t in sites.values():
            voltages += [t[0], t[2]]
        return {
            **_pairs(total),
            "max_voltage": max(voltages),
            "sites": {s: _pairs(t) for s, t in sites.items()},
        }

    # ------------------------------------------------------------------
    # Slot gate (schema v2, record-only): sky/shade dips, export-pinned time
    # and the learned voltage model, measured from the slot's recorder samples.
    # ------------------------------------------------------------------

    def _gate_entities(self, opts: dict[str, Any]) -> set[str]:
        """Entities the gate needs beyond the DC trackers: per-array AC and DC power sensors."""
        ids: set[str] = set()
        for group in _site_groups(opts):
            if ac := group.get("ac_sensor"):
                ids.add(ac)
            for string in group.get("strings") or []:
                ids.update(e for e in string.get("dc_sensors") or [] if e)
                if dc := string.get("dc_sensor"):
                    ids.add(dc)
        if pv := opts.get(CONF_PV_ACTUAL_SENSOR):
            ids.add(str(pv))
        ids.update(str(e) for e in (opts.get(CONF_GRID_POWER_SENSOR), opts.get(CONF_GENERATION_POWER_SENSOR)) if e)
        return ids

    def _power_series(
        self,
        entity_id: str | None,
        configured_mode: str,
        samples: dict[str, list[tuple[float, float]]],
        end_epoch: float | None = None,
    ) -> tuple[list[tuple[float, float]], SourceKind]:
        """A sensor's samples as a kW series, and whether they came from power or a counter.

        A counter's last reading is held to ``end_epoch`` while the sensor still
        reports a number, so a counter that never ticked reads 0 kW rather than
        no series (see ``counter_power``).
        """
        pairs = samples.get(entity_id or "") or []
        state = self.hass.states.get(entity_id) if entity_id else None
        if not pairs or state is None:
            return [], "ac"
        mode = self._resolve_input_mode(state, configured_mode)
        if mode.startswith("power"):
            return [(t, self._to_kw(v, mode)) for t, v in pairs], "ac"
        hold_to = end_epoch if end_epoch is not None and _is_number(state.state) else None
        return counter_power([(t, self._to_kwh(max(0.0, v), mode)) for t, v in pairs], end=hold_to), "counter"

    @staticmethod
    def _paired_samples(
        mppts: list[MpptTracker] | None, samples: dict[str, list[tuple[float, float]]]
    ) -> dict[str, tuple[Samples, Samples]]:
        """``{voltage entity: (voltage samples, current samples)}`` for each paired tracker.

        A configured pair with no samples is kept with empty series, so the voltage
        model reads the slot as unknown rather than judging the other trackers alone.
        """
        return {
            str(m["voltage_sensor"]): (
                samples.get(str(m["voltage_sensor"])) or [],
                samples.get(str(m["current_sensor"])) or [],
            )
            for m in mppts or []
            if m.get("voltage_sensor") and m.get("current_sensor")
        }

    @staticmethod
    def _tracker_pairs(
        mppts: list[MpptTracker] | None, samples: dict[str, list[tuple[float, float]]]
    ) -> list[tuple[Samples, Samples]]:
        out: list[tuple[Samples, Samples]] = []
        for m in mppts or []:
            v_id, i_id = m.get("voltage_sensor"), m.get("current_sensor")
            if v_id and i_id and samples.get(v_id) and samples.get(i_id):
                out.append((samples[v_id], samples[i_id]))
        return out

    def _gate_arrays(
        self, opts: dict[str, Any], samples: dict[str, list[tuple[float, float]]], end_epoch: float | None = None
    ) -> tuple[dict[str, Samples], dict[str, SourceKind]]:
        """Each configured array's power series, from the best input it has.

        Best first: its DC trackers (V × I); its DC power sensors (``dc_split``);
        its own generation sensor (``direct``, e.g. one microinverter group per
        array). With no arrays configured, the property is one array on the flat
        trackers or the system generation sensor. An array with none of these is
        listed with no samples, which marks the slot ``PARTIAL``.
        """
        arrays: dict[str, Samples] = {}
        kinds: dict[str, SourceKind] = {}
        for group in _site_groups(opts):
            strings = group.get("strings") or []
            if not strings:  # direct: one array, with its own generation sensor.
                site = group.get("site")
                if not site:
                    continue
                pairs = self._tracker_pairs(group.get("mppts"), samples)
                if pairs:
                    arrays[site], kinds[site] = dc_power(pairs), "dc"
                else:
                    arrays[site], kinds[site] = self._power_series(
                        group.get("ac_sensor"), group.get("ac_mode", DEFAULT_PV_INPUT_MODE), samples, end_epoch
                    )
                continue
            for string in strings:  # dc_split: arrays sharing one inverter.
                site = string.get("site")
                if not site:
                    continue
                pairs = self._tracker_pairs(string.get("mppts"), samples)
                if pairs:
                    arrays[site], kinds[site] = dc_power(pairs), "dc"
                    continue
                dc_ids = [
                    *(string.get("dc_sensors") or []),
                    *([string["dc_sensor"]] if string.get("dc_sensor") else []),
                ]
                dc_series = [self._power_series(e, DEFAULT_PV_INPUT_MODE, samples, end_epoch)[0] for e in dc_ids]
                arrays[site] = _sum_series(dc_series) if dc_series and all(dc_series) else []
                kinds[site] = "dc"
        if arrays:
            return arrays, kinds
        pairs = self._tracker_pairs(self._property_trackers(opts), samples)
        if pairs:
            return {DEFAULT_SITE_ID: dc_power(pairs)}, {DEFAULT_SITE_ID: "dc"}
        series, kind = self._power_series(
            opts.get(CONF_PV_ACTUAL_SENSOR),
            opts.get(CONF_PV_ACTUAL_INPUT_MODE, DEFAULT_PV_INPUT_MODE),
            samples,
            end_epoch,
        )
        return ({DEFAULT_SITE_ID: series}, {DEFAULT_SITE_ID: kind}) if series else ({}, {})

    def _array_orientation(self, opts: dict[str, Any], site: str) -> tuple[float, float] | None:
        """``(tilt, internal azimuth)`` for an array, from discovery or, for the property, the options."""
        meta = next((s for s in self._sites if s.get("resource_id") == site), None)
        if meta and meta.get("tilt") is not None and meta.get("azimuth") is not None:
            return float(meta["tilt"]), panel_azimuth_to_internal(float(meta["azimuth"]))
        if site == DEFAULT_SITE_ID and opts.get(CONF_TILT) is not None:
            return float(opts[CONF_TILT]), panel_azimuth_to_internal(float(opts.get(CONF_AZIMUTH, 0.0)))
        return None

    def _clear_sky_poa(self, lat: float, lon: float, orientation: tuple[float, float], t: float) -> float:
        """Clear-sky plane-of-array irradiance (W/m²); only its shape over a slot is used."""
        sun_az, zen = solar_position(int(t), lat, lon)
        ghi = clearsky_ghi(zen)
        if ghi <= 0:
            return 0.0
        tilt, azimuth = orientation
        cos_z = max(math.cos(math.radians(zen)), 0.035)
        beam = (1 - CLEAR_DIFFUSE_SHARE) * cos_incidence(tilt, azimuth, zen, sun_az) / cos_z
        sky = CLEAR_DIFFUSE_SHARE * (1 + math.cos(math.radians(tilt))) / 2
        return ghi * (beam + sky)

    async def _async_slot_gate(
        self,
        opts: dict[str, Any],
        samples: dict[str, list[tuple[float, float]]],
        start_epoch: int,
        end_epoch: int,
        zenith: float,
        export_entity: str,
    ) -> tuple[StoreRecord, dict[str, float]]:
        """The slot's gate measures: ``(property-wide columns, {site: shade_dip_s})``.

        Never raises: a failure is logged and the slot keeps its unknown defaults,
        because a record-only measure must not cost the row it rides on.
        """
        lat = float(opts.get(CONF_LATITUDE, -37.9))
        lon = float(opts.get(CONF_LONGITUDE, 145.0))
        limit_kw = self._resolve_export_limit(opts)
        clip = float(opts.get(CONF_CLIPPING_THRESHOLD, DEFAULT_CLIPPING_THRESHOLD))
        temp = self._weather.get("temp")
        ghi = self._irradiance.get("ghi")
        cs_mid = clearsky_ghi(zenith)
        kt = (float(ghi) / cs_mid) if ghi and cs_mid >= KT_GHI_CS_FLOOR else None

        def run() -> tuple[StoreRecord, dict[str, float], StepMeasures, bool]:
            # Everything that walks the slot's samples runs here, in the executor:
            # the V x I products, the counter-to-power conversions and the step inputs
            # are each O(samples), and a slot of 1 Hz inputs is ~12k of them.
            arrays, kinds = self._gate_arrays(opts, samples, float(end_epoch))
            orientations = {site: self._array_orientation(opts, site) for site in arrays}
            has_shape = bool(arrays) and all(orientations.values())
            export, export_kind = self._power_series(
                export_entity,
                str(opts.get(CONF_PV_EXPORT_INPUT_MODE, DEFAULT_PV_INPUT_MODE)),
                samples,
                float(end_epoch),
            )
            # The voltage model judges each inverter's trackers together, as the off-MPP
            # walk does: a limit moves every tracker on one inverter, not across two.
            inverters = [self._paired_samples(mppts, samples) for mppts, _sites in self._offmpp_tracker_sets(opts)]
            net_w, gen_w, gen_from_sensor = self._step_inputs(opts, samples)
            tracker_volts = [pair[0] for pair in self._paired_samples(self._property_trackers(opts), samples).values()]
            total_orientation = self._array_orientation(opts, DEFAULT_SITE_ID) or next(
                (o for o in orientations.values() if o), None
            )

            def shape(site: str, t: float) -> float:
                orientation = orientations.get(site)
                assert orientation is not None  # Only passed when every array has one.
                return self._clear_sky_poa(lat, lon, orientation, t)

            measures = measure_slot(
                float(start_epoch),
                float(end_epoch),
                arrays,
                kinds,
                shape if has_shape else None,
                export=export or None,
                export_kind=export_kind,
                export_limit_kw=limit_kw,
                clipping_threshold=clip,
                low_sun=(90.0 - zenith) < GATE_LOW_SUN_ELEVATION,
            )
            voltage: SlotVoltage = {"vexcess_s": -1.0, "vratio_p50": -1.0, "vratio_p90": -1.0, "ready": False}
            if temp is not None and kt is not None and total_orientation is not None:
                orientation = total_orientation
                voltage = _worst_inverter(
                    [
                        evaluate_slot(
                            float(start_epoch),
                            float(end_epoch),
                            trackers,
                            float(temp),
                            lambda t: kt * self._clear_sky_poa(lat, lon, orientation, t),
                            self._vmodel,
                            export or None,
                            limit_kw,
                        )
                        for trackers in inverters
                        if trackers
                    ]
                )
            steps = measure_steps(float(start_epoch), float(end_epoch), net_w, gen_w, tracker_volts)
            flags = measures["gate_flags"] | (int(GateFlag.VMODEL_READY) if voltage["ready"] else 0)
            if steps["gen_steps"] >= 0:
                flags |= int(GateFlag.NET_SERIES) | (int(GateFlag.GEN_SENSOR) if gen_from_sensor else 0)
            prop: StoreRecord = {
                "sky_dip_s": measures["sky_dip_s"],
                "sky_dip_runs": float(measures["sky_dip_runs"]),
                "export_pinned_s": measures["export_pinned_s"],
                "sample_gap_s": measures["sample_gap_s"],
                "gate_flags": int(flags),
                "vexcess_s": float(voltage["vexcess_s"]),
                "vratio_p50": float(voltage["vratio_p50"]),
                "vratio_p90": float(voltage["vratio_p90"]),
                "gen_steps": float(steps["gen_steps"]),
                "held_steps": float(steps["held_steps"]),
                "regulated_steps": float(steps["regulated_steps"]),
                "cut_steps": float(steps["cut_steps"]),
            }
            return prop, dict(measures["shade_dip_s"]), steps, gen_from_sensor

        try:
            prop, shade, steps, gen_from_sensor = await self.hass.async_add_executor_job(run)
        except Exception as exc:  # noqa: BLE001 — record-only: never cost the row
            _LOGGER.debug("Slot gate measures unavailable: %s", exc)
            return {}, {}
        self._check_step_inputs(opts, steps, gen_from_sensor)
        self._gate_latest = {
            "period_end_epoch": end_epoch,
            **prop,
            "shade_dip_s": shade,
            "step_input_gap_s": {"grid": steps["net_gap_s"], "generation": steps["gen_gap_s"]},
        }
        self._vmodel_store.async_delay_save(self._vmodel_data, VMODEL_SAVE_DELAY_S)
        return prop, shade

    def _step_inputs(
        self, opts: dict[str, Any], samples: dict[str, list[tuple[float, float]]]
    ) -> tuple[list[tuple[float, float]] | None, list[tuple[float, float]] | None, bool]:
        """Grid and generation power in W for the step counts, and whether generation came from the sensor.

        Both must be power readings: an energy counter is differenced over at least
        300 s, far coarser than a step, so it yields ``None``. Grid power is returned
        import-positive, flipped when the sensor is set as reporting export positive.
        Generation falls back to the property's DC trackers (V x I) when no generation
        sensor is configured.
        """

        def power_w(entity_id: Any) -> list[tuple[float, float]] | None:
            if not entity_id:
                return None
            series, kind = self._power_series(str(entity_id), DEFAULT_PV_INPUT_MODE, samples)
            return [(t, kw * 1000.0) for t, kw in series] if series and kind == "ac" else None

        net_w = power_w(opts.get(CONF_GRID_POWER_SENSOR))
        if net_w and opts.get(CONF_GRID_POWER_EXPORT_POSITIVE):
            net_w = [(t, -w) for t, w in net_w]
        if opts.get(CONF_GENERATION_POWER_SENSOR):
            return net_w, power_w(opts.get(CONF_GENERATION_POWER_SENSOR)), True
        pairs = self._tracker_pairs(self._property_trackers(opts), samples)
        return net_w, (dc_power(pairs) or None) if pairs else None, False

    def _check_step_inputs(self, opts: dict[str, Any], steps: StepMeasures, gen_from_sensor: bool) -> None:
        """Raise, or clear, the "updates too slowly" issue for each configured step input.

        Judged on the median of the last ``STEP_INPUT_CHECK_SLOTS`` slots in which the
        input reported at least twice, so one quiet slot (a flat reading the recorder
        did not log) neither raises nor clears it.
        """
        generation = opts.get(CONF_GENERATION_POWER_SENSOR) if gen_from_sensor else None
        inputs = (
            (CONF_GRID_POWER_SENSOR, opts.get(CONF_GRID_POWER_SENSOR), steps["net_gap_s"]),
            (CONF_GENERATION_POWER_SENSOR, generation, steps["gen_gap_s"]),
        )
        for key, entity_id, gap in inputs:
            issue_id = f"{ISSUE_STEP_INPUT_SLOW}_{key}"
            if not entity_id:
                self._step_input_gaps.pop(key, None)
                ir.async_delete_issue(self.hass, DOMAIN, issue_id)
                continue
            if gap is None:
                continue
            recent = self._step_input_gaps.setdefault(key, deque(maxlen=STEP_INPUT_CHECK_SLOTS))
            recent.append(gap)
            if len(recent) < STEP_INPUT_CHECK_SLOTS:
                continue
            typical = statistics.median(recent)
            if typical > STEP_INPUT_MAX_GAP_S:
                ir.async_create_issue(
                    self.hass,
                    DOMAIN,
                    issue_id,
                    is_fixable=False,
                    severity=ir.IssueSeverity.WARNING,
                    translation_key=ISSUE_STEP_INPUT_SLOW,
                    translation_placeholders={"entity": str(entity_id), "interval": str(round(typical))},
                )
            else:
                ir.async_delete_issue(self.hass, DOMAIN, issue_id)

    def _existing_backup(self) -> str | None:
        """The pre-migration backup's path, when one is on disk."""
        path = getattr(self._db, "backup_path", None)
        return path if isinstance(path, str) and os.path.exists(path) else None

    def _vmodel_data(self) -> dict[str, Any]:
        return {"model": self._vmodel.to_dict(), "last_decay": self._vmodel_last_decay}

    def _maybe_decay_vmodel(self, now_epoch: int) -> None:
        """Fade the voltage model's evidence once a day, so it follows the season."""
        if self._vmodel_last_decay and now_epoch - self._vmodel_last_decay < 86400:
            return
        if self._vmodel_last_decay:
            self._vmodel.decay(VMODEL_FORGET)
        self._vmodel_last_decay = now_epoch

    async def async_compact_database(self) -> dict[str, Any]:
        """Drop the legacy table once both schemas agree (the ``compact_database`` action).

        Raises:
            ServiceValidationError: If the database is off, or the store refuses
                (already compacted, not yet migrated, or the schemas disagree).
        """
        if self._db is None:
            raise ServiceValidationError(translation_domain=DOMAIN, translation_key="database_disabled")
        result = await self._db.async_compact()
        if not result.get("compacted"):
            raise ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key="compact_refused",
                translation_placeholders={"reason": str(result.get("reason", ""))},
            )
        self._db_record_count = await self._db.async_get_record_count()
        return result

    def _read_site_dc_telemetry(
        self, opts: dict[str, Any], hist: dict[str, list[float]]
    ) -> dict[str, tuple[float, float, float, float]]:
        """Per-site MPPT DC telemetry for curtailment-detection capture.

        Aggregates each site's ``mppts`` list (paired voltage/current trackers,
        from its single-site group or apportioned string in ``CONF_SITE_GROUPS``)
        over the interval via ``hist``. Returns ``site → (v1, i1, v2, i2)``; sites
        with no configured tracker are absent. Banked now for a later off-MPP
        detector.
        """
        out: dict[str, tuple[float, float, float, float]] = {}

        def _capture(site: str | None, cfg: SiteGroup | SiteString) -> None:
            if not site:
                return
            t = self._read_mppt_telemetry(cfg.get("mppts"), hist)
            if t is not None:
                out[site] = t

        for group in _site_groups(opts):
            _capture(group.get("site"), group)  # single-site group
            for s in group.get("strings") or []:  # apportioned per-MPPT strings
                _capture(s.get("site"), s)
        return out

    def _total_forecast_for_period(self, start_epoch: int) -> tuple[float, float, float]:
        """Return (pv_estimate, pv_estimate10, pv_estimate90) for the property total.

        Reads the property-wide ``detailedForecast`` attribute off the base
        ``forecast_today`` sensor and picks the slot matching the measured
        interval's start — the same documented source the per-site path uses, just
        without a site suffix. Preferred over the base coordinator's in-memory
        ``pv_estimate`` key (which newer base versions don't expose), so the
        ``_total`` row gets a real forecast instead of zeros.
        """
        return self._forecast_slot("detailedForecast", start_epoch)

    async def _fetch_undampened_estimate(self, site: str, slot_start_epoch: int) -> float:
        """Return the base's pre-dampening ``pv_estimate`` (avg kW) for one half-hour slot.

        Every other ``pv_estimate`` here comes from the base's ``detailedForecast``,
        which the base builds from its *dampened* forecast set — already multiplied by
        the factors this integration pushed. Using that as the shading ratio's
        denominator measures output against a forecast we ourselves corrected, a
        feedback loop that settles at the square root of the true ratio (issue #50).
        The base's ``query_forecast_data`` action exposes the undampened series, so the
        stored ratio can be anchored to a forecast our dampening never touched.

        Args:
            site: A Solcast ``resource_id``, or ``DEFAULT_SITE_ID`` for the property total.
            slot_start_epoch: Start of the half-hour slot, snapped to the boundary.

        Returns:
            The undampened average kW, or ``0.0`` when the base cannot answer — an
            older base without the action, a slot outside the ~28 days of undampened
            data it retains, or a malformed response. Callers store the 0 and
            ``compute_dampening`` falls back to the dampened figure.
        """
        if not self.hass.services.has_service(BASE_DOMAIN, "query_forecast_data"):
            return 0.0
        # The action maps underscores to hyphens in the site id, so '_total' would
        # become a bogus '-total'; the property total is spelled 'all' instead.
        target = "all" if site == DEFAULT_SITE_ID else site
        start = datetime.fromtimestamp(slot_start_epoch, tz=UTC)
        try:
            response = await self.hass.services.async_call(
                BASE_DOMAIN,
                "query_forecast_data",
                {
                    "start_date_time": start,
                    "end_date_time": start + timedelta(seconds=1800),
                    "undampened": True,
                    "site": target,
                },
                blocking=True,
                return_response=True,
            )
        except Exception as exc:  # noqa: BLE001 — the base raises several unrelated types.
            _LOGGER.debug("Undampened forecast unavailable for %s: %s", target, exc)
            return 0.0

        # The action's payload is raw JSON to the type checker, so every hop is
        # narrowed rather than trusted; period_start arrives as a real datetime
        # because the call is in-process.
        rows = (response or {}).get("data")
        if not isinstance(rows, (list, tuple)):
            return 0.0
        for row in rows:
            if not isinstance(row, dict):
                continue
            period_start = row.get("period_start")
            estimate = row.get("pv_estimate")
            if not isinstance(period_start, datetime) or not isinstance(estimate, (int, float, str)):
                continue
            if int(period_start.timestamp()) != slot_start_epoch:
                continue
            try:
                return float(estimate)
            except (TypeError, ValueError):
                return 0.0
        return 0.0

    def _site_forecast_for_period(self, resource_id: str, start_epoch: int) -> tuple[float, float, float]:
        """Return (pv_estimate, pv_estimate10, pv_estimate90) for a site's slot.

        Reads the per-site ``detailedForecast-<resource_id>`` attribute off the base
        ``forecast_today`` sensor. Base versions vary in how they key the attribute, so
        three forms are tried in order: the hyphenated id, an underscore separator with
        the hyphenated id, and — what current base versions actually emit — an
        underscore separator with the id's own hyphens replaced by underscores
        (e.g. ``detailedForecast_8be0_533e_baad_4841``).
        """
        est = self._forecast_slot(f"detailedForecast-{resource_id}", start_epoch)
        if est == (0.0, 0.0, 0.0):
            est = self._forecast_slot(f"detailedForecast_{resource_id}", start_epoch)
        if est == (0.0, 0.0, 0.0):
            rid_underscored = resource_id.replace("-", "_")
            if rid_underscored != resource_id:
                est = self._forecast_slot(f"detailedForecast_{rid_underscored}", start_epoch)
        if est != (0.0, 0.0, 0.0):
            return est
        # The base integration exposes no per-site detailedForecast on this install,
        # so per-site pv_estimate would be zero and per-site dampening could never
        # form a ratio. Fall back to apportioning the property-wide forecast by this
        # site's capacity share (item 1 P0) — valid only at a shared orientation.
        return self._apportion_total_forecast(resource_id, start_epoch)

    def _apportion_total_forecast(self, resource_id: str, start_epoch: int) -> tuple[float, float, float]:
        """Per-site forecast from the property total, split by capacity share.

        Capacity-share apportionment of a half-hourly forecast assumes the same
        forecast-per-kW shape across arrays, which holds only when they share an
        azimuth. When azimuths diverge beyond ``APPORTION_AZIMUTH_TOL`` the arrays
        peak at different times, so a per-slot split would invent phantom timing
        differences and corrupt per-site dampening — apportionment is skipped and
        the per-site forecast stays unset (zeros), the pre-existing behaviour.

        Returns the apportioned ``(pv_estimate, pv_estimate10, pv_estimate90)`` (avg
        kW over the half-hour), or zeros when apportionment is unavailable or unsafe.
        """
        sites = self._sites
        if len(sites) < 2:
            return 0.0, 0.0, 0.0
        site = next((s for s in sites if s.get("resource_id") == resource_id), None)
        if site is None:
            return 0.0, 0.0, 0.0
        azimuths = [float(s.get("azimuth") or 0.0) for s in sites]
        if _azimuth_spread(azimuths) > APPORTION_AZIMUTH_TOL:
            _LOGGER.debug(
                "Per-site forecast apportionment skipped: array azimuths diverge by %.0f° (> %.0f°)",
                _azimuth_spread(azimuths),
                APPORTION_AZIMUTH_TOL,
            )
            return 0.0, 0.0, 0.0
        total_cap = sum(float(s.get("capacity") or 0.0) for s in sites)
        site_cap = float(site.get("capacity") or 0.0)
        if total_cap <= 0.0 or site_cap <= 0.0:
            return 0.0, 0.0, 0.0
        total = self._total_forecast_for_period(start_epoch)
        if total == (0.0, 0.0, 0.0):
            return 0.0, 0.0, 0.0
        share = site_cap / total_cap
        return total[0] * share, total[1] * share, total[2] * share

    def _resolve_base_forecast_entity(self) -> str | None:
        """Locate the base integration's forecast-today sensor, language-independently.

        The base integration names its sensors with ``has_entity_name`` +
        ``translation_key``, so HA slugifies the object_id from the *translated*
        friendly name in the active language. On non-English installs the English
        id ``sensor.solcast_pv_forecast_forecast_today`` therefore does not exist
        (issue #41), and a name-based lookup silently returns ``None`` — zeroing
        every forecast column and starving per-site dampening/tuning.

        The ``detailedForecast`` attribute *keys* are not translated, so the
        sensor is instead identified by carrying one (mirroring how
        ``discover_sites`` keys RooftopSensors off the untranslated
        ``resource_id`` attribute). Both the bare property-wide ``detailedForecast``
        and the per-site ``detailedForecast-<resource_id>`` / underscore variants
        count, since some base installs expose only per-site detail. The resolved
        id is cached and re-resolved if the entity later disappears.

        Returns:
            The base forecast-today ``entity_id``, or ``None`` if no candidate is
            present yet (e.g. before the base's first successful poll).
        """

        def _has_detailed_forecast(state: State) -> bool:
            return any(key.startswith("detailedForecast") for key in state.attributes)

        cached = self._base_forecast_entity_id
        if cached is not None:
            state = self.hass.states.get(cached)
            if state is not None and _has_detailed_forecast(state):
                return cached
            # Cache is stale (entity removed or renamed); fall through to re-resolve.
            self._base_forecast_entity_id = None

        # Fast path: the canonical English id on an English install.
        canonical = "sensor.solcast_pv_forecast_forecast_today"
        state = self.hass.states.get(canonical)
        if state is not None and _has_detailed_forecast(state):
            self._base_forecast_entity_id = canonical
            return canonical

        # Language-independent path: find the sensor carrying a (untranslated)
        # ``detailedForecast`` attribute. Only the base forecast-today sensor
        # exposes these keys.
        for candidate in self.hass.states.async_all("sensor"):
            if _has_detailed_forecast(candidate):
                self._base_forecast_entity_id = candidate.entity_id
                _LOGGER.debug("Resolved base forecast sensor to %s", candidate.entity_id)
                return candidate.entity_id

        return None

    def _forecast_slot(self, attr_name: str, start_epoch: int) -> tuple[float, float, float]:
        """Pick the ``detailedForecast`` slot closest to ``start_epoch``.

        ``attr_name`` selects the property-wide (``detailedForecast``) or per-site
        (``detailedForecast-<resource_id>``) series on the base ``forecast_today``
        sensor. Values are already average kW over the half-hour, matching
        ``pv_actual``. Returns zeros if the attribute is absent or no slot falls
        within half a slot (900 s) of the measured interval's start.
        """
        entity_id = self._resolve_base_forecast_entity()
        if entity_id is None:
            return 0.0, 0.0, 0.0
        state = self.hass.states.get(entity_id)
        if state is None:
            return 0.0, 0.0, 0.0
        series = state.attributes.get(attr_name)
        if not series:
            return 0.0, 0.0, 0.0

        best: dict[str, Any] | None = None
        best_delta: float | None = None
        for entry in series:
            ts = self._period_start_epoch(entry.get("period_start"))
            if ts is None:
                continue
            delta = abs(ts - start_epoch)
            if best_delta is None or delta < best_delta:
                best_delta = delta
                best = entry
        if best is None or best_delta is None or best_delta > 900:
            # The base integration stores period_start as datetime objects, not
            # ISO strings, in the in-memory attribute; a parse miss here silently
            # zero-fills the forecast columns, so log it loudly when a populated
            # series produces no usable slot.
            _LOGGER.debug(
                "%s: no forecast slot within 900s of %s (%d entries)",
                attr_name,
                start_epoch,
                len(series),
            )
            return 0.0, 0.0, 0.0

        def _f(key: str) -> float:
            try:
                return float(best.get(key, 0) or 0)
            except (ValueError, TypeError):
                return 0.0

        return _f("pv_estimate"), _f("pv_estimate10"), _f("pv_estimate90")

    @staticmethod
    def _period_start_epoch(period_start: Any) -> float | None:
        """Epoch seconds for a detailedForecast ``period_start``, or None.

        The base integration stores ``period_start`` as a timezone-aware
        ``datetime`` in the in-memory attribute (HA only stringifies attributes at
        the API/recorder boundary), but it can also arrive as an ISO 8601 string or
        a raw epoch. Handle all three; a naive datetime/string is assumed UTC.
        """
        if period_start in (None, ""):
            return None
        if isinstance(period_start, datetime):
            dt = period_start
        elif isinstance(period_start, (int, float)):
            return float(period_start)
        elif isinstance(period_start, str):
            try:
                dt = datetime.fromisoformat(period_start)
            except ValueError:
                return None
        else:
            return None
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=UTC)
        return dt.timestamp()

    def _dampening_due(self, now_epoch: int) -> bool:
        """Whether the dampening run is due this update.

        Due once ``DAMPENING_INTERVAL_HOURS`` have passed, and also on the first update
        after the base's automatic dampening is turned off while it was blocking our
        push: turning it off empties the base's dampening table, so waiting out the
        interval would leave the forecast undampened for up to six hours.

        Args:
            now_epoch: The current update's period end, in epoch seconds.

        Returns:
            True when ``_run_dampening`` should run now.
        """
        if self._base_auto_dampen_blocked and not self._read_base_auto_dampen():
            return True
        return now_epoch - self._last_dampening_ts >= DAMPENING_INTERVAL_HOURS * 3600

    def _read_base_auto_dampen(self) -> bool:
        """True if the base integration's automatic dampening is enabled.

        While on, the base rejects manual `set_dampening` calls, so the enhanced
        integration must not push.
        """
        try:
            for entry in self.hass.config_entries.async_entries(BASE_DOMAIN):
                if entry.options.get("auto_dampen"):
                    return True
        except Exception:  # noqa: BLE001
            pass
        return False

    def _check_capacity_is_ac(self, opts: dict[str, Any]) -> None:
        """Flag a stored capacity that looks like a DC (module) rating.

        Before 1.10.1 the field was labelled "System capacity (kW DC)" while its only
        consumer compares it against AC power on both sides, so anyone who entered the
        figure the label asked for has had an inert clipping filter (issue #59).
        ``_capacity_kw`` now prefers Solcast's discovered AC ``capacity``, which repairs
        the behaviour silently — but the stored number stays wrong and would take over
        again if discovery ever lapsed, so say so rather than fixing it invisibly.

        Only raised on evidence: it needs a discovered AC rating to compare against.
        Discovery comes from the base integration's rooftop sensors, and the manifest
        hard-depends on that integration, so in practice it is almost always present.
        """
        configured = opts.get(CONF_CAPACITY_KW)
        discovered = self._discovered_capacity()
        if configured is None or discovered is None or discovered <= 0:
            ir.async_delete_issue(self.hass, DOMAIN, ISSUE_CAPACITY_LOOKS_DC)
            return
        try:
            entered = float(configured)
        except (TypeError, ValueError):
            ir.async_delete_issue(self.hass, DOMAIN, ISSUE_CAPACITY_LOOKS_DC)
            return
        if entered <= discovered * CAPACITY_DC_SUSPECT_RATIO:
            ir.async_delete_issue(self.hass, DOMAIN, ISSUE_CAPACITY_LOOKS_DC)
            return
        _LOGGER.warning(
            "Configured system capacity %.2f kW is above the inverter AC rating Solcast "
            "reports (%.2f kW) — it looks like a DC (panel) figure. Solcast's AC value is "
            "being used for clipping detection; update the option so the two agree.",
            entered,
            discovered,
        )
        ir.async_create_issue(
            self.hass,
            DOMAIN,
            ISSUE_CAPACITY_LOOKS_DC,
            is_fixable=False,
            severity=ir.IssueSeverity.WARNING,
            translation_key=ISSUE_CAPACITY_LOOKS_DC,
            translation_placeholders={
                "configured": f"{entered:.2f}",
                "discovered": f"{discovered:.2f}",
            },
        )

    def _raise_granular_issue(self) -> None:
        """Surface a base granular-dampening conflict as a repair issue."""
        ir.async_create_issue(
            self.hass,
            DOMAIN,
            ISSUE_GRANULAR_CONFLICT,
            is_fixable=False,
            severity=ir.IssueSeverity.WARNING,
            translation_key=ISSUE_GRANULAR_CONFLICT,
        )

    def _read_base_granular_factors(self) -> dict[str, Any] | None:
        """The base's granular dampening table, or ``None`` when it can't be read.

        Reached via the base's own runtime data (``entry.runtime_data.coordinator
        .solcast.dampening.factors``) rather than by reading its JSON file, so there is
        no blocking I/O and no path guessing. Every hop is defensive: this is another
        integration's internals and may move between releases, in which case we simply
        skip the conflict check rather than break the push.
        """
        try:
            for entry in self.hass.config_entries.async_entries(BASE_DOMAIN):
                factors = getattr(
                    getattr(getattr(getattr(entry, "runtime_data", None), "coordinator", None), "solcast", None),
                    "dampening",
                    None,
                )
                table = getattr(factors, "factors", None)
                if isinstance(table, dict):
                    return table
        except Exception:  # noqa: BLE001
            pass
        return None

    @staticmethod
    def _foreign_factor_counts(factors: dict[str, Any] | None, own_ids: list[str]) -> set[int]:
        """Factor counts held by base granular entries other than the sites we push.

        Our own entries are excluded because the push is about to overwrite them: an
        install upgrading from hourly pushes holds its own 24-factor entries, and
        treating those as a clash would block the first 48-factor push for good.
        Keys are compared the way the base stores them (lowercase, hyphenated).
        """
        if not factors:
            return set()
        own = {rid.lower().replace("_", "-") for rid in own_ids}
        return {
            len(v)
            for k, v in factors.items()
            if isinstance(v, (list, tuple)) and str(k).lower().replace("_", "-") not in own
        }

    def _granular_conflict(self, factors: dict[str, Any] | None, own_ids: list[str] | None = None) -> str | None:
        """Detect a base granular-dampening table that breaks our per-site push.

        Args:
            factors: The base's granular table, or None when unreadable.
            own_ids: The resource_ids this cycle pushes to.

        Returns:
            ``"all_key"``, ``"length_mismatch"`` or ``None``. See
            ``BASE_GRANULAR_ALL_KEY`` for why each matters.
        """
        if not factors:
            return None
        if BASE_GRANULAR_ALL_KEY in factors:
            return "all_key"
        foreign = self._foreign_factor_counts(factors, own_ids or [])
        if len(foreign) > 1 or foreign - {HOURLY_FACTOR_COUNT, PUSH_FACTOR_COUNT}:
            return "length_mismatch"
        return None

    def _push_factor_count(self, factors: dict[str, Any] | None, own_ids: list[str]) -> int:
        """How many factors to push: 48, unless entries we don't manage hold 24.

        The base discards its whole granular table when sites disagree on count, so a
        hand-maintained hourly entry for another site forces us to match it.

        Args:
            factors: The base's granular table, or None when unreadable.
            own_ids: The resource_ids this cycle pushes to.

        Returns:
            ``PUSH_FACTOR_COUNT`` or ``HOURLY_FACTOR_COUNT``.
        """
        if self._foreign_factor_counts(factors, own_ids) == {HOURLY_FACTOR_COUNT}:
            return HOURLY_FACTOR_COUNT
        return PUSH_FACTOR_COUNT

    def _resolve_export_limit(self, opts: dict[str, Any]) -> float:
        """Export limit in force, in kW: the base's ``site_export_limit`` when above 0, else the manual option.

        0 means no limit is configured. Shared by tuning, dampening and the per-row
        stamp, so all three judge a slot against the same ceiling.
        """
        limit = self._read_base_export_limit()
        if limit is None:
            limit = float(opts.get(CONF_EXPORT_LIMIT_KW, DEFAULT_EXPORT_LIMIT_KW))
        return limit

    def _read_base_export_limit(self) -> float | None:
        """Property-wide export limit in kW from the base config entry, or None.

        Base stores ``site_export_limit`` (historically in Watts). Values above 100
        are treated as Watts and scaled to kW; realistic kW limits are well under
        that. Returns None when unset so the manual option can take over.

        The base writes ``0.0`` into every new entry and allows a limit above 0 only
        together with an export entity, so 0 is its "unset" and is treated as such.
        Taking it as the answer shadowed the manual option and stamped every row as
        unknown on a fresh base install that kept the default.
        """
        try:
            for entry in self.hass.config_entries.async_entries(BASE_DOMAIN):
                raw = entry.options.get("site_export_limit")
                if raw is None or raw == "":
                    continue
                limit = float(raw)
                if limit <= 0:
                    continue
                if limit > 100:
                    limit = limit / 1000.0
                _LOGGER.debug("Base site_export_limit=%s → %.3f kW", raw, limit)
                return limit
        except Exception:  # noqa: BLE001
            pass
        return None

    def _discovered_capacity(self, site: DiscoveredSite | None = None) -> float | None:
        """Inverter AC capacity in kW from Solcast's discovered sites, or None.

        Solcast's rooftop payload distinguishes two capacities: ``capacity`` is the
        total **inverter nameplate (AC)** rating — the system's highest potential
        output before any export limit — while ``capacity_dc`` is the module (DC)
        rating, normally the larger of the two. The clipping filter compares
        ``capacity × clipping_threshold`` against measured AC output and Solcast's
        AC forecast on both sides, so ``capacity`` is the field it needs; feeding it
        a DC figure on a DC-oversized array puts the threshold above anything the
        inverter can physically emit and the filter never fires (issue #59).

        Pass ``site`` for one array's rating, or omit it for the property-wide sum.
        Returns None when nothing usable was discovered, so the manually entered
        option can take over.
        """
        try:
            if site is not None:
                capacity = float(site.get("capacity") or 0.0)
                return capacity if capacity > 0 else None
            total = sum(float(s.get("capacity") or 0.0) for s in self._sites)
            return total if total > 0 else None
        except (TypeError, ValueError):
            return None

    def _capacity_kw(self, opts: dict[str, Any], site: DiscoveredSite | None = None) -> float:
        """Resolve the AC capacity used as the clipping ceiling, discovery first."""
        discovered = self._discovered_capacity(site)
        if discovered is not None:
            return discovered
        return float(opts.get(CONF_CAPACITY_KW, DEFAULT_CAPACITY_KW))

    def _safe_read_sensor(self, entity_id: str) -> float:
        if not entity_id:
            return 0.0
        state = self.hass.states.get(entity_id)
        if state is None or state.state in ("unavailable", "unknown", ""):
            return 0.0
        try:
            val = float(state.state)
            return max(0.0, val)
        except (ValueError, TypeError):
            return 0.0

    @staticmethod
    def _resolve_input_mode(state: State, configured: str) -> str:
        """Resolve an explicit input mode, or auto-detect it from the sensor.

        Detection is **unit-first**: a ``Wh``/``kWh``/``MWh`` unit is a cumulative
        energy counter (read as a delta over the interval — the recommended input),
        and a ``W``/``kW`` unit is an averaged-power reading (a rolling
        ``mean_linear`` helper, read directly). The unit is authoritative because a
        counter that omits ``state_class`` must not be mistaken for instantaneous
        power — that was the previous behaviour and it silently read a lifetime
        ``kWh`` total as a giant ``kW`` value. ``state_class`` is only consulted as a
        fallback when the unit is missing or unrecognised.
        """
        if configured and configured != "auto":
            return configured
        attrs = state.attributes
        unit = str(attrs.get("unit_of_measurement") or "").strip().lower()
        if unit.endswith("wh"):  # wh / kwh / mwh → cumulative energy counter
            if unit == "wh":
                return "energy_wh"
            if unit == "mwh":
                return "energy_mwh"
            return "energy_kwh"
        if unit.endswith("w"):  # w / kw → averaged power (rolling mean_linear)
            return "power_w" if unit == "w" else "power_kw"
        # Unit missing/unrecognised — fall back to the state_class hint.
        state_class = attrs.get("state_class")
        if state_class in ("total", "total_increasing"):
            return "energy_kwh"
        return "power_kw"

    @staticmethod
    def _to_kwh(value: float, mode: str) -> float:
        if mode == "energy_wh":
            return value / 1000.0
        if mode == "energy_mwh":
            return value * 1000.0
        return value  # energy_kwh

    @staticmethod
    def _to_kw(value: float, mode: str) -> float:
        if mode == "power_w":
            return value / 1000.0
        return value  # power_kw

    def _read_pv_value(
        self,
        entity_id: str,
        configured_mode: str,
        key: str,
        now_epoch: int,
    ) -> tuple[float, int | None]:
        """Read a PV sensor as average kW.

        Returns ``(value_kw, interval_start_epoch)``. Power-mode sensors are
        expected to be **pre-averaged** (a rolling ``mean_linear`` statistics
        helper, not a raw instantaneous reading); the value is converted to kW and
        read directly, with start epoch ``None``. For energy-counter sensors —
        the recommended input — the value is the average power over the *actual*
        elapsed interval (``delta_kWh / hours``), making it robust to polling
        drift and to the :00/:30 reset race of boundary-windowed helpers; the
        start epoch is the previous sample time. The first reading
        after setup, a counter reset, a change of entity, or an out-of-band
        interval yields ``0.0`` so it is naturally excluded from tuning/dampening
        (which filter ``pv_actual > 0``).

        The baseline records which entity it came from: baselines are keyed by
        role, so pointing a role at another counter would otherwise book the
        difference between the two totals as one slot's output. It also stays put
        while the slot it opened is still running, so a restart mid-slot does not
        cut short the reading taken at the boundary.
        """
        if not entity_id:
            return 0.0, None
        state = self.hass.states.get(entity_id)
        if state is None or state.state in ("unavailable", "unknown", ""):
            return 0.0, None
        try:
            raw = float(state.state)
        except (ValueError, TypeError):
            return 0.0, None

        mode = self._resolve_input_mode(state, configured_mode)

        if mode.startswith("power"):
            return max(0.0, self._to_kw(raw, mode)), None

        # Energy-counter mode: difference against the stored baseline.
        counter_kwh = self._to_kwh(max(0.0, raw), mode)
        prev = self._energy_baselines.get(key)
        baseline = {"value": counter_kwh, "epoch": int(now_epoch), "entity": entity_id}

        if not isinstance(prev, dict):
            self._set_energy_baseline(key, baseline)
            _LOGGER.debug("Energy baseline seeded for %s; first interval skipped", key)
            return 0.0, None

        # A baseline stored before the entity was recorded has none; it is taken
        # to belong to the current entity, so an upgrade does not lose a slot.
        if prev.get("entity", entity_id) != entity_id:
            self._set_energy_baseline(key, baseline)
            _LOGGER.debug("Energy counter for %s changed to another entity; interval skipped", key)
            return 0.0, None

        prev_epoch = int(prev.get("epoch", 0))
        dt = now_epoch - prev_epoch
        delta = counter_kwh - float(prev.get("value", 0.0))
        slot_open_epoch = now_epoch - now_epoch % (UPDATE_INTERVAL_MINUTES * 60)
        if slot_open_epoch <= prev_epoch <= now_epoch:
            baseline = {**prev, "entity": entity_id}
        if baseline != prev:
            self._set_energy_baseline(key, baseline)
        expected = UPDATE_INTERVAL_MINUTES * 60

        if dt <= 0:
            return 0.0, None
        if delta < 0:
            _LOGGER.debug("Energy counter %s decreased (reset/rollover); interval skipped", key)
            return 0.0, None
        if dt < expected * ENERGY_DT_MIN_FRACTION or dt > expected * ENERGY_DT_MAX_FRACTION:
            _LOGGER.debug("Energy interval for %s was %ss (expected ~%ss); excluded", key, dt, expected)
            return 0.0, None

        avg_kw = delta / (dt / 3600.0)
        return max(0.0, avg_kw), prev_epoch

    def _set_energy_baseline(self, key: str, baseline: dict[str, Any]) -> None:
        """Replace one role's energy-counter baseline and mark the set for saving."""
        self._energy_baselines[key] = baseline
        self._baselines_dirty = True

    async def _save_baselines(self) -> None:
        """Persist energy-counter baselines to disk."""
        try:
            await self._store.async_save(self._energy_baselines)
            self._baselines_dirty = False
        except Exception as exc:  # noqa: BLE001
            _LOGGER.debug("Failed to persist energy baselines: %s", exc)

    def _read_signed_power_kw(self, entity_id: str) -> float:
        """Read a power sensor as signed kW, converted from W when its unit says so.

        Unlike ``_safe_read_sensor`` this keeps the sign. A net battery sensor goes
        negative while discharging, and clamping before the sign convention is
        applied turned a reversed sensor's discharge into "charge" (discussion
        #104). A sensor with an energy unit is not a power reading and reads 0,
        rather than a cumulative kWh total being taken for kW.
        """
        if not entity_id:
            return 0.0
        state = self.hass.states.get(entity_id)
        if state is None or state.state in (STATE_UNAVAILABLE, STATE_UNKNOWN, ""):
            return 0.0
        try:
            raw = float(state.state)
        except (ValueError, TypeError):
            return 0.0
        mode = self._resolve_input_mode(state, DEFAULT_PV_INPUT_MODE)
        if not mode.startswith("power"):
            _LOGGER.debug("Battery sensor %s has an energy unit where power was expected; ignored", entity_id)
            return 0.0
        return self._to_kw(raw, mode)

    def _read_battery(self, opts: dict[str, Any], now_epoch: int) -> float:
        """Average battery charging power in kW, or 0 while idle, discharging or unmapped.

        The averaged sensor takes precedence. The raw fallback is used only when it
        reads 0 or less. ``CONF_BATTERY_REVERSE_SIGN`` flips the signed sensors
        before the clamp, so discharge never counts as charge. A charge-only sensor
        cannot go negative, so the flip does not apply to it; it may be power or a
        cumulative charge-energy counter, read like the PV inputs.

        Display-only today: stored on the ``_total`` row and shown on the Battery
        Charge sensor, but used by neither tuning nor dampening.
        """
        sign = -1.0 if opts.get(CONF_BATTERY_REVERSE_SIGN) else 1.0
        stat = sign * self._read_signed_power_kw(opts.get(CONF_BATTERY_STAT_SENSOR) or "")
        if stat > 0:
            return stat
        if not opts.get(CONF_BATTERY_ENABLED):
            return 0.0
        if opts.get(CONF_BATTERY_MODE, BATTERY_MODE_NET) == BATTERY_MODE_NET:
            return max(0.0, sign * self._read_signed_power_kw(opts.get(CONF_BATTERY_NET_SENSOR) or ""))
        charge_kw, _ = self._read_pv_value(
            opts.get(CONF_BATTERY_CHARGE_SENSOR) or "", DEFAULT_PV_INPUT_MODE, "battery:charge", now_epoch
        )
        return charge_kw

    def _read_forecast_from_base(self, base_coord: Any) -> tuple[float, float, float, float, float]:
        """Return (forecast_now_kw, forecast_today_kwh, pv_estimate, pv_est10, pv_est90)."""
        try:
            if base_coord is not None and hasattr(base_coord, "data") and base_coord.data:
                data = base_coord.data
                forecast_now = float(data.get("forecast_now", 0) or 0)
                forecast_today = float(data.get("forecast_today", 0) or 0)
                pv_estimate = float(data.get("pv_estimate", 0) or 0)
                pv_est10 = float(data.get("pv_estimate10", 0) or 0)
                pv_est90 = float(data.get("pv_estimate90", 0) or 0)
                return forecast_now, forecast_today, pv_estimate, pv_est10, pv_est90
        except Exception:  # noqa: BLE001
            pass

        # Fallback: base coordinator data is unavailable. forecast_today is a
        # genuine kWh daily total, so read it straight off the kWh sensor. But
        # forecast_now is a kW *power* figure — the old fallback read
        # forecast_remaining_today (a kWh count-down), which is the wrong unit.
        # Derive it instead from the current half-hour detailedForecast slot's
        # pv_estimate (already average kW over the slot), keeping the sensor's
        # declared kW unit honest. Returns 0.0 if the attribute is absent.
        try:
            entity_id = self._resolve_base_forecast_entity()
            forecast_today = self._read_sensor_state_float(entity_id) if entity_id else 0.0
        except Exception:  # noqa: BLE001
            forecast_today = 0.0
        now_epoch = int(time.time())
        slot_start = now_epoch - (now_epoch % 1800)
        forecast_now = self._total_forecast_for_period(slot_start)[0]
        return forecast_now, forecast_today, 0.0, 0.0, 0.0

    def _read_sensor_state_float(self, entity_id: str) -> float:
        state = self.hass.states.get(entity_id)
        if state is None or state.state in ("unavailable", "unknown", ""):
            return 0.0
        try:
            return float(state.state)
        except (ValueError, TypeError):
            return 0.0

    # ------------------------------------------------------------------
    # Properties for sensors
    # ------------------------------------------------------------------

    @property
    def tuning_tilt(self) -> float | None:
        """Latest tuned panel tilt in degrees.

        ``None`` before the first run, and also when the fit could not actually
        determine a tilt (``tilt_identifiable`` false) — reporting a number the data
        does not support invites the user to apply it to their Solcast site, which
        would make the forecast worse. The raw value stays in the attributes.
        """
        if not self._tuning_result or not self._tuning_result.get("tilt_identifiable", True):
            return None
        return float(self._tuning_result["tilt"])

    @property
    def tuning_azimuth(self) -> float | None:
        """Configured azimuth echoed back (not tuned), in the Solcast convention."""
        # Stored internally East-positive; report in the Solcast/base convention
        # (West-positive) so it matches the configured Panel Azimuth and Solcast.
        if not self._tuning_result:
            return None
        return panel_azimuth_to_solcast(self._tuning_result["azimuth"])

    @property
    def tuning_rmse(self) -> float | None:
        """RMSE (kW) of the latest tuning fit, or None before the first run."""
        return self._tuning_result["rmse_kw"] if self._tuning_result else None

    @property
    def tuning_export_excluded(self) -> int:
        """Count of records dropped by the export-limit filter in the last run."""
        return self._tuning_result.get("export_limited_excluded", 0) if self._tuning_result else 0

    @property
    def site_tuning(self) -> dict[str, TuningResult]:
        """Per-site tuning results keyed by resource_id (empty in single-site mode)."""
        return self._site_tuning_results

    @property
    def tuning_extra(self) -> dict[str, Any]:
        """Extra tuning attributes (fit quality, per-site results) for the sensor."""
        if not self._tuning_result and not self._site_tuning_results:
            return {}
        extra: dict[str, Any] = {}
        if self._tuning_result:
            extra.update(
                {
                    # Azimuth is fixed at the configured value (not tuned); reported in
                    # the Solcast/base convention (West-positive) for reference.
                    "azimuth": panel_azimuth_to_solcast(self._tuning_result.get("azimuth", 0.0)),
                    "azimuth_tuned": False,
                    "rmse_kw": self._tuning_result.get("rmse_kw"),
                    "mae_kw": self._tuning_result.get("mae_kw"),
                    "capacity_scale": self._tuning_result.get("capacity_scale"),
                    "n_records": self._tuning_result.get("n_records"),
                    "export_limited_excluded": self._tuning_result.get("export_limited_excluded", 0),
                    # When the state reads unknown, these say why and what the fit
                    # would have returned.
                    "tilt_identifiable": self._tuning_result.get("tilt_identifiable", True),
                    "tilt_unidentifiable_reason": self._tuning_result.get("tilt_unidentifiable_reason"),
                    "fit_rel_error": round(self._tuning_result["fit_rel_error"], 4)
                    if self._tuning_result.get("fit_rel_error") is not None
                    else None,
                    "unidentified_tilt": self._tuning_result.get("tilt")
                    if not self._tuning_result.get("tilt_identifiable", True)
                    else None,
                }
            )
        if self._site_tuning_results:
            extra["per_site"] = [
                {
                    "name": r.get("name"),
                    "resource_id": rid,
                    "tilt": round(r.get("tilt", 0.0), 2),
                    "azimuth": round(panel_azimuth_to_solcast(r.get("azimuth", 0.0)), 2),
                    "rmse_kw": round(r.get("rmse_kw", 0.0), 4),
                    "n_records": r.get("n_records"),
                    "tilt_identifiable": r.get("tilt_identifiable", True),
                }
                for rid, r in self._site_tuning_results.items()
            ]
        return extra

    @property
    def dampening_hours_with_db(self) -> int:
        """Number of half-hour slots whose dampening is backed by DB history."""
        return sum(1 for s in self._dampening_table if s.get("source") not in ("no_data", "night"))

    # ------------------------------------------------------------------
    # Geometric shading advisory (read-only)
    # ------------------------------------------------------------------

    @property
    def shading_advisory(self) -> float | None:
        """Property-wide beam-attributable shading loss (%), or None when unfitted."""
        return self._shading_result.get("loss_pct") if self._shading_result else None

    @property
    def shading_advisory_attributes(self) -> dict[str, Any]:
        """Supporting detail for the shading advisory sensor."""
        return self._advisory_attributes(self._shading_result)

    def site_shading_advisory(self, site_id: str) -> float | None:
        """One array's beam-attributable shading loss (%), or None when unfitted."""
        result = self._site_shading_results.get(site_id)
        return result.get("loss_pct") if result else None

    def site_shading_advisory_attributes(self, site_id: str) -> dict[str, Any]:
        """Supporting detail for one array's shading advisory sensor."""
        return self._advisory_attributes(self._site_shading_results.get(site_id))

    @staticmethod
    def _advisory_attributes(result: dict[str, Any] | None) -> dict[str, Any]:
        """Flatten a shading result into sensor attributes.

        The full ``surface`` is deliberately omitted — it is up to 100 cells, which
        belongs in diagnostics rather than in an entity's state attributes, where it
        would be written to the recorder database on every update.
        """
        if not result:
            return {}
        return {
            "worst_bearing": result.get("worst_bearing"),
            "worst_elevation": result.get("worst_elevation"),
            "worst_transmission": result.get("worst_transmission"),
            "mechanism": result.get("mechanism"),
            "model_valid": result.get("model_valid"),
            "voltage_ratio": result.get("voltage_ratio"),
            "current_ratio": result.get("current_ratio"),
            "sky_view": result.get("sky_view"),
            "sky_view_source": result.get("sky_view_source"),
            "capacity_ratio": result.get("capacity_ratio"),
            "n_records": result.get("n_records"),
            "n_cells": result.get("n_cells"),
            "n_cells_floored": result.get("n_cells_floored"),
            "low_sun_uncertain": result.get("low_sun_uncertain"),
            "advisory_only": True,
        }

    @property
    def confidence(self) -> int | None:
        """Short-horizon forecast-confidence score (0–100), or None until there's data."""
        return self._confidence.get("confidence")

    @property
    def confidence_attributes(self) -> dict[str, Any]:
        """Diagnostics for the confidence sensor: rating, recent bias, what it's based on."""
        return {
            "rating": self._confidence.get("rating", "unknown"),
            "recent_bias": self._confidence.get("recent_bias"),
            "n_slots": self._confidence.get("n_slots", 0),
            "horizon_hours": CONFIDENCE_HORIZON_HOURS,
            "based_on": "recent measured output vs Solcast forecast",
        }

    def configured_sites_for_entities(self) -> list[tuple[str, str]]:
        """``(resource_id, display_name)`` for each configured per-site array, for entity setup.

        Name precedence: the user-entered per-array name (config flow) → the Solcast
        site name (discovered) → a short ``Site <id>`` fallback.
        """
        groups = _site_groups(self._opts)
        ids = self._configured_site_ids(groups)
        user_names = self._site_names_from_groups(groups)
        by_id = {s["resource_id"]: s for s in self._sites}
        return [(sid, user_names.get(sid) or (by_id.get(sid) or {}).get("name") or f"Site {sid[:4]}") for sid in ids]

    @staticmethod
    def _site_names_from_groups(groups: list[SiteGroup]) -> dict[str, str]:
        """Map ``resource_id → user-entered display name`` from the configured groups."""
        names: dict[str, str] = {}
        for g in groups:
            if g.get("site") and g.get("name"):
                names[g["site"]] = g["name"]
            for s in g.get("strings") or []:
                if s.get("name"):
                    names[s["site"]] = s["name"]
        return names

    def site_shading(self, site_id: str) -> float | None:
        """Average daytime dampening factor for a site (1.0 = no shading, < 1 = shaded)."""
        table = self._site_dampening_tables.get(site_id)
        if not table:
            return None
        factors = [s["factor"] for s in table if s.get("source") != "night"]
        return round(sum(factors) / len(factors), 4) if factors else None

    def _current_period_slots(
        self, table: list[DampeningResult], target: str
    ) -> tuple[str, int, list[DampeningResult]] | None:
        """Return ``(period_start, period_minutes, slots)`` for the period in effect now.

        Slot index ``i`` of a dampening table maps to local half-hour ``i`` (see
        ``_compute_dampening_slots``), the same indexing the base applies a 48-factor
        ``damp_factor`` on, so a half-hourly push applies the current slot alone. An
        hourly push (the global fallback, or matching another site's 24 entries)
        applies the mean of slots ``2h``/``2h+1``. Resolved at read time rather than
        at compute time, so the value tracks the wall clock even though the table
        itself is only rebuilt every 6 hours.
        """
        if not table:
            return None
        tz = dt_util.get_time_zone(self.hass.config.time_zone) or UTC
        now = dt_util.now(tz)
        if self._pushed_factor_count.get(target, PUSH_FACTOR_COUNT) == HOURLY_FACTOR_COUNT:
            indices = [2 * now.hour, 2 * now.hour + 1]
            start, minutes = f"{now.hour:02d}:00", 60
        else:
            half = 1 if now.minute >= 30 else 0
            indices = [2 * now.hour + half]
            start, minutes = f"{now.hour:02d}:{30 * half:02d}", 30
        if indices[-1] >= len(table):
            return None
        return start, minutes, [table[i] for i in indices]

    def _current_dampening(self, table: list[DampeningResult], target: str) -> float | None:
        """Dampening factor the base is applying to ``target`` for the current period.

        Carries the same ``[0, 1]`` clamp and rounding as ``_push_dampening``, so it
        matches the number on the wire rather than the raw computed one (available as
        ``raw_factor`` in the attributes). Orientation divergence is advisory and does
        not alter what is pushed, so it does not alter this either.
        """
        period = self._current_period_slots(table, target)
        if period is None:
            return None
        _, _, slots = period
        factor = sum(float(s.get("factor", 1.0)) for s in slots) / len(slots)
        return round(min(1.0, max(0.0, factor)), 4)

    def _current_dampening_attributes(self, table: list[DampeningResult], target: str) -> dict[str, Any]:
        """Diagnostics for a current-period dampening sensor.

        ``alpha`` and ``source`` are the important ones to read alongside the state: a
        factor near 1.0 means "no shading measured" only when alpha is high — at low
        alpha it means "not enough records yet", and the two are indistinguishable from
        the state alone.
        """
        period = self._current_period_slots(table, target)
        if period is None:
            return {"pushed": target in self._dampening_pushed}
        start, minutes, slots = period
        n = len(slots)
        return {
            # The local period the state applies to: a half hour when the base was
            # given 48 factors, the whole hour when it was given 24.
            "period_start": start,
            "period_minutes": minutes,
            "raw_factor": round(sum(s.get("factor", 1.0) for s in slots) / n, 4),
            "alpha": round(sum(s.get("alpha", 0.0) for s in slots) / n, 4),
            "source": slots[0].get("source", "night"),
            "quality_records": round(sum(s.get("quality_records", 0.0) for s in slots) / n, 2),
            "clear_sky_basis": slots[0].get("clear_sky_basis", "cloud"),
            # Advisory: this target's tuned orientation disagrees with the configured
            # one. Does not suppress the push — see _run_dampening.
            "orientation_diverged": target in self._orientation_advisory_targets,
            # False when the last cycle sent nothing for this target — the base's auto
            # dampening was on, or (property-wide, multi-site) the property curve is
            # deliberately not pushed so per-site factors are not overwritten.
            "pushed": target in self._dampening_pushed,
        }

    @property
    def current_dampening(self) -> float | None:
        """Property-wide dampening factor in effect for the current local period."""
        return self._current_dampening(self._dampening_table, DEFAULT_SITE_ID)

    @property
    def current_dampening_attributes(self) -> dict[str, Any]:
        """Diagnostics for the property-wide current-hour dampening sensor."""
        return self._current_dampening_attributes(self._dampening_table, DEFAULT_SITE_ID)

    def site_current_dampening(self, site_id: str) -> float | None:
        """Dampening factor in effect for one array for the current local period."""
        return self._current_dampening(self._site_dampening_tables.get(site_id) or [], site_id)

    def site_current_dampening_attributes(self, site_id: str) -> dict[str, Any]:
        """Diagnostics for one array's current-hour dampening sensor."""
        attrs = self._current_dampening_attributes(self._site_dampening_tables.get(site_id) or [], site_id)
        site = next((s for s in self._sites if s.get("resource_id") == site_id), DiscoveredSite())
        attrs["name"] = site.get("name")
        attrs["resource_id"] = site_id
        return attrs

    def site_output(self, site_id: str) -> float | None:
        """Latest measured generation for a site (average kW over the half-hour).

        ``None`` until a multi-site cycle has produced a per-site reading, so the
        entity stays unavailable rather than reporting a misleading 0.
        """
        out = self._site_output.get(site_id)
        return out["pv_actual"] if out else None

    def site_output_attributes(self, site_id: str) -> dict[str, Any]:
        """Per-array generation diagnostics: forecast for the same slot and name."""
        site = next((s for s in self._sites if s.get("resource_id") == site_id), DiscoveredSite())
        out = self._site_output.get(site_id) or {}
        return {
            "name": site.get("name"),
            "resource_id": site_id,
            "pv_estimate": out.get("pv_estimate"),
            "capacity_kw": site.get("capacity"),
        }

    def site_tuned_tilt(self, site_id: str) -> float | None:
        """Latest tuned tilt for a site.

        ``None`` until that array has been tuned, and also when the fit could not
        determine a tilt (see ``tuning_tilt``).
        """
        tuning: Mapping[str, Any] = self._site_tuning_results.get(site_id) or {}
        if not tuning.get("tilt_identifiable", True):
            return None
        tilt = tuning.get("tilt")
        return round(tilt, 1) if tilt is not None else None

    def site_azimuth(self, site_id: str) -> float | None:
        """Configured azimuth for a site (Solcast convention), from site discovery.

        Azimuth is held fixed at the Solcast value and never tuned, so this reflects
        the discovered orientation rather than a fitted one — the per-site counterpart
        to the property-wide tuned-azimuth sensor.
        """
        site = next((s for s in self._sites if s.get("resource_id") == site_id), DiscoveredSite())
        az = site.get("azimuth")
        return round(float(az), 1) if az is not None else None

    def site_tuned_rmse(self, site_id: str) -> float | None:
        """Fit error (RMSE, kW) of a site's last tuning run, or ``None`` if untuned.

        The trust signal for that array's tuned tilt: lower is a tighter fit. Tracked
        per-site because differently-oriented arrays are each tuned independently
        against their own records and azimuth, so the property-wide aggregate RMSE
        blurs them together.
        """
        tuning: Mapping[str, Any] = self._site_tuning_results.get(site_id) or {}
        rmse = tuning.get("rmse_kw")
        return round(rmse, 4) if rmse is not None else None

    def site_tuned_tilt_attributes(self, site_id: str) -> dict[str, Any]:
        """Per-array tuning diagnostics: fit quality, record count and configured orientation."""
        site = next((s for s in self._sites if s.get("resource_id") == site_id), DiscoveredSite())
        tuning: Mapping[str, Any] = self._site_tuning_results.get(site_id) or {}
        return {
            "name": site.get("name"),
            "resource_id": site_id,
            "rmse_kw": round(tuning["rmse_kw"], 4) if tuning.get("rmse_kw") is not None else None,
            "tilt_identifiable": tuning.get("tilt_identifiable", True),
            "tilt_unidentifiable_reason": tuning.get("tilt_unidentifiable_reason"),
            "fit_rel_error": round(tuning["fit_rel_error"], 4) if tuning.get("fit_rel_error") is not None else None,
            "unidentified_tilt": tuning.get("tilt") if not tuning.get("tilt_identifiable", True) else None,
            "tuning_records": tuning.get("n_records"),
            "configured_tilt": site.get("tilt"),
            "azimuth_compass": site.get("compass_degrees"),
        }

    def site_visibility_attributes(self, site_id: str) -> dict[str, Any]:
        """Per-array diagnostics: discovered orientation, dampening, tuning and confidence."""
        site = next((s for s in self._sites if s.get("resource_id") == site_id), DiscoveredSite())
        table = self._site_dampening_tables.get(site_id) or []
        day = [s for s in table if s.get("source") != "night"]
        factors = [s["factor"] for s in day]
        avg = sum(factors) / len(factors) if factors else None
        tuning: Mapping[str, Any] = self._site_tuning_results.get(site_id) or {}
        conf: Mapping[str, Any] = self._site_confidence.get(site_id) or {}
        return {
            "name": site.get("name"),
            "resource_id": site_id,
            # 0° (due north) / 0° tilt are valid, so don't coerce them to None.
            "azimuth_compass": site.get("compass_degrees"),
            "tilt": site.get("tilt"),
            "capacity_kw": site.get("capacity"),
            "shading_pct": round((1.0 - avg) * 100, 1) if avg is not None else None,
            "min_factor": round(min(factors), 4) if factors else None,
            "hours_with_db": sum(1 for s in table if s.get("source") not in ("no_data", "night")),
            "clear_sky_basis": day[0].get("clear_sky_basis") if day else None,
            "confidence": conf.get("confidence"),
            "confidence_rating": conf.get("rating", "unknown"),
            "recent_bias": conf.get("recent_bias"),
            "tuned_tilt": round(tuning["tilt"], 1) if tuning.get("tilt") is not None else None,
            "tuning_rmse_kw": round(tuning["rmse_kw"], 4) if tuning.get("rmse_kw") is not None else None,
            "tuning_records": tuning.get("n_records"),
            **_estimator_attributes(self._sunpos_enabled, table),
        }

    @property
    def dampening_attributes(self) -> dict[str, Any]:
        """Per-hour dampening diagnostics (factor + source) for the sensor."""
        attrs: dict[str, Any] = {}
        for h in range(24):
            slot_a: Mapping[str, Any] = self._dampening_table[h * 2] if h * 2 < len(self._dampening_table) else {}
            slot_b: Mapping[str, Any] = (
                self._dampening_table[h * 2 + 1] if h * 2 + 1 < len(self._dampening_table) else {}
            )
            if slot_a or slot_b:
                key = f"hour_{h:02d}"
                f_a = slot_a.get("factor", 1.0)
                f_b = slot_b.get("factor", 1.0)
                attrs[f"{key}_factor"] = round((f_a + f_b) / 2, 4)
                attrs[f"{key}_alpha"] = round((slot_a.get("alpha", 0.0) + slot_b.get("alpha", 0.0)) / 2, 4)
                attrs[f"{key}_source"] = slot_a.get("source", "night")
                attrs[f"{key}_quality_records"] = round(
                    (slot_a.get("quality_records", 0.0) + slot_b.get("quality_records", 0.0)) / 2, 2
                )
                attrs[f"{key}_avg_quality"] = round(
                    (slot_a.get("avg_quality", 0.0) + slot_b.get("avg_quality", 0.0)) / 2, 3
                )
                clipped = slot_a.get("clipped_excluded", 0) + slot_b.get("clipped_excluded", 0)
                if clipped:
                    attrs[f"{key}_clipped_excluded"] = clipped
                fclip = slot_a.get("forecast_clipped", 0) + slot_b.get("forecast_clipped", 0)
                if fclip:
                    attrs[f"{key}_forecast_clipped"] = fclip
                # How many of this hour's records were export-capped at some point
                # in their half hour (issue #86). Surfaced because it is the answer
                # to "why is this hour neutral?" on a curtailing site: a capped
                # record contributes a valid 1.0 rather than a shading penalty.
                capped = slot_a.get("export_capped", 0) + slot_b.get("export_capped", 0)
                if capped:
                    attrs[f"{key}_export_capped"] = capped
        sources = [s.get("source") for s in self._dampening_table if s.get("source") != "night"]
        if sources:
            most_common = Counter(sources).most_common(1)
            attrs["overall_source"] = most_common[0][0] if most_common else "no_data"
        # Which clear-sky signal weighted the records: measured Kt (Open-Meteo
        # irradiance) or the legacy OWM cloud bands. Uniform across all slots.
        if self._dampening_table:
            attrs["clear_sky_basis"] = self._dampening_table[0].get("clear_sky_basis", "cloud")
            # How many of the weighted records carry the base's pre-dampening
            # forecast. Records without it fall back to the dampened figure, whose
            # ratio is biased toward 1.0 (issue #50); the count only climbs as new
            # rows accumulate, since old rows cannot be backfilled.
            attrs["undampened_records"] = max(
                (s.get("undampened_records", 0) for s in self._dampening_table), default=0
            )
        # Advisory: a tuned orientation disagrees with the configured Solcast value
        # (see repair issue). Dampening is still applied — this only flags that the
        # site's configured geometry may be wrong.
        attrs["orientation_diverged"] = self._orientation_advisory
        attrs.update(_estimator_attributes(self._sunpos_enabled, self._dampening_table))
        return attrs

    def diagnostics_snapshot(self) -> dict[str, Any]:
        """Return the coordinator's internal state for a diagnostics download.

        Collects what a shading/tuning problem report needs — collector inputs, the
        raw half-hour dampening curve (not the hour-averaged sensor attributes, since
        the half-hour grid is what gets averaged and pushed), the tuning fit and the
        store's coverage — so ``diagnostics.py`` does not have to reach into private
        attributes. Contains no credentials; the caller redacts the config entry.

        Returns:
            A JSON-serialisable snapshot keyed by subsystem.
        """
        return {
            "coordinator": {
                "last_update_success": self.last_update_success,
                "base_integration_status": self._base_status,
                "configured_orientation": {
                    "tilt": self._opts.get(CONF_TILT),
                    "azimuth": self._opts.get(CONF_AZIMUTH),
                },
                "site_topology": self._opts.get(CONF_SITE_TOPOLOGY),
                "data": dict(self.data or {}),
                "weather": dict(self._weather),
                "irradiance": dict(self._irradiance),
                "discovered_sites": self._sites,
                "configured_sites": [
                    {"resource_id": sid, "name": name} for sid, name in self.configured_sites_for_entities()
                ],
            },
            "storage": {
                "connected": self._db is not None,
                "record_count": self._db_record_count,
                "latest_period_end": self._db_latest_period_end,
                "sites_in_db": self._db_sites,
                "schema_version": getattr(self._db, "schema_version", None),
                "legacy_table_written": getattr(self._db, "dual_writing", None),
                "backup": self._existing_backup(),
            },
            "tuning": {
                "tilt": self.tuning_tilt,
                "azimuth": self.tuning_azimuth,
                "rmse_kw": self.tuning_rmse,
                "export_excluded": self.tuning_export_excluded,
                "extra": self.tuning_extra,
                "per_site": self._site_tuning_results,
                "last_run_ts": self._last_tuning_ts,
            },
            # The full sky map lives here rather than in entity attributes: it is up
            # to 100 cells and would otherwise be recorded on every state write.
            "shading_advisory": {
                "property": self._shading_result,
                "per_site": self._site_shading_results,
                "last_run_ts": self._last_shading_ts,
            },
            "dampening": {
                "slots": self._dampening_table,
                "per_site_slots": self._site_dampening_tables,
                "hours_with_db": self.dampening_hours_with_db,
                "current_factor": self.current_dampening,
                "estimator": "sun_position" if self._sunpos_enabled else "standard",
                "pushed_targets": sorted(self._dampening_pushed),
                # 48 (half-hourly) or 24 (hourly fallback / matching a foreign entry).
                "pushed_factor_count": dict(sorted(self._pushed_factor_count.items())),
                "orientation_advisory": self._orientation_advisory,
                "orientation_advisory_targets": sorted(self._orientation_advisory_targets),
                "base_auto_dampening": self._read_base_auto_dampen(),
                "last_run_ts": self._last_dampening_ts,
            },
            "confidence": {
                "score": self.confidence,
                **self.confidence_attributes,
                "per_site": {sid: c.get("confidence") for sid, c in self._site_confidence.items()},
            },
            "dc_telemetry": self._dc_telemetry,
            "curtailment": self._curtailment_capture,
            "slot_gate": {
                "latest": self._gate_latest,
                "voltage_model": {
                    tracker: {
                        "ready": fit.coef is not None,
                        "samples": round(fit.n),
                        "residual_sd_v": round(fit.sigma, 2) if fit.sigma is not None else None,
                    }
                    for tracker, fit in self._vmodel.trackers.items()
                },
                "last_decay": self._vmodel_last_decay,
            },
        }
