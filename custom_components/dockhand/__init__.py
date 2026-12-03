import logging
import time
from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Any

from homeassistant.components.automation import EVENT_AUTOMATION_RELOADED
from homeassistant.config_entries import ConfigEntry, ConfigEntryState
from homeassistant.core import Event, HomeAssistant, callback
from homeassistant.exceptions import ConfigEntryAuthFailed, ConfigEntryNotReady
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers import issue_registry as ir
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.start import async_at_started
from homeassistant.helpers.typing import ConfigType

from .api import DockhandClient
from .const import (
    _LEGACY_CONF_PASSWORD,
    _LEGACY_CONF_SESSION_COOKIE,
    _LEGACY_CONF_USERNAME,
    CONF_API_TOKEN,
    CONF_API_URL,
    CONF_ENABLE_IMAGES,
    CONF_ENABLE_NETWORKS,
    CONF_ENABLE_PRECISE_UPDATES,
    CONF_ENABLE_RESOURCE_STATS,
    CONF_ENABLE_RUNTIME_CONTROLS,
    CONF_ENABLE_SCHEDULES,
    CONF_ENABLE_UPDATE_ENTITIES,
    CONF_ENABLE_VOLUMES,
    CONF_VERIFY_SSL,
    DEFAULT_ENABLE_RESOURCE_STATS,
    DEFAULT_ENABLE_UPDATE_ENTITIES,
    DOMAIN,
    OPTION_KEYS,
    PLATFORMS,
    SCHEMA,
    SCHEMA_MINOR_VERSION,
    SCHEMA_VERSION,
    removed_to_drop,
    removed_to_keep,
    renames_to_mirror,
    renames_to_translate,
)
from .coordinator import (
    DockhandFastCoordinator,
    DockhandSlowCoordinator,
    DockhandUpdateCoordinator,
    DockhandVersionCoordinator,
)
from .entity_defaults import async_enable_chosen, async_enable_runtime_controls
from .events import DockhandEventStream
from .helpers import (
    CONTAINER_STATS_SUFFIXES,
    CONTAINER_VULNERABILITY_SUFFIXES,
    STACK_STATS_SUFFIXES,
    VOLUME_SUFFIXES,
    _all_envs,
    _compose_project,
    _container_device_version,
    _container_has_healthcheck,
    _coordinator_env,
    _device_by_identifier,
    _device_id_container,
    _device_id_env,
    _device_id_instance,
    _device_id_schedule,
    _device_id_schedules_hub,
    _device_id_stack,
    _device_id_volume,
    _ensure_env_devices,
    _ensure_hub_devices,
    _instance_device,
    _stack_has_system_container,
    device_fields,
    image_repository_names,
    image_unique_id,
    network_unique_id,
)
from .installs import DockhandInstaller
from .migration import async_run_migrations
from .retired import async_check_retired_entities, retired_entity
from .services import async_setup_services

_LOGGER = logging.getLogger(__name__)

# Suffixes for conditionally-present entities that live on a container's or
# stack's own device but can't rely purely on device-removal cascade for
# cleanup, since the device itself often persists after the entity should
# disappear (feature toggled off, or Dockhand reclassifying a stack).
# Shared between _build_live_sets (constructing the live set) and
# _cleanup_stale_registry (matching against it) — see both for context.
_RUNTIME_CONTROL_SUFFIXES = (
    "memory_limit",
    "cpu_limit",
    "pids_limit",
    "restart_policy",
)
_GIT_STACK_SUFFIXES = (
    "git_sync_status",
    "git_last_sync",
    "git_sync_error",
    "git_deploy",
    "git_auto_deploy",
)
# Running switch + restart button + auto-update switch — suppressed for
# system containers/stacks containing one, so unlike most container/stack
# entities these can't rely purely on device cascade either.
_CONTAINER_ACTION_SUFFIXES = ("running", "restart", "auto_update", "pause")
_STACK_ACTION_SUFFIXES = ("running", "restart")
# The stack's Updates available binary sensor and update count sensor:
# present only where Dockhand reports a stack's updates (1.0.37+).
_STACK_UPDATE_SUFFIXES = ("_updates_available", "_update_count")

# Exact, full unique_id suffixes for standalone env-level entities that are NOT
# conditionally-suppressed and rely purely on device-removal cascade (i.e. they
# should never reach the type-dispatch below at all), but whose own naming
# happens to start with a word that's ALSO one of the reserved type tokens the
# dispatch below matches on (position-2 after splitting on "_" — see the
# entity-registry pass). Position-2 matching alone can't tell these apart from
# an actual tracked entity of that type, since it only looks at the first word:
# {entry_id}_{env_id}_update_check_enabled and
# {entry_id}_{env_id}_image_prune_enabled would be swept up by the
# "update"/"image" branches and removed on every online poll, though they're
# ordinary always-on binary sensors. Checked as an exact full-suffix match (not
# a prefix), immediately after computing uid_type, before any dispatch branch
# runs. If a future entity's name happens to collide the same way, add its
# exact suffix here rather than trying to make the position-2 dispatch itself
# smarter.
_TYPE_COLLISION_EXCLUDED_SUFFIXES = (
    "_update_check_enabled",
    "_image_prune_enabled",
)


@dataclass
class DockhandData:
    """Runtime data stored on the config entry."""

    client: DockhandClient
    fast_coordinator: DockhandFastCoordinator
    slow_coordinator: DockhandSlowCoordinator
    update_coordinator: DockhandUpdateCoordinator | None
    version_coordinator: DockhandVersionCoordinator
    event_stream: DockhandEventStream
    installer: DockhandInstaller
    # Which entities (domain-prefixed unique_ids) have been added to HA
    # during *this* setup's lifetime — reset fresh every time
    # async_setup_entry runs (fresh instance created below), which is
    # exactly the point: this must NOT survive a reload or restart, unlike
    # the entity registry, which does. See helpers.py's already_registered()
    # for why the registry can't answer this: it says "did this unique_id
    # ever exist," not "is a live object backing it right now," and after
    # a reload the second answer is "no" for everything.
    known_entity_ids: set[str] = field(default_factory=set)
    # Tracks entities whose re-add has been scheduled via async_add_entities
    # but whose asyncio task has not yet completed (i.e. the entity is not
    # yet back in the registry). Prevents duplicate re-add tasks from being
    # scheduled when the coordinator fires multiple refreshes in quick
    # succession during the narrow window between "cleanup removed the
    # registry entry" and "the re-add task finishes." See
    # helpers.py's already_registered() for the full explanation.
    pending_readd_entity_ids: set[str] = field(default_factory=set)
    # What the last registry cleanup saw: the live sets and how many devices
    # and entities the entry had afterwards. While neither changes there is
    # nothing new to remove, so most polls skip the registry passes.
    cleanup_seen: tuple[dict[str, Any], int, int] | None = None


# Typed config entry alias — used throughout all platform setup functions
# so that entry.runtime_data is typed as DockhandData without casting.
type DockhandConfigEntry = ConfigEntry[DockhandData]

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Register the integration's actions, once, whatever entries exist."""
    async_setup_services(hass)
    return True


def _normalized_entry_config(
    data: Mapping[str, Any],
    options: Mapping[str, Any],
    schema: tuple[int, int] = SCHEMA,
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Return (data, options) with every setting under its current name, in
    entry.options where the Configure dialog keeps it, and also under any
    old name a release on the previous schema version still reads.

    In order:
      1. Old option names still translated (renames_to_translate) become
         current ones. An old name wins over a current one: after a
         downgrade, the older release writes only the old name, so a
         difference means it changed there.
      2. Settings stored in entry.data by releases before 1.7.1, whose setup
         form saved them with the connection details, move to entry.options.
         A value already in options wins, as it always has for every read.
      3. Removed settings (REMOVED_OPTIONS) are dropped from both once a
         schema bump has passed their removal; until then their stored
         value stays for the previous schema version's releases.
      4. Each old name still mirrored (renames_to_mirror: renames made at
         this schema version) gets the current value again, so a downgrade
         to a release on the previous schema version keeps the setting.
         Once a rename stops being mirrored (the next schema bump), step 1
         removes its leftover copy and nothing writes it back.

    Pure and idempotent — an already-normalized entry comes back unchanged.
    Run on every setup, not only from async_migrate_entry: after a
    downgrade and re-upgrade the entry's version is already current, so no
    migration step runs, and this is what picks up changes made meanwhile.
    """
    translate = renames_to_translate(schema)
    new_data = dict(data)
    new_options = dict(options)
    for old, current in translate.items():
        if old in new_options:
            new_options[current] = new_options.pop(old)
    stored = set(OPTION_KEYS) | removed_to_keep(schema)
    dropped = removed_to_drop(schema)
    for key in list(new_data):
        current = translate.get(key, key)
        if current in stored:
            new_options.setdefault(current, new_data.pop(key))
        elif current in dropped:
            del new_data[key]
    for key in dropped:
        new_options.pop(key, None)
    for old, current in renames_to_mirror(schema).items():
        if current in new_options:
            new_options[old] = new_options[current]
    return new_data, new_options


async def async_migrate_entry(hass: HomeAssistant, entry: DockhandConfigEntry) -> bool:
    """Bring a config entry up to the current schema version.

    All of it is _normalized_entry_config(): renames (RENAMED_OPTIONS in
    const.py) and moving settings out of entry.data.

    - An entry from the previous schema major or later (back to 1.8.0's
      version 2 today) is migrated.
    - An entry more than one schema major old is refused: its renames are
      no longer kept, so migrating it would silently drop settings. Home
      Assistant then shows the integration as failed to set up, and it has
      to be removed and added again.
    - An entry exactly one minor version NEWER than this code (written by
      the next schema version's release, then downgraded to this one) is
      accepted unchanged. Home Assistant only calls this for it because the
      minor versions differ; settings that release renamed are still
      readable here because it keeps the old names up to date too
      (renames_to_mirror).
    - An entry two or more minor versions newer is refused: the release that
      wrote it no longer keeps the old names this code reads, so loading it
      would silently put those settings back to their defaults. Upgrading
      again, or removing and re-adding the integration, fixes it. A newer
      MAJOR version is refused by Home Assistant itself, before this runs.
    """
    if entry.version < SCHEMA_VERSION - 1:
        _LOGGER.error(
            "Dockhand: config entry %s is at schema version %s, too old to "
            "migrate to %s.%s — remove the integration and add it again",
            entry.entry_id,
            entry.version,
            SCHEMA_VERSION,
            SCHEMA_MINOR_VERSION,
        )
        return False
    if (
        entry.version == SCHEMA_VERSION
        and entry.minor_version > SCHEMA_MINOR_VERSION + 1
    ):
        _LOGGER.error(
            "Dockhand: config entry %s was saved by a newer release (schema "
            "version %s.%s); this release can only load entries up to %s.%s — "
            "upgrade the integration again, or remove it and add it again",
            entry.entry_id,
            entry.version,
            entry.minor_version,
            SCHEMA_VERSION,
            SCHEMA_MINOR_VERSION + 1,
        )
        return False
    if (entry.version, entry.minor_version) < (SCHEMA_VERSION, SCHEMA_MINOR_VERSION):
        data, options = _normalized_entry_config(entry.data, entry.options)
        hass.config_entries.async_update_entry(
            entry,
            data=data,
            options=options,
            version=SCHEMA_VERSION,
            minor_version=SCHEMA_MINOR_VERSION,
        )
        _LOGGER.info(
            "Dockhand: migrated config entry %s to schema version %s.%s",
            entry.entry_id,
            SCHEMA_VERSION,
            SCHEMA_MINOR_VERSION,
        )
    return True


async def async_setup_entry(hass: HomeAssistant, entry: DockhandConfigEntry) -> bool:
    """Set up Dockhand from a config entry."""
    verify_ssl = bool(entry.data.get(CONF_VERIFY_SSL, True))
    session = async_get_clientsession(hass, verify_ssl=verify_ssl)
    client = DockhandClient(session, entry.data)

    # Detect legacy config entries (pre-1.2.0) that used session-cookie auth.
    has_legacy = entry.data.get(_LEGACY_CONF_USERNAME) or entry.data.get(
        _LEGACY_CONF_SESSION_COOKIE
    )
    if has_legacy:
        if entry.data.get(CONF_API_TOKEN):
            # Reauth flow already stored a token — strip the legacy keys so
            # this migration path is only triggered once.
            clean = {
                k: v
                for k, v in entry.data.items()
                if k
                not in (
                    _LEGACY_CONF_USERNAME,
                    _LEGACY_CONF_PASSWORD,
                    _LEGACY_CONF_SESSION_COOKIE,
                )
            }
            hass.config_entries.async_update_entry(entry, data=clean)
        else:
            # No token yet — prompt the user to provide one via reauth.
            raise ConfigEntryAuthFailed(
                translation_domain=DOMAIN,
                translation_key="session_auth_unsupported",
            )

    data, options = _normalized_entry_config(entry.data, entry.options)
    if data != entry.data or options != entry.options:
        # Before the update listener is registered, so this doesn't reload.
        hass.config_entries.async_update_entry(entry, data=data, options=options)
    config = dict(entry.options)

    fast_coordinator = DockhandFastCoordinator(hass, client, config, entry=entry)
    slow_coordinator = DockhandSlowCoordinator(
        hass, client, config, fast_coordinator, entry=entry
    )

    # Update coordinator (Tier 2) is optional — created whenever
    # CONF_ENABLE_PRECISE_UPDATES is on, regardless of
    # CONF_ENABLE_UPDATE_ENTITIES. Deliberately NOT AND'd with the
    # update-entities toggle: the env-level "Check for updates" button
    # (button.py's DockhandCheckUpdatesButton) forces a real registry
    # check that also refreshes Dockhand's own cached values — which
    # other things (e.g. the stack binary sensor's pending-updates
    # attributes) still consume even with update entities turned off, so
    # that button and this coordinator should keep working either way.
    # It's specifically the *bulk "Update all" button* that must not
    # exist without update entities (see button.py/__init__.py's
    # _build_live_sets) — that's the actual "backdoor to performing
    # updates from HA" concern from github.com/raetha/ha-dockhand/issues/23,
    # not this read-only check.
    update_coordinator: DockhandUpdateCoordinator | None = None
    if config.get(CONF_ENABLE_PRECISE_UPDATES):
        update_coordinator = DockhandUpdateCoordinator(
            hass, client, fast_coordinator, config, entry=entry
        )

    try:
        # Fast coordinator must succeed — it provides the environment list that
        # all entity platforms depend on.
        await fast_coordinator.async_config_entry_first_refresh()
    except ConfigEntryAuthFailed:
        raise
    except Exception as err:
        raise ConfigEntryNotReady(
            translation_domain=DOMAIN,
            translation_key="setup_failed",
            translation_placeholders={"error": str(err)},
        ) from err

    # Never fatal: the version only labels the instance device.
    version_coordinator = DockhandVersionCoordinator(hass, client, entry=entry)

    entry.runtime_data = DockhandData(
        client=client,
        fast_coordinator=fast_coordinator,
        slow_coordinator=slow_coordinator,
        update_coordinator=update_coordinator,
        version_coordinator=version_coordinator,
        event_stream=DockhandEventStream(hass, entry),
        installer=DockhandInstaller(
            hass, entry.entry_id, client, fast_coordinator, update_coordinator
        ),
    )

    # Run any pending one-time registry migrations BEFORE pre-registering
    # devices.  Migration must see the old registry state; _register_devices
    # calls async_get_or_create with the new entry-scoped identifiers, so if
    # it ran first the new-format devices would already exist and migration
    # would collide trying to rename the old bare-identifier devices to the
    # same names.  Migrations are idempotent — safe to call on every setup.
    # All migration logic lives in migration.py.  Unwrapped here
    # (fast_coordinator.data is now {"environments": {...}}) so migration.py's
    # own functions keep receiving the same flat per-env dict shape they always
    # have — they don't need to know about the wrapper at all.
    async_run_migrations(hass, entry, _all_envs(fast_coordinator.data))

    # Pre-register group devices so they appear with correct names before
    # entity platforms load.  Must run AFTER async_run_migrations (above) so
    # that async_get_or_create finds already-renamed identifiers in the
    # registry rather than creating duplicate new-format devices alongside
    # surviving old-format ones.
    base_url = entry.data.get(CONF_API_URL, "")
    dr.async_get(hass).async_get_or_create(
        config_entry_id=entry.entry_id,
        **device_fields(_instance_device(entry.entry_id, base_url, entry.title)),
    )
    # No entity listens to this coordinator, so this listener is also what
    # keeps it polling.
    entry.async_on_unload(
        version_coordinator.async_add_listener(
            lambda: _update_instance_version(hass, entry)
        )
    )
    _register_devices(hass, entry, fast_coordinator, slow_coordinator, config, base_url)
    entry.async_on_unload(
        fast_coordinator.async_add_listener(
            lambda: _update_container_versions(hass, entry)
        )
    )

    # Only the fast data is needed to set up; the rest is fetched right after,
    # so setup doesn't wait on it: the slow fetch reads several endpoints per
    # environment, and a precise update check asks every image's registry
    # (it may take minutes). Their entities are unavailable until it lands,
    # and the ones that need its data are added then; a failure waits for the
    # next poll, as it always has.
    for name, coordinator in (
        ("slow data", slow_coordinator),
        ("update check", update_coordinator),
        ("version", version_coordinator),
    ):
        if coordinator is not None:
            entry.async_create_background_task(
                hass, coordinator.async_refresh(), f"dockhand first {name} refresh"
            )

    # Run cleanup immediately on setup so that stale registry entries from a
    # previous install/reload are removed before platforms add new entities.
    # Without this, entities pruned between reloads persist in the registry
    # and cause _2/_3/etc suffixes when new entities with the same name register.
    _cleanup_stale_registry(hass, entry)

    # Releases up to 2.1.0 raised a repair while Dockhand polled for events;
    # Home Assistant keeps one the user ignored, so clear it.
    ir.async_delete_issue(hass, DOMAIN, f"{entry.entry_id}_event_collection_poll")

    # Automations and scripts load after integrations, so whether they still
    # use a retired entity is only known once Home Assistant has started.
    @callback
    def _check_retired(_: HomeAssistant | Event) -> None:
        async_check_retired_entities(hass, entry.entry_id)

    entry.async_on_unload(async_at_started(hass, _check_retired))
    entry.async_on_unload(
        hass.bus.async_listen(EVENT_AUTOMATION_RELOADED, _check_retired)
    )

    # All three coordinators share the same cleanup listener — guard logic is
    # handled inside _cleanup_stale_registry.
    entry.async_on_unload(
        fast_coordinator.async_add_listener(
            lambda: _cleanup_stale_registry(hass, entry)
        )
    )
    entry.async_on_unload(
        slow_coordinator.async_add_listener(
            lambda: _cleanup_stale_registry(hass, entry)
        )
    )
    if update_coordinator is not None:
        entry.async_on_unload(
            update_coordinator.async_add_listener(
                lambda: _cleanup_stale_registry(hass, entry)
            )
        )

    # Reload the whole entry whenever options change (the Configure flow,
    # config_flow.py's async_step_init), so a changed option takes effect
    # right away instead of only on the next poll or a manual reload —
    # standard HA pattern for this. A full reload re-runs async_setup_entry
    # from scratch, so this also naturally re-evaluates every conditional
    # entity-creation branch (container stats, precise updates, etc.)
    # against the new option values immediately.
    entry.async_on_unload(entry.add_update_listener(_async_reload_entry))

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    async_enable_runtime_controls(hass, entry)
    async_enable_chosen(hass, entry)

    entry.runtime_data.event_stream.async_setup()

    return True


def _update_instance_version(hass: HomeAssistant, entry: DockhandConfigEntry) -> None:
    """Show a Dockhand upgrade on the instance device."""
    version = entry.runtime_data.version_coordinator.data
    registry = dr.async_get(hass)
    device = _device_by_identifier(
        registry, (DOMAIN, _device_id_instance(entry.entry_id)), entry.entry_id
    )
    if version and device is not None and device.sw_version != version:
        registry.async_update_device(device.id, sw_version=version)


def _update_container_versions(hass: HomeAssistant, entry: DockhandConfigEntry) -> None:
    """Keep each container device's version on its image's, which changes
    when the container is recreated on a new image. Devices are registered
    by their entities, so a container seen before its device is skipped
    until the next poll."""
    registry = dr.async_get(hass)
    for env_id, env in _all_envs(entry.runtime_data.fast_coordinator.data).items():
        for container in env.get("containers") or []:
            name = container.get("name")
            if not name:
                continue
            device = _device_by_identifier(
                registry,
                (DOMAIN, _device_id_container(entry.entry_id, env_id, name)),
                entry.entry_id,
            )
            version = _container_device_version(container)
            if device is not None and device.sw_version != version:
                registry.async_update_device(device.id, sw_version=version)


async def _async_reload_entry(hass: HomeAssistant, entry: DockhandConfigEntry) -> None:
    await hass.config_entries.async_reload(entry.entry_id)


def _register_devices(
    hass: HomeAssistant,
    entry: DockhandConfigEntry,
    fast_coordinator: DockhandFastCoordinator,
    slow_coordinator: DockhandSlowCoordinator,
    config: dict,
    base_url: str = "",
) -> None:
    """Pre-register environment hub devices and type-group child devices.

    Runs after both coordinators have completed their first refresh so that
    Networks/Images/Volumes group devices are only created when that feature is
    enabled AND the slow coordinator has confirmed the resources actually exist.
    The Containers group is still governed by fast data (compose vs freestanding).

    Delegates all per-env device creation to _ensure_env_devices (helpers.py),
    which is the single source of truth for device names, models, entry_type,
    and via_device relationships.
    """
    enable_schedules = bool(config.get(CONF_ENABLE_SCHEDULES, False))
    enable_images = bool(config.get(CONF_ENABLE_IMAGES, False))
    enable_volumes = bool(config.get(CONF_ENABLE_VOLUMES, False))
    enable_networks = bool(config.get(CONF_ENABLE_NETWORKS, False))

    all_schedules = (slow_coordinator.data or {}).get("schedules") or []

    for env_id, env_data in _all_envs(fast_coordinator.data).items():
        stats = env_data.get("stats") or {}
        env_name = stats.get("name", f"Environment {env_id}")
        slow_env = _coordinator_env(slow_coordinator.data, env_id)
        env_schedules = [s for s in all_schedules if s.get("environmentId") == env_id]
        _ensure_env_devices(
            hass,
            entry.entry_id,
            base_url,
            env_id,
            env_name,
            containers=env_data.get("containers") or [],
            stacks=env_data.get("stacks") or [],
            networks=slow_env.get("networks"),
            images=slow_env.get("images"),
            volumes=slow_env.get("volumes"),
            schedules=env_schedules,
            enable_networks=enable_networks,
            enable_images=enable_images,
            enable_volumes=enable_volumes,
            enable_schedules=enable_schedules,
        )

    if enable_schedules:
        _ensure_hub_devices(
            hass,
            entry.entry_id,
            base_url,
            all_schedules,
        )


def _build_live_sets(entry: DockhandConfigEntry) -> dict[str, Any]:
    """Derive the complete set of live identifiers from all coordinator data.

    Returns a dict with keys:
        env_ids                  set[int]   — environments currently in fast data
        online_env_ids           set[int]   — environments with online=True (or unknown)
        hawser_edge_env_ids      set[int]   — environments connected by Hawser Edge
        containers               set[str]   — live device identifiers
                                              (container_<env_id>_<name>)
        stacks                   set[str]   — live device identifiers
                                              (stack_<env_id>_<name>)
        containers_group_env_ids set[int]   — env_ids with ≥1 freestanding
                                              container; the Containers group
                                              device is only valid for these
        stacks_group_env_ids     set[int]   — env_ids with ≥1 stack; the
                                              Stacks group device is only
                                              valid for these
        containers_fetch_ok_env_ids set[int] — env_ids whose containers list
                                              is trusted as complete this cycle:
                                              the fetch didn't fail, and an empty
                                              list was confirmed by the
                                              coordinator (unconfirmed).
                                              Gates every container-derived set
                                              above.
        stacks_fetch_ok_env_ids set[int]    — same as containers_fetch_ok_env_ids,
                                              for stacks (stacks, stack_action_uids,
                                              stack_deploy_uids,
                                              stack_updates_available_uids).
        schedules                set[str]   — live device identifiers (schedule_<id>)
        schedule_env_group_ids   set[int]   — env_ids with ≥1 live env-scoped
                                              schedule (environmentId == env_id);
                                              that env's Schedules group device
                                              is only valid for these
        images_group_env_ids     set[int]   — env_ids with ≥1 live image;
                                              that env's Images group device
                                              is only valid for these
        networks_group_env_ids   set[int]   — env_ids with ≥1 live network;
                                              that env's Networks group device
                                              is only valid for these
        volumes_group_env_ids    set[int]   — env_ids with ≥1 live volume;
                                              that env's Volumes group device
                                              is only valid for these
        images_fetch_ok_env_ids  set[int]   — env_ids whose images fetch
                                              specifically succeeded this
                                              cycle (regardless of result).
                                              An env's absence from
                                              images_group_env_ids only means
                                              "confirmed empty" if it's ALSO
                                              present here — otherwise the
                                              fetch itself failed and got
                                              silently defaulted to empty
                                              (see coordinator.py's _unwrap),
                                              which must not be mistaken for
                                              "genuinely has none."
        networks_fetch_ok_env_ids set[int]  — see images_fetch_ok_env_ids.
        volumes_fetch_ok_env_ids  set[int]  — see images_fetch_ok_env_ids.
        git_stacks_fetch_ok_env_ids set[int] — see images_fetch_ok_env_ids.
        enable_images            bool       — raw config flag, poll-independent.
                                              Used only to decide "feature is
                                              off entirely, remove the group
                                              device unconditionally" — NOT
                                              for the "confirmed empty" case,
                                              which needs slow_valid/online
                                              gating instead (see enable_networks/
                                              enable_volumes/schedules_feature_enabled).
        enable_networks           bool      — see enable_images.
        enable_volumes            bool      — see enable_images.
        schedules_feature_enabled bool      — raw CONF_ENABLE_SCHEDULES flag,
                                              poll-independent (unlike
                                              schedules_enabled below, which is
                                              also gated on a successful slow
                                              poll and therefore unsafe to use
                                              for "feature is off, remove
                                              unconditionally" — that would
                                              wrongly fire during a transient
                                              slow-coordinator failure too).
        image_uids               set[str]   — live entity unique_ids
        network_uids             set[str]   — live entity unique_ids
        volume_uids               set[str]  — live entity unique_ids
        volumes                   set[str]  — live volume device identifiers
                                              (empty while volumes are off)
        update_uids              set[str]   — live entity unique_ids (Tier 1 — one
                                              per container while update entities
                                              are enabled, not the optional Tier 2
                                              update_coordinator)
        bulk_update_uids         set[str]   — live entity unique_ids (env-level
                                              "Update all" button, while update
                                              entities are on)
        runtime_control_uids     set[str]   — live entity unique_ids (memory/cpu/
                                              pids/restart-policy number/select)
        container_stats_uids     set[str]   — live entity unique_ids (the 8
                                              container CPU/memory/network/
                                              block-I/O sensors, only while
                                              "Enable container and stack stats" is on)
        stack_stats_uids         set[str]   — live entity unique_ids (Dockhand's
                                              own stack totals, while the
                                              container stats option is on
                                              and Dockhand has the endpoint)
        stack_stats_fetch_ok_env_ids set[int] — envs whose stack stats
                                              fetch didn't fail this poll
        git_stack_uids           set[str]   — live entity unique_ids (git stack
                                              sensors/binary_sensor/buttons/switch)
        container_action_uids    set[str]   — live entity unique_ids (running
                                              switch + restart button +
                                              auto-update switch, suppressed
                                              for system containers)
        stack_action_uids        set[str]   — live entity unique_ids (running
                                              switch + restart button, suppressed
                                              for stacks with a system container)
        stack_deploy_uids        set[str]   — live entity unique_ids (Deploy
                                              button, internal stacks with
                                              no system container only)
        stack_updates_available_uids set[str] — live entity unique_ids
                                              (updates-available sensor,
                                              feature-detected on Dockhand
                                              1.0.37+)
        health_uids               set[str]  — live entity unique_ids (Health
                                              sensor, only for containers with
                                              a healthcheck configured)
        container_vulnerability_uids set[str] — live entity unique_ids (the
                                              per-container vulnerability
                                              sensors, while Dockhand groups
                                              its counts by container)
        container_vulnerabilities_fetch_ok_env_ids set[int] — env_ids in the
                                              slow data whose grouped counts
                                              weren't a fetch failure
        slow_valid               bool       — slow coordinator last poll succeeded
        slow_env_ids             set[int]   — envs present in slow data (for Guard 3)
    """
    fast_data = _all_envs(entry.runtime_data.fast_coordinator.data)
    slow = entry.runtime_data.slow_coordinator
    slow_data = slow.data or {}

    entry_config = entry.options
    runtime_controls_enabled = bool(
        entry_config.get(CONF_ENABLE_RUNTIME_CONTROLS, False)
    )
    container_stats_enabled = bool(
        entry_config.get(CONF_ENABLE_RESOURCE_STATS, DEFAULT_ENABLE_RESOURCE_STATS)
    )
    # Raw config flags, poll-independent — used only for the "feature is off
    # entirely, remove the group device unconditionally" cleanup case. Do not
    # use these for detecting "confirmed empty while enabled" — that needs
    # slow_valid/online gating (see images_group_env_ids etc. below).
    enable_images = bool(entry_config.get(CONF_ENABLE_IMAGES, False))
    enable_networks = bool(entry_config.get(CONF_ENABLE_NETWORKS, False))
    enable_volumes = bool(entry_config.get(CONF_ENABLE_VOLUMES, False))
    schedules_feature_enabled = bool(entry_config.get(CONF_ENABLE_SCHEDULES, False))

    env_ids: set[int] = set(fast_data.keys())
    containers: set[str] = set()
    stacks: set[str] = set()
    # Env IDs that have at least one freestanding (non-Compose) container.
    # The Containers group device is only valid when this set includes the env_id.
    containers_group_env_ids: set[int] = set()
    # Env IDs that have at least one stack, period — no freestanding-only
    # distinction the way containers has, since every stack counts. The
    # Stacks group device is only valid when this set includes the env_id.
    stacks_group_env_ids: set[int] = set()
    # Runtime control number/select entities (memory/cpu/pids/restart-policy) —
    # live on the container's own device, but only exist for stack-less,
    # non-system containers when the feature is enabled, so (unlike other
    # container-scoped entities) they need explicit tracking rather than
    # relying purely on device-removal cascade.
    runtime_control_uids: set[str] = set()
    container_stats_uids: set[str] = set()
    # Dockhand's own stack totals — same option, Dockhand 1.0.52+.
    stack_stats_uids: set[str] = set()
    # Tier 1 update entities — live for every container whenever
    # CONF_ENABLE_UPDATE_ENTITIES is on (default True).
    # Entirely fast-data-derived; Tier 2/update coordinator is purely
    # additive and has no bearing on which update entities should exist —
    # see update.py's module docstring.
    update_uids: set[str] = set()
    # Running switch + restart button + auto-update switch — live on the
    # container's/stack's own device, but suppressed for system containers
    # (Dockhand itself, or a Hawser agent) and for any stack containing
    # one, since those are required for Dockhand to keep managing the
    # host at all.
    container_action_uids: set[str] = set()
    stack_action_uids: set[str] = set()
    # Stack updates-available binary sensor — feature-detected (Dockhand
    # 1.0.37+): live whenever "updatesAvailable" is present as a key on
    # the stack at all, regardless of its value.
    stack_updates_available_uids: set[str] = set()
    # Deploy button — live only for internal (non-git, non-untracked)
    # stacks with no system container, confirmed from Dockhand's own
    # frontend source that its equivalent Redeploy control is hidden for
    # any other sourceType.
    stack_deploy_uids: set[str] = set()
    # Health sensor — live only for containers with a Docker healthcheck
    # configured. Like the runtime controls above, this can change while
    # the container device persists (an image update can add or remove
    # a HEALTHCHECK instruction), so it needs the same explicit tracking.
    health_uids: set[str] = set()
    # Bulk "Update all" button — env-level, conditionally present (not
    # just conditionally enabled) matching Dockhand's own {#if
    # updatableContainersCount > 0} gating: live only while
    # CONF_ENABLE_UPDATE_ENTITIES is on AND at least one non-system-
    # container pending update exists in the environment.
    #
    # The Update all button exists in every environment while update
    # entities are on; button.py makes it unavailable when nothing can be
    # updated.
    bulk_update_uids: set[str] = set()
    update_entities_enabled = entry.options.get(
        CONF_ENABLE_UPDATE_ENTITIES, DEFAULT_ENABLE_UPDATE_ENTITIES
    )

    # Which envs' containers/stacks fetch specifically succeeded this cycle
    # (see coordinator.py's DockhandFastCoordinator._fetch and _unwrap's own
    # doc comment) — the highest-stakes version of the fetch_failures
    # pattern in this whole file, since containers/stacks are what
    # determines the single most commonly-used entities this integration
    # creates. An env absent from containers_fetch_ok_env_ids means don't
    # trust this env's absence from `containers`/`containers_group_env_ids`/
    # every container-derived uid set below as confirmed-empty — same for
    # stacks_fetch_ok_env_ids and `stacks`/every stack-derived uid set.
    containers_fetch_ok_env_ids: set[int] = set()
    stacks_fetch_ok_env_ids: set[int] = set()
    # Envs whose stack stats weren't a fetch failure this poll — including
    # ones with the option off or a Dockhand without the endpoint, where
    # there genuinely are none.
    stack_stats_fetch_ok_env_ids: set[int] = set()

    for env_id, env_data in fast_data.items():
        has_freestanding = False
        env_failures: set[str] = env_data.get("fetch_failures") or set()
        env_containers = env_data.get("containers") or []
        unconfirmed: set[str] = env_data.get("unconfirmed") or set()
        if "containers" not in env_failures:
            if "containers" not in unconfirmed:
                containers_fetch_ok_env_ids.add(env_id)
        if update_entities_enabled:
            bulk_update_uids.add(f"{entry.entry_id}_{env_id}_bulk_update")
        # Every container counts here whatever the options say: these sets
        # decide which container devices and entities survive cleanup.
        for c in env_containers:
            name = c.get("name", "")
            if name:
                containers.add(_device_id_container(entry.entry_id, env_id, name))
                if update_entities_enabled:
                    update_uids.add(f"{entry.entry_id}_{env_id}_update_{name}")
                if not c.get("systemContainer"):
                    for suffix in _CONTAINER_ACTION_SUFFIXES:
                        container_action_uids.add(
                            f"{entry.entry_id}_{env_id}_container_{name}_{suffix}"
                        )
                if _container_has_healthcheck(c):
                    health_uids.add(
                        f"{entry.entry_id}_{env_id}_container_{name}_health"
                    )
                if container_stats_enabled:
                    for suffix in CONTAINER_STATS_SUFFIXES:
                        container_stats_uids.add(
                            f"{entry.entry_id}_{env_id}_container_{name}{suffix}"
                        )
            is_stackless = not _compose_project(c)
            if is_stackless:
                has_freestanding = True
                if runtime_controls_enabled and name and not c.get("systemContainer"):
                    for suffix in _RUNTIME_CONTROL_SUFFIXES:
                        runtime_control_uids.add(
                            f"{entry.entry_id}_{env_id}_container_{name}_{suffix}"
                        )
        if has_freestanding:
            containers_group_env_ids.add(env_id)
        if "stack_stats" not in env_failures:
            stack_stats_fetch_ok_env_ids.add(env_id)
        stack_stats_supported = env_data.get("stack_stats") is not None
        if "stacks" not in env_failures:
            if "stacks" not in unconfirmed:
                stacks_fetch_ok_env_ids.add(env_id)
            for s in env_data.get("stacks") or []:
                stack_name = s["name"]
                stacks.add(_device_id_stack(entry.entry_id, env_id, stack_name))
                stacks_group_env_ids.add(env_id)
                has_system = _stack_has_system_container(
                    entry.runtime_data.fast_coordinator, env_id, s
                )
                if not has_system:
                    for suffix in _STACK_ACTION_SUFFIXES:
                        stack_action_uids.add(
                            f"{entry.entry_id}_{env_id}_stack_{stack_name}_{suffix}"
                        )
                if not has_system and s.get("sourceType") == "internal":
                    stack_deploy_uids.add(
                        f"{entry.entry_id}_{env_id}_stack_{stack_name}_deploy"
                    )
                if "updatesAvailable" in s:
                    for suffix in _STACK_UPDATE_SUFFIXES:
                        stack_updates_available_uids.add(
                            f"{entry.entry_id}_{env_id}_stack_{stack_name}{suffix}"
                        )
                if container_stats_enabled and stack_stats_supported:
                    for suffix in STACK_STATS_SUFFIXES:
                        stack_stats_uids.add(
                            f"{entry.entry_id}_{env_id}_stack_{stack_name}{suffix}"
                        )

    # Environments that are offline have unreachable Docker daemons — their
    # container and stack lists will be empty but that is not ground truth.
    # Track which envs are confirmed online so cleanup skips offline ones.
    online_env_ids: set[int] = {
        env_id
        for env_id, env_data in fast_data.items()
        if (env_data.get("stats") or {}).get("online", True)
    }
    hawser_edge_env_ids: set[int] = {
        env_id
        for env_id, env_data in fast_data.items()
        if (env_data.get("stats") or {}).get("connectionType") == "hawser-edge"
    }

    # Slow-coordinator-derived sets — only meaningful when slow data is valid.
    # slow_valid: slow coordinator has run successfully and returned data.
    # A coordinator that hasn't fetched yet reports last_update_success, so
    # the data itself must be there too: right after setup the slow data is
    # still loading, which says nothing about what exists.
    slow_valid = slow.last_update_success and bool(slow_data)
    slow_env_map = _all_envs(slow_data)
    slow_env_ids: set[int] = set(slow_env_map.keys())
    # Top-level fetch failures (environments/schedules — see coordinator.py's
    # DockhandSlowCoordinator._fetch and _unwrap's own doc comment for why
    # this exists): a poll can report last_update_success=True while one of
    # its own sub-fetches actually failed and got silently defaulted to
    # empty. Without checking this too, "schedules" ending up empty because
    # its own fetch failed looks identical to "genuinely zero schedules,"
    # and downstream cleanup would wrongly treat every existing schedule as
    # confirmed-deleted.
    top_failures: set[str] = slow_data.get("fetch_failures") or set()

    # Only populate schedule live set when schedules are enabled AND their
    # own fetch actually succeeded this cycle — not just when the overall
    # slow poll did. When disabled, slow_data has schedules=[] — treat as
    # "not loaded", not "deleted"; same treatment now applies when enabled
    # but the schedules fetch itself specifically failed.
    schedules_enabled = (
        slow_valid
        and "schedules" not in top_failures
        and bool(entry_config.get(CONF_ENABLE_SCHEDULES, False))
    )

    schedules: set[str] = set()
    schedule_env_group_ids: set[int] = set()
    image_uids: set[str] = set()
    network_uids: set[str] = set()
    volume_uids: set[str] = set()
    volumes: set[str] = set()
    images_group_env_ids: set[int] = set()
    networks_group_env_ids: set[int] = set()
    volumes_group_env_ids: set[int] = set()
    git_stack_uids: set[str] = set()
    # Which envs' fetch for each of these four resources specifically
    # succeeded this cycle, regardless of whether the result was empty or
    # not — the same "did this genuinely happen, not just look empty"
    # distinction schedules_enabled now makes above, but per-environment
    # and per-resource, since images/networks/volumes/git_stacks are
    # fetched independently for each environment and any one of them can
    # fail while the others succeed. An env absent from one of these sets
    # means "don't trust this resource's absence from the corresponding
    # *_group_env_ids/uids set below as confirmed-empty" — same as if the
    # whole env fetch had failed, just scoped to the one resource that
    # actually did.
    images_fetch_ok_env_ids: set[int] = set()
    networks_fetch_ok_env_ids: set[int] = set()
    volumes_fetch_ok_env_ids: set[int] = set()
    git_stacks_fetch_ok_env_ids: set[int] = set()
    # Per-container vulnerability sensors: one per container and severity
    # while the environment's slow data has Dockhand's counts by container
    # (scanning on, Dockhand 1.0.59+). The container device stays when
    # scanning is turned off, so these need their own tracking.
    container_vulnerability_uids: set[str] = set()
    container_vulnerabilities_fetch_ok_env_ids: set[int] = set()

    if slow_valid:
        # Only populate when enabled — empty list when disabled is not "deleted".
        if schedules_enabled:
            for sched in slow_data.get("schedules") or []:
                if sched.get("id") is not None:
                    schedules.add(
                        _device_id_schedule(entry.entry_id, sched["id"], sched["type"])
                    )
                    sched_env_id = sched.get("environmentId")
                    if sched_env_id is not None:
                        schedule_env_group_ids.add(sched_env_id)

        for env_id, env_data in slow_env_map.items():
            env_failures = env_data.get("fetch_failures") or set()

            if "images" not in env_failures:
                if "images" not in (env_data.get("unconfirmed") or set()):
                    images_fetch_ok_env_ids.add(env_id)
                for repository in image_repository_names(env_data.get("images") or []):
                    image_uids.add(image_unique_id(entry.entry_id, env_id, repository))
                    images_group_env_ids.add(env_id)
            if "networks" not in env_failures:
                networks_fetch_ok_env_ids.add(env_id)
                for net in env_data.get("networks") or []:
                    network_uids.add(
                        network_unique_id(
                            entry.entry_id, env_id, str(net.get("name") or "")
                        )
                    )
                    networks_group_env_ids.add(env_id)
            if "volumes" not in env_failures:
                volumes_fetch_ok_env_ids.add(env_id)
                for vol in env_data.get("volumes") or []:
                    vname = vol.get("name", "")
                    for suffix in VOLUME_SUFFIXES:
                        volume_uids.add(
                            f"{entry.entry_id}_{env_id}_volume_{vname}_{suffix}"
                        )
                    if enable_volumes:
                        volumes.add(_device_id_volume(entry.entry_id, env_id, vname))
                    volumes_group_env_ids.add(env_id)
            # Git stack entities — always fetched (not config-gated), live
            # on the stack's own device, but only exist while Dockhand
            # still classifies that stack as git-tracked, so (like runtime
            # controls) they need explicit tracking rather than relying
            # purely on device-removal cascade.
            if "container_vulnerabilities" not in env_failures:
                container_vulnerabilities_fetch_ok_env_ids.add(env_id)
            if env_data.get("container_vulnerabilities") is not None:
                for c in (fast_data.get(env_id) or {}).get("containers") or []:
                    if name := c.get("name", ""):
                        for suffix in CONTAINER_VULNERABILITY_SUFFIXES:
                            container_vulnerability_uids.add(
                                f"{entry.entry_id}_{env_id}_container_{name}{suffix}"
                            )
            if "git_stacks" not in env_failures:
                git_stacks_fetch_ok_env_ids.add(env_id)
                for gs in env_data.get("git_stacks") or []:
                    gs_name = gs.get("stackName", "")
                    if not gs_name:
                        continue
                    for suffix in _GIT_STACK_SUFFIXES:
                        git_stack_uids.add(
                            f"{entry.entry_id}_{env_id}_stack_{gs_name}_{suffix}"
                        )

    return {
        "env_ids": env_ids,
        "online_env_ids": online_env_ids,
        "hawser_edge_env_ids": hawser_edge_env_ids,
        "containers": containers,
        "stacks": stacks,
        "containers_group_env_ids": containers_group_env_ids,
        "stacks_group_env_ids": stacks_group_env_ids,
        "containers_fetch_ok_env_ids": containers_fetch_ok_env_ids,
        "stacks_fetch_ok_env_ids": stacks_fetch_ok_env_ids,
        "schedules": schedules,
        "schedules_enabled": schedules_enabled,
        "schedules_feature_enabled": schedules_feature_enabled,
        "schedule_env_group_ids": schedule_env_group_ids,
        "enable_images": enable_images,
        "enable_networks": enable_networks,
        "enable_volumes": enable_volumes,
        "images_group_env_ids": images_group_env_ids,
        "networks_group_env_ids": networks_group_env_ids,
        "volumes_group_env_ids": volumes_group_env_ids,
        "images_fetch_ok_env_ids": images_fetch_ok_env_ids,
        "networks_fetch_ok_env_ids": networks_fetch_ok_env_ids,
        "volumes_fetch_ok_env_ids": volumes_fetch_ok_env_ids,
        "git_stacks_fetch_ok_env_ids": git_stacks_fetch_ok_env_ids,
        "image_uids": image_uids,
        "network_uids": network_uids,
        "volume_uids": volume_uids,
        "volumes": volumes,
        "update_uids": update_uids,
        "bulk_update_uids": bulk_update_uids,
        "runtime_control_uids": runtime_control_uids,
        "container_stats_uids": container_stats_uids,
        "stack_stats_uids": stack_stats_uids,
        "stack_stats_fetch_ok_env_ids": stack_stats_fetch_ok_env_ids,
        "container_action_uids": container_action_uids,
        "health_uids": health_uids,
        "stack_action_uids": stack_action_uids,
        "stack_deploy_uids": stack_deploy_uids,
        "stack_updates_available_uids": stack_updates_available_uids,
        "git_stack_uids": git_stack_uids,
        "container_vulnerability_uids": container_vulnerability_uids,
        "container_vulnerabilities_fetch_ok_env_ids": (
            container_vulnerabilities_fetch_ok_env_ids
        ),
        "slow_valid": slow_valid,
        "slow_env_ids": slow_env_ids,
    }


def _cleanup_stale_registry(
    hass: HomeAssistant,
    entry: DockhandConfigEntry,
) -> None:
    """Remove stale device and entity registry entries; timed at debug level,
    so a slow Home Assistant can be told where the time goes without a
    profile."""
    if not _LOGGER.isEnabledFor(logging.DEBUG):
        _cleanup_stale_registry_now(hass, entry)
        return
    started = time.perf_counter()
    _cleanup_stale_registry_now(hass, entry)
    _LOGGER.debug(
        "Dockhand: registry cleanup for %s took %.3f seconds",
        entry.title,
        time.perf_counter() - started,
    )


def _cleanup_stale_registry_now(
    hass: HomeAssistant,
    entry: DockhandConfigEntry,
) -> None:
    """Remove stale device and entity registry entries after any coordinator update.

    Called from all three coordinator listeners and once at startup. Uses a
    single pass over the device registry and a single pass over the entity
    registry, both driven by live sets built from the current coordinator data.

    Safety guards:
    - Fast coordinator data must be non-empty before any removal is attempted.
    - Container and stack devices are removed when (a) the environment no longer
      exists in Dockhand (deleted — env_id absent from env_ids), or (b) the
      environment exists and is confirmed online but the specific item is gone.
      Offline environments (host rebooting, Hawser temporarily unreachable) are
      preserved until confirmed online, to avoid false-positive cleanup.
    - Image, network, volume, and git stack entity cleanup uses the same
      two-case logic, guarded by slow coordinator validity so a failed poll
      doesn't trigger false cleanup.
    - Update (Tier 1) entity cleanup and runtime control entity cleanup use
      the same two-case logic and are fast-data-derived (same reliability
      as containers/stacks) — no separate coordinator-validity guard
      needed beyond the top-level fast_data check. Tier 2 (the optional
      update_coordinator, real registry queries) never creates or removes
      the per-container update entities themselves — it only enriches
      already-existing Tier 1 ones. It DOES factor into the env-level
      bulk "Update all" button specifically (via the shared
      _container_has_pending_update() helper, looked up by each
      container's current id so a stale Tier 2 entry from a since-
      recreated container can't keep the button alive past when its
      update actually resolved) — see bulk_update_uids below.
    - Container stats entity cleanup (the 8 CPU/memory/network/block-I/O
      sensors) uses the same two-case logic, same fast-data reliability —
      turning "Enable container and stack stats" off removes any already created
      while it was on, the same way enable_images/enable_volumes/
      enable_networks toggles already worked. The "memory_limit" suffix
      is an intentional exact collision with a runtime control entity of
      the same name — disambiguated by entity domain (number, not
      sensor), not by suffix alone; see the comment at that branch.
    - Env hub and group device removal is driven by env_ids — a deleted
      environment disappears from env_ids and all its devices cascade away.
    - Images/Networks/Volumes/Schedules group devices are each removed either
      when their feature toggle is off entirely (checked via the raw config
      flag, poll-independent) or when the feature is on but confirmed empty
      (checked via slow_valid + online_env_ids, same two-case safety rule as
      everything else in this function). The Containers group has no toggle
      of its own, so only the "confirmed empty" case applies to it.
    - Schedule device cleanup (schedules_hub, each env's Schedules group, and
      every individual schedule device) uses the same feature-toggle-off vs.
      confirmed-gone split. Toggling "Enable schedules" off removes all three
      layers unconditionally — via_device parenting does not cascade removal
      in HA's device registry, so each layer needs its own explicit check.
    - Entities with config_entry_id=None (orphaned by HA when their device was
      removed) are outside the scope of async_entries_for_config_entry and are
      left to HA's periodic 30-day purge cycle. Our primary cleanup prevents
      orphaning in the first place by removing devices cleanly via the device
      registry, which cascades entity removal automatically.
    """
    fast_data = _all_envs(entry.runtime_data.fast_coordinator.data)
    if not fast_data:
        # No confirmed environment data — do not remove anything.
        return

    live = _build_live_sets(entry)
    dev_registry = dr.async_get(hass)
    ent_registry = er.async_get(hass)
    if entry.runtime_data.cleanup_seen == _cleanup_seen(
        live, dev_registry, ent_registry, entry
    ):
        return

    # ── Device registry pass ─────────────────────────────────────────────────
    for device in dr.async_entries_for_config_entry(dev_registry, entry.entry_id):
        for domain, identifier in device.identifiers:
            if domain != DOMAIN:
                continue

            # All Dockhand device identifiers are scoped to the config entry:
            # "{entry_id}_{bare_identifier}".  Skip devices that belong to a
            # different entry (shouldn't happen, but be defensive) and strip
            # the prefix so the bare-identifier checks below stay readable.
            entry_prefix = f"{entry.entry_id}_"
            if not identifier.startswith(entry_prefix):
                continue
            bare = identifier[len(entry_prefix) :]

            if bare.startswith("container_"):
                # Container identifiers: container_{env_id}_{name}
                # Name-based so devices survive container recreation.
                # Extract env_id from position [1] for the per-env offline guard.
                try:
                    env_id = int(bare.split("_")[1])
                except ValueError:
                    continue
                if identifier not in live["containers"]:
                    if env_id not in live["env_ids"]:
                        # Environment deleted from Dockhand — remove unconditionally.
                        _LOGGER.debug(
                            "Dockhand: env deleted, removing container device %s",
                            identifier,
                        )
                        dev_registry.async_remove_device(device.id)
                    elif (
                        env_id in live["online_env_ids"]
                        and env_id in live["containers_fetch_ok_env_ids"]
                    ):
                        # Env exists, is online, and its containers fetch
                        # actually succeeded this cycle — container was
                        # removed.
                        _LOGGER.debug(
                            "Dockhand: removing stale container device %s", identifier
                        )
                        dev_registry.async_remove_device(device.id)
                    else:
                        _LOGGER.debug(
                            "Dockhand: keeping container device %s: its "
                            "environment is offline, its containers fetch "
                            "failed, or it isn't confirmed gone yet (missing "
                            "on one poll only, as while it's recreated)",
                            identifier,
                        )

            elif bare.startswith("stack_"):
                # Stack identifiers are "stack_{env_id}_{name}" — extract env_id
                # for the same precise per-env offline guard.
                try:
                    env_id = int(bare.split("_")[1])
                except ValueError:
                    continue
                if identifier not in live["stacks"]:
                    if env_id not in live["env_ids"]:
                        # Environment deleted from Dockhand — remove unconditionally.
                        _LOGGER.debug(
                            "Dockhand: env deleted, removing stack device %s",
                            identifier,
                        )
                        dev_registry.async_remove_device(device.id)
                    elif (
                        env_id in live["online_env_ids"]
                        and env_id in live["stacks_fetch_ok_env_ids"]
                    ):
                        # Env exists, is online, and its stacks fetch
                        # actually succeeded this cycle — stack was removed.
                        _LOGGER.debug(
                            "Dockhand: removing stale stack device %s", identifier
                        )
                        dev_registry.async_remove_device(device.id)
                    else:
                        _LOGGER.debug(
                            "Dockhand: keeping stack device %s: its "
                            "environment is offline, its stacks fetch failed, "
                            "or it isn't confirmed gone yet (missing on one "
                            "poll only)",
                            identifier,
                        )

            elif bare.startswith("env_"):
                # Covers both env hub devices ("env_5") and group devices
                # ("env_5_Containers", "env_5_Stacks", "env_5_Schedules",
                # etc.) — all keyed to the same env_id in position [1] after
                # splitting on "_".
                try:
                    env_id = int(bare.split("_")[1])
                except ValueError:
                    continue
                if env_id not in live["env_ids"]:
                    # Environment deleted from Dockhand — remove unconditionally.
                    # This also covers every group device parented to it
                    # (Containers/Images/Networks/Volumes/Schedules), since
                    # they all share this same "env_{env_id}_*" identifier
                    # prefix and this branch doesn't distinguish further once
                    # the environment itself is gone.
                    _LOGGER.debug(
                        "Dockhand: removing stale env/group device %s", identifier
                    )
                    dev_registry.async_remove_device(device.id)
                    continue

                # Environment still exists — check each group device for
                # either "feature toggled off entirely" (poll-independent,
                # safe to check unconditionally) or "feature on but confirmed
                # empty" (needs the online/slow_valid two-case safety rule,
                # since a temporarily unreachable host or a failed slow poll
                # must not be mistaken for "actually empty now").
                if bare == f"env_{env_id}_Containers":
                    if (
                        env_id in live["online_env_ids"]
                        and env_id in live["containers_fetch_ok_env_ids"]
                        and env_id not in live["containers_group_env_ids"]
                    ):
                        _LOGGER.debug(
                            "Dockhand: removing empty Containers group for env %s",
                            env_id,
                        )
                        dev_registry.async_remove_device(device.id)
                elif bare == f"env_{env_id}_Stacks":
                    if (
                        env_id in live["online_env_ids"]
                        and env_id in live["stacks_fetch_ok_env_ids"]
                        and env_id not in live["stacks_group_env_ids"]
                    ):
                        _LOGGER.debug(
                            "Dockhand: removing empty Stacks group for env %s",
                            env_id,
                        )
                        dev_registry.async_remove_device(device.id)
                elif bare == f"env_{env_id}_Images":
                    if not live["enable_images"] or (
                        live["slow_valid"]
                        and env_id in live["online_env_ids"]
                        and env_id in live["images_fetch_ok_env_ids"]
                        and env_id not in live["images_group_env_ids"]
                    ):
                        _LOGGER.debug(
                            "Dockhand: removing stale/empty Images group for env %s",
                            env_id,
                        )
                        dev_registry.async_remove_device(device.id)
                elif bare == f"env_{env_id}_Networks":
                    if not live["enable_networks"] or (
                        live["slow_valid"]
                        and env_id in live["online_env_ids"]
                        and env_id in live["networks_fetch_ok_env_ids"]
                        and env_id not in live["networks_group_env_ids"]
                    ):
                        _LOGGER.debug(
                            "Dockhand: removing stale/empty Networks group for env %s",
                            env_id,
                        )
                        dev_registry.async_remove_device(device.id)
                elif bare == f"env_{env_id}_Volumes":
                    if not live["enable_volumes"] or (
                        live["slow_valid"]
                        and env_id in live["online_env_ids"]
                        and env_id in live["volumes_fetch_ok_env_ids"]
                        and env_id not in live["volumes_group_env_ids"]
                    ):
                        _LOGGER.debug(
                            "Dockhand: removing stale/empty Volumes group for env %s",
                            env_id,
                        )
                        dev_registry.async_remove_device(device.id)
                elif bare == f"env_{env_id}_Schedules":
                    if not live["schedules_feature_enabled"] or (
                        live["schedules_enabled"]
                        and env_id in live["online_env_ids"]
                        and env_id not in live["schedule_env_group_ids"]
                    ):
                        _LOGGER.debug(
                            "Dockhand: removing stale/empty Schedules group for env %s",
                            env_id,
                        )
                        dev_registry.async_remove_device(device.id)

            elif bare.startswith("volume_"):
                # volume_{env_id}_{name}. Removing the Volumes group doesn't
                # remove its children, so turning volumes off is checked here
                # too.
                try:
                    env_id = int(bare.split("_")[1])
                except ValueError:
                    continue
                if identifier not in live["volumes"] and (
                    env_id not in live["env_ids"]
                    or not live["enable_volumes"]
                    or (
                        live["slow_valid"]
                        and env_id in live["online_env_ids"]
                        and env_id in live["volumes_fetch_ok_env_ids"]
                    )
                ):
                    _LOGGER.debug(
                        "Dockhand: removing stale volume device %s", identifier
                    )
                    dev_registry.async_remove_device(device.id)

            elif bare == "schedules_hub":
                # Remove the schedules hub device when schedules are disabled
                # in the config. It has no cleanup path otherwise since it has
                # no env_id and is not in any live set. Uses the raw config
                # flag (poll-independent), not schedules_enabled, since the
                # latter is also gated on a successful slow poll and would
                # wrongly fire during a transient slow-coordinator failure.
                if not live["schedules_feature_enabled"]:
                    _LOGGER.debug("Dockhand: removing stale schedules_hub device")
                    dev_registry.async_remove_device(device.id)

            elif bare.startswith("schedule_"):
                # Two removal cases: the feature is off entirely (poll-
                # independent — remove unconditionally, same as schedules_hub
                # above), or the feature is on, the slow coordinator has valid
                # data, and this specific schedule is confirmed gone. The first
                # is needed because removing schedules_hub doesn't cascade: HA
                # only clears its children's via_device_id.
                if not live["schedules_feature_enabled"] or (
                    live["schedules_enabled"] and identifier not in live["schedules"]
                ):
                    _LOGGER.debug(
                        "Dockhand: removing stale schedule device %s", identifier
                    )
                    dev_registry.async_remove_device(device.id)

    # ── Entity registry pass ─────────────────────────────────────────────────
    # Most device-attached entities (switches, sensors, buttons) are handled
    # by the device removal cascade above and need nothing here. This pass is
    # for entities that need explicit tracking anyway: either standalone
    # (images/networks/volumes, no device of their own), or ones whose
    # existence is conditional even though their device persists — update
    # (depends on update entities being enabled), runtime controls (depends on
    # the feature being enabled), and git stack entities (depends on
    # Dockhand still classifying the stack as git-tracked).
    retired_removed = False
    for entity_entry in er.async_entries_for_config_entry(ent_registry, entry.entry_id):
        uid = entity_entry.unique_id or ""

        # uid format after 1.7.3: {entry_id}_{env_id}_{type}_{discriminator}
        # entry_id is a UUID containing only hyphens (no underscores), so
        # splitting on "_" gives: [entry_id, env_id_int, type_word, ...]
        uid_parts = uid.split("_")
        if len(uid_parts) < 3:
            continue
        try:
            uid_env_id = int(uid_parts[1])
        except ValueError:
            continue
        uid_type = uid_parts[2]

        if retired_entity(entity_entry.domain, uid) is not None:
            _LOGGER.debug("Dockhand: removing retired entity %s", uid)
            ent_registry.async_remove(entity_entry.entity_id)
            retired_removed = True
            continue

        if any(uid.endswith(sfx) for sfx in _TYPE_COLLISION_EXCLUDED_SUFFIXES):
            continue

        if uid_type == "image":
            env_id = uid_env_id
            if env_id not in live["env_ids"]:
                # Env deleted — remove regardless of slow coordinator state.
                _LOGGER.debug("Dockhand: removing stale image entity %s", uid)
                ent_registry.async_remove(entity_entry.entity_id)
            elif live["slow_valid"] and (
                env_id in live["slow_env_ids"]
                and env_id in live["online_env_ids"]
                and env_id in live["images_fetch_ok_env_ids"]
                and uid not in live["image_uids"]
            ):
                # Env exists, is online, slow data is fresh — entity is gone.
                _LOGGER.debug("Dockhand: removing stale image entity %s", uid)
                ent_registry.async_remove(entity_entry.entity_id)

        elif uid_type == "network":
            env_id = uid_env_id
            if env_id not in live["env_ids"]:
                _LOGGER.debug("Dockhand: removing stale network entity %s", uid)
                ent_registry.async_remove(entity_entry.entity_id)
            elif live["slow_valid"] and (
                env_id in live["slow_env_ids"]
                and env_id in live["online_env_ids"]
                and env_id in live["networks_fetch_ok_env_ids"]
                and uid not in live["network_uids"]
            ):
                _LOGGER.debug("Dockhand: removing stale network entity %s", uid)
                ent_registry.async_remove(entity_entry.entity_id)

        elif uid_type == "volume":
            env_id = uid_env_id
            if env_id not in live["env_ids"]:
                _LOGGER.debug("Dockhand: removing stale volume entity %s", uid)
                ent_registry.async_remove(entity_entry.entity_id)
            elif live["slow_valid"] and (
                env_id in live["slow_env_ids"]
                and env_id in live["online_env_ids"]
                and env_id in live["volumes_fetch_ok_env_ids"]
                and uid not in live["volume_uids"]
            ):
                _LOGGER.debug("Dockhand: removing stale volume entity %s", uid)
                ent_registry.async_remove(entity_entry.entity_id)

        elif uid.endswith("_hawser_last_seen"):
            # Only for Hawser Edge environments: removed when the
            # environment connects another way.
            env_id = uid_env_id
            if env_id not in live["env_ids"] or (
                env_id in live["online_env_ids"]
                and env_id not in live["hawser_edge_env_ids"]
            ):
                _LOGGER.debug("Dockhand: removing stale Hawser last seen %s", uid)
                ent_registry.async_remove(entity_entry.entity_id)

        elif uid_type == "update":
            env_id = uid_env_id
            # Tier 1 is entirely fast-data-derived, specifically from the
            # same containers fetch as `containers` itself — needs the
            # same containers_fetch_ok_env_ids gating as everything else
            # derived from that fetch (see docs/architecture.md §9).
            # Remove if env deleted, or if env is online, its containers
            # fetch actually succeeded, and the update entity is gone.
            if env_id not in live["env_ids"] or (
                env_id in live["online_env_ids"]
                and env_id in live["containers_fetch_ok_env_ids"]
                and uid not in live["update_uids"]
            ):
                _LOGGER.debug("Dockhand: removing stale update entity %s", uid)
                ent_registry.async_remove(entity_entry.entity_id)

        elif uid_type == "bulk" and uid.endswith("_bulk_update"):
            # Env-level "Update all" button: exists while update entities
            # are on, unavailable while nothing can be updated.
            env_id = uid_env_id
            if env_id not in live["env_ids"] or uid not in live["bulk_update_uids"]:
                _LOGGER.debug("Dockhand: removing stale bulk update entity %s", uid)
                ent_registry.async_remove(entity_entry.entity_id)

        elif (
            uid_type == "container"
            and entity_entry.domain in ("number", "select")
            and any(uid.endswith(f"_{suffix}") for suffix in _RUNTIME_CONTROL_SUFFIXES)
        ):
            # Runtime control number/select entities. Live on the
            # container's own device, but conditionally present (feature
            # enabled + stack-less), so — like the running switch/restart
            # button below — these need explicit tracking rather than
            # relying purely on device-removal cascade. Turning the
            # feature off, or a container becoming Compose-managed,
            # cleans them up even though the container device itself
            # stays. Same fast-data reliability as containers/update.
            #
            # The domain check matters: "memory_limit" is also the suffix
            # of the container-stats sensor (DockhandContainerMemoryLimitSensor),
            # which has its own conditional removal below, so the exclusion
            # list above wouldn't fit.
            env_id = uid_env_id
            if env_id not in live["env_ids"] or (
                env_id in live["online_env_ids"]
                and env_id in live["containers_fetch_ok_env_ids"]
                and uid not in live["runtime_control_uids"]
            ):
                _LOGGER.debug("Dockhand: removing stale runtime control entity %s", uid)
                ent_registry.async_remove(entity_entry.entity_id)

        elif uid_type == "container" and uid.endswith(CONTAINER_STATS_SUFFIXES):
            # Container CPU/memory/network/block-I/O sensors — only
            # created at all when "Enable container and stack stats" is on (see
            # sensor.py's async_setup_entry), so — like runtime controls
            # above — need explicit tracking: turning the option off must
            # clean these up even though the container device itself
            # stays, or turning the option off would leave the ones
            # already created.
            env_id = uid_env_id
            if env_id not in live["env_ids"] or (
                env_id in live["online_env_ids"]
                and env_id in live["containers_fetch_ok_env_ids"]
                and uid not in live["container_stats_uids"]
            ):
                _LOGGER.debug("Dockhand: removing stale container stats entity %s", uid)
                ent_registry.async_remove(entity_entry.entity_id)

        elif uid_type == "container" and any(
            uid.endswith(f"_{suffix}") for suffix in _CONTAINER_ACTION_SUFFIXES
        ):
            # Running switch + restart button + auto-update switch.
            # Suppressed for system containers (Dockhand itself, or a
            # Hawser agent) — the container device persists (it's still a
            # real container with health/resource sensors), but these
            # three action entities are conditionally absent, so they need
            # the same explicit tracking as runtime controls above.
            env_id = uid_env_id
            if env_id not in live["env_ids"] or (
                env_id in live["online_env_ids"]
                and env_id in live["containers_fetch_ok_env_ids"]
                and uid not in live["container_action_uids"]
            ):
                _LOGGER.debug(
                    "Dockhand: removing stale container action entity %s", uid
                )
                ent_registry.async_remove(entity_entry.entity_id)

        elif uid_type == "container" and uid.endswith(CONTAINER_VULNERABILITY_SUFFIXES):
            # Per-container vulnerability sensors: removed once a successful
            # slow poll shows the environment no longer has counts by
            # container (scanning off, or Dockhand without grouping), never
            # on a failed fetch. Removing the container removes its device.
            env_id = uid_env_id
            if env_id not in live["env_ids"]:
                _LOGGER.debug("Dockhand: removing stale vulnerability entity %s", uid)
                ent_registry.async_remove(entity_entry.entity_id)
            elif live["slow_valid"] and (
                env_id in live["slow_env_ids"]
                and env_id in live["online_env_ids"]
                and env_id in live["containers_fetch_ok_env_ids"]
                and env_id in live["container_vulnerabilities_fetch_ok_env_ids"]
                and uid not in live["container_vulnerability_uids"]
            ):
                _LOGGER.debug("Dockhand: removing stale vulnerability entity %s", uid)
                ent_registry.async_remove(entity_entry.entity_id)

        elif uid_type == "container" and uid.endswith("_health"):
            # Health sensor. Live only for containers with a Docker
            # healthcheck configured — an image update can add or remove
            # a HEALTHCHECK instruction, changing this while the
            # container device itself persists, so (like runtime
            # controls and the action entities above) this needs
            # explicit tracking rather than relying purely on
            # device-removal cascade.
            env_id = uid_env_id
            if env_id not in live["env_ids"] or (
                env_id in live["online_env_ids"]
                and env_id in live["containers_fetch_ok_env_ids"]
                and uid not in live["health_uids"]
            ):
                _LOGGER.debug("Dockhand: removing stale health entity %s", uid)
                ent_registry.async_remove(entity_entry.entity_id)

        elif uid_type == "stack" and any(
            uid.endswith(f"_{suffix}") for suffix in _GIT_STACK_SUFFIXES
        ):
            # Git stack entities. Live on the stack's own device (uid_type
            # "stack", same as the stack's other entities — status and
            # container_count, which rely purely on device cascade and
            # never reach this branch, since neither discriminator
            # matches a _GIT_STACK_SUFFIXES suffix), but only while
            # Dockhand still classifies it as git-tracked — the stack
            # device itself isn't removed just because a stack stops
            # being git-tracked, so (like runtime controls) these need
            # explicit tracking rather than relying on device cascade.
            # Guarded by slow_valid like images/networks/volumes, since
            # git_stacks is slow-coordinator data.
            env_id = uid_env_id
            if env_id not in live["env_ids"]:
                _LOGGER.debug("Dockhand: removing stale git stack entity %s", uid)
                ent_registry.async_remove(entity_entry.entity_id)
            elif live["slow_valid"] and (
                env_id in live["slow_env_ids"]
                and env_id in live["online_env_ids"]
                and env_id in live["git_stacks_fetch_ok_env_ids"]
                and uid not in live["git_stack_uids"]
            ):
                _LOGGER.debug("Dockhand: removing stale git stack entity %s", uid)
                ent_registry.async_remove(entity_entry.entity_id)

        elif uid_type == "stack" and uid.endswith(STACK_STATS_SUFFIXES):
            # Dockhand's stack totals — removed when the container stats
            # option is off or Dockhand no longer has the endpoint, but
            # never because of a failed stack stats fetch.
            env_id = uid_env_id
            if env_id not in live["env_ids"] or (
                env_id in live["online_env_ids"]
                and env_id in live["stacks_fetch_ok_env_ids"]
                and env_id in live["stack_stats_fetch_ok_env_ids"]
                and uid not in live["stack_stats_uids"]
            ):
                _LOGGER.debug("Dockhand: removing stale stack stats entity %s", uid)
                ent_registry.async_remove(entity_entry.entity_id)

        elif uid_type == "stack" and any(
            uid.endswith(f"_{suffix}") for suffix in _STACK_ACTION_SUFFIXES
        ):
            # Running switch + restart button. Suppressed for any stack
            # containing a system container — same fast-data reliability
            # as the container-level equivalent above.
            env_id = uid_env_id
            if env_id not in live["env_ids"] or (
                env_id in live["online_env_ids"]
                and env_id in live["stacks_fetch_ok_env_ids"]
                and uid not in live["stack_action_uids"]
            ):
                _LOGGER.debug("Dockhand: removing stale stack action entity %s", uid)
                ent_registry.async_remove(entity_entry.entity_id)

        elif uid_type == "stack" and uid.endswith(_STACK_UPDATE_SUFFIXES):
            # Stack updates-available binary sensor and update count sensor.
            # Feature-detected
            # (Dockhand 1.0.37+) — same fast-data reliability as the
            # other stack-scoped entities above; no slow_valid guard
            # needed since this comes from /api/stacks, not a
            # slow-coordinator call.
            env_id = uid_env_id
            if env_id not in live["env_ids"] or (
                env_id in live["online_env_ids"]
                and env_id in live["stacks_fetch_ok_env_ids"]
                and uid not in live["stack_updates_available_uids"]
            ):
                _LOGGER.debug(
                    "Dockhand: removing stale stack updates-available entity %s", uid
                )
                ent_registry.async_remove(entity_entry.entity_id)

        elif (
            uid_type == "stack"
            and uid.endswith("_deploy")
            and not uid.endswith("_git_deploy")
        ):
            # Deploy button for internal (non-git) stacks. Checked as an
            # exact "_deploy" suffix explicitly excluding "_git_deploy"
            # rather than relying on this branch's position after the
            # _GIT_STACK_SUFFIXES branch above (which would otherwise
            # already have claimed a git stack's "..._git_deploy" uid,
            # since it also ends with "_deploy" as a substring) — same
            # lesson as _TYPE_COLLISION_EXCLUDED_SUFFIXES: an exact,
            # order-independent match beats a fragile ordering
            # dependency between elif branches.
            env_id = uid_env_id
            if env_id not in live["env_ids"] or (
                env_id in live["online_env_ids"]
                and env_id in live["stacks_fetch_ok_env_ids"]
                and uid not in live["stack_deploy_uids"]
            ):
                _LOGGER.debug("Dockhand: removing stale stack deploy entity %s", uid)
                ent_registry.async_remove(entity_entry.entity_id)

    # Removed after Home Assistant started (a first poll that came late):
    # the check made at start didn't see them.
    if retired_removed and hass.is_running:
        async_check_retired_entities(hass, entry.entry_id)

    entry.runtime_data.cleanup_seen = _cleanup_seen(
        live, dev_registry, ent_registry, entry
    )


def _cleanup_seen(
    live: dict[str, Any],
    dev_registry: dr.DeviceRegistry,
    ent_registry: er.EntityRegistry,
    entry: DockhandConfigEntry,
) -> tuple[dict[str, Any], int, int]:
    return (
        live,
        len(dr.async_entries_for_config_entry(dev_registry, entry.entry_id)),
        len(er.async_entries_for_config_entry(ent_registry, entry.entry_id)),
    )


async def async_remove_config_entry_device(
    hass: HomeAssistant, entry: DockhandConfigEntry, device_entry: dr.DeviceEntry
) -> bool:
    """Whether the user may delete this device from the device page.

    Cleanup (_cleanup_stale_registry) removes devices Dockhand stops
    reporting, but deliberately keeps any it can't confirm are gone — an
    offline environment's, or one whose fetch failed this cycle. This is
    how the user removes one of those by hand. A device Dockhand still
    reports is refused, since the next poll would only recreate it. Group
    devices (Containers, Stacks, …) of a live environment are refused too:
    cleanup already removes them once they're empty.
    """
    if entry.state is not ConfigEntryState.LOADED:
        return True
    live_sets = _build_live_sets(entry)
    env_ids: set[int] = live_sets["env_ids"]
    env_prefixes = tuple(_device_id_env(entry.entry_id, env_id) for env_id in env_ids)
    live: set[str] = {
        _device_id_instance(entry.entry_id),
        *live_sets["containers"],
        *live_sets["stacks"],
        *live_sets["schedules"],
        *live_sets["volumes"],
    }
    if live_sets["schedules_feature_enabled"]:
        live.add(_device_id_schedules_hub(entry.entry_id))
    for domain, identifier in device_entry.identifiers:
        if domain != DOMAIN:
            continue
        if identifier in live:
            return False
        # The environment device itself, or one of its group devices
        # ("<env device id>_Containers" and so on).
        if any(
            identifier == prefix or identifier.startswith(f"{prefix}_")
            for prefix in env_prefixes
        ):
            return False
    return True


async def async_unload_entry(hass: HomeAssistant, entry: DockhandConfigEntry) -> bool:
    """Unload Dockhand config entry."""
    # runtime_data is cleaned up automatically by HA.
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
