# Copyright 2026 UniFi Insights contributors
"""
Availability policy of Network devices: essential or optional (ADR-019).

An optional device is one the user expects to be offline at times. The policy
changes how the dashboard cards read an offline device, never the device, its
entities or its registry rows. It is stored in the entry options as the
optional devices of each site; a device that is not listed is essential. The
options flow, setup and the snapshot builders all use these functions, so the
rules have one home. The module does no I/O.
"""

from __future__ import annotations

from collections.abc import Mapping
from types import MappingProxyType
from typing import TYPE_CHECKING, Any

from .const import (
    AVAILABILITY_ESSENTIAL,
    AVAILABILITY_OPTIONAL,
    CONF_OPTIONAL_DEVICES,
    AvailabilityPolicy,
)
from .data_transforms import site_device_facts, site_network_facts, site_section

if TYPE_CHECKING:
    from collections.abc import Iterable
    from collections.abc import Set as AbstractSet

    from .data_transforms import NetworkDeviceFacts


def optional_devices_from_options(
    options: Mapping[str, Any],
) -> Mapping[str, frozenset[str]]:
    """
    Return the optional device ids of each site from the entry options.

    A malformed value is ignored rather than raised, and a site without a
    valid id is left out. The result is read-only.
    """
    stored = options.get(CONF_OPTIONAL_DEVICES)
    if not isinstance(stored, Mapping):
        return MappingProxyType({})
    by_site = {
        site_id: frozenset(
            device_id
            for device_id in device_ids
            if isinstance(device_id, str) and device_id
        )
        for site_id, device_ids in stored.items()
        if isinstance(device_ids, (list, tuple, set, frozenset))
    }
    return MappingProxyType({site: ids for site, ids in by_site.items() if ids})


def device_availability_policy(
    facts: NetworkDeviceFacts, device_id: str, optional_ids: AbstractSet[str]
) -> AvailabilityPolicy:
    """
    Return one device's policy.

    A gateway is always essential, even when the stored options list it: a
    site can have more than one, and each carries the site's traffic.
    """
    if facts.kind != "gateway" and device_id in optional_ids:
        return AVAILABILITY_OPTIONAL
    return AVAILABILITY_ESSENTIAL


def eligible_optional_devices(
    data: Mapping[str, Any], site_id: str
) -> dict[str, dict[str, Any]]:
    """Return the records of one site's devices that can be optional, by id."""
    site_facts = site_network_facts(data, site_id)
    return {
        device_id: device
        for device_id, device in (site_section(data, "devices", site_id) or {}).items()
        if site_device_facts(site_facts, device_id, device).kind != "gateway"
    }


def prune_optional_devices(
    stored: Mapping[str, AbstractSet[str]],
    selected: Mapping[str, AbstractSet[str]],
    fresh_sites: Mapping[str, AbstractSet[str]],
    retained: Mapping[str, AbstractSet[str]] | None = None,
) -> dict[str, list[str]]:
    """
    Merge a selection into the stored policy and drop ids that went stale.

    ``fresh_sites`` holds the eligible device ids of each site whose device
    data is current. Those sites keep the selected eligible ids, which drops
    gateways, plus any stored id the device inventory still ``retained``
    without it being offered: one poll leaving a device out does not retire
    it. Any other site keeps its stored ids: missing data does not mean its
    devices are gone.
    """
    retained = retained or {}
    merged = {
        **{site: ids for site, ids in stored.items() if site not in fresh_sites},
        **{
            site: (selected.get(site, frozenset()) & eligible)
            | (set(stored.get(site, ())) & (retained.get(site, frozenset()) - eligible))
            for site, eligible in fresh_sites.items()
        },
    }
    return serialize_optional_devices(merged) or {}


def serialize_optional_devices(
    devices: Mapping[str, Iterable[str]],
) -> dict[str, list[str]] | None:
    """Return the option value for a policy, or None when nothing is optional."""
    serialized = {site: sorted(set(ids)) for site, ids in sorted(devices.items())}
    return {site: ids for site, ids in serialized.items() if ids} or None
