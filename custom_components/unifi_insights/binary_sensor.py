# Copyright 2026 UniFi Insights contributors
"""Support for UniFi Insights binary sensors."""

from __future__ import annotations

import logging
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import TYPE_CHECKING, Any

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
    BinarySensorEntityDescription,
)
from homeassistant.const import (
    EntityCategory,
)
from homeassistant.core import CALLBACK_TYPE, callback
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.event import async_track_point_in_time
from homeassistant.util import dt as dt_util

from .const import (
    ATTR_CAMERA_ID,
    ATTR_CAMERA_NAME,
    ATTR_LAST_MOTION,
    ATTR_LAST_TAMPER_AT,
    ATTR_LAST_TAMPER_USER,
    ATTR_SENSOR_EXTERNAL_LEAK_DETECTED,
    ATTR_SENSOR_EXTERNAL_LEAK_DETECTED_AT,
    ATTR_SENSOR_ID,
    ATTR_SENSOR_IS_OPENED,
    ATTR_SENSOR_LEAK_DETECTED,
    ATTR_SENSOR_LEAK_DETECTED_AT,
    ATTR_SENSOR_MOTION_DETECTED,
    ATTR_SENSOR_MOTION_DETECTED_AT,
    ATTR_SENSOR_NAME,
    ATTR_SENSOR_OPEN_STATUS_CHANGED_AT,
    ATTR_SENSOR_TAMPER_DETECTED,
    ATTR_SENSOR_TAMPER_DETECTED_AT,
    ATTR_THREAD_ERROR_REASON,
    DEVICE_TYPE_ALARM_HUB,
    DEVICE_TYPE_CAMERA,
    DEVICE_TYPE_FOB,
    DEVICE_TYPE_NVR,
    DEVICE_TYPE_SENSOR,
    MOBILITY_ROUTER_CONNECTED,
    SMART_DETECT_ANIMAL,
    SMART_DETECT_PACKAGE,
    SMART_DETECT_PERSON,
    SMART_DETECT_VEHICLE,
    STORAGE_NEARLY_FULL_PERCENT,
)
from .coordinators.drive import (
    UnifiInsightsDriveCoordinator,
    drive_ready_signal,
    drive_storage_records,
)
from .data_transforms import (
    THREAD_DEVICE_TYPES,
    NetworkDeviceFacts,
    NetworkPortFacts,
    active_wan_link_value,
    always_true,
    device_facts,
    drive_disk_problem,
    drive_disk_problem_attributes,
    drive_hub_online,
    drive_pool_problem,
    drive_pool_problem_attributes,
    drive_storage_problem,
    drive_storage_problem_attributes,
    fullest_persistent_storage_mount,
    get_port_label,
    has_keypad,
    has_thread_network,
    is_doorbell_camera_model,
    nested_dict,
    network_device,
    normalize_nvr_storage,
    owner_available,
    persistent_storage_mounts,
    present_attributes,
    protect_collection,
    rule_record,
    section_by_site,
    site_record,
    site_section,
    speedtest_in_progress_value,
    thread_network,
    valid_wan_entries,
    wan_display_label,
    wan_status_value,
)
from .entity import (
    UnifiDriveDiskEntity,
    UnifiDriveEntity,
    UnifiDrivePoolEntity,
    UnifiInsightsEntity,
    UnifiMobilityRouterEntity,
    UnifiProtectEntity,
    async_add_mobility_router_entities,
    async_resolve_drive_hub_device_id,
    drive_disk_key,
    drive_pool_key,
    get_field,
    protect_security_devices,
)
from .protect_ring import doorbell_ring_active_until, is_doorbell_ring_active

if TYPE_CHECKING:
    from collections.abc import Callable

    from homeassistant.config_entries import ConfigEntry
    from homeassistant.core import HomeAssistant
    from homeassistant.helpers.entity_platform import AddEntitiesCallback

    from . import UnifiInsightsConfigEntry
    from .coordinators import UnifiInsightsFacadeCoordinator
    from .coordinators.mobility import UnifiInsightsMobilityCoordinator


_LOGGER = logging.getLogger(__name__)

# Coordinator handles updates centrally (Gold/Platinum requirement)
PARALLEL_UPDATES = 0


def _get_supported_smart_detect_types(camera_data: dict[str, Any]) -> list[str]:
    """
    Get supported smart detection types for a camera.

    The supported types are in featureFlags.smartDetectTypes, not smartDetectTypes.
    """
    feature_flags = camera_data.get("featureFlags", {})
    if isinstance(feature_flags, dict):
        result: list[str] = feature_flags.get("smartDetectTypes", [])
        return result
    return []


def _is_smart_detect_active(camera_data: dict[str, Any], detect_type: str) -> bool:
    """
    Check if a specific smart detection type is currently active.

    For smart detection to be active:
    1. The camera must support this smart detect type (in featureFlags)
    2. Motion must be currently detected (isMotionDetected or via lastMotionStart/End)
    3. Smart detection must be active (isSmartDetected or via lastSmartDetectTypes)
    4. The specific type must be in the last detected types
    """
    # Check if camera supports this detect type
    supported_types = _get_supported_smart_detect_types(camera_data)
    if detect_type not in supported_types:
        return False

    # Check if motion is currently detected
    is_motion = camera_data.get("isMotionDetected", False)
    if not is_motion:
        # Fallback to event-based detection
        motion_start = camera_data.get("lastMotionStart")
        motion_end = camera_data.get("lastMotionEnd")
        is_motion = motion_start is not None and motion_end is None

    if not is_motion:
        return False

    # Check if smart detection is active and matches the type
    is_smart = camera_data.get("isSmartDetected", False)
    if is_smart:
        # When isSmartDetected is True, check lastSmartDetectTypes for specific type
        last_types = camera_data.get("lastSmartDetectTypes", [])
        return detect_type in last_types

    # Fallback to just checking lastSmartDetectTypes
    last_types = camera_data.get("lastSmartDetectTypes", [])
    return detect_type in last_types


def _is_doorbell_camera(camera_data: dict[str, Any]) -> bool:
    """Check if a camera is a doorbell camera."""
    # The camera's type metadata and the API type field
    if is_doorbell_camera_model(camera_data):
        return True

    # Fallback: Check camera name for doorbell indicators
    camera_name = (camera_data.get("name") or "").lower()
    return bool(
        any(
            doorbell_name in camera_name
            for doorbell_name in ["doorbell", "door bell", "front door", "entrance"]
        )
    )


def _water_leak_channel_count(sensor_data: dict[str, Any]) -> int:
    """
    Return the number of water leak channels a Protect sensor reports.

    The public Protect API advertises leak support via
    ``featureFlags.waterLeak.channelCount`` (e.g. USL-Environmental reports
    2: the internal contacts plus the external probe). Sensors that do not
    support leak detection omit the ``waterLeak`` flag entirely.
    """
    feature_flags = get_field(sensor_data, "featureFlags", "feature_flags")
    if not isinstance(feature_flags, dict):
        return 0
    water_leak = get_field(feature_flags, "waterLeak", "water_leak")
    if not isinstance(water_leak, dict):
        return 0
    raw_count = get_field(water_leak, "channelCount", "channel_count")
    if isinstance(raw_count, bool):
        return 0
    if isinstance(raw_count, int):
        return raw_count
    if isinstance(raw_count, str) and raw_count.isdigit():
        return int(raw_count)
    return 0


def _camera_has_mic(camera_data: dict[str, Any]) -> bool:
    """Return True if the camera has a microphone, defaulting to True when missing."""
    feature_flags = get_field(camera_data, "featureFlags", "feature_flags")
    if not isinstance(feature_flags, dict):
        return True
    has_mic = get_field(feature_flags, "hasMic", "has_mic")
    if has_mic is None:
        return True
    return bool(has_mic)


def _supports_internal_leak(sensor_data: dict[str, Any]) -> bool:
    """Return True if the sensor supports (internal) leak detection."""
    return (
        get_field(sensor_data, "mountType", "mount_type", default="")
        in ("leak", "water")
        or get_field(sensor_data, "isLeakDetected", "is_leak_detected") is not None
        or _water_leak_channel_count(sensor_data) >= 1
    )


def _supports_external_leak(sensor_data: dict[str, Any]) -> bool:
    """Return True if the sensor has a second (external probe) leak channel."""
    return (
        get_field(sensor_data, "isExternalLeakDetected", "is_external_leak_detected")
        is not None
        or _water_leak_channel_count(sensor_data) >= 2  # noqa: PLR2004
    )


def _is_internal_leak_detected(sensor_data: dict[str, Any]) -> bool:
    """
    Return the internal leak state.

    Prefers an explicit ``isLeakDetected`` flag when the API provides one.
    Otherwise the state is derived from ``leakDetectedAt``, which the API
    sets while a leak is active and clears (null) once the sensor is dry.
    """
    explicit = get_field(
        sensor_data, "isLeakDetected", "is_leak_detected", "leak_detected"
    )
    if explicit is not None:
        return bool(explicit)
    return bool(get_field(sensor_data, "leakDetectedAt", "leak_detected_at"))


def _is_external_leak_detected(sensor_data: dict[str, Any]) -> bool:
    """Return the external probe leak state (derived like the internal one)."""
    explicit = get_field(
        sensor_data, "isExternalLeakDetected", "is_external_leak_detected"
    )
    if explicit is not None:
        return bool(explicit)
    return bool(
        get_field(sensor_data, "externalLeakDetectedAt", "external_leak_detected_at")
    )


def _is_mounted_incorrectly(sensor_data: dict[str, Any]) -> bool | None:
    """
    Return whether the sensor is mounted incorrectly.

    Returns None if the value is missing or non-boolean.
    """
    val = get_field(sensor_data, "isMountedIncorrectly", "is_mounted_incorrectly")
    return val if isinstance(val, bool) else None


@dataclass(frozen=True, kw_only=True)
class UnifiInsightsBinarySensorEntityDescription(BinarySensorEntityDescription):
    """Class describing UniFi Insights binary sensor entities."""

    value_fn: Callable[[dict[str, Any]], bool | None] | None = None
    # Reads the device's published read-model facts instead of a raw record.
    facts_fn: Callable[[NetworkDeviceFacts], bool | None] | None = None
    # Reads the full facade snapshot along with (site_id, device_id).
    snapshot_fn: Callable[[Mapping[str, Any], str, str], bool | None] | None = None
    device_type: str | None = None
    entity_type: str = "device"  # "device" or "protect"
    capability_fn: Callable[[dict[str, Any]], bool] | None = None
    # Protect only: attributes from the device record; None uses the built-in ones.
    attributes_fn: Callable[[dict[str, Any]], dict[str, Any]] | None = None


BINARY_SENSOR_TYPES: tuple[UnifiInsightsBinarySensorEntityDescription, ...] = (
    UnifiInsightsBinarySensorEntityDescription(
        key="storage_degraded",
        translation_key="storage_degraded",
        device_class=BinarySensorDeviceClass.PROBLEM,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda data: normalize_nvr_storage(data).degraded,
        device_type=DEVICE_TYPE_NVR,
        entity_type="protect",
        capability_fn=lambda data: normalize_nvr_storage(data).degraded is not None,
    ),
    UnifiInsightsBinarySensorEntityDescription(
        key="storage_nearly_full",
        translation_key="storage_nearly_full",
        device_class=BinarySensorDeviceClass.PROBLEM,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda data: normalize_nvr_storage(data).nearly_full,
        device_type=DEVICE_TYPE_NVR,
        entity_type="protect",
        capability_fn=lambda data: normalize_nvr_storage(data).nearly_full is not None,
    ),
    # Network device status
    UnifiInsightsBinarySensorEntityDescription(
        key="device_status",
        translation_key="device_status",
        device_class=BinarySensorDeviceClass.CONNECTIVITY,
        entity_category=EntityCategory.DIAGNOSTIC,
        facts_fn=lambda facts: (
            None if facts.online_state == "unknown" else facts.online_state == "online"
        ),
        entity_type="device",
    ),
    # WAN status (gateway devices only)
    UnifiInsightsBinarySensorEntityDescription(
        key="wan_status",
        translation_key="wan_status",
        device_class=BinarySensorDeviceClass.CONNECTIVITY,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=wan_status_value,
        entity_type="device",
    ),
    # Active WAN link (gateway devices only, backed by uplink.up)
    UnifiInsightsBinarySensorEntityDescription(
        key="active_wan_link",
        translation_key="active_wan_link",
        device_class=BinarySensorDeviceClass.CONNECTIVITY,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=active_wan_link_value,
        entity_type="device",
    ),
    # Gateway speedtest in progress (gateway devices only)
    UnifiInsightsBinarySensorEntityDescription(
        key="speedtest_in_progress",
        translation_key="speedtest_in_progress",
        device_class=BinarySensorDeviceClass.RUNNING,
        entity_category=EntityCategory.DIAGNOSTIC,
        entity_registry_enabled_default=False,
        snapshot_fn=speedtest_in_progress_value,
        entity_type="device",
    ),
    # Camera motion detection - uses isMotionDetected from API
    UnifiInsightsBinarySensorEntityDescription(
        key="camera_motion",
        translation_key="camera_motion",
        device_class=BinarySensorDeviceClass.MOTION,
        value_fn=lambda device: (
            device.get("isMotionDetected", False)
            or (
                device.get("lastMotionStart") is not None
                and device.get("lastMotionEnd") is None
            )
        ),
        device_type=DEVICE_TYPE_CAMERA,
        entity_type="protect",
    ),
    # Camera person detection - uses helper to check feature flags and active detection
    UnifiInsightsBinarySensorEntityDescription(
        key="camera_person_detection",
        translation_key="camera_person_detection",
        device_class=BinarySensorDeviceClass.MOTION,
        value_fn=lambda device: _is_smart_detect_active(device, SMART_DETECT_PERSON),
        device_type=DEVICE_TYPE_CAMERA,
        entity_type="protect",
    ),
    # Camera vehicle detection
    UnifiInsightsBinarySensorEntityDescription(
        key="camera_vehicle_detection",
        translation_key="camera_vehicle_detection",
        device_class=BinarySensorDeviceClass.MOTION,
        value_fn=lambda device: _is_smart_detect_active(device, SMART_DETECT_VEHICLE),
        device_type=DEVICE_TYPE_CAMERA,
        entity_type="protect",
    ),
    # Camera animal detection
    UnifiInsightsBinarySensorEntityDescription(
        key="camera_animal_detection",
        translation_key="camera_animal_detection",
        device_class=BinarySensorDeviceClass.MOTION,
        value_fn=lambda device: _is_smart_detect_active(device, SMART_DETECT_ANIMAL),
        device_type=DEVICE_TYPE_CAMERA,
        entity_type="protect",
    ),
    # Camera package detection
    UnifiInsightsBinarySensorEntityDescription(
        key="camera_package_detection",
        translation_key="camera_package_detection",
        device_class=BinarySensorDeviceClass.MOTION,
        value_fn=lambda device: _is_smart_detect_active(device, SMART_DETECT_PACKAGE),
        device_type=DEVICE_TYPE_CAMERA,
        entity_type="protect",
    ),
    # Camera doorbell ring
    UnifiInsightsBinarySensorEntityDescription(
        key="camera_doorbell_ring",
        translation_key="camera_doorbell_ring",
        device_class=BinarySensorDeviceClass.OCCUPANCY,
        value_fn=is_doorbell_ring_active,
        device_type=DEVICE_TYPE_CAMERA,
        entity_type="protect",
    ),
    # Camera microphone status (read-only)
    UnifiInsightsBinarySensorEntityDescription(
        key="camera_microphone",
        translation_key="camera_microphone",
        device_type=DEVICE_TYPE_CAMERA,
        entity_type="protect",
        entity_category=EntityCategory.DIAGNOSTIC,
        capability_fn=_camera_has_mic,
        value_fn=lambda device: bool(
            device.get("isMicEnabled")
            if device.get("isMicEnabled") is not None
            else device.get("micEnabled", False)
        ),
    ),
    # Sensor motion detection
    UnifiInsightsBinarySensorEntityDescription(
        key="sensor_motion",
        translation_key="sensor_motion",
        device_class=BinarySensorDeviceClass.MOTION,
        value_fn=lambda device: get_field(
            device,
            "isMotionDetected",
            "is_motion_detected",
            "motion_detected",
            default=False,
        ),
        device_type=DEVICE_TYPE_SENSOR,
        entity_type="protect",
        capability_fn=lambda data: (
            get_field(data, "mountType", "mount_type", default="") == "motion"
            or get_field(data, "isMotionDetected", "is_motion_detected") is not None
        ),
    ),
    # Sensor door/window status
    UnifiInsightsBinarySensorEntityDescription(
        key="sensor_door",
        translation_key="sensor_door",
        device_class=BinarySensorDeviceClass.DOOR,
        value_fn=lambda device: get_field(
            device, "isOpened", "is_opened", "opened", default=False
        ),
        device_type=DEVICE_TYPE_SENSOR,
        entity_type="protect",
        capability_fn=lambda data: (
            get_field(data, "mountType", "mount_type", default="") in ("door", "window")
            or get_field(data, "isOpened", "is_opened") is not None
        ),
    ),
    # Sensor tamper detection
    UnifiInsightsBinarySensorEntityDescription(
        key="sensor_tamper",
        translation_key="sensor_tamper",
        device_class=BinarySensorDeviceClass.TAMPER,
        value_fn=lambda device: get_field(
            device,
            "isTamperingDetected",
            "is_tampering_detected",
            "tampering_detected",
            default=False,
        ),
        device_type=DEVICE_TYPE_SENSOR,
        entity_type="protect",
    ),
    # Sensor leak detection - internal contacts (USL-Leak, USL-Environmental)
    UnifiInsightsBinarySensorEntityDescription(
        key="sensor_leak",
        translation_key="sensor_leak",
        device_class=BinarySensorDeviceClass.MOISTURE,
        value_fn=_is_internal_leak_detected,
        device_type=DEVICE_TYPE_SENSOR,
        entity_type="protect",
        capability_fn=_supports_internal_leak,
    ),
    # Sensor leak detection - external probe (second waterLeak channel)
    UnifiInsightsBinarySensorEntityDescription(
        key="sensor_leak_external",
        translation_key="sensor_leak_external",
        device_class=BinarySensorDeviceClass.MOISTURE,
        value_fn=_is_external_leak_detected,
        device_type=DEVICE_TYPE_SENSOR,
        entity_type="protect",
        capability_fn=_supports_external_leak,
    ),
    # Sensor mounted incorrectly problem detection
    UnifiInsightsBinarySensorEntityDescription(
        key="sensor_mounted_incorrectly",
        translation_key="sensor_mounted_incorrectly",
        device_class=BinarySensorDeviceClass.PROBLEM,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=_is_mounted_incorrectly,
        device_type=DEVICE_TYPE_SENSOR,
        entity_type="protect",
        capability_fn=lambda data: isinstance(
            get_field(data, "isMountedIncorrectly", "is_mounted_incorrectly"), bool
        ),
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: UnifiInsightsConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up binary sensors for UniFi Insights integration."""
    _ = hass
    coordinator: UnifiInsightsFacadeCoordinator = config_entry.runtime_data.coordinator
    known_sensor_keys: set[tuple[Any, ...]] = set()

    @callback
    def async_discover_binary_sensors() -> None:
        """Discover and add new binary sensors."""
        snapshot: Mapping[str, Any] = coordinator.data
        if not snapshot or not isinstance(snapshot, dict):
            return

        entities: list[BinarySensorEntity] = []

        # Add binary sensors for each device in each site
        devices_by_site = section_by_site(coordinator.data, "devices") or {}
        for site_id, devices in devices_by_site.items():
            site_data = site_record(coordinator.data, site_id)
            site_name = (
                (site_data.get("meta") or {}).get("name", site_id)
                if site_data
                else site_id
            )

            _LOGGER.debug(
                "Processing site %s (%s) with %d devices",
                site_id,
                site_name,
                len(devices),
            )

            for device_id, device_data in devices.items():
                device_name = device_data.get("name", device_id)
                facts = device_facts(coordinator.data, site_id, device_id)
                is_gateway = facts is not None and facts.kind == "gateway"

                _LOGGER.debug(
                    "Creating binary sensors for device %s (%s) in site %s (%s)",
                    device_id,
                    device_name,
                    site_id,
                    site_name,
                )

                for description in BINARY_SENSOR_TYPES:
                    if description.entity_type == "device":
                        # Skip gateway-only WAN / speedtest sensors on other devices
                        if (
                            description.key
                            in (
                                "wan_status",
                                "active_wan_link",
                                "speedtest_in_progress",
                            )
                            and not is_gateway
                        ):
                            _LOGGER.debug(
                                "Skipping %s sensor for non-gateway device %s (%s)",
                                description.key,
                                device_id,
                                device_name,
                            )
                            continue
                        if (
                            description.key == "active_wan_link"
                            and active_wan_link_value(device_data) is None
                        ):
                            continue

                        key = (site_id, device_id, description.key)
                        if key in known_sensor_keys:
                            continue
                        known_sensor_keys.add(key)
                        entities.append(
                            UnifiInsightsBinarySensor(
                                coordinator=coordinator,
                                description=description,
                                site_id=site_id,
                                device_id=device_id,
                            )
                        )

                # SFP module binary sensors for ports with SFP media type,
                # from the same port source as the port sensors.
                for port in facts.ports if facts is not None else ():
                    media = port.record.get("media", "")
                    if not isinstance(media, str) or not media.startswith("SFP"):
                        continue
                    port_idx = _sfp_port_index(port)
                    if port_idx is None:
                        continue
                    sfp_key = (site_id, device_id, port_idx, "sfp_present")
                    if sfp_key in known_sensor_keys:
                        continue
                    known_sensor_keys.add(sfp_key)
                    entities.append(
                        UnifiPortBinarySensor(
                            coordinator=coordinator,
                            site_id=site_id,
                            device_id=device_id,
                            port_idx=port_idx,
                            port_label=get_port_label(port.record, port_idx),
                        )
                    )

                # Per-WAN connectivity (merged legacy WAN data) and multi-WAN
                # physical link diagnostic sensors.
                valid_wans = valid_wan_entries(device_data)
                is_multi_wan = len(valid_wans) > 1
                for wan in valid_wans:
                    wan_id: str = wan["key"]
                    raw_name = wan.get("name")
                    wan_link_name = (
                        raw_name
                        if isinstance(raw_name, str) and raw_name
                        else wan_id.upper()
                    )
                    wan_key = (site_id, device_id, wan_id, "wan_link")
                    if wan_key not in known_sensor_keys:
                        known_sensor_keys.add(wan_key)
                        entities.append(
                            UnifiInsightsWanLinkBinarySensor(
                                coordinator=coordinator,
                                site_id=site_id,
                                device_id=device_id,
                                wan_key=wan_id,
                                wan_name=wan_link_name,
                            )
                        )
                    if is_multi_wan:
                        phys_key = (
                            site_id,
                            device_id,
                            wan_id,
                            "wan_physical_link",
                        )
                        if phys_key not in known_sensor_keys:
                            known_sensor_keys.add(phys_key)
                            entities.append(
                                UnifiInsightsWanPhysicalLinkBinarySensor(
                                    coordinator=coordinator,
                                    site_id=site_id,
                                    device_id=device_id,
                                    wan_key=wan_id,
                                    wan_name=wan_display_label(wan),
                                )
                            )

                entities.extend(
                    discover_storage_binary_sensors(
                        coordinator,
                        site_id,
                        device_id,
                        device_data,
                        known_sensor_keys,
                    )
                )

                # Site-to-site VPN tunnels, one sensor each, on the gateway.
                # Devices reporting WAN links route traffic even when their
                # model/features are not recognised.
                tunnels = site_section(coordinator.data, "site_vpns", site_id)
                if tunnels is not None and (is_gateway or valid_wans):
                    for tunnel_id, tunnel in tunnels.items():
                        if not tunnel.get("enabled", True):
                            continue
                        vpn_key = (site_id, "site_to_site_vpn", tunnel_id)
                        if vpn_key in known_sensor_keys:
                            continue
                        known_sensor_keys.add(vpn_key)
                        entities.append(
                            UnifiInsightsSiteToSiteVpnBinarySensor(
                                coordinator=coordinator,
                                site_id=site_id,
                                device_id=device_id,
                                tunnel_id=tunnel_id,
                                tunnel_name=tunnel.get("name") or tunnel_id,
                            )
                        )

        # Add binary sensors for Protect devices
        if coordinator.protect_client:
            # Add camera binary sensors
            cameras = protect_collection(coordinator.data, "cameras") or {}
            for camera_id, camera_data in cameras.items():
                camera_name = camera_data.get("name", camera_id)

                _LOGGER.debug(
                    "Creating binary sensors for camera %s (%s)",
                    camera_id,
                    camera_name,
                )

                for description in BINARY_SENSOR_TYPES:
                    if (
                        description.entity_type == "protect"
                        and description.device_type == DEVICE_TYPE_CAMERA
                        and (
                            description.capability_fn is None
                            or description.capability_fn(camera_data)
                        )
                    ):
                        # Skip doorbell sensors for non-doorbell cameras
                        if description.key in [
                            "camera_package_detection",
                            "camera_doorbell_ring",
                        ] and not _is_doorbell_camera(camera_data):
                            _LOGGER.debug(
                                "Skipping %s sensor for non-doorbell camera %s (%s)",
                                description.key,
                                camera_id,
                                camera_name,
                            )
                            continue

                        cam_key = (camera_id, description.key)
                        if cam_key in known_sensor_keys:
                            continue
                        known_sensor_keys.add(cam_key)
                        sensor_cls = (
                            UnifiProtectDoorbellBinarySensor
                            if description.key == "camera_doorbell_ring"
                            else UnifiProtectBinarySensor
                        )
                        entities.append(
                            sensor_cls(
                                coordinator=coordinator,
                                description=description,
                                device_id=camera_id,
                            )
                        )

            # Add sensor binary sensors
            sensors = protect_collection(coordinator.data, "sensors") or {}
            for sensor_id, sensor_data in sensors.items():
                sensor_name = sensor_data.get("name", sensor_id)

                _LOGGER.debug(
                    "Creating binary sensors for sensor %s (%s)",
                    sensor_id,
                    sensor_name,
                )

                for description in BINARY_SENSOR_TYPES:
                    if (
                        description.entity_type == "protect"
                        and description.device_type == DEVICE_TYPE_SENSOR
                        and (
                            description.capability_fn is None
                            or description.capability_fn(sensor_data)
                        )
                    ):
                        s_key = (sensor_id, description.key)
                        if s_key in known_sensor_keys:
                            continue
                        known_sensor_keys.add(s_key)
                        entities.append(
                            UnifiProtectBinarySensor(
                                coordinator=coordinator,
                                description=description,
                                device_id=sensor_id,
                            )
                        )

        if coordinator.protect_client:
            nvrs = protect_collection(coordinator.data, "nvrs") or {}
            for nvr_id, nvr_data in nvrs.items():
                for description in BINARY_SENSOR_TYPES:
                    if (
                        description.device_type != DEVICE_TYPE_NVR
                        or description.capability_fn is None
                        or not description.capability_fn(nvr_data)
                    ):
                        continue
                    nvr_key = (nvr_id, description.key)
                    if nvr_key in known_sensor_keys:
                        continue
                    known_sensor_keys.add(nvr_key)
                    entities.append(
                        UnifiProtectBinarySensor(coordinator, description, nvr_id)
                    )

        # Add Protect alarm hub, link station and fob binary sensors
        entities.extend(
            discover_protect_security_binary_sensors(coordinator, known_sensor_keys)
        )

        if entities:
            _LOGGER.info("Adding %d UniFi Insights binary sensors", len(entities))
            async_add_entities(entities)

    async_discover_binary_sensors()
    config_entry.async_on_unload(
        coordinator.async_add_listener(async_discover_binary_sensors)
    )

    if mobility_coordinator := config_entry.runtime_data.mobility_coordinator:
        async_setup_mobility_binary_sensors(
            hass, config_entry, mobility_coordinator, async_add_entities
        )

    drive_coordinator = getattr(config_entry.runtime_data, "drive_coordinator", None)
    if isinstance(drive_coordinator, UnifiInsightsDriveCoordinator):
        async_setup_drive_binary_sensors(
            hass, config_entry, drive_coordinator, async_add_entities
        )
    else:
        # Drive found by a re-check after setup is added without a reload.
        @callback
        def _async_add_drive(coordinator: UnifiInsightsDriveCoordinator) -> None:
            async_setup_drive_binary_sensors(
                hass, config_entry, coordinator, async_add_entities
            )

        config_entry.async_on_unload(
            async_dispatcher_connect(
                hass, drive_ready_signal(config_entry.entry_id), _async_add_drive
            )
        )


class UnifiInsightsBinarySensor(UnifiInsightsEntity, BinarySensorEntity):
    """Representation of a UniFi Insights Binary Sensor."""

    entity_description: UnifiInsightsBinarySensorEntityDescription

    def __init__(
        self,
        coordinator: UnifiInsightsFacadeCoordinator,
        description: UnifiInsightsBinarySensorEntityDescription,
        site_id: str,
        device_id: str,
    ) -> None:
        """Initialize the binary sensor."""
        super().__init__(coordinator, description, site_id, device_id)

        _LOGGER.debug(
            "Initializing binary sensor %s for device %s in site %s",
            description.key,
            device_id,
            site_id,
        )

    @property
    def is_on(self) -> bool | None:
        """Return true if the binary sensor is on."""
        device = network_device(self.coordinator.data, self._site_id, self._device_id)
        if not device or not isinstance(device, dict):
            _LOGGER.debug(
                "No device data for binary sensor %s (device %s in site %s)",
                self.entity_description.key,
                self._device_id,
                self._site_id,
            )
            return None

        if self.entity_description.snapshot_fn is not None:
            return self.entity_description.snapshot_fn(
                self.coordinator.data, self._site_id, self._device_id
            )
        if self.entity_description.facts_fn is not None:
            facts = self.device_facts
            return self.entity_description.facts_fn(facts) if facts else None
        if self.entity_description.value_fn is not None:
            return self.entity_description.value_fn(device)
        return None


class UnifiProtectBinarySensor(UnifiProtectEntity, BinarySensorEntity):
    """Representation of a UniFi Protect Binary Sensor."""

    entity_description: UnifiInsightsBinarySensorEntityDescription

    def __init__(
        self,
        coordinator: UnifiInsightsFacadeCoordinator,
        description: UnifiInsightsBinarySensorEntityDescription,
        device_id: str,
        *,
        device_type: str | None = None,
    ) -> None:
        """Initialize the binary sensor; security devices pass their device type."""
        super().__init__(
            coordinator,
            device_type or description.device_type or "",
            device_id,
            description.key,
        )
        self.entity_description = description

        # Update initial state
        self._update_from_data()

    @property
    def available(self) -> bool:
        """
        Return True if entity is available.

        An NVR has no required state field, so its problems are gated on each
        explicit signal; missing telemetry stays unavailable.
        """
        if self._device_type != DEVICE_TYPE_NVR:
            return super().available
        data = self.device_data
        return (
            owner_available(self.coordinator.data, "protect")
            and data is not None
            and bool(data)
            and data.get("state") not in ("DISCONNECTED", "DISCONNECTING")
            and self.is_on is not None
        )

    @property
    def is_on(self) -> bool | None:
        """Return true if the binary sensor is on."""
        device_data = self.device_data
        if not device_data:
            return None

        if self.entity_description.value_fn is not None:
            return self.entity_description.value_fn(device_data)
        return None

    def _update_from_data(self) -> None:
        """Update entity from data."""
        device_data = self.device_data
        if not device_data:
            return

        if self.entity_description.attributes_fn is not None:
            self._attr_extra_state_attributes = self.entity_description.attributes_fn(
                device_data
            )
            return

        # Get device name for attributes
        device_name = device_data.get(
            "name", f"UniFi {self._device_type.capitalize()} {self._device_id}"
        )

        if self.entity_description.key == "camera_microphone":
            self._attr_extra_state_attributes = {}
        elif self._device_type == DEVICE_TYPE_CAMERA:
            self._attr_extra_state_attributes = {
                ATTR_CAMERA_ID: self._device_id,
                ATTR_CAMERA_NAME: device_name,
                ATTR_LAST_MOTION: device_data.get("lastMotion", 0),
            }
        elif self._device_type == DEVICE_TYPE_SENSOR:
            self._attr_extra_state_attributes = {
                ATTR_SENSOR_ID: self._device_id,
                ATTR_SENSOR_NAME: device_name,
                ATTR_SENSOR_MOTION_DETECTED: device_data.get("isMotionDetected", False),
                ATTR_SENSOR_MOTION_DETECTED_AT: device_data.get("motionDetectedAt", 0),
                ATTR_SENSOR_IS_OPENED: device_data.get("isOpened", False),
                ATTR_SENSOR_OPEN_STATUS_CHANGED_AT: device_data.get(
                    "openStatusChangedAt", 0
                ),
                ATTR_SENSOR_TAMPER_DETECTED: device_data.get(
                    "isTamperingDetected", False
                ),
                ATTR_SENSOR_TAMPER_DETECTED_AT: device_data.get(
                    "tamperingDetectedAt", 0
                ),
                ATTR_SENSOR_LEAK_DETECTED: _is_internal_leak_detected(device_data),
                ATTR_SENSOR_LEAK_DETECTED_AT: device_data.get("leakDetectedAt", 0),
                ATTR_SENSOR_EXTERNAL_LEAK_DETECTED: _is_external_leak_detected(
                    device_data
                ),
                ATTR_SENSOR_EXTERNAL_LEAK_DETECTED_AT: device_data.get(
                    "externalLeakDetectedAt", 0
                ),
            }


class UnifiProtectDoorbellBinarySensor(UnifiProtectBinarySensor):
    """
    Doorbell ring binary sensor with automatic turn-off for bounded rings.

    Protect 7.4.119+ can send a single ``ring`` frame whose ``end`` timestamp
    is already populated (~10 s after ``start``) with no follow-up frame when
    the ring expires. This subclass schedules a one-shot point-in-time
    callback so the binary sensor turns off automatically once the active
    deadline passes (#640).
    """

    def __init__(
        self,
        coordinator: UnifiInsightsFacadeCoordinator,
        description: UnifiInsightsBinarySensorEntityDescription,
        device_id: str,
        *,
        device_type: str | None = None,
    ) -> None:
        """Initialize the doorbell ring binary sensor."""
        self._unsub_ring_timer: CALLBACK_TYPE | None = None
        self._scheduled_ring_until: float | None = None
        self._expired_ring_until: float | None = None
        super().__init__(coordinator, description, device_id, device_type=device_type)

    @property
    def is_on(self) -> bool | None:
        """Return True while the doorbell ring is active."""
        device_data = self.device_data
        if not device_data:
            return None
        active_until = doorbell_ring_active_until(device_data)
        if (
            active_until is not None
            and self._expired_ring_until is not None
            and active_until == self._expired_ring_until
        ):
            return False
        return super().is_on

    async def async_added_to_hass(self) -> None:
        """Register cleanup and sync timer if a bounded ring is already active."""
        await super().async_added_to_hass()
        self.async_on_remove(self._cancel_ring_timer)
        self._sync_ring_timer()

    @callback
    def async_entity_id_changed(self, old_entity_id: str) -> None:
        """Opt in to HA 2026.11+ in-place entity_id updates."""
        super().async_entity_id_changed(old_entity_id)

    @callback
    def _cancel_ring_timer(self) -> None:
        """Cancel any pending auto-off timer."""
        if self._unsub_ring_timer is not None:
            self._unsub_ring_timer()
            self._unsub_ring_timer = None
        self._scheduled_ring_until = None

    @callback
    def _sync_ring_timer(self) -> None:
        """Schedule or clear the auto-off callback for a bounded ring."""
        hass: HomeAssistant | None = getattr(self, "hass", None)
        if hass is None:
            return
        device_data = self.device_data
        active_until = (
            doorbell_ring_active_until(device_data)
            if isinstance(device_data, Mapping)
            else None
        )
        if active_until != self._expired_ring_until:
            self._expired_ring_until = None
        if (
            active_until is None
            or active_until == self._expired_ring_until
            or active_until <= dt_util.utcnow().timestamp()
        ):
            self._cancel_ring_timer()
            return
        if self._scheduled_ring_until == active_until:
            return
        self._cancel_ring_timer()
        self._scheduled_ring_until = active_until
        self._unsub_ring_timer = async_track_point_in_time(
            hass,
            self._async_ring_expired,
            datetime.fromtimestamp(active_until, tz=UTC),
        )

    @callback
    def _async_ring_expired(self, _now: datetime) -> None:
        """Write updated state once a bounded ring window has elapsed."""
        expired_until = self._scheduled_ring_until
        self._unsub_ring_timer = None
        self._scheduled_ring_until = None
        self._expired_ring_until = expired_until
        self.async_write_ha_state()

    @callback
    def _handle_coordinator_update(self) -> None:
        """Sync the bounded ring timer alongside coordinator state updates."""
        self._sync_ring_timer()
        super()._handle_coordinator_update()


def _sfp_port_index(port: NetworkPortFacts) -> Any:
    """
    Return the raw index an SFP presence sensor is keyed on.

    It is ``idx or port_idx`` exactly as the record spells it, unconverted:
    it is part of the unique ID (``"03"`` stays ``03``). A falsy ``idx`` falls
    through to ``port_idx``, so a port whose only index is 0 is not discovered.
    """
    return port.record.get("idx") or port.record.get("port_idx")


class UnifiPortBinarySensor(UnifiInsightsEntity, BinarySensorEntity):
    """Binary sensor indicating whether an SFP module is inserted."""

    def __init__(
        self,
        coordinator: UnifiInsightsFacadeCoordinator,
        site_id: str,
        device_id: str,
        port_idx: Any,
        port_label: str,
    ) -> None:
        """Initialize the SFP module binary sensor."""
        desc = UnifiInsightsBinarySensorEntityDescription(
            key=f"port_sfp_present_{port_idx}",
            translation_key="port_sfp_present",
            device_class=BinarySensorDeviceClass.CONNECTIVITY,
            entity_category=EntityCategory.DIAGNOSTIC,
            entity_type="device",
        )
        super().__init__(coordinator, desc, site_id, device_id)
        self.entity_description = desc
        self._port_idx = port_idx
        label = port_label or f"Port {port_idx}"
        self._attr_translation_placeholders = {"port_label": label}
        self._attr_unique_id = f"{device_id}_port_sfp_present_{port_idx}"
        self._attr_entity_category = EntityCategory.DIAGNOSTIC

    def _find_port_data(self) -> dict[str, Any] | None:
        """Find port data for this sensor's raw port index."""
        facts = self.device_facts
        for port in facts.ports if facts is not None else ():
            if _sfp_port_index(port) == self._port_idx:
                return dict(port.record)
        return None

    @property
    def is_on(self) -> bool | None:
        """Return True if SFP module is inserted."""
        port = self._find_port_data()
        if port is None:
            return None
        return bool(port.get("sfp_found", False))

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        """Return SFP module details."""
        port = self._find_port_data()
        if not port or not port.get("sfp_found"):
            return None
        attrs: dict[str, Any] = {}
        for key, label in (
            ("sfp_part", "module"),
            ("sfp_vendor", "vendor"),
            ("sfp_serial", "serial"),
            ("sfp_compliance", "type"),
        ):
            val = port.get(key)
            if val:
                attrs[label] = val
        return attrs or None


def _find_device_wan(
    coordinator_data: Mapping[str, Any],
    site_id: str,
    device_id: str,
    wan_key: str,
) -> Mapping[str, Any] | None:
    """Return one merged WAN record for a gateway device, or None."""
    device_data = network_device(coordinator_data, site_id, device_id) or {}
    wans = device_data.get("wans")
    if not isinstance(wans, list):
        return None
    for wan in wans:
        if isinstance(wan, Mapping) and wan.get("key") == wan_key:
            return wan
    return None


class UnifiInsightsWanLinkBinarySensor(UnifiInsightsEntity, BinarySensorEntity):
    """Connectivity of one gateway WAN connection (DHCP, static or PPPoE)."""

    def __init__(
        self,
        coordinator: UnifiInsightsFacadeCoordinator,
        site_id: str,
        device_id: str,
        wan_key: str,
        wan_name: str,
    ) -> None:
        """Initialize the WAN link binary sensor."""
        desc = UnifiInsightsBinarySensorEntityDescription(
            key=f"wan_link_{wan_key}",
            translation_key="wan_link",
            device_class=BinarySensorDeviceClass.CONNECTIVITY,
            entity_type="device",
        )
        super().__init__(coordinator, desc, site_id, device_id)
        self._wan_key = wan_key
        self._attr_translation_placeholders = {"wan_name": wan_name}

    def _find_wan(self) -> Mapping[str, Any] | None:
        """Return this sensor's WAN link from coordinator data."""
        return _find_device_wan(
            self.coordinator.data, self._site_id, self._device_id, self._wan_key
        )

    @property
    def is_on(self) -> bool | None:
        """Return True when the WAN link is connected."""
        wan = self._find_wan()
        if wan is None:
            return None
        if wan.get("up") is False:
            return False
        return bool(wan.get("connected"))

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        """Return WAN link details."""
        wan = self._find_wan()
        if wan is None:
            return None
        return {key: wan.get(key) for key in ("status", "alive", "ip")}


class UnifiInsightsWanPhysicalLinkBinarySensor(UnifiInsightsEntity, BinarySensorEntity):
    """Physical link state (cable/SFP link) of one WAN on a multi-WAN gateway."""

    def __init__(
        self,
        coordinator: UnifiInsightsFacadeCoordinator,
        site_id: str,
        device_id: str,
        wan_key: str,
        wan_name: str,
    ) -> None:
        """Initialize the WAN physical link binary sensor."""
        desc = UnifiInsightsBinarySensorEntityDescription(
            key=f"wan_physical_link_{wan_key}",
            translation_key="wan_physical_link",
            device_class=BinarySensorDeviceClass.CONNECTIVITY,
            entity_category=EntityCategory.DIAGNOSTIC,
            entity_registry_enabled_default=False,
            entity_type="device",
        )
        super().__init__(coordinator, desc, site_id, device_id)
        self._wan_key = wan_key
        self._attr_translation_placeholders = {"wan_name": wan_name}

    @property
    def is_on(self) -> bool | None:
        """Return True when the WAN interface has an active physical link."""
        wan = _find_device_wan(
            self.coordinator.data, self._site_id, self._device_id, self._wan_key
        )
        if wan is None:
            return None
        up = wan.get("up")
        return up if isinstance(up, bool) else None


class UnifiInsightsSiteToSiteVpnBinarySensor(UnifiInsightsEntity, BinarySensorEntity):
    """
    Connection state of one site-to-site VPN tunnel, shown on the gateway.

    State comes from the v2 ``vpn/connections`` list, which carries one entry
    per live VPN keyed by the tunnel's networkconf id. A tunnel that is not in
    the list, or is listed with a status other than CONNECTED, is off.
    """

    _facade_owner = None  # Reads both the Config and Device coordinators.

    def __init__(
        self,
        coordinator: UnifiInsightsFacadeCoordinator,
        site_id: str,
        device_id: str,
        tunnel_id: str,
        tunnel_name: str,
    ) -> None:
        """Initialize the site-to-site VPN tunnel binary sensor."""
        desc = UnifiInsightsBinarySensorEntityDescription(
            key=f"site_to_site_vpn_{tunnel_id}",
            translation_key="site_to_site_vpn",
            device_class=BinarySensorDeviceClass.CONNECTIVITY,
            entity_type="device",
        )
        super().__init__(coordinator, desc, site_id, device_id)
        self._tunnel_id = tunnel_id
        self._attr_translation_placeholders = {"tunnel_name": tunnel_name}

    def _tunnel(self) -> dict[str, Any] | None:
        """Return this tunnel's configuration, if it still exists."""
        tunnel = rule_record(
            self.coordinator.data, "site_vpns", self._site_id, self._tunnel_id
        )
        return tunnel if isinstance(tunnel, dict) else None

    def _connections(self) -> dict[str, Any] | None:
        """Return the site's live VPN connections, or None when unknown."""
        connections = self.coordinator.data.get("vpn_connections")
        site = connections.get(self._site_id) if isinstance(connections, dict) else None
        return site if isinstance(site, dict) else None

    @property
    def available(self) -> bool:
        """Return False once the tunnel is removed from the console."""
        return bool(super().available and self._tunnel() is not None)

    @property
    def is_on(self) -> bool | None:
        """Return True while the tunnel is connected."""
        connections = self._connections()
        if connections is None:
            return None
        connection = connections.get(self._tunnel_id)
        return (
            isinstance(connection, dict)
            and str(connection.get("status") or "").upper() == "CONNECTED"
        )

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        """Return the tunnel's type and raw connection status."""
        tunnel = self._tunnel() or {}
        connections = self._connections()
        connection = connections.get(self._tunnel_id) if connections else None
        return {
            "vpn_type": tunnel.get("vpn_type"),
            "status": connection.get("status")
            if isinstance(connection, dict)
            else None,
        }


# --- Mobility ----------------------------------------------------------------

CONNECTIVITY_DESCRIPTION = BinarySensorEntityDescription(
    key="connectivity",
    translation_key="mobility_connectivity",
    device_class=BinarySensorDeviceClass.CONNECTIVITY,
)


class UnifiMobilityConnectivitySensor(UnifiMobilityRouterEntity, BinarySensorEntity):
    """Whether a Mobility router is connected to the cloud."""

    @property
    def is_on(self) -> bool | None:
        """Return True if the router is connected."""
        router = self.router
        return router.get("state") == MOBILITY_ROUTER_CONNECTED if router else None


@callback
def async_setup_mobility_binary_sensors(
    hass: HomeAssistant,
    entry: ConfigEntry,
    coordinator: UnifiInsightsMobilityCoordinator,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Mobility router connectivity sensors."""
    async_add_mobility_router_entities(
        hass,
        entry,
        coordinator,
        async_add_entities,
        lambda device_id, workspace_device_id: [
            UnifiMobilityConnectivitySensor(
                coordinator, CONNECTIVITY_DESCRIPTION, device_id, workspace_device_id
            )
        ],
    )


# --- Storage -----------------------------------------------------------------

STORAGE_NEARLY_FULL_DESCRIPTION = BinarySensorEntityDescription(
    key="storage_nearly_full",
    translation_key="storage_nearly_full",
    device_class=BinarySensorDeviceClass.PROBLEM,
    entity_category=EntityCategory.DIAGNOSTIC,
)


class UnifiStorageNearlyFullBinarySensor(UnifiInsightsEntity, BinarySensorEntity):
    """On when a persistent filesystem of a UniFi device is nearly full."""

    def __init__(
        self,
        coordinator: UnifiInsightsFacadeCoordinator,
        site_id: str,
        device_id: str,
    ) -> None:
        """Initialize the binary sensor."""
        super().__init__(
            coordinator, STORAGE_NEARLY_FULL_DESCRIPTION, site_id, device_id
        )

    @property
    def available(self) -> bool:
        """Return False when the device reports no persistent storage."""
        return bool(super().available and persistent_storage_mounts(self.device_data))

    @property
    def is_on(self) -> bool | None:
        """Return True when the fullest persistent mount reaches the threshold."""
        fullest = fullest_persistent_storage_mount(self.device_data)
        if fullest is None:
            return None
        return fullest[1] >= STORAGE_NEARLY_FULL_PERCENT

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return the threshold and the fullest persistent mount."""
        attributes: dict[str, Any] = {"threshold_percent": STORAGE_NEARLY_FULL_PERCENT}
        fullest = fullest_persistent_storage_mount(self.device_data)
        if fullest is not None:
            attributes["fullest_mount"] = fullest[0]["mount_point"]
            attributes["fullest_used_percent"] = fullest[1]
        return attributes


def discover_storage_binary_sensors(
    coordinator: UnifiInsightsFacadeCoordinator,
    site_id: str,
    device_id: str,
    device_data: dict[str, Any],
    known_keys: set[tuple[Any, ...]],
) -> list[BinarySensorEntity]:
    """Return the nearly-full sensor for a device with persistent storage."""
    key = (site_id, device_id, STORAGE_NEARLY_FULL_DESCRIPTION.key)
    if key in known_keys or not persistent_storage_mounts(device_data):
        return []
    known_keys.add(key)
    return [UnifiStorageNearlyFullBinarySensor(coordinator, site_id, device_id)]


# --- Protect security devices ------------------------------------------------


def _tamper_state(data: dict[str, Any]) -> bool | None:
    """
    Map ``alarmHub.deviceTamperStatus`` to on/off.

    The field is optional. Missing or unrecognized reads as unknown: falling
    through to off would report "not tampered", a false all-clear.
    """
    status = (nested_dict(data, "alarmHub") or {}).get("deviceTamperStatus")
    if status == "tampered":
        return True
    if status == "restored":
        return False
    return None


def _thread_problem(data: dict[str, Any]) -> bool | None:
    """Map the Thread network status to a PROBLEM state (error is on)."""
    status = (thread_network(data) or {}).get("status")
    if status == "error":
        return True
    if status == "ready":
        return False
    return None


def _keypad_flag(data: dict[str, Any], key: str) -> bool | None:
    """Return a boolean keypad setting, or None when absent or not a bool."""
    value = (nested_dict(data, "keypadSettings") or {}).get(key)
    return value if isinstance(value, bool) else None


def _keypad_beep(data: dict[str, Any]) -> bool | None:
    """Return whether a keypress beeps."""
    return _keypad_flag(data, "beepEnabled")


def _keypad_arm_indicator(data: dict[str, Any]) -> bool | None:
    """Return whether the Arm key blinks while its profile is armed (7.4.112)."""
    return _keypad_flag(data, "armIndicatorEnabled")


def _keypad_night_indicator(data: dict[str, Any]) -> bool | None:
    """Return whether the Night key blinks while its profile is armed (7.4.112)."""
    return _keypad_flag(data, "nightIndicatorEnabled")


def _tamper_attributes(data: dict[str, Any]) -> dict[str, Any]:
    """Return the latest tamper event's user and time (ISO 8601, UTC)."""
    user = data.get("_lastTamperUser")
    at = data.get("_lastTamperAt")
    when = None
    if isinstance(at, (int, float)) and not isinstance(at, bool):
        when = dt_util.utc_from_timestamp(at / 1000).isoformat()
    return present_attributes(
        **{
            ATTR_LAST_TAMPER_USER: user if isinstance(user, str) else None,
            ATTR_LAST_TAMPER_AT: when,
        }
    )


def _thread_problem_attributes(data: dict[str, Any]) -> dict[str, Any]:
    network = thread_network(data) or {}
    return present_attributes(**{ATTR_THREAD_ERROR_REASON: network.get("errorReason")})


@dataclass(frozen=True, kw_only=True)
class UnifiProtectSecurityBinarySensorEntityDescription(
    UnifiInsightsBinarySensorEntityDescription
):
    """Describes a binary sensor of a Protect security device."""

    device_types: tuple[str, ...]
    supported_fn: Callable[[dict[str, Any]], bool] = always_true


SECURITY_BINARY_SENSOR_TYPES: tuple[
    UnifiProtectSecurityBinarySensorEntityDescription, ...
] = (
    UnifiProtectSecurityBinarySensorEntityDescription(
        key="alarm_hub_device_tamper",
        translation_key="alarm_hub_device_tamper",
        device_class=BinarySensorDeviceClass.TAMPER,
        device_types=(DEVICE_TYPE_ALARM_HUB,),
        value_fn=_tamper_state,
        attributes_fn=_tamper_attributes,
    ),
    UnifiProtectSecurityBinarySensorEntityDescription(
        key="thread_network_problem",
        translation_key="thread_network_problem",
        device_class=BinarySensorDeviceClass.PROBLEM,
        entity_category=EntityCategory.DIAGNOSTIC,
        device_types=THREAD_DEVICE_TYPES,
        value_fn=_thread_problem,
        supported_fn=has_thread_network,
        attributes_fn=_thread_problem_attributes,
    ),
    UnifiProtectSecurityBinarySensorEntityDescription(
        key="fob_keypad_beep",
        translation_key="fob_keypad_beep",
        entity_category=EntityCategory.DIAGNOSTIC,
        entity_registry_enabled_default=False,
        device_types=(DEVICE_TYPE_FOB,),
        value_fn=_keypad_beep,
        supported_fn=has_keypad,
    ),
    UnifiProtectSecurityBinarySensorEntityDescription(
        key="fob_keypad_arm_indicator",
        translation_key="fob_keypad_arm_indicator",
        entity_category=EntityCategory.DIAGNOSTIC,
        entity_registry_enabled_default=False,
        device_types=(DEVICE_TYPE_FOB,),
        value_fn=_keypad_arm_indicator,
        supported_fn=has_keypad,
    ),
    UnifiProtectSecurityBinarySensorEntityDescription(
        key="fob_keypad_night_indicator",
        translation_key="fob_keypad_night_indicator",
        entity_category=EntityCategory.DIAGNOSTIC,
        entity_registry_enabled_default=False,
        device_types=(DEVICE_TYPE_FOB,),
        value_fn=_keypad_night_indicator,
        supported_fn=has_keypad,
    ),
)


def discover_protect_security_binary_sensors(
    coordinator: UnifiInsightsFacadeCoordinator,
    known_keys: set[tuple[Any, ...]],
) -> list[BinarySensorEntity]:
    """
    Return binary sensors for security devices not yet in ``known_keys``.

    Called on every coordinator update, so an entity whose capability shows up
    later (a Thread network forming, a fob newly adopted) is added then.
    """
    entities: list[BinarySensorEntity] = []
    for device_type, device_id, data in protect_security_devices(coordinator):
        for description in SECURITY_BINARY_SENSOR_TYPES:
            if device_type not in description.device_types:
                continue
            if not description.supported_fn(data):
                continue
            key = (device_type, device_id, description.key)
            if key in known_keys:
                continue
            known_keys.add(key)
            entities.append(
                UnifiProtectBinarySensor(
                    coordinator, description, device_id, device_type=device_type
                )
            )
    return entities


# --- UniFi Drive -------------------------------------------------------------


@dataclass(frozen=True, kw_only=True)
class UnifiDriveBinarySensorEntityDescription(BinarySensorEntityDescription):
    """Describes a UniFi Drive hub binary sensor."""

    value_fn: Callable[[Mapping[str, Any]], bool | None]
    attributes_fn: Callable[[Mapping[str, Any]], dict[str, Any] | None] | None = None


DRIVE_HUB_BINARY_SENSORS: tuple[UnifiDriveBinarySensorEntityDescription, ...] = (
    UnifiDriveBinarySensorEntityDescription(
        key="drive_online",
        translation_key="drive_online",
        device_class=BinarySensorDeviceClass.CONNECTIVITY,
        value_fn=drive_hub_online,
    ),
    UnifiDriveBinarySensorEntityDescription(
        key="drive_storage_problem",
        translation_key="drive_storage_problem",
        device_class=BinarySensorDeviceClass.PROBLEM,
        value_fn=drive_storage_problem,
        attributes_fn=drive_storage_problem_attributes,
    ),
)

DRIVE_POOL_BINARY_SENSORS: tuple[UnifiDriveBinarySensorEntityDescription, ...] = (
    UnifiDriveBinarySensorEntityDescription(
        key="drive_pool_problem",
        translation_key="drive_pool_problem",
        device_class=BinarySensorDeviceClass.PROBLEM,
        value_fn=drive_pool_problem,
        attributes_fn=drive_pool_problem_attributes,
    ),
)

DRIVE_DISK_BINARY_SENSORS: tuple[UnifiDriveBinarySensorEntityDescription, ...] = (
    UnifiDriveBinarySensorEntityDescription(
        key="drive_disk_problem",
        translation_key="drive_disk_problem",
        device_class=BinarySensorDeviceClass.PROBLEM,
        value_fn=drive_disk_problem,
        attributes_fn=drive_disk_problem_attributes,
    ),
)


class UnifiDriveHubBinarySensor(UnifiDriveEntity, BinarySensorEntity):
    """Binary sensor attached to the UniFi Drive hub device."""

    entity_description: UnifiDriveBinarySensorEntityDescription

    def __init__(
        self,
        coordinator: UnifiInsightsDriveCoordinator,
        description: UnifiDriveBinarySensorEntityDescription,
    ) -> None:
        """Initialize the Drive hub binary sensor."""
        super().__init__(coordinator, description)

    @property
    def is_on(self) -> bool | None:
        """Return the binary sensor state from the Drive coordinator snapshot."""
        if not self.coordinator.data:
            return None
        return self.entity_description.value_fn(self.coordinator.data)

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        """Return optional summary attributes when defined for this sensor."""
        if self.entity_description.attributes_fn is None or not self.coordinator.data:
            return None
        return self.entity_description.attributes_fn(self.coordinator.data)


class UnifiDrivePoolBinarySensor(UnifiDrivePoolEntity, BinarySensorEntity):
    """Binary sensor attached to a UniFi Drive storage pool child device."""

    entity_description: UnifiDriveBinarySensorEntityDescription

    def __init__(
        self,
        coordinator: UnifiInsightsDriveCoordinator,
        description: UnifiDriveBinarySensorEntityDescription,
        pool_key: str,
        hub_device_id: str,
    ) -> None:
        """Initialize the Drive pool binary sensor."""
        super().__init__(coordinator, description, pool_key, hub_device_id)

    @property
    def is_on(self) -> bool | None:
        """Return the pool binary sensor state."""
        pool = self.pool_data
        if pool is None:
            return None
        return self.entity_description.value_fn(pool)

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        """Return safe pool attributes when available."""
        if self.entity_description.attributes_fn is None:
            return None
        pool = self.pool_data
        if pool is None:
            return None
        return self.entity_description.attributes_fn(pool) or None


class UnifiDriveDiskBinarySensor(UnifiDriveDiskEntity, BinarySensorEntity):
    """Binary sensor attached to a UniFi Drive physical disk child device."""

    entity_description: UnifiDriveBinarySensorEntityDescription

    def __init__(
        self,
        coordinator: UnifiInsightsDriveCoordinator,
        description: UnifiDriveBinarySensorEntityDescription,
        disk_key: str,
        hub_device_id: str,
    ) -> None:
        """Initialize the Drive disk binary sensor."""
        super().__init__(coordinator, description, disk_key, hub_device_id)

    @property
    def is_on(self) -> bool | None:
        """Return the disk binary sensor state."""
        disk = self.disk_data
        if disk is None:
            return None
        return self.entity_description.value_fn(disk)

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        """Return safe disk attributes when available."""
        if self.entity_description.attributes_fn is None:
            return None
        disk = self.disk_data
        if disk is None:
            return None
        return self.entity_description.attributes_fn(disk) or None


@callback
def async_setup_drive_binary_sensors(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    coordinator: UnifiInsightsDriveCoordinator,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Register UniFi Drive hub, pool, and disk binary sensors."""
    known_keys: set[tuple[str, str, str]] = set()
    hub_entities: list[BinarySensorEntity] = [
        UnifiDriveHubBinarySensor(coordinator, description)
        for description in DRIVE_HUB_BINARY_SENSORS
    ]
    setup_complete = False

    @callback
    def async_discover_drive_binary_sensors() -> None:
        """Discover newly added Drive pool and disk binary sensors."""
        storage = (
            coordinator.data.get("storage")
            if isinstance(coordinator.data, Mapping)
            else None
        )
        active_items: set[tuple[str, str]] = set()
        pending: list[tuple[str, str, UnifiDriveBinarySensorEntityDescription]] = []
        for kind, records, key_fn, descriptions in (
            (
                "pool",
                drive_storage_records(storage, "pools"),
                drive_pool_key,
                DRIVE_POOL_BINARY_SENSORS,
            ),
            (
                "disk",
                drive_storage_records(storage, "disks"),
                drive_disk_key,
                DRIVE_DISK_BINARY_SENSORS,
            ),
        ):
            for record in records:
                item_key = key_fn(record)
                if item_key is None:
                    continue
                active_items.add((kind, item_key))
                pending.extend(
                    (kind, item_key, description)
                    for description in descriptions
                    if (kind, item_key, description.key) not in known_keys
                )

        # Drop keys for removed pools/disks so re-insertion re-registers them.
        if coordinator.last_update_success:
            known_keys.difference_update(
                {k for k in known_keys if (k[0], k[1]) not in active_items}
            )

        if not pending:
            return

        hub_device_id = async_resolve_drive_hub_device_id(hass, coordinator)
        new_entities: list[BinarySensorEntity] = []
        for kind, item_key, description in pending:
            known_keys.add((kind, item_key, description.key))
            if kind == "pool":
                new_entities.append(
                    UnifiDrivePoolBinarySensor(
                        coordinator, description, item_key, hub_device_id
                    )
                )
            else:
                new_entities.append(
                    UnifiDriveDiskBinarySensor(
                        coordinator, description, item_key, hub_device_id
                    )
                )

        if not setup_complete:
            hub_entities.extend(new_entities)
        else:
            async_add_entities(new_entities)

    async_discover_drive_binary_sensors()
    setup_complete = True
    async_add_entities(hub_entities)
    config_entry.async_on_unload(
        coordinator.async_add_listener(async_discover_drive_binary_sensors)
    )
