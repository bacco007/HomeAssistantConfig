"""Constants for the Solcast Solar Enhanced integration."""

from __future__ import annotations

from enum import IntFlag

DOMAIN = "solcast_solar_enhanced"
BASE_DOMAIN = "solcast_solar"
PLATFORMS = ["sensor"]

# Config keys
CONF_LATITUDE = "latitude"
CONF_LONGITUDE = "longitude"
CONF_CAPACITY_KW = "capacity_kw"
CONF_TILT = "tilt"
CONF_AZIMUTH = "azimuth"
CONF_PV_ACTUAL_SENSOR = "pv_actual_sensor"
CONF_PV_EXPORT_SENSOR = "pv_export_sensor"
CONF_PV_ACTUAL_INPUT_MODE = "pv_actual_input_mode"
CONF_PV_EXPORT_INPUT_MODE = "pv_export_input_mode"
CONF_BATTERY_STAT_SENSOR = "battery_stat_sensor"
# Phase-2 curtailment-detection capture: per-MPPT DC string telemetry. Up to
# MAX_MPPT_TRACKERS paired (voltage, current) trackers per site/inverter. Voltage
# rising toward Voc while current collapses is the off-MPP fingerprint of
# curtailment; pairs are kept per-tracker (not aggregated) so a later Vmp-band
# calibrator can learn each string. Captured now — it cannot be backfilled.
# Property-wide / single-inverter trackers use these flat keys on the site step;
# per-site (multi-site) trackers are stored as an ``mppts`` list inside each
# CONF_SITE_GROUPS single-site group or per-string entry.
MAX_MPPT_TRACKERS = 2
CONF_MPPT1_VOLTAGE_SENSOR = "mppt1_voltage_sensor"
CONF_MPPT1_CURRENT_SENSOR = "mppt1_current_sensor"
CONF_MPPT2_VOLTAGE_SENSOR = "mppt2_voltage_sensor"
CONF_MPPT2_CURRENT_SENSOR = "mppt2_current_sensor"
# Inverter-side curtailment capture. Each slot records what the inverter saw and
# did, so rows the inverter itself curtailed (a DNSP-set limit, Volt-Watt, an
# overvoltage trip, thermal derating) can later be told apart from shading.
# Optional and record-only for now: nothing reads the columns yet. One property-
# wide set, replicated onto per-site rows like ``pv_export``.
CONF_GRID_VOLTAGE_SENSOR = "grid_voltage_sensor"
CONF_INVERTER_TEMP_SENSOR = "inverter_temp_sensor"
# A binary_sensor that is on while the inverter holds its output down, for any
# reason. Brands report this differently, so a template maps each one onto it.
CONF_INVERTER_LIMITED_SENSOR = "inverter_limited_sensor"
# Signed grid power (positive while importing) and instantaneous generation power,
# for the planned export-hold measures. Not yet shown in the config flow; the input
# suggester already proposes them from the Energy dashboard so the fields arrive
# pre-filled.
CONF_GRID_POWER_SENSOR = "grid_power_sensor"
CONF_GENERATION_POWER_SENSOR = "generation_power_sensor"
# The grid sensor reads positive while exporting (Home Assistant's convention, the default, is positive
# while importing). Only the cut-step direction test needs the sign.
CONF_GRID_POWER_EXPORT_POSITIVE = "grid_power_export_positive"
# Stored when a curtailment input is not configured or could not be read. The
# limited fraction and the export limit both have a meaningful 0, so 0 cannot
# stand for "unknown" the way it does for voltage and temperature.
CURTAILMENT_UNKNOWN = -1.0
# Time-aligned off-MPP capture (issue #109): the minutes in a slot during which
# every DC tracker on an inverter sat well above its operating voltage while
# drawing well below its operating current, judged in the SAME sample. A limited
# inverter parks its strings toward open circuit, so both move together; cloud
# drops the current at a held voltage, and clipping raises the voltage at a held
# current. The slot's max-V / min-I columns cannot tell these apart, because the
# two extremes can come from different moments (19 Oct: a 9.9 kW clipping second
# paired with a cloud minute read as curtailment). Both thresholds are ratios to
# the tracker's reference, so string length and sensor units do not matter.
OFFMPP_VOLTAGE_RATIO = 1.08
OFFMPP_CURRENT_RATIO = 0.3
# A run shorter than this is not counted: MPPT scan sweeps visit open circuit for
# a few seconds by design.
OFFMPP_MIN_RUN_S = 60
# The reference is the slot's median, tightened by the last healthy slot's
# median when it is recent enough. The slot median alone fails when most of the
# slot is curtailed, since the median is then the curtailed operating point.
OFFMPP_REF_MAX_AGE_S = 7200

CONF_DB_ENABLED = "db_enabled"
# Optional history retention. 0 = keep everything (default, never prunes). When
# > 0, rows older than this many days are deleted on a daily timer to bound the
# table on long-lived / low-power (Raspberry Pi) installs. Seasonal dampening
# uses a cross-year day-of-year window, so a value below ~13 months degrades it —
# DB_RETENTION_MIN_RECOMMENDED_DAYS drives a warning, not a hard floor.
CONF_DB_RETENTION_DAYS = "db_retention_days"
DEFAULT_DB_RETENTION_DAYS = 0
DB_RETENTION_MIN_RECOMMENDED_DAYS = 400
# A slot whose sun is at or below the horizon and that measured and forecast
# nothing is not written: every estimator query requires pv_actual > 0, so such a
# row is never read, and night slots are over half of all rows. A slot with any
# output, export, battery charge or forecast is still written, so twilight and
# overnight battery export are kept.
NIGHT_ZENITH_DEG = 90.0


class GateFlag(IntFlag):
    """What a slot's gate measures could see (``gate_flags`` column, schema v2).

    The flags record what was *measurable*, never whether to keep the slot: the
    thresholds are applied at read time, so they can be retuned against stored data
    after the recorder's raw samples are gone. DESIGN_DOCUMENT.md carries the same
    table, and a test pins the two together. Bit positions are part of the stored
    format: never renumber, only append.
    """

    DC_TRACKERS = 1 << 0  # Per-tracker DC voltage and current were present.
    AC_ARRAYS = 1 << 1  # Per-array AC power was used instead (no DC).
    CROSS_REF = 1 << 2  # At least two independent arrays saw the same sky.
    COUNTER_SOURCE = 1 << 3  # An array's series came from an energy counter (>= 300 s windows).
    COARSE = 1 << 4  # Median sample interval above GATE_COARSE_GAP_S.
    PARTIAL = 1 << 5  # An input was missing for more than GATE_PARTIAL_FRACTION of the slot.
    EXPORT_SERIES = 1 << 6  # An export series and limit were available (export_pinned_s is valid).
    LOW_SUN = 1 << 7  # Sun elevation below GATE_LOW_SUN_ELEVATION (shadow-edge ambiguity).
    POA_SHAPE = 1 << 8  # Dips were judged against the array's plane-of-array clear-sky shape.
    VMODEL_READY = 1 << 9  # The voltage model was trained, so vexcess_s is valid.
    EXPORT_COUNTER = 1 << 10  # The export series came from an energy counter, so export_pinned_s is >= 300 s coarse.
    NET_SERIES = 1 << 11  # Grid power and generation power were both available, so gen_steps/held_steps are valid.
    GEN_SENSOR = 1 << 12  # Generation for the step measures came from the generation-power sensor, not DC V x I.


# A normalised power below this share of the slot's own p90 counts as a dip.
GATE_DIP_THRESHOLD = 0.8
# A sky-dip episode shorter than this is not counted as a run (sensor jitter).
GATE_RUN_MIN_S = 10.0
GATE_COARSE_GAP_S = 60.0

# Export-hold step measures (step_measures.py, record-only). Generation and grid
# power are compared as time-weighted means over consecutive windows: a regulator
# needs a few seconds to settle after a load step, so differencing raw samples
# (or windows much shorter than this) books its correction as the step itself.
# Validated on a Fronius GEN24: 30 s and 60 s windows, or Envoy-style 60 s polls,
# separate a hold from free running; 5 s does not.
STEP_WINDOW_S = 30.0
# Windows are compared at every boundary this far apart, not only a window apart, and
# the largest step within any one window's span is the one counted. On a fixed grid a
# step that straddled a boundary split between two, so its count and verdict depended
# on where it fell: replayed over 179 slots of 1 Hz history (5-12 Nov 2026), whether a
# slot held anything flipped with the grid's alignment on 31 slots (8 at 5 s), and the
# 6 Nov step test's cut was missed at 3 of 10 alignments (none at 5 s).
STEP_HOP_S = 5.0
# A change in generation between windows at least this large is a step (W).
STEP_MIN_W = 300.0
# A step is "held" when net power moved by no more than this share of it.
STEP_HELD_FRACTION = 0.25
# A held step is "regulated" when every tracker's voltage moved at least this share
# against power: the inverter moving along its curve, not the sky changing.
STEP_REGULATED_V = 0.01
# An unheld drop is a "cut" when every tracker's voltage rose at least this share,
# from at least STEP_CUT_MIN_W: output pulled away from the MPP, not a cloud.
STEP_CUT_V = 0.05
STEP_CUT_MIN_W = 1000.0
# A cut must also show against the slot before the episode and still hold one window
# later: the grid takes at least STEP_CUT_ABSORBED of the generation lost between them.
# When a load drops at an export limit, export overshoots the limit until the inverter
# winds generation back. Codes allow up to STEP_LIMITER_RESPONSE_S for that (AS/NZS
# 4777.2 soft limit 15 s, ENA G100 5 s, a US power control system up to 30 s; a Fronius
# GEN24 measured at most 11 s), so the reference window ends that long before the window
# ahead of the step: a reference taken inside the overshoot reads the recovery as a cut.
STEP_CUT_ABSORBED = 0.75
STEP_LIMITER_RESPONSE_S = 30.0
# Grid and generation power inputs updating more slowly than this cannot resolve a
# step; a repair issue says so once STEP_INPUT_CHECK_SLOTS daylight slots agree.
STEP_INPUT_MAX_GAP_S = 60.0
STEP_INPUT_CHECK_SLOTS = 6
GATE_PARTIAL_FRACTION = 0.1
GATE_LOW_SUN_ELEVATION = 15.0
# An energy counter becomes a power series only over windows at least this long
# (the same reasoning as EXPORT_PEAK_WINDOW_S: a counter is a staircase).
GATE_COUNTER_WINDOW_S = 300.0

# Learned per-tracker MPP-voltage model (vmodel.py), the replacement for the
# fixed off-MPP rule. Constants from the 22 Oct - 1 Nov 2026 1 Hz validation:
# +5% on steady samples gave 0 false slot flags against export-pinned truth.
VMODEL_EXCESS = 0.05  # Voltage this far above the model, on every tracker, counts as limited.
VMODEL_GRID_S = 5.0  # Evaluation grid; samples are step-held onto it.
VMODEL_STEADY_WINDOW_S = 120.0  # Half-width of the steadiness window.
VMODEL_STEADY_CV = 0.03  # Current coefficient of variation below which a sample is steady.
VMODEL_SCAN_WINDOW_S = 30.0  # MPPT scan dips are judged against the max over this half-width.
VMODEL_SCAN_RATIO = 0.95
VMODEL_SHADE_SPREAD = 0.05  # Trackers further apart than this are bypass-shaded, not limited.
# The spread is judged on each tracker's voltage over its own reference, never across raw
# volts: strings of different lengths sit 20-35% apart (issue #109: 202/269/239 V), so a
# raw comparison rejected every sample and the model never trained. Before the model is
# ready the reference is the tracker's median share of the slot voltage over the last
# VMODEL_SHARE_SLOTS slots (in memory), used once VMODEL_SHARE_MIN_SLOTS have been seen;
# a slot adds its shares only with at least VMODEL_SHARE_MIN_SAMPLES judged samples.
VMODEL_SHARE_SLOTS = 48
VMODEL_SHARE_MIN_SLOTS = 3
VMODEL_SHARE_MIN_SAMPLES = 60
VMODEL_MIN_CURRENT_A = 0.5
VMODEL_MIN_SAMPLES = 2000.0  # Healthy samples per tracker before the model is used.
VMODEL_FORGET = 0.93  # Daily decay of the running sums: about a 14-day memory.
VMODEL_CLEAN_EXPORT_FRAC = 0.8  # Training needs export below this share of the limit...
VMODEL_CLEAN_EXPORT_WINDOW_S = 300.0  # ...for this long either side.
VMODEL_OUTLIER_SIGMA = 3.0  # Without an export series, reject training samples this far above the fit.
# Below this plane-of-array irradiance the model extrapolates (31 Oct 19:00, 9 W/m², read +5%), and
# an export limit cannot bind at that output anyway, so samples are neither judged nor trained on.
VMODEL_MIN_G = 150.0
# Persisting the model after every slot would write the store every half-hour for no
# gain; a delayed save coalesces them and still lands before a normal shutdown.
VMODEL_SAVE_DELAY_S = 600.0
# Clear-sky diffuse share of GHI, for the plane-of-array shape the gate divides by.
# Only the shape across a half-hour matters, so a fixed split is enough.
CLEAR_DIFFUSE_SHARE = 0.15

CONF_OWM_ENABLED = "owm_enabled"
CONF_OWM_API_KEY = "owm_api_key"

# Open-Meteo: keyless source of plane-of-array irradiance components (GHI/DNI/DHI)
# for transposition-based PV tuning, plus cloud/temperature. Collection is purely
# additive in this phase (stored alongside each row); it does not yet replace OWM
# as the cloud source. Defaults on — no API key required.
CONF_OPENMETEO_ENABLED = "openmeteo_enabled"
# Ground albedo used by the transposition model (ground-reflected POA term).
CONF_ALBEDO = "albedo"

CONF_BATTERY_ENABLED = "battery_enabled"
CONF_BATTERY_MODE = "battery_mode"
CONF_BATTERY_NET_SENSOR = "battery_net_sensor"
CONF_BATTERY_CHARGE_SENSOR = "battery_charge_sensor"
# Flips the sign of the signed battery sensors (the averaged and net ones) for
# inverters that report charging as negative.
CONF_BATTERY_REVERSE_SIGN = "battery_reverse_sign"
# How the raw fallback sensor reads: one signed net-power sensor, or a charge-only
# one (power or a cumulative charge-energy counter).
BATTERY_MODE_NET = "net"
BATTERY_MODE_SEPARATE = "separate"
BATTERY_MODES = [BATTERY_MODE_NET, BATTERY_MODE_SEPARATE]

# Multi-site (multiple Solcast rooftop arrays on one property).
# DEFAULT_SITE_ID tags single-site / aggregate rows and back-filled legacy data;
# kept in sync with sqlite_store.DEFAULT_SITE.
DEFAULT_SITE_ID = "_total"
# Stored structured config: list of measurement groups mapping a generation
# sensor (and optional per-MPPT DC apportionment) to one or more sites.
CONF_SITES = "sites"
CONF_SITE_GROUPS = "site_groups"
# Measurement topology for multi-array properties, authored in the per-site step.
# "direct": each array has its own generation sensor (microinverters / one inverter
# per array). "dc_split": one inverter's shared AC output is apportioned across
# arrays by each array's per-MPPT DC share. "shared_no_dc": one combined
# generation meter with no per-array telemetry (e.g. a Tesla Powerwall 3, whose
# APIs expose no per-MPPT data) — nothing is mapped and the property is measured
# as a single aggregate, because per-array output is not recoverable from one
# summed reading.
CONF_SITE_TOPOLOGY = "site_topology"
SITE_TOPOLOGY_DIRECT = "direct"
SITE_TOPOLOGY_DC_SPLIT = "dc_split"
SITE_TOPOLOGY_SHARED_NO_DC = "shared_no_dc"
SITE_TOPOLOGIES = [SITE_TOPOLOGY_DIRECT, SITE_TOPOLOGY_DC_SPLIT, SITE_TOPOLOGY_SHARED_NO_DC]
DEFAULT_SITE_TOPOLOGY = SITE_TOPOLOGY_DIRECT
# Auto-discover sites from the base integration's per-site RooftopSensors
# (attributes: resource_id, name, capacity, capacity_dc, azimuth, tilt, ...).
CONF_SITE_AUTODISCOVER = "site_autodiscover"
DEFAULT_SITE_AUTODISCOVER = True

CONF_AUTO_TUNING = "auto_tuning"
CONF_AUTO_DAMPENING = "auto_dampening"
CONF_CLOUD_THRESHOLD = "cloud_threshold"
CONF_CLOUD_MAX_INCLUDE = "cloud_max_include"
# Clearness-index clear-sky gate. When Open-Meteo irradiance is enabled, tuning
# selects clear-sky half-hours by Kt = GHI / clear-sky GHI instead of OWM total
# cloud cover, which over-rejects genuinely clear slots with harmless high/mid cloud.
CONF_KT_THRESHOLD = "kt_threshold"
CONF_CLIPPING_THRESHOLD = "clipping_threshold"
CONF_EXPORT_LIMIT_KW = "export_limit_kw"
CONF_DAMPENING_GATE = "dampening_gate"
# Opt-in sun-position dampening estimator (issue #91): for a sharp, hard horizon the
# standard estimator's broad geometry kernel and confidence blend smear the shadow
# edge. Off by default, since on an unshaded array the narrow, unblended estimate
# chases noise the standard one smooths out.
CONF_SUNPOS_DAMPENING = "sunpos_dampening"

# Defaults
DEFAULT_LATITUDE = -37.9
DEFAULT_LONGITUDE = 145.0
DEFAULT_CAPACITY_KW = 5.0
DEFAULT_TILT = 20.0
DEFAULT_AZIMUTH = 0.0
DEFAULT_DB_ENABLED = True
# Built-in SQLite file, created in the HA config directory.
DEFAULT_DB_FILENAME = "solcast_solar_enhanced.db"
DEFAULT_OPENMETEO_ENABLED = True
DEFAULT_ALBEDO = 0.2
DEFAULT_AUTO_TUNING = True
DEFAULT_AUTO_DAMPENING = True
DEFAULT_CLOUD_THRESHOLD = 20
DEFAULT_CLOUD_MAX_INCLUDE = 60
# Clearness index above which a daylight slot counts as clear-sky for tuning.
DEFAULT_KT_THRESHOLD = 0.75
# Kt is only judged when the sun is above this band (below it the clear-sky GHI
# reference is too small to divide by) and the clear-sky GHI exceeds the floor.
KT_ZENITH_MAX = 85.0
KT_GHI_CS_FLOOR = 40.0
DEFAULT_CLIPPING_THRESHOLD = 0.95
DEFAULT_EXPORT_LIMIT_KW = 0.0
# Shortest window (seconds) over which a cumulative energy counter is differenced
# for the interval export peak. A counter is a staircase: the time between two
# adjacent ticks is reporting jitter, not power, so a per-tick derivative is
# quantisation noise (a 10 Wh tick logged 0.33 s after the last reads 108 kW).
# Differencing over at least this span bounds the error to resolution / window —
# 0.12 kW for a 10 Wh counter — while any capped episode at least this long still
# registers at the limit itself. Shorter episodes barely move the half-hour mean
# the detector exists to correct.
EXPORT_PEAK_WINDOW_S = 300
DEFAULT_DAMPENING_GATE = True
DEFAULT_SUNPOS_DAMPENING = False
# Max shortest-arc azimuth spread (degrees) across configured arrays for which the
# property-wide forecast may be capacity-apportioned to each site. Beyond it the
# arrays peak at different times, so a per-slot capacity split would invent phantom
# timing differences and is skipped (per-site forecast stays unset).
APPORTION_AZIMUTH_TOL = 10.0

# PV input modes — how to interpret the configured pv_actual / pv_export sensors.
#   auto        : detect from state_class + unit_of_measurement
#   power_kw    : instantaneous/averaged power already in kW
#   power_w     : instantaneous/averaged power in W (divided by 1000)
#   energy_kwh  : cumulative energy counter in kWh (delta over the interval)
#   energy_wh   : cumulative energy counter in Wh (delta over the interval)
#   energy_mwh  : cumulative energy counter in MWh (delta over the interval)
PV_INPUT_MODES = [
    "auto",
    "power_kw",
    "power_w",
    "energy_kwh",
    "energy_wh",
    "energy_mwh",
]
DEFAULT_PV_INPUT_MODE = "auto"

# Energy-counter interval acceptance band, as a fraction of the expected update
# interval. A delta measured over a span outside this band (e.g. after a restart
# or a missed cycle) is excluded rather than attributed to a single half-hour slot.
ENERGY_DT_MIN_FRACTION = 0.5
ENERGY_DT_MAX_FRACTION = 2.0

# Internal
UPDATE_INTERVAL_MINUTES = 30
# Seconds past the :00/:30 boundary at which the wall-clock-aligned refresh fires.
# A small positive offset lets boundary energy-counter states post before the
# delta is read (counters update on their own cadence, not exactly on the minute).
HALF_HOUR_REFRESH_OFFSET_SECONDS = 30
DAMPENING_INTERVAL_HOURS = 6
TUNING_INTERVAL_HOURS = 24
# Geometric shading advisory (read-only; never pushed to the base integration).
SHADING_INTERVAL_HOURS = 24
# Records above this solar zenith carry no usable beam and only add noise to the
# sky map, so the advisory query drops them in SQL.
SHADING_ZENITH_MAX = 90.0
# Sky-map cell size. 5 deg of elevation by 15 deg of azimuth was the grid the
# offline analysis fitted; finer cells fragment an already-thin low-sun sample.
SHADING_ELEV_STEP = 5.0
SHADING_AZIM_STEP = 15.0
# A cell needs this many records before its median transmission is reported.
SHADING_MIN_CELL_RECORDS = 5
# Minimum records overall before the advisory reports anything at all.
SHADING_MIN_RECORDS = 200
# Beam fraction above which a record is "beam-dominated" (used to fit the shadow
# mask) and below which it is "diffuse-dominated" (used to fit the sky-view
# factor). Records between the two are used for neither.
SHADING_BEAM_FRAC_HIGH = 0.6
SHADING_BEAM_FRAC_LOW = 0.2
# Elevation above which the array is assumed unshaded, used to fit the intrinsic
# capacity ratio k against the undampened forecast.
SHADING_CLEAN_ELEV_MIN = 35.0
# Mechanism classification. A uniform shadow line leaves the tracker at Vmp, so
# the median voltage ratio between low-sun and high-sun records stays high while
# the irradiance-normalised current ratio falls. Below the bypass ceiling, diodes
# are conducting and a multiplicative transmission factor is not a valid model.
#
# These are looser than the 0.996 a *differential* measurement gives (comparing two
# co-oriented arrays at the same instant), because comparing a single array's low
# sun against its own high sun carries an innocent Vmp drop: Vmp falls
# logarithmically with irradiance and rises as the cells cool. Calibrated on a live
# store where the differential had already proved the shadow uniform — that array
# reads 0.967 here against a current ratio of 0.49, so 0.97 would have misfiled a
# known-uniform shadow as undetermined. A real bypass event drops a whole cell
# string, i.e. a third to a half of the array voltage, so 0.80 separates them with
# room to spare.
SHADING_UNIFORM_VOLTAGE_MIN = 0.92
SHADING_BYPASS_VOLTAGE_MAX = 0.80
# The current ratio must fall at least this far for there to be a loss worth
# classifying at all.
SHADING_MECHANISM_CURRENT_MAX = 0.85
STORAGE_VERSION = 1
OWM_URL = "https://api.openweathermap.org/data/2.5/weather"
# Open-Meteo endpoints (keyless). The forecast API serves recent/current data at
# 15-minute resolution (used for live half-hour collection); the archive API
# serves historical hourly reanalysis (used by the one-pass backfill tool, which
# tolerates its ~5-day finalisation lag).
OPENMETEO_FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
OPENMETEO_ARCHIVE_URL = "https://archive-api.open-meteo.com/v1/archive"
# Days of past 15-minute data each live request carries. The series starts at 00:00
# UTC that many days back, so it always reaches at least OPENMETEO_CATCHUP_S before
# now: a slot whose own request failed is filled from a later cycle's response.
OPENMETEO_PAST_DAYS = 2
OPENMETEO_CATCHUP_S = 48 * 3600
# A request that timed out, could not connect or got a 5xx is tried once more after
# this pause (the 15 s request timeout is separate). A live store lost 128 daylight
# slots this way between June and November 2026, at least one to a TimeoutError.
OPENMETEO_RETRY_DELAY_S = 5.0

# Repair-issue id raised when cloud-driven features (tuning/dampening) are enabled
# but no OpenWeatherMap source is configured. Translation lives under `issues`.
ISSUE_OWM_REQUIRED = "owm_required"

# Orientation-divergence advisory: warn when the tuned orientation disagrees
# materially with the configured (Solcast) one, so a mis-configured site can be
# spotted. **Advisory only** — dampening is still pushed. Suppressing the push (as
# this did before 1.10.0b8) gated a sound measurement on the tuned tilt, which is
# frequently non-identifiable and can swing tens of degrees on noise. Per-site aware.
ISSUE_ORIENTATION_DIVERGED = "orientation_diverged"

# Base granular-dampening conflicts. The base keys its granular dampening table by
# resource_id, but an "all" entry (which it creates for any 48-factor push with no
# site) takes precedence over *every* per-site entry in dampen.py::get_factor — so our
# per-site factors are silently ignored while one exists. Separately, the base discards
# the entire table if its sites disagree on factor count, so pushing 48 into a file
# whose other sites hold 24 would turn dampening off for every site.
BASE_GRANULAR_ALL_KEY = "all"
# Half-hourly factors per push — the base's finest grain, matching Solcast's 30-minute
# periods and our slot grid. Entries we do not manage force the hourly count instead,
# since every site in the base's table must hold the same number.
PUSH_FACTOR_COUNT = 48
HOURLY_FACTOR_COUNT = 24
ISSUE_GRANULAR_CONFLICT = "granular_dampening_conflict"
# Raised while the base's own automatic dampening is on: the base then refuses a manual
# set_dampening, so nothing this integration computes reaches the forecast. Cleared, and
# the blocked push retried, on the first update after it is turned off.
ISSUE_BASE_AUTO_DAMPEN = "base_auto_dampening"
# Legacy repair-issue id, deleted on unload so a pre-1.10.0b8 "dampening gated"
# issue does not linger in the UI after the gate became advisory.
ISSUE_DAMPENING_GATED_LEGACY = "dampening_gated"
# Raised when the manually entered capacity sits materially above the inverter AC
# rating Solcast reports, which is the signature of a DC (module) figure — what the
# field's label wrongly asked for before 1.10.1 (issue #59). Discovery overrides the
# value so the clipping filter still works, but the stored number stays wrong and
# would take over if discovery ever lapsed.
ISSUE_CAPACITY_LOOKS_DC = "capacity_looks_dc"
# Raised when the database was written by a newer release than the one running (a
# downgrade): the store is opened read-only and nothing is recorded or pushed.
ISSUE_SCHEMA_TOO_NEW = "schema_too_new"
# Raised per input when the grid or generation power sensor updates more slowly than
# STEP_INPUT_MAX_GAP_S over STEP_INPUT_CHECK_SLOTS daylight slots: the export-hold
# step counts cannot resolve a step from it. Id is suffixed with the config key.
ISSUE_STEP_INPUT_SLOW = "step_input_slow"
# Real DC/AC ratios run 1.1-1.35; 1.05 catches them while tolerating rounding and
# the odd genuinely oversized-inverter install.
CAPACITY_DC_SUSPECT_RATIO = 1.05
# Seasonal day-of-year window for the dampening query, as days either side of the
# target day. Deliberately asymmetric: the target is always *today*, so the forward
# half can only ever be filled from a previous year and is empty for a first-year
# install. A centred window is therefore permanently half-populated live, which
# truncates the quality-weighted record count and with it alpha (measured: the same
# slot scored alpha 0.31 as "today" against 0.63 once later data had surrounded it).
# Reaching further back puts the extra span where data can actually exist. The
# forward half is kept so a second-year install still matches the season on both
# sides, and because a window that grows on the anniversary would otherwise make
# dampening abruptly shallower on that day.
DAMPENING_WINDOW_BACK_DAYS = 28
DAMPENING_WINDOW_FORWARD_DAYS = 14
DAMPENING_GATE_MIN_RECORDS = 50  # tuning confidence before the advisory may fire
DAMPENING_GATE_TILT_TOL = 15.0  # ° tilt divergence that raises the advisory
DAMPENING_GATE_AZIMUTH_TOL = 25.0  # ° azimuth divergence that raises the advisory
# Sun-position estimator (CONF_SUNPOS_DAMPENING). Fixed in advance from the issue #91
# walk-forward replay (σ 3°/12°, prior 0.5): −20% half-hourly error against the
# standard estimator on a hard-horizon array, −5% on a soft-shaded one, +1.3% on an
# unshaded one. Changing them needs a fresh replay, not a guess.
SUNPOS_SIGMA_ELEV = 3.0  # ° elevation kernel width
SUNPOS_SIGMA_AZIM = 12.0  # ° azimuth kernel width
# Pseudo-energy (kW, half-hour mean) added to both sides of the ratio, so a sparsely
# covered sun position leans toward neutral instead of trusting one or two records.
SUNPOS_PRIOR_KW = 0.5
# Below this geometry-weighted forecast (kW) the sun position has not been seen often
# enough to measure — the slot falls back to the standard estimator. At high
# latitudes this is the winter case: the sun sinks below anything recorded so far.
SUNPOS_MIN_COVERAGE_KW = 2.0

# Sensor keys
SENSOR_FORECAST_NOW = "forecast_now"
SENSOR_FORECAST_TODAY = "forecast_today"
SENSOR_TUNING_TILT = "tuning_tilt"
SENSOR_TUNING_AZIMUTH = "tuning_azimuth"
SENSOR_TUNING_RMSE = "tuning_rmse"
SENSOR_TUNING_EXPORT_EXCLUDED = "tuning_export_excluded"
SENSOR_DB_RECORDS = "db_records"
SENSOR_CURRENT_DAMPENING = "current_dampening"
SENSOR_DAMPENING = "dampening"
SENSOR_WEATHER_TEMP = "weather_temp"
SENSOR_WEATHER_CLOUDS = "weather_clouds"
SENSOR_BATTERY_CHARGE = "battery_charge"
SENSOR_PV_ACTUAL = "pv_actual"
SENSOR_PV_EXPORT = "pv_export"
SENSOR_BASE_STATUS = "base_status"
SENSOR_MPPT_DC = "mppt_dc"
SENSOR_PV_CONFIDENCE = "pv_forecast_confidence"
SENSOR_SHADING_ADVISORY = "shading_advisory"
SENSOR_SITE_SHADING_ADVISORY = "site_shading_advisory"

# Services
SERVICE_RUN_PV_TUNING = "run_pv_tuning"
SERVICE_RUN_DAMPENING_UPDATE = "run_dampening_update"
SERVICE_FETCH_WEATHER = "fetch_weather"
SERVICE_COMPACT_DATABASE = "compact_database"
