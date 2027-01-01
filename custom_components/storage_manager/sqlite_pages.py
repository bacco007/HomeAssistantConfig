"""Read rows straight from the pages of an SQLite file, without SQLite.

SQLite finds a row through the pages above it. When one of those is broken, or
the end of the file is missing, it refuses rows whose own pages are fine. Here
every page of the file that holds table rows is looked at on its own, as the
file format describes it (https://www.sqlite.org/fileformat2.html). What does
not add up is skipped: a cell outside its page, a record whose parts do not
have the length it says.

A page does not say which table it belongs to; the caller recognizes its rows.
"""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path
import struct
import threading
from typing import Any

LEAF = 0x0D  # a page with the rows of a table
FILE_HEADER = 100  # in front of the first page
DEFAULT_PAGE = 4096
PAGES_AT_ONCE = 256
_INT_SIZE = {1: 1, 2: 2, 3: 3, 4: 4, 5: 6, 6: 8}

type Row = tuple[int, list[Any]]


def page_size(path: Path) -> tuple[int, int]:
    """Size of a page and the bytes reserved at its end; the default when the header is gone."""
    with path.open("rb") as handle:
        head = handle.read(FILE_HEADER)
    if len(head) < FILE_HEADER or not head.startswith(b"SQLite format 3"):
        return DEFAULT_PAGE, 0
    size = int.from_bytes(head[16:18])
    size = 65536 if size == 1 else size
    if size < 512 or size & (size - 1):
        return DEFAULT_PAGE, 0
    return size, head[20]


def _varint(page: bytes, at: int) -> tuple[int, int]:
    value = 0
    for n in range(8):
        byte = page[at + n]
        value = (value << 7) | (byte & 0x7F)
        if byte < 0x80:
            return value, at + n + 1
    value = (value << 8) | page[at + 8]
    return value - (1 << 64) if value >> 63 else value, at + 9


def _record(page: bytes, at: int, end: int) -> list[Any] | None:
    """The columns of a record, or None when its parts do not fill it exactly."""
    header, pos = _varint(page, at)
    data = at + header
    if not at < data <= end:
        return None
    kinds = []
    while pos < data:
        kind, pos = _varint(page, pos)
        kinds.append(kind)
    if pos != data:
        return None
    out: list[Any] = []
    for kind in kinds:
        if kind == 0:
            out.append(None)
            continue
        if kind in (8, 9):
            out.append(kind - 8)
            continue
        if kind in (10, 11) or kind < 0:
            return None
        size = 8 if kind == 7 else _INT_SIZE.get(kind) or (kind - 12) // 2
        raw = page[data : data + size]
        data += size
        if data > end:
            return None
        if kind == 7:
            out.append(struct.unpack(">d", raw)[0])
        elif kind < 7:
            out.append(int.from_bytes(raw, signed=True))
        else:
            out.append(raw.decode("utf-8", "replace") if kind % 2 else raw)
    return out if data == end else None


def _page_rows(page: bytes, header: int, usable: int, first_only: bool) -> Iterator[Row]:
    """The rows of one page that are whole."""
    cells = int.from_bytes(page[header + 3 : header + 5])
    pointers = header + 8
    if pointers + 2 * cells > usable:
        return
    for n in range(cells):
        at = int.from_bytes(page[pointers + 2 * n : pointers + 2 * n + 2])
        if not pointers + 2 * cells <= at < usable:
            continue
        try:
            payload, pos = _varint(page, at)
            rowid, pos = _varint(page, pos)
            # a longer record goes on in other pages: none of the rows wanted here do
            row = _record(page, pos, pos + payload) if 0 < payload <= usable - pos else None
        except IndexError:
            continue
        if row is not None:
            yield rowid, row
            if first_only:
                return


def table_rows(
    path: Path, *, look: Any = None, stop: threading.Event | None = None
) -> Iterator[Row]:
    """``(row id, columns)`` of every whole row on every page with table rows.

    ``look``: called with the columns of a page's first whole row; the page is
    read on only when it says so. Reading everything takes a while.
    """
    size, reserved = page_size(path)
    usable = size - reserved
    with path.open("rb") as handle:
        number = 0
        while chunk := handle.read(size * PAGES_AT_ONCE):
            if stop is not None and stop.is_set():
                return
            for start in range(0, len(chunk) - size + 1, size):
                header = 0 if number else FILE_HEADER
                number += 1
                if chunk[start + header] != LEAF:
                    continue
                page = chunk[start : start + size]
                if look is not None:
                    first = next(_page_rows(page, header, usable, True), None)
                    if first is None or not look(first[1]):
                        continue
                yield from _page_rows(page, header, usable, False)
