"""How Home Assistant itself can be reached: login without a password, the external address, proxies.

Read-only, and always looked at: no switch turns it off. What is open can be left out under the
key the rule of the same name had, so an exception made there still holds.
"""

from __future__ import annotations

from ipaddress import ip_address, ip_network
from typing import Any
from urllib.parse import urlsplit

from homeassistant.core import HomeAssistant

LOCAL_SUFFIXES = (".local", ".lan", ".home", ".internal", ".localdomain", ".home.arpa")


def http_facts(hass: HomeAssistant) -> dict[str, Any]:
    """What the running Home Assistant says about how it can be reached; a key is left out when
    it cannot be read, so its check is not shown. Only networks and the host are kept."""
    facts: dict[str, Any] = {"external_url": getattr(hass.config, "external_url", None)}
    proxies = getattr(getattr(hass, "http", None), "trusted_proxies", None)
    if proxies is not None:
        facts["trusted_proxies"] = [str(net) for net in proxies]
    providers = getattr(getattr(hass, "auth", None), "auth_providers", None)
    if providers is not None:
        trusted = [p for p in providers if getattr(p, "type", None) == "trusted_networks"]
        facts["trusted_networks"] = [
            str(net) for p in trusted for net in getattr(p, "trusted_networks", [])
        ]
        facts["bypass_login"] = any(
            (getattr(p, "config", None) or {}).get("allow_bypass_login") for p in trusted
        )
    return facts


def _too_wide(network: str) -> bool:
    """Whether a network reaches public addresses: all of them, a block bigger than any private
    range, or addresses that are routed on the internet. Private and carrier-grade ranges are the
    normal case and are not reported."""
    try:
        net = ip_network(network, strict=False)
    except ValueError:
        return False
    return net.prefixlen == 0 or (net.version == 4 and net.prefixlen < 8) or net.is_global


def open_networks(http: dict[str, Any]) -> list[str]:
    """The trusted_networks login: public networks, and the bypass of the login."""
    found = [net for net in http["trusted_networks"] if _too_wide(net)]
    return [*found, "allow_bypass_login"] if http.get("bypass_login") else found


def plain_url(http: dict[str, Any]) -> list[str]:
    """The host of an external URL that starts with http:// and lies outside the home network."""
    try:
        parts = urlsplit(str(http.get("external_url") or ""))
        host = (parts.hostname or "").lower()
    except ValueError:
        return []
    if parts.scheme != "http" or not host:
        return []
    try:
        address = ip_address(host)
    except ValueError:
        return [] if "." not in host or host.endswith(LOCAL_SUFFIXES) else [host]
    return [host] if address.is_global else []


def open_proxies(http: dict[str, Any]) -> list[str]:
    """trusted_proxies that trust a public network: any sender there may name any client address."""
    return [net for net in http["trusted_proxies"] if _too_wide(net)]


# The check, the fact it needs, and what it finds.
CHECKS = (
    ("http_trusted_networks", "trusted_networks", open_networks),
    ("http_external_url", "external_url", plain_url),
    ("http_proxies", "trusted_proxies", open_proxies),
)


def _prefix(check: str) -> str:
    return f"policy.{check}|{check}|"


def _exception(check: str, found: list[str], ignored: Any) -> str | None:
    """The key of an exception that covers everything found. One that covers less does not count:
    what came on top was never accepted."""
    for key in ignored.keys(_prefix(check)):
        if set(found) <= set(key.removeprefix(_prefix(check)).split(",")) and ignored.info(key):
            return key
    return None


def settle_exceptions(http: dict[str, Any], ignored: Any) -> None:
    """Older exceptions stood for a whole check. Each now names what was found, once."""
    for check, fact, look in CHECKS:
        if fact not in http or ignored.entry(older := _prefix(check)) is None:
            continue
        if found := look(http):
            ignored.take_over(older + ",".join(found), older)
        ignored.restore(older, None)


def http_checks(http: dict[str, Any], ignored: Any) -> list[dict[str, Any]]:
    """One row per check that could be read: open, left out by the person, or fine.

    The key names what was found, so an exception ends when something is added.
    """
    rows = []
    for check, fact, look in CHECKS:
        if fact not in http:
            continue
        found = look(http)
        held = _exception(check, found, ignored) if found else None
        key = held or _prefix(check) + ",".join(found)
        info = ignored.info(held) if held else None
        rows.append(
            {
                "kind": check,
                "name": check,
                "state": "left_out" if info else "unsafe" if found else "fine",
                "level": "mute" if info else "warn" if found else "ok",
                "set": bool(http[fact]),
                **({"found": found, "key": key, "ignore_info": info} if found else {}),
            }
        )
    return rows
