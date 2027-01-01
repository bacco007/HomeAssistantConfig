"""helpers.py — shared URL builders, DeviceInfo factories, and device registration.

Kept in a dedicated module so that __init__.py, sensor.py, binary_sensor.py,
switch.py, and button.py can all import from here without any circular
dependencies.  Platform modules (sensor.py etc.) are loaded lazily by HA and
must never be imported by __init__.py or by each other.
"""

import inspect
import math
from collections.abc import Awaitable, Callable, Iterable
from datetime import datetime
from typing import Any, cast
from urllib.parse import urlparse
from weakref import WeakKeyDictionary

from aiohttp import ClientError
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers import issue_registry as ir
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.translation import async_get_translations
from homeassistant.util import dt as dt_util

from .api import (
    DockhandAuthError,
    DockhandFailedError,
    DockhandPermissionError,
    DockhandUnexpectedResponseError,
)
from .const import DOMAIN


def ha_schema(schema: Any) -> Any:
    """A schema in whatever type this Home Assistant takes.

    From 2026.10 Home Assistant validates with probatio and makes `import
    voluptuous` load probatio, so at runtime these schemas already are
    probatio schemas; only the static types differ. Voluptuous stays while
    the minimum Home Assistant version predates probatio.
    """
    return schema


async def async_dockhand_action[T](action: Awaitable[T]) -> T:
    """Await a Dockhand call made for a user action, turning any failure
    into an error Home Assistant shows to whoever triggered it."""
    try:
        return await action
    except DockhandPermissionError as err:
        raise HomeAssistantError(
            translation_domain=DOMAIN,
            translation_key="permission_denied",
        ) from err
    except DockhandAuthError as err:
        raise HomeAssistantError(
            translation_domain=DOMAIN, translation_key="token_invalid"
        ) from err
    except DockhandUnexpectedResponseError as err:
        raise HomeAssistantError(
            translation_domain=DOMAIN, translation_key="unexpected_response"
        ) from err
    except DockhandFailedError as err:
        raise HomeAssistantError(
            translation_domain=DOMAIN, translation_key="dockhand_failed"
        ) from err
    except (TimeoutError, ClientError) as err:
        raise HomeAssistantError(
            translation_domain=DOMAIN, translation_key="cannot_connect"
        ) from err
    except Exception as err:
        raise HomeAssistantError(
            translation_domain=DOMAIN,
            translation_key="action_failed",
            translation_placeholders={"error": str(err)},
        ) from err


type Texts = Callable[..., str]


async def async_common_texts(hass: HomeAssistant | None) -> Texts:
    """The `common` section of this integration's translations, in Home
    Assistant's language (English where a locale lacks a key), as a function
    of a key and its placeholders. For text that has no translation route
    of its own, such as an update entity's release notes."""
    texts: dict[str, str] = {}
    if hass is not None:
        texts = await async_get_translations(
            hass, hass.config.language, "common", {DOMAIN}
        )
    prefix = f"component.{DOMAIN}.common."

    def text(key: str, **placeholders: object) -> str:
        return texts.get(prefix + key, key).format(**placeholders)

    return text


def _device_entry_id(hass: Any, entry_id: str, identifier: str) -> str | None:
    """Look up a device's unique registry id (UUID) by its (DOMAIN, identifier) key.

    Returns None when the device hasn't been registered yet, or when hass is
    None (entity not yet attached to HA — callers should omit via_device_id
    in that case rather than passing None).  In normal operation the parent
    device is always registered before any child factory function is called
    (see _ensure_env_devices / _ensure_hub_devices call order), so None from
    a missing device is a defensive fallback, not the expected path.  The
    hass-is-None path exists only to keep unit tests that create entities
    without a real HA environment from failing.
    """
    if hass is None:
        return None
    device = _device_by_identifier(dr.async_get(hass), (DOMAIN, identifier), entry_id)
    return device.id if device else None


def _device_by_identifier(
    registry: dr.DeviceRegistry, identifier: tuple[str, str], config_entry_id: str
) -> dr.DeviceEntry | None:
    """The device with this identifier in this config entry (scoped, since
    two Dockhand instances can share an identifier)."""
    return registry.async_get_device_by_identifier(identifier, config_entry_id)


def create_issue(
    hass: HomeAssistant, entry_id: str, issue_id: str, **kwargs: Any
) -> None:
    """A repair issue of this config entry's, linked to it where Home
    Assistant supports that (2026.11+) so it's removed with the entry.
    Feature-detected so the HA minimum can stay below 2026.11."""
    if "config_entry_id" in inspect.signature(ir.async_create_issue).parameters:
        kwargs["config_entry_id"] = entry_id
    ir.async_create_issue(hass, DOMAIN, issue_id, **kwargs)


def already_registered(
    hass: HomeAssistant,
    known_ids: set[str],
    entity_domain: str,
    unique_id: str | None,
    pending_readd_ids: set[str] | None = None,
) -> bool:
    """Whether an entity with this unique_id has already been added to HA
    during *this* setup's lifetime — checks (and, on a miss, marks)
    `known_ids`, expected to be `entry.runtime_data.known_entity_ids`,
    a plain in-memory set created fresh every time async_setup_entry
    runs. That freshness is the whole point: it must reset on every
    reload and restart, since every platform's entities are created afresh
    then.

    On a cache *hit* (this session already added it), also confirms the
    entity is still actually in the real registry before trusting that —
    `_cleanup_stale_registry` can remove something mid-session (correctly,
    for a container genuinely deleted, or incorrectly, if a bug like the
    one `fetch_failures` fixes ever recurs) without `known_ids` finding
    out, so a bare cache hit alone can't be trusted to still be true. On a
    miss, no registry lookup happens at all: the common case (a genuinely
    new entity) stays cheap.

    The registry is never the primary signal: it answers "did this
    unique_id ever exist", which survives reloads and restarts, so every
    entity would look already added after the first setup
    (docs/architecture.md §9).

    Re-add deduplication (`pending_readd_ids`)
    ------------------------------------------
    When cleanup removes an entity from the registry mid-session,
    `_add_new_entities` (and equivalent per-platform listener callbacks)
    detect the gap via the registry check and return False to trigger a
    re-add via `async_add_entities`. Because `async_add_entities` is
    fire-and-forget (HA schedules the work as an asyncio task that hasn't
    run yet when this function returns), a second coordinator refresh that
    fires the same listener callback before the task completes would see
    the entity still absent from the registry and schedule a *second*
    re-add for the same unique_id. Both tasks eventually run; the second
    lands after the first has already loaded the entity into the platform,
    producing HA's "Platform does not generate unique IDs / ID already
    exists" error.

    The optional `pending_readd_ids` parameter (expected to be
    `entry.runtime_data.pending_readd_entity_ids`, a separate set cleared
    fresh each reload alongside `known_ids`) solves this cleanly. The key
    (`entity_domain:unique_id`) stays in `known_ids` the entire time —
    it was not discarded by the previous approach, correctly tracking
    "this session added this entity." The pending set tracks the narrower
    state "a re-add has been scheduled but has not yet landed in the
    registry." On first detection (key in known_ids, entity not in
    registry, not in pending_readd_ids): add to pending_readd_ids, return
    False to allow the re-add. On subsequent calls before the task
    completes (same conditions, but now in pending_readd_ids): return True
    to skip — one re-add is already in flight. Once the entity is live
    again (found in registry): clear from pending_readd_ids and return True
    normally.

    Callers that cannot supply pending_readd_ids (pass None or omit it)
    still get False on a registry miss, triggering a re-add; they just
    don't get the duplicate-suppression guard for the narrow
    window between "re-add scheduled" and "re-add landed." All platform
    call sites in this integration pass the real set.
    """
    if unique_id is None:  # Entity.unique_id's type; every Dockhand entity sets one
        return False
    key = f"{entity_domain}:{unique_id}"
    if key in known_ids:
        ent_registry = er.async_get(hass)
        if (
            ent_registry.async_get_entity_id(entity_domain, DOMAIN, unique_id)
            is not None
        ):
            # Entity is alive in the registry. Clear any pending-re-add
            # marker left from a previous cleanup cycle.
            if pending_readd_ids is not None:
                pending_readd_ids.discard(key)
            return True
        # Entity was removed from the registry by _cleanup_stale_registry
        # while we still consider it part of this session. The key stays
        # in known_ids — "this session added this entity" remains true.
        # Use the separate pending set to guard against duplicate re-adds.
        if pending_readd_ids is not None:
            if key in pending_readd_ids:
                # A re-add task is already scheduled but hasn't landed yet.
                # Skip to avoid the "ID already exists" duplicate-registration
                # error that would fire when the second task runs.
                return True
            # First time we notice the entity is gone this cycle. Mark the
            # re-add as pending so concurrent firings are suppressed above.
            pending_readd_ids.add(key)
        return False
    known_ids.add(key)
    return False


# Unique_id suffixes for the container stats sensors (CPU/memory/network/
# block-I/O), matching how each builds self._attr_unique_id in sensor.py.
# Each includes its leading underscore, so `uid.endswith(CONTAINER_STATS_SUFFIXES)`
# matches a whole suffix rather than any trailing substring.
CONTAINER_STATS_SUFFIXES = (
    "_cpu_percent",
    "_memory_usage",
    "_memory_cache",
    "_memory_percent",
    "_memory_limit",
    "_network_rx",
    "_network_tx",
    "_block_read",
    "_block_write",
)

# Per-container vulnerability sensors: Dockhand's grouped-count field →
# translation key (the environment's own sensors share them, on another
# device), and the unique ID suffixes cleanup matches.
CONTAINER_VULNERABILITY_SENSORS = {
    "total": "vulnerabilities",
    "critical": "vulnerabilities_critical",
    "high": "vulnerabilities_high",
    "medium": "vulnerabilities_medium",
    "low": "vulnerabilities_low",
}
CONTAINER_VULNERABILITY_SUFFIXES = tuple(
    f"_{key}" for key in CONTAINER_VULNERABILITY_SENSORS.values()
)

# Docker states in which a container's StartedAt says how long it has been in
# that state; in the others its FinishedAt does.
_STARTED_STATES = frozenset({"running", "paused", "restarting"})


def container_state_since_unique_id(entry_id: str, env_id: int, name: str) -> str:
    return f"{entry_id}_{env_id}_container_{name}_state_since"


def container_state_key(container: dict) -> tuple[Any, ...]:
    """What has to change for a container's "state since" to move: a new
    container (recreated, so a new id), a new state, or a restart, which
    keeps the state but starts it again."""
    return (container.get("id"), container.get("state"), container.get("restartCount"))


def container_state_since(inspect: dict, container: dict) -> datetime | None:
    """When the container entered its current state, from Docker's inspect
    data: when it started while it runs (or is paused or restarting), when
    it stopped otherwise, and when it was created if it never ran. Docker
    writes 0001-01-01 for a time that never happened."""
    raw_state = inspect.get("State")
    state: dict[str, Any] = raw_state if isinstance(raw_state, dict) else {}
    status = state.get("Status") or container.get("state")
    raw = state.get("StartedAt" if status in _STARTED_STATES else "FinishedAt")
    when = dt_util.parse_datetime(raw) if isinstance(raw, str) else None
    if when is not None and when.year > 1:
        return when
    created = container.get("created")
    if status == "created" and isinstance(created, int | float) and created > 0:
        return dt_util.utc_from_timestamp(created)
    return None


# The stack totals Dockhand reports (GET /api/stack-stats): the container
# set without memory cache and percent, which Dockhand doesn't give for a
# stack, plus how many of its containers are running.
STACK_STATS_SUFFIXES = (
    *(
        suffix
        for suffix in CONTAINER_STATS_SUFFIXES
        if suffix not in ("_memory_cache", "_memory_percent")
    ),
    "_running_containers",
)

# The entities on a volume's device, as `_BaseVolumeSensor` ends their
# unique IDs. Every one has a suffix, so no volume's IDs can be mistaken for
# another's whose name ends in one of them.
VOLUME_SUFFIXES = ("container_count", "size")

# "_memory_limit" here is a deliberate exact collision with a runtime
# control entity of the same name (number.py) — disambiguated by entity
# domain (number vs sensor) wherever both are in scope, not by suffix
# alone. See registry_cleanup.py's entity-registry cleanup pass for the actual
# disambiguation and architecture.md §2 for the full writeup.


def _all_envs(data: dict[str, Any] | None) -> dict[int, dict[str, Any]]:
    """Safely get every environment's slice of a coordinator's data, for
    iterating all of them.

    Null-safe against Dockhand sending an explicit `null` rather than
    omitting a key — `(data or {}).get("environments") or {}`, not
    `data.get("environments", {})`, so an explicit null doesn't crash the
    next `.items()`/`.keys()`/`.values()` call
    (github.com/raetha/ha-dockhand/issues/20).
    """
    return (data or {}).get("environments") or {}


def _coordinator_env(data: dict[str, Any] | None, env_id: int) -> dict[str, Any]:
    """Safely get one environment's slice of a coordinator's data — the
    single-environment counterpart to _all_envs() above, built on it
    rather than duplicating its unwrap logic.

    Works identically for the fast, slow, and update coordinators — all
    three now share the same {"environments": {env_id: {...}}} top-level
    shape, so there's nothing coordinator-specific left for this function
    to need to know. Use it rather than unwrapping "environments" by hand:
    unwrapping twice silently returns nothing.
    """
    return _all_envs(data).get(env_id) or {}


class _EnvIndex:
    """One environment's containers and stacks keyed for lookup.

    Every entity looks its container or stack up on every poll, so a scan
    of the environment's list per lookup grows with containers × entities;
    this is built once per poll and environment instead. The first entry
    wins on a duplicate name, as a scan would.
    """

    __slots__ = (
        "container_names",
        "container_names_by_image",
        "containers",
        "containers_by_id",
        "git_stacks",
        "stacks",
        "system_container_ids",
    )

    def __init__(self, env: dict[str, Any]) -> None:
        self.containers: dict[str, dict] = {}
        self.containers_by_id: dict[str, dict] = {}
        self.container_names: dict[str, str] = {}
        self.system_container_ids: set[str] = set()
        # Keyed by the image ID's hex, as image entities store it.
        self.container_names_by_image: dict[str, list[str]] = {}
        for c in env.get("containers") or []:
            if not isinstance(c, dict):
                continue
            name = c.get("name")
            if name is not None:
                self.containers.setdefault(name, c)
            image_id = c.get("imageId")
            if isinstance(image_id, str) and image_id and isinstance(name, str):
                self.container_names_by_image.setdefault(
                    image_id.rsplit(":", 1)[-1], []
                ).append(name)
            if cid := c.get("id"):
                self.containers_by_id.setdefault(cid, c)
                if isinstance(name, str):
                    self.container_names.setdefault(cid, name)
                if c.get("systemContainer"):
                    self.system_container_ids.add(cid)
        self.stacks = _by_key(env.get("stacks"), "name")
        self.git_stacks = _by_key(env.get("git_stacks"), "stackName")


def _by_key(items: list | None, key: str) -> dict[str, dict]:
    out: dict[str, dict] = {}
    for item in items or []:
        if isinstance(item, dict) and (value := item.get(key)) is not None:
            out.setdefault(value, item)
    return out


# Keyed by coordinator, holding the data object the indexes were built
# from: coordinators replace their data rather than change it in place,
# so a different object means a new poll and the indexes are rebuilt.
_ENV_INDEXES: WeakKeyDictionary[Any, tuple[Any, dict[int, _EnvIndex]]] = (
    WeakKeyDictionary()
)


def _env_index(coordinator: Any, env_id: int) -> _EnvIndex:
    """The lookup index for one environment of a coordinator's current data."""
    data = coordinator.data
    cached = _ENV_INDEXES.get(coordinator)
    if cached is None or cached[0] is not data:
        cached = (data, {})
        _ENV_INDEXES[coordinator] = cached
    index = cached[1].get(env_id)
    if index is None:
        index = cached[1][env_id] = _EnvIndex(_coordinator_env(data, env_id))
    return index


def _find_container(coordinator: Any, env_id: int, container_name: str) -> dict | None:
    """One container's current dict by name, from a coordinator's data.

    Name-based since Docker enforces unique container names per host,
    stable across container recreation (image updates). Every platform
    looks containers up through this, so the lookup can't differ between
    them.
    """
    return _env_index(coordinator, env_id).containers.get(container_name)


def _find_git_stack(
    coordinator: Any, env_id: int, stack_name: str
) -> dict[str, Any] | None:
    """A git stack's current dict (slow coordinator) by its stack name."""
    return _env_index(coordinator, env_id).git_stacks.get(stack_name)


def _container_inputs(
    coordinator: Any, env_id: int, name: str, *, stats: bool = False
) -> tuple[Any, ...]:
    """What a container's entities on the fast coordinator are worked out
    from: its own entry and its tags, and its resource stats for the
    sensors that show them (which change every poll, so the others leave
    them out). Shared, so an entity that reads something new only needs it
    added here; tests/test_update_inputs.py checks nothing is missing."""
    env = _coordinator_env(coordinator.data, env_id)
    inputs = (
        _env_index(coordinator, env_id).containers.get(name),
        (env.get("container_tags") or {}).get(name),
    )
    if stats:
        return (*inputs, (env.get("container_stats") or {}).get(name))
    return inputs


def _stack_inputs(coordinator: Any, env_id: int, name: str) -> tuple[Any, ...]:
    """What a stack's entities on the fast coordinator are worked out
    from: its own entry, tags and stats, its containers' entries, and the
    environment's pending updates (counted per stack)."""
    env = _coordinator_env(coordinator.data, env_id)
    index = _env_index(coordinator, env_id)
    stack = index.stacks.get(name)
    members = tuple(
        index.containers_by_id.get(cid) for cid in (stack or {}).get("containers") or []
    )
    return (
        stack,
        members,
        (env.get("stack_tags") or {}).get(name),
        (env.get("stack_stats") or {}).get(name),
        env.get("pending_update_container_ids"),
        env.get("pending_update_details"),
    )


def _find_stack(coordinator: Any, env_id: int, stack_name: str) -> dict | None:
    """One stack's current dict by name, from a coordinator's data."""
    return _env_index(coordinator, env_id).stacks.get(stack_name)


# --------------------------------------------------------------------------- #
# Section URL helpers
# --------------------------------------------------------------------------- #


def _section_url(base_url: str, section: str) -> str | None:
    """Return a Dockhand section URL, or None if base_url is not configured.

    Strips base_url defensively even though the config flow now also
    strips it at entry — this is the one place every _*_url() helper in
    this file routes through, so it's the cheapest single point to guard
    against an already-stored config entry that predates that fix (a URL
    with incidental leading/trailing whitespace silently breaks every
    "open in Dockhand" link this integration sets, with no visible error
    anywhere — worth being defensive about even though the real fix is
    stopping it from ever being stored that way in the first place).
    """
    base_url = base_url.strip() if base_url else base_url
    return f"{base_url.rstrip('/')}/{section}" if base_url else None


def _container_url(base_url: str) -> str | None:
    return _section_url(base_url, "containers")


def _stack_url(base_url: str) -> str | None:
    return _section_url(base_url, "stacks")


def _network_url(base_url: str) -> str | None:
    return _section_url(base_url, "networks")


def _volume_url(base_url: str) -> str | None:
    return _section_url(base_url, "volumes")


def _image_url(base_url: str) -> str | None:
    return _section_url(base_url, "images")


def _env_settings_url(base_url: str, env_id: int) -> str | None:
    """Deep link straight to this environment's edit form.

    Matches Dockhand's own dashboard settings-gear behavior exactly (traced
    from dashboard-header.svelte's openSettings(): goto(`/settings?tab=
    environments&edit=${environmentId}`)).
    """
    base = _section_url(base_url, "settings")
    return f"{base}?tab=environments&edit={env_id}" if base else None


def _schedules_url(base_url: str) -> str | None:
    return _section_url(base_url, "settings/schedules")


# --------------------------------------------------------------------------- #
# Device identifier builders                                                   #
# --------------------------------------------------------------------------- #
#
# These are the single source of truth for every device identifier string used
# in this integration.  All HA device registry identifiers take the form
# (DOMAIN, <id_string>), where <id_string> is produced by one of these helpers.
#
# Using builders rather than inline f-strings means:
#   • One place to change if the naming convention ever needs to change.
#   • Call sites cannot accidentally invert the field order — the bug that
#     caused 1.9.0 to ship device identifiers without the entry_id prefix,
#     fixed in 1.9.1.
#
# Device identifiers vs entity unique_ids
# ----------------------------------------
# Device identifiers (these functions) follow: {entry_id}_{type}_{env_id}_{name}
# Entity unique_ids follow a different order:  {entry_id}_{env_id}_{type}_{name}
# Never mix the two — they have different field orders for historical reasons.
#
# All callers in this file, __init__.py, and migration.py must use these
# functions rather than building the strings inline.


def _device_id_instance(entry_id: str) -> str:
    """Identifier string for the Dockhand instance device."""
    return f"{entry_id}_instance"


def _device_id_env(entry_id: str, env_id: int) -> str:
    """Identifier string for an environment hub device."""
    return f"{entry_id}_env_{env_id}"


def _device_id_containers_group(entry_id: str, env_id: int) -> str:
    """Identifier string for an environment's Containers group device."""
    return f"{entry_id}_env_{env_id}_Containers"


def _device_id_stacks_group(entry_id: str, env_id: int) -> str:
    """Identifier string for an environment's Stacks group device."""
    return f"{entry_id}_env_{env_id}_Stacks"


def _device_id_networks_group(entry_id: str, env_id: int) -> str:
    """Identifier string for an environment's Networks group device."""
    return f"{entry_id}_env_{env_id}_Networks"


def _device_id_images_group(entry_id: str, env_id: int) -> str:
    """Identifier string for an environment's Images group device."""
    return f"{entry_id}_env_{env_id}_Images"


def _device_id_volumes_group(entry_id: str, env_id: int) -> str:
    """Identifier string for an environment's Volumes group device."""
    return f"{entry_id}_env_{env_id}_Volumes"


def _device_id_schedules_group(entry_id: str, env_id: int) -> str:
    """Identifier string for an environment's Schedules group device."""
    return f"{entry_id}_env_{env_id}_Schedules"


def _device_id_schedules_hub(entry_id: str) -> str:
    """Identifier string for the global Schedules hub device."""
    return f"{entry_id}_schedules_hub"


def _device_id_container(entry_id: str, env_id: int, container_name: str) -> str:
    """Identifier string for a container device."""
    return f"{entry_id}_container_{env_id}_{container_name}"


def _device_id_stack(entry_id: str, env_id: int, stack_name: str) -> str:
    """Identifier string for a stack device."""
    return f"{entry_id}_stack_{env_id}_{stack_name}"


def _device_id_volume(entry_id: str, env_id: int, volume_name: str) -> str:
    """Identifier string for a volume device."""
    return f"{entry_id}_volume_{env_id}_{volume_name}"


def _device_id_schedule(entry_id: str, sched_id: Any, sched_type: str) -> str:
    """Identifier string for an individual schedule device."""
    return f"{entry_id}_schedule_{sched_id}_{sched_type}"


# --------------------------------------------------------------------------- #
# Device info helpers
# --------------------------------------------------------------------------- #


def instance_host(base_url: str) -> str | None:
    """Host (and port, when given) of Dockhand's URL: what tells instances
    apart, as the cards label them."""
    parsed = urlparse(base_url)
    if not parsed.hostname:
        return None
    return f"{parsed.hostname}:{parsed.port}" if parsed.port else parsed.hostname


def _instance_device(
    entry_id: str, base_url: str, title: str = "", link_url: str | None = None
) -> DeviceInfo:
    """The Dockhand server itself, parent of its environments.

    Named after the entry once the user has renamed it (dockhand1,
    dockhand2): the cards label what belongs to a Dockhand rather than an
    environment by this device's name. Until then the title is the whole
    API URL, so the host instead. Renaming the entry reloads it (the update
    listener), which registers this again under the new name. Registered in
    async_setup_entry before any other device and never removed while the
    entry is loaded. Its software version is set once the version
    coordinator has it (_update_instance_version). Its link is `link_url`
    when given (Dockhand's app page, app_link.py), else the API URL.
    """
    host = instance_host(base_url)
    if title and title != base_url:
        name = title
    else:
        name = f"Dockhand ({host})" if host else "Dockhand"
    info: dict[str, Any] = dict(
        identifiers={(DOMAIN, _device_id_instance(entry_id))},
        name=name,
        manufacturer="Dockhand",
        model="Dockhand",
        entry_type=DeviceEntryType.SERVICE,
    )
    if link := (base_url if link_url is None else link_url):
        info["configuration_url"] = link
    return _device_info(info)


def _device_info(fields: dict[str, Any]) -> DeviceInfo:
    """A DeviceInfo built in one go from `fields`, rather than filled in
    afterwards, which Home Assistant 2026.12 deprecates. Typed loosely: it's
    a TypedDict before 2026.11 and a dataclass from then on."""
    factory: Any = DeviceInfo
    return cast(DeviceInfo, factory(**fields))


def device_fields(info: DeviceInfo) -> dict[str, Any]:
    """A device info's set fields, to register it with. Home Assistant
    2026.11 made DeviceInfo a dataclass with as_dict(), and 2026.12
    deprecates using it as a mapping (`**info` included); before 2026.11 it
    was a TypedDict, so a dict already."""
    as_dict = getattr(info, "as_dict", None)
    return dict(as_dict()) if callable(as_dict) else dict(info)


def _under_instance(hass: Any, entry_id: str, info: DeviceInfo) -> dict[str, Any]:
    """`info`'s fields, parented to the instance device. Only registration
    sets this: an entity's device_info, which omits it, leaves it unchanged."""
    fields = device_fields(info)
    parent_id = _device_entry_id(hass, entry_id, _device_id_instance(entry_id))
    if parent_id is not None:
        fields["via_device_id"] = parent_id
    return fields


def _env_device(
    entry_id: str, env_id: int, env_name: str, base_url: str, stats: dict | None = None
) -> DeviceInfo:
    info: dict[str, Any] = dict(
        identifiers={(DOMAIN, _device_id_env(entry_id, env_id))},
        name=env_name,
        manufacturer="Dockhand",
        model="Environment",
        configuration_url=_env_settings_url(base_url, env_id),
        entry_type=DeviceEntryType.SERVICE,
    )
    if stats:
        conn = stats.get("connectionType")
        if isinstance(conn, str) and conn:
            info["hw_version"] = conn
    return _device_info(info)


def _containers_group_device(
    hass: Any, entry_id: str, env_id: int, env_name: str, base_url: str
) -> DeviceInfo:
    info: dict[str, Any] = dict(
        identifiers={(DOMAIN, _device_id_containers_group(entry_id, env_id))},
        name=f"{env_name} – Containers",
        manufacturer="Dockhand",
        model="Environment Group",
        configuration_url=_container_url(base_url),
        entry_type=DeviceEntryType.SERVICE,
    )
    parent_id = _device_entry_id(hass, entry_id, _device_id_env(entry_id, env_id))
    if parent_id is not None:
        info["via_device_id"] = parent_id
    return _device_info(info)


def _stacks_group_device(
    hass: Any, entry_id: str, env_id: int, env_name: str, base_url: str
) -> DeviceInfo:
    info: dict[str, Any] = dict(
        identifiers={(DOMAIN, _device_id_stacks_group(entry_id, env_id))},
        name=f"{env_name} – Stacks",
        manufacturer="Dockhand",
        model="Environment Group",
        configuration_url=_stack_url(base_url),
        entry_type=DeviceEntryType.SERVICE,
    )
    parent_id = _device_entry_id(hass, entry_id, _device_id_env(entry_id, env_id))
    if parent_id is not None:
        info["via_device_id"] = parent_id
    return _device_info(info)


def _network_group_device(
    hass: Any, entry_id: str, env_id: int, env_name: str, base_url: str
) -> DeviceInfo:
    info: dict[str, Any] = dict(
        identifiers={(DOMAIN, _device_id_networks_group(entry_id, env_id))},
        name=f"{env_name} – Networks",
        manufacturer="Dockhand",
        model="Environment Group",
        configuration_url=_network_url(base_url),
        entry_type=DeviceEntryType.SERVICE,
    )
    parent_id = _device_entry_id(hass, entry_id, _device_id_env(entry_id, env_id))
    if parent_id is not None:
        info["via_device_id"] = parent_id
    return _device_info(info)


def _volume_group_device(
    hass: Any, entry_id: str, env_id: int, env_name: str, base_url: str
) -> DeviceInfo:
    info: dict[str, Any] = dict(
        identifiers={(DOMAIN, _device_id_volumes_group(entry_id, env_id))},
        name=f"{env_name} – Volumes",
        manufacturer="Dockhand",
        model="Environment Group",
        configuration_url=_volume_url(base_url),
        entry_type=DeviceEntryType.SERVICE,
    )
    parent_id = _device_entry_id(hass, entry_id, _device_id_env(entry_id, env_id))
    if parent_id is not None:
        info["via_device_id"] = parent_id
    return _device_info(info)


def _volume_model(driver: Any) -> str:
    """A volume's driver is what kind of volume it is, as a stack's source
    is for a stack, so it goes in the model."""
    if not isinstance(driver, str) or not driver:
        return "Volume"
    if driver == "local":
        return "Local Volume"
    return f"{driver} Volume"


def _volume_device(
    hass: Any,
    entry_id: str,
    volume_name: str,
    env_id: int,
    env_name: str,
    base_url: str,
    driver: Any = None,
) -> DeviceInfo:
    """Device info for a volume, under the environment's Volumes group.

    Name-based like containers: Docker volume names are unique per host and
    a volume keeps its name for life."""
    info: dict[str, Any] = dict(
        identifiers={(DOMAIN, _device_id_volume(entry_id, env_id, volume_name))},
        name=f"{env_name} – Volumes – {volume_name}",
        manufacturer="Dockhand",
        model=_volume_model(driver),
        configuration_url=_volume_url(base_url),
        entry_type=DeviceEntryType.SERVICE,
    )
    parent_id = _device_entry_id(
        hass, entry_id, _device_id_volumes_group(entry_id, env_id)
    )
    if parent_id is not None:
        info["via_device_id"] = parent_id
    return _device_info(info)


def _container_device(
    hass: Any,
    entry_id: str,
    container_name: str,
    env_id: int,
    env_name: str,
    base_url: str,
    stack_name: str | None = None,
) -> DeviceInfo:
    """Device info for a container.

    Identifier format: {entry_id}_container_{env_id}_{container_name}
    Name format: "{env_name} – Containers – {container_name}"

    HA slugifies the device name to "{env_slug}_containers_{name}", producing
    entity_ids like sensor.myenv_containers_mycontainer_state that are
    unambiguous alongside stack entity_ids like
    sensor.myenv_stacks_mystack_status.

    Name-based so devices persist across container recreation (image updates).
    Docker enforces unique container names per host, making this a safe key.
    """
    if stack_name:
        parent_identifier = _device_id_stack(entry_id, env_id, stack_name)
    else:
        parent_identifier = _device_id_containers_group(entry_id, env_id)
    info: dict[str, Any] = dict(
        identifiers={(DOMAIN, _device_id_container(entry_id, env_id, container_name))},
        name=f"{env_name} – Containers – {container_name}",
        manufacturer="Dockhand",
        model="Container",
        configuration_url=_container_url(base_url),
        entry_type=DeviceEntryType.SERVICE,
    )
    parent_id = _device_entry_id(hass, entry_id, parent_identifier)
    if parent_id is not None:
        info["via_device_id"] = parent_id
    return _device_info(info)


_STACK_MODEL_BY_SOURCE_TYPE = {
    "internal": "Internal Stack",
    "git": "Git Stack",
    "external": "Untracked Stack",
}


def _stack_device(
    hass: Any,
    entry_id: str,
    stack_name: str,
    env_id: int,
    env_name: str,
    base_url: str,
    source_type: str | None = None,
) -> DeviceInfo:
    """Device info for a Compose stack.

    Name format: "{env_name} – Stacks – {stack_name}"
    HA slugifies this to "{env_slug}_stacks_{name}", producing entity_ids
    unambiguous alongside container entities.

    model reflects Dockhand's own sourceType ('internal'/'git'/'external')
    when known — this is how a user tells at a glance why one stack has
    the extra git-stack entities and another doesn't, without needing to
    dig into an attribute. Confirmed from Dockhand's own frontend source
    (routes/stacks/+page.svelte's getStackSource()) that a stack with no
    stackSources DB record at all — one Dockhand only ever discovered via
    running containers, never explicitly created/adopted/git-tracked
    through its own UI — is treated there as sourceType 'external' by
    default (not "unknown"), and displayed there as "Untracked". We match
    that exactly: source_type absent defaults to 'external', which maps
    to "Untracked Stack" here, same as an explicit sourceType='external'
    record. Likely the common case for most self-hosted setups, since
    stacks that predate installing Dockhand were never explicitly
    recorded in its database.
    """
    info: dict[str, Any] = dict(
        identifiers={(DOMAIN, _device_id_stack(entry_id, env_id, stack_name))},
        name=f"{env_name} – Stacks – {stack_name}",
        manufacturer="Dockhand",
        model=_STACK_MODEL_BY_SOURCE_TYPE.get(
            source_type or "external", "Untracked Stack"
        ),
        configuration_url=_stack_url(base_url),
        entry_type=DeviceEntryType.SERVICE,
    )
    parent_id = _device_entry_id(
        hass, entry_id, _device_id_stacks_group(entry_id, env_id)
    )
    if parent_id is not None:
        info["via_device_id"] = parent_id
    return _device_info(info)


def _image_group_device(
    hass: Any, entry_id: str, env_id: int, env_name: str, base_url: str
) -> DeviceInfo:
    info: dict[str, Any] = dict(
        identifiers={(DOMAIN, _device_id_images_group(entry_id, env_id))},
        name=f"{env_name} – Images",
        manufacturer="Dockhand",
        model="Environment Group",
        configuration_url=_image_url(base_url),
        entry_type=DeviceEntryType.SERVICE,
    )
    parent_id = _device_entry_id(hass, entry_id, _device_id_env(entry_id, env_id))
    if parent_id is not None:
        info["via_device_id"] = parent_id
    return _device_info(info)


def _sched_key(sched: dict) -> str:
    """Return a stable composite key for a schedule: '<id>_<type>'."""
    return f"{sched['id']}_{sched['type']}"


def _schedule_group_device(
    hass: Any, entry_id: str, env_id: int, env_name: str, base_url: str
) -> DeviceInfo:
    """DeviceInfo for an environment's Schedules group — parents every
    schedule device whose `environmentId` matches this environment.

    Same shape as `_stacks_group_device`: a group-of-devices, not a
    group-of-entities, since individual schedule devices (via `_sched_device`)
    need to exist as their own devices regardless of this grouping.
    """
    info: dict[str, Any] = dict(
        identifiers={(DOMAIN, _device_id_schedules_group(entry_id, env_id))},
        name=f"{env_name} – Schedules",
        manufacturer="Dockhand",
        model="Environment Group",
        configuration_url=_schedules_url(base_url),
        entry_type=DeviceEntryType.SERVICE,
    )
    parent_id = _device_entry_id(hass, entry_id, _device_id_env(entry_id, env_id))
    if parent_id is not None:
        info["via_device_id"] = parent_id
    return _device_info(info)


# Schedule types Dockhand can't run on demand.
_SCHEDULE_TYPES_WITHOUT_RUN = frozenset({"env_report", "stack_deploy"})
# Schedule types whose Enabled switch is offered. Left out: container_update
# and git_stack_sync (the container's Auto update and the git stack's Auto
# deploy switches already control them), repo_* (Dockhand stops listing them
# once off, so the switch would remove itself), env_report (no toggle route).
_TOGGLEABLE_SCHEDULE_TYPES = frozenset(
    {
        "container_start",
        "container_stop",
        "env_update_check",
        "image_prune",
        "build_cache_prune",
        "backup",
    }
)
# Built-in cleanup jobs Dockhand lets you pause (by id); the rest always run.
_TOGGLEABLE_SYSTEM_SCHEDULE_IDS = frozenset({1, 2, 4, 5})


def _schedule_can_run(sched: dict) -> bool:
    return sched.get("type") not in _SCHEDULE_TYPES_WITHOUT_RUN


def _schedule_is_system_toggle(sched: dict) -> bool:
    return (
        sched.get("type") == "system_cleanup"
        and sched.get("id") in _TOGGLEABLE_SYSTEM_SCHEDULE_IDS
    )


def _schedule_can_toggle(sched: dict) -> bool:
    return sched.get(
        "type"
    ) in _TOGGLEABLE_SCHEDULE_TYPES or _schedule_is_system_toggle(sched)


def _sched_device(
    hass: Any,
    entry_id: str,
    sched_id: Any,
    sched_type: str,
    sched_name: str,
    base_url: str,
    environment_id: int | None = None,
    environment_name: str | None = None,
) -> DeviceInfo:
    """DeviceInfo for an individual schedule device.

    Named "{prefix} – Schedules – {name}" where prefix is "Dockhand" for
    genuinely global schedules, or the owning environment's own name for
    env-scoped ones — matching `_schedule_group_device`'s own naming
    ("{env_name} – Schedules") rather than leaving every schedule device
    misleadingly prefixed "Dockhand" regardless of which environment (if
    any) it actually belongs to. The name and the parent must change
    together; test_helpers.py asserts both.

    `environment_id`/`environment_name` (from the schedule's own
    `environmentId`/`environmentName` fields, confirmed from Dockhand's
    actual `/api/schedules` source — null for genuinely global schedules
    like system_cleanup and repo_prune/check/verify) determine both the
    prefix and the parent: env-scoped schedules parent to that
    environment's Schedules group (`_schedule_group_device`) and take its
    name as their own prefix; global ones keep parenting to the flat
    `schedules_hub` and the "Dockhand" prefix. The device's own
    `identifiers` stay content-addressed by schedule id/type regardless of
    environment (see architecture.md §0 — both call sites must use this
    factory, never inline fields, or the two can silently drift apart on
    the next coordinator update).
    """
    if environment_id is not None:
        parent_identifier = _device_id_schedules_group(entry_id, environment_id)
        prefix = environment_name or f"Environment {environment_id}"
    else:
        parent_identifier = _device_id_schedules_hub(entry_id)
        prefix = "Dockhand"
    info: dict[str, Any] = dict(
        identifiers={(DOMAIN, _device_id_schedule(entry_id, sched_id, sched_type))},
        name=f"{prefix} – Schedules – {sched_name}",
        manufacturer="Dockhand",
        model="Schedule",
        configuration_url=_schedules_url(base_url),
        entry_type=DeviceEntryType.SERVICE,
    )
    parent_id = _device_entry_id(hass, entry_id, parent_identifier)
    if parent_id is not None:
        info["via_device_id"] = parent_id
    return _device_info(info)


# --------------------------------------------------------------------------- #
# Container and resource helpers
# --------------------------------------------------------------------------- #


UNTAGGED_IMAGES = "<none>"
"""The repository Dockhand's Images page puts images under when they have
neither a tag nor a digest that names one."""


def image_repositories(image: dict) -> list[str]:
    """The repositories an image belongs to, as Dockhand's Images page
    groups them (`groupedImages` in routes/images/+page.svelte): each tag's
    repository, or for an untagged image the repository its digest names,
    or UNTAGGED_IMAGES."""
    tags = [t for t in (image.get("repoTags") or []) if t and t != "<none>:<none>"]
    if tags:
        return list(dict.fromkeys(tag_repository(t) for t in tags))
    for digest in image.get("repoDigests") or []:
        if isinstance(digest, str) and digest.find("@") > 0:
            return [digest[: digest.index("@")]]
    return [UNTAGGED_IMAGES]


def image_repository_names(images: list) -> list[str]:
    """The repositories with an image entity: each one with images, and
    always UNTAGGED_IMAGES, since untagged images come with every update and
    go with every prune; an entity that came and went with them would leave
    its statistics orphaned each time."""
    names = list(image_groups(images))
    if UNTAGGED_IMAGES not in names:
        names.append(UNTAGGED_IMAGES)
    return names


def image_groups(images: list) -> dict[str, list[dict]]:
    """Each repository's images, each image once, as Dockhand lists them:
    one entry per repository, whatever its tags or how often it's pulled."""
    groups: dict[str, list[dict]] = {}
    for image in images or []:
        if not isinstance(image, dict):
            continue
        for repo in image_repositories(image):
            group = groups.setdefault(repo, [])
            if all(other.get("id") != image.get("id") for other in group):
                group.append(image)
    return groups


def _tag_colon(tag: str) -> int:
    """Where `repository:tag` splits, or -1: a colon before the last `/` is a
    registry's port (`registry.lan:5000/app`), not a tag."""
    colon = tag.rfind(":")
    return colon if colon > max(tag.rfind("/"), 0) else -1


def tag_repository(tag: str) -> str:
    """The repository part of `repository:tag`."""
    colon = _tag_colon(tag)
    return tag[:colon] if colon > 0 else tag


def image_tag(tag: str) -> str:
    """The tag part of `repository:tag`."""
    colon = _tag_colon(tag)
    return tag[colon + 1 :] if colon > 0 else "latest"


def short_image_id(image: dict) -> str:
    """An image's ID without its `sha256:` prefix."""
    raw_id = str(image.get("id") or "")
    return raw_id.split(":")[-1] if ":" in raw_id else raw_id


def image_unique_id(entry_id: str, env_id: int, repository: str) -> str:
    """An image sensor's unique ID: by repository, so it lasts across pulls."""
    return f"{entry_id}_{env_id}_image_{repository}"


def network_unique_id(entry_id: str, env_id: int, name: str) -> str:
    """A network sensor's unique ID: by name, since Compose gives a network a
    new ID each time it recreates it."""
    return f"{entry_id}_{env_id}_network_{name}"


def _container_has_healthcheck(container: dict) -> bool:
    """Return True only when the container has a configured health check.

    Docker sets health to 'none' for containers without a HEALTHCHECK
    instruction. We skip entity creation in that case so the HA device
    doesn't show a permanently-unknown Health sensor.
    """
    h = container.get("health")
    return bool(h) and h not in ("none", "unknown")


_FALSY_LABEL_VALUES = {"false", "no", "0"}


def _stack_has_system_container(
    coordinator: Any, env_id: int, stack: dict | None
) -> bool:
    """True if any container belonging to this stack is a Dockhand
    system container (dockhand itself, or a Hawser agent).

    Cross-references the stack's container list against the
    environment's full container list, which already has Dockhand's own
    precomputed systemContainer field (GET /api/containers) — same
    preference for authoritative API data over re-deriving it (there's no
    equivalent field on the stack's own containerDetails, only on the
    plain containers list).

    IMPORTANT: despite the field's plural-noun name, ComposeStackInfo's
    "containers" field is a list of Docker container IDs, not names —
    confirmed from Dockhand's own source (stacks.ts populates it via
    `Array.from(containerIds)`, where containerIds is a Set matched
    against `c.id`, not `c.name`). Matching against container_id here,
    not container_name: matching names would never find anything.

    Used to suppress destructive actions (restart, running switch) at the
    stack level for any stack that includes Dockhand's own infrastructure
    — restarting or stopping the whole stack would take those containers
    down too. Dockhand's own UI doesn't apply this restriction at the
    stack level (only at the individual-container level, where the
    equivalent client-side check already exists) — we're intentionally
    more conservative here, since a stack action affects every container
    in it, including ones the user may not realize are Dockhand
    infrastructure.
    """
    system_ids = _env_index(coordinator, env_id).system_container_ids
    return any(cid in system_ids for cid in (stack or {}).get("containers") or [])


def _container_has_pending_update(
    container: dict,
    pending_ids: set[str],
    update_env_data: dict[str, dict] | None,
) -> bool:
    """True if this specific container currently needs an update, per
    either Tier 1 (Dockhand's own cached pending-updates check) or Tier 2
    (the optional precise digest-based check-updates coordinator).

    Shared by the update entity (update.py) and the env-level bulk
    "Update all" button (button.py, registry_cleanup.py) so both agree
    on the exact same definition of "needs an update".

    update_env_data must already be keyed by container_id (the shape
    DockhandUpdateCoordinator's data is fetched in) and, critically, this
    looks it up by the container's *current* id, not by name. A container
    recreated since Tier 2 last ran (the normal effect of an image
    update) gets a new id — its old Tier 2 entry, still sitting under the
    old id, simply won't be found by this lookup, so a resolved update
    can never resurface as "still pending" here just because Tier 2
    hasn't re-polled yet. This self-invalidation is what makes it safe
    to fold Tier 2 into the bulk button's gating at all: a stale entry
    can never contribute a false "yes".
    """
    container_id = container.get("id")
    if not container_id:
        return False
    if container_id in pending_ids:
        return True
    if update_env_data:
        item = update_env_data.get(container_id)
        if item and item.get("hasUpdate"):
            return True
    return False


def _container_has_version_suggestion_only(
    container: dict,
    pending_ids: set[str],
    pending_details: dict[str, dict],
    update_env_data: dict[str, dict] | None,
) -> bool:
    """True if this container's only update signal is a semver "newer version
    tag" suggestion (advisory, not installable) — the case where its update
    entity is on, showing the newer tag, but Install is withheld. Resolves
    newerVersion with the same precedence as the update entity: Tier 2's own
    newerVersion when it has one, otherwise Tier 1's pending_update_details.
    """
    container_id = container.get("id")
    if not container_id or _container_has_pending_update(
        container, pending_ids, update_env_data
    ):
        return False
    tier2_item = (update_env_data or {}).get(container_id) or {}
    newer = tier2_item.get("newerVersion") or (
        pending_details.get(container_id) or {}
    ).get("newerVersion")
    tag = (newer or {}).get("tag")
    # A suggested tag equal to what's already installed (a floating tag like
    # "2026.8" currently resolving to "2026.8.3") leaves the entity off.
    return bool(tag) and tag != _container_installed_version(container, tier2_item)


def _container_update_status(
    container: dict,
    pending_details: dict[str, dict],
    update_env_data: dict[str, dict] | None,
) -> dict[str, Any]:
    """This container's update status from the precise check (Tier 2) when
    it has a row for the container, else from Dockhand's own cached check
    (Tier 1) — the same precedence the update entity applies. Normalized to
    the check-updates shape: hasUpdate, newerVersion, pinnedToDigest,
    releaseAgeRemainingHours."""
    container_id = container.get("id")
    if not container_id:
        return {}
    tier2_item = (update_env_data or {}).get(container_id) or {}
    tier1_detail = pending_details.get(container_id) or {}
    if tier2_item:
        status = dict(tier2_item)
        if not status.get("newerVersion") and tier1_detail.get("newerVersion"):
            status["newerVersion"] = tier1_detail["newerVersion"]
        return status
    if tier1_detail:
        return {
            "hasUpdate": bool(tier1_detail.get("hasImageUpdate")),
            "newerVersion": tier1_detail.get("newerVersion"),
            "pinnedToDigest": bool(tier1_detail.get("pinnedToDigest")),
            "releaseAgeRemainingHours": tier1_detail.get("releaseAgeRemainingHours"),
            "checkedAt": tier1_detail.get("checkedAt"),
            **(
                {"systemContainer": tier1_detail["systemContainer"]}
                if tier1_detail.get("systemContainer")
                else {}
            ),
        }
    return {}


def _is_system_container(
    container: dict,
    pending_details: dict[str, dict] | None = None,
    update_env_data: dict[str, dict] | None = None,
) -> bool:
    """True for a Dockhand system container (Dockhand itself or a Hawser
    agent), which Dockhand never updates and nothing here should offer to.

    Dockhand classifies by image name, in two places that can disagree. Its
    containers list (`systemContainer`) uses the image as Docker lists it,
    which is the bare image id (`sha256:…`) whenever Docker can't put a name
    to it, and then misses. check-updates uses the image the container was
    configured with and gets it right. Either saying so is enough; the
    check's answer is only known once a check has covered the container.
    """
    if container.get("systemContainer"):
        return True
    status = _container_update_status(container, pending_details or {}, update_env_data)
    return bool(status.get("systemContainer"))


def _update_held_hours(
    status: dict[str, Any], now: datetime | None = None
) -> int | None:
    """Hours until an update Dockhand is holding back (minimum image age)
    can be applied, from a _container_update_status() result; None when
    nothing is held.

    Dockhand works the hours out when it checks and stores them as they
    were then, so they're counted down here from that check. 0 means the
    wait is over and Dockhand will offer the update from its next check.
    """
    if status.get("hasUpdate"):
        return None
    hours = status.get("releaseAgeRemainingHours")
    if not isinstance(hours, int) or isinstance(hours, bool) or hours <= 0:
        return None
    checked_at = status.get("checkedAt")
    try:
        checked = (
            dt_util.parse_datetime(checked_at) if isinstance(checked_at, str) else None
        )
    except ValueError:
        checked = None
    if checked is None:
        return hours
    elapsed = ((now or dt_util.utcnow()) - checked).total_seconds() / 3600
    return max(0, math.ceil(hours - elapsed))


def _container_has_held_update_only(
    container: dict,
    pending_ids: set[str],
    pending_details: dict[str, dict],
    update_env_data: dict[str, dict] | None,
) -> bool:
    """True if this container's only update signal is one Dockhand is
    holding until the new image reaches its minimum image age (its update
    entity is on, Install withheld until Dockhand releases it). A newer
    version tag or a moved pin, when there's one too, is what it's counted
    as instead."""
    if _container_has_pending_update(
        container, pending_ids, update_env_data
    ) or _container_has_version_suggestion_only(
        container, pending_ids, pending_details, update_env_data
    ):
        return False
    status = _container_update_status(container, pending_details, update_env_data)
    if status.get("pinnedToDigest"):
        return False
    return _update_held_hours(status) is not None


def _container_has_pinned_digest_only(
    container: dict,
    pending_ids: set[str],
    pending_details: dict[str, dict],
    update_env_data: dict[str, dict] | None,
) -> bool:
    """True if this container's only update signal is a moved digest behind
    its digest-pinned image (advisory, like a newer version tag: its update
    entity is on, but Install is withheld). A container that also has a
    newer version tag is counted with those instead."""
    if _container_has_pending_update(
        container, pending_ids, update_env_data
    ) or _container_has_version_suggestion_only(
        container, pending_ids, pending_details, update_env_data
    ):
        return False
    status = _container_update_status(container, pending_details, update_env_data)
    return bool(status.get("pinnedToDigest"))


def _container_is_bulk_update_eligible(
    container: dict,
    pending_details: dict[str, dict] | None = None,
    update_env_data: dict[str, dict] | None = None,
) -> bool:
    """True unless this is a Dockhand system container (dockhand itself,
    or a Hawser agent) — same `!container.systemContainer` check Dockhand's own
    frontend applies before offering its "Update all" button: bulk-updating
    infrastructure containers like the update-checker itself is genuinely
    unsafe, not just untidy. This function's only job is to answer that one
    question — it deliberately says nothing about whether the container has a
    pending update at all, so it composes with
    _actionable_pending_update_container_ids() below rather than duplicating
    that check.

    A single named predicate here, rather than each caller building its
    own `{c.get("id") for c in containers if c.get("systemContainer")}`
    set inline, exists specifically so "never offer this for bulk
    update" is something a caller opts into by calling this function,
    not something they have to independently remember and re-derive
    correctly every time a new caller needs the same guarantee.

    Uses _is_system_container(), so a system container the containers list
    misses is still caught once a check has classified it.
    """
    return not _is_system_container(container, pending_details, update_env_data)


def _actionable_pending_update_container_ids(
    containers: list[dict],
    pending_ids: set[str],
    update_env_data: dict[str, dict] | None,
    pending_details: dict[str, dict] | None = None,
) -> list[str]:
    """Container ids in this environment eligible for an actual bulk
    update action right now: has a pending update per
    _container_has_pending_update() above, AND is not a system container
    per _container_is_bulk_update_eligible() above. The one function
    anything that's about to *act* on a set of containers (a bulk-update
    button's own gating, or the actual list of ids it sends to Dockhand's
    batch-update API) should call, instead of combining the two checks
    inline — see that function's own docstring for why this exists as a
    named function rather than a convention every caller has to
    remember. Pure display/counting code (e.g. a sensor's own
    pending-updates attribute) should call _container_has_pending_update()
    directly instead, without this function's system-container exclusion
    — a system container's own pending update is real and worth knowing
    about, just never something to bulk-act on.
    """
    return [
        c["id"]
        for c in containers
        if c.get("id")
        and _container_is_bulk_update_eligible(c, pending_details, update_env_data)
        and _container_has_pending_update(c, pending_ids, update_env_data)
    ]


def _is_update_disabled_by_label(labels: dict | None) -> bool:
    """True only if dockhand.update is explicitly false/no/0 (opt-out model —
    replicates Dockhand's own isUpdateDisabledByLabel() exactly, including
    case-insensitivity and the same truthy/falsy value sets)."""
    if not labels:
        return False
    value = labels.get("dockhand.update")
    if value is None:
        return False
    return value.strip().lower() in _FALSY_LABEL_VALUES


_OCI_VERSION_LABEL = "org.opencontainers.image.version"


def _image_version_label(labels: dict | None) -> str | None:
    """Return the running container's baked-in application version (e.g.
    "v3.1.0") from the OCI-standard org.opencontainers.image.version label,
    when the image author set one.

    Most maintained images do set this, even when the pull tag itself is a
    floating/variant name (e.g. "latest") that never changes across
    releases and is therefore useless as a version string on its own.
    Docker copies image config labels onto the container at creation time,
    so this reads straight off the container's already-fetched labels —
    no extra API call.

    Only reflects the *currently installed* image. There is no equivalent
    for the not-yet-pulled "latest" image from a plain digest comparison
    (see latest_version's docstring in update.py) — Dockhand's own
    check-updates only gets a real version number for that side via its
    separate, opt-in semver "newer version tag" detection.
    """
    if not labels:
        return None
    value = labels.get(_OCI_VERSION_LABEL)
    return value.strip() if value and value.strip() else None


def _short_digest(digest: str) -> str:
    """Return a short human-readable version string from a digest reference.

    Handles both formats returned by the API:
      currentDigest: "ghcr.io/finsys/hawser@sha256:53bb1e23fb302f..."
      newDigest:     "sha256:79f926e8d8fe31c0dfe90858f90b69bfd4cfbb..."

    Returns the first 12 hex chars of the sha256, e.g. "53bb1e23fb30", or
    the digest as given when there's nothing after "sha256:".
    """
    sha_part = str(digest).split("sha256:")[-1]
    return sha_part[:12] if sha_part else str(digest)


def _container_device_version(container: dict | None) -> str | None:
    """The version on a container's device, as firmware is on a physical
    one: the image's OCI version label when set, else its tag ("1.27",
    "latest"). None for an image pinned by digest alone."""
    version = _image_version_label((container or {}).get("labels"))
    if version:
        return version
    image = str((container or {}).get("image") or "")
    if not image or "@" in image:
        return None
    name, _, tag = image.rpartition(":")
    return tag if name and "/" not in tag else "latest"


def _container_installed_version(
    container: dict | None, update_item: dict | None
) -> str | None:
    """The version a container's update entity shows as installed: the image's
    OCI version label (e.g. "v3.1.0") when set, else the short form of Tier 2's
    currentDigest, else the raw image reference. Shared with the environment's
    pending-update counts so they judge "already on that version" identically."""
    version = _image_version_label((container or {}).get("labels"))
    if version:
        return version
    digest = (update_item or {}).get("currentDigest", "")
    if digest:
        return _short_digest(digest)
    return (container or {}).get("image") or None


def _compose_project(container: dict | None) -> str | None:
    """Return the Compose project name for a container, or None if freestanding.

    Used wherever code needs to distinguish Compose-managed containers from
    freestanding ones, or to determine which stack device to use as via_device.
    Centralises the label key string so it only appears in one place.
    """
    if not container:
        return None
    return (container.get("labels") or {}).get("com.docker.compose.project")


def _extract_runtime_config(inspect_data: dict) -> dict[str, Any]:
    """Pull the small HostConfig subset runtime-control entities need out of
    a full Docker inspect response (GET /api/containers/{id}/inspect).

    Returns {"memory": int, "nano_cpus": int, "pids_limit": int,
    "restart_policy": str}. Missing/falsy values become the Docker-native
    "unlimited"/"unset" sentinel for that field (0 for memory and CPU, -1
    for pids_limit is preserved as-is since Docker already uses -1 there,
    "" for restart policy) rather than None, so entities have a real
    starting value to display instead of unknown.
    """
    host_config = inspect_data.get("HostConfig") or {}
    restart_policy = host_config.get("RestartPolicy") or {}
    return {
        "memory": host_config.get("Memory") or 0,
        "nano_cpus": host_config.get("NanoCpus") or 0,
        "pids_limit": host_config.get("PidsLimit")
        if host_config.get("PidsLimit") is not None
        else -1,
        "restart_policy": restart_policy.get("Name") or "no",
    }


# --------------------------------------------------------------------------- #
# Device registration — single source of truth
# --------------------------------------------------------------------------- #


def _ensure_hub_devices(
    hass: Any,
    entry_id: str,
    base_url: str,
    schedules: list[dict],
) -> None:
    """Create or update hub-level devices — those that exist once per Dockhand
    instance rather than once per environment.

    Currently manages the Schedules hub and individual devices for genuinely
    global schedules only (`environmentId is None` — system_cleanup jobs and
    destination-scoped repo_prune/check/verify). Env-scoped schedules
    (container_update, git_stack_sync, env_update_check, image_prune,
    build_cache_prune, backup)
    are handled by _ensure_env_devices instead, parented to that environment's
    own Schedules group — see that function and `_schedule_group_device`.
    As Dockhand adds other instance-level features (global settings, system
    health, multi-host config, etc.) their device registration belongs here
    alongside schedules, not in _ensure_env_devices.

    Called from _register_devices (initial setup) and _build_slow_entities
    (live updates). async_get_or_create is idempotent — safe to call on every
    coordinator update. `schedules` may be the full unfiltered list from
    /api/schedules — filtering to global-only happens here.
    """
    registry = dr.async_get(hass)
    hub = DeviceInfo(
        identifiers={(DOMAIN, _device_id_schedules_hub(entry_id))},
        name="Dockhand – Schedules",
        manufacturer="Dockhand",
        model="Service",
        configuration_url=_schedules_url(base_url),
        entry_type=DeviceEntryType.SERVICE,
    )
    registry.async_get_or_create(
        config_entry_id=entry_id, **_under_instance(hass, entry_id, hub)
    )
    for sched in schedules:
        if sched.get("id") is None or sched.get("environmentId") is not None:
            continue
        sched_name = sched.get("name", f"Schedule {_sched_key(sched)}")
        registry.async_get_or_create(
            config_entry_id=entry_id,
            **device_fields(
                _sched_device(
                    hass,
                    entry_id,
                    sched["id"],
                    sched["type"],
                    sched_name,
                    base_url,
                    environment_id=None,
                )
            ),
        )


def _ensure_env_devices(
    hass: Any,
    entry_id: str,
    base_url: str,
    env_id: int,
    env_name: str,
    *,
    containers: list[dict] | None = None,
    stacks: list[dict] | None = None,
    networks: list[dict] | None = None,
    images: list[dict] | None = None,
    volumes: list[dict] | None = None,
    schedules: list[dict] | None = None,
    enable_networks: bool = False,
    enable_images: bool = False,
    enable_volumes: bool = False,
    enable_schedules: bool = False,
) -> None:
    """Create or update all device registry entries for a single environment.

    Handles per-environment devices only — the env hub and all its children
    (Containers group, Stacks group, individual stack devices, optional
    Networks/Images/Volumes groups, volume devices). Called once per
    environment on every coordinator update. For hub-level (instance-wide)
    devices such as Schedules, see _ensure_hub_devices.

    This is the single source of truth for per-environment device registration.
    Both the initial setup path (_register_devices in __init__.py) and the
    live-update path (_ensure_fast_group_devices / _ensure_slow_group_devices
    in sensor.py) call this function, ensuring device names, models, entry_type,
    and via_device relationships are always consistent.

    async_get_or_create is idempotent — calling it when the device already
    exists is a no-op, so it is safe to call on every coordinator update.

    Args:
        containers: Fast coordinator container list for this env. When provided,
            the Containers group device is only created if at least one container
            is freestanding (not Compose-managed). Individual stack devices are
            created for each entry in `stacks`.
        stacks: Fast coordinator stack list. Required to register the Stacks group
            and individual stack devices (needed before Compose container entities
            reference them as via_device). Builds each device via the same
            _stack_device()/_stacks_group_device() factories entity device_info
            properties use — this function still runs on every coordinator
            update while entities' device_info only runs once at entity-add
            time (see module docstring); sharing the factories keeps the two
            from writing different values.
        networks / images / volumes: Slow coordinator resource lists. Each group
            device is only created when the corresponding enable_* flag is True
            AND the list is non-empty. Each volume also gets its own device
            under the Volumes group.
        schedules: Schedules for this env only (caller filters the full
            /api/schedules list by `environmentId == env_id` before passing
            it in — genuinely global schedules, `environmentId is None`, are
            handled by `_ensure_hub_devices` instead, not here). Group + child
            devices only created when enable_schedules is True AND non-empty.
    """
    registry = dr.async_get(hass)

    # ── Environment hub — always present ────────────────────────────────────
    # Device names use " – " (U+2013 en-dash) as separator throughout.
    # Both en-dash and hyphen (-) slugify identically, so entity_ids are
    # unaffected by the choice. En-dash is preferred because Docker forbids
    # it in resource names (containers, stacks, etc.) making it unambiguous
    # as a separator — a hyphen could appear in the resource name itself.
    registry.async_get_or_create(
        config_entry_id=entry_id,
        **_under_instance(
            hass, entry_id, _env_device(entry_id, env_id, env_name, base_url)
        ),
    )

    # ── Containers group — only when freestanding containers exist ───────────
    if containers is not None:
        has_freestanding = any(not _compose_project(c) for c in containers)
        if has_freestanding:
            registry.async_get_or_create(
                config_entry_id=entry_id,
                **device_fields(
                    _containers_group_device(hass, entry_id, env_id, env_name, base_url)
                ),
            )

    # ── Stacks group + individual stack devices ──────────────────────────────
    # Individual stack devices must exist before compose-managed container
    # entities reference them as via_device, or HA logs a warning.
    if stacks:
        registry.async_get_or_create(
            config_entry_id=entry_id,
            **device_fields(
                _stacks_group_device(hass, entry_id, env_id, env_name, base_url)
            ),
        )
        for stack in stacks:
            stack_name = stack.get("name", "")
            if stack_name:
                registry.async_get_or_create(
                    config_entry_id=entry_id,
                    **device_fields(
                        _stack_device(
                            hass,
                            entry_id,
                            stack_name,
                            env_id,
                            env_name,
                            base_url,
                            source_type=stack.get("sourceType"),
                        )
                    ),
                )

    # ── Optional slow-coordinator group devices ──────────────────────────────
    if enable_networks and networks:
        registry.async_get_or_create(
            config_entry_id=entry_id,
            **device_fields(
                _network_group_device(hass, entry_id, env_id, env_name, base_url)
            ),
        )
    if enable_images and images:
        registry.async_get_or_create(
            config_entry_id=entry_id,
            **device_fields(
                _image_group_device(hass, entry_id, env_id, env_name, base_url)
            ),
        )
    if enable_volumes and volumes:
        registry.async_get_or_create(
            config_entry_id=entry_id,
            **device_fields(
                _volume_group_device(hass, entry_id, env_id, env_name, base_url)
            ),
        )
        for volume in volumes:
            volume_name = volume.get("name")
            if volume_name:
                registry.async_get_or_create(
                    config_entry_id=entry_id,
                    **device_fields(
                        _volume_device(
                            hass,
                            entry_id,
                            volume_name,
                            env_id,
                            env_name,
                            base_url,
                            volume.get("driver"),
                        )
                    ),
                )

    # ── Schedules group + individual schedule devices (env-scoped only) ──────
    # Global schedules (environmentId is None) are handled by
    # _ensure_hub_devices under the flat schedules_hub, not here.
    if enable_schedules and schedules:
        registry.async_get_or_create(
            config_entry_id=entry_id,
            **device_fields(
                _schedule_group_device(hass, entry_id, env_id, env_name, base_url)
            ),
        )
        for sched in schedules:
            if sched.get("id") is None:
                continue
            sched_name = sched.get("name", f"Schedule {_sched_key(sched)}")
            registry.async_get_or_create(
                config_entry_id=entry_id,
                **device_fields(
                    _sched_device(
                        hass,
                        entry_id,
                        sched["id"],
                        sched["type"],
                        sched_name,
                        base_url,
                        environment_id=env_id,
                        environment_name=env_name,
                    )
                ),
            )


# Docker's prune report field for each resource's deleted items.
PRUNE_RESOURCES: dict[str, str] = {
    "containers": "ContainersDeleted",
    "images": "ImagesDeleted",
    "volumes": "VolumesDeleted",
    "networks": "NetworksDeleted",
    "build_cache": "CachesDeleted",
}


async def async_prune_environment(
    data: Any,
    env_id: int,
    resources: Iterable[str],
    all_images: bool,
    all_build_cache: bool = False,
) -> dict[str, int]:
    """Prune `resources` in one environment (the dockhand.prune action and the
    Prune buttons), then re-read what it changed. Returns the space freed and
    how many of each resource were deleted."""
    wanted = set(resources)
    response = {"space_reclaimed": 0}
    for resource, field in PRUNE_RESOURCES.items():
        if resource not in wanted:
            continue
        report = await async_dockhand_action(
            data.client.async_prune(
                env_id,
                resource,
                all_images=all_images,
                all_build_cache=all_build_cache,
            )
        )
        response[f"{resource}_deleted"] = len(report.get(field) or [])
        response["space_reclaimed"] += int(report.get("SpaceReclaimed") or 0)
    await data.fast_coordinator.async_refresh_environment(env_id)
    await data.slow_coordinator.async_refresh()
    return response
