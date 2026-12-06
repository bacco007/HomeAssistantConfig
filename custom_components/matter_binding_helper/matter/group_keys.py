"""Group Key Management provisioning for Matter groupcast.

Writes the shared group epoch key (``KeySetWrite``) and the
``GroupId -> GroupKeySetID`` mapping (``GroupKeyMap`` attribute) to a node so it
can encrypt/decrypt groupcast traffic. These are prerequisites for
``Groups.AddGroup`` and for a source device to send groupcast: rs-matter (and the
Matter spec) reject ``AddGroup`` unless the fabric already holds group key
material for the group.

``KeySetWrite`` is a command (``send_device_command`` with a chip struct); the
``GroupKeyMap`` write goes through :func:`matter.wire.write_fabric_scoped_list`,
which owns the camelCase/tag-key + fabricIndex + cache-lag mechanism.
"""

from __future__ import annotations

import logging
from typing import Any

from homeassistant.core import HomeAssistant

from ..const import (
    ATTR_GROUP_KEY_MAP,
    ATTR_GROUP_TABLE,
    CLUSTER_GROUP_KEY_MANAGEMENT,
    GROUP_EPOCH_START_TIME,
    GROUP_KEY_SECURITY_POLICY_TRUST_FIRST,
    GROUP_KEY_SET_OWNED_RANGE,
    IM_STATUS_NOT_FOUND,
    IM_STATUS_RESOURCE_EXHAUSTED,
)
from .client import get_client
from .demo import is_demo_mode
from .group_store import get_group_store
from .locks import attribute_lock, serialized
from .models import GroupOperationResult
from .wire import struct_field, unwrap_attr_list, write_fabric_scoped_list

_LOGGER = logging.getLogger(__name__)

GROUP_KEY_MAP_PATH = f"0/{CLUSTER_GROUP_KEY_MANAGEMENT}/{ATTR_GROUP_KEY_MAP}"
# GroupKeyMapStruct field name -> TLV tag.
GROUP_KEY_MAP_TAGS = {"groupId": 1, "groupKeySetID": 2}
GROUP_TABLE_PATH = f"0/{CLUSTER_GROUP_KEY_MANAGEMENT}/{ATTR_GROUP_TABLE}"
# Key set 0 is the Identity Protection Key (IPK). It must never be removed (the
# device rejects it anyway, and it is required for CASE).
IPK_KEY_SET_ID = 0


def _group_key_map_has(
    existing: list[Any] | None, group_id: int, key_set_id: int
) -> bool:
    """True if the GroupKeyMap contains the group_id -> key_set_id mapping."""
    for entry in existing or []:
        gid = struct_field(entry, "groupId", 1)
        ksid = struct_field(entry, "groupKeySetID", 2)
        if gid is None or ksid is None:
            continue
        if int(gid) == group_id and int(ksid) == key_set_id:
            return True
    return False


def merge_group_key_map(
    existing: list[Any] | None,
    group_id: int,
    key_set_id: int,
) -> list[dict[str, int]]:
    """Return the GroupKeyMap as logical entries with the mapping ensured present.

    Pure read-modify-write helper: preserves existing mappings, is idempotent (no
    duplicate for the same group_id), and returns plain ``{groupId, groupKeySetID}``
    dicts. Encoding (key format + fabricIndex) is handled by ``wire``.
    """
    result: list[dict[str, int]] = []
    found = False
    for entry in existing or []:
        gid = struct_field(entry, "groupId", 1)
        ksid = struct_field(entry, "groupKeySetID", 2)
        if gid is None or ksid is None:
            continue
        gid, ksid = int(gid), int(ksid)
        if gid == group_id:
            found = True
            ksid = key_set_id  # update to the desired key set
        result.append({"groupId": gid, "groupKeySetID": ksid})

    if not found:
        result.append({"groupId": group_id, "groupKeySetID": key_set_id})
    return result


def parse_group_key_map(existing: list[Any] | None) -> list[dict[str, int]]:
    """Normalize a GroupKeyMap readback to ``{groupId, groupKeySetID}`` dicts."""
    result: list[dict[str, int]] = []
    for entry in existing or []:
        gid = struct_field(entry, "groupId", 1)
        ksid = struct_field(entry, "groupKeySetID", 2)
        if gid is None or ksid is None:
            continue
        result.append({"groupId": int(gid), "groupKeySetID": int(ksid)})
    return result


def removable_key_sets(
    candidates: set[int] | list[int],
    remaining_map: list[dict[str, int]],
    owned: range | set[int] | None = None,
) -> list[int]:
    """Key sets from ``candidates`` that no remaining GroupKeyMap entry uses.

    A key set may be shared by several groups (GroupKeyMap is many-to-one), so a
    key set is only safe to remove once nothing references it. The IPK (0) is
    never removable. If ``owned`` is given, only key sets this integration
    allocated are eligible, so other tools' key material is left alone.
    """
    referenced = {e["groupKeySetID"] for e in remaining_map}
    return sorted(
        ks
        for ks in set(candidates)
        if ks != IPK_KEY_SET_ID
        and ks not in referenced
        and (owned is None or ks in owned)
    )


def is_resource_exhausted(err: BaseException) -> bool:
    """True if a device error is IM status RESOURCE_EXHAUSTED (0x89 / 137).

    Both server backends surface it differently (a status attribute, or only in
    the message, e.g. ``"Resource exhausted (code 137)"``), so check both.
    """
    for attr in ("status", "status_code", "code", "error_code"):
        val = getattr(err, attr, None)
        try:
            if val is not None and int(val) == IM_STATUS_RESOURCE_EXHAUSTED:
                return True
        except (TypeError, ValueError):
            continue
    text = str(err).lower()
    return (
        "resource exhausted" in text
        or "resource_exhausted" in text
        or "resourceexhausted" in text
        or "code 137" in text
        or "0x89" in text
    )


def _is_not_found(err: BaseException) -> bool:
    """True if a device error is IM status NOT_FOUND (0x8B / 139)."""
    val = getattr(err, "status", None)
    try:
        if val is not None and int(val) == IM_STATUS_NOT_FOUND:
            return True
    except (TypeError, ValueError):
        pass
    text = str(err).lower()
    return "not found" in text or "not_found" in text or "code 139" in text


def parse_key_set_indices(response: Any) -> list[int] | None:
    """Extract the key set ids from a ``KeySetReadAllIndicesResponse``.

    Accepts a chip response object (``groupKeySetIDs``), a JSON dict keyed by
    field name or TLV tag 0, or a bare list. Returns None if unparseable.
    """
    if isinstance(response, list):
        value: Any = response
    else:
        value = struct_field(response, "groupKeySetIDs", 0)
    if not isinstance(value, list):
        return None
    try:
        return [int(v) for v in value]
    except (TypeError, ValueError):
        return None


def _build_key_set_write_command(key_set_id: int, epoch_key: bytes) -> Any:
    """Build the chip KeySetWrite command (chip imported lazily; real env only)."""
    from chip.clusters import Objects as clusters
    from chip.clusters.Types import NullValue

    key_set = clusters.GroupKeyManagement.Structs.GroupKeySetStruct(
        groupKeySetID=key_set_id,
        groupKeySecurityPolicy=GROUP_KEY_SECURITY_POLICY_TRUST_FIRST,
        epochKey0=epoch_key,
        epochStartTime0=GROUP_EPOCH_START_TIME,
        epochKey1=NullValue,
        epochStartTime1=NullValue,
        epochKey2=NullValue,
        epochStartTime2=NullValue,
    )
    return clusters.GroupKeyManagement.Commands.KeySetWrite(groupKeySet=key_set)


def _build_key_set_remove_command(key_set_id: int) -> Any:
    """Build the chip KeySetRemove command (chip imported lazily)."""
    from chip.clusters import Objects as clusters

    return clusters.GroupKeyManagement.Commands.KeySetRemove(groupKeySetID=key_set_id)


def _build_key_set_read_all_indices_command() -> Any:
    """Build the chip KeySetReadAllIndices command (chip imported lazily)."""
    from chip.clusters import Objects as clusters

    return clusters.GroupKeyManagement.Commands.KeySetReadAllIndices()


def _build_remove_group_command(group_id: int) -> Any:
    """Build the chip Groups.RemoveGroup command (chip imported lazily)."""
    from chip.clusters import Objects as clusters

    return clusters.Groups.Commands.RemoveGroup(groupID=group_id)


async def _read_group_key_map(client: Any, node_id: int) -> list[dict[str, int]]:
    """Read and normalize the node's GroupKeyMap (accessing fabric only)."""
    return parse_group_key_map(
        unwrap_attr_list(
            await client.read_attribute(
                node_id=node_id, attribute_path=GROUP_KEY_MAP_PATH
            ),
            GROUP_KEY_MAP_PATH,
        )
    )


async def _read_key_set_indices(client: Any, node_id: int) -> list[int] | None:
    """Return the node's key set ids via ``KeySetReadAllIndices`` (None on error)."""
    try:
        response = await client.send_device_command(
            node_id=node_id,
            endpoint_id=0,
            command=_build_key_set_read_all_indices_command(),
        )
    except Exception as err:  # noqa: BLE001 - best-effort read
        _LOGGER.warning("KeySetReadAllIndices failed on node %s: %s", node_id, err)
        return None
    indices = parse_key_set_indices(response)
    if indices is None:
        _LOGGER.warning(
            "Could not parse KeySetReadAllIndices response from node %s: %r",
            node_id,
            response,
        )
    return indices


async def _write_group_key_map(
    client: Any, node_id: int, entries: list[dict[str, int]]
) -> bool:
    """Replace the node's GroupKeyMap with ``entries`` and verify the readback."""
    expected = {(e["groupId"], e["groupKeySetID"]) for e in entries}

    def _matches(readback: list[Any]) -> bool:
        return {
            (e["groupId"], e["groupKeySetID"]) for e in parse_group_key_map(readback)
        } == expected

    ok, _ = await write_fabric_scoped_list(
        client, node_id, GROUP_KEY_MAP_PATH, entries, GROUP_KEY_MAP_TAGS, _matches
    )
    return ok


async def _remove_key_sets(
    client: Any, node_id: int, key_set_ids: list[int]
) -> tuple[list[int], list[str]]:
    """``KeySetRemove`` each id (never the IPK). Returns (removed, errors)."""
    removed: list[int] = []
    errors: list[str] = []
    for ks in key_set_ids:
        if ks == IPK_KEY_SET_ID:
            continue
        try:
            await client.send_device_command(
                node_id=node_id,
                endpoint_id=0,
                command=_build_key_set_remove_command(ks),
            )
            removed.append(ks)
            _LOGGER.info("Removed group key set %s from node %s", ks, node_id)
        except Exception as err:  # noqa: BLE001 - per-keyset best effort
            if _is_not_found(err):
                # Already gone — the desired end state.
                removed.append(ks)
                continue
            _LOGGER.warning("KeySetRemove %s failed on node %s: %s", ks, node_id, err)
            errors.append(f"KeySetRemove {ks}: {err}")
    return removed, errors


@serialized(GROUP_KEY_MAP_PATH)
async def remove_group_key(
    hass: HomeAssistant,
    node_id: int,
    group_id: int,
    key_set_id: int | None = None,
) -> GroupOperationResult:
    """Undo :func:`provision_group_key` for one group on one node.

    Removes every GroupKeyMap entry for ``group_id`` and then ``KeySetRemove``s
    the key sets those entries (and ``key_set_id``, if given) pointed at — but
    only those no remaining GroupKeyMap entry still references, and never the
    IPK (key set 0). Without this, each removed/deleted group leaks a key set on
    the device until its few slots run out (RESOURCE_EXHAUSTED, issue #323).
    """
    if is_demo_mode(hass):
        return GroupOperationResult(success=True, message="Demo mode: key removed")

    client = get_client(hass)
    if not client:
        return GroupOperationResult(
            success=False,
            message="Matter client not available",
            error_code="client_unavailable",
        )

    try:
        current = await _read_group_key_map(client, node_id)
        remaining = [e for e in current if e["groupId"] != group_id]
        candidates = {e["groupKeySetID"] for e in current if e["groupId"] == group_id}
        if key_set_id is not None:
            candidates.add(key_set_id)

        if len(remaining) != len(current):
            _LOGGER.info(
                "remove_group_key: dropping GroupKeyMap entries for group %s on "
                "node %s",
                group_id,
                node_id,
            )
            if not await _write_group_key_map(client, node_id, remaining):
                _LOGGER.warning(
                    "remove_group_key: could not confirm GroupKeyMap update on "
                    "node %s; removing unreferenced key sets anyway",
                    node_id,
                )

        _removed, errors = await _remove_key_sets(
            client, node_id, removable_key_sets(candidates, remaining)
        )
    except Exception as err:
        _LOGGER.exception(
            "remove_group_key: failed for node %s group %s",
            node_id,
            group_id,
        )
        return GroupOperationResult(
            success=False,
            message=f"Group key removal failed: {err}",
            error_code="device_error",
        )

    if errors:
        return GroupOperationResult(
            success=False, message="; ".join(errors), error_code="device_error"
        )
    return GroupOperationResult(
        success=True,
        message=f"Removed group key for group {group_id} from node {node_id}",
    )


def live_group_key_sets(hass: HomeAssistant) -> dict[int, int]:
    """Map group_id -> key_set_id for every group in the (loaded) registry."""
    store = get_group_store(hass)
    return {r.group_id: r.key_set_id for r in store.list_groups()}


@serialized(GROUP_KEY_MAP_PATH)
async def cleanup_stale_group_keys(
    hass: HomeAssistant,
    node_id: int,
    live_groups: dict[int, int] | None = None,
) -> dict[str, Any]:
    """Garbage-collect group key material a node no longer needs.

    1. If ``live_groups`` (group_id -> key_set_id of the groups this integration
       manages) is given, drop GroupKeyMap entries for groups that no longer
       exist or that point at a key set other than the group's current one, and
       ``RemoveGroup`` those dead groups from every endpoint in the GroupTable.
    2. ``KeySetRemove`` every key set (except the IPK, 0) that no remaining
       GroupKeyMap entry references.

    Only key material in this integration's reserved key set block
    (GROUP_KEY_SET_OWNED_RANGE) is touched: GroupKeyMap entries and key sets created by
    other tools on the same fabric are always kept.

    Returns a summary dict (``success``, ``removed_groups``, ``removed_key_sets``,
    ``errors``). Only the accessing fabric is visible/affected.
    """
    summary: dict[str, Any] = {
        "node_id": node_id,
        "success": True,
        "removed_groups": [],
        "removed_key_sets": [],
        "errors": [],
    }
    if is_demo_mode(hass):
        return summary

    client = get_client(hass)
    if not client:
        summary["success"] = False
        summary["errors"].append("Matter client not available")
        return summary

    try:
        owned = GROUP_KEY_SET_OWNED_RANGE

        current = await _read_group_key_map(client, node_id)
        remaining = current
        if live_groups is not None:
            remaining = [
                e
                for e in current
                if e["groupKeySetID"] not in owned
                or live_groups.get(e["groupId"]) == e["groupKeySetID"]
            ]
            dead_groups = sorted(
                {e["groupId"] for e in current}
                - {e["groupId"] for e in remaining}
                - set(live_groups)
            )
            await _remove_dead_groups_from_table(
                client, node_id, set(dead_groups), summary
            )
            if len(remaining) != len(current):
                _LOGGER.info(
                    "cleanup_stale_group_keys: node %s GroupKeyMap %s -> %s",
                    node_id,
                    current,
                    remaining,
                )
                if not await _write_group_key_map(client, node_id, remaining):
                    _LOGGER.warning(
                        "cleanup_stale_group_keys: could not confirm GroupKeyMap "
                        "update on node %s",
                        node_id,
                    )
            summary["removed_groups"] = sorted(
                {e["groupId"] for e in current} - {e["groupId"] for e in remaining}
            )

        indices = await _read_key_set_indices(client, node_id)
        if indices is None:
            summary["success"] = False
            summary["errors"].append("Could not read key set indices")
            return summary

        removed, errors = await _remove_key_sets(
            client, node_id, removable_key_sets(indices, remaining, owned)
        )
        summary["removed_key_sets"] = removed
        summary["errors"].extend(errors)
    except Exception as err:
        _LOGGER.exception(
            "cleanup_stale_group_keys: failed for node %s",
            node_id,
        )
        summary["errors"].append(str(err))

    summary["success"] = not summary["errors"]
    return summary


async def _remove_dead_groups_from_table(
    client: Any, node_id: int, dead_groups: set[int], summary: dict[str, Any]
) -> None:
    """Best-effort ``RemoveGroup`` of dead groups on the endpoints holding them."""
    if not dead_groups:
        return
    try:
        table = unwrap_attr_list(
            await client.read_attribute(
                node_id=node_id, attribute_path=GROUP_TABLE_PATH
            ),
            GROUP_TABLE_PATH,
        )
    except Exception as err:  # noqa: BLE001 - optional step
        _LOGGER.debug("GroupTable read failed on node %s: %s", node_id, err)
        return
    for entry in table:
        gid = struct_field(entry, "groupId", 1)
        endpoints = struct_field(entry, "endpoints", 2) or []
        if gid is None or int(gid) not in dead_groups:
            continue
        for ep in endpoints:
            try:
                await client.send_device_command(
                    node_id=node_id,
                    endpoint_id=int(ep),
                    command=_build_remove_group_command(int(gid)),
                )
            except Exception as err:  # noqa: BLE001 - best effort
                _LOGGER.warning(
                    "RemoveGroup %s on node %s ep %s failed: %s",
                    gid,
                    node_id,
                    ep,
                    err,
                )


async def _key_set_write(
    hass: HomeAssistant,
    client: Any,
    node_id: int,
    key_set_id: int,
    epoch_key: bytes,
) -> None:
    """``KeySetWrite``, self-healing once on RESOURCE_EXHAUSTED.

    KeySetWrite with an id the node already holds overwrites that key set in
    place (no new slot), and every group keeps a stable id in the registry, so
    re-adding a member reuses its existing slot. A *new* id needs a free slot;
    when the device has none (typically leaked key sets of deleted groups,
    issue #323) we garbage-collect stale key material and retry once.
    """
    command = _build_key_set_write_command(key_set_id, epoch_key)
    try:
        await client.send_device_command(
            node_id=node_id, endpoint_id=0, command=command
        )
        return
    except Exception as err:
        if not is_resource_exhausted(err):
            raise
        _LOGGER.warning(
            "KeySetWrite %s on node %s: RESOURCE_EXHAUSTED; cleaning up stale "
            "group keys and retrying",
            key_set_id,
            node_id,
        )

    store = get_group_store(hass)
    await store.async_load()
    summary = await cleanup_stale_group_keys(hass, node_id, live_group_key_sets(hass))
    _LOGGER.info("KeySetWrite retry after cleanup on node %s: %s", node_id, summary)
    await client.send_device_command(
        node_id=node_id,
        endpoint_id=0,
        command=_build_key_set_write_command(key_set_id, epoch_key),
    )


async def provision_group_key(
    hass: HomeAssistant,
    node_id: int,
    group_id: int,
    key_set_id: int,
    epoch_key_hex: str,
) -> GroupOperationResult:
    """Provision a node with the group's key set and GroupId->KeySet mapping.

    Steps (both on the root endpoint, cluster 0x003F):
      1. ``KeySetWrite`` the epoch key under ``key_set_id``.
      2. read-modify-write ``GroupKeyMap`` to map ``group_id -> key_set_id``.
    """
    if is_demo_mode(hass):
        _LOGGER.debug(
            "provision_group_key: demo mode, skipping device writes (node %s group %s)",
            node_id,
            group_id,
        )
        return GroupOperationResult(success=True, message="Demo mode: group key set")

    client = get_client(hass)
    if not client:
        return GroupOperationResult(
            success=False,
            message="Matter client not available",
            error_code="client_unavailable",
        )

    try:
        epoch_key = bytes.fromhex(epoch_key_hex)
    except ValueError:
        return GroupOperationResult(
            success=False,
            message="Stored epoch key is not valid hex",
            error_code="invalid_key",
        )

    try:
        # 1. Write the group key set.
        _LOGGER.info(
            "provision_group_key: KeySetWrite node %s key_set_id %s",
            node_id,
            key_set_id,
        )
        await _key_set_write(hass, client, node_id, key_set_id, epoch_key)

        # 2. Map the group id to the key set in GroupKeyMap (read-modify-write).
        # Locked here, not around the whole function: step 1 may run
        # cleanup_stale_group_keys, which takes the same lock.
        async with attribute_lock(node_id, GROUP_KEY_MAP_PATH):
            existing = unwrap_attr_list(
                await client.read_attribute(
                    node_id=node_id, attribute_path=GROUP_KEY_MAP_PATH
                ),
                GROUP_KEY_MAP_PATH,
            )
            entries = merge_group_key_map(existing, group_id, key_set_id)
            ok, last_readback = await write_fabric_scoped_list(
                client,
                node_id,
                GROUP_KEY_MAP_PATH,
                entries,
                GROUP_KEY_MAP_TAGS,
                lambda rb: _group_key_map_has(rb, group_id, key_set_id),
            )
        if ok:
            return GroupOperationResult(
                success=True,
                message=f"Provisioned group key for group {group_id} on node {node_id}",
            )

        # Could not confirm via readback. The write itself did not error and the
        # matter-server cache can lag indefinitely, so proceed optimistically (as
        # the original non-verifying code did) rather than aborting the whole
        # groupcast flow — verification is best-effort, not a gate.
        _LOGGER.warning(
            "provision_group_key: could not confirm GroupKeyMap on node %s for "
            "group %s -> keyset %s; readback=%s. Proceeding; AddGroup will surface "
            "a real rejection if the key is absent.",
            node_id,
            group_id,
            key_set_id,
            last_readback,
        )
        return GroupOperationResult(
            success=True,
            message=(
                f"Provisioned group key for group {group_id} on node {node_id} "
                "(write not confirmed via readback)"
            ),
        )
    except Exception as err:
        _LOGGER.exception(
            "provision_group_key: failed for node %s group %s",
            node_id,
            group_id,
        )
        return GroupOperationResult(
            success=False,
            message=f"Group key provisioning failed: {err}",
            error_code="device_error",
        )
