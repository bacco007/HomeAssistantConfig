"""Voice assistants with a part that is gone, and voice commands that act on entities that are gone.

An assistant (a pipeline of Assist) names a conversation agent and may name engines for speech and a
wake word. A part counts as gone only when nothing is left that could bring it back by itself: the
entity is not in the registry or is disabled there. One that is only not loaded has the finding of
its integration, and a part that is not set is a choice.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable
from typing import Any

from homeassistant.core import HomeAssistant, valid_entity_id
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er

PARTS = ("conversation", "stt", "tts", "wake_word")
GONE = ("missing", "disabled")


def _finders(hass: HomeAssistant) -> dict[str, Callable[[str], Any]]:
    """How Home Assistant itself looks for the engine of each part."""
    from homeassistant.components import conversation, stt, tts, wake_word

    return {
        "conversation": lambda engine: conversation.async_get_agent_info(hass, engine),
        "stt": lambda engine: stt.async_get_speech_to_text_engine(hass, engine),
        "tts": lambda engine: tts.get_engine_instance(hass, engine),
        "wake_word": lambda engine: wake_word.async_get_wake_word_detection_entity(hass, engine),
    }


def _state(hass: HomeAssistant, engine: str | None, find: Callable[[str], Any]) -> str:
    """``unset``, ``ok``, ``waiting`` (it may come back by itself), ``disabled`` or ``missing``."""
    if not engine:
        return "unset"
    if find(engine) is not None:
        return "ok"
    if "." in engine:
        entry = er.async_get(hass).async_get(engine)
        if entry is None:
            return "missing"
        return "disabled" if entry.disabled_by else "waiting"
    # An engine without an entity: named by its integration, an older agent by its config entry.
    owner = hass.config_entries.async_get_entry(engine)
    if owner is not None or engine in hass.config.components:
        return "waiting"
    return "waiting" if hass.config_entries.async_entries(engine) else "missing"


def _devices(hass: HomeAssistant) -> dict[str, list[str]]:
    """The devices that chose each assistant, by its name; ``preferred`` follows the preferred one."""
    devices = dr.async_get(hass)
    chosen: dict[str, list[str]] = {}
    for entry in er.async_get(hass).entities.values():
        if entry.domain != "select" or entry.translation_key not in ("pipeline", "pipeline_n"):
            continue
        state = hass.states.get(entry.entity_id)
        device = devices.async_get(entry.device_id) if entry.device_id else None
        if state is None or device is None:
            continue
        names = chosen.setdefault(state.state, [])
        name = device.name_by_user or device.name or device.id
        if name not in names:
            names.append(name)
    return chosen


def assistants(hass: HomeAssistant) -> list[dict[str, Any]]:
    """Every assistant with the state of its parts and the devices that use it."""
    if "assist_pipeline" not in hass.config.components:
        return []
    from homeassistant.components.assist_pipeline import async_get_pipeline, async_get_pipelines

    find = _finders(hass)
    preferred = async_get_pipeline(hass).id
    chosen = _devices(hass)
    result = []
    for pipeline in async_get_pipelines(hass):
        engines = {
            "conversation": pipeline.conversation_engine,
            "stt": pipeline.stt_engine,
            "tts": pipeline.tts_engine,
            "wake_word": pipeline.wake_word_entity,
        }
        users = [*chosen.get(pipeline.name, [])]
        if pipeline.id == preferred:
            users += [name for name in chosen.get("preferred", []) if name not in users]
        result.append(
            {
                "id": pipeline.id,
                "name": pipeline.name,
                "preferred": pipeline.id == preferred,
                "devices": sorted(users),
                "parts": [
                    {"part": part, "engine": engine, "state": _state(hass, engine, find[part])}
                    for part, engine in engines.items()
                ],
            }
        )
    return result


def assistant_findings(
    items: Iterable[dict[str, Any]], facts: Callable[[str], dict[str, str]]
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """The assistants with a part that is gone, as objects, and one finding for each of them.

    ``facts`` says what the registry remembers of a deleted entity.
    """
    objects: list[dict[str, Any]] = []
    findings: list[dict[str, Any]] = []
    for item in items:
        gone = [part for part in item["parts"] if part["state"] in GONE]
        if not gone:
            continue
        objects.append(
            {
                "object_type": "assistant",
                "object_id": item["id"],
                "name": item["name"],
                "status": "active",
            }
        )
        findings.append(
            {
                "rule_id": "assistant.missing_engine",
                "object_id": item["id"],
                "classification": "broken_reference",
                "confidence": 0.98,
                "first_detected_at": None,
                "affected_object": gone[0]["engine"],
                "evidence": [
                    {
                        "kind": "missing_reference",
                        "source": "assist_pipeline",
                        "location": gone[0]["part"],
                        "reason": gone[0]["state"],
                        "parts": item["parts"],
                        "devices": item["devices"],
                        "preferred": item["preferred"],
                        **(facts(gone[0]["engine"]) if gone[0]["state"] == "missing" else {}),
                    }
                ],
            }
        )
    return objects, findings


def intent_entities(hass: HomeAssistant) -> dict[str, set[str]]:
    """The entities the actions of ``intent_script`` name, for each intent. Templates are not read."""
    intents = hass.data.get("intent_script")
    if not isinstance(intents, dict):
        return {}
    found = {}
    for name, config in intents.items():
        action = config.get("action") if isinstance(config, dict) else None
        entities = getattr(action, "referenced_entities", None)
        if entities:
            found[str(name)] = {e for e in entities if valid_entity_id(e)}
    return found


def intent_findings(
    intents: dict[str, set[str]], existing: set[str], facts: Callable[[str], dict[str, str]]
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """The voice commands that act on entities that are gone: one object and one finding for each."""
    objects: list[dict[str, Any]] = []
    findings: list[dict[str, Any]] = []
    for name, entities in intents.items():
        gone = sorted(entities - existing)
        if not gone:
            continue
        objects.append(
            {"object_type": "intent", "object_id": name, "name": name, "status": "active"}
        )
        findings.append(
            {
                "rule_id": "intent.missing_target",
                "object_id": name,
                "classification": "broken_reference",
                "confidence": 0.98,
                "first_detected_at": None,
                "affected_object": gone[0],
                "evidence": [
                    {
                        "kind": "missing_reference",
                        "source": "intent_script",
                        "location": f"intent_script → {name}",
                        "entities": [{"entity_id": entity, **facts(entity)} for entity in gone],
                    }
                ],
            }
        )
    return objects, findings
