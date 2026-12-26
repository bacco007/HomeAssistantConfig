"""Recommendations: facts per entity, the advisor's rules, kinds, savings and writers."""

from __future__ import annotations

import logging
import time
from typing import TYPE_CHECKING, Any

from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import (
    entity_registry as er,
)
from homeassistant.helpers.recorder import get_instance
from homeassistant.util import dt as dt_util

from . import (
    advisor,
    health,
)
from .const import (
    TIER_DEFAULT,
    USAGE_MAX_AGE,
)
from .targets import (
    LOG_IDS_MAX,
)

if TYPE_CHECKING:
    from .coordinator import StorageCoordinator

_LOGGER = logging.getLogger(__name__)
INBOX_GROUP_MIN = 4  # from this many entities with the same rule, one inbox line


def build_inbox(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Recommendations, conflicts first; many of one kind become one line."""
    singles: list[dict[str, Any]] = []
    grouped: dict[str, list[dict[str, Any]]] = {}
    for row in rows:
        advice = row["advice"]
        if not advice or not advice.get("action"):
            continue
        item = {"entity_id": row["entity_id"], "name": row["name"], **advice}
        key = advice.get("group")
        if key and not advice.get("conflict"):
            grouped.setdefault(f"{key}:{advice['action']}", []).append(item)
        else:
            singles.append(item)
    for members in grouped.values():
        if len(members) < INBOX_GROUP_MIN:
            singles.extend(members)
            continue
        members.sort(key=lambda m: m["saving"], reverse=True)
        first = members[0]
        singles.append(
            {
                "entity_id": first["entity_id"],
                "name": first["name"],
                "group": first["group"],
                "integration": first["group"].split(":", 1)[1],
                "reason": first["reason"],
                "action": first["action"],
                "hint": next((m["hint"] for m in members if m.get("hint")), None),
                "notes": sorted({n for m in members for n in m.get("notes") or []}),
                "entity_ids": [m["entity_id"] for m in members],
                "count": len(members),
                "saving": sum(m["saving"] for m in members),
                "facts": first.get("facts"),
                "used": None,
            }
        )
    return sorted(singles, key=lambda a: (not a.get("conflict"), -a["saving"]))


class Advice:
    """Recommendations: facts per entity, the advisor's rules, kinds, savings and writers."""

    def __init__(self, coordinator: StorageCoordinator) -> None:
        """Keep the coordinator: hass, store and the shared data come from it."""
        self._c = coordinator
        self._last_advice: dict[str, dict[str, Any]] = {}
        self.kinds: list[dict[str, Any]] = []
        self._potential: dict[str, int] | None = None
        self._potential_key: tuple[Any, ...] | None = None

    def facts(self, entity_id: str, info: dict[str, Any]) -> advisor.EntityFacts:
        state = self._c.hass.states.get(entity_id)
        entry = er.async_get(self._c.hass).async_get(entity_id)
        attrs = state.attributes if state is not None else {}
        capabilities = (entry.capabilities or {}) if entry else {}
        data = self._c.store.data
        current = (
            advisor.EXCLUDED
            if entity_id in data.excluded
            else data.retention.get(entity_id, TIER_DEFAULT)
        )
        category = entry.entity_category if entry else None
        return advisor.EntityFacts(
            entity_id=entity_id,
            rows=int(info.get("rows", 0)),
            rows_24h=int(info.get("rows_24h", 0)),
            attr_len=int(info.get("attr_len", 0)),
            state_len=int(info.get("state_len", 0)),
            est_state_bytes=int(info.get("est_state_bytes", info.get("est_bytes", 0))),
            est_bytes=int(info.get("est_bytes", 0)),
            stat_rows=int(info.get("stat_rows", 0)),
            est_attr_bytes=int(info.get("est_attr_bytes", 0)),
            attr_only=int(info.get("attr_only", 0)),
            platform=entry.platform if entry else None,
            unit=attrs.get("unit_of_measurement"),
            source_type=attrs.get("source_type"),
            state_class=attrs.get("state_class") or capabilities.get("state_class"),
            device_class=attrs.get("device_class")
            or (entry.device_class or entry.original_device_class if entry else None),
            entity_category=str(category.value if hasattr(category, "value") else category)
            if category
            else None,
            current=current,
        )

    async def async_advice(self) -> dict[str, dict[str, Any]]:
        """Recommendation per analysed entity."""
        analysis = self._c.store.data.analysis or {}
        entities: dict[str, dict[str, Any]] = analysis.get("entities") or {}
        if not entities:
            return {}
        known = self._c.known_entities()
        candidates = {e for e in entities if e in known}
        usage = await self._c.async_usage(candidates)
        total = int(sum(i.get("est_bytes", 0) for i in entities.values()))
        keep_days = int(get_instance(self._c.hass).keep_days)
        advice: dict[str, dict[str, Any]] = {}
        all_facts = {e: self.facts(e, entities[e]) for e in candidates}
        policy = self._c.store.data.kind_rules
        groups = advisor.group_savings(list(all_facts.values()), policy)
        self.kinds = advisor.kind_summary(list(all_facts.values()), policy)
        for item in self.kinds:
            item["auto"] = self._c.store.data.kind_auto.get(item["kind"])
        for entity_id, facts in all_facts.items():
            rule = advisor.base_rule(facts, policy)
            advice[entity_id] = advisor.recommend(
                facts,
                usage.get(entity_id),
                keep_days=keep_days,
                total_bytes=total,
                dismissed=self._c.store.data.dismissed.get(entity_id),
                group_saving=groups.get(advisor.group_key(facts, rule[1]), 0) if rule else 0,
                policy=policy,
            )
            # the kind of sensor whose rule made the recommendation (for the
            # Settings tab's link to its recommendations)
            reason = advice[entity_id].get("reason")
            advice[entity_id]["kind"] = advisor.REASON_KIND.get(reason) if reason else None
            advice[entity_id]["facts"] = {
                "state_class": facts.state_class,
                "device_class": facts.device_class,
                "entity_category": facts.entity_category,
                "attr_share": round(advisor.attribute_share(facts), 2),
                "attr_only_share": round(facts.attr_only / facts.rows, 2) if facts.rows else 0,
            }
            entity_usage = usage.get(entity_id)
            advice[entity_id]["used"] = (
                {
                    "automations": len(entity_usage.automations),
                    "scripts": len(entity_usage.scripts),
                    "helpers": len(entity_usage.helpers),
                    "dashboards": len(entity_usage.dashboards),
                    "energy": entity_usage.energy,
                    "min_days": entity_usage.min_days,
                    "yaml": len(entity_usage.yaml),
                    "statistics_cards": len(entity_usage.statistics_cards),
                    "dynamic": len(entity_usage.dynamic),
                }
                if entity_usage
                else None
            )
        self._last_advice = advice
        return advice

    def recommendations(self, data: dict[str, Any] | None = None) -> list[dict[str, Any]]:
        """Ranked list of cleanup suggestions with a single action each.

        From the coordinator's data, or the given data while it is built.
        """
        data = data if data is not None else self._c.data
        if not data:
            return []
        recs: list[dict[str, Any]] = []
        rec = data["reclaimable"]
        db = data["database"]
        bk = data["backups"]
        if rec["backups"] > 0:
            recs.append(
                {
                    "id": "backups",
                    "bytes": rec["backups"],
                    "count": bk["deletable_count"],
                    "action": "clean",
                    "targets": ["backups"],
                }
            )
        elif bk["deletable_bytes"] > 0 and not bk["rotation_enabled"]:
            recs.append(
                {
                    "id": "backups_rotation_off",
                    "bytes": bk["deletable_bytes"],
                    "count": bk["deletable_count"],
                    "action": "navigate",
                    "view": "backups",
                }
            )
        elif bk["only_local_count"]:
            recs.append(
                {
                    "id": "backups_offsite",
                    "bytes": 0,
                    "count": bk["only_local_count"],
                    "action": "navigate",
                    "view": "backups",
                }
            )
        if rec["files"] > 0:
            recs.append(
                {
                    "id": "files",
                    "bytes": rec["files"],
                    "action": "clean",
                    "targets": ["files"],
                }
            )
        if db["orphan_entities"]:
            recs.append(
                {
                    "id": "orphans",
                    "bytes": db["orphan_entity_bytes"],
                    "count": db["orphan_entities"],
                    "action": "clean",
                    "targets": ["orphans"],
                }
            )
        if db["orphan_statistics"]:
            recs.append(
                {
                    "id": "statistics",
                    "bytes": db.get("orphan_statistic_bytes") or 0,
                    "count": db["orphan_statistics"],
                    "action": "clean",
                    "targets": ["statistics"],
                }
            )
        if rec["unused_attributes"] >= 1024 * 1024:
            recs.append(
                {
                    "id": "unused_attributes",
                    "bytes": rec["unused_attributes"],
                    "count": db["unused_attribute_rows"],
                    "action": "clean",
                    "targets": ["unused_attributes"],
                }
            )
        if rec["repack"] > 50 * 1024 * 1024:
            recs.append(
                {
                    "id": "repack",
                    "bytes": rec["repack"],
                    "action": "clean",
                    "targets": ["repack"],
                }
            )
        potential = data.get("retention_potential")
        top = None if potential and potential["bytes"] else self._top_entities()
        if potential and potential["bytes"] >= 1024 * 1024:
            recs.append(
                {
                    "id": "retention",
                    "bytes": potential["bytes"],
                    "count": potential["count"],
                    "action": "navigate",
                    "view": "database",
                }
            )
        if top:
            recs.append(
                {
                    "id": "top_entities",
                    "bytes": top["bytes"],
                    "count": top["count"],
                    "share": top["share"],
                    "action": "navigate",
                    "view": "database",
                }
            )
        unused = data.get("unused_statistics")
        if unused and unused["bytes"] >= 1024 * 1024:
            recs.append(
                {
                    "id": "unused_statistics",
                    "bytes": unused["bytes"],
                    "count": unused["count"],
                    "action": "navigate",
                    "view": "database",
                }
            )
        dead = data.get("dead_entities")
        if dead and dead["count"]:
            recs.append(
                {
                    "id": "dead_entities",
                    "bytes": dead["bytes"],
                    "count": dead["count"],
                    "action": "navigate",
                    "view": "database",
                }
            )
        switched_off = data.get("switched_off")
        if switched_off and switched_off["count"]:
            recs.append(
                {
                    "id": "switched_off",
                    "bytes": switched_off["bytes"],
                    "count": switched_off["count"],
                    "action": "navigate",
                    "view": "database",
                }
            )
        system_log = data.get("system_log")
        if system_log:
            recs.append(
                {
                    "id": "system_log_events" if system_log["fire_event"] else "system_log_rows",
                    "bytes": system_log["bytes"],
                    "count": system_log["rows"],
                    "action": "navigate",
                    "view": "database",
                }
            )
        debug = (data.get("logging") or {}).get("debug") or []
        log_bytes = int((data.get("logging") or {}).get("log_bytes") or 0)
        if debug:
            recs.append(
                {
                    "id": "debug_logging",
                    # the log size only matters once it is noticeable
                    "bytes": log_bytes if log_bytes >= 1024 * 1024 else 0,
                    "count": len(debug),
                    "sources": debug,
                    "action": "navigate",
                    "url": "/config/logs",
                }
            )
        recs.sort(key=lambda r: r["bytes"], reverse=True)
        return recs

    def _top_entities(self) -> dict[str, Any] | None:
        analysis = self._c.store.data.analysis or {}
        entities = analysis.get("entities") or {}
        if not entities:
            return None
        total = sum(e.get("est_bytes", 0) for e in entities.values()) or 1
        data = self._c.store.data
        candidates = sorted(
            (
                (eid, info)
                for eid, info in entities.items()
                if eid not in data.excluded and eid not in data.retention
            ),
            key=lambda kv: kv[1].get("est_bytes", 0),
            reverse=True,
        )[:10]
        top_bytes = sum(info.get("est_bytes", 0) for _, info in candidates)
        share = top_bytes / total
        if share < 0.3 or top_bytes < 20 * 1024 * 1024:
            return None
        return {"count": len(candidates), "bytes": top_bytes, "share": round(share, 3)}

    async def async_retention_potential(self) -> dict[str, int] | None:
        """What the open retention recommendations would free, for the overview."""
        analysis = self._c.store.data.analysis
        if not analysis or not analysis.get("entities"):
            return None
        data = self._c.store.data
        key = (
            analysis.get("generated_at"),
            tuple(sorted(data.retention.items())),
            tuple(data.excluded),
            tuple(sorted(data.dismissed.items())),
            tuple(sorted(data.kind_rules.items())),
            int(time.time() // USAGE_MAX_AGE),
        )
        if key != self._potential_key:
            try:
                advice = await self.async_advice()
            except Exception:  # noqa: BLE001 - the overview must not fail on it
                _LOGGER.debug("Retention potential not available", exc_info=True)
                return None
            open_items = [a for a in advice.values() if a.get("action") and not a.get("conflict")]
            self._potential = {
                "count": len(open_items),
                "bytes": sum(int(a.get("saving") or 0) for a in open_items),
            }
            self._potential_key = key
        return self._potential

    def retention_whatif(self, days: list[int]) -> list[dict[str, int]]:
        """Estimated change in state history for other global retention values."""
        data = self._c.store.data
        entities = (data.analysis or {}).get("entities") or {}
        keep_days = int(get_instance(self._c.hass).keep_days)
        return [
            advisor.retention_whatif(
                entities,
                keep_days=keep_days,
                days=d,
                tiers=data.retention,
                excluded=set(data.excluded),
            )
            for d in days
        ]

    async def async_apply_kind_auto(self) -> list[str]:
        """Give new sensors their kind's rule where the user switched that on.

        New means created after the switch was turned on. The rule needs the
        analysis to recognise the kind (some kinds depend on how often the
        sensor reports), so it is applied after the first analysis that sees
        it, without a size threshold and without an immediate purge. Usage
        protection, dismissals and the user's own settings come first, and no
        entity gets an automatic setting twice.
        """
        data = self._c.store.data
        auto = {
            kind: since
            for kind, since in data.kind_auto.items()
            if data.kind_rules.get(kind) != advisor.OFF
        }
        entities: dict[str, dict[str, Any]] = (data.analysis or {}).get("entities") or {}
        if not auto or not entities:
            return []
        ent_reg = er.async_get(self._c.hass)
        known = self._c.known_entities()
        # a rule of the device or integration is a decision too
        covered = self._c.group_rules.resolve()
        skip = {
            *data.retention,
            *data.excluded,
            *data.group_optout,
            *data.auto_applied,
            *data.dismissed,
            *covered,
        }
        policy = data.kind_rules
        found: dict[str, advisor.EntityFacts] = {}
        for entity_id, info in entities.items():
            if entity_id in skip or entity_id not in known:
                continue
            entry = ent_reg.async_get(entity_id)
            if entry is None:
                continue
            facts = self.facts(entity_id, info)
            rule = advisor.base_rule(facts, policy)
            if rule is None:
                continue
            since = dt_util.parse_datetime(auto.get(advisor.REASON_KIND[rule[1]], ""))
            if since is not None and entry.created_at >= since:
                found[entity_id] = facts
        if not found:
            return []
        usage = await self._c.async_usage(set(found))
        keep_days = int(get_instance(self._c.hass).keep_days)
        retention: dict[str, str] = {}
        excluded: dict[str, bool] = {}
        for entity_id, facts in found.items():
            if (entity_usage := usage.get(entity_id)) is None or entity_usage.unknown:
                continue  # what reads it is unknown now: it is found again later
            advice = advisor.recommend(
                facts,
                entity_usage,
                keep_days=keep_days,
                total_bytes=0,
                policy=policy,
                ignore_size=True,
            )
            action = advice.get("action")
            if not action or advice.get("conflict"):
                continue
            if action == advisor.EXCLUDED:
                if self._c.packages.available:
                    excluded[entity_id] = True
            else:
                retention[entity_id] = action
        applied = sorted({*retention, *excluded})
        if not applied:
            return []
        data.auto_applied = sorted({*data.auto_applied, *applied})
        await self._c.async_apply_recorder_changes(
            retention=retention,
            excluded=excluded,
            purge_now=False,
            log_action="auto_rules",
            log_details={"ids": applied[:LOG_IDS_MAX]},
        )
        return applied

    def set_kind_auto(self, auto: dict[str, bool]) -> dict[str, str]:
        """Switch automatic rules for new sensors per kind on or off."""
        current = dict(self._c.store.data.kind_auto)
        for kind, enabled in auto.items():
            if kind not in advisor.KINDS:
                raise HomeAssistantError(f"Unknown kind: {kind}")
            if not enabled:
                current.pop(kind, None)
            elif kind not in current:
                current[kind] = dt_util.utcnow().isoformat()
        self._c.store.data.kind_auto = current
        self._c.store.schedule_save()
        return current

    def set_kind_rules(self, rules: dict[str, str | None]) -> dict[str, str]:
        """Change the rules per kind of sensor; None goes back to the built-in rule."""
        current = dict(self._c.store.data.kind_rules)
        for kind, value in rules.items():
            if kind not in advisor.KINDS:
                raise HomeAssistantError(f"Unknown kind: {kind}")
            if value is None or value == advisor.KIND_DEFAULTS[kind]:
                current.pop(kind, None)
                continue
            if value not in advisor.POLICY_VALUES:
                raise HomeAssistantError(f"Unknown value: {value}")
            if value == advisor.EXCLUDED and kind in advisor.KINDS_WITH_STATISTICS:
                raise HomeAssistantError(f"{kind}: not recording would drop the statistics")
            current[kind] = value
        self._c.store.data.kind_rules = current
        self._c.store.schedule_save()
        self._potential_key = None
        return current

    def dismiss(self, entity_ids: list[str], undo: bool = False) -> None:
        """Hide (or show again) recommendations."""
        dismissed = self._c.store.data.dismissed
        if undo:
            for entity_id in entity_ids or list(dismissed):
                dismissed.pop(entity_id, None)
        else:
            for entity_id in entity_ids:
                advice = self._last_advice.get(entity_id) or {}
                if advice.get("action"):
                    dismissed[entity_id] = str(advice["action"])
        self._c.store.schedule_save()

    def update_writers(self, analysis: dict[str, Any]) -> None:
        """Compare rows per day with the usual rate; learn the rate once a day."""
        data = self._c.store.data
        rates = {
            entity_id: int(info.get("rows_24h") or 0)
            for entity_id, info in (analysis.get("entities") or {}).items()
        }
        handled = {*data.excluded, *(e for e, t in data.retention.items() if t == "drop")}
        data.heavy_writers = health.find_writers(data.rate_baselines, rates, handled)
        now = time.time()
        if now - data.baselines_at >= health.BASELINE_INTERVAL:
            data.rate_baselines = health.update_baselines(data.rate_baselines, rates, now)
            data.baselines_at = now
        self._c.invalidate("health")

    def acknowledge_writers(self) -> int:
        """Accept the current rates of the flagged entities as their usual rate."""
        data = self._c.store.data
        writers = data.heavy_writers or []
        now = time.time()
        for writer in writers:
            data.rate_baselines[writer["entity_id"]] = [
                float(writer["per_day"]),
                float(health.WRITER_MIN_SAMPLES),
                now,
            ]
        data.heavy_writers = []
        self._c.store.schedule_save()
        self._c.invalidate("health")
        return len(writers)
