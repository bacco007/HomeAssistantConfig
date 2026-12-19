# Copyright 2026 UniFi Insights contributors
"""Protect doorbell LCD capability, state projection, and write helpers (#497)."""

from __future__ import annotations

import logging
from collections.abc import Callable, Mapping
from datetime import UTC, datetime
from typing import TYPE_CHECKING, Any, Final, NoReturn

from homeassistant.exceptions import ServiceValidationError
from homeassistant.util import dt as dt_util
from unifi_official_api.protect.models import (
    LCD_MESSAGE_MAX_TEXT_LENGTH,
    FileType,
    LcdMessageType,
)

from custom_components.unifi_insights.const import DOMAIN

from .base import CommandFailure, async_execute_command

if TYPE_CHECKING:
    from unifi_official_api.protect import UniFiProtectClient

_LOGGER = logging.getLogger(__name__)

# Verified LCD-capable Protect doorbell camera type strings (lowercased).
# Non-LCD doorbells such as "UVC G6 Entry" are intentionally excluded.
LCD_CAPABLE_CAMERA_TYPES: Final[frozenset[str]] = frozenset(
    {
        "uvc g4 doorbell",
        "uvc g4 doorbell pro",
        "uvc g4 doorbell pro poe",
        "uvc g6 pro entry",
    }
)

LCD_MESSAGE_STATES: Final[tuple[str, ...]] = (
    "none",
    "do_not_disturb",
    "leave_package_at_door",
    "custom_message",
    "image",
    "unknown",
)

_API_TYPE_TO_STATE: Final[dict[str, str]] = {
    LcdMessageType.DO_NOT_DISTURB.value: "do_not_disturb",
    LcdMessageType.LEAVE_PACKAGE_AT_DOOR.value: "leave_package_at_door",
    LcdMessageType.CUSTOM_MESSAGE.value: "custom_message",
    LcdMessageType.IMAGE.value: "image",
}

_INPUT_TO_API_TYPE: Final[dict[str, LcdMessageType]] = {
    "do_not_disturb": LcdMessageType.DO_NOT_DISTURB,
    "DO_NOT_DISTURB": LcdMessageType.DO_NOT_DISTURB,
    "leave_package_at_door": LcdMessageType.LEAVE_PACKAGE_AT_DOOR,
    "LEAVE_PACKAGE_AT_DOOR": LcdMessageType.LEAVE_PACKAGE_AT_DOOR,
    "custom_message": LcdMessageType.CUSTOM_MESSAGE,
    "CUSTOM_MESSAGE": LcdMessageType.CUSTOM_MESSAGE,
    "image": LcdMessageType.IMAGE,
    "IMAGE": LcdMessageType.IMAGE,
}

LCD_MESSAGE_INPUT_TYPES: Final[tuple[str, ...]] = tuple(_INPUT_TO_API_TYPE)
LCD_RESET_MODES: Final[frozenset[str]] = frozenset({"default", "never", "timed"})


def camera_supports_lcd_message(camera: Mapping[str, Any] | None) -> bool:
    """Return True when a camera record matches a verified LCD doorbell model."""
    if not isinstance(camera, Mapping):
        return False
    for key in ("type", "model"):
        raw = camera.get(key)
        if isinstance(raw, str) and raw.strip().lower() in LCD_CAPABLE_CAMERA_TYPES:
            return True
    return False


def camera_lcd_message_record(
    camera: Mapping[str, Any],
) -> Mapping[str, Any] | None:
    """Return the active LCD message mapping for a camera, or None when idle."""
    raw = camera.get("lcdMessage")
    if not isinstance(raw, Mapping):
        raw = camera.get("lcd_message")
    if not isinstance(raw, Mapping):
        return None
    msg_type = raw.get("type")
    if not isinstance(msg_type, str) or not msg_type.strip():
        return None
    return raw


def camera_lcd_message_state(camera: Mapping[str, Any]) -> str:
    """Return the HA enum state for a doorbell's active LCD message."""
    record = camera_lcd_message_record(camera)
    if record is None:
        return "none"
    raw_type = str(record["type"]).strip().upper()
    return _API_TYPE_TO_STATE.get(raw_type, "unknown")


def camera_lcd_message_attributes(camera: Mapping[str, Any]) -> dict[str, Any]:
    """Return state attributes for the active LCD message (empty when idle)."""
    record = camera_lcd_message_record(camera)
    if record is None:
        return {}
    attrs: dict[str, Any] = {}
    text = record.get("text")
    if isinstance(text, str) and text:
        attrs["text"] = text
    reset_at = record.get("resetAt")
    if reset_at is None:
        reset_at = record.get("reset_at")
    if isinstance(reset_at, int) and not isinstance(reset_at, bool) and reset_at >= 0:
        attrs["reset_at"] = datetime.fromtimestamp(reset_at / 1000, tz=UTC).isoformat()
    return attrs


def _raise_validation_error(
    translation_key: str,
    placeholders: dict[str, str] | None = None,
) -> NoReturn:
    """Raise a translated ServiceValidationError for LCD actions."""
    raise ServiceValidationError(
        translation_domain=DOMAIN,
        translation_key=translation_key,
        translation_placeholders=placeholders or {},
    )


def _resolve_timed_reset_at(reset_at: Any) -> int | datetime:
    """Validate and normalize a timed reset_at input to aware datetime or int ms."""
    if isinstance(reset_at, bool) or reset_at is None:
        _raise_validation_error("lcd_message_invalid_reset_at")
    if isinstance(reset_at, datetime):
        if reset_at.tzinfo is None or reset_at.utcoffset() is None:
            _raise_validation_error("lcd_message_invalid_reset_at")
        if int(reset_at.timestamp() * 1000) < 0:
            _raise_validation_error("lcd_message_invalid_reset_at")
        return reset_at
    if isinstance(reset_at, int):
        if reset_at < 0:
            _raise_validation_error("lcd_message_invalid_reset_at")
        return reset_at
    if isinstance(reset_at, str):
        parsed = dt_util.parse_datetime(reset_at.strip())
        if parsed is None:
            _raise_validation_error("lcd_message_invalid_reset_at")
        if parsed.tzinfo is None or parsed.utcoffset() is None:
            parsed = parsed.replace(tzinfo=dt_util.get_default_time_zone())
        if int(parsed.timestamp() * 1000) < 0:
            _raise_validation_error("lcd_message_invalid_reset_at")
        return parsed
    _raise_validation_error("lcd_message_invalid_reset_at")


async def async_list_protect_lcd_images(
    client: UniFiProtectClient,
) -> list[dict[str, Any]]:
    """Return available Protect animation assets for a console."""
    files = await async_execute_command(
        CommandFailure(translation_key="lcd_images_list_failed"),
        client.application.get_files,
        FileType.ANIMATIONS,
    )
    assets: list[dict[str, Any]] = []
    for item in files:
        asset_id = getattr(item, "name", None)
        if not isinstance(asset_id, str) or not asset_id.strip():
            continue
        original_name = getattr(item, "original_name", None)
        file_type = getattr(item, "type", FileType.ANIMATIONS)
        type_str = (
            file_type.value if isinstance(file_type, FileType) else str(file_type)
        )
        assets.append(
            {
                "id": asset_id,
                "name": original_name
                if isinstance(original_name, str) and original_name
                else asset_id,
                "type": type_str,
            }
        )
    return assets


def _extract_lcd_dict(camera_obj: Any) -> dict[str, Any] | None:
    """Extract an aliased ``lcdMessage`` dict from a Camera model, or ``None``."""
    lcd_model = getattr(camera_obj, "lcd_message", None)
    if lcd_model is not None and hasattr(lcd_model, "model_dump"):
        dumped: dict[str, Any] = lcd_model.model_dump(by_alias=True, exclude_none=False)
        return dumped
    if isinstance(lcd_model, Mapping):
        return dict(lcd_model)
    return None


async def async_set_protect_lcd_message(
    client: UniFiProtectClient,
    cameras: Mapping[str, Any],
    publish_overlay: Callable[[str, str, dict[str, Any]], None],
    camera_id: str,
    message_type: str,
    *,
    text: str | None = None,
    reset_mode: str = "default",
    reset_at: object = None,
) -> None:
    """Validate capability, asset ID, and payload, then write and publish."""
    camera = cameras.get(camera_id)
    if not isinstance(camera, Mapping):
        _raise_validation_error("protect_camera_not_found", {"camera_id": camera_id})
    if not camera_supports_lcd_message(camera):
        _raise_validation_error("lcd_message_unsupported", {"camera_id": camera_id})

    api_type = _INPUT_TO_API_TYPE.get(message_type)
    if api_type is None:
        _raise_validation_error(
            "lcd_message_invalid_type", {"message_type": str(message_type)}
        )

    if reset_mode not in LCD_RESET_MODES:
        _raise_validation_error("lcd_message_invalid_reset_at")

    if api_type is LcdMessageType.CUSTOM_MESSAGE:
        if not isinstance(text, str) or not text.strip():
            _raise_validation_error("lcd_message_invalid_text")
        if len(text) > LCD_MESSAGE_MAX_TEXT_LENGTH:
            _raise_validation_error(
                "lcd_message_text_too_long",
                {"max_length": str(LCD_MESSAGE_MAX_TEXT_LENGTH)},
            )
    elif api_type is LcdMessageType.IMAGE:
        if not isinstance(text, str) or not text.strip():
            _raise_validation_error("lcd_image_not_found", {"image_id": ""})
        available_assets = await async_list_protect_lcd_images(client)
        valid_ids = {asset["id"] for asset in available_assets}
        if text not in valid_ids:
            _raise_validation_error("lcd_image_not_found", {"image_id": text})
    elif text is not None:
        _raise_validation_error("lcd_message_text_not_allowed")

    call_kwargs: dict[str, Any] = {}
    if api_type in (LcdMessageType.CUSTOM_MESSAGE, LcdMessageType.IMAGE):
        call_kwargs["text"] = text
    if reset_mode == "never":
        call_kwargs["reset_at"] = None
    elif reset_mode == "timed":
        call_kwargs["reset_at"] = _resolve_timed_reset_at(reset_at)

    updated_camera = await async_execute_command(
        CommandFailure(
            translation_key="lcd_message_set_failed",
            translation_placeholders={"camera_id": camera_id},
        ),
        client.cameras.set_lcd_message,
        camera_id,
        api_type,
        **call_kwargs,
    )

    lcd_dict = _extract_lcd_dict(updated_camera)
    if lcd_dict is None:
        try:
            refreshed_camera = await client.cameras.get(camera_id)
        except Exception as err:
            _LOGGER.debug(
                "Fallback GET for camera %s LCD message failed after write: %s",
                camera_id,
                err,
            )
            # Do not overwrite state with None when readback failed: the write
            # succeeded, so leave the previous state until the next read/frame.
            return
        lcd_dict = _extract_lcd_dict(refreshed_camera)
    publish_overlay("cameras", camera_id, {"lcdMessage": lcd_dict})


# --- Camera LED flags and NVR doorbell defaults (#609) ------------------------

_LED_ALIASES: Final = {
    "is_enabled": "isEnabled",
    "welcome_led": "welcomeLed",
    "flood_led": "floodLed",
}


def camera_led_overlay(
    flags: Mapping[str, bool | None], camera: Mapping[str, Any]
) -> dict[str, Any]:
    """
    Return the ``ledSettings`` overlay of a successful partial LED write.

    The written flags are laid under the flags the console read back for the
    same keys, so a flag the console reports differently wins. Keys that were
    not written are left out, so the overlay's deep merge keeps their
    previous values.
    """
    written = {
        _LED_ALIASES[name]: value
        for name, value in flags.items()
        if name in _LED_ALIASES and value is not None
    }
    readback = camera.get("ledSettings")
    confirmed = (
        {
            alias: value
            for alias, value in readback.items()
            if alias in written and isinstance(value, bool)
        }
        if isinstance(readback, Mapping)
        else {}
    )
    return {"ledSettings": {**written, **confirmed}}


async def async_set_protect_camera_leds(
    client: UniFiProtectClient,
    publish_overlay: Callable[[str, str, dict[str, Any]], None],
    camera_id: str,
    **flags: bool,
) -> None:
    """
    Write only the given camera LED flags, then publish the readback (#609).

    The library sends a partial ``ledSettings`` PATCH, so the other flags are
    never overwritten. A failed write raises ``command_failed`` before
    anything is published, so the previous state stays intact.
    """
    camera = await async_execute_command(
        CommandFailure(
            translation_key="command_failed",
            message=f"Unable to update LED settings for camera {camera_id}",
        ),
        client.cameras.set_led_settings,
        camera_id,
        is_enabled=flags.get("is_enabled"),
        welcome_led=flags.get("welcome_led"),
        flood_led=flags.get("flood_led"),
    )
    readback: Mapping[str, Any] = (
        camera.model_dump(by_alias=True) if hasattr(camera, "model_dump") else {}
    )
    publish_overlay("cameras", camera_id, camera_led_overlay(flags, readback))


def _image_refs(images: object) -> list[dict[str, Any]] | None:
    """Return the sprite and preview references of saved LCD images, or None."""
    if not isinstance(images, list):
        return None
    return [
        {"sprite": image.get("sprite"), "preview": image.get("preview")}
        for image in images
        if isinstance(image, Mapping)
    ]


def doorbell_settings_response(nvrs: Mapping[str, Any]) -> dict[str, Any]:
    """
    Return one console's doorbell LCD defaults from its NVR records.

    A missing collection stays ``None`` and an empty one stays ``[]``, so the
    two can be told apart. ``available`` is False when no NVR reports
    doorbell settings. Nothing here is persisted or logged.
    """
    for nvr_id, nvr in nvrs.items():
        settings = nvr.get("doorbellSettings") if isinstance(nvr, Mapping) else None
        if not isinstance(settings, Mapping):
            continue
        messages = settings.get("customMessages")
        return {
            "available": True,
            "nvr_id": nvr_id,
            "default_message_text": settings.get("defaultMessageText"),
            "default_message_reset_timeout_ms": settings.get(
                "defaultMessageResetTimeoutMs"
            ),
            "custom_messages": list(messages) if isinstance(messages, list) else None,
            "custom_images": _image_refs(settings.get("customImages")),
        }
    return {"available": False}
