import logging
from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Any

from homeassistant.components.automation import EVENT_AUTOMATION_RELOADED
from homeassistant.config_entries import ConfigEntry, ConfigEntryState
from homeassistant.core import Event, HomeAssistant, callback
from homeassistant.exceptions import ConfigEntryAuthFailed, ConfigEntryNotReady
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import issue_registry as ir
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.start import async_at_started
from homeassistant.helpers.typing import ConfigType
from homeassistant.loader import async_get_integration

from .api import DockhandClient
from .app_link import async_link_url
from .const import (
    _LEGACY_CONF_PASSWORD,
    _LEGACY_CONF_SESSION_COOKIE,
    _LEGACY_CONF_USERNAME,
    CONF_API_TOKEN,
    CONF_API_URL,
    CONF_ENABLE_IMAGES,
    CONF_ENABLE_NETWORKS,
    CONF_ENABLE_PRECISE_UPDATES,
    CONF_ENABLE_SCHEDULES,
    CONF_ENABLE_VOLUMES,
    CONF_VERIFY_SSL,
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
from .frontend import async_register_icons
from .helpers import (
    _all_envs,
    _container_device_version,
    _coordinator_env,
    _device_by_identifier,
    _device_id_container,
    _device_id_env,
    _device_id_instance,
    _device_id_schedules_hub,
    _ensure_env_devices,
    _ensure_hub_devices,
    _instance_device,
    device_fields,
)
from .installs import DockhandInstaller
from .migration import async_run_migrations
from .registry_cleanup import (
    _build_live_sets,
    _cleanup_stale_registry,
)
from .retired import async_check_retired_entities
from .services import async_setup_services
from .slow_snapshot import SlowSnapshot

_LOGGER = logging.getLogger(__name__)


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
    # The base of every link to Dockhand (configuration_url): the API URL,
    # or its app's page when Dockhand runs as a Home Assistant app
    # (app_link.py).
    link_url: str = ""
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
    # The slow data saved between restarts (slow_snapshot.py).
    slow_snapshot: SlowSnapshot | None = None


# Typed config entry alias — used throughout all platform setup functions
# so that entry.runtime_data is typed as DockhandData without casting.
type DockhandConfigEntry = ConfigEntry[DockhandData]

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Register the integration's actions and its icon, once, whatever
    entries exist."""
    async_setup_services(hass)
    await async_register_icons(hass)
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
        link_url=await async_link_url(hass, entry.data.get(CONF_API_URL, "")),
    )

    # Before anything reads the slow data: start from the last saved copy,
    # marked as not fetched, so the entities built from it exist from setup
    # without the first fetch being waited for (slow_snapshot.py).
    snapshot = SlowSnapshot(
        hass, entry.entry_id, (await async_get_integration(hass, DOMAIN)).version or ""
    )
    await snapshot.async_restore(slow_coordinator)
    entry.async_on_unload(snapshot.async_track(slow_coordinator))
    entry.runtime_data.slow_snapshot = snapshot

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
    base_url = entry.runtime_data.link_url
    dr.async_get(hass).async_get_or_create(
        config_entry_id=entry.entry_id,
        **device_fields(
            _instance_device(
                entry.entry_id, entry.data.get(CONF_API_URL, ""), entry.title, base_url
            )
        ),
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
    # so Home Assistant's startup never waits on it: the slow fetch reads
    # several endpoints per environment, and a precise update check asks
    # every image's registry (it may take minutes). Their entities are
    # unavailable until it lands (those from the saved slow data included);
    # a failure waits for the next poll, as it always has.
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
    # Saved now, so a reload starts from the latest data, not the last
    # delayed save.
    if (snapshot := entry.runtime_data.slow_snapshot) is not None:
        await snapshot.async_save()
    # runtime_data is cleaned up automatically by HA.
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)


async def async_remove_entry(hass: HomeAssistant, entry: DockhandConfigEntry) -> None:
    """Delete the entry's saved slow data."""
    await SlowSnapshot(hass, entry.entry_id, "").async_remove()
