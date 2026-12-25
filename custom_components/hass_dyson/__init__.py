"""The Dyson integration for Home Assistant.

This integration provides comprehensive support for Dyson air purifiers, fans, heaters,
humidifiers, and robotic vacuums through real-time MQTT communication.

Key Features:
    - Cloud Discovery: Automatic device detection via Dyson API
    - Manual Setup: Sticker-based or network configuration
    - Capability Detection: Automatic platform setup based on device features
    - Real-time Control: Direct MQTT communication for instant response
    - Environmental Monitoring: PM2.5, PM10, VOC, NO2, CO2, HCHO sensors
    - Climate Control: Heating, cooling, and air purification controls

Supported Device Categories:
    - ec (Environment Cleaner): Air purifiers, fans, heaters
    - robot (Robot Vacuum): Automated cleaning devices
    - vacuum (Vacuum Cleaner): Traditional vacuum cleaners
    - flrc (Floor Cleaner): Mopping and wet cleaning devices

Public API:
    The integration exposes its functionality through Home Assistant's standard
    integration patterns:

    - async_setup(hass, config): Initialize integration from YAML
    - async_setup_entry(hass, entry): Set up individual config entries
    - async_unload_entry(hass, entry): Clean shutdown of config entries
    - async_remove_entry(hass, entry): Remove an account's linked device entries
    - DysonDataUpdateCoordinator: Device state coordination
    - DysonCloudAccountCoordinator: Cloud account management

Example:
    Basic integration setup through config flow:

    >>> # User adds integration via UI
    >>> # Integration automatically discovers devices
    >>> # Platforms are set up based on device capabilities

    YAML configuration (optional):

    >>> dyson:
    >>>   devices:
    >>>     - serial_number: "VS6-EU-HJA1234A"
    >>>       discovery_method: "cloud"
    >>>       capabilities: ["WiFi", "ExtendedAQ"]
"""

from __future__ import annotations

import logging
from typing import Any

import voluptuous as vol
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_PASSWORD, CONF_USERNAME, Platform
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryNotReady
from homeassistant.helpers import config_validation as cv

# Import config flow explicitly to ensure it's available for registration
from .config_flow import DysonConfigFlow  # noqa: F401
from .const import (
    CONF_AUTO_ADD_DEVICES,
    CONF_BLE_MAC,
    CONF_COUNTRY,
    CONF_CULTURE,
    CONF_POLL_FOR_DEVICES,
    CONF_SERIAL_NUMBER,
    DEFAULT_AUTO_ADD_DEVICES,
    DEFAULT_POLL_FOR_DEVICES,
    DISCOVERY_CLOUD,
    DISCOVERY_MANUAL,
    DISCOVERY_STICKER,
    DOMAIN,
)
from .coordinator import (
    DysonBLEDataUpdateCoordinator,
    DysonCloudAccountCoordinator,
    DysonDataUpdateCoordinator,
)
from .device_utils import is_non_connected, mask_serial, uses_jdm_commands
from .services import (
    async_remove_cloud_services,
    async_remove_device_services_for_coordinator,
    async_remove_services,
    async_setup_device_services_for_coordinator,
    async_setup_services,
)

_LOGGER = logging.getLogger(__name__)

# YAML Configuration Schema
DEVICE_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_SERIAL_NUMBER): cv.string,
        vol.Optional("discovery_method", default=DISCOVERY_CLOUD): vol.In(
            [DISCOVERY_CLOUD, DISCOVERY_STICKER, DISCOVERY_MANUAL]
        ),
        vol.Optional("hostname"): cv.string,
        vol.Optional("credential"): cv.string,
        vol.Optional("capabilities", default=[]): vol.All(cv.ensure_list, [cv.string]),
    }
)

CONFIG_SCHEMA = vol.Schema(
    {
        DOMAIN: vol.Schema(
            {
                vol.Optional("username"): cv.string,
                vol.Optional("password"): cv.string,
                vol.Optional("devices", default=[]): vol.All(
                    cv.ensure_list, [DEVICE_SCHEMA]
                ),
            }
        )
    },
    extra=vol.ALLOW_EXTRA,
)

PLATFORMS: list[Platform] = [
    Platform.CALENDAR,
    Platform.FAN,
    Platform.SENSOR,
    Platform.BINARY_SENSOR,
    Platform.BUTTON,
    Platform.NUMBER,
    Platform.SELECT,
    Platform.SWITCH,
    Platform.VACUUM,
    Platform.CLIMATE,
    Platform.HUMIDIFIER,
    Platform.IMAGE,
]


async def async_setup(hass: HomeAssistant, config: dict[str, Any]) -> bool:
    """Set up Dyson integration from YAML configuration."""
    domain_config = config.get(DOMAIN, {})
    devices = domain_config.get("devices", [])

    if not devices:
        _LOGGER.debug("No devices configured in YAML, skipping YAML setup")
        return True

    _LOGGER.info("Setting up %d device(s) from YAML configuration", len(devices))

    # Extract cloud credentials from YAML
    cloud_username = domain_config.get("username")
    cloud_password = domain_config.get("password")

    # Import here to avoid circular imports
    from homeassistant.config_entries import SOURCE_IMPORT

    for device_config in devices:
        # Check if device is already configured
        existing_entries = [
            entry
            for entry in hass.config_entries.async_entries(DOMAIN)
            if entry.data.get(CONF_SERIAL_NUMBER) == device_config[CONF_SERIAL_NUMBER]
        ]

        if existing_entries:
            _LOGGER.debug(
                "Device %s already configured via config entry, skipping YAML setup",
                device_config[CONF_SERIAL_NUMBER],
            )
            continue

        # Create a config entry from YAML data
        _LOGGER.debug(
            "Creating config entry for device: %s", device_config[CONF_SERIAL_NUMBER]
        )

        # Prepare config entry data
        entry_data = {
            CONF_SERIAL_NUMBER: device_config[CONF_SERIAL_NUMBER],
            "discovery_method": device_config.get("discovery_method", DISCOVERY_CLOUD),
        }

        # Add cloud credentials if provided and device uses cloud discovery
        if (
            device_config.get("discovery_method", DISCOVERY_CLOUD) == DISCOVERY_CLOUD
            and cloud_username
            and cloud_password
        ):
            entry_data[CONF_USERNAME] = cloud_username
            entry_data[CONF_PASSWORD] = cloud_password

        # Add optional fields if present
        if "hostname" in device_config:
            entry_data["hostname"] = device_config["hostname"]
        if "credential" in device_config:
            entry_data["credential"] = device_config["credential"]
        if "capabilities" in device_config:
            entry_data["capabilities"] = device_config["capabilities"]

        # Create config entry
        hass.async_create_task(
            hass.config_entries.flow.async_init(
                DOMAIN,
                context={"source": SOURCE_IMPORT},
                data=entry_data,
            )
        )

    return True


async def _create_device_entry(
    hass: HomeAssistant, device_data: dict, device_info: dict
) -> None:
    """Create a device config entry as a background task."""
    device_serial = device_data.get(CONF_SERIAL_NUMBER, "unknown")

    try:
        _LOGGER.info(
            "Background task: Creating device entry for %s", mask_serial(device_serial)
        )

        result = await hass.config_entries.flow.async_init(
            DOMAIN,
            context={"source": "device_auto_create"},
            data=device_data,
        )
        _LOGGER.info("Background task: Device entry creation result: %s", result)

    except (KeyError, ValueError) as err:
        _LOGGER.error(
            "Background task: Invalid device data for entry creation %s: %s",
            device_serial,
            err,
        )
    except Exception as err:
        _LOGGER.error(
            "Background task: Unexpected error creating device entry for %s: %s",
            device_serial,
            err,
        )


async def _create_discovery_flow(
    hass: HomeAssistant, entry: ConfigEntry, device_info: dict
) -> None:
    """Create a discovery flow for manual device confirmation as a background task."""
    device_serial = device_info.get("serial_number", "unknown")
    device_name = device_info.get("name", f"Dyson {device_serial}")

    try:
        _LOGGER.info(
            "Background task: Creating discovery flow for %s (%s)",
            device_name,
            device_serial,
        )

        # Check if discovery already exists for this device
        existing_flows = [
            flow
            for flow in hass.config_entries.flow.async_progress()
            if (
                flow["handler"] == DOMAIN
                and flow.get("context", {}).get("source") == "discovery"
                and flow.get("context", {}).get("unique_id") == device_serial
            )
        ]

        if existing_flows:
            _LOGGER.debug(
                "Discovery flow already exists for device %s",
                mask_serial(device_serial),
            )
            return

        result = await hass.config_entries.flow.async_init(
            DOMAIN,
            context={
                "source": "discovery",
                "unique_id": device_serial,
                "title_placeholders": {"device_name": device_name},
            },
            data={
                "serial_number": device_serial,
                "name": device_name,
                "product_type": device_info.get("product_type", "unknown"),
                "category": device_info.get("category", "unknown"),
                "connection_category": device_info.get("connection_category", ""),
                "auth_token": entry.data.get("auth_token"),
                "email": entry.data.get("email"),
                "parent_entry_id": entry.entry_id,
                **(
                    {
                        "ble_auto_add": entry.data.get(
                            CONF_AUTO_ADD_DEVICES, DEFAULT_AUTO_ADD_DEVICES
                        ),
                        "capabilities": device_info.get("capabilities", []),
                        "country": entry.data.get(CONF_COUNTRY),
                    }
                    if device_info.get("connection_category") == "lecOnly"
                    and device_info.get("category") in ("light", ["light"])
                    else {}
                ),
            },
        )
        _LOGGER.info(
            "Background task: Discovery flow creation result for %s: %s",
            device_name,
            result.get("type") if isinstance(result, dict) else type(result).__name__,
        )

    except (KeyError, ValueError) as err:
        _LOGGER.error(
            "Background task: Invalid device data for discovery flow %s: %s",
            device_serial,
            err,
        )
    except Exception as err:
        _LOGGER.error(
            "Background task: Unexpected error creating discovery flow for %s: %s",
            device_serial,
            err,
        )


async def _setup_account_level_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up account-level config entry with multiple devices."""
    _LOGGER.info(
        "Setting up account-level entry with %d devices", len(entry.data["devices"])
    )

    # If the entry has an auth_token but account_uuid has *never* been stored
    # (None), trigger reauth so the user re-authenticates and the real Dyson
    # account UUID is stored.  Use an explicit `is None` check so that entries
    # where reauth already ran but the API returned no UUID (stored as None)
    # are not caught in an infinite reauth loop.
    if entry.data.get("auth_token") and entry.data.get("account_uuid") is None:
        _LOGGER.warning(
            "Cloud account entry '%s' is missing account_uuid — triggering reauth",
            entry.title,
        )
        entry.async_start_reauth(hass)

    devices = entry.data["devices"]

    # Get auto_add_devices setting with backward-compatible default
    auto_add_devices = entry.data.get(CONF_AUTO_ADD_DEVICES, DEFAULT_AUTO_ADD_DEVICES)
    _LOGGER.info("Auto-add devices setting: %s", auto_add_devices)

    # Process each device
    await _process_account_devices(hass, entry, devices, auto_add_devices)

    # Set up cloud account coordinator for device polling if enabled
    await _setup_cloud_coordinator(hass, entry)

    _LOGGER.info(
        "Account entry setup complete - individual device entries will be created"
    )
    return True


async def _process_account_devices(
    hass: HomeAssistant, entry: ConfigEntry, devices: list, auto_add_devices: bool
) -> None:
    """Process devices for account-level entry."""
    for device_info in devices:
        device_serial = device_info["serial_number"]

        if is_non_connected(device_info.get("connection_category")):
            _LOGGER.debug(
                "Skipping non-connected device %s", mask_serial(device_serial)
            )
            continue

        # Check if device already has its own config entry
        existing_entries = [
            existing_entry
            for existing_entry in hass.config_entries.async_entries(DOMAIN)
            if (
                existing_entry.data.get(CONF_SERIAL_NUMBER) == device_serial
                and existing_entry.entry_id != entry.entry_id
            )
        ]

        if existing_entries:
            continue

        # Get polling setting to determine if devices should be processed
        poll_for_devices = entry.data.get(
            CONF_POLL_FOR_DEVICES, DEFAULT_POLL_FOR_DEVICES
        )

        if not poll_for_devices:
            _LOGGER.debug(
                "Device %s found in stored data but polling is disabled - skipping device processing",
                device_serial,
            )
            continue

        await _handle_new_device(hass, entry, device_info, auto_add_devices)


async def _handle_new_device(
    hass: HomeAssistant, entry: ConfigEntry, device_info: dict, auto_add_devices: bool
) -> None:
    """Handle setup for a new device."""
    device_serial = device_info["serial_number"]

    # BLE-only (lecOnly) devices cannot be auto-created as MQTT devices.
    # They require the user to go through the BLE Light config flow for pairing,
    # so always route them to the discovery flow regardless of auto_add_devices.
    is_ble_only = device_info.get("connection_category", "") == "lecOnly"

    if auto_add_devices and not is_ble_only:
        # Create individual config entry for this device
        from .device_utils import create_cloud_device_config

        device_data = create_cloud_device_config(
            serial_number=device_serial,
            username=entry.data.get("email", ""),
            device_info=device_info,
            auth_token=entry.data.get("auth_token"),
            parent_entry_id=entry.entry_id,
            country=entry.data.get(CONF_COUNTRY),
            culture=entry.data.get(CONF_CULTURE),
        )

        _LOGGER.info(
            "Auto-creating individual config entry for device: %s", device_serial
        )
        # Schedule device entry creation as a background task
        hass.async_create_background_task(
            _create_device_entry(hass, device_data, device_info),
            f"dyson_create_device_{device_serial}",
        )
    else:
        if is_ble_only:
            _LOGGER.info(
                "Device %s is a BLE-only (lecOnly) device — routing to discovery flow "
                "for BLE Light manual pairing",
                device_serial,
            )
        else:
            _LOGGER.info(
                "Device %s discovered but auto-add disabled - device will be available for manual setup",
                device_serial,
            )
        # Create discovery flow for manual device confirmation
        hass.async_create_background_task(
            _create_discovery_flow(hass, entry, device_info),
            f"dyson_discovery_{device_serial}",
        )


async def _setup_cloud_coordinator(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Set up cloud account coordinator for device polling if enabled."""
    # Set up cloud services for this account (regardless of polling setting)
    from .services import async_setup_cloud_services

    await async_setup_cloud_services(hass)

    poll_for_devices = entry.data.get(CONF_POLL_FOR_DEVICES, DEFAULT_POLL_FOR_DEVICES)

    if poll_for_devices:
        cloud_coordinator = DysonCloudAccountCoordinator(hass, entry)

        # Store coordinator in hass data
        hass.data.setdefault(DOMAIN, {})
        hass.data[DOMAIN][f"{entry.entry_id}_cloud"] = cloud_coordinator

        # Start the coordinator
        await cloud_coordinator.async_config_entry_first_refresh()
        _LOGGER.info(
            "Cloud device polling coordinator started for account: %s",
            entry.data.get("email"),
        )
    else:
        _LOGGER.info(
            "Cloud device polling disabled for account: %s", entry.data.get("email")
        )


async def _setup_ble_device_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up a BLE-only Dyson light device config entry.

    Creates a :class:`.coordinator.DysonBLEDataUpdateCoordinator`, starts the
    BLE connection lifecycle, and forwards setup to the ``light``,
    ``binary_sensor``, and (for daylight-capable devices) ``switch`` platforms.

    Args:
        hass: Home Assistant instance.
        entry: Config entry with ``CONF_BLE_MAC``, ``CONF_LTK``, and
            ``CONF_SERIAL_NUMBER`` in its data.

    Returns:
        True on successful setup.
    """
    from .const import (
        BLE_CAPABILITY_DAYLIGHT,
        BLE_CAPABILITY_PERSONAL_DAYLIGHT,
        BLE_LIGHT_SETTINGS_PLATFORMS,
    )

    _LOGGER.info("Setting up BLE light device '%s'", entry.data.get(CONF_SERIAL_NUMBER))
    coordinator = DysonBLEDataUpdateCoordinator(hass, entry)
    await coordinator.async_setup()

    hass.data.setdefault(DOMAIN, {})
    hass.data[DOMAIN][entry.entry_id] = {"ble_coordinator": coordinator, "is_ble": True}

    # Cloud discovery does not always persist capabilities for BLE-only lights.
    # The currently supported CF06/CD06 lights are daylight-capable, so follow
    # DysonBLEDataUpdateCoordinator's contract and default missing capability
    # metadata to daylight support.
    caps = coordinator.capabilities
    has_daylight = (
        not caps
        or BLE_CAPABILITY_DAYLIGHT in caps
        or BLE_CAPABILITY_PERSONAL_DAYLIGHT in caps
    )
    ble_platforms = ["light", "binary_sensor"]
    if has_daylight:
        ble_platforms.extend(BLE_LIGHT_SETTINGS_PLATFORMS)

    await hass.config_entries.async_forward_entry_setups(entry, ble_platforms)
    _LOGGER.info(
        "BLE light device '%s' set up successfully (platforms: %s)",
        mask_serial(coordinator.serial_number),
        ble_platforms,
    )
    return True


async def _setup_ble_vacuum_device_entry(
    hass: HomeAssistant, entry: ConfigEntry
) -> bool:
    """Set up a BLE-only Dyson floor-cleaning vacuum config entry.

    Creates a :class:`.coordinator.DysonBLEVacuumDataUpdateCoordinator`,
    starts the BLE attribute-session lifecycle, and forwards setup to the
    ``sensor`` and ``binary_sensor`` platforms.

    Args:
        hass: Home Assistant instance.
        entry: Config entry with ``CONF_BLE_MAC``, ``CONF_LTK``,
            ``CONF_SERIAL_NUMBER`` and ``ble_device_kind == "vacuum"``.

    Returns:
        True on successful setup.
    """
    from .coordinator import DysonBLEVacuumDataUpdateCoordinator

    _LOGGER.info(
        "Setting up BLE vacuum device '%s'", entry.data.get(CONF_SERIAL_NUMBER)
    )
    coordinator = DysonBLEVacuumDataUpdateCoordinator(hass, entry)
    await coordinator.async_setup()

    hass.data.setdefault(DOMAIN, {})
    hass.data[DOMAIN][entry.entry_id] = {
        "ble_vacuum_coordinator": coordinator,
        "is_ble_vacuum": True,
    }

    from .entry_routing import BLE_PLATFORMS, DEVICE_KIND_BLE_VACUUM

    ble_platforms = BLE_PLATFORMS[DEVICE_KIND_BLE_VACUUM]
    set_up_platforms: list[str] = []
    failed_platforms: list[str] = []
    for platform in ble_platforms:
        try:
            await hass.config_entries.async_forward_entry_setups(entry, [platform])
            set_up_platforms.append(platform)
        except Exception as exc:  # noqa: BLE001
            failed_platforms.append(platform)
            _LOGGER.warning(
                "BLE vacuum device '%s': platform %s failed to set up: %s: %s",
                mask_serial(coordinator.serial_number),
                platform,
                type(exc).__name__,
                exc,
            )
    _LOGGER.info(
        "BLE vacuum device '%s' set up successfully (platforms: %s)%s",
        mask_serial(coordinator.serial_number),
        set_up_platforms,
        f" — failed platforms: {failed_platforms}" if failed_platforms else "",
    )
    if not set_up_platforms:
        raise ConfigEntryNotReady(
            f"BLE vacuum device {entry.title}: all platforms failed to set up"
        )
    return True


async def _setup_individual_device_entry(
    hass: HomeAssistant, entry: ConfigEntry
) -> bool:
    """Set up individual device config entry."""
    from .const import UnsupportedDeviceError

    _LOGGER.debug("Setting up individual device config entry")
    coordinator = DysonDataUpdateCoordinator(hass, entry)

    try:
        # Perform initial data fetch
        await coordinator.async_config_entry_first_refresh()
    except UnsupportedDeviceError as err:
        # Device doesn't support MQTT - schedule removal AFTER setup_lock is released.
        # Awaiting async_remove here would deadlock because async_setup_entry already
        # holds entry.setup_lock and async_remove tries to acquire the same lock.
        _LOGGER.info(
            "Scheduling removal of unsupported device '%s' (no MQTT support): %s",
            entry.title,
            err,
        )

        async def _remove_unsupported_entry() -> None:
            """Remove the config entry after setup_lock has been released."""
            if hass.config_entries.async_get_entry(entry.entry_id) is not None:
                await hass.config_entries.async_remove(entry.entry_id)

        hass.async_create_task(_remove_unsupported_entry())
        return False

    # Store coordinator in hass data
    hass.data.setdefault(DOMAIN, {})
    hass.data[DOMAIN][entry.entry_id] = coordinator

    # Check for firmware updates if this is a cloud device
    await _check_firmware_updates(coordinator, entry)

    # Set up device services for this coordinator
    await async_setup_device_services_for_coordinator(hass, coordinator)

    # Set up platforms and services
    await _setup_platforms_and_services(hass, entry, coordinator)

    _LOGGER.info(
        "Successfully set up Dyson device '%s'", mask_serial(coordinator.serial_number)
    )
    return True


async def _check_firmware_updates(
    coordinator: DysonDataUpdateCoordinator, entry: ConfigEntry
) -> None:
    """Check for firmware updates if this is a cloud device."""
    from .const import CONF_DISCOVERY_METHOD, DISCOVERY_CLOUD

    if entry.data.get(CONF_DISCOVERY_METHOD) == DISCOVERY_CLOUD:
        try:
            await coordinator.async_check_firmware_update()
        except (ConnectionError, TimeoutError) as err:
            _LOGGER.debug(
                "Initial firmware update check - communication error for %s: %s",
                coordinator.serial_number,
                err,
            )
        except (KeyError, AttributeError) as err:
            _LOGGER.debug(
                "Initial firmware update check - device data unavailable for %s: %s",
                coordinator.serial_number,
                err,
            )
        except Exception as err:
            _LOGGER.debug(
                "Initial firmware update check - unexpected error for %s: %s",
                coordinator.serial_number,
                err,
            )


async def _setup_platforms_and_services(
    hass: HomeAssistant, entry: ConfigEntry, coordinator: DysonDataUpdateCoordinator
) -> None:
    """Set up platforms and services for the device."""
    # Determine which platforms to set up based on device capabilities
    platforms_to_setup = _get_platforms_for_device(coordinator)

    # Forward setup to platforms
    await hass.config_entries.async_forward_entry_setups(entry, platforms_to_setup)

    # Push coordinator's already-populated data to all newly registered entity
    # listeners. Without this, entities start in unknown state and wait for the
    # next scheduled coordinator poll (60 s) or heartbeat to receive state.
    if coordinator.data:
        coordinator.async_set_updated_data(coordinator.data)

    _LOGGER.info("Set up platforms: %s", platforms_to_setup)


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:  # noqa: C901
    """Set up Dyson device or account from a config entry.

    This function handles the setup of individual Dyson devices or cloud accounts.
    It creates appropriate coordinators, establishes connections, and sets up
    all relevant Home Assistant platforms based on device capabilities.

    Args:
        hass: Home Assistant instance for platform registration.
        entry: Configuration entry containing device or account settings.
               Device entry data structure:
               {
                   'serial_number': str,          # Device serial number
                   'device_name': str,            # Human-readable name
                   'connection_type': str,        # 'local_only'|'cloud_only'|'local_cloud_fallback'
                   'hostname': str,               # Local IP address (optional)
                   'credential': str,             # MQTT credential (optional)
                   'mqtt_prefix': str,            # Device MQTT prefix (optional)
                   'capabilities': List[str],     # Device capabilities (optional)
                   'parent_entry_id': str         # Cloud account entry ID (optional)
               }
               Account entry data structure:
               {
                   'username': str,               # Dyson account email
                   'password': str,               # Dyson account password
                   'country': str,                # Account country code
                   'culture': str,                # Locale culture
                   'auto_add_devices': bool,      # Auto-add discovered devices
                   'poll_for_devices': bool,      # Enable device polling
                   'devices': List[dict]          # Associated device list
               }

    Returns:
        bool: True if setup completed successfully.

    Raises:
        ConfigEntryNotReady: If device connection fails or cloud authentication fails.

    Example:
        Individual device setup:

        >>> entry = ConfigEntry(
        >>>     domain="hass_dyson",
        >>>     data={
        >>>         "serial_number": "VS6-EU-HJA1234A",
        >>>         "device_name": "Living Room Purifier",
        >>>         "connection_type": "local_cloud_fallback",
        >>>         "hostname": "192.168.1.100",
        >>>         "capabilities": ["WiFi", "ExtendedAQ", "Heating"]
        >>>     }
        >>> )
        >>> success = await async_setup_entry(hass, entry)

        Cloud account setup:

        >>> entry = ConfigEntry(
        >>>     domain="hass_dyson",
        >>>     data={
        >>>         "username": "user@example.com",
        >>>         "password": "password123",
        >>>         "country": "US",
        >>>         "auto_add_devices": True,
        >>>         "poll_for_devices": True
        >>>     }
        >>> )
        >>> success = await async_setup_entry(hass, entry)

    Note:
        The function automatically determines entry type based on the presence
        of the 'devices' key for account entries vs device-specific keys.

        Platform setup is capability-driven - only relevant platforms are
        initialized based on what the device actually supports.

        Services are registered once globally and managed based on device
        categories present in the integration.
    """
    _LOGGER.debug("Setting up Dyson integration for device: %s", entry.title)

    try:
        # Set up services (only once, regardless of entry type)
        if not any(key == "services_setup" for key in hass.data.get(DOMAIN, {})):
            await async_setup_services(hass)
            hass.data.setdefault(DOMAIN, {})["services_setup"] = True
            _LOGGER.info("Dyson services registered")

        # Check if this is a new account-level config entry with multiple devices
        if "devices" in entry.data and entry.data.get("devices"):
            return await _setup_account_level_entry(hass, entry)
        elif CONF_BLE_MAC in entry.data:
            # BLE-only device — route by device family recorded at configure
            # time (light stack for lamps, attribute-protocol stack for
            # floor-care vacuums; default to light for legacy entries that
            # carry no device-kind marker).
            from .const import BLE_DEVICE_KIND_VACUUM, CONF_BLE_DEVICE_KIND

            if entry.data.get(CONF_BLE_DEVICE_KIND) == BLE_DEVICE_KIND_VACUUM:
                return await _setup_ble_vacuum_device_entry(hass, entry)
            return await _setup_ble_device_entry(hass, entry)
        else:
            # Handle individual device config entries
            return await _setup_individual_device_entry(hass, entry)

    except (ConnectionError, TimeoutError) as err:
        _LOGGER.error(
            "Connection error setting up Dyson device '%s': %s", entry.title, err
        )
        raise ConfigEntryNotReady(f"Failed to connect to Dyson device: {err}") from err
    except (KeyError, ValueError) as err:
        _LOGGER.error(
            "Invalid configuration for Dyson device '%s': %s", entry.title, err
        )
        return False
    except Exception as err:
        _LOGGER.error(
            "Unexpected error setting up Dyson device '%s': %s", entry.title, err
        )
        raise ConfigEntryNotReady(f"Failed to connect to Dyson device: {err}") from err


async def async_remove_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Remove linked device entries when an account entry is deleted."""
    if "devices" not in entry.data:
        return

    device_entries_to_remove = [
        device_entry
        for device_entry in hass.config_entries.async_entries(DOMAIN)
        if device_entry.data.get("parent_entry_id") == entry.entry_id
    ]
    for device_entry in device_entries_to_remove:
        _LOGGER.info("Removing child device entry: %s", device_entry.title)
        await hass.config_entries.async_remove(device_entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a Dyson device or account config entry with proper cleanup.

    This function handles the complete shutdown and cleanup of Dyson devices
    or cloud accounts, including coordinator shutdown and service removal.

    Args:
        entry: Configuration entry to unload. Can be either:
               - Device entry: Individual device with coordinator and platforms
               - Account entry: Cloud account managing multiple child devices
        hass: Home Assistant instance for cleanup operations.

    Returns:
        bool: True if unload completed successfully.

    Raises:
        Exception: May propagate coordinator shutdown errors for debugging.

    Example:
        Device entry unload:

        >>> # Device coordinator is shut down
        >>> # All platforms are unloaded
        >>> # Device-specific services are removed
        >>> # Entry is removed from hass.data
        >>> success = await async_unload_entry(hass, device_entry)

        Account entry unload:

        >>> # Child device entries remain configured
        >>> # Cloud coordinator is shut down
        >>> # Cloud services are removed (if last account)
        >>> # Account entry cleanup is completed
        >>> success = await async_unload_entry(hass, account_entry)

    Note:
        Child device entries are removed only when their account is deleted,
        not when it is unloaded or reloaded.

        Cloud services are only removed when the last cloud account is
        unloaded to avoid affecting other cloud accounts.

        Device coordinator shutdown errors are propagated to aid in
        debugging connection or cleanup issues.

        If a device entry is not found in hass.data, the function still
        returns True as the cleanup objective is achieved.
    """
    _LOGGER.debug("Unloading Dyson integration for device: %s", entry.title)

    # Check if this is an account-level entry
    if "devices" in entry.data and entry.data.get("devices"):
        _LOGGER.info("Unloading account-level entry")

        # Clean up cloud coordinator if it exists
        cloud_coordinator_key = f"{entry.entry_id}_cloud"
        if cloud_coordinator_key in hass.data.get(DOMAIN, {}):
            cloud_coordinator = hass.data[DOMAIN][cloud_coordinator_key]
            await cloud_coordinator.async_shutdown()
            hass.data[DOMAIN].pop(cloud_coordinator_key)
            _LOGGER.info("Cloud coordinator cleaned up for account entry")

        # Check if this is the last cloud account and remove cloud services if so
        remaining_cloud_accounts = [
            config_entry
            for config_entry in hass.config_entries.async_entries(DOMAIN)
            if (
                config_entry.entry_id != entry.entry_id
                and "devices" in config_entry.data
                and config_entry.data.get("devices")
            )
        ]

        if not remaining_cloud_accounts:
            await async_remove_cloud_services(hass)
            _LOGGER.info("Removed cloud services - no more cloud accounts configured")

        # Account entries don't have coordinators themselves
        return True

    # Handle individual device entries
    if entry.entry_id not in hass.data.get(DOMAIN, {}):
        _LOGGER.warning("No coordinator found for entry %s", entry.entry_id)
        return True

    entry_data = hass.data[DOMAIN][entry.entry_id]

    # BLE vacuum devices
    if isinstance(entry_data, dict) and entry_data.get("is_ble_vacuum"):
        from .entry_routing import BLE_PLATFORMS, DEVICE_KIND_BLE_VACUUM

        ble_vacuum_coordinator = entry_data["ble_vacuum_coordinator"]
        ble_platforms = BLE_PLATFORMS[DEVICE_KIND_BLE_VACUUM]
        unload_ok = await hass.config_entries.async_unload_platforms(
            entry, ble_platforms
        )
        if unload_ok:
            await ble_vacuum_coordinator.async_shutdown()
            hass.data[DOMAIN].pop(entry.entry_id)
            _LOGGER.info(
                "Successfully unloaded Dyson BLE vacuum device '%s'", entry.title
            )
        return unload_ok

    # BLE light devices
    if isinstance(entry_data, dict) and entry_data.get("is_ble"):
        ble_coordinator: DysonBLEDataUpdateCoordinator = entry_data["ble_coordinator"]
        from .const import (
            BLE_CAPABILITY_DAYLIGHT,
            BLE_CAPABILITY_PERSONAL_DAYLIGHT,
            BLE_LIGHT_SETTINGS_PLATFORMS,
        )

        caps = ble_coordinator.capabilities
        has_daylight = (
            not caps
            or BLE_CAPABILITY_DAYLIGHT in caps
            or BLE_CAPABILITY_PERSONAL_DAYLIGHT in caps
        )
        ble_platforms = ["light", "binary_sensor"]
        if has_daylight:
            ble_platforms.extend(BLE_LIGHT_SETTINGS_PLATFORMS)
        unload_ok = await hass.config_entries.async_unload_platforms(
            entry, ble_platforms
        )
        if unload_ok:
            await ble_coordinator.async_shutdown()
            hass.data[DOMAIN].pop(entry.entry_id)
            _LOGGER.info("Successfully unloaded Dyson BLE device '%s'", entry.title)
        return unload_ok

    # MQTT-based device entries
    # Get coordinator
    coordinator: DysonDataUpdateCoordinator = entry_data

    # Determine platforms that were set up
    platforms_to_unload = _get_platforms_for_device(coordinator)

    # Unload platforms
    unload_ok = await hass.config_entries.async_unload_platforms(
        entry, platforms_to_unload
    )

    if unload_ok:
        # Remove device services for this coordinator's categories
        await async_remove_device_services_for_coordinator(hass, coordinator)

        # Clean up coordinator
        await coordinator.async_shutdown()
        hass.data[DOMAIN].pop(entry.entry_id)

        # Remove services if this was the last device
        if not hass.data[DOMAIN] or all(
            key == "services_setup" for key in hass.data[DOMAIN]
        ):
            await async_remove_services(hass)

        _LOGGER.info("Successfully unloaded Dyson device '%s'", entry.title)

    return unload_ok


def _get_platforms_for_device(coordinator: DysonDataUpdateCoordinator) -> list[str]:
    """Determine which platforms should be set up for this device."""
    device_category = coordinator.device_category  # This is now a list
    device_capabilities = coordinator.device_capabilities
    platforms = []

    # Base platforms for all devices
    platforms.extend(["sensor", "binary_sensor", "button"])

    # Device category specific platforms - check if any category matches
    if any(
        cat in ["ec"] for cat in device_category
    ):  # Environment Cleaner (fans with filters)
        # For fans, add fan platform and supporting control platforms
        platforms.append("fan")
        # Add number and select platforms for advanced controls
        platforms.extend(["number", "select"])
        # Add climate platform only for devices with heating capability
        if "Heating" in device_capabilities:
            platforms.append("climate")

    elif any(
        cat in ["robot", "vacuum", "flrc"] for cat in device_category
    ):  # Cleaning devices
        platforms.append("vacuum")
        # Robot/vacuum models expose a power-level select (Auto/Quick/Quiet/Boost
        # on Vis Nav; Quiet/High/Max on Heurist; etc.) — see select.py.
        platforms.append("select")
        # Vis Nav exposes a dust-map image (rendered from cloud-fetched data)
        # and floor-plan presentation map. See image.py.
        platforms.append("image")

    # Add capability-based platforms for enhanced functionality
    if (
        "Scheduling" in device_capabilities
        or "AdvanceOscillationDay1" in device_capabilities
    ):
        if "number" not in platforms:
            platforms.append("number")
        if "select" not in platforms:
            platforms.append("select")

    # Add humidifier platform for devices with humidifier capability
    if "Humidifier" in device_capabilities:
        platforms.append("humidifier")
        # Also ensure climate is included for compatibility layer
        if "climate" not in platforms:
            platforms.append("climate")

    # Add switch platform for devices with switching capabilities
    if "Switch" in device_capabilities or any(cat in ["ec"] for cat in device_category):
        platforms.append("switch")

    # Add update platform for cloud-discovered devices (for firmware updates)
    from .const import CONF_DISCOVERY_METHOD, DISCOVERY_CLOUD

    if coordinator.config_entry.data.get(CONF_DISCOVERY_METHOD) == DISCOVERY_CLOUD:
        platforms.append("update")

    # Add calendar platform for EC devices with cloud auth (exposes schedule events)
    if any(
        cat == "ec" for cat in device_category
    ) and coordinator.config_entry.data.get("auth_token"):
        platforms.append("calendar")

    # Add calendar platform for robot vacuum devices with cloud auth (exposes schedule events)
    if any(
        cat in {"robot", "vacuum", "flrc"} for cat in device_category
    ) and coordinator.config_entry.data.get("auth_token"):
        platforms.append("calendar")

    # Spot+Scrub robots keep schedules on the robot: a calendar and one switch
    # per schedule, with or without cloud auth.
    if coordinator.device and uses_jdm_commands(coordinator.device):
        platforms.extend(["calendar", "switch"])

    # Remove duplicates and return
    return list(set(platforms))
