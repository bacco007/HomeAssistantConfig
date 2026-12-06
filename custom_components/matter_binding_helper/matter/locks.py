"""Per-(node, attribute) locks for read-modify-write of Matter list attributes.

Binding, ACL and GroupKeyMap are written as whole lists: a change reads the
list, edits it and writes it back. Two overlapping changes to the same list
(e.g. two bindings created on one source endpoint, or two ACL grants on one
target node) would otherwise both read the old list and the second write would
drop the first's entry. Each read-modify-write runs under the lock for its
``(node_id, attribute_path)``; different nodes/attributes don't contend.

Never take the same key twice in one call chain: ``asyncio.Lock`` isn't
reentrant.
"""

from __future__ import annotations

import asyncio
import functools
import inspect
import weakref
from collections.abc import Awaitable, Callable, Mapping
from typing import Any, ParamSpec, TypeVar

P = ParamSpec("P")
R = TypeVar("R")

# Locks live only while some coroutine holds or awaits them.
_locks: weakref.WeakValueDictionary[tuple[int, str], asyncio.Lock] = (
    weakref.WeakValueDictionary()
)


def attribute_lock(node_id: int, attribute_path: str) -> asyncio.Lock:
    """Return the lock serializing writes to ``attribute_path`` on ``node_id``."""
    key = (int(node_id), attribute_path)
    lock = _locks.get(key)
    if lock is None:
        lock = asyncio.Lock()
        _locks[key] = lock
    return lock


def serialized(
    attribute_path: str | Callable[[Mapping[str, Any]], str],
    node_arg: str = "node_id",
) -> Callable[[Callable[P, Awaitable[R]]], Callable[P, Awaitable[R]]]:
    """Run the decorated coroutine under :func:`attribute_lock`.

    The node comes from the ``node_arg`` argument; ``attribute_path`` is a
    path or a callable deriving it from the bound arguments.
    """

    def decorator(func: Callable[P, Awaitable[R]]) -> Callable[P, Awaitable[R]]:
        signature = inspect.signature(func)

        @functools.wraps(func)
        async def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            bound = signature.bind(*args, **kwargs).arguments
            path = attribute_path(bound) if callable(attribute_path) else attribute_path
            async with attribute_lock(bound[node_arg], path):
                return await func(*args, **kwargs)

        return wrapper

    return decorator
