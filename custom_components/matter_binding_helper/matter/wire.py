"""Wire-format helpers for fabric-scoped Matter list-of-struct attributes.

matter.js and python-matter-server disagree on the JSON shape of fabric-scoped
list-of-struct attribute writes (GroupKeyMap, Binding):

- python-matter-server (chip) accepts camelCase field names and coerces a 0
  ``fabricIndex`` to the accessing fabric.
- matter.js requires numeric TLV tag keys and writes ``fabricIndex`` literally,
  so rs-matter rejects a 0 with CONSTRAINT_ERROR.

On top of that, matter-server serves attributes from a subscription cache that
lags a fresh fabric-scoped write.

These helpers own that mechanism so callers stay declarative: provide the
field→tag map and a verify predicate, and ``write_fabric_scoped_list`` resolves
the accessing fabric, writes camelCase, polls the readback, and retries with tag
keys on a miss. Everything here works against the ``MatterClientProtocol`` seam,
so it is unit-testable with a fake client.
"""

from __future__ import annotations

import asyncio
import logging
from collections.abc import Callable
from typing import Any

from ..const import ATTR_CURRENT_FABRIC_INDEX, CLUSTER_OPERATIONAL_CREDENTIALS

_LOGGER = logging.getLogger(__name__)

CURRENT_FABRIC_INDEX_PATH = (
    f"0/{CLUSTER_OPERATIONAL_CREDENTIALS}/{ATTR_CURRENT_FABRIC_INDEX}"
)
# The FabricIndex field carries TLV tag 254 on every fabric-scoped struct.
FABRIC_INDEX_TAG = 254
FABRIC_INDEX_NAME = "fabricIndex"


def unwrap_attr(value: Any, path: str) -> Any:
    """Unwrap a read_attribute result that may be ``{"<path>": value}``."""
    if isinstance(value, dict) and path in value:
        return value[path]
    return value


def unwrap_attr_list(value: Any, path: str) -> list[Any]:
    """Unwrap a read_attribute result to a bare list (empty if not a list)."""
    value = unwrap_attr(value, path)
    return value if isinstance(value, list) else []


async def current_fabric_index(client: Any, node_id: int) -> int:
    """Read the device's accessing fabric index (1-based; falls back to 1).

    Fabric-scoped writes must carry this index: chip coerces a 0, but matter.js
    writes it literally and the device rejects 0.
    """
    try:
        value = unwrap_attr(
            await client.read_attribute(
                node_id=node_id, attribute_path=CURRENT_FABRIC_INDEX_PATH
            ),
            CURRENT_FABRIC_INDEX_PATH,
        )
        index = int(value)
        if index >= 1:
            return index
    except (ValueError, TypeError, AttributeError) as err:
        _LOGGER.warning(
            "Could not read CurrentFabricIndex for node %s (%s); assuming 1",
            node_id,
            err,
        )
    return 1


def cached_fabric_index(client: Any, node_id: int) -> int | None:
    """The node's CurrentFabricIndex from the matter-server node cache, if any."""
    try:
        nodes = list(client.get_nodes())
    except Exception:  # noqa: BLE001 - cache is best effort
        return None
    for node in nodes:
        if getattr(node, "node_id", None) != node_id:
            continue
        node_data = getattr(node, "node_data", None)
        for attrs in (
            getattr(node, "attributes", None),
            getattr(node_data, "attributes", None),
        ):
            if isinstance(attrs, dict) and CURRENT_FABRIC_INDEX_PATH in attrs:
                try:
                    index = int(attrs[CURRENT_FABRIC_INDEX_PATH])
                except (TypeError, ValueError):
                    return None
                return index if index >= 1 else None
    return None


async def accessing_fabric_index(client: Any, node_id: int) -> int | None:
    """The accessing fabric index (node cache first, then a device read).

    Unlike :func:`current_fabric_index` this never guesses: ``None`` means
    unknown, so callers can skip fabric filtering rather than filter on 1.
    """
    index = cached_fabric_index(client, node_id)
    if index is not None:
        return index
    try:
        value = unwrap_attr(
            await client.read_attribute(
                node_id=node_id, attribute_path=CURRENT_FABRIC_INDEX_PATH
            ),
            CURRENT_FABRIC_INDEX_PATH,
        )
        index = int(value)
    except Exception:  # noqa: BLE001 - unknown fabric -> don't filter
        return None
    return index if index >= 1 else None


def is_other_fabric(entry: Any, fabric_index: int | None) -> bool:
    """True if a fabric-scoped struct belongs to a fabric other than ours.

    matter-server reads are not fabric-filtered, so fabric-scoped lists (ACL,
    Binding, ...) include other fabrics' entries. Entries without a usable
    fabric index, or an unknown accessing fabric, are never treated as foreign.
    """
    if fabric_index is None:
        return False
    value = struct_field(entry, FABRIC_INDEX_NAME, FABRIC_INDEX_TAG)
    if value is None and isinstance(entry, dict):
        value = entry.get("FabricIndex")
    try:
        index = int(value) if value is not None else 0
    except (TypeError, ValueError):
        return False
    return index != 0 and index != fabric_index


def _encode_fields(
    fields: dict[str, Any],
    tag_map: dict[str, int],
    tag_keys: bool,
    nullable_fields: frozenset[str] = frozenset(),
) -> dict[str, Any]:
    return {
        str(tag_map[name]) if tag_keys else name: value
        for name, value in fields.items()
        if value is not None or name in nullable_fields
    }


def encode_struct(
    fields: dict[str, Any],
    tag_map: dict[str, int],
    fabric_index: int,
    tag_keys: bool,
    nested_tag_maps: dict[str, dict[str, int]] | None = None,
    nullable_fields: frozenset[str] = frozenset(),
) -> dict[str, Any]:
    """Encode one struct as either camelCase or numeric TLV tag keys.

    ``fields`` is name→value; ``tag_map`` is name→tag. None values are dropped
    (optional fields), except for names in ``nullable_fields``: mandatory
    nullable fields (e.g. the ACL entry's ``targets``) must be sent as null, or
    the device cannot decode the struct and answers INVALID_ACTION.
    ``nested_tag_maps`` maps a field holding a list of structs (e.g. the ACL's
    ``targets``) to that struct's name→tag map, so its items use the same key
    style. The fabric index is always included (tag 254 / ``fabricIndex``).
    """
    nested_tag_maps = nested_tag_maps or {}
    result: dict[str, Any] = {}
    for name, value in fields.items():
        if value is None and name not in nullable_fields:
            continue
        if name in nested_tag_maps and isinstance(value, list):
            value = [
                _encode_fields(item, nested_tag_maps[name], tag_keys, nullable_fields)
                for item in value
            ]
        result[str(tag_map[name]) if tag_keys else name] = value
    fabric_key = str(FABRIC_INDEX_TAG) if tag_keys else FABRIC_INDEX_NAME
    result[fabric_key] = fabric_index
    return result


def struct_field(entry: Any, name: str, tag: int) -> Any:
    """Read a struct field from a readback entry, by name or numeric tag key."""
    if isinstance(entry, dict):
        for key in (name, str(tag), tag):
            if key in entry and entry[key] is not None:
                return entry[key]
    else:
        if hasattr(entry, name):
            val = getattr(entry, name)
            if val is not None:
                return val
    return None


def write_failure_statuses(result: Any) -> list[int]:
    """Non-zero statuses in a write_attribute answer (``Status``/``status``)."""
    statuses = []
    for item in result if isinstance(result, list) else []:
        status = None
        if isinstance(item, dict):
            status = item.get("Status", item.get("status"))
        else:
            status = getattr(item, "Status", getattr(item, "status", None))
        if isinstance(status, int) and status != 0:
            statuses.append(status)
    return statuses


async def write_fabric_scoped_list(
    client: Any,
    node_id: int,
    attribute_path: str,
    entries: list[dict[str, Any]],
    tag_map: dict[str, int],
    verify: Callable[[list[Any]], bool],
    *,
    read_entries: Callable[[], Any] | None = None,
    nested_tag_maps: dict[str, dict[str, int]] | None = None,
    nullable_fields: frozenset[str] = frozenset(),
    attempts: int = 5,
    delay: float = 1.5,
) -> tuple[bool, list[Any]]:
    """Write a fabric-scoped list-of-struct, verifying it landed.

    ``entries`` are logical name→value dicts (no fabricIndex — added here).
    Writes camelCase first, polls the readback against ``verify`` (cache lag),
    and retries with tag keys on a miss. Returns ``(ok, last_readback)``.

    ``read_entries`` overrides how the readback is fetched (e.g. via a parsed
    higher-level reader); it defaults to ``read_attribute`` on ``attribute_path``.
    ``verify`` runs on whatever ``read_entries`` returns.
    """

    async def _default_read() -> list[Any]:
        return unwrap_attr_list(
            await client.read_attribute(node_id=node_id, attribute_path=attribute_path),
            attribute_path,
        )

    read = read_entries or _default_read
    fabric_index = await current_fabric_index(client, node_id)
    last_readback: list[Any] = []
    for tag_keys in (False, True):
        payload = [
            encode_struct(
                e, tag_map, fabric_index, tag_keys, nested_tag_maps, nullable_fields
            )
            for e in entries
        ]
        write_result = await client.write_attribute(
            node_id=node_id, attribute_path=attribute_path, value=payload
        )
        failed = write_failure_statuses(write_result)
        if failed:
            _LOGGER.warning(
                "write_fabric_scoped_list: %s on node %s answered status %s (%s keys)",
                attribute_path,
                node_id,
                failed,
                "tag" if tag_keys else "name",
            )
        for _ in range(attempts):
            last_readback = await read()
            if verify(last_readback):
                if tag_keys:
                    _LOGGER.info(
                        "write_fabric_scoped_list: %s accepted with tag keys on node %s",
                        attribute_path,
                        node_id,
                    )
                return True, last_readback
            await asyncio.sleep(delay)
    return False, last_readback
