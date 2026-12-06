"""Access Control List (ACL) operations for Matter devices."""

from __future__ import annotations

import asyncio
import logging
from collections.abc import Callable
from dataclasses import replace
from typing import TYPE_CHECKING, Any

from homeassistant.core import HomeAssistant

from ..const import (
    ACL_AUTH_MODE_CASE,
    ACL_AUTH_MODE_GROUP,
    ACL_PRIVILEGE_ADMINISTER,
    ACL_PRIVILEGE_OPERATE,
    ACL_VERIFY_INTERVAL,
    ACL_VERIFY_TIMEOUT,
    ATTR_ACL,
    CLUSTER_ACCESS_CONTROL,
    EVENT_ACL_PROGRESS,
)
from .client import get_client
from .demo import get_demo_acl, is_demo_mode, set_demo_acl
from .locks import serialized
from .models import (
    ACLEntry,
    ACLProvisioningResult,
    ACLTarget,
    OperationErrorType,
)
from .utils import (
    check_node_available,
    format_cluster,
    get_cluster_privilege,
    get_user_friendly_error,
    parse_error_type,
)
from .wire import (
    accessing_fabric_index,
    is_other_fabric,
    struct_field,
    unwrap_attr,
    unwrap_attr_list,
    write_fabric_scoped_list,
)

if TYPE_CHECKING:
    from matter_server.client import MatterClient

_LOGGER = logging.getLogger(__name__)

# Every ACL read-modify-write on a node is serialized (see locks.py).
ACL_PATH = f"0/{CLUSTER_ACCESS_CONTROL}/{ATTR_ACL}"


def _get_acl_from_node_cache(client: MatterClient, node_id: int) -> list | None:
    """Try to get ACL from the node's cached endpoint 0 data.

    Returns None if ACL is not found in the cache.
    Returns empty list if the ACL attribute exists but is empty.
    """
    try:
        for node in client.get_nodes():
            if node.node_id != node_id:
                continue

            # ACL is always on endpoint 0
            endpoints = getattr(node, "endpoints", None)
            if not endpoints:
                _LOGGER.debug(
                    "_get_acl_from_node_cache: Node %s has no endpoints", node_id
                )
                return None

            endpoint = endpoints.get(0)
            if not endpoint:
                _LOGGER.debug(
                    "_get_acl_from_node_cache: Node %s has no endpoint 0", node_id
                )
                return None

            # Method 1: Try get_cluster() to get the AccessControl cluster
            if hasattr(endpoint, "get_cluster"):
                acl_cluster = endpoint.get_cluster(CLUSTER_ACCESS_CONTROL)
                _LOGGER.info(
                    "_get_acl_from_node_cache: Method 1 - get_cluster(%s) returned: %s (type=%s)",
                    CLUSTER_ACCESS_CONTROL,
                    acl_cluster,
                    type(acl_cluster).__name__ if acl_cluster else None,
                )
                if acl_cluster:
                    # Try to get the ACL attribute from the cluster
                    has_acl = hasattr(acl_cluster, "acl")
                    _LOGGER.info(
                        "_get_acl_from_node_cache: Method 1 - has .acl=%s",
                        has_acl,
                    )
                    if has_acl:
                        acl_value = acl_cluster.acl
                        _LOGGER.info(
                            "_get_acl_from_node_cache: Method 1 - cluster.acl type=%s, value=%s",
                            type(acl_value).__name__,
                            acl_value,
                        )
                        return acl_value
                    elif hasattr(acl_cluster, "get_attribute_value"):
                        acl_value = acl_cluster.get_attribute_value(ATTR_ACL)
                        _LOGGER.info(
                            "_get_acl_from_node_cache: Method 1 - get_attribute_value: %s",
                            acl_value,
                        )
                        return acl_value

            # Method 2: Try node.attributes dict directly
            node_attributes = getattr(node, "attributes", {})
            if node_attributes:
                attr_key = f"0/{CLUSTER_ACCESS_CONTROL}/{ATTR_ACL}"
                if attr_key in node_attributes:
                    acl_value = node_attributes[attr_key]
                    _LOGGER.debug(
                        "_get_acl_from_node_cache: Found via node.attributes[%s]: %s",
                        attr_key,
                        acl_value,
                    )
                    return acl_value

            # Method 3: Try node_data.attributes (raw Matter data)
            # Keys are strings in format "endpoint/cluster/attribute" e.g. "0/31/0"
            node_data = getattr(node, "node_data", None)
            if node_data:
                node_data_attrs = getattr(node_data, "attributes", {})
                if node_data_attrs:
                    # Direct key lookup: "0/31/0" (endpoint 0, cluster 31, attribute 0)
                    acl_key = f"0/{CLUSTER_ACCESS_CONTROL}/{ATTR_ACL}"
                    if acl_key in node_data_attrs:
                        value = node_data_attrs[acl_key]
                        _LOGGER.debug(
                            "_get_acl_from_node_cache: Found via direct key[%s]: %s",
                            acl_key,
                            value,
                        )
                        return value

                    # Fallback: iterate and check for matching pattern
                    for key, value in node_data_attrs.items():
                        key_str = str(key)
                        # Check exact match or pattern match
                        if key_str == acl_key or (
                            key_str.startswith("0/")
                            and "/31/" in key_str
                            and key_str.endswith("/0")
                        ):
                            _LOGGER.debug(
                                "_get_acl_from_node_cache: Found via pattern key[%s]: %s",
                                key_str,
                                value,
                            )
                            return value

            return None

    except Exception as err:  # noqa: BLE001 - best-effort cache read; caller falls back
        _LOGGER.debug("_get_acl_from_node_cache: Error: %s", err)
        return None

    return None


async def get_acl(hass: HomeAssistant, node_id: int) -> list[ACLEntry]:
    """Get Access Control List entries for a node.

    ACL is always read from endpoint 0, cluster 0x001F (Access Control), attribute 0.
    """
    # Check for demo mode first
    if is_demo_mode(hass):
        _LOGGER.debug("Demo mode enabled, returning demo ACL for node %s", node_id)
        return get_demo_acl(node_id)

    client = get_client(hass)
    if not client:
        _LOGGER.warning("get_acl: Matter client not available")
        return []

    acl_entries: list[ACLEntry] = []
    result = None

    try:
        # First, try to get ACL from node cache
        result = _get_acl_from_node_cache(client, node_id)
        _LOGGER.info(
            "get_acl: _get_acl_from_node_cache returned type=%s, is_list=%s, len=%s",
            type(result).__name__,
            isinstance(result, list),
            len(result) if isinstance(result, list) else "N/A",
        )
        if result is not None:
            _LOGGER.debug(
                "get_acl: Found %d ACL entries in node cache for node %s",
                len(result) if isinstance(result, list) else 0,
                node_id,
            )
        else:
            # Fall back to reading via read_attribute API
            attribute_path = f"0/{CLUSTER_ACCESS_CONTROL}/{ATTR_ACL}"
            _LOGGER.debug(
                "get_acl: No cached ACL, trying read_attribute for node %s path %s",
                node_id,
                attribute_path,
            )

            result = unwrap_attr(
                await client.read_attribute(
                    node_id=node_id,
                    attribute_path=attribute_path,
                ),
                attribute_path,
            )

            _LOGGER.debug(
                "get_acl: read_attribute returned type=%s, value=%s",
                type(result).__name__,
                result,
            )

        if result and isinstance(result, list):
            # Reads aren't fabric-filtered: drop other fabrics' entries so they
            # are never rewritten into ours or mistaken for our admin entry.
            fabric_index = await accessing_fabric_index(client, node_id)
            for entry in result:
                if is_other_fabric(entry, fabric_index):
                    continue
                acl_entry = _parse_acl_entry(entry)
                if acl_entry:
                    acl_entries.append(acl_entry)

    except Exception:
        _LOGGER.exception(
            "Error reading ACL for node %s",
            node_id,
        )

    _LOGGER.debug(
        "get_acl: Returning %d ACL entries for node %s",
        len(acl_entries),
        node_id,
    )
    return acl_entries


def _parse_acl_entry(entry: Any) -> ACLEntry | None:
    """Parse an ACL entry from various formats."""

    def _get_value(obj: Any, *keys: Any, default: Any = None) -> Any:
        """Get value from dict or object attributes."""
        # Try dict access first
        if isinstance(obj, dict):
            for k in keys:
                if k in obj and obj[k] is not None:
                    return obj[k]
        else:
            # Try attribute access for struct objects
            for k in keys:
                if isinstance(k, str) and hasattr(obj, k):
                    val = getattr(obj, k, None)
                    if val is not None:
                        return val
        return default

    def _safe_int(val: Any) -> int | None:
        """Convert value to int, handling Nullable and other special types."""
        if val is None:
            return None
        # Check for Matter SDK Nullable type (has a Null attribute)
        if hasattr(val, "Null"):
            return None
        # Check for NullValue class name pattern
        if type(val).__name__ in ("Nullable", "NullValue"):
            return None
        try:
            return int(val)
        except (TypeError, ValueError):
            return None

    try:
        privilege = _get_value(entry, "1", 1, "privilege", "Privilege", default=0)
        auth_mode = _get_value(entry, "2", 2, "authMode", "AuthMode", default=0)
        subjects = _get_value(entry, "3", 3, "subjects", "Subjects", default=[])
        raw_targets = _get_value(entry, "4", 4, "targets", "Targets", default=[])
        fabric_index = _get_value(
            entry, "254", 254, "fabricIndex", "FabricIndex", default=0
        )

        # Parse targets if present (raw_targets may be Nullable, not a list)
        targets: list[ACLTarget] = []
        if raw_targets and isinstance(raw_targets, list):
            for t in raw_targets:
                cluster_val = _get_value(t, "0", 0, "cluster", "Cluster", default=None)
                endpoint_val = _get_value(
                    t, "1", 1, "endpoint", "Endpoint", default=None
                )
                device_type_val = _get_value(
                    t, "2", 2, "deviceType", "DeviceType", default=None
                )
                targets.append(
                    ACLTarget(
                        cluster=_safe_int(cluster_val),
                        endpoint=_safe_int(endpoint_val),
                        device_type=_safe_int(device_type_val),
                    )
                )

        # Convert subjects to native Python ints for JSON serialization
        subjects_list = []
        if isinstance(subjects, list):
            for s in subjects:
                subjects_list.append(int(s) if s is not None else None)

        return ACLEntry(
            privilege=int(privilege) if privilege is not None else 0,
            auth_mode=int(auth_mode) if auth_mode is not None else 0,
            subjects=subjects_list,
            targets=targets,
            fabric_index=int(fabric_index) if fabric_index is not None else 0,
        )

    except Exception as err:  # noqa: BLE001 - malformed device data; skip entry
        _LOGGER.debug("Error parsing ACL entry: %s", err)
        return None


def _acl_target(
    cluster: int | None, endpoint: int | None, device_type: int | None = None
) -> dict[str, Any]:
    """An ACL target carrying both key spellings the two servers expect.

    python-matter-server deserializes set_acl_entry into chip structs (camelCase
    ``deviceType``); matter.js reads snake_case ``device_type`` and, when it's
    absent, builds a bogus DeviceTypeId that collides with ``endpoint`` and the
    device rejects the write with CONSTRAINT_ERROR. Emitting both keys (each
    server ignores the one it doesn't know) satisfies both.
    """
    return {
        "cluster": cluster,
        "endpoint": endpoint,
        "deviceType": device_type,
        "device_type": device_type,
    }


def _acl_entry_dict(
    privilege: int,
    auth_mode: int,
    subjects: list[int] | None,
    targets: list[dict[str, Any]] | None,
) -> dict[str, Any]:
    """An ACL entry with both ``authMode`` (chip/python) and ``auth_mode``
    (matter.js) spellings; see :func:`_acl_target`."""
    return {
        "privilege": privilege,
        "authMode": auth_mode,
        "auth_mode": auth_mode,
        "subjects": subjects,
        "targets": targets,
        "fabricIndex": 0,  # Device sets this automatically
    }


def build_acl_entry_for_binding(
    source_node_id: int,
    target_endpoint_id: int,
    cluster_id: int | None,
) -> dict[str, Any]:
    """Build an ACL entry dict for a binding.

    Creates an ACL entry that allows the source node to operate
    on the target endpoint's cluster.

    Args:
        source_node_id: The node ID that needs access (source of binding)
        target_endpoint_id: The endpoint on the target device
        cluster_id: The cluster to grant access to

    Returns:
        Dict in Matter ACL entry format
    """
    privilege = get_cluster_privilege(cluster_id)

    return _acl_entry_dict(
        privilege,
        ACL_AUTH_MODE_CASE,  # Device-to-device communication
        [source_node_id],  # Only this node can use this entry
        [_acl_target(cluster_id, target_endpoint_id)],
    )


def acl_entry_exists(
    existing_entries: list[ACLEntry],
    source_node_id: int,
    target_endpoint_id: int | None,
    cluster_id: int | None,
) -> bool:
    """Check if an ACL entry already grants the required access.

    Checks for:
    1. Exact match (same subject, endpoint, cluster)
    2. Wildcard match (entry allows all endpoints or all clusters)

    Args:
        existing_entries: Current ACL entries on the target device
        source_node_id: The node that needs access
        target_endpoint_id: The endpoint to access (None = any)
        cluster_id: The cluster to access (None = any)

    Returns:
        True if sufficient access already exists
    """
    required_privilege = (
        get_cluster_privilege(cluster_id) if cluster_id else ACL_PRIVILEGE_OPERATE
    )

    for entry in existing_entries:
        # Check privilege level (must be >= required)
        if entry.privilege < required_privilege:
            continue

        # Check auth mode (CASE for device-to-device)
        if entry.auth_mode != ACL_AUTH_MODE_CASE:
            continue

        # Check if source node is allowed
        # Empty subjects = all nodes with this auth mode
        if entry.subjects and source_node_id not in entry.subjects:
            continue

        # Check targets
        if not entry.targets:
            # Empty targets = all endpoints and clusters
            return True

        for target in entry.targets:
            # Check endpoint match (None in target = any endpoint)
            endpoint_match = (
                target.endpoint is None or target.endpoint == target_endpoint_id
            )
            # Check cluster match (None in target = any cluster)
            cluster_match = target.cluster is None or target.cluster == cluster_id

            if endpoint_match and cluster_match:
                return True

    return False


def build_group_acl_entry(
    group_id: int,
    cluster_id: int | None,
    target_endpoint_id: int | None = None,
) -> dict[str, Any]:
    """Build a group-auth ACL entry for a groupcast binding.

    Groupcast traffic is authenticated by group key, so the receiving device must
    grant access to the *group* (authMode=Group, subject=group_id) — not to a
    specific source node as the unicast/CASE path does.

    Args:
        group_id: The group whose members may operate (the ACL subject)
        cluster_id: The cluster to grant access to
        target_endpoint_id: Endpoint to restrict to (None = all endpoints)
    """
    privilege = get_cluster_privilege(cluster_id)
    return _acl_entry_dict(
        privilege,
        ACL_AUTH_MODE_GROUP,
        [group_id],
        [_acl_target(cluster_id, target_endpoint_id)],
    )


def group_acl_entry_exists(
    existing_entries: list[ACLEntry],
    group_id: int,
    cluster_id: int | None,
    target_endpoint_id: int | None = None,
) -> bool:
    """Check if a group-auth ACL entry already grants the required access.

    Mirrors acl_entry_exists but for authMode=Group with the group id as subject.
    """
    required_privilege = (
        get_cluster_privilege(cluster_id) if cluster_id else ACL_PRIVILEGE_OPERATE
    )

    for entry in existing_entries:
        if entry.privilege < required_privilege:
            continue
        if entry.auth_mode != ACL_AUTH_MODE_GROUP:
            continue
        # Empty subjects = all groups with this auth mode
        if entry.subjects and group_id not in entry.subjects:
            continue
        if not entry.targets:
            return True
        for target in entry.targets:
            endpoint_match = (
                target.endpoint is None or target.endpoint == target_endpoint_id
            )
            cluster_match = target.cluster is None or target.cluster == cluster_id
            if endpoint_match and cluster_match:
                return True

    return False


def acl_entry_to_dict(entry: ACLEntry) -> dict[str, Any]:
    """Convert an ACLEntry to dict format for writing to device.

    Args:
        entry: The ACL entry to convert

    Returns:
        Dict in Matter ACL write format
    """
    targets = None
    if entry.targets:
        targets = [
            _acl_target(t.cluster, t.endpoint, t.device_type) for t in entry.targets
        ]

    return _acl_entry_dict(
        entry.privilege,
        entry.auth_mode,
        entry.subjects if entry.subjects else None,
        targets,
    )


# AccessControlEntryStruct / AccessControlTargetStruct TLV tags, for the generic
# write_attribute fallback below (fabricIndex, tag 254, is added by wire.py).
ACL_ENTRY_TAGS = {"privilege": 1, "authMode": 2, "subjects": 3, "targets": 4}
ACL_TARGET_TAGS = {"cluster": 0, "endpoint": 1, "deviceType": 2}
# Mandatory but nullable fields of both structs: they must be sent as null when
# empty, or rs-matter cannot decode the entry and answers INVALID_ACTION (0x80).
ACL_NULLABLE_FIELDS = frozenset(
    {"subjects", "targets", "cluster", "endpoint", "deviceType"}
)


def _entry_auth_mode(entry: dict[str, Any]) -> Any:
    return entry.get("authMode", entry.get("auth_mode"))


def _group_entries_naming_node(
    node_id: int, entries: list[dict[str, Any]]
) -> list[dict[str, Any]]:
    """Group-auth entries whose subject (a group id) equals ``node_id``.

    matterjs-server >= 1.6 strips every ``set_acl_entry`` subject equal to the
    target node's id as a "self-ACL", without looking at the auth mode. For a
    Group entry the subjects are group ids, so writing group N's entry to node N
    is silently dropped while the write still reports success.
    """
    return [
        entry
        for entry in entries
        if _entry_auth_mode(entry) == ACL_AUTH_MODE_GROUP
        and node_id in {int(s) for s in entry.get("subjects") or []}
    ]


def _acl_contains_group_entries(
    readback: list[Any],
    wanted: list[dict[str, Any]],
    fabric_index: int | None = None,
) -> bool:
    """True if every wanted Group entry's subjects are in one of our fabric's
    Group readback entries (reads are not fabric-filtered)."""
    present: list[set[int]] = []
    for entry in readback:
        if is_other_fabric(entry, fabric_index):
            continue
        auth_mode = struct_field(entry, "authMode", ACL_ENTRY_TAGS["authMode"])
        if auth_mode is None or int(auth_mode) != ACL_AUTH_MODE_GROUP:
            continue
        subjects = struct_field(entry, "subjects", ACL_ENTRY_TAGS["subjects"]) or []
        present.append({int(s) for s in subjects})
    return all(
        any({int(s) for s in w.get("subjects") or []} <= p for p in present)
        for w in wanted
    )


def _acl_write_fields(entry: dict[str, Any]) -> dict[str, Any]:
    """Logical name→value fields of an ACL entry for write_fabric_scoped_list."""
    targets = entry.get("targets")
    return {
        "privilege": entry.get("privilege"),
        "authMode": _entry_auth_mode(entry),
        "subjects": entry.get("subjects"),
        "targets": [
            {
                "cluster": t.get("cluster"),
                "endpoint": t.get("endpoint"),
                "deviceType": t.get("deviceType", t.get("device_type")),
            }
            for t in targets
        ]
        if targets
        else None,
    }


async def _ensure_group_entries_written(
    client: MatterClient,
    node_id: int,
    acl_entries: list[dict[str, Any]],
) -> bool:
    """Make sure Group entries hit by the matter.js self-ACL filter landed.

    Only acts when a Group entry names ``node_id`` as a subject. If the readback
    after ``set_acl_entry`` lacks it, rewrite the whole list with a generic
    ``write_attribute`` (which has no such filter) via the verified
    fabric-scoped write path. Returns False if the entry still isn't present.
    """
    wanted = _group_entries_naming_node(node_id, acl_entries)
    if not wanted:
        return True

    fabric_index = await accessing_fabric_index(client, node_id)
    readback = unwrap_attr_list(
        await client.read_attribute(node_id=node_id, attribute_path=ACL_PATH),
        ACL_PATH,
    )
    if _acl_contains_group_entries(readback, wanted, fabric_index):
        return True

    _LOGGER.warning(
        "write_acl: set_acl_entry dropped the group-auth entry whose group id "
        "equals node %s (matterjs-server self-ACL filter); rewriting the ACL "
        "with write_attribute",
        node_id,
    )
    ok, _ = await write_fabric_scoped_list(
        client,
        node_id,
        ACL_PATH,
        [_acl_write_fields(e) for e in acl_entries],
        ACL_ENTRY_TAGS,
        lambda entries: _acl_contains_group_entries(entries, wanted, fabric_index),
        nested_tag_maps={"targets": ACL_TARGET_TAGS},
        nullable_fields=ACL_NULLABLE_FIELDS,
    )
    return ok


async def write_acl(
    hass: HomeAssistant,
    node_id: int,
    acl_entries: list[dict[str, Any]],
) -> ACLProvisioningResult:
    """Write the complete ACL list to a device.

    ACL is always written to endpoint 0, cluster 0x001F, attribute 0.
    This REPLACES the entire ACL for the current fabric.

    IMPORTANT: The admin entry must be FIRST in the list to prevent lockout.

    Args:
        hass: Home Assistant instance
        node_id: Target node ID
        acl_entries: Complete list of ACL entries to write

    Returns:
        ACLProvisioningResult indicating success/failure
    """
    # SAFETY CHECK: Ensure we have at least one admin entry to prevent lockout
    has_admin = any(
        entry.get("privilege") == ACL_PRIVILEGE_ADMINISTER for entry in acl_entries
    )
    if not has_admin:
        _LOGGER.error(
            "write_acl: SAFETY BLOCK - Refusing to write ACL without admin entry "
            "to node %s. This would lock out Home Assistant.",
            node_id,
        )
        return ACLProvisioningResult(
            success=False,
            message="Safety block: Cannot write ACL without admin entry",
            error_type=OperationErrorType.INVALID_REQUEST,
        )

    # SAFETY CHECK: Ensure admin entry is first in the list
    if acl_entries and acl_entries[0].get("privilege") != ACL_PRIVILEGE_ADMINISTER:
        _LOGGER.warning(
            "write_acl: Admin entry is not first in the list for node %s. "
            "Reordering to prevent lockout.",
            node_id,
        )
        # Move admin entries to the front
        admin_entries = [
            e for e in acl_entries if e.get("privilege") == ACL_PRIVILEGE_ADMINISTER
        ]
        other_entries = [
            e for e in acl_entries if e.get("privilege") != ACL_PRIVILEGE_ADMINISTER
        ]
        acl_entries = admin_entries + other_entries

    # Handle demo mode
    if is_demo_mode(hass):
        _LOGGER.debug("Demo mode: write_acl for node %s", node_id)
        # Store in demo ACL entries
        demo_entries: list[ACLEntry] = []
        for entry in acl_entries:
            targets = []
            if entry.get("targets"):
                for t in entry["targets"]:
                    targets.append(
                        ACLTarget(
                            cluster=t.get("cluster"),
                            endpoint=t.get("endpoint"),
                            device_type=t.get("deviceType"),
                        )
                    )
            demo_entries.append(
                ACLEntry(
                    privilege=entry.get("privilege", ACL_PRIVILEGE_OPERATE),
                    auth_mode=entry.get("authMode", ACL_AUTH_MODE_CASE),
                    subjects=entry.get("subjects") or [],
                    targets=targets,
                    fabric_index=entry.get("fabricIndex", 1),
                )
            )
        set_demo_acl(node_id, demo_entries)
        return ACLProvisioningResult(
            success=True,
            message="Demo mode: ACL written",
            acl_entries_count=len(acl_entries),
        )

    client = get_client(hass)
    if not client:
        return ACLProvisioningResult(
            success=False,
            message="Matter client not available",
            error_type=OperationErrorType.DEVICE_UNAVAILABLE,
        )

    # Pre-check: Is the device available?
    is_available, unavail_msg = check_node_available(client, node_id)
    if not is_available:
        return ACLProvisioningResult(
            success=False,
            message=get_user_friendly_error(
                OperationErrorType.DEVICE_UNAVAILABLE, Exception(unavail_msg or "")
            ),
            error_type=OperationErrorType.DEVICE_UNAVAILABLE,
        )

    try:
        _LOGGER.info(
            "write_acl: Writing %d ACL entries to node %s",
            len(acl_entries),
            node_id,
        )

        # Log the entries being written for debugging
        for i, entry in enumerate(acl_entries):
            _LOGGER.debug("write_acl: Entry %d: %s", i, entry)

        # Use the dedicated SET_ACL_ENTRY API for ACL writes
        # This is more reliable than generic write_attribute
        result = await client.send_raw_command(
            "set_acl_entry",
            node_id=node_id,
            entry=acl_entries,
        )

        _LOGGER.info(
            "write_acl: set_acl_entry result: %s (type=%s)",
            result,
            type(result).__name__,
        )

        # Check the result for errors
        if result is not None:
            failed_entries = []
            if isinstance(result, list):
                for i, write_result in enumerate(result):
                    status = None
                    if isinstance(write_result, dict):
                        status = write_result.get("Status") or write_result.get(
                            "status"
                        )
                    elif hasattr(write_result, "Status"):
                        status = write_result.Status
                    elif hasattr(write_result, "status"):
                        status = write_result.status

                    if status is not None and status != 0:
                        failed_entries.append((i, status))
                        _LOGGER.error(
                            "write_acl: Entry %d failed with status %s", i, status
                        )

            if failed_entries:
                return ACLProvisioningResult(
                    success=False,
                    message=f"ACL write partially failed: {len(failed_entries)} entries rejected",
                    acl_entries_count=len(acl_entries) - len(failed_entries),
                    error_type=OperationErrorType.DEVICE_REJECTED,
                )

        if not await _ensure_group_entries_written(client, node_id, acl_entries):
            return ACLProvisioningResult(
                success=False,
                message=(
                    "ACL write did not persist the group-auth entry for a group "
                    f"whose id equals node {node_id}"
                ),
                error_type=OperationErrorType.DEVICE_REJECTED,
            )

        return ACLProvisioningResult(
            success=True,
            message=f"Successfully wrote {len(acl_entries)} ACL entries",
            acl_entries_count=len(acl_entries),
        )

    except Exception as err:
        _LOGGER.exception("Error writing ACL to node %s", node_id)
        error_type = parse_error_type(err)
        return ACLProvisioningResult(
            success=False,
            message=get_user_friendly_error(error_type, err),
            error_type=error_type,
        )


async def _verify_acl_write(
    hass: HomeAssistant,
    node_id: int,
    is_applied: Callable[[list[ACLEntry]], bool],
    operation: str,
) -> ACLProvisioningResult:
    """Poll the ACL until ``is_applied`` holds (read-after-write check).

    set_acl_entry can report success while the device silently keeps its old
    ACL, so a write is only reported as successful once the read-back shows it.
    """
    max_attempts = max(1, ACL_VERIFY_TIMEOUT // ACL_VERIFY_INTERVAL)
    entries: list[ACLEntry] = []
    for attempt in range(max_attempts):
        entries = await get_acl(hass, node_id)
        if is_applied(entries):
            return ACLProvisioningResult(
                success=True,
                message=f"{operation} verified on device ({len(entries)} entries)",
                acl_entries_count=len(entries),
            )
        if attempt < max_attempts - 1:
            await asyncio.sleep(ACL_VERIFY_INTERVAL)

    _LOGGER.error(
        "%s: VERIFICATION FAILED on node %s - change not found after %d seconds",
        operation,
        node_id,
        ACL_VERIFY_TIMEOUT,
    )
    return ACLProvisioningResult(
        success=False,
        message=f"{operation}: ACL write appeared to succeed but the change was "
        f"not found on device after {ACL_VERIFY_TIMEOUT}s. "
        "The device may have rejected it.",
        acl_entries_count=len(entries),
        error_type=OperationErrorType.DEVICE_REJECTED,
    )


@serialized(ACL_PATH)
async def add_acl_entry(
    hass: HomeAssistant,
    node_id: int,
    source_node_id: int,
    target_endpoint_id: int,
    cluster_id: int | None,
) -> ACLProvisioningResult:
    """Add an ACL entry to allow a source node to access a target endpoint/cluster.

    Reads the current ACL, checks if entry already exists, and appends if needed.
    Admin entries are kept first to prevent lockout during write.

    Args:
        hass: Home Assistant instance
        node_id: Target device node ID (receives the ACL entry)
        source_node_id: Source node ID that needs access
        target_endpoint_id: Endpoint to grant access to
        cluster_id: Cluster to grant access to

    Returns:
        ACLProvisioningResult indicating success/failure
    """
    try:
        # Get current ACL entries
        current_entries = await get_acl(hass, node_id)

        # Check if entry already exists
        if acl_entry_exists(
            current_entries, source_node_id, target_endpoint_id, cluster_id
        ):
            _LOGGER.info(
                "add_acl_entry: ACL entry already exists for node %s -> "
                "node %s ep %s cluster %s",
                source_node_id,
                node_id,
                target_endpoint_id,
                format_cluster(cluster_id),
            )
            return ACLProvisioningResult(
                success=True,
                message="ACL entry already exists",
                acl_entries_count=len(current_entries),
            )

        # Separate admin entries from others (admin entries must come first)
        admin_entries = [
            e for e in current_entries if e.privilege == ACL_PRIVILEGE_ADMINISTER
        ]
        other_entries = [
            e for e in current_entries if e.privilege != ACL_PRIVILEGE_ADMINISTER
        ]

        # Build the new ACL entry
        new_entry = build_acl_entry_for_binding(
            source_node_id=source_node_id,
            target_endpoint_id=target_endpoint_id,
            cluster_id=cluster_id,
        )

        # Convert existing entries back to dict format for write
        acl_list: list[dict[str, Any]] = []

        for entry in admin_entries:
            acl_list.append(acl_entry_to_dict(entry))

        for entry in other_entries:
            acl_list.append(acl_entry_to_dict(entry))

        # Append new entry
        acl_list.append(new_entry)

        _LOGGER.info(
            "add_acl_entry: Adding ACL entry for node %s -> node %s ep %s cluster %s",
            source_node_id,
            node_id,
            target_endpoint_id,
            format_cluster(cluster_id),
        )

        # Write the updated ACL
        write_result = await write_acl(hass, node_id, acl_list)

        if not write_result.success:
            return write_result

        # Read-after-write verification with polling
        max_attempts = ACL_VERIFY_TIMEOUT // ACL_VERIFY_INTERVAL

        _LOGGER.debug(
            "add_acl_entry: Verifying ACL entry was persisted for node %s (polling up to %ds)",
            node_id,
            ACL_VERIFY_TIMEOUT,
        )

        # Fire initial progress event
        hass.bus.async_fire(
            EVENT_ACL_PROGRESS,
            {
                "target_node_id": node_id,
                "source_node_id": source_node_id,
                "status": "verifying",
                "attempt": 0,
                "max_attempts": max_attempts,
                "timeout_seconds": ACL_VERIFY_TIMEOUT,
                "message": "Verifying ACL was saved to device...",
            },
        )

        verified_entries: list[ACLEntry] = []
        for attempt in range(max_attempts):
            verified_entries = await get_acl(hass, node_id)

            if acl_entry_exists(
                verified_entries, source_node_id, target_endpoint_id, cluster_id
            ):
                _LOGGER.info(
                    "add_acl_entry: Verified ACL entry persisted on node %s (%d total entries) after %d attempt(s)",
                    node_id,
                    len(verified_entries),
                    attempt + 1,
                )
                # Fire success event
                hass.bus.async_fire(
                    EVENT_ACL_PROGRESS,
                    {
                        "target_node_id": node_id,
                        "source_node_id": source_node_id,
                        "status": "success",
                        "attempt": attempt + 1,
                        "max_attempts": max_attempts,
                        "message": "ACL verified successfully",
                    },
                )
                return ACLProvisioningResult(
                    success=True,
                    message=f"Successfully added ACL entry ({len(verified_entries)} total)",
                    acl_entries_count=len(verified_entries),
                )

            # Entry not found yet, wait and retry
            if attempt < max_attempts - 1:
                elapsed = (attempt + 1) * ACL_VERIFY_INTERVAL
                remaining = ACL_VERIFY_TIMEOUT - elapsed
                _LOGGER.debug(
                    "add_acl_entry: ACL entry not found on attempt %d/%d for node %s, retrying in %ds...",
                    attempt + 1,
                    max_attempts,
                    node_id,
                    ACL_VERIFY_INTERVAL,
                )
                # Fire retry progress event
                hass.bus.async_fire(
                    EVENT_ACL_PROGRESS,
                    {
                        "target_node_id": node_id,
                        "source_node_id": source_node_id,
                        "status": "retrying",
                        "attempt": attempt + 1,
                        "max_attempts": max_attempts,
                        "elapsed_seconds": elapsed,
                        "remaining_seconds": remaining,
                        "message": f"Waiting for device to process ACL... ({remaining}s remaining)",
                    },
                )
                await asyncio.sleep(ACL_VERIFY_INTERVAL)

        # Exhausted all attempts
        _LOGGER.error(
            "add_acl_entry: VERIFICATION FAILED - ACL entry not found after %d seconds! "
            "source_node=%s, target_node=%s, endpoint=%s, cluster=%s. "
            "Device may have rejected the entry silently.",
            ACL_VERIFY_TIMEOUT,
            source_node_id,
            node_id,
            target_endpoint_id,
            format_cluster(cluster_id),
        )
        # Fire failure event
        hass.bus.async_fire(
            EVENT_ACL_PROGRESS,
            {
                "target_node_id": node_id,
                "source_node_id": source_node_id,
                "status": "failed",
                "attempt": max_attempts,
                "max_attempts": max_attempts,
                "message": f"ACL verification failed after {ACL_VERIFY_TIMEOUT}s",
            },
        )
        return ACLProvisioningResult(
            success=False,
            message=f"ACL write appeared to succeed but entry not found on device after {ACL_VERIFY_TIMEOUT}s. "
            "The device may have rejected the entry.",
            acl_entries_count=len(verified_entries),
            error_type=OperationErrorType.DEVICE_REJECTED,
        )

    except Exception as err:
        _LOGGER.exception("Error adding ACL entry")
        error_type = parse_error_type(err)
        return ACLProvisioningResult(
            success=False,
            message=get_user_friendly_error(error_type, err),
            error_type=error_type,
        )


def acl_entry_grants_node(entry: ACLEntry, node_id: int) -> bool:
    """Return True if ``entry`` explicitly names ``node_id`` as a CASE subject.

    Subjects are only node IDs for CASE entries. For Group entries they are
    group IDs, so group 5 must never be mistaken for node 5.
    """
    return (
        entry.auth_mode == ACL_AUTH_MODE_CASE
        and bool(entry.subjects)
        and node_id in entry.subjects
    )


def acl_entry_matches_removal(
    entry: ACLEntry,
    source_node_id: int,
    target_endpoint_id: int | None = None,
    cluster_id: int | None = None,
    wildcard_cluster_only: bool = False,
) -> bool:
    """Return True if ``remove_acl_entry`` should narrow ``entry``.

    Only CASE entries granting ``source_node_id`` are candidates; Group-auth
    entries whose subject happens to equal the node ID are left alone. With
    ``wildcard_cluster_only`` only any-cluster targets match (the grant a
    wildcard binding provisioned).
    """
    if not acl_entry_grants_node(entry, source_node_id):
        return False

    if not entry.targets:
        # Wildcard entry - only remove if subjects is exactly [source_node_id]
        return entry.subjects == [source_node_id]

    for target in entry.targets:
        endpoint_match = (
            target_endpoint_id is None or target.endpoint == target_endpoint_id
        )
        if wildcard_cluster_only:
            cluster_match = target.cluster is None
        else:
            cluster_match = cluster_id is None or target.cluster == cluster_id
        if endpoint_match and cluster_match:
            return True
    return False


def narrow_acl_entry(
    entry: ACLEntry,
    source_node_id: int,
    target_endpoint_id: int | None = None,
    cluster_id: int | None = None,
    wildcard_cluster_only: bool = False,
) -> list[ACLEntry]:
    """Revoke only ``source_node_id``'s matching access from ``entry``.

    Returns the entries that replace ``entry``: unchanged when it doesn't match;
    otherwise the other subjects keep every target and ``source_node_id`` keeps
    the targets that didn't match. An entry left without subjects or targets is
    dropped, so a sole-subject, sole-target entry disappears as before.
    """
    if not acl_entry_matches_removal(
        entry, source_node_id, target_endpoint_id, cluster_id, wildcard_cluster_only
    ):
        return [entry]
    if not entry.targets:
        return []  # whole-node grant held by source_node_id alone

    def _matches(target: ACLTarget) -> bool:
        if target_endpoint_id is not None and target.endpoint != target_endpoint_id:
            return False
        if wildcard_cluster_only:
            return target.cluster is None
        return cluster_id is None or target.cluster == cluster_id

    others = [s for s in entry.subjects if s != source_node_id]
    unmatched = [t for t in entry.targets if not _matches(t)]
    narrowed: list[ACLEntry] = []
    if others:
        narrowed.append(replace(entry, subjects=others))
    if unmatched:
        narrowed.append(replace(entry, subjects=[source_node_id], targets=unmatched))
    return narrowed


@serialized(ACL_PATH)
async def remove_acl_entry(
    hass: HomeAssistant,
    node_id: int,
    source_node_id: int,
    target_endpoint_id: int | None = None,
    cluster_id: int | None = None,
    wildcard_cluster_only: bool = False,
    still_required: list[tuple[int | None, int | None]] | None = None,
) -> ACLProvisioningResult:
    """Remove an ACL entry from a device.

    Finds and removes ACL entries matching the source node and target criteria.
    Admin entries are preserved first to prevent lockout.

    Args:
        hass: Home Assistant instance
        node_id: Target device node ID
        source_node_id: Source node ID to remove access for
        target_endpoint_id: Specific endpoint (None = match any)
        cluster_id: Specific cluster (None = match any)
        wildcard_cluster_only: Only remove targets that grant *any* cluster
            (``cluster`` unset), i.e. the entry a wildcard binding provisioned,
            leaving cluster-specific grants for other bindings in place.
        still_required: ``(endpoint, cluster)`` pairs ``source_node_id`` must
            keep access to (its other bindings to this node). If the removal
            would revoke any of them, the ACL is left unchanged.

    Returns:
        ACLProvisioningResult indicating success/failure
    """
    try:
        # Get current ACL entries
        current_entries = await get_acl(hass, node_id)

        # Filter out entries that match the criteria
        admin_entries: list[ACLEntry] = []
        kept_entries: list[ACLEntry] = []
        removed_count = 0

        for entry in current_entries:
            # Always keep admin entries
            if entry.privilege == ACL_PRIVILEGE_ADMINISTER:
                admin_entries.append(entry)
                continue

            narrowed = narrow_acl_entry(
                entry,
                source_node_id,
                target_endpoint_id,
                cluster_id,
                wildcard_cluster_only=wildcard_cluster_only,
            )

            if narrowed != [entry]:
                removed_count += 1
            kept_entries.extend(narrowed)

        if removed_count == 0:
            return ACLProvisioningResult(
                success=True,
                message="No matching ACL entry found to remove",
                acl_entries_count=len(current_entries),
            )

        # Never revoke access another binding of the source still relies on.
        for endpoint, cluster in still_required or []:
            if acl_entry_exists(
                current_entries, source_node_id, endpoint, cluster
            ) and not acl_entry_exists(kept_entries, source_node_id, endpoint, cluster):
                _LOGGER.info(
                    "remove_acl_entry: keeping ACL on node %s for source %s; "
                    "still required for ep %s %s",
                    node_id,
                    source_node_id,
                    endpoint,
                    format_cluster(cluster),
                )
                return ACLProvisioningResult(
                    success=True,
                    message="ACL entry still required by another binding",
                    acl_entries_count=len(current_entries),
                )

        # Build ACL list with admin first, then kept entries
        acl_list: list[dict[str, Any]] = []

        for entry in admin_entries:
            acl_list.append(acl_entry_to_dict(entry))

        for entry in kept_entries:
            acl_list.append(acl_entry_to_dict(entry))

        _LOGGER.info(
            "remove_acl_entry: Narrowing %d ACL entries on node %s for source %s",
            removed_count,
            node_id,
            source_node_id,
        )

        # Write the filtered ACL, then confirm the entries are really gone
        write_result = await write_acl(hass, node_id, acl_list)
        if not write_result.success:
            return write_result

        return await _verify_acl_write(
            hass,
            node_id,
            # Applied once no non-admin entry would still be narrowed.
            lambda entries: all(
                entry.privilege == ACL_PRIVILEGE_ADMINISTER
                or narrow_acl_entry(
                    entry,
                    source_node_id,
                    target_endpoint_id,
                    cluster_id,
                    wildcard_cluster_only=wildcard_cluster_only,
                )
                == [entry]
                for entry in entries
            ),
            "remove_acl_entry",
        )

    except Exception as err:
        _LOGGER.exception("Error removing ACL entry")
        error_type = parse_error_type(err)
        return ACLProvisioningResult(
            success=False,
            message=get_user_friendly_error(error_type, err),
            error_type=error_type,
        )


async def provision_acl_for_binding(
    hass: HomeAssistant,
    source_node_id: int,
    target_node_id: int,
    target_endpoint_id: int,
    cluster_id: int | None,
) -> ACLProvisioningResult:
    """Provision an ACL entry on the target device for a binding.

    This is the main entry point for ACL provisioning when creating bindings.
    Adds an ACL entry on the target device that allows the source device
    to operate on the specified endpoint/cluster.

    Args:
        hass: Home Assistant instance
        source_node_id: Node that will send commands (binding source)
        target_node_id: Node that will receive commands (binding target)
        target_endpoint_id: Endpoint on target node
        cluster_id: Cluster ID for the binding

    Returns:
        ACLProvisioningResult
    """
    _LOGGER.info(
        "provision_acl_for_binding: node %s -> node %s ep %s cluster %s",
        source_node_id,
        target_node_id,
        target_endpoint_id,
        format_cluster(cluster_id),
    )

    return await add_acl_entry(
        hass=hass,
        node_id=target_node_id,
        source_node_id=source_node_id,
        target_endpoint_id=target_endpoint_id,
        cluster_id=cluster_id,
    )


@serialized(ACL_PATH)
async def provision_group_acl(
    hass: HomeAssistant,
    node_id: int,
    group_id: int,
    cluster_id: int | None,
    target_endpoint_id: int | None = None,
) -> ACLProvisioningResult:
    """Provision a group-auth ACL entry on a groupcast target device.

    Adds an ACL entry granting the group (authMode=Group, subject=group_id)
    operate access to the cluster, so the device accepts groupcast commands.
    Idempotent: skips if an equivalent entry already exists. Admin entries are
    kept first to prevent lockout, mirroring add_acl_entry.
    """
    try:
        current_entries = await get_acl(hass, node_id)

        if group_acl_entry_exists(
            current_entries, group_id, cluster_id, target_endpoint_id
        ):
            _LOGGER.info(
                "provision_group_acl: group ACL already exists on node %s "
                "for group %s cluster %s",
                node_id,
                group_id,
                format_cluster(cluster_id),
            )
            return ACLProvisioningResult(
                success=True,
                message="Group ACL entry already exists",
                acl_entries_count=len(current_entries),
            )

        admin_entries = [
            e for e in current_entries if e.privilege == ACL_PRIVILEGE_ADMINISTER
        ]
        other_entries = [
            e for e in current_entries if e.privilege != ACL_PRIVILEGE_ADMINISTER
        ]

        acl_list: list[dict[str, Any]] = [acl_entry_to_dict(e) for e in admin_entries]
        acl_list.extend(acl_entry_to_dict(e) for e in other_entries)
        acl_list.append(build_group_acl_entry(group_id, cluster_id, target_endpoint_id))

        _LOGGER.info(
            "provision_group_acl: adding group ACL on node %s for group %s cluster %s",
            node_id,
            group_id,
            format_cluster(cluster_id),
        )

        write_result = await write_acl(hass, node_id, acl_list)
        if not write_result.success:
            return write_result

        return await _verify_acl_write(
            hass,
            node_id,
            lambda entries: group_acl_entry_exists(
                entries, group_id, cluster_id, target_endpoint_id
            ),
            "provision_group_acl",
        )

    except Exception as err:
        _LOGGER.exception("Error provisioning group ACL")
        error_type = parse_error_type(err)
        return ACLProvisioningResult(
            success=False,
            message=get_user_friendly_error(error_type, err),
            error_type=error_type,
        )


@serialized(ACL_PATH)
async def remove_group_acl(
    hass: HomeAssistant,
    node_id: int,
    group_id: int,
    cluster_id: int | None = None,
    wildcard_cluster_only: bool = False,
) -> ACLProvisioningResult:
    """Remove group-auth ACL entries for a group from a device.

    With ``wildcard_cluster_only`` only entries granting *any* cluster (the
    grant a wildcard groupcast binding provisioned) are removed. Admin entries
    are preserved first to prevent lockout.
    """
    try:
        current_entries = await get_acl(hass, node_id)

        admin_entries: list[ACLEntry] = []
        kept_entries: list[ACLEntry] = []
        removed = 0

        for entry in current_entries:
            if entry.privilege == ACL_PRIVILEGE_ADMINISTER:
                admin_entries.append(entry)
                continue
            is_group_match = (
                entry.auth_mode == ACL_AUTH_MODE_GROUP
                and entry.subjects
                and group_id in entry.subjects
            )
            if is_group_match and wildcard_cluster_only:
                is_group_match = not entry.targets or any(
                    t.cluster is None for t in entry.targets
                )
            elif is_group_match and cluster_id is not None:
                is_group_match = not entry.targets or any(
                    t.cluster is None or t.cluster == cluster_id for t in entry.targets
                )
            if is_group_match:
                removed += 1
            else:
                kept_entries.append(entry)

        if removed == 0:
            return ACLProvisioningResult(
                success=True,
                message="No matching group ACL entry found to remove",
                acl_entries_count=len(current_entries),
            )

        acl_list: list[dict[str, Any]] = [acl_entry_to_dict(e) for e in admin_entries]
        acl_list.extend(acl_entry_to_dict(e) for e in kept_entries)

        return await write_acl(hass, node_id, acl_list)

    except Exception as err:
        _LOGGER.exception("Error removing group ACL")
        error_type = parse_error_type(err)
        return ACLProvisioningResult(
            success=False,
            message=get_user_friendly_error(error_type, err),
            error_type=error_type,
        )


# Backwards compatibility aliases
_build_acl_entry_for_binding = build_acl_entry_for_binding
_acl_entry_exists = acl_entry_exists
_acl_entry_to_dict = acl_entry_to_dict
