"""Installed repositories of HACS or the Marketplace that are archived, and who still uses them.

An archived repository gets no more updates. That matters where something depends on it, so the
rule ``hacs_archived`` and the list of repositories both ask here who uses it. Only integrations
and cards have an answer; for anything else (themes, ...) the usage cannot be seen.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from typing import Any
from urllib.parse import unquote

from .cleanup import USAGE_RELATIONS
from .hygiene import finding_key

RULE = "hacs_archived"
CARD_FOLDERS = ("/hacsfiles/", "/local/community/")


def key_of(object_id: str) -> str:
    """The key in the ignore list; the same shape as that of every rule."""
    return finding_key({"rule_id": f"policy.{RULE}", "object_id": object_id})


def _integration_users(snapshot: Mapping[str, Any], domains: set[str]) -> dict[str, list[str]]:
    """Per domain the objects outside it that use an entity, device or entry, or call an action."""
    objects = {f"{o['object_type']}:{o['object_id']}": o for o in snapshot["objects"]}
    entry_domain = {
        o["object_id"]: o.get("domain")
        for o in objects.values()
        if o["object_type"] == "config_entry"
    }

    def domains_of(item: Mapping[str, Any]) -> set[str]:
        kind = item["object_type"]
        if kind == "config_entry":
            found = {item.get("domain")}
        elif kind == "device":
            found = {entry_domain.get(e) for e in item.get("config_entry_ids") or []}
        elif kind == "entity":
            found = {entry_domain.get(item.get("config_entry_id")) or item.get("platform")}
        else:
            found = set()
        return {domain for domain in found if domain}

    users: dict[str, dict[str, None]] = {domain: {} for domain in domains}

    def add(domain: str, source: str) -> None:
        # A group of the integration itself is no use from outside.
        if source in objects and domain not in domains_of(objects[source]):
            users[domain][source] = None

    for edge in snapshot.get("edges") or []:
        target = objects.get(edge["target"])
        if target is not None and edge["relation"] in USAGE_RELATIONS:
            for domain in domains_of(target) & domains:
                add(domain, edge["source"])
    for action, sources in (snapshot.get("action_calls") or {}).items():
        domain = action.partition(".")[0]
        if domain in domains:
            for source in sources:
                add(domain, source)
    return {domain: list(found) for domain, found in users.items()}


def _card_users(snapshot: Mapping[str, Any], full_name: str) -> list[str] | None:
    """The dashboards with a card from the folder of a repository; None when no card was looked up."""
    folder = full_name.rsplit("/", 1)[-1].lower()
    wanted = tuple(f"{base}{folder}/" for base in CARD_FOLDERS)
    dashboards = [
        o for o in snapshot["objects"] if o["object_type"] == "dashboard" and "card_sources" in o
    ]
    if not dashboards:
        return None
    return [
        f"dashboard:{item['object_id']}"
        for item in dashboards
        if any(
            unquote(str(card.get("source") or "")).lower().startswith(wanted)
            for card in item["card_sources"]
        )
    ]


def archived_items(
    snapshot: Mapping[str, Any], repositories: Iterable[Mapping[str, Any]]
) -> list[dict[str, Any]]:
    """Every archived repository with ``used_by`` (None when its usage cannot be seen).

    ``aliases`` are the ids the rule used before it looked at cards: the entries of the
    integration. A decision made on one of them still counts.
    """
    archived = [r for r in repositories if r.get("archived")]
    domains = {r["domain"] for r in archived if r.get("category") == "integration" and r["domain"]}
    users = _integration_users(snapshot, domains) if domains else {}
    items = []
    # What is installed but neither loaded nor set up is not in use, whatever still names its actions.
    idle = {
        c["domain"]
        for c in (snapshot.get("meta") or {}).get("custom_installed") or []
        if not c["loaded"]
    } - {
        o.get("domain")
        for o in snapshot["objects"]
        if o["object_type"] == "config_entry" and o.get("status") != "ignored"
    }
    for repository in archived:
        domain = repository.get("domain") if repository["category"] == "integration" else None
        if domain:
            used_by: list[str] | None = [] if domain in idle else users[domain]
        elif repository["category"] == "plugin":
            used_by = _card_users(snapshot, repository["full_name"])
        else:
            used_by = None
        items.append(
            {
                "object_type": "integration" if domain else "repository",
                "object_id": domain or repository["id"],
                "name": repository["name"],
                "repository": repository["full_name"],
                "repository_id": repository["id"],
                "category": repository["category"],
                "used_by": used_by,
                "aliases": [
                    o["object_id"]
                    for o in snapshot["objects"]
                    if domain and o["object_type"] == "config_entry" and o.get("domain") == domain
                ],
            }
        )
    return items


def mark(rows: list[dict[str, Any]], snapshot: Mapping[str, Any] | None, ignored: Any) -> None:
    """Tell the list of repositories what the rule says: ``used_by``, the key and the decision."""
    if snapshot is None:
        return
    found = {item["repository_id"]: item for item in archived_items(snapshot, rows)}
    for row in rows:
        item = found.get(row["id"])
        if item is None:
            continue
        keys = [key_of(i) for i in (item["object_id"], *item["aliases"])]
        key = next((k for k in keys if ignored.is_ignored(k)), keys[0])
        row.update(used_by=item["used_by"], known_key=key, known=ignored.info(key))
