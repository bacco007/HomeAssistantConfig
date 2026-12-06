"""Pure logic behind the Matter group entities (issue #397).

Each Matter group managed by this integration is exposed as a Home Assistant
entity so it can be used from scenes and automations. The entity does not (yet)
send a real Matter groupcast: python-matter-server exposes no group/multicast
command API, and the controller is not itself a group member. Instead commands
fan out to the members' existing Matter entities and state is aggregated from
them, the same way HA's own light group works.

This module holds everything that can be tested without the HA entity platforms:
picking the entity domain for a group, resolving member endpoints to HA Matter
entities, aggregating member state and forwarding commands.
"""

from __future__ import annotations

import asyncio
import re
from collections.abc import Iterable
from dataclasses import dataclass
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er

from ..const import CLUSTER_COLOR_CONTROL, CLUSTER_LEVEL_CONTROL, CLUSTER_ON_OFF

LIGHT_DOMAIN = "light"
SWITCH_DOMAIN = "switch"
MATTER_PLATFORM = "matter"

# Member entity domains each group entity domain controls, in preference order
# (used when one endpoint exposes entities in several domains).
MEMBER_DOMAINS: dict[str, tuple[str, ...]] = {
    LIGHT_DOMAIN: (LIGHT_DOMAIN, SWITCH_DOMAIN),
    SWITCH_DOMAIN: (SWITCH_DOMAIN, LIGHT_DOMAIN),
}

# Light service data passed through to light members; switches take none.
LIGHT_PASSTHROUGH_ATTRS = ("brightness", "transition")

STATE_ON = "on"
STATE_OFF = "off"
STATE_UNAVAILABLE = "unavailable"
STATE_UNKNOWN = "unknown"

# HA Matter entity unique_id:
#   {fabric:016X}-{node:016X}-{postfix}-{endpoint}-{key}-{cluster}-{attribute}
# where postfix is "MatterNodeDevice" or e.g. "MatterBridgedNodeDevice-<ep>".
_MATTER_UNIQUE_ID_RE = re.compile(
    r"^(?P<fabric>[0-9A-Fa-f]{16})-(?P<node>[0-9A-Fa-f]{16})-"
    r"(?P<postfix>Matter[A-Za-z]+(?:-\d+)?)-(?P<endpoint>\d+)-"
)


def group_entity_domain(clusters: Iterable[int]) -> str | None:
    """Return the HA entity domain to expose a group as, or None if unsupported.

    The group's recorded clusters are the only type information Matter groups
    have: Level/Color control means lights, On/Off alone means plugs/switches.
    Untyped (legacy) groups are exposed as lights; the light entity forwards to
    switch members as well. Window-covering groups are not supported yet.
    """
    cluster_set = set(clusters)
    if not cluster_set:
        return LIGHT_DOMAIN
    if cluster_set & {CLUSTER_LEVEL_CONTROL, CLUSTER_COLOR_CONTROL}:
        return LIGHT_DOMAIN
    if CLUSTER_ON_OFF in cluster_set:
        return SWITCH_DOMAIN
    return None


def group_unique_id(group_id: int) -> str:
    """Stable unique_id of the entity for ``group_id``."""
    return f"group_{group_id}"


def parse_matter_unique_id(unique_id: str) -> tuple[int, int] | None:
    """Extract ``(node_id, endpoint_id)`` from a Matter entity unique_id."""
    match = _MATTER_UNIQUE_ID_RE.match(unique_id or "")
    if match is None:
        return None
    return int(match["node"], 16), int(match["endpoint"])


def resolve_member_entities(
    hass: HomeAssistant,
    members: Iterable[dict[str, int]],
    domains: tuple[str, ...],
) -> list[str]:
    """Map group members (node_id, endpoint_id) to HA Matter entity ids.

    Uses the entity registry only, so it works at startup before the Matter
    integration has restored states. Disabled entities are skipped. For each
    member the first matching domain in ``domains`` wins. Members without a
    matching entity are left out.
    """
    wanted = {(int(m["node_id"]), int(m["endpoint_id"])) for m in members}
    if not wanted:
        return []

    candidates: dict[tuple[int, int], dict[str, str]] = {}
    for entry in er.async_get(hass).entities.values():
        if entry.platform != MATTER_PLATFORM or entry.domain not in domains:
            continue
        if entry.disabled_by is not None:
            continue
        key = parse_matter_unique_id(entry.unique_id)
        if key is None or key not in wanted:
            continue
        # Keep the first entity per domain (sorted below for determinism).
        per_domain = candidates.setdefault(key, {})
        current = per_domain.get(entry.domain)
        if current is None or entry.entity_id < current:
            per_domain[entry.domain] = entry.entity_id

    resolved: list[str] = []
    for member in members:
        per_domain = candidates.get(
            (int(member["node_id"]), int(member["endpoint_id"]))
        )
        if not per_domain:
            continue
        for domain in domains:
            entity_id = per_domain.get(domain)
            if entity_id is not None:
                if entity_id not in resolved:
                    resolved.append(entity_id)
                break
    return resolved


@dataclass
class AggregatedState:
    """Group state derived from member states."""

    available: bool
    is_on: bool | None
    brightness: int | None
    supports_brightness: bool


def aggregate_states(states: Iterable[Any]) -> AggregatedState:
    """Aggregate member ``State`` objects like HA's light group.

    - available if at least one member is available;
    - on if any member is on, off if all available members are off, unknown
      otherwise;
    - brightness is the mean over members that are on and report one.
    """
    available_states = [
        s for s in states if s is not None and s.state != STATE_UNAVAILABLE
    ]
    if not available_states:
        return AggregatedState(
            available=False, is_on=None, brightness=None, supports_brightness=False
        )

    known = [s for s in available_states if s.state in (STATE_ON, STATE_OFF)]
    is_on: bool | None
    if any(s.state == STATE_ON for s in known):
        is_on = True
    elif known:
        is_on = False
    else:
        is_on = None

    brightnesses = [
        int(s.attributes["brightness"])
        for s in available_states
        if s.state == STATE_ON and s.attributes.get("brightness") is not None
    ]
    brightness = round(sum(brightnesses) / len(brightnesses)) if brightnesses else None

    supports_brightness = any(
        any(
            mode != "onoff"
            for mode in (s.attributes.get("supported_color_modes") or [])
        )
        for s in available_states
    )

    return AggregatedState(
        available=True,
        is_on=is_on,
        brightness=brightness,
        supports_brightness=supports_brightness,
    )


def plan_service_calls(
    entity_ids: Iterable[str], turn_on: bool, light_data: dict[str, Any] | None = None
) -> list[tuple[str, str, dict[str, Any]]]:
    """Plan the ``(domain, service, data)`` calls that fan a command out.

    Members are grouped per domain so each domain gets a single call targeting
    all its entities. Light members get brightness/transition passed through
    (brightness only on turn_on); switch members get a plain on/off.
    """
    service = "turn_on" if turn_on else "turn_off"
    by_domain: dict[str, list[str]] = {}
    for entity_id in entity_ids:
        by_domain.setdefault(entity_id.split(".", 1)[0], []).append(entity_id)

    calls: list[tuple[str, str, dict[str, Any]]] = []
    for domain, ids in by_domain.items():
        data: dict[str, Any] = {"entity_id": ids}
        if domain == LIGHT_DOMAIN and light_data:
            for attr in LIGHT_PASSTHROUGH_ATTRS:
                if attr not in light_data:
                    continue
                if attr == "brightness" and not turn_on:
                    continue
                data[attr] = light_data[attr]
        calls.append((domain, service, data))
    return calls


async def async_forward_command(
    hass: HomeAssistant,
    entity_ids: Iterable[str],
    turn_on: bool,
    light_data: dict[str, Any] | None = None,
    context: Any = None,
) -> None:
    """Send the on/off command to all member entities at once."""
    calls = plan_service_calls(entity_ids, turn_on, light_data)
    if not calls:
        return
    await asyncio.gather(
        *(
            hass.services.async_call(
                domain, service, data, blocking=True, context=context
            )
            for domain, service, data in calls
        )
    )
