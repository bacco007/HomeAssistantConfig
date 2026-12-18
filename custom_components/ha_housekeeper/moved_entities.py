"""An entity that is gone but whose device goes on under another integration: found by the device's address.

Names say little when a device moves to another integration (``sensor.eltako_gw1_01_82_0a_11_co2``
became ``sensor.eno_gw1_bedroom_carbon_dioxide``), its radio or network address stays. A wrong hint
is worse than none: the address has to belong to exactly one device, the entity has to come from
another integration, and exactly one has to measure or switch the same.
"""

from __future__ import annotations

import re
from collections import defaultdict
from collections.abc import Iterable, Mapping
from typing import Any, NamedTuple

# Four to eight bytes with one kind of separator (EnOcean, MAC, Zigbee), or 12 to 16 hex digits in a row.
ADDRESS = re.compile(
    r"(?<![0-9a-z])(?:[0-9a-f]{2}([-:_])(?:[0-9a-f]{2}\1){2,6}[0-9a-f]{2}"
    r"|(?:0x)?(?:[0-9a-f]{16}|[0-9a-f]{12}))(?![0-9a-z])"
)
WORDS = re.compile(r"[a-z0-9]+")
# Domains where the one entity of the device is meant even if the old ID says nothing behind the address.
SINGLE_DOMAINS = frozenset({"climate", "cover", "fan", "light", "lock", "switch", "valve"})
SAME_KIND = {"co2": "carbon_dioxide", "temp": "temperature", "hum": "humidity"}
# Words in an ID that name the way to the device, never what the entity is about.
NOISE = re.compile(r"gw\d*|gateway|zigbee2mqtt")


class _Id(NamedTuple):
    """An ID taken apart at the address of its device, the last one in it."""

    address: str
    # Addresses in front of it: those of the gateway.
    via: frozenset[str]
    before: frozenset[str]
    # What the entity is about, and the numbers (channel, endpoint) behind the address.
    words: frozenset[str]
    numbers: frozenset[str]


def _words(text: str) -> frozenset[str]:
    """Words of a name; abbreviations count as the full term."""
    return frozenset(
        part
        for word in WORDS.findall(text.lower())
        for part in SAME_KIND.get(word, word).split("_")
    )


def _read(text: str, domain: str, platform: str) -> _Id | None:
    """Take an ID apart; None without an address. The words of domain and integration say nothing."""
    text = text.lower()
    found = list(ADDRESS.finditer(text))
    if not found:
        return None
    *via, address = (re.sub(r"[-:_]", "", m.group()).removeprefix("0x") for m in found)
    plain = _words(platform) | {domain}

    def telling(part: str) -> frozenset[str]:
        return frozenset(w for w in _words(part) - plain if not NOISE.fullmatch(w))

    after = telling(text[found[-1].end() :])
    numbers = frozenset(w for w in after if w.isdigit())
    return _Id(address, frozenset(via), telling(text[: found[0].start()]), after - numbers, numbers)


class MovedEntities:
    """The registered entities by the address of their device."""

    def __init__(self, entries: Iterable[Any], existing: set[str]) -> None:
        self._by_address: dict[str, list[tuple[Any, _Id]]] = defaultdict(list)
        devices: dict[str, set[str]] = defaultdict(set)
        self._shared: set[str] = set()
        for entry in entries:
            if not entry.device_id:
                continue
            domain = entry.entity_id.partition(".")[0]
            read = _read(str(entry.unique_id), domain, entry.platform)
            if read is None:
                continue
            self._shared |= read.via
            devices[read.address].add(entry.device_id)
            if entry.disabled_by is None and entry.entity_id in existing:
                self._by_address[read.address].append((entry, read))
        self._shared |= {address for address, ids in devices.items() if len(ids) > 1}

    def successor(
        self, missing: str, unique_id: str | None = None, platform: str | None = None
    ) -> str | None:
        """The one entity that does now what ``missing`` did, or None.

        ``unique_id`` and ``platform`` are what the registry remembers of it, if it still does.
        """
        domain, _, name = missing.partition(".")
        found = set()
        for text in (name, unique_id or ""):
            old = _read(str(text), domain, platform or "")
            if old is None or old.address in self._shared:
                continue
            same = [
                (entry, new)
                for entry, new in self._by_address.get(old.address, [])
                if entry.entity_id.startswith(f"{domain}.")
                # The same integration still has the device: this entity is gone, not moved.
                and entry.platform != platform
            ]
            if hit := self._match(domain, old, same):
                found.add(hit)
        return found.pop() if len(found) == 1 else None

    def _match(self, domain: str, old: _Id, same: list[tuple[Any, _Id]]) -> str | None:
        same = [(entry, new) for entry, new in same if old.numbers <= new.numbers]
        if old.words:
            fits = [
                entry
                for entry, new in same
                if old.words
                == (new.words or _words(entry.device_class or entry.original_device_class or ""))
            ]
        else:
            # Nothing says what it was about: only the one entity of such a device can be meant,
            # and only if the words in front of the address name no more than the integration.
            fits = [
                entry
                for entry, _ in same
                if entry.entity_category is None and old.before <= _words(entry.platform)
            ]
            if domain not in SINGLE_DOMAINS:
                return None
        return fits[0].entity_id if len(fits) == 1 else None


def mark_moved(
    findings: Iterable[dict[str, Any]], moved: MovedEntities, deleted: Mapping[str, Any]
) -> None:
    """Name the successor in every finding about an entity that is gone; it is the only suggestion then."""
    for finding in findings:
        if not finding["rule_id"].endswith(
            (".missing_entity", ".missing_member", ".missing_tracker")
        ):
            continue
        evidence = finding["evidence"][0]
        if evidence.get("gone") == "renamed":
            continue
        missing = finding["affected_object"]
        old = deleted.get(missing)
        new_id = moved.successor(
            missing, getattr(old, "unique_id", None), getattr(old, "platform", None)
        )
        if new_id:
            evidence["moved_to"] = new_id
            finding["suggestions"] = [new_id]
