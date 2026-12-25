"""Dyson device wrapper providing direct MQTT communication and control.

This module implements the core DysonDevice class that handles all communication
with Dyson devices using the paho-mqtt library. It provides a comprehensive API
for device connection management, state monitoring, environmental data collection,
and device control operations.

Key Features:
    - Direct MQTT communication with local and cloud connections
    - Real-time environmental data streaming (PM2.5, PM10, VOC, temperature, etc.)
    - Complete device control API (fan speed, oscillation, heating, etc.)
    - Automatic connection failover (local → cloud → reconnection)
    - Heartbeat monitoring and automatic reconnection
    - Filter life tracking and maintenance operations
    - Advanced oscillation with custom angle control
    - Sleep timer and scheduling functionality

Connection Types:
    - local_only: Direct local network connection only
    - cloud_only: Dyson cloud service connection only
    - local_cloud_fallback: Local preferred with cloud fallback (default)

Supported Device Categories:
    - Pure series (air purifiers): PM monitoring, filter management
    - Hot+Cool series (heater/fan): Temperature control, heating modes
    - Humidify series: Humidity control and water tank monitoring
    - Lightcycle series: Lighting control and circadian rhythm
"""

from __future__ import annotations

import asyncio
import hashlib
import json
import logging
import socket
import threading
import time
import uuid
from collections.abc import Callable
from datetime import datetime as dt
from typing import Any

import paho.mqtt.client as mqtt
from homeassistant.const import (
    EVENT_HOMEASSISTANT_STARTED,
    EVENT_HOMEASSISTANT_STOP,
    UnitOfTemperature,
)
from homeassistant.core import HomeAssistant
from homeassistant.util import dt as dt_util

from .const import (
    CONNECTION_STATUS_CLOUD,
    CONNECTION_STATUS_DISCONNECTED,
    CONNECTION_STATUS_LOCAL,
    DEVICE_CATEGORY_ROBOT,
    DOMAIN,
    FAULT_TRANSLATIONS,
    LEGACY_FILTER_LIFE_MAX_HOURS,
    MQTT_CMD_REQUEST_ENVIRONMENT,
    PRODUCT_ERROR_OK_VALUES,
    ROBOT_FAULT_ACTION_LOG_ONLY,
    ROBOT_FAULT_SUBSYSTEMS,
    STATE_KEY_LEGACY_FILTER_LIFE,
    units_to_decikelvin,
)
from .device_utils import mask_serial, mask_token, uses_jdm_commands

_LOGGER = logging.getLogger(__name__)


class DysonDevice:
    """Primary interface for Dyson device communication and control.

    This class provides comprehensive access to Dyson device functionality through
    direct MQTT communication. It handles connection management, real-time data
    streaming, device control, and environmental monitoring.

    The device wrapper automatically manages:
    - MQTT connection establishment and maintenance
    - Heartbeat monitoring for connection health
    - Environmental data collection and caching
    - Command execution with proper formatting
    - Connection failover between local and cloud endpoints
    - Filter life tracking and maintenance scheduling

    Attributes:
        serial_number: Unique device identifier
        host: Local network address for direct connection
        credential: Authentication credential for MQTT
        capabilities: List of device capability strings
        connection_type: Connection strategy (local_only, cloud_only, local_cloud_fallback)
        is_connected: Current connection status
        connection_status: Detailed connection state (LOCAL/CLOUD/DISCONNECTED)

    Environmental Properties:
        pm25: PM2.5 particulate matter (μg/m³)
        pm10: PM10 particulate matter (μg/m³)
        voc: Volatile organic compounds index
        nox: Nitrogen dioxide index
        temperature: Current temperature (°C)
        humidity: Relative humidity (%)

    Device State Properties:
        fan_power: Fan power state (on/off)
        fan_speed: Current fan speed (1-10)
        night_mode: Night mode status
        auto_mode: Automatic speed adjustment status
        oscillation_enabled: Oscillation state
        heating_mode: Heating mode (OFF/HEAT/AUTO)
        target_temperature: Target temperature for heating

    Filter Properties:
        hepa_filter_life: HEPA filter remaining life (0-100%)
        carbon_filter_life: Carbon filter remaining life (0-100%)

    Example:
        Basic device setup and control:

        >>> device = DysonDevice(
        >>>     hass=hass,
        >>>     serial_number="VS6-EU-HJA1234A",
        >>>     host="192.168.1.100",
        >>>     credential="device_credential",
        >>>     capabilities=["WiFi", "ExtendedAQ", "Heat"]
        >>> )
        >>>
        >>> # Connect and get initial state
        >>> await device.connect()
        >>> state = await device.get_state()
        >>>
        >>> # Control fan speed and oscillation
        >>> await device.set_fan_speed(7)
        >>> await device.set_oscillation(True)
        >>>
        >>> # Monitor environmental data
        >>> pm25_level = device.pm25
        >>> temperature = device.temperature
        >>>
        >>> # Set up heating (if supported)
        >>> if "Heat" in device.capabilities:
        >>>     await device.set_target_temperature(22.0)
        >>>     await device.set_heating_mode("HEAT")

    Note:
        The device automatically handles connection management including
        heartbeat monitoring, reconnection attempts, and failover between
        local and cloud connections based on the configured connection_type.

        Environmental data is streamed in real-time via MQTT callbacks,
        providing immediate updates when air quality changes.

        All control methods are asynchronous and may raise RuntimeError
        if the device is not connected when commands are sent.
    """

    def __init__(
        self,
        hass: HomeAssistant,
        serial_number: str,
        host: str,
        credential: str,
        mqtt_prefix: str = "475",  # Default, will be overridden
        capabilities: list[str] | None = None,
        connection_type: str = "local_cloud_fallback",
        cloud_host: str | None = None,
        cloud_credential: str | None = None,
        device_category: list[str] | None = None,
        mqtt_client_id: str | None = None,
    ) -> None:
        """Initialize the device wrapper."""
        self.hass = hass
        self.serial_number = serial_number
        self._log_serial = mask_serial(serial_number)
        self.host = host  # Local host
        self.credential = credential  # Local credential
        self.mqtt_prefix = mqtt_prefix
        self.capabilities = capabilities or []
        self.device_category = device_category or ["ec"]
        self._mqtt_client_id = mqtt_client_id
        self.connection_type = connection_type
        self.cloud_host = cloud_host
        self.cloud_credential = cloud_credential

        self._mqtt_client: mqtt.Client | None = None
        self._connected = False
        self._had_stable_connection = False  # Track if we've had a stable connection
        self._current_connection_type: str = (
            CONNECTION_STATUS_DISCONNECTED  # Track current connection
        )
        self._preferred_connection_type: str = (
            self._get_preferred_connection_type()
        )  # Store preferred type
        self._using_fallback: bool = False  # Track if we're using fallback connection
        self._last_reconnect_attempt = 0.0  # Track last reconnection attempt
        self._reconnect_backoff = 30.0  # Wait 30 seconds between reconnect attempts
        self._preferred_retry_interval = (
            300.0  # Retry preferred connection every 5 minutes
        )
        self._intentional_disconnect = False  # Track intentional disconnections
        self._rst_during_handshake = False  # RST arrived before CONNACK (async path)
        self._network_attempted = False
        self._connect_lock = asyncio.Lock()
        self._robot_start_lock = asyncio.Lock()
        self._robot_start_pending = False
        self._robot_start_previous_clean_id: str | None = None
        self._connection_callback_lock = threading.RLock()
        self._reconnect_task: asyncio.Task | None = None
        self._preferred_retry_task: asyncio.Task | None = None
        self._fallback_since: float | None = None
        self._connection_callbacks: list[Callable[[], None]] = []
        self._local_connect_block_until = 0.0
        self._local_failure_count = 0

        # Heartbeat mechanism to keep device active and get regular updates
        self._heartbeat_interval = 30.0  # Send REQUEST-CURRENT-STATE every 30 seconds
        self._heartbeat_task: asyncio.Task | None = None
        self._last_heartbeat = 0.0
        self._ha_stop_unsub: Callable[[], None] | None = None
        self._state_data: dict[str, Any] = {}
        # End of the dock work timer (epoch seconds) from a Spot+Scrub
        # prop.post work_time message; see robot_dock_timer_end.
        self._dock_timer_end: float | None = None
        # Set once a full CURRENT-STATE message has been processed, so setup can
        # skip re-requesting state the device has already sent after connecting.
        self._current_state_received = False
        self._environmental_data: dict[str, Any] = {}
        self._faults_data: dict[str, Any] = {}  # Raw fault data from device
        self._message_callbacks: list[Callable[[str, dict[str, Any]], None]] = []

        # Recently-commanded product-state values, so a stale/racing device
        # reply (e.g. a heartbeat CURRENT-STATE in flight before the command
        # was applied) can't snap a just-changed value back to its old state.
        self._pending_state_values: dict[str, tuple[Any, float]] = {}
        self._pending_state_ttl = (
            10.0  # seconds a pending value guards against contradiction
        )

        # Power control capability detection
        self._fpwr_message_count = 0  # Track messages containing fpwr
        self._fmod_message_count = 0  # Track messages containing fmod
        self._total_state_messages = 0  # Total STATE-CHANGE messages received
        self._power_control_type: str | None = (
            None  # "fpwr" or "fmod" or None (detecting)
        )
        self._environmental_callbacks: list[
            Callable[[], None]
        ] = []  # Environmental update callbacks

        _LOGGER.debug(
            "Initialized environmental data as empty dict for %s",
            mask_serial(serial_number),
        )

        # Device info from successful connection
        self._device_info: dict[str, Any] | None = None
        self._firmware_version: str = "Unknown"

    def _is_robot_vacuum(self) -> bool:
        """Check if device is a robot vacuum that requires MQTT 3.1.

        Robot vacuums (360 Eye, 360 Heurist) require MQTT protocol version 3.1.
        Other devices (fans, purifiers) work with newer protocol versions.
        """
        return DEVICE_CATEGORY_ROBOT in self.device_category

    def _robot_idle_on_dock(self) -> bool:
        """Check if device is a robot vacuum that is not out cleaning or mapping.

        A docked robot goes to sleep when nothing talks to it and wakes up on
        the next command. Every request keeps it awake (the MyDyson app has the
        same effect for as long as it is open), so the periodic polls are
        skipped in this state. Nothing is lost: the robot pushes STATE-CHANGE
        messages on its own, and the current state is requested once on every
        (re)connect.
        """
        return self._is_robot_vacuum() and not self._robot_session_active

    def _get_preferred_connection_type(self) -> str:
        """Determine the preferred connection type based on connection_type setting."""
        if self.connection_type == "cloud_only":
            return "cloud"
        elif self.connection_type == "cloud_local_fallback":
            return "cloud"
        else:
            # local_only, local_cloud_fallback, or any unknown type defaults to local
            return "local"

    async def connect(self, force: bool = False) -> bool:
        """Establish MQTT connection to the Dyson device.

        Attempts to connect using the configured connection strategy:
        - local_only: Direct local network connection only
        - cloud_only: Dyson cloud service connection only
        - local_cloud_fallback: Local first, cloud fallback if local fails

        The connection process includes:
        1. MQTT client initialization with proper credentials
        2. SSL/TLS setup for secure communication
        3. Topic subscription for device state and environmental data
        4. Heartbeat task initialization for connection monitoring
        5. Initial state and environmental data requests

        Args:
            force: If True, bypass reconnection backoff and attempt connection immediately

        Returns:
            True if connection successful, False if all connection attempts failed

        Raises:
            Exception: If MQTT client setup fails or connection parameters invalid

        Example:
            Connect with automatic failover:

            >>> device = DysonDevice(
            >>>     hass=hass,
            >>>     serial_number="VS6-EU-HJA1234A",
            >>>     host="192.168.1.100",
            >>>     credential="local_credential",
            >>>     connection_type="local_cloud_fallback",
            >>>     cloud_host="cloud.dyson.com",
            >>>     cloud_credential="cloud_credential"
            >>> )
            >>>
            >>> success = await device.connect()
            >>> if success:
            >>>     print(f"Connected: {device.connection_status}")
            >>>     # Device ready for commands and data collection
            >>> else:
            >>>     print("Failed to connect to device")

        Note:
            Connection is performed asynchronously and includes automatic
            retry logic. The heartbeat task is started upon successful
            connection to monitor connection health and trigger reconnection
            if the connection is lost.
        """
        # Dyson's embedded MQTT broker handles connection churn poorly.  Do not
        # queue overlapping connect() calls: a second caller that waits behind
        # the lock would immediately tear down the connection the first caller
        # just established, creating an orphan/reconnect storm.
        if self._connect_lock.locked():
            _LOGGER.debug(
                "Connection attempt already in progress for %s; suppressing duplicate attempt",
                self._log_serial,
            )
            return self._connected

        async with self._connect_lock:
            if self._connected and not force:
                _LOGGER.debug(
                    "Device %s is already connected; skipping duplicate connect()",
                    self._log_serial,
                )
                return True

            # Check reconnection backoff to prevent rapid reconnection attempts
            if not self._check_reconnect_backoff(force):
                return False

            self._last_reconnect_attempt = time.time()

            # Try preferred connection after disconnection
            if await self._try_preferred_connection_after_disconnect():
                return True

            # Try connections in order
            return await self._try_connection_order()

    def _record_local_connection_failure(self, reason: str) -> None:
        """Back off local MQTT after failures to avoid overloading Dyson brokers."""
        self._local_failure_count += 1
        delay = min(300.0, 30.0 * (2 ** (self._local_failure_count - 1)))
        self._local_connect_block_until = time.time() + delay
        _LOGGER.warning(
            "Local MQTT connection failed for %s (%s); suppressing local retries for %.0f seconds",
            self._log_serial,
            reason,
            delay,
        )

    def _record_local_connection_success(self) -> None:
        """Clear local MQTT failure backoff after a successful connection."""
        self._local_failure_count = 0
        self._local_connect_block_until = 0.0

    def _check_reconnect_backoff(self, force: bool = False) -> bool:
        """Check if reconnection backoff period has passed."""
        current_time = time.time()

        # Allow immediate connection attempts if force is True
        if force:
            _LOGGER.debug(
                "Bypassing reconnection backoff for %s due to forced connection attempt",
                self._log_serial,
            )
            return True

        if current_time - self._last_reconnect_attempt < self._reconnect_backoff:
            time_remaining = self._reconnect_backoff - (
                current_time - self._last_reconnect_attempt
            )
            _LOGGER.debug(
                "Reconnection backoff active for %s, waiting %.1f more seconds",
                self._log_serial,
                time_remaining,
            )
            return False
        return True

    async def _try_preferred_connection_after_disconnect(self) -> bool:
        """Try preferred connection after disconnection."""
        if not self._connected and self._using_fallback:
            _LOGGER.debug(
                "Attempting to reconnect to preferred connection after disconnection for %s",
                self._log_serial,
            )

            preferred_host, preferred_credential = self._get_connection_details(
                self._preferred_connection_type
            )
            if preferred_host and preferred_credential:
                if await self._attempt_connection(
                    self._preferred_connection_type,
                    preferred_host,
                    preferred_credential,
                ):
                    self._using_fallback = False
                    self._current_connection_type = (
                        CONNECTION_STATUS_LOCAL
                        if self._preferred_connection_type == "local"
                        else CONNECTION_STATUS_CLOUD
                    )
                    self._end_fallback_episode()
                    self._notify_connection_callbacks()
                    _LOGGER.info(
                        "Successfully reconnected to preferred connection (%s) after disconnection for %s",
                        self._preferred_connection_type.upper(),
                        self._log_serial,
                    )
                    return True

            _LOGGER.debug(
                "Failed to reconnect to preferred connection, falling back to connection order"
            )
        return False

    async def _try_connection_order(self) -> bool:
        """Try connections in order until one succeeds."""
        connection_attempts = self._get_connection_order()

        # Try each connection method in order
        for conn_type, host, credential in connection_attempts:
            if host is None or credential is None:
                _LOGGER.debug(
                    "Skipping %s connection - missing host or credential", conn_type
                )
                continue

            _LOGGER.debug(
                "Attempting %s connection to %s for device %s",
                conn_type,
                host,
                self._log_serial,
            )

            if await self._attempt_connection(conn_type, host, credential):
                # Track if we're using fallback
                self._using_fallback = conn_type != self._preferred_connection_type
                self._current_connection_type = (
                    CONNECTION_STATUS_LOCAL
                    if conn_type == "local"
                    else CONNECTION_STATUS_CLOUD
                )
                if self._using_fallback:
                    self._start_preferred_retry()
                else:
                    self._end_fallback_episode()
                self._notify_connection_callbacks()

                _LOGGER.info(
                    "Successfully connected to %s via %s%s",
                    self._log_serial,
                    conn_type.upper(),
                    " (fallback)" if self._using_fallback else "",
                )
                return True

        _LOGGER.error("Failed to connect to device %s via any method", self._log_serial)
        self._current_connection_type = CONNECTION_STATUS_DISCONNECTED
        return False

    def add_connection_callback(self, callback: Callable[[], None]) -> None:
        """Register a callback for connection and retry outcome changes."""
        self._connection_callbacks.append(callback)

    def remove_connection_callback(self, callback: Callable[[], None]) -> None:
        """Remove a previously registered connection callback."""
        if callback in self._connection_callbacks:
            self._connection_callbacks.remove(callback)

    def _notify_connection_callbacks(self) -> None:
        """Notify listeners on the Home Assistant event loop."""
        for callback in tuple(self._connection_callbacks):
            self.hass.loop.call_soon_threadsafe(callback)

    @property
    def fallback_since(self) -> float | None:
        """Return the monotonic start of the current fallback episode."""
        return self._fallback_since

    def _start_preferred_retry(self) -> None:
        """Start the periodic preferred-connection retry when using fallback."""
        if self._fallback_since is None:
            self._fallback_since = time.monotonic()
        if self._preferred_retry_task is None or self._preferred_retry_task.done():
            self._preferred_retry_task = self.hass.async_create_background_task(
                self._preferred_retry_loop(),
                name=f"dyson-preferred-retry-{self._log_serial}",
            )

    def _end_fallback_episode(self) -> None:
        """Clear fallback evidence and stop any other retry task."""
        self._fallback_since = None
        task = self._preferred_retry_task
        if task is not None and not task.done():
            try:
                current = asyncio.current_task()
            except RuntimeError:
                current = None
            if task is not current:
                task.cancel()
                self._preferred_retry_task = None

    async def _stop_preferred_retry(self) -> None:
        """Cancel and await the retry task, including candidate cleanup."""
        task = self._preferred_retry_task
        if task is not None and task is not asyncio.current_task():
            task.cancel()
            try:
                await task
            except asyncio.CancelledError:
                pass
            if self._preferred_retry_task is task:
                self._preferred_retry_task = None

    async def _preferred_retry_loop(self) -> None:
        """Periodically retry the preferred path without interrupting fallback."""
        try:
            while self._fallback_since is not None:
                await asyncio.sleep(self._preferred_retry_interval)
                if not self._connected or not self._using_fallback:
                    continue
                try:
                    await self._retry_preferred_on_fallback()
                except Exception:
                    _LOGGER.exception(
                        "Preferred connection retry failed for %s", self._log_serial
                    )
        except asyncio.CancelledError:
            raise
        finally:
            if self._preferred_retry_task is asyncio.current_task():
                self._preferred_retry_task = None

    async def _retry_preferred_on_fallback(self) -> None:
        """Try an isolated MQTT client and promote it only after its handshake."""
        async with self._connect_lock:
            if not self._connected or not self._using_fallback:
                return
            host, credential = self._get_connection_details(
                self._preferred_connection_type
            )
            if not host or not credential:
                _LOGGER.warning(
                    "Cannot retry preferred %s connection for %s: missing connection details",
                    self._preferred_connection_type,
                    self._log_serial,
                )
                return
            if (
                self._preferred_connection_type == "local"
                and time.time() < self._local_connect_block_until
            ):
                return

            candidate = _PreferredConnectionCandidate(self)
            candidate._local_failure_count = self._local_failure_count
            candidate._local_connect_block_until = self._local_connect_block_until
            try:
                attempt = asyncio.create_task(
                    candidate._attempt_connection(
                        self._preferred_connection_type, host, credential
                    )
                )
                try:
                    success = await asyncio.shield(attempt)
                except asyncio.CancelledError:
                    await attempt
                    raise
                self._local_failure_count = candidate._local_failure_count
                self._local_connect_block_until = candidate._local_connect_block_until
                if success and self._connected and self._using_fallback:
                    old_client = candidate.promote()
                    if old_client is not None:
                        self._notify_connection_callbacks()
                        close_task = asyncio.create_task(
                            self._close_mqtt_client(old_client)
                        )
                        try:
                            await asyncio.shield(close_task)
                        except asyncio.CancelledError:
                            await close_task
                            raise
                        return
            finally:
                if not candidate.promoted:
                    await candidate.disconnect()

    async def _close_mqtt_client(self, client: mqtt.Client) -> None:
        """Stop a retired MQTT client without changing active connection state."""
        try:
            await self.hass.async_add_executor_job(client.disconnect)
        except (OSError, RuntimeError) as err:
            _LOGGER.debug("Could not disconnect retired MQTT client: %s", err)
        try:
            await self.hass.async_add_executor_job(client.loop_stop)
        except (OSError, RuntimeError) as err:
            _LOGGER.warning("Could not stop retired MQTT client: %s", err)

    def _get_connection_details(self, conn_type: str) -> tuple[str | None, str | None]:
        """Get connection details for a specific connection type."""
        if conn_type == "local":
            return self.host, self.credential
        elif conn_type == "cloud":
            return self.cloud_host, self.cloud_credential
        return None, None

    def _get_connection_order(self) -> list[tuple[str, str | None, str | None]]:
        """Get the connection order based on connection type."""
        if self.connection_type == "local_only":
            return [("local", self.host, self.credential)]
        elif self.connection_type == "cloud_only":
            return [("cloud", self.cloud_host, self.cloud_credential)]
        elif self.connection_type == "local_cloud_fallback":
            return [
                ("local", self.host, self.credential),
                ("cloud", self.cloud_host, self.cloud_credential),
            ]
        elif self.connection_type == "cloud_local_fallback":
            return [
                ("cloud", self.cloud_host, self.cloud_credential),
                ("local", self.host, self.credential),
            ]
        else:
            # Default to local with cloud fallback
            return [
                ("local", self.host, self.credential),
                ("cloud", self.cloud_host, self.cloud_credential),
            ]

    async def _attempt_connection(
        self, conn_type: str, host: str, credential: str
    ) -> bool:
        """Attempt a single connection method."""

        try:
            _LOGGER.debug("Connecting to device %s at %s", self._log_serial, host)
            _LOGGER.debug(
                "Using credential length: %s", len(credential) if credential else 0
            )
            _LOGGER.debug("Using MQTT prefix: %s", self.mqtt_prefix)

            # Skip connection if host or credential is missing
            if not host or not credential:
                _LOGGER.debug(
                    "Missing host or credential for %s connection to %s",
                    conn_type,
                    self._log_serial,
                )
                return False

            if conn_type == "local":
                return await self._attempt_local_connection(host, credential)
            else:  # cloud connection
                return await self._attempt_cloud_connection(host, credential)

        except Exception as err:
            _LOGGER.error("Connection attempt failed for %s: %s", self._log_serial, err)
            return False

    async def _test_network_connectivity(self, host: str, port: int = 1883) -> bool:
        """Test basic network connectivity to device."""
        try:
            # Attempt to establish a basic socket connection
            _LOGGER.debug("Testing network connectivity to %s:%s", host, port)

            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(5)  # 5 second timeout

            try:
                await self.hass.async_add_executor_job(sock.connect, (host, port))
                _LOGGER.debug(
                    "Network connectivity test successful for %s:%s", host, port
                )
                return True
            finally:
                sock.close()

        except socket.gaierror as err:
            _LOGGER.warning(
                "DNS resolution failed for %s: %s. "
                "Device hostname is not resolvable on local network.",
                host,
                err,
            )
            return False
        except (TimeoutError, ConnectionError, OSError) as err:
            _LOGGER.warning(
                "Network connectivity test failed for %s:%s: %s. "
                "Device may be unreachable or port blocked.",
                host,
                port,
                err,
            )
            return False
        except Exception as err:
            _LOGGER.warning(
                "Unexpected error during network test for %s:%s: %s", host, port, err
            )
            return False

    async def _attempt_local_connection(self, host: str, credential: str) -> bool:
        """Attempt local MQTT connection."""
        # Reset before each attempt so a stale True from a previous call cannot
        # contaminate the retry / fallback logic in this attempt.
        self._rst_during_handshake = False
        try:
            now = time.time()
            if now < self._local_connect_block_until:
                remaining = self._local_connect_block_until - now
                _LOGGER.info(
                    "Skipping local MQTT connection to %s for %s; local retry backoff active for %.0f seconds",
                    host,
                    self._log_serial,
                    remaining,
                )
                return False

            # Stop any still-running MQTT loop before starting a new connection.
            # If the previous connection ended with an unexpected disconnect (e.g.
            # network drop), _on_disconnect sets self._connected = False but leaves
            # loop_start()'s background thread alive.  Paho's built-in auto-reconnect
            # will then fire on that orphaned client.  Because we use a stable
            # client_id, the orphaned client's reconnect would steal the broker
            # session back from the freshly-established connection, causing the
            # device to fall offline again.  Stopping the loop here prevents that.
            if self._mqtt_client is not None:
                try:
                    # disconnect() first so the background thread stops its
                    # auto-reconnect loop promptly; loop_stop() then unblocks fast.
                    try:
                        await self.hass.async_add_executor_job(
                            self._mqtt_client.disconnect
                        )
                    except Exception:
                        pass  # Socket may already be closed
                    await self.hass.async_add_executor_job(self._mqtt_client.loop_stop)
                except Exception as stop_err:
                    _LOGGER.debug(
                        "Failed to stop previous MQTT loop for %s: %s",
                        self._log_serial,
                        stop_err,
                    )
                self._mqtt_client = None

            # Do not open a separate raw TCP probe before the real MQTT CONNECT.
            # Dyson's embedded broker can leave half-open/stale state when HA
            # rapidly opens and closes TCP sessions; the MQTT CONNECT below is
            # the authoritative connectivity test and avoids doubling SYN load.

            # Build the ordered list of client IDs to try.
            # Strategy: stable sha256 ID first — attempts MQTT best practices for
            # session persistence and clean reconnects.
            # If the broker RSTs the initial connect() call with the stable ID —
            # its non-compliant response to a reconnect while the previous session's
            # keepalive timer is still active retry immediately with a random UUID for
            # compatibility with older Dyson firmware which does not follow MQTT
            # session management best practices and can get stuck refusing connections
            # for the stable ID until its keepalive expires (~90 s).
            # This retry logic allows for a successful connection much sooner in that
            # scenario, improving user experience when restarting Home Assistant or
            # recovering from network blips.
            stable_client_id = (
                self._mqtt_client_id
                or hashlib.sha256(self.serial_number.encode()).hexdigest()[:23]
            )
            # Sentinel None means "generate a fresh random UUID for this slot".
            client_ids_to_try: list[str | None] = [stable_client_id, None]
            username = self.serial_number

            for attempt_index, client_id_or_sentinel in enumerate(client_ids_to_try):
                # Resolve the sentinel to an actual client ID.
                client_id: str
                if client_id_or_sentinel is None:
                    # Use .hex[:23] so we stay within the MQTT 3.1 23-char limit.
                    client_id = uuid.uuid4().hex[:23]
                    _LOGGER.info(
                        "Stable client ID rejected by %s broker (connection reset, "
                        "likely stale session from previous connection) – "
                        "retrying with random client ID",
                        self._log_serial,
                    )
                else:
                    client_id = client_id_or_sentinel

                # Clean up any paho client left over from the previous iteration
                # (connection was reset before loop_start, so loop_stop is a no-op
                # but disconnect should still be attempted to flush the socket).
                if self._mqtt_client is not None:
                    try:
                        await self.hass.async_add_executor_job(
                            self._mqtt_client.disconnect
                        )
                    except Exception:
                        pass
                    try:
                        await self.hass.async_add_executor_job(
                            self._mqtt_client.loop_stop
                        )
                    except Exception:
                        pass
                    self._mqtt_client = None

                _LOGGER.debug(
                    "Using MQTT client ID: %s (attempt %d)",
                    mask_token(client_id),
                    attempt_index + 1,
                )
                _LOGGER.debug("Using MQTT username: %s", mask_serial(username))

                # Robot vacuums require MQTT protocol version 3.1.
                # Other devices (fans, purifiers) use the default (3.1.1).
                if self._is_robot_vacuum():
                    mqtt_client = mqtt.Client(
                        client_id=client_id,
                        callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
                        protocol=mqtt.MQTTv31,
                        reconnect_on_failure=False,
                    )
                    _LOGGER.debug(
                        "Using MQTT 3.1 for robot vacuum %s", self._log_serial
                    )
                else:
                    mqtt_client = mqtt.Client(
                        client_id=client_id,
                        callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
                        reconnect_on_failure=False,
                    )
                    _LOGGER.debug(
                        "Using default MQTT protocol for %s", self._log_serial
                    )
                self._mqtt_client = mqtt_client

                # Limit paho's auto-reconnect backoff so loop_stop() completes
                # quickly.  Without this the default max_delay is 128 s, causing
                # loop_stop() to block while the thread sleeps between retries.
                mqtt_client.reconnect_delay_set(min_delay=1, max_delay=3)
                mqtt_client.enable_logger(logger=None)

                # Set up authentication and callbacks.
                mqtt_client.username_pw_set(username, credential)
                mqtt_client.on_connect = self._on_connect
                mqtt_client.on_disconnect = self._on_disconnect
                mqtt_client.on_message = self._on_message

                port = 1883
                _LOGGER.debug("Attempting local MQTT connection to %s:%s", host, port)

                rst_detected = False
                try:
                    self._network_attempted = True
                    result = await self.hass.async_add_executor_job(
                        mqtt_client.connect, host, port, 60
                    )
                except ConnectionResetError as rst_err:
                    # Paho occasionally surfaces the RST as an exception rather
                    # than returning MQTT_ERR_CONN_LOST — handle both paths.
                    _LOGGER.info(
                        "Local broker for %s reset connection for client_id %s: %s",
                        self._log_serial,
                        client_id,
                        rst_err,
                    )
                    rst_detected = True
                    result = mqtt.MQTT_ERR_CONN_LOST
                # Any exception other than ConnectionResetError (socket.gaierror,
                # other ConnectionError, etc.) propagates to the outer handlers.

                # MQTT_ERR_CONN_LOST (7) returned directly by paho means the broker
                # sent TCP RST before/during the CONNECT packet — paho swallows the
                # underlying ConnectionResetError and converts it to this error code.
                # Treat it exactly the same as a raised ConnectionResetError.
                if result == mqtt.MQTT_ERR_CONN_LOST and not rst_detected:
                    _LOGGER.info(
                        "Local broker for %s rejected client_id %s with CONN_LOST "
                        "(likely stale session RST — broker does not comply with "
                        "MQTT §3.1.4 clean-session eviction)",
                        self._log_serial,
                        client_id,
                    )
                    rst_detected = True

                if rst_detected:
                    # Dyson's embedded broker violates MQTT §3.1.4: instead of
                    # evicting the old session when the same client_id reconnects,
                    # it RSTs the TCP connection.  This occurs in the ~90-second
                    # window after an abrupt disconnect while the device keepalive
                    # timer for the previous session is still active.
                    if attempt_index == 0:
                        # The stable ID has a stale session on the broker.
                        # Retry with a random UUID that the broker has never seen.
                        continue
                    _LOGGER.warning(
                        "Both stable and random client IDs rejected by %s broker; "
                        "falling back to cloud",
                        self._log_serial,
                    )
                    return False

                if result == mqtt.CONNACK_ACCEPTED:
                    # Start the network loop in a thread.
                    await self.hass.async_add_executor_job(mqtt_client.loop_start)

                    # Wait for connection to be established.
                    connection_success = await self._wait_for_connection("local")

                    if not connection_success:
                        # Clean up failed connection attempt.
                        # Call disconnect() BEFORE loop_stop(): disconnect() signals
                        # paho that this is an intentional close, preventing the
                        # background thread from sleeping through its auto-reconnect
                        # backoff before finally seeing _thread_terminate.  Without
                        # this, loop_stop() can block for up to reconnect_delay_max
                        # seconds (capped to 3 s by reconnect_delay_set above).
                        try:
                            try:
                                await self.hass.async_add_executor_job(
                                    mqtt_client.disconnect
                                )
                            except Exception:
                                pass  # Socket may already be closed by device
                            await self.hass.async_add_executor_job(
                                mqtt_client.loop_stop
                            )
                            self._mqtt_client = None
                            _LOGGER.debug(
                                "Cleaned up failed local connection attempt for %s",
                                self._log_serial,
                            )
                        except Exception as cleanup_err:
                            _LOGGER.debug(
                                "Failed to clean up connection for %s: %s",
                                self._log_serial,
                                cleanup_err,
                            )

                        # Async RST path: connect() returned 0 (TCP established),
                        # loop started, but the broker RST'd the connection before
                        # sending CONNACK.  _on_disconnect will have set
                        # _rst_during_handshake=True.  Treat it identically to the
                        # synchronous MQTT_ERR_CONN_LOST path above.
                        if self._rst_during_handshake:
                            self._rst_during_handshake = False
                            _LOGGER.info(
                                "Stable client ID rejected by %s broker via async "
                                "handshake RST (likely stale session from previous "
                                "connection) — retrying with random client ID",
                                self._log_serial,
                            )
                            if attempt_index == 0:
                                continue
                            _LOGGER.warning(
                                "Both stable and random client IDs rejected by %s "
                                "broker via handshake RST; falling back to cloud",
                                self._log_serial,
                            )
                            return False

                    if connection_success:
                        self._record_local_connection_success()
                    else:
                        self._record_local_connection_failure("handshake-timeout")
                    return connection_success
                else:
                    _LOGGER.warning(
                        "Local MQTT connection to %s failed with result: %s. "
                        "Common causes: device not reachable, mDNS resolution failure, "
                        "network firewall blocking port 1883, or device on different VLAN. "
                        "Consider using cloud-only connection type if local network issues persist.",
                        host,
                        result,
                    )
                    self._record_local_connection_failure(f"mqtt-result-{result}")
                    return False

            return False  # Both client ID attempts exhausted (should not reach here)

        except socket.gaierror as err:
            _LOGGER.warning(
                "DNS resolution failed for %s: %s. "
                "Device may not be discoverable on local network. "
                "Try using the device's IP address instead of hostname, "
                "or switch to cloud-only connection.",
                host,
                err,
            )
            return False
        except ConnectionError as err:
            _LOGGER.warning(
                "Network connection failed to %s: %s. "
                "Check if device is on same network segment and port 1883 is accessible.",
                host,
                err,
            )
            self._record_local_connection_failure(type(err).__name__)
            return False
        except Exception as err:
            _LOGGER.error("Local connection failed: %s", err)
            self._record_local_connection_failure(type(err).__name__)
            return False

    async def _attempt_cloud_connection(self, host: str, credential: str) -> bool:
        """Attempt AWS IoT WebSocket MQTT connection."""
        # Reset before each attempt so a stale True from a previous call cannot
        # contaminate the retry / fallback logic in this attempt.
        self._rst_during_handshake = False
        try:
            # Stop any still-running MQTT loop before starting a new connection.
            # Same reasoning as in _attempt_local_connection: an orphaned paho thread
            # with auto-reconnect would steal the new session on the cloud broker.
            if self._mqtt_client is not None:
                try:
                    # disconnect() first so the background thread stops its
                    # auto-reconnect loop promptly; loop_stop() then unblocks fast.
                    try:
                        await self.hass.async_add_executor_job(
                            self._mqtt_client.disconnect
                        )
                    except Exception:
                        pass  # Socket may already be closed
                    await self.hass.async_add_executor_job(self._mqtt_client.loop_stop)
                except Exception as stop_err:
                    _LOGGER.debug(
                        "Failed to stop previous MQTT loop for %s: %s",
                        self._log_serial,
                        stop_err,
                    )
                self._mqtt_client = None

            # Parse AWS IoT credentials from JSON string
            try:
                cloud_credentials = json.loads(credential)
                client_id = cloud_credentials.get("client_id", "")
                custom_authorizer_name = cloud_credentials.get(
                    "custom_authorizer_name", ""
                )
                token_key = cloud_credentials.get("token_key", "token")
                token_value = cloud_credentials.get("token_value", "")
                token_signature = cloud_credentials.get("token_signature", "")

                if not all(
                    [client_id, custom_authorizer_name, token_value, token_signature]
                ):
                    _LOGGER.error(
                        "Incomplete AWS IoT credentials: client_id=%s, authorizer=%s, token=%s, signature=%s",
                        bool(client_id),
                        bool(custom_authorizer_name),
                        bool(token_value),
                        bool(token_signature),
                    )
                    return False

                _LOGGER.debug(
                    "Parsed AWS IoT credentials: client_id=%s, authorizer=%s",
                    mask_token(client_id),
                    mask_token(custom_authorizer_name),
                )
                _LOGGER.debug("AWS IoT client_id length: %s", len(client_id))

            except (json.JSONDecodeError, KeyError) as err:
                _LOGGER.error("Failed to parse cloud credentials: %s", err)
                return False

            # Create paho MQTT client for WebSocket connection with exact client_id
            # Note: For AWS IoT, the client_id must be exact - no prefixes allowed
            mqtt_client = mqtt.Client(
                client_id=client_id,
                transport="websockets",
                reconnect_on_failure=False,
            )

            _LOGGER.debug(
                "Created MQTT client with exact ID: %s", mask_token(client_id)
            )
            _LOGGER.debug(
                "MQTT client internal ID: %s", mask_token(str(mqtt_client._client_id))
            )

            self._mqtt_client = mqtt_client

            # Limit paho's auto-reconnect backoff so loop_stop() completes quickly.
            mqtt_client.reconnect_delay_set(min_delay=1, max_delay=3)

            # Disable automatic reconnection - we handle reconnection ourselves
            mqtt_client.enable_logger(
                logger=None
            )  # Disable MQTT client logging to reduce noise

            # Set up TLS for secure WebSocket connection
            # Use executor to avoid blocking SSL operations in the event loop
            await self.hass.async_add_executor_job(mqtt_client.tls_set)

            # Set up WebSocket headers for AWS IoT Custom Authorizer
            # Following OpenDyson Go implementation: use HTTP headers instead of query parameters
            websocket_headers = {
                "Host": host,
                token_key: token_value,  # Token value in header
                "X-Amz-CustomAuthorizer-Name": custom_authorizer_name,
                "X-Amz-CustomAuthorizer-Signature": token_signature,
            }

            # Set custom WebSocket headers (if paho-mqtt supports it)
            if hasattr(mqtt_client, "ws_set_options"):
                # Set WebSocket path and headers (following OpenDyson pattern)
                mqtt_client.ws_set_options(path="/mqtt", headers=websocket_headers)
                _LOGGER.debug(
                    "Set WebSocket headers: %s", list(websocket_headers.keys())
                )
            else:
                _LOGGER.warning(
                    "WebSocket options not supported in this paho-mqtt version"
                )

            # Set up callbacks
            mqtt_client.on_connect = self._on_connect
            mqtt_client.on_disconnect = self._on_disconnect
            mqtt_client.on_message = self._on_message

            # Connect to AWS IoT WebSocket endpoint on port 443
            port = 443
            _LOGGER.debug(
                "Attempting AWS IoT WebSocket connection to %s:%s", host, port
            )

            self._network_attempted = True
            result = await self.hass.async_add_executor_job(
                mqtt_client.connect, host, port, 60
            )

            if result == mqtt.CONNACK_ACCEPTED:
                # Start the network loop in a thread
                await self.hass.async_add_executor_job(mqtt_client.loop_start)

                # Wait for connection to be established
                connection_success = await self._wait_for_connection("cloud")

                if not connection_success:
                    # Clean up failed connection attempt.
                    # Call disconnect() first (see local cleanup comments).
                    try:
                        try:
                            await self.hass.async_add_executor_job(
                                mqtt_client.disconnect
                            )
                        except Exception:
                            pass  # Socket may already be closed
                        await self.hass.async_add_executor_job(mqtt_client.loop_stop)
                        self._mqtt_client = None
                        _LOGGER.debug(
                            "Cleaned up failed cloud connection attempt for %s",
                            self._log_serial,
                        )
                    except Exception as cleanup_err:
                        _LOGGER.debug(
                            "Failed to clean up connection for %s: %s",
                            self._log_serial,
                            cleanup_err,
                        )

                return connection_success
            else:
                _LOGGER.debug(
                    "AWS IoT WebSocket connection failed with result: %s", result
                )
                return False

        except Exception as err:
            _LOGGER.error("AWS IoT connection failed: %s", err)
            return False

    async def _wait_for_connection(self, conn_type: str) -> bool:
        """Wait for MQTT connection to be established."""
        connection_timeout = 5  # Reduced to 5 seconds timeout for faster failover
        check_interval = 0.1  # Check every 100ms
        elapsed_time = 0.0

        while elapsed_time < connection_timeout:
            if self._connected:
                _LOGGER.info(
                    "Successfully connected to device %s via %s after %.1f seconds",
                    self._log_serial,
                    conn_type,
                    elapsed_time,
                )
                return True

            # Broker RST'd the handshake asynchronously — no point waiting out the
            # full timeout; the retry loop will handle it.  Returning early (within
            # one polling interval, ~100 ms) ensures we reach loop_stop() before
            # paho's 1-second min reconnect delay fires, so we see only one RST
            # per attempt instead of multiple paho auto-reconnect attempts.
            if self._rst_during_handshake:
                _LOGGER.debug(
                    "RST detected during handshake for %s via %s after %.1f seconds — aborting connection wait",
                    self._log_serial,
                    conn_type,
                    elapsed_time,
                )
                return False

            await asyncio.sleep(check_interval)
            elapsed_time += check_interval

        _LOGGER.debug(
            "Connection timeout for device %s via %s after %.1f seconds",
            self._log_serial,
            conn_type,
            elapsed_time,
        )
        return False

    def _cancel_reconnect_task(self) -> None:
        """Cancel any queued automatic reconnect attempt."""
        if self._reconnect_task and not self._reconnect_task.done():
            self._reconnect_task.cancel()
        self._reconnect_task = None

    def _schedule_reconnect_after_disconnect(self) -> None:
        """Schedule one reconnect attempt after an unexpected MQTT disconnect.

        Paho invokes ``on_disconnect`` from its network-loop thread, so all
        Home Assistant/device work must be handed back to the HA event loop.
        The coordinator only marks the device unavailable on refresh; it does
        not call ``connect()`` once the device has dropped. Without this task a
        transient local MQTT disconnect leaves the entity unavailable until a
        manual config-entry reload or button press.
        """
        if self._reconnect_task and not self._reconnect_task.done():
            _LOGGER.debug(
                "Reconnect already scheduled for %s; not scheduling duplicate",
                self._log_serial,
            )
            return

        def _create_task() -> None:
            self._reconnect_task = self.hass.async_create_task(
                self._reconnect_after_disconnect()
            )

        self.hass.loop.call_soon_threadsafe(_create_task)

    async def _reconnect_after_disconnect(self) -> None:
        """Recover from an unexpected MQTT disconnect with paced retries."""
        try:
            # Let paho finish disconnect callback cleanup and avoid immediate
            # reconnect churn against the Dyson's fragile embedded broker.
            await asyncio.sleep(5)

            while not self._intentional_disconnect and not self._connected:
                _LOGGER.info(
                    "Attempting automatic reconnect for %s after unexpected MQTT disconnect",
                    self._log_serial,
                )
                success = await self.connect(force=True)
                if success:
                    _LOGGER.info(
                        "Automatic reconnect succeeded for %s", self._log_serial
                    )
                    return

                wait_seconds = max(
                    self._reconnect_backoff,
                    self._local_connect_block_until - time.time(),
                )
                wait_seconds = min(300.0, max(5.0, wait_seconds))
                _LOGGER.warning(
                    "Automatic reconnect failed for %s; retrying in %.0f seconds",
                    self._log_serial,
                    wait_seconds,
                )
                await asyncio.sleep(wait_seconds)
        except asyncio.CancelledError:
            _LOGGER.debug("Automatic reconnect cancelled for %s", self._log_serial)
            raise
        except Exception as err:
            _LOGGER.warning(
                "Automatic reconnect errored for %s: %s", self._log_serial, err
            )
        finally:
            self._reconnect_task = None

    @property
    def connection_status(self) -> str:
        """Return current connection status."""
        return self._current_connection_type

    async def disconnect(self) -> None:
        """Disconnect from the device."""
        self._cancel_reconnect_task()
        await self._stop_preferred_retry()

        # Stop heartbeat before disconnecting
        await self._stop_heartbeat()

        # Mark this as an intentional disconnect
        self._intentional_disconnect = True

        if self._mqtt_client:
            try:
                _LOGGER.debug("Disconnecting from device %s", self._log_serial)
                # disconnect() first so paho does not keep its loop thread alive
                # in an auto-reconnect sleep before loop_stop() can terminate it.
                try:
                    await self.hass.async_add_executor_job(self._mqtt_client.disconnect)
                except Exception:
                    pass  # Socket may already be closed
                await self.hass.async_add_executor_job(self._mqtt_client.loop_stop)
                self._mqtt_client = None
                self._connected = False
                self._state_data.pop("currentCleaningMode", None)
                self._current_connection_type = CONNECTION_STATUS_DISCONNECTED
                # Don't reset _using_fallback here - we want to remember if we were using fallback
                # for the next reconnection attempt
            except Exception as err:
                _LOGGER.error(
                    "Failed to disconnect from device %s: %s", self._log_serial, err
                )

    async def _start_heartbeat(self) -> None:
        """Start the heartbeat task to keep device active."""
        await self._stop_heartbeat()

        # If Home Assistant is still starting up, wait for it to complete
        if not self.hass.is_running:
            _LOGGER.debug(
                "Home Assistant is starting, delaying heartbeat for device %s",
                self._log_serial,
            )

            def start_heartbeat_after_startup(event: Any) -> None:  # noqa: ARG001
                """Start heartbeat after HA startup completes."""
                _LOGGER.debug(
                    "Home Assistant startup complete, starting heartbeat for device %s",
                    self._log_serial,
                )
                # Use call_soon_threadsafe to schedule task from potentially different thread
                self.hass.loop.call_soon_threadsafe(
                    lambda: self.hass.async_create_task(self._start_heartbeat_now())
                )

            # Register one-time listener for startup completion
            self.hass.bus.async_listen_once(
                EVENT_HOMEASSISTANT_STARTED, start_heartbeat_after_startup
            )
            return

        # Home Assistant is already running, start heartbeat immediately
        await self._start_heartbeat_now()

    async def _start_heartbeat_now(self) -> None:
        """Actually start the heartbeat loop."""
        _LOGGER.debug("Starting heartbeat for device %s", self._log_serial)
        self._last_heartbeat = time.time()  # Initialize heartbeat time
        self._heartbeat_task = self.hass.async_create_task(self._heartbeat_loop())

        # Cancel heartbeat on HA shutdown so the task doesn't outlive the
        # 'final writes' stage and trigger the 'Task still running' warning.
        def _stop_on_ha_stop(event: Any) -> None:  # noqa: ARG001
            if self._heartbeat_task and not self._heartbeat_task.done():
                self._heartbeat_task.cancel()

        self._ha_stop_unsub = self.hass.bus.async_listen_once(
            EVENT_HOMEASSISTANT_STOP, _stop_on_ha_stop
        )

    async def _stop_heartbeat(self) -> None:
        """Stop the heartbeat task."""
        # Unsubscribe the HA stop listener if it's still registered.
        if self._ha_stop_unsub is not None:
            self._ha_stop_unsub()
            self._ha_stop_unsub = None
        if self._heartbeat_task and not self._heartbeat_task.done():
            _LOGGER.debug("Stopping heartbeat for device %s", self._log_serial)
            self._heartbeat_task.cancel()
            try:
                await self._heartbeat_task
            except asyncio.CancelledError:
                pass
            self._heartbeat_task = None

    async def _heartbeat_loop(self) -> None:
        """Heartbeat loop that sends REQUEST-CURRENT-STATE every 30 seconds."""
        _LOGGER.debug("Heartbeat loop started for device %s", self._log_serial)

        while self._connected:
            try:
                await asyncio.sleep(self._heartbeat_interval)

                if not self._connected:
                    break

                if self._robot_idle_on_dock():
                    # Polling would keep a docked robot from going to sleep
                    continue

                current_time = time.time()
                if current_time - self._last_heartbeat >= self._heartbeat_interval:
                    _LOGGER.debug("Sending heartbeat to device %s", self._log_serial)
                    await self._request_current_state()
                    # Check for faults on each heartbeat per discovery.md requirements
                    await self._request_current_faults()
                    self._last_heartbeat = current_time

            except asyncio.CancelledError:
                _LOGGER.debug(
                    "Heartbeat loop cancelled for device %s", self._log_serial
                )
                raise
            except Exception as err:
                _LOGGER.error(
                    "Error in heartbeat loop for %s: %s", self._log_serial, err
                )
                # Brief pause before retry, but allow cancellation to propagate cleanly
                try:
                    await asyncio.sleep(5)
                except asyncio.CancelledError:
                    _LOGGER.debug(
                        "Heartbeat retry sleep cancelled for device %s",
                        self._log_serial,
                    )
                    raise

    async def force_reconnect(self) -> bool:
        """Force a reconnection attempt with preferred connection priority."""
        _LOGGER.info(
            "Force reconnect triggered for %s", mask_serial(self.serial_number)
        )

        self._cancel_reconnect_task()

        # Disconnect if currently connected
        if self._connected:
            await self.disconnect()

        # Attempt reconnection with full intelligent logic, bypassing retry backoff.
        return await self.connect(force=True)

    def _on_connect(
        self, client: mqtt.Client, userdata: Any, flags, rc, properties=None, *args
    ) -> None:
        """Handle MQTT connection callback."""
        with self._connection_callback_lock:
            self._handle_connect(client, userdata, flags, rc, properties, *args)

    def _handle_connect(
        self, client: mqtt.Client, userdata: Any, flags, rc, properties=None, *args
    ) -> None:
        """Process a connection callback while holding the callback lock."""
        if self._mqtt_client is not None and client is not self._mqtt_client:
            return
        if rc == mqtt.CONNACK_ACCEPTED:
            _LOGGER.info("MQTT connected to device %s", mask_serial(self.serial_number))
            self._connected = True
            self._had_stable_connection = (
                True  # Mark that we've had a successful connection
            )

            # Subscribe to device topics
            topics_to_subscribe = [
                f"{self.mqtt_prefix}/{self.serial_number}/status/current",
                f"{self.mqtt_prefix}/{self.serial_number}/status/faults",
                f"{self.mqtt_prefix}/{self.serial_number}/status/connection",
                f"{self.mqtt_prefix}/{self.serial_number}/status/software",
                f"{self.mqtt_prefix}/{self.serial_number}/status/summary",
                f"{self.mqtt_prefix}/{self.serial_number}/#",  # Subscribe to all topics for this device
            ]

            for topic in topics_to_subscribe:
                client.subscribe(topic)
                _LOGGER.debug(
                    "Subscribed to topic: %s",
                    topic.replace(self._log_serial, self._log_serial),
                )

            # Request initial device state (schedule safely from callback)
            # Note: REQUEST-CURRENT-STATE automatically includes environmental data
            self.hass.loop.call_soon_threadsafe(
                lambda: self.hass.async_create_task(self._request_current_state())
            )

            # Start heartbeat to keep device active and get regular updates
            self.hass.loop.call_soon_threadsafe(
                lambda: self.hass.async_create_task(self._start_heartbeat())
            )
        else:
            _LOGGER.error(
                "MQTT connection failed for device %s with code: %s",
                self._log_serial,
                rc,
            )

    def _on_disconnect(
        self,
        client: mqtt.Client,
        userdata: Any,
        disconnect_flags_or_rc,
        reason_code=None,
        properties=None,
        *args,
    ) -> None:
        """Serialize MQTT disconnection callbacks with client promotion."""
        with self._connection_callback_lock:
            self._handle_disconnect(
                client, userdata, disconnect_flags_or_rc, reason_code, properties, *args
            )

    def _handle_disconnect(
        self,
        client: mqtt.Client,
        userdata: Any,
        disconnect_flags_or_rc,
        reason_code=None,
        properties=None,
        *args,
    ) -> None:
        """Handle MQTT disconnection callback.

        Paho callback API v2 passes ``disconnect_flags`` before ``reason_code``;
        older callback shapes pass the return code directly in that position.
        Normalize both forms so we do not mistake a successful/clean v2 reason
        code for the ``DisconnectFlags`` object itself.
        """
        if self._mqtt_client is not None and client is not self._mqtt_client:
            return
        disconnect_flags = None
        rc = disconnect_flags_or_rc
        if reason_code is not None:
            disconnect_flags = disconnect_flags_or_rc
            rc = reason_code

        # Capture state before any mutations so we can reason about the cause.
        was_intentional = self._intentional_disconnect
        was_connected = self._connected  # True only if _on_connect previously fired

        # Use appropriate log level based on whether disconnect was intentional
        if was_intentional:
            _LOGGER.debug(
                "MQTT client disconnected for %s (intentional), code: %s",
                self._log_serial,
                rc,
            )
            self._intentional_disconnect = False
        else:
            _LOGGER.warning(
                "MQTT client disconnected for %s, code: %s", self._log_serial, rc
            )

        # Track RST-during-handshake: the broker closed the TCP connection before
        # sending CONNACK (Dyson firmware violation of MQTT §3.1.4).  This only
        # matters when we never reached _connected=True in this attempt and the
        # disconnect is not one we initiated ourselves.
        if not was_connected and not was_intentional:
            is_rst = (
                disconnect_flags is not None
                and hasattr(disconnect_flags, "is_disconnect_packet_from_server")
                and not disconnect_flags.is_disconnect_packet_from_server
            )
            if is_rst:
                self._rst_during_handshake = True

        self._connected = False
        self._state_data.pop("currentCleaningMode", None)
        self._current_connection_type = CONNECTION_STATUS_DISCONNECTED
        self._notify_connection_callbacks()

        # Stop heartbeat when disconnected
        self.hass.loop.call_soon_threadsafe(
            lambda: self.hass.async_create_task(self._stop_heartbeat())
        )

        if rc != mqtt.MQTT_ERR_SUCCESS and not was_connected:
            _LOGGER.debug(
                "Disconnection during connection attempt for %s, not applying fallback timer",
                self._log_serial,
            )

        if not was_intentional and was_connected:
            self._schedule_reconnect_after_disconnect()

    def _on_message(
        self, client: mqtt.Client, userdata: Any, message: mqtt.MQTTMessage
    ) -> None:
        """Handle MQTT message callback."""
        with self._connection_callback_lock:
            self._handle_message(client, userdata, message)

    def _handle_message(
        self, client: mqtt.Client, userdata: Any, message: mqtt.MQTTMessage
    ) -> None:
        """Process an MQTT message while holding the callback lock."""
        if self._mqtt_client is not None and client is not self._mqtt_client:
            return
        try:
            topic = message.topic
            payload: str | bytes = message.payload
            if isinstance(payload, bytes):
                payload = payload.decode("utf-8")

            # One line per message, serial masked, so a debug log can be shared
            # as-is when mapping a new model's traffic (grep for "MQTT RX").
            _LOGGER.debug(
                "MQTT RX %s %s",
                topic.replace(self.serial_number, self._log_serial),
                payload.replace(self.serial_number, self._log_serial),
            )

            data = json.loads(payload)

            self._process_message_data(data, topic)

        except Exception as err:
            _LOGGER.error(
                "Error handling MQTT message for %s: %s", self._log_serial, err
            )

    def _process_message_data(self, data: dict[str, Any], topic: str) -> None:
        """Process parsed message data by type."""
        message_type = data.get("msg", "")
        _LOGGER.debug(
            "Processing message type '%s' for device %s",
            message_type,
            self._log_serial,
        )

        # Handle different message types based on our successful test
        if message_type == "CURRENT-STATE":
            _LOGGER.debug("Processing CURRENT-STATE message for %s", self._log_serial)
            self._handle_current_state(data, topic)
        elif message_type == "ENVIRONMENTAL-CURRENT-SENSOR-DATA":
            _LOGGER.debug(
                "Processing ENVIRONMENTAL-CURRENT-SENSOR-DATA message for %s",
                self._log_serial,
            )
            self._handle_environmental_data(data)
        elif message_type == "CURRENT-FAULTS":
            _LOGGER.debug("Processing CURRENT-FAULTS message for %s", self._log_serial)
            self._handle_faults_data(data)
        elif message_type == "STATE-CHANGE":
            _LOGGER.debug("Processing STATE-CHANGE message for %s", self._log_serial)

            # Track power control capability patterns for device type detection
            self._total_state_messages += 1
            product_state = data.get("product-state", {})
            if "fpwr" in product_state:
                self._fpwr_message_count += 1
            if "fmod" in product_state:
                self._fmod_message_count += 1

            # Update power control type detection if we have enough data
            # Note: Only runs when coordinator immediate detection failed to set _power_control_type
            if self._power_control_type is None and self._total_state_messages >= 1:
                detected_type = self._detect_power_control_type()
                if detected_type != "unknown":
                    self._power_control_type = detected_type
                    _LOGGER.info(
                        "Device %s fallback detection: %s-based power control (fpwr_msgs: %d, fmod_msgs: %d, total: %d)",
                        self._log_serial,
                        detected_type,
                        self._fpwr_message_count,
                        self._fmod_message_count,
                        self._total_state_messages,
                    )
                    _LOGGER.debug(
                        "Fallback detection completed for %s after %d STATE-CHANGE message(s)",
                        self._log_serial,
                        self._total_state_messages,
                    )

            self._handle_state_change(data)
        elif message_type == "PERSISTENT-MAP-MANIFEST-UPDATED":
            # Robot announcement that its persistent-map manifest changed
            # (zone edits in the MyDyson app, or its own post-clean map
            # update). Payload is only {msg, time} — no state to merge;
            # consumers react via the message callbacks below.
            _LOGGER.debug("Persistent-map manifest updated for %s", self._log_serial)
        elif not message_type and data.get("method") == "prop.post":
            # Spot+Scrub property push (no "msg" key). Carries the dock work
            # timer, e.g. mop drying; other properties are ignored.
            self._handle_property_post(data)
        else:
            # The payload is already in the "MQTT RX" line, serial masked.
            _LOGGER.debug(
                "Unknown message type '%s' for device %s",
                message_type,
                self._log_serial,
            )

        # Notify callbacks
        self._notify_callbacks(topic, data)

    def _handle_property_post(self, data: dict[str, Any]) -> None:
        """Keep the dock work timer end from a Spot+Scrub prop.post message.

        Observed while the dock dried the mop roller after a clean:
        ``{"method": "prop.post", "params": {"work_time": {"type": 3,
        "total": 14400, "surplus": 4080}}}``; ``surplus`` is the remaining
        seconds and counts down.
        """
        params = data.get("params")
        work_time = params.get("work_time") if isinstance(params, dict) else None
        if not isinstance(work_time, dict):
            return
        try:
            self._dock_timer_end = time.time() + int(work_time["surplus"])
        except (KeyError, TypeError, ValueError) as err:
            _LOGGER.debug(
                "Ignoring malformed work_time for %s: %s", self._log_serial, err
            )

    def _apply_pending_state_guard(
        self, product_state: dict[str, Any]
    ) -> dict[str, Any]:
        """Drop incoming values that contradict a just-sent, unconfirmed command.

        Returns a copy of ``product_state`` with any still-pending, contradicted
        keys removed. Matching values clear their pending entry; expired entries
        (older than ``_pending_state_ttl``) are dropped and no longer guarded.
        """
        # Bare test doubles built via object.__new__() skip __init__, so fall back safely.
        pending = getattr(self, "_pending_state_values", None)
        if not pending:
            return product_state

        now = time.time()
        filtered = dict(product_state)
        for key, (expected, sent_at) in list(pending.items()):
            if now - sent_at > getattr(self, "_pending_state_ttl", 10.0):
                del pending[key]
                continue
            if key not in filtered:
                continue
            if filtered[key] == expected:
                del pending[key]
            else:
                _LOGGER.debug(
                    "Ignoring stale %s=%s for %s; pending command expects %s",
                    key,
                    filtered[key],
                    self._log_serial,
                    expected,
                )
                del filtered[key]
        return filtered

    def _handle_current_state(self, data: dict[str, Any], topic: str) -> None:
        """Handle current state message."""
        _LOGGER.debug("Received current state data for %s: %s", self._log_serial, data)

        # Check specifically for filter data
        product_state = data.get("product-state", {})
        if product_state:
            _LOGGER.debug("Product state contains: %s", list(product_state.keys()))

            # Log all filter-related fields
            filter_fields = ["hflr", "cflr", "fflr", "hflt", "cflt", "fflt"]
            for field in filter_fields:
                value = product_state.get(field)
                if value is not None:
                    _LOGGER.debug("Filter field %s: %s", field, value)

        # For CURRENT-STATE messages, values are already strings - merge
        # per-key rather than replacing the whole payload, so a partial or
        # racing snapshot can't wipe out unrelated keys changed elsewhere.
        guarded_product_state = self._apply_pending_state_guard(product_state)
        if guarded_product_state or "product-state" in data:
            self._state_data.setdefault("product-state", {}).update(
                guarded_product_state
            )
        new_state = data.get("state") or data.get("newstate")
        if (
            new_state
            and new_state != self._state_data.get("state")
            and "currentCleaningMode" not in data
            and not self._robot_session_active
        ):
            self._state_data.pop("currentCleaningMode", None)
        other_data = {k: v for k, v in data.items() if k != "product-state"}
        self._state_data.update(other_data)
        self._current_state_received = True
        _LOGGER.debug("Updated device state for %s", self._log_serial)

        self._reconcile_robot_faults(data.get("activeFaults"))
        self._update_robot_session(data.get("state") or data.get("newstate"))

        # Notify callbacks (including coordinator)
        self._notify_callbacks(topic, data)

    def _handle_environmental_data(self, data: dict[str, Any]) -> None:
        """Handle environmental sensor data message."""
        env_data = data.get("data", {})
        _LOGGER.debug(
            "Processing environmental data for %s: received_keys=%s",
            self._log_serial,
            list(env_data.keys()),
        )

        # Log specific PM data if present
        pm25_in_message = env_data.get("pm25")
        pm10_in_message = env_data.get("pm10")
        _LOGGER.debug(
            "Environmental message PM data for %s: pm25='%s', pm10='%s'",
            self._log_serial,
            pm25_in_message,
            pm10_in_message,
        )

        # Log PM2.5, PM10, and level updates specifically
        if "pm25" in env_data:
            _LOGGER.debug(
                "PM2.5 updated for %s: %s", self._log_serial, env_data["pm25"]
            )
        if "pm10" in env_data:
            _LOGGER.debug("PM10 updated for %s: %s", self._log_serial, env_data["pm10"])
        if "p25r" in env_data:
            _LOGGER.debug("P25R value for %s: %s", self._log_serial, env_data["p25r"])
        if "p10r" in env_data:
            _LOGGER.debug("P10R value for %s: %s", self._log_serial, env_data["p10r"])

        # Log gaseous sensor updates (ExtendedAQ capability)
        if "co2" in env_data:
            _LOGGER.debug("CO2 updated for %s: %s", self._log_serial, env_data["co2"])
        if "no2" in env_data:
            _LOGGER.debug("NO2 updated for %s: %s", self._log_serial, env_data["no2"])
        if "hcho" in env_data:
            _LOGGER.debug(
                "HCHO (Formaldehyde) updated for %s: %s",
                self._log_serial,
                env_data["hcho"],
            )

        # Store previous environmental data for comparison
        previous_pm25 = self._environmental_data.get("pm25")
        previous_pm10 = self._environmental_data.get("pm10")

        self._environmental_data.update(env_data)
        _LOGGER.debug(
            "Updated environmental data for %s: keys=%s",
            self._log_serial,
            list(env_data.keys()),
        )
        _LOGGER.debug(
            "Environmental data state before callback for %s: pm25=%s->%s, pm10=%s->%s",
            self._log_serial,
            previous_pm25,
            env_data.get("pm25"),
            previous_pm10,
            env_data.get("pm10"),
        )

        # Only trigger update if PM data actually changed to avoid unnecessary updates
        pm25_changed = previous_pm25 != env_data.get("pm25")
        pm10_changed = previous_pm10 != env_data.get("pm10")

        if pm25_changed or pm10_changed:
            _LOGGER.debug(
                "PM data changed for %s, triggering environmental update",
                self._log_serial,
            )
            # Trigger immediate environmental sensor batch update
            self._trigger_environmental_update()
        else:
            _LOGGER.debug(
                "PM data unchanged for %s, skipping environmental update",
                self._log_serial,
            )

    def _trigger_environmental_update(self) -> None:
        """Trigger immediate update of all environmental sensors."""
        # Notify environmental update callbacks
        for callback in self._environmental_callbacks:
            try:
                callback()
            except Exception as err:
                _LOGGER.error("Error in environmental update callback: %s", err)

    def add_environmental_callback(self, callback: Callable[[], None]) -> None:
        """Add a callback to be notified of environmental data updates."""
        if callback not in self._environmental_callbacks:
            self._environmental_callbacks.append(callback)

    def remove_environmental_callback(self, callback: Callable[[], None]) -> None:
        """Remove an environmental update callback."""
        if callback in self._environmental_callbacks:
            self._environmental_callbacks.remove(callback)

    def add_message_callback(
        self, callback: Callable[[str, dict[str, Any]], None]
    ) -> None:
        """Add a callback to be notified of all message updates."""
        if callback not in self._message_callbacks:
            self._message_callbacks.append(callback)

    def remove_message_callback(
        self, callback: Callable[[str, dict[str, Any]], None]
    ) -> None:
        """Remove a message update callback."""
        if callback in self._message_callbacks:
            self._message_callbacks.remove(callback)

    def _handle_faults_data(self, data: dict[str, Any]) -> None:
        """Handle faults data message and create Home Assistant events for device faults."""
        fault_data = data.get("data", {})

        # Check if there are any faults reported
        if fault_data:
            _LOGGER.warning(
                "Device faults detected for %s: %s", self._log_serial, fault_data
            )

            # Create Home Assistant event for device fault detection
            # Per discovery.md: event should have description "Device Fault Detected"
            self.hass.bus.async_fire(
                "dyson_device_fault_detected",
                {
                    "device_serial": self.serial_number,
                    "description": "Device Fault Detected",
                    "fault_data": fault_data,
                    "timestamp": self._get_timestamp(),
                },
            )

            # Log each individual fault for debugging
            for fault_key, fault_value in fault_data.items():
                _LOGGER.warning(
                    "Fault detected on %s - %s: %s",
                    self._log_serial,
                    fault_key,
                    fault_value,
                )
        else:
            _LOGGER.debug("No faults reported for %s", self._log_serial)

        self._faults_data.update(data)
        _LOGGER.debug("Updated faults data for %s", self._log_serial)

    def _handle_state_change(self, data: dict[str, Any]) -> None:
        """Handle state change message."""
        _LOGGER.debug("Received state change data for %s: %s", self._log_serial, data)

        product_state = data.get("product-state", {})
        if product_state:
            _LOGGER.debug(
                "State change product state contains: %s", list(product_state.keys())
            )
            hflr = product_state.get("hflr")
            cflr = product_state.get("cflr")
            if hflr is not None:
                _LOGGER.debug("HEPA filter life (hflr) in state change: %s", hflr)
            if cflr is not None:
                _LOGGER.debug("Carbon filter life (cflr) in state change: %s", cflr)

        # For STATE-CHANGE messages, normalize [previous, current] arrays to current values
        normalized_product_state = {}
        for key, value in product_state.items():
            if isinstance(value, list) and len(value) >= 2:
                # Take the current value (second element) from [previous, current]
                normalized_product_state[key] = value[1]
                _LOGGER.debug(
                    "Normalized state change %s: %s -> %s", key, value, value[1]
                )
            elif isinstance(value, list) and len(value) == 1:
                # Single element list, take the only value
                normalized_product_state[key] = value[0]
                _LOGGER.debug(
                    "Normalized single-element state change %s: %s -> %s",
                    key,
                    value,
                    value[0],
                )
            else:
                # Already a string or other type, keep as-is
                normalized_product_state[key] = value

        # STATE-CHANGE is an authoritative device-initiated transition (unlike
        # a CURRENT-STATE poll reply, which can be stale/in-flight), so it
        # always applies. If a command is still pending for one of these keys,
        # update the guarded expectation rather than clearing it outright -
        # a later stale CURRENT-STATE reply could otherwise still revert it
        # before the guard's TTL elapses.
        for key, value in normalized_product_state.items():
            pending = getattr(self, "_pending_state_values", None)
            if pending and key in pending:
                _, sent_at = pending[key]
                pending[key] = (value, sent_at)

        if "product-state" not in self._state_data:
            self._state_data["product-state"] = {}
        self._state_data["product-state"].update(normalized_product_state)

        # Robot vacuums report the active persistent map and per-zone
        # progress at the top level of state messages during cleans; retain
        # the latest values so the current-map sensor and cross-map zone
        # guards can read them (CURRENT-STATE merges whole payloads above,
        # but STATE-CHANGE arrives first when a clean starts).
        new_state = data.get("newstate") or data.get("state")
        if (
            new_state
            and new_state != self._state_data.get("state")
            and "currentCleaningMode" not in data
            and not self._robot_session_active
        ):
            self._state_data.pop("currentCleaningMode", None)
        for key in (
            "persistentMapId",
            "currentCleaningMode",
            "zoneStatus",
            "newZoneId",
            "faults",
            "newActiveFaults",
            "cleanId",
            "sessionId",
        ):
            if key in data:
                self._state_data[key] = data[key]
        # traverseTargetId is only meaningful while actually traversing —
        # a state-bearing message without it means the transit is over.
        if "traverseTargetId" in data:
            self._state_data["traverseTargetId"] = data["traverseTargetId"]
        elif data.get("newstate") or data.get("state"):
            self._state_data.pop("traverseTargetId", None)
        programme = data.get("cleaningProgramme")
        if isinstance(programme, dict):
            # Retain the whole echoed programme: the cloud omits zone info
            # for MQTT-initiated cleans, so this is the only zone record.
            self._state_data["cleaningProgramme"] = programme
            if programme.get("persistentMapId"):
                self._state_data["persistentMapId"] = programme["persistentMapId"]
        # A robot reports a transition as a top-level "newstate". Mirror it (and
        # the battery level) into the keys a CURRENT-STATE reply uses, so
        # robot_state follows pushed transitions right away instead of waiting
        # for the next polled CURRENT-STATE - which a docked robot no longer gets.
        pushed_state = data.get("newstate")
        if isinstance(pushed_state, str) and pushed_state:
            self._state_data["state"] = pushed_state
            if "batteryChargeLevel" in data:
                self._state_data["batteryChargeLevel"] = data["batteryChargeLevel"]
        self._clear_robot_faults(data.get("oldActiveFaults"))
        self._update_robot_session(data.get("newstate") or data.get("state"))
        _LOGGER.debug("State change for %s", self._log_serial)

    def _reconcile_robot_faults(self, active_faults: Any) -> None:
        """Apply an ``activeFaults`` snapshot to the retained ``faults`` dict.

        The per-subsystem ``faults`` dict only rides fault-transition
        STATE-CHANGE messages, so a clear that arrives while disconnected
        (or is never re-sent) would latch a subsystem active forever.
        CURRENT-STATE's ``activeFaults`` is an authoritative snapshot —
        empty when healthy — so deactivate any retained subsystem whose
        fault code is no longer listed. When the robot affirms nothing is
        active and no ``faults`` dict has been seen yet (e.g. after a
        restart), seed one so the fault sensors can report "off" instead
        of sitting unknown until the next fault transition.
        """
        if not isinstance(active_faults, list):
            return
        active_codes = {
            entry.get("faultCode") for entry in active_faults if isinstance(entry, dict)
        }
        faults = self._state_data.get("faults")
        if isinstance(faults, dict):
            for subsystem, entry in faults.items():
                if (
                    isinstance(entry, dict)
                    and entry.get("active")
                    and entry.get("description") not in active_codes
                ):
                    faults[subsystem] = {"active": False}
        elif not active_codes:
            self._state_data["faults"] = {
                subsystem: {"active": False} for subsystem in ROBOT_FAULT_SUBSYSTEMS
            }

    def _clear_robot_faults(self, old_active_faults: Any) -> None:
        """Deactivate retained subsystem faults named in ``oldActiveFaults``."""
        if not isinstance(old_active_faults, list) or not old_active_faults:
            return
        faults = self._state_data.get("faults")
        if not isinstance(faults, dict):
            return
        cleared_codes = {
            entry.get("faultCode")
            for entry in old_active_faults
            if isinstance(entry, dict)
        }
        for subsystem, entry in faults.items():
            if (
                isinstance(entry, dict)
                and entry.get("active")
                and entry.get("description") in cleared_codes
            ):
                faults[subsystem] = {"active": False}

    # Robot states that end a clean/mapping session even though they carry
    # an active-looking prefix. FINISHED means the robot is back on (or at)
    # its dock; ABANDONED means it gave up. ABORTED is deliberately NOT here:
    # the robot is still out on the floor returning to the dock.
    # FAULT_REPLACE_ON_DOCK is terminal too — the robot needs manual
    # re-docking and will not resume, wherever it physically sits.
    _ROBOT_SESSION_END_STATES = frozenset(
        {
            "FULL_CLEAN_FINISHED",
            "FULL_CLEAN_ABANDONED",
            "MAPPING_FINISHED",
            "FAULT_REPLACE_ON_DOCK",
        }
    )

    # Class-level default so partially-constructed instances read False.
    _robot_session_active: bool = False

    def _update_robot_session(self, state: Any) -> None:
        """Track whether the robot is out working a map (clean/mapping session).

        Opens on FULL_CLEAN_*/MAPPING_* activity and closes on finished,
        inactive, FAULT_ON_DOCK*/FAULT_REPLACE_ON_DOCK, or powered-off
        states. Other FAULT_* states
        deliberately preserve the current value: a fault mid-clean
        (e.g. FULL_CLEAN_PAUSED → FAULT_USER_RECOVERABLE) leaves the robot on
        the floor mid-session, while the same fault arriving while docked
        (INACTIVE_CHARGING → FAULT_USER_RECOVERABLE) keeps the session closed.
        """
        if not isinstance(state, str) or not state:
            return
        if (
            state in self._ROBOT_SESSION_END_STATES
            or state.startswith(("INACTIVE", "FAULT_ON_DOCK"))
            or state == "MACHINE_OFF"
        ):
            self._robot_session_active = False
            self._state_data.pop("currentCleaningMode", None)
        elif state.startswith(("FULL_CLEAN", "MAPPING")) or state in {
            "SPOT_CLEANING_RUNNING",
            "ZONE_CLEANING_RUNNING",
        }:
            self._robot_session_active = True
            self._robot_start_pending = False

    def _notify_callbacks(self, topic: str, data: dict[str, Any]) -> None:
        """Notify registered callbacks of new message."""
        for msg_callback in self._message_callbacks:
            try:
                msg_callback(topic, data)
            except Exception as err:
                _LOGGER.error("Error in message callback: %s", err)

    async def _request_current_state(self) -> None:
        """Request current state from device."""
        if not self._connected or not self._mqtt_client:
            return

        try:
            command_topic = f"{self.mqtt_prefix}/{self.serial_number}/command"
            timestamp = self._get_timestamp()
            command = json.dumps(
                {
                    "msg": "REQUEST-CURRENT-STATE",
                    "time": timestamp,
                    "mode-reason": "RAPP",
                }
            )

            _LOGGER.debug(
                "Publishing to topic: %s",
                command_topic.replace(self._log_serial, self._log_serial),
            )
            _LOGGER.debug("Publishing command: %s", command)

            result = await self.hass.async_add_executor_job(
                self._mqtt_client.publish, command_topic, command
            )
            _LOGGER.debug("Publish result: %s", result)
            _LOGGER.debug("Requested current state from %s", self._log_serial)

            # Give device time to respond
            await asyncio.sleep(3.0)

        except Exception as err:
            _LOGGER.error("Failed to request state from %s: %s", self._log_serial, err)

    async def _request_current_faults(self) -> None:
        """Request current faults from device."""
        if not self._connected or not self._mqtt_client:
            return

        try:
            command_topic = f"{self.mqtt_prefix}/{self.serial_number}/command"
            timestamp = self._get_timestamp()
            command = json.dumps(
                {
                    "msg": "REQUEST-CURRENT-FAULTS",
                    "time": timestamp,
                    "mode-reason": "RAPP",
                }
            )

            await self.hass.async_add_executor_job(
                self._mqtt_client.publish, command_topic, command
            )
            _LOGGER.debug("Requested current faults from %s", self._log_serial)

        except Exception as err:
            _LOGGER.error("Failed to request faults from %s: %s", self._log_serial, err)

    async def _request_environmental_data(self) -> None:
        """Request current environmental data from device."""
        if not self._connected or not self._mqtt_client:
            return

        try:
            command_topic = f"{self.mqtt_prefix}/{self.serial_number}/command"
            timestamp = self._get_timestamp()
            command = json.dumps(
                {
                    "msg": MQTT_CMD_REQUEST_ENVIRONMENT,
                    "time": timestamp,
                    "mode-reason": "RAPP",
                }
            )

            await self.hass.async_add_executor_job(
                self._mqtt_client.publish, command_topic, command
            )
            _LOGGER.debug("Requested environmental data from %s", self._log_serial)

        except Exception as err:
            _LOGGER.error(
                "Failed to request environmental data from %s: %s",
                self._log_serial,
                err,
            )

    def _get_timestamp(self) -> str:
        """Get timestamp in the format expected by Dyson devices."""
        return time.strftime("%Y-%m-%dT%H:%M:%S.000Z", time.gmtime())

    @property
    def using_fallback(self) -> bool:
        """Return True while connected over the fallback connection."""
        return self._using_fallback

    @property
    def has_current_state(self) -> bool:
        """Return True once a full CURRENT-STATE message has been received."""
        return self._current_state_received

    async def async_wait_for_current_state(self, timeout: float) -> bool:
        """Wait until a CURRENT-STATE message has been received.

        Returns True as soon as the state is available, or False if it did not
        arrive within ``timeout`` seconds.
        """
        deadline = time.monotonic() + timeout
        while not self._current_state_received:
            if time.monotonic() >= deadline:
                return False
            await asyncio.sleep(0.1)
        return True

    @property
    def is_connected(self) -> bool:
        """Return if device is connected."""
        if not self._connected or not self._mqtt_client:
            return False

        # Check if the underlying MQTT client is actually connected
        try:
            if hasattr(self._mqtt_client, "is_connected"):
                mqtt_connected = self._mqtt_client.is_connected()
                if not mqtt_connected and self._connected:
                    _LOGGER.warning(
                        "MQTT client disconnected for %s, updating connection state",
                        self._log_serial,
                    )
                    self._connected = False
                return mqtt_connected
        except Exception as err:
            _LOGGER.warning(
                "Failed to check MQTT connection status for %s: %s",
                self._log_serial,
                err,
            )
            self._connected = False
            return False

        return self._connected

    async def send_jdm_command(
        self, method: str, params: dict[str, Any], timeout: float = 15
    ) -> dict[str, Any]:
        """Send a JDM request and await its matching acknowledgement.

        Device message callbacks originate on Paho's thread. Resolve futures on
        the HA loop, ignoring echoed commands, unrelated and late replies.
        """
        if not uses_jdm_commands(self):
            raise ValueError(
                f"JDM commands are not supported for {self.mqtt_prefix} devices"
            )
        if not self._connected or not self._mqtt_client:
            raise RuntimeError("Spot+Scrub is disconnected")
        loop = asyncio.get_running_loop()
        future = loop.create_future()
        request_id = str(uuid.uuid4().int & 0xFFFFFFFF)
        topic = f"{self.mqtt_prefix}/{self.serial_number}"

        def complete(data: dict[str, Any]) -> None:
            if not future.done():
                future.set_result(data)

        def receive(message_topic: str, data: dict[str, Any]) -> None:
            if (
                message_topic == f"{topic}/status/jdm"
                and str(data.get("msgId")) == request_id
                and data.get("method") == method
                and "code" in data
            ):
                loop.call_soon_threadsafe(complete, data)

        self.add_message_callback(receive)
        try:
            payload = json.dumps(
                {
                    "msgId": request_id,
                    "version": "1.0.1",
                    "method": method,
                    "params": params,
                }
            )
            result = await self.hass.async_add_executor_job(
                self._mqtt_client.publish, f"{topic}/command/jdm", payload
            )
            if result.rc != mqtt.MQTT_ERR_SUCCESS:
                raise RuntimeError("Unable to publish Spot+Scrub request")
            if method == "service.set_preference":
                # The robot no longer keeps room rows between runs; remember
                # what HA wrote so it can be sent again before a start.
                from .spot_scrub import get_room_plan

                get_room_plan(self).remember(params)
            response = await asyncio.wait_for(future, timeout)
            data = response.get("data", {})
            if (
                response["code"] != 0
                or not isinstance(data, dict)
                or data.get("result", 0) != 0
            ):
                raise RuntimeError("Spot+Scrub rejected the request")
            return data
        finally:
            self.remove_message_callback(receive)

    async def send_command(
        self, command: str, data: dict[str, Any] | None = None
    ) -> None:
        """Send a command to the Dyson device via MQTT.

        Executes device commands using Dyson's MQTT protocol. Commands are
        formatted with proper timestamps and published to device-specific topics.

        Args:
            command: Command type to execute. Common commands:
                - "STATE-SET": Set device state parameters
                - "REQUEST-CURRENT-STATE": Request full device state
                - "REQUEST-CURRENT-FAULTS": Request device fault status
                - "REQUEST-PRODUCT-ENVIRONMENT-CURRENT-SENSOR-DATA": Environmental data
            data: Command parameters as key-value pairs. Common parameters:
                - "fnsp": Fan speed ("0001" to "0010")
                - "fpwr": Fan power ("ON"/"OFF")
                - "oson": Oscillation ("ON"/"OFF")
                - "nmod": Night mode ("ON"/"OFF")
                - "auto": Auto mode ("ON"/"OFF")
                - "hmod": Heating mode ("OFF"/"HEAT"/"AUTO")
                - "hmax": Target temperature ("2731" + temp in Kelvin)

        Raises:
            RuntimeError: If device is not connected or MQTT client unavailable
            Exception: If command publishing fails or data formatting invalid

        Example:
            Execute common device commands:

            >>> # Set fan to speed 5 with oscillation
            >>> await device.send_command("STATE-SET", {
            >>>     "fnsp": "0005",
            >>>     "fpwr": "ON",
            >>>     "oson": "ON"
            >>> })
            >>>
            >>> # Enable night mode with auto speed
            >>> await device.send_command("STATE-SET", {
            >>>     "nmod": "ON",
            >>>     "auto": "ON"
            >>> })
            >>>
            >>> # Set heating to 22°C
            >>> await device.send_command("STATE-SET", {
            >>>     "hmod": "HEAT",
            >>>     "hmax": "2953"  # 22°C = 295.15K = 2951.5 ≈ 2953
            >>> })
            >>>
            >>> # Request current state
            >>> await device.send_command("REQUEST-CURRENT-STATE")

        Note:
            Commands are executed asynchronously and may take 1-3 seconds
            for the device to process and reflect in state updates.

            Temperature values are sent in Kelvin * 10 format. For example,
            22°C = 295.15K = 2951.5 ≈ 2953.

            The device will respond with updated state via MQTT callbacks,
            triggering coordinator updates in Home Assistant.
        """
        if not self._connected or not self._mqtt_client:
            raise RuntimeError(f"Device {self.serial_number} is not connected")

        try:
            _LOGGER.debug("Sending command %s to device %s", command, self._log_serial)

            # Handle heartbeat commands (REQUEST-CURRENT-STATE and REQUEST-CURRENT-FAULTS)
            if command == "REQUEST-CURRENT-STATE":
                await self._request_current_state()
                return
            elif command == "REQUEST-CURRENT-FAULTS":
                await self._request_current_faults()
                return
            elif command == MQTT_CMD_REQUEST_ENVIRONMENT:
                await self._request_environmental_data()
                return

            # For other commands, use the generic command format
            command_topic = f"{self.mqtt_prefix}/{self.serial_number}/command"

            if data:
                # If data is provided, construct command with data
                command_msg: dict[str, Any] = {
                    "msg": command,
                    "time": self._get_timestamp(),
                    "mode-reason": "RAPP",
                }

                # STATE-SET commands need data wrapped in a "data" field
                if command == "STATE-SET":
                    command_msg["data"] = data
                    now = time.time()
                    pending = getattr(self, "_pending_state_values", None)
                    if pending is not None:
                        for key, value in data.items():
                            pending[key] = (value, now)
                else:
                    command_msg.update(data)

                command_json = json.dumps(command_msg)
            else:
                # Simple command without additional data
                command_json = json.dumps({"msg": command})

            await self.hass.async_add_executor_job(
                self._mqtt_client.publish, command_topic, command_json
            )
            _LOGGER.debug("Sent command %s to %s", command, self._log_serial)

            if command == "STATE-SET" and data:
                # Reflect the commanded values in the cached state right away,
                # so an entity refresh before the device's STATE-CHANGE does not
                # flip the control back to the old value. The pending guard
                # keeps a stale CURRENT-STATE from reverting it, and STATE-CHANGE
                # confirms or corrects it. rstf is a one-shot reset action.
                self._state_data.setdefault("product-state", {}).update(
                    {k: v for k, v in data.items() if k != "rstf"}
                )

        except Exception as err:
            _LOGGER.error(
                "Failed to send command %s to device %s: %s",
                command,
                self._log_serial,
                err,
            )
            raise

    async def get_state(self) -> dict[str, Any]:
        """Get current device state."""
        if not self._connected or not self._mqtt_client:
            _LOGGER.debug(
                "Device %s not connected, returning cached state", self._log_serial
            )
            return self._state_data

        try:
            # Get state from paho-mqtt client
            if hasattr(self._mqtt_client, "get_state"):
                # type: ignore[attr-defined]
                state = await self.hass.async_add_executor_job(
                    self._mqtt_client.get_state
                )
                if state:
                    _LOGGER.debug(
                        "Received state data for %s: %s", self._log_serial, state
                    )
                    self._state_data.update(state)
                else:
                    _LOGGER.debug(
                        "No state data returned from get_state for %s",
                        self._log_serial,
                    )
            elif hasattr(self._mqtt_client, "state"):
                # Some MQTT clients might have a state property
                state = getattr(self._mqtt_client, "state", {})
                if state:
                    _LOGGER.debug(
                        "Received state from property for %s: %s",
                        self._log_serial,
                        state,
                    )
                    self._state_data.update(state)
                else:
                    _LOGGER.debug("No state data in property for %s", self._log_serial)

        except Exception as err:
            _LOGGER.warning(
                "Failed to get state from device %s: %s", self._log_serial, err
            )

        _LOGGER.debug("Final state data for %s: %s", self._log_serial, self._state_data)
        return self._state_data

    def _normalize_faults_to_list(self, faults: Any) -> list[dict[str, Any]]:
        """Normalize faults data to list format, filtering out OK statuses."""
        if not faults:
            return []

        actual_faults = []

        # Handle different fault data formats
        if isinstance(faults, list):
            fault_data_list = faults
        else:
            fault_data_list = [faults]

        for fault_data in fault_data_list:
            if not isinstance(fault_data, dict):
                continue

            # Process each fault key in the data
            for fault_key, fault_value in fault_data.items():
                # Skip if the value indicates no fault (OK, NONE, etc.)
                if not fault_value or fault_value in ["OK", "NONE", "PASS", "GOOD"]:
                    continue

                # Get human-readable description
                fault_description = self._translate_fault_code(fault_key, fault_value)

                actual_faults.append(
                    {
                        "code": fault_key,
                        "value": fault_value,
                        "description": fault_description,
                        "timestamp": fault_data.get("timestamp"),
                    }
                )

        # Store the raw fault data for other methods
        if not isinstance(faults, list):
            self._faults_data = faults

        return actual_faults

    def _translate_fault_code(self, fault_key: str, fault_value: str) -> str:
        """Translate a fault code and value to human-readable description."""
        # Use static translation from const.py
        fault_translations = FAULT_TRANSLATIONS.get(fault_key, {})

        # Try to get specific translation for this value
        if fault_value in fault_translations:
            return fault_translations[fault_value]

        # Final fallback to generic description
        return f"{fault_key.upper()} fault: {fault_value}"

    async def _get_faults_from_client(self) -> list[dict[str, Any]]:
        """Get faults from MQTT client."""
        if not self._mqtt_client:
            return []

        # Try get_faults method
        if hasattr(self._mqtt_client, "get_faults"):
            faults = await self.hass.async_add_executor_job(
                self._mqtt_client.get_faults
            )  # type: ignore[attr-defined]
            if faults:
                return self._normalize_faults_to_list(faults)

        # Try faults property
        elif hasattr(self._mqtt_client, "faults"):
            faults = getattr(self._mqtt_client, "faults", {})
            if faults:
                return self._normalize_faults_to_list(faults)

        return []

    async def get_faults(self) -> list[dict[str, Any]]:
        """Get device faults."""
        if not self._connected or not self._mqtt_client:
            return self._normalize_faults_to_list(self._faults_data)

        try:
            faults = await self._get_faults_from_client()
            if faults:
                return faults
        except Exception as err:
            _LOGGER.warning(
                "Failed to get faults from device %s: %s", self._log_serial, err
            )

        return self._normalize_faults_to_list(self._faults_data)

    async def request_current_faults(self) -> None:
        """Request current faults from the device.

        Sends REQUEST-CURRENT-FAULTS command to get immediate fault status update.
        Device will respond with current fault information on status/fault topic.

        Raises:
            RuntimeError: If device is not connected
            Exception: If command transmission fails
        """
        if not self.is_connected:
            raise RuntimeError(f"Device {self.serial_number} is not connected")

        if self._robot_idle_on_dock():
            # Polling would keep a docked robot from going to sleep; it reports
            # its faults in the STATE-CHANGE messages it pushes.
            _LOGGER.debug(
                "Not requesting faults from docked robot %s", self._log_serial
            )
            return

        _LOGGER.debug("Requesting current faults from %s", self._log_serial)

        await self._request_current_faults()

    def set_firmware_version(self, firmware_version: str) -> None:
        """Set the firmware version for this device."""
        if firmware_version and firmware_version != "Unknown":
            self._firmware_version = firmware_version
            _LOGGER.debug(
                "Set firmware version for %s: %s", self._log_serial, firmware_version
            )

    @property
    def device_info(self) -> dict[str, Any]:
        """Return device information for Home Assistant."""
        return {
            "identifiers": {(DOMAIN, self.serial_number)},
            "name": f"Dyson {self.serial_number}",
            "manufacturer": "Dyson",
            "model": self.mqtt_prefix,  # Use MQTT prefix as model indicator
            "sw_version": self._firmware_version,
        }

    # Properties for device state (based on our MQTT test data)
    @property
    def night_mode(self) -> bool:
        """Return if night mode is enabled (nmod)."""
        product_state = self._state_data.get("product-state", {})
        nmod = self.get_state_value(product_state, "nmod", "OFF")
        return nmod == "ON"

    @property
    def auto_mode(self) -> bool:
        """Return if auto mode is enabled.

        Checks multiple keys depending on device type:
        - fmod: "AUTO" for TP02/HP02 "Link" devices (fan mode)
        - auto: "ON" for newer devices (dedicated auto mode key)

        Note: wacd is for water hardness detection, not auto operating mode.
        """
        product_state = self._state_data.get("product-state", {})

        # Check fmod for fan auto mode (TP02, HP02 "Link" devices)
        # These devices use fmod="AUTO" for auto mode
        fmod = self.get_state_value(product_state, "fmod", "OFF")
        if fmod == "AUTO":
            return True

        # Check auto key for fan auto mode (newer devices)
        auto = self.get_state_value(product_state, "auto", "OFF")
        if auto == "ON":
            return True

        # Default: not in auto mode
        return False

    @property
    def fan_speed(self) -> int:
        """Return the night mode speed limit (nmdv), not the live fan speed."""
        try:
            product_state = self._state_data.get("product-state", {})
            nmdv = self.get_state_value(product_state, "nmdv", "0000")
            return int(nmdv)
        except ValueError, TypeError:
            return 0

    @property
    def fan_power(self) -> bool:
        """Return if fan power is on, handling both fpwr and fmod-based devices."""
        product_state = self._state_data.get("product-state", {})

        # Determine power control type if not yet detected
        power_control_type = (
            self._power_control_type or self._detect_power_control_type()
        )

        if power_control_type == "fmod":
            # HP02 and similar devices: power state based on fmod
            fmod = self.get_state_value(product_state, "fmod", "OFF")
            _LOGGER.debug(
                "Device %s fan_power using fmod (HP02-style): %s",
                self._log_serial,
                fmod,
            )
            return fmod in ["FAN", "AUTO"]
        else:
            # Most devices: try fpwr first, fallback to fnst
            fpwr = self.get_state_value(product_state, "fpwr", "MISSING")

            if fpwr != "MISSING":
                _LOGGER.debug(
                    "Device %s fan_power using fpwr: %s", self._log_serial, fpwr
                )
                return fpwr == "ON"

            # Fallback to fnst (fan state) when fpwr is not available
            # This handles cases where STATE-CHANGE messages don't include fpwr
            fnst = self.get_state_value(product_state, "fnst", "OFF")
            _LOGGER.debug(
                "Device %s fan_power using fnst fallback: %s", self._log_serial, fnst
            )
            return fnst == "FAN"

    @property
    def fan_speed_setting(self) -> str:
        """Return fan speed setting (fnsp) - controllable setting."""
        product_state = self._state_data.get("product-state", {})
        fnsp = self.get_state_value(product_state, "fnsp", "0001")
        return fnsp

    @property
    def fan_state(self) -> str:
        """Return fan state (fnst) - OFF/FAN."""
        product_state = self._state_data.get("product-state", {})
        fnst = self.get_state_value(product_state, "fnst", "OFF")
        return fnst

    @property
    def brightness(self) -> int:
        """Return display brightness (bril)."""
        try:
            product_state = self._state_data.get("product-state", {})
            bril = self.get_state_value(product_state, "bril", "0002")
            return int(bril)
        except ValueError, TypeError:
            return 2

    # Environmental sensor properties (from our MQTT test)
    @property
    def pm25(self) -> int | None:
        """Return PM2.5 reading."""
        try:
            # Take a snapshot of environmental data to avoid race conditions
            env_data_snapshot = dict(self._environmental_data)
            pm25_raw = env_data_snapshot.get("pm25")
            if pm25_raw is None:
                _LOGGER.debug(
                    "PM2.5 property for %s: no data available", self._log_serial
                )
                return None

            # Handle OFF (continuous monitoring disabled) and INIT (initializing) states
            if pm25_raw in ("OFF", "INIT"):
                _LOGGER.debug(
                    "PM2.5 sensor %s for %s",
                    "inactive" if pm25_raw == "OFF" else "initializing",
                    self._log_serial,
                )
                return None

            value = int(pm25_raw)
            import datetime

            _LOGGER.debug(
                "PM2.5 property accessed for %s at %s: raw='%s', value=%d",
                self._log_serial,
                datetime.datetime.now().isoformat(),
                pm25_raw,
                value,
            )
            return value
        except (ValueError, TypeError) as e:
            _LOGGER.warning(
                "Invalid PM2.5 value for %s: %s, error: %s",
                self._log_serial,
                self._environmental_data.get("pm25"),
                e,
            )
            return None

    @property
    def pm10(self) -> int | None:
        """Return PM10 reading."""
        try:
            # Take a snapshot of environmental data to avoid race conditions
            env_data_snapshot = dict(self._environmental_data)
            pm10_raw = env_data_snapshot.get("pm10")
            if pm10_raw is None:
                _LOGGER.debug(
                    "PM10 property for %s: no data available", self._log_serial
                )
                return None

            # Handle OFF (continuous monitoring disabled) and INIT (initializing) states
            if pm10_raw in ("OFF", "INIT"):
                _LOGGER.debug(
                    "PM10 sensor %s for %s",
                    "inactive" if pm10_raw == "OFF" else "initializing",
                    self._log_serial,
                )
                return None

            value = int(pm10_raw)
            import datetime

            _LOGGER.debug(
                "PM10 property accessed for %s at %s: raw='%s', value=%d",
                self._log_serial,
                datetime.datetime.now().isoformat(),
                pm10_raw,
                value,
            )
            return value
        except (ValueError, TypeError) as e:
            _LOGGER.warning(
                "Invalid PM10 value for %s: %s, error: %s",
                self._log_serial,
                self._environmental_data.get("pm10"),
                e,
            )
            return None

    @property
    def voc(self) -> float | None:
        """Return VOC (Volatile Organic Compounds) reading in ppb."""
        try:
            # Take a snapshot of environmental data to avoid race conditions
            env_data_snapshot = dict(self._environmental_data)
            voc_raw = env_data_snapshot.get("va10")
            if voc_raw is None:
                _LOGGER.debug(
                    "VOC property for %s: no data available", self._log_serial
                )
                return None

            # Handle OFF (continuous monitoring disabled) and INIT (initializing) states
            if voc_raw in ("OFF", "INIT"):
                _LOGGER.debug(
                    "VOC sensor %s for %s",
                    "inactive" if voc_raw == "OFF" else "initializing",
                    self._log_serial,
                )
                return None

            # Convert from index to ppb (divide by 10 as per libdyson-neon)
            value = float(voc_raw) / 10.0
            import datetime

            _LOGGER.debug(
                "VOC property accessed for %s at %s: raw='%s', value=%.1f ppb",
                self._log_serial,
                datetime.datetime.now().isoformat(),
                voc_raw,
                value,
            )
            return value
        except (ValueError, TypeError) as e:
            _LOGGER.warning(
                "Invalid VOC value for %s: %s, error: %s",
                self._log_serial,
                self._environmental_data.get("va10"),
                e,
            )
            return None

    @property
    def no2(self) -> float | None:
        """Return NO2 (Nitrogen Dioxide) reading in ppb."""
        try:
            # Take a snapshot of environmental data to avoid race conditions
            env_data_snapshot = dict(self._environmental_data)
            no2_raw = env_data_snapshot.get("noxl")
            if no2_raw is None:
                _LOGGER.debug(
                    "NO2 property for %s: no data available", self._log_serial
                )
                return None

            # Handle OFF (continuous monitoring disabled) and INIT (initializing) states
            if no2_raw in ("OFF", "INIT"):
                _LOGGER.debug(
                    "NO2 sensor for %s is %s, returning None",
                    self._log_serial,
                    "inactive" if no2_raw == "OFF" else "initializing",
                )
                return None

            # Convert from index to ppb (divide by 10 as per libdyson-neon)
            value = float(no2_raw) / 10.0
            import datetime

            _LOGGER.debug(
                "NO2 property accessed for %s at %s: raw='%s', value=%.1f ppb",
                self._log_serial,
                datetime.datetime.now().isoformat(),
                no2_raw,
                value,
            )
            return value
        except (ValueError, TypeError) as e:
            _LOGGER.warning(
                "Invalid NO2 value for %s: %s, error: %s",
                self._log_serial,
                self._environmental_data.get("noxl"),
                e,
            )
            return None

    @property
    def formaldehyde(self) -> float | None:
        """Return formaldehyde reading in ppb."""
        try:
            # Take a snapshot of environmental data to avoid race conditions
            env_data_snapshot = dict(self._environmental_data)
            formaldehyde_raw = env_data_snapshot.get("hchr")
            if formaldehyde_raw is None:
                _LOGGER.debug(
                    "Formaldehyde property for %s: no data available",
                    self._log_serial,
                )
                return None

            # Handle OFF (continuous monitoring disabled) and INIT (initializing) states
            if formaldehyde_raw in ("OFF", "INIT"):
                _LOGGER.debug(
                    "Formaldehyde sensor %s for %s",
                    "inactive" if formaldehyde_raw == "OFF" else "initializing",
                    self._log_serial,
                )
                return None

            # Convert from index to ppb (divide by 1000 as per libdyson-neon)
            value = float(formaldehyde_raw) / 1000.0
            import datetime

            _LOGGER.debug(
                "Formaldehyde property accessed for %s at %s: raw='%s', value=%.3f ppb",
                self._log_serial,
                datetime.datetime.now().isoformat(),
                formaldehyde_raw,
                value,
            )
            return value
        except (ValueError, TypeError) as e:
            _LOGGER.warning(
                "Invalid formaldehyde value for %s: %s, error: %s",
                self._log_serial,
                self._environmental_data.get("hchr"),
                e,
            )
            return None

    @property
    def rssi(self) -> int:
        """Return WiFi signal strength."""
        try:
            rssi = self._state_data.get("rssi", "-99")
            return int(rssi)
        except ValueError, TypeError:
            return -99

    @property
    def product_errors(self) -> dict[str, str] | None:
        """Return the failing keys of the product and module error lists.

        CURRENT-FAULTS lists every self-check of the machine with OK or a
        failure value such as FAIL. Only the entries that are not OK are
        returned, so an empty dict means all checks pass. None means the device
        has not reported its faults yet.
        """
        sections = [
            self._faults_data.get(name)
            for name in ("product-errors", "module-errors")
            if isinstance(self._faults_data.get(name), dict)
        ]
        if not sections:
            return None
        failing: dict[str, str] = {}
        for section in sections:
            for key, value in section.items():
                if str(value).upper() not in PRODUCT_ERROR_OK_VALUES:
                    failing[key] = str(value)
        return dict(sorted(failing.items()))

    @property
    def filter_status(self) -> str:
        """Return filter status."""
        return self._faults_data.get("product-warnings", {}).get("fltr", "Unknown")

    @property
    def hepa_filter_life(self) -> int | None:
        """Return HEPA filter life percentage, or None when telemetry is unavailable."""
        try:
            product_state = self._state_data.get("product-state", {})

            # Check filter types to determine which field to use
            hflt = product_state.get("hflt", "NONE")
            cflt = product_state.get("cflt", "NONE")

            # Debug logging to troubleshoot filter life issue
            _LOGGER.debug("HEPA filter life debug for %s:", self._log_serial)
            _LOGGER.debug("  HEPA filter type (hflt): %s", hflt)
            _LOGGER.debug("  Carbon filter type (cflt): %s", cflt)
            _LOGGER.debug("  Product state keys: %s", list(product_state.keys()))

            # For combination filters (GCOM), the life might be in a different field
            if hflt == "GCOM" or cflt == "GCOM":
                _LOGGER.debug("  Detected GCOM (combination) filter")
                # Try checking for fflr (combination filter life) first
                fflr = product_state.get("fflr")
                if fflr is not None and fflr != "INV":
                    _LOGGER.debug("  Using fflr (combination filter life): %s", fflr)
                    try:
                        result = int(fflr)
                        _LOGGER.debug("  Converted fflr to int: %s", result)
                        return result
                    except ValueError, TypeError:
                        _LOGGER.warning("  Failed to convert fflr value: %s", fflr)

            # Prefer the standard percentage field when it is available.
            hflr = product_state.get("hflr")
            _LOGGER.debug("  Raw hflr value: %s (type: %s)", hflr, type(hflr))

            if hflr == "INV":  # Invalid/no filter installed
                _LOGGER.debug("  HEPA filter marked as INV (invalid/no filter)")
                return None

            if hflr is not None:
                result = int(hflr)
                _LOGGER.debug("  Converted hflr to int: %s", result)
                return result

            legacy_filter_life = product_state.get(STATE_KEY_LEGACY_FILTER_LIFE)
            if legacy_filter_life is None:
                return None

            legacy_hours = int(legacy_filter_life)
            clamped_hours = min(max(legacy_hours, 0), LEGACY_FILTER_LIFE_MAX_HOURS)
            result = clamped_hours * 100 // LEGACY_FILTER_LIFE_MAX_HOURS
            _LOGGER.debug(
                "  Converted legacy filf value %s hours to %s%%",
                legacy_filter_life,
                result,
            )
            return result
        except (ValueError, TypeError) as e:
            _LOGGER.warning(
                "Failed to parse HEPA filter life for %s: %s", self._log_serial, e
            )
            return None

    @property
    def carbon_filter_life(self) -> int | None:
        """Return carbon filter life percentage, or None if no filter is installed."""
        try:
            product_state = self._state_data.get("product-state", {})
            cflr = self.get_state_value(product_state, "cflr", "0000")
            if cflr == "INV":  # No filter installed
                return None
            return int(cflr)
        except ValueError, TypeError:
            return 0

    @property
    def hepa_filter_type(self) -> str:
        """Return HEPA filter type."""
        product_state = self._state_data.get("product-state", {})
        filter_type = self.get_state_value(product_state, "hflt", "NONE")
        _LOGGER.debug("HEPA filter type for %s: %s", self._log_serial, filter_type)
        return filter_type

    @property
    def carbon_filter_type(self) -> str:
        """Return carbon filter type."""
        product_state = self._state_data.get("product-state", {})
        filter_type = self.get_state_value(product_state, "cflt", "NONE")
        _LOGGER.debug("Carbon filter type for %s: %s", self._log_serial, filter_type)
        return filter_type

    # Robot Vacuum Properties
    # =======================

    @property
    def robot_state(self) -> str | None:
        """Return current robot vacuum state.

        Maps to Dyson robot vacuum operational states like:
        FULL_CLEAN_RUNNING, INACTIVE_CHARGED, FAULT_LOST, etc.

        Returns:
            Robot state string or None if not available or not a robot device
        """
        try:
            # Robot vacuum messages: data at top level (360eye)
            # Air purifier messages: data nested under product-state
            # Try both locations
            product_state = self._state_data.get("product-state", {})
            robot_state = product_state.get("state") or product_state.get("newstate")

            # If not in product-state, check top level (robot vacuum format)
            if not robot_state:
                robot_state = self._state_data.get("state") or self._state_data.get(
                    "newstate"
                )

            if robot_state:
                _LOGGER.debug("Robot state for %s: %s", self._log_serial, robot_state)
            return robot_state
        except (KeyError, TypeError) as e:
            _LOGGER.debug("Failed to get robot state for %s: %s", self._log_serial, e)
            return None

    @property
    def robot_battery_level(self) -> int | None:
        """Return robot vacuum battery level percentage.

        Returns:
            Battery level (0-100) or None if not available
        """
        try:
            # Try product-state first (air purifiers), then top level (robot vacuums)
            product_state = self._state_data.get("product-state", {})
            battery = product_state.get("batteryChargeLevel")

            # If not in product-state, check top level (robot vacuum format)
            if battery is None:
                battery = self._state_data.get("batteryChargeLevel")

            if battery is not None:
                battery_int = int(battery)
                _LOGGER.debug(
                    "Robot battery for %s: %d%%", self._log_serial, battery_int
                )
                return battery_int
        except (ValueError, TypeError, KeyError) as e:
            _LOGGER.debug("Failed to get robot battery for %s: %s", self._log_serial, e)
        return None

    @property
    def robot_global_position(self) -> list[int] | list[float] | None:
        """Return robot vacuum global position coordinates.

        Returns:
            List of [x, y] coordinates or None if not available. Spot+Scrub
            reports a list of points in metres; its latest point is used.
        """
        try:
            # Try product-state first (air purifiers), then top level (robot vacuums)
            product_state = self._state_data.get("product-state", {})
            position = product_state.get("globalPosition")

            # If not in product-state, check top level (robot vacuum format)
            if position is None:
                position = self._state_data.get("globalPosition")

            if (
                position
                and isinstance(position, list)
                and isinstance(position[-1], dict)
            ):
                # RB05: [{"id", "x", "y", "angle", "update"}] in metres
                latest = position[-1]
                return [round(float(latest["x"]), 3), round(float(latest["y"]), 3)]
            if position and isinstance(position, list) and len(position) == 2:
                pos_coords = [int(position[0]), int(position[1])]
                _LOGGER.debug("Robot position for %s: %s", self._log_serial, pos_coords)
                return pos_coords
        except (ValueError, TypeError, KeyError, IndexError) as e:
            _LOGGER.debug(
                "Failed to get robot position for %s: %s", self._log_serial, e
            )
        return None

    @property
    def robot_full_clean_type(self) -> str | None:
        """Return robot vacuum cleaning operation type.

        Returns:
            Clean type (immediate, scheduled, manual) or None if not available
        """
        try:
            # Try product-state first (air purifiers), then top level (robot vacuums)
            product_state = self._state_data.get("product-state", {})
            clean_type = product_state.get("fullCleanType")

            # If not in product-state, check top level (robot vacuum format)
            if not clean_type:
                clean_type = self._state_data.get("fullCleanType")

            if clean_type:
                _LOGGER.debug(
                    "Robot clean type for %s: %s", self._log_serial, clean_type
                )
            return clean_type
        except (KeyError, TypeError) as e:
            _LOGGER.debug(
                "Failed to get robot clean type for %s: %s", self._log_serial, e
            )
            return None

    @property
    def robot_clean_duration(self) -> int | None:
        """Return elapsed cleaning time for the current or last run.

        Returns:
            Seconds of cleaning, or None if the device does not report it
        """
        try:
            product_state = self._state_data.get("product-state", {})
            duration = product_state.get("cleanDuration")

            if duration is None:
                duration = self._state_data.get("cleanDuration")
            if duration is None:
                return None
            return int(duration)
        except (KeyError, TypeError, ValueError) as e:
            _LOGGER.debug(
                "Failed to get robot clean duration for %s: %s", self._log_serial, e
            )
            return None

    @property
    def robot_dock_state(self) -> str | None:
        """Return what the dock is doing (Spot+Scrub only).

        Returns:
            Raw dock state such as DRYING_MOP, or None if not reported
        """
        try:
            product_state = self._state_data.get("product-state", {})
            dock_state = product_state.get("dockState")

            if not dock_state:
                dock_state = self._state_data.get("dockState")
            return dock_state or None
        except (KeyError, TypeError) as e:
            _LOGGER.debug("Failed to get dock state for %s: %s", self._log_serial, e)
            return None

    @property
    def robot_dock_timer_end(self) -> dt | None:
        """Return when the running dock work timer ends (Spot+Scrub only).

        Fixed when the timer message arrived, so the value stays stable
        between messages instead of drifting.

        Returns:
            End time in UTC, or None if no timer is running
        """
        if self._dock_timer_end is None:
            return None
        end = dt_util.utc_from_timestamp(self._dock_timer_end)
        if end <= dt_util.utcnow():
            return None
        return end

    @property
    def robot_full_clean_action(self) -> str | None:
        """Return what the robot is doing on this run (Spot+Scrub only).

        Returns:
            Action such as VACUUMING_AND_MOPPING, or None if not reported
        """
        try:
            product_state = self._state_data.get("product-state", {})
            action = product_state.get("fullCleanAction")

            if not action:
                action = self._state_data.get("fullCleanAction")
            return action or None
        except (KeyError, TypeError) as e:
            _LOGGER.debug(
                "Failed to get robot clean action for %s: %s", self._log_serial, e
            )
            return None

    @property
    def robot_cleaning_details(self) -> dict[str, Any]:
        """Return explicitly reported cleaning stage, programme, room, and progress.

        Firmware vocabulary differs between robot models, so values are read
        from known payload keys without deriving them from state or duration.
        """
        details: dict[str, Any] = {}
        product_state = self._state_data.get("product-state", {})
        sources = (
            product_state if isinstance(product_state, dict) else {},
            self._state_data,
        )
        fields = {
            "stage": ("cleanStage", "cleaningStage", "stage", "currentStage"),
            "room": (
                "currentRoom",
                "currentRoomId",
                "room",
                "roomId",
                "zoneId",
                "newZoneId",
            ),
            "programme": (
                "cleaningProgramme",
                "cleaningProgram",
                "programme",
                "fullCleanType",
            ),
            "progress": (
                "cleanProgress",
                "cleaningProgress",
                "progress",
                "cleaningPercentage",
                "progressPercentage",
            ),
        }
        for name, keys in fields.items():
            for source in sources:
                for key in keys:
                    value = source.get(key)
                    if value is not None and value != "":
                        details[name] = value
                        break
                if name in details:
                    break
        return details

    @property
    def robot_is_charging(self) -> bool | None:
        """Return an explicit charging flag when the payload reports one."""
        product_state = self._state_data.get("product-state", {})
        sources = (
            product_state if isinstance(product_state, dict) else {},
            self._state_data,
        )
        for source in sources:
            for key in ("isCharging", "charging", "activelyCharging"):
                value = source.get(key)
                if isinstance(value, bool):
                    return value
                if isinstance(value, str) and value.upper() in {"TRUE", "FALSE"}:
                    return value.upper() == "TRUE"
        return None

    @property
    def robot_clean_id(self) -> str | None:
        """Return robot vacuum current cleaning session ID.

        Returns:
            Unique clean session identifier or None if not available
        """
        try:
            # Try product-state first (air purifiers), then top level (robot vacuums)
            product_state = self._state_data.get("product-state", {})
            clean_id = product_state.get("cleanId")

            # If not in product-state, check top level (robot vacuum format)
            if not clean_id:
                clean_id = self._state_data.get("cleanId")
            if clean_id:
                _LOGGER.debug("Robot clean ID for %s: %s", self._log_serial, clean_id)
            return clean_id
        except (KeyError, TypeError) as e:
            _LOGGER.debug(
                "Failed to get robot clean ID for %s: %s", self._log_serial, e
            )
            return None

    @property
    def robot_current_map_id(self) -> str | None:
        """Return the persistent map the robot last reported operating on.

        Sourced from the MQTT state stream (present during cleans, retained
        afterwards). None until the robot has reported a map this session —
        the 360 Vis Nav does not include it while idle on the dock.
        """
        value = self._state_data.get("persistentMapId")
        return str(value) if value else None

    @property
    def robot_current_cleaning_mode(self) -> str | None:
        """Return the cleaning mode reported by the robot."""
        value = self._state_data.get("currentCleaningMode")
        return value if isinstance(value, str) and value else None

    @property
    def robot_zone_status(self) -> list | None:
        """Return the robot's per-zone clean progress, if reported.

        List of ``{"zoneId": str, "cleanStatus": str}`` dicts from the MQTT
        state stream during zone cleans, retained after the clean ends.
        The full ``cleanStatus`` vocabulary observed across community
        captures is CLEAN_NOT_REQUESTED / CLEAN_PENDING / CLEAN_IN_PROGRESS /
        CLEAN_COMPLETE / CANT_CLEAN (zone unreachable).
        """
        value = self._state_data.get("zoneStatus")
        return value if isinstance(value, list) else None

    @property
    def robot_session_active(self) -> bool:
        """True while the robot is out working a map (clean/mapping session).

        Unlike a prefix check on the instantaneous state, this survives
        transient mid-clean FAULT_* states (the robot is still on the floor,
        so its MQTT-reported map and per-zone progress remain live truth) and
        closes on finished/inactive/on-dock-fault states. False after a
        restart until the robot reports activity.
        """
        return self._robot_session_active

    @property
    def robot_current_zone_id(self) -> str | None:
        """Return the zone the robot is in, from the MQTT state stream.

        STATE-CHANGE carries ``newZoneId`` and CURRENT-STATE ``zoneId`` on
        every message during cleans — including whole-house cleans, where
        ``zoneStatus`` is absent. Zone id ``"0"`` (dock / no zone) maps to
        None.
        """
        value = self._state_data.get("newZoneId") or self._state_data.get("zoneId")
        if not isinstance(value, str) or value in ("", "0"):
            return None
        return value

    @property
    def robot_traverse_target_id(self) -> str | None:
        """Return the zone the robot is heading to, while traversing only."""
        value = self._state_data.get("traverseTargetId")
        if not isinstance(value, str) or value in ("", "0"):
            return None
        return value

    @property
    def robot_faults(self) -> dict | None:
        """Return the robot's per-subsystem fault map, if reported.

        STATE-CHANGE carries a top-level ``faults`` dict keyed by subsystem
        (AIRWAYS, BATTERY, BRUSH_BAR_AND_TRACTION, CHARGE_STATION, LIFT,
        LOST, OPTICS) with ``{"active": bool}`` plus a ``description`` fault
        code while active. Not sent in CURRENT-STATE, so this is None after
        a restart until the robot's next STATE-CHANGE.
        """
        value = self._state_data.get("faults")
        return value if isinstance(value, dict) else None

    @property
    def robot_active_faults(self) -> list | None:
        """Return the robot's active-fault detail list, if reported.

        ``newActiveFaults`` (STATE-CHANGE) / ``activeFaults`` (CURRENT-STATE)
        entries carry ``faultCode``, ``requiredUserAction`` (e.g.
        USER_RECOVERABLE) and ``nextActionRequired`` (e.g. WAIT_TO_CLEAR).
        """
        value = self._state_data.get("newActiveFaults")
        if not isinstance(value, list):
            value = self._state_data.get("activeFaults")
        return value if isinstance(value, list) else None

    @property
    def robot_action_required_faults(self) -> list[dict] | None:
        """Return active faults that need the user to do something.

        Spot+Scrub reports status in the same list as genuine problems and
        marks the difference with ``nextActionRequired``. Anything other
        than LOG_ONLY stopped the robot or will.

        Returns:
            Matching fault entries, [] when healthy, None when not reported
        """
        faults = self.robot_active_faults
        if faults is None:
            return None
        return [
            entry
            for entry in faults
            if isinstance(entry, dict)
            and entry.get("nextActionRequired") != ROBOT_FAULT_ACTION_LOG_ONLY
        ]

    @property
    def robot_last_clean_zones(self) -> list[str]:
        """Zones targeted by the current/most recent MQTT-commanded clean.

        From the ``cleaningProgramme`` echo the robot repeats in its state
        stream during zone cleans. Empty for whole-house cleans and after a
        restart. Pairs with :attr:`robot_clean_id` so cloud history entries
        — which omit zone info for MQTT-initiated cleans — can be enriched.
        """
        programme = self._state_data.get("cleaningProgramme")
        if not isinstance(programme, dict):
            return []
        zones = list(programme.get("orderedZones") or []) + list(
            programme.get("unorderedZones") or []
        )
        return [str(z) for z in zones if z]

    @property
    def robot_consumables(self) -> dict[str, int | None]:
        """Return remaining life percent per robot consumable type.

        CURRENT-STATE carries a top-level ``consumables`` list of
        ``{"type": str, "usage": int}`` entries; the app displays
        ``100 - usage`` as remaining life. A ``usage`` of -1 means the
        consumable is not applicable/installed, reported as None. Entries
        without a numeric ``usage`` (e.g. ``cleaningSolution``, which uses
        ``needsRefill`` instead) are excluded here.
        """
        consumables = self._state_data.get("consumables")
        if not isinstance(consumables, list):
            return {}

        result: dict[str, int | None] = {}
        for entry in consumables:
            if not isinstance(entry, dict):
                continue
            consumable_type = entry.get("type")
            usage = entry.get("usage")
            if not isinstance(consumable_type, str) or not isinstance(usage, int):
                continue
            result[consumable_type] = (
                max(0, min(100, 100 - usage)) if usage >= 0 else None
            )
        return result

    @property
    def robot_cleaning_solution_needs_refill(self) -> bool | None:
        """Return whether the robot's cleaning solution needs a refill.

        Sourced from the ``cleaningSolution`` entry in the top-level
        ``consumables`` list, which reports ``needsRefill`` instead of a
        ``usage`` percentage. None if the entry is not reported.
        """
        consumables = self._state_data.get("consumables")
        if not isinstance(consumables, list):
            return None
        for entry in consumables:
            if isinstance(entry, dict) and entry.get("type") == "cleaningSolution":
                needs_refill = entry.get("needsRefill")
                return needs_refill if isinstance(needs_refill, bool) else None
        return None

    def _get_command_timestamp(self) -> str:
        """Get formatted timestamp for MQTT commands."""
        from datetime import UTC, datetime

        return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")

    def _detect_power_control_type(self) -> str:
        """Detect device power control type based on MQTT message patterns.

        Returns:
            "fpwr" for modern devices that have fpwr key in their state messages
            "fmod" for HP02-style devices that use fmod for power control (no fpwr key)
            "unknown" if not enough data to determine

        Note:
            This is a fallback detection method that only runs when the coordinator's
            immediate detection failed during startup. It analyzes STATE-CHANGE messages:
            - Modern devices: include fpwr key in messages, use fpwr-based control
            - HP02-style devices: have fmod but no fpwr key, use fmod-based power control
            - Some modern heating devices may have both fpwr and fmod (fpwr is power, fmod is fan mode)
            - Only requires 1 STATE-CHANGE message since we just need to see which keys are present
        """
        # Need at least one message to make a determination
        if self._total_state_messages < 1:
            return "unknown"

        # If we've seen fpwr in any messages, this is a modern fpwr-based device
        if self._fpwr_message_count > 0:
            return "fpwr"

        # If we've never seen fpwr but have seen fmod, this is an HP02-style fmod-based device
        if self._fmod_message_count > 0:
            return "fmod"

        return "unknown"

    def get_state_value(
        self, data: dict[str, Any], key: str, default: str = "OFF"
    ) -> str:
        """Get current value from device data.

        Public interface for retrieving device state values from formatted data.

        Args:
            data: Device state data dictionary
            key: The state key to retrieve
            default: Default value if key is not found

        Returns:
            String representation of the state value

        Note:
            Values are normalized at message processing time:
            - CURRENT-STATE messages: already strings
            - STATE-CHANGE messages: [previous, current] arrays converted to current string
            - ENVIRONMENTAL-CURRENT-SENSOR-DATA messages: already strings
            - Fault messages: already strings
        """
        value = data.get(key, default)
        return str(value)

    def get_environmental_data(self) -> dict[str, Any]:
        """Get environmental data from the device.

        Public interface for accessing environmental sensor data such as PM2.5,
        PM10, humidity, temperature, and other air quality measurements.

        Returns:
            Dictionary containing environmental data with keys like:
            - pm25: PM2.5 particle concentration
            - pm10: PM10 particle concentration
            - va10: Volatile organic compounds
            - noxl: Nitrogen dioxide levels
            - hchr: Formaldehyde concentration
            - hact: Humidity percentage
            - tact: Temperature readings

        Note:
            Returns a copy of the internal environmental data to prevent
            external modifications. Use specific properties like pm25,
            pm10, etc. for type-safe access to individual values.
        """
        return dict(self._environmental_data)

    # Command methods for device control
    async def set_night_mode(self, enabled: bool) -> None:
        """Enable or disable night mode for quiet operation.

        Args:
            enabled: True to enable night mode, False to disable

        Raises:
            RuntimeError: If device is not connected
            Exception: If command transmission fails

        Note:
            Night mode reduces fan speed, dims display brightness, and
            minimizes operational noise for bedroom use. When enabled:
            - Fan speed is limited to lower levels (typically 1-4)
            - Display brightness is significantly reduced
            - Operational sounds are minimized
            - Air quality monitoring continues normally

            Night mode automatically overrides manual speed settings
            while active, returning to previous settings when disabled.

        Example:
            Activate night mode for bedroom use:

            >>> # Enable quiet night operation
            >>> await device.set_night_mode(True)
            >>> print(f"Night mode: {device.night_mode}")
            >>>
            >>> # Morning routine - disable night mode
            >>> await device.set_night_mode(False)
            >>>
            >>> # Check current night mode status
            >>> if device.night_mode:
            >>>     print("Device in quiet night mode")
            >>> else:
            >>>     print("Device in normal operation mode")
        """
        _LOGGER.debug(
            "=== DEBUG set_night_mode called for %s: enabled=%s ===",
            self._log_serial,
            enabled,
        )
        _LOGGER.debug(
            "Device connection state: _mqtt_client=%s, _connected=%s",
            self._mqtt_client is not None,
            self._connected,
        )

        nmod_value = "ON" if enabled else "OFF"

        _LOGGER.debug("=== Sending night mode command: nmod=%s ===", nmod_value)

        try:
            await self.send_command("STATE-SET", {"nmod": nmod_value})
            _LOGGER.debug(
                "=== Successfully sent night mode command to %s ===",
                self._log_serial,
            )
        except Exception as err:
            _LOGGER.error(
                "=== Failed to publish night mode command to %s: %s ===",
                self._log_serial,
                err,
            )

    async def set_fan_speed(self, speed: int) -> None:
        """Set fan speed using Dyson's 10-level speed control.

        Args:
            speed: Fan speed level from 0-10 where:
                - 0: Turn off fan (equivalent to set_fan_power(False))
                - 1: Minimum speed (quiet operation)
                - 5: Medium speed (balanced performance/noise)
                - 10: Maximum speed (maximum air circulation)

        Raises:
            RuntimeError: If device is not connected
            Exception: If command transmission fails

        Note:
            Speed levels are automatically clamped to valid range (1-10).
            Setting speed 0 will turn off the fan entirely.

            The device will respond with updated fnsp state via MQTT,
            typically within 1-2 seconds of command execution.

        Example:
            Control fan speed based on air quality:

            >>> pm25 = device.pm25
            >>> if pm25 > 100:  # Very unhealthy air
            >>>     await device.set_fan_speed(10)  # Maximum filtration
            >>> elif pm25 > 50:   # Moderate pollution
            >>>     await device.set_fan_speed(7)   # High speed
            >>> elif pm25 > 25:   # Light pollution
            >>>     await device.set_fan_speed(4)   # Medium speed
            >>> else:  # Good air quality
            >>>     await device.set_fan_speed(2)   # Low speed
        """
        if speed == 0:
            # Speed 0 means turn off the fan
            await self.set_fan_power(False)
            return

        # Ensure speed is in valid range and format as 4-digit string
        speed = max(1, min(10, speed))
        speed_str = f"{speed:04d}"

        await self.send_command("STATE-SET", {"fnsp": speed_str})

    async def set_fan_power(self, enabled: bool) -> None:
        """Set fan power on/off using appropriate method for device type."""
        # Determine power control type if not yet detected
        power_control_type = (
            self._power_control_type or self._detect_power_control_type()
        )

        if power_control_type == "fmod":
            # HP02 and similar devices: use fmod for power control
            fmod_value = "FAN" if enabled else "OFF"
            _LOGGER.debug(
                "Device %s setting power via fmod (HP02-style): %s",
                self._log_serial,
                fmod_value,
            )
            await self.send_command("STATE-SET", {"fmod": fmod_value})
        else:
            # Most devices: use fpwr for power control
            fpwr_value = "ON" if enabled else "OFF"
            _LOGGER.debug(
                "Device %s setting power via fpwr: %s", self._log_serial, fpwr_value
            )
            await self.send_command("STATE-SET", {"fpwr": fpwr_value})

    async def reset_hepa_filter_life(self) -> None:
        """Reset HEPA filter life using the device's reported protocol."""
        product_state = self._state_data.get("product-state", {})
        has_percentage_filter_life = "hflr" in product_state or "fflr" in product_state

        if (
            not has_percentage_filter_life
            and STATE_KEY_LEGACY_FILTER_LIFE in product_state
        ):
            await self.send_command("STATE-SET", {"rstf": "RSTF"})
            return

        await self.send_command("STATE-SET", {"hflr": "0100"})

    async def reset_carbon_filter_life(self) -> None:
        """Reset carbon filter life to 100%."""
        await self.send_command("STATE-SET", {"cflr": "0100"})

    async def set_sleep_timer(self, minutes: int) -> None:
        """Set sleep timer in minutes (0 to cancel, 15-540 for active timer)."""
        # Convert minutes to the format expected by the device
        # Dyson uses a specific encoding for sleep timer values
        if minutes == 0:
            timer_value = "OFF"
        else:
            # Ensure minutes is within valid range
            minutes = max(15, min(540, minutes))
            # Convert to 4-digit string format (e.g., 15 minutes = "0015", 240 minutes = "0240")
            timer_value = f"{minutes:04d}"

        await self.send_command("STATE-SET", {"sltm": timer_value})

    @staticmethod
    @staticmethod
    def _resolve_ancp_from_span(lower_angle: int, upper_angle: int) -> str:
        """Return the Angle Current Preset (ancp) code for a custom angle range.

        Always returns ``"CUST"`` so the device respects the explicit
        ``osal``/``osau`` values rather than snapping to its own preset
        position.  Named preset codes (``"0045"`` etc.) must only be sent via
        :meth:`set_oscillation_preset` — sending them alongside ``osal``/
        ``osau`` causes the device firmware to ignore those values entirely.

        Args:
            lower_angle: Lower oscillation angle in degrees (unused, kept for
                API compatibility).
            upper_angle: Upper oscillation angle in degrees (unused, kept for
                API compatibility).

        Returns:
            Always ``"CUST"``.
        """
        return "CUST"

    async def set_oscillation_angles(self, lower_angle: int, upper_angle: int) -> None:
        """Reposition the fan to a specific angle range without changing oscillation state.

        Always sends ``ancp=CUST`` alongside the explicit ``osal``/``osau``
        values so the device respects the explicit angles.  Named preset codes
        must only be sent via :meth:`set_oscillation_preset` — when the device
        receives a named preset code it ignores ``osal``/``osau`` entirely and
        repositions to its own firmware-defined position for that preset.

        ``oson`` is intentionally omitted so that calling this method while
        oscillation is off does not inadvertently re-enable it.
        """

        # Ensure angles are within valid range (0-350 degrees)
        lower_angle = max(0, min(350, lower_angle))
        upper_angle = max(0, min(350, upper_angle))

        # lower must not exceed upper (equal = 0-span point-aim, which is valid)
        if lower_angle > upper_angle:
            raise ValueError("Lower angle must not exceed upper angle")

        # Convert angles to 4-digit string format
        lower_str = f"{lower_angle:04d}"
        upper_str = f"{upper_angle:04d}"

        ancp = self._resolve_ancp_from_span(lower_angle, upper_angle)

        await self.send_command(
            "STATE-SET",
            {
                "osal": lower_str,  # Oscillation angle lower
                "osau": upper_str,  # Oscillation angle upper
                "ancp": ancp,  # Angle Current Preset (always "CUST")
                "oson": "ON",  # Oscillation on — device turns it off naturally for span=0
            },
        )

    async def set_oscillation_preset(
        self,
        preset_angle: int,
        lower: int | None = None,
        upper: int | None = None,
    ) -> None:
        """Set oscillation to a named preset angle.

        Uses ``ancp`` (Angle Current Preset) to select the pre-defined
        oscillation angle.  ``oson=ON`` is always included so that selecting
        a preset activates oscillation, matching the Dyson app.

        When *lower* and *upper* are provided the command includes explicit
        ``osal``/``osau`` values.  This is required when the device is in
        point-aim mode (span = 0) because the device will not turn oscillation
        on without a valid sweep range.

        Args:
            preset_angle: One of 45, 90, 180, or 350 degrees.
            lower: Optional lower oscillation angle in degrees (0-350).
            upper: Optional upper oscillation angle in degrees (0-350).

        Raises:
            ValueError: If *preset_angle* is not one of the supported values.
        """
        if preset_angle not in (45, 90, 180, 350):
            raise ValueError(
                f"Invalid preset angle {preset_angle}°. Must be 45, 90, 180, or 350."
            )

        ancp_str = f"{preset_angle:04d}"
        command: dict[str, str] = {
            "ancp": ancp_str,  # Angle Current Preset (e.g. "0045")
            "oson": "ON",  # Selecting a preset always enables oscillation
        }
        if lower is not None and upper is not None:
            command["osal"] = f"{lower:04d}"  # Oscillation angle lower
            command["osau"] = f"{upper:04d}"  # Oscillation angle upper
        await self.send_command("STATE-SET", command)

        _LOGGER.debug(
            "Set oscillation preset to %s° (ancp=%s) for %s",
            preset_angle,
            ancp_str,
            self._log_serial,
        )

    async def set_oscillation_breeze(self) -> None:
        """Set Breeze oscillation mode.

        Breeze mode activates the device's built-in randomised oscillation
        pattern.  The device selects its own angle excursions; no osal/osau
        values are required.  Only available on devices that have both
        AdvanceOscillationDay1 and Humidifier capabilities.

        Selecting Breeze always enables oscillation, matching the Dyson app.
        """
        await self.send_command(
            "STATE-SET",
            {
                "ancp": "BRZE",  # Breeze oscillation preset
                "oson": "ON",  # Selecting Breeze always enables oscillation
            },
        )

        _LOGGER.debug(
            "Set Breeze oscillation mode for %s",
            self._log_serial,
        )

    async def set_find_follow(self, mode: str) -> None:
        """Set Find+Follow mode.

        Find+Follow uses the device camera to track people in the room and
        direct airflow toward them.  Only available on devices that report
        the ``soon`` state key (e.g. Dyson PC3, product type 438).

        Args:
            mode: One of ``"ON"``, ``"OFF"``, or ``"SCAN"``.
                  ``SCAN`` triggers an immediate person-scan; the device
                  returns to ``ON`` automatically after the scan completes.

        Raises:
            ValueError: If *mode* is not one of the supported values.
        """
        if mode not in ("ON", "OFF", "SCAN"):
            raise ValueError(
                f"Invalid Find+Follow mode '{mode}'. Must be one of: 'ON', 'OFF', 'SCAN'."
            )
        await self.send_command("STATE-SET", {"soon": mode})
        _LOGGER.debug(
            "Set Find+Follow mode to '%s' for %s",
            mode,
            self._log_serial,
        )

    async def set_tilt_oscillation(self, option: str) -> None:
        """Set tilt (vertical) oscillation mode.

        Handles the four tilt modes observed on devices with the ``oton`` state
        key (e.g. Dyson BP04 product type 664).

        Args:
            option: One of ``"0°"``, ``"25°"``, ``"50°"``, or ``"Breeze"``.

        Raises:
            ValueError: If *option* is not one of the supported values.
        """
        if option == "0°":
            await self.send_command(
                "STATE-SET",
                {"anct": "CUST", "otal": "0000", "otau": "0000"},
            )
        elif option == "25°":
            await self.send_command(
                "STATE-SET",
                {"anct": "CUST", "otal": "0025", "otau": "0025"},
            )
        elif option == "50°":
            await self.send_command(
                "STATE-SET",
                {"anct": "CUST", "otal": "0050", "otau": "0050"},
            )
        elif option == "Breeze":
            await self.send_command(
                "STATE-SET",
                {"oton": "ON", "anct": "BRZE", "otal": "0359", "otau": "0359"},
            )
        else:
            raise ValueError(
                f"Invalid tilt oscillation option '{option}'. "
                "Must be one of: '0°', '25°', '50°', 'Breeze'."
            )

        _LOGGER.debug(
            "Set tilt oscillation to '%s' for %s",
            option,
            self._log_serial,
        )

    async def set_oscillation_angles_day0(
        self, lower_angle: int, upper_angle: int, ancp_value: str | None = None
    ) -> None:
        """Set oscillation angles for AdvanceOscillationDay0 capability.

        Day0 devices use fixed physical angles (157°-197°) but variable ancp to
        control the oscillation pattern within that range.
        Based on MQTT trace analysis, ancp specifies the preset mode (15°, 40°, 70°).

        Special behavior:
        - ancp_value specifies the oscillation preset pattern
        - Fixed lower/upper angles are always used (157°-197°)
        - ancp determines how the device oscillates within that range
        """
        # Day0 devices use fixed physical angles and variable ancp for preset control
        # Based on MQTT trace: osal=0157, osau=0197, ancp=preset_value
        lower_str = f"{lower_angle:04d}"
        upper_str = f"{upper_angle:04d}"

        # Build the command data
        command_data = {
            "osal": lower_str,  # Oscillation angle lower (fixed 157°)
            "osau": upper_str,  # Oscillation angle upper (fixed 197°)
        }

        # Add ancp parameter if provided (preset pattern control)
        if ancp_value is not None:
            command_data["ancp"] = ancp_value

            _LOGGER.debug(
                "Setting Day0 oscillation: angles %s°-%s°, ancp=%s for %s",
                lower_angle,
                upper_angle,
                ancp_value,
                self._log_serial,
            )
        else:
            _LOGGER.debug(
                "Setting Day0 oscillation: angles %s°-%s° (no ancp) for %s",
                lower_angle,
                upper_angle,
                self._log_serial,
            )

        # Send the complete command
        await self.send_command("STATE-SET", command_data)

    async def set_auto_mode(self, enabled: bool) -> None:
        """Set auto mode on/off using appropriate method for device type."""
        # Determine power control type if not yet detected
        power_control_type = (
            self._power_control_type or self._detect_power_control_type()
        )

        if power_control_type == "fmod":
            # TP02/HP02 "Link" devices: use fmod for auto mode control
            fmod_value = "AUTO" if enabled else "FAN"
            _LOGGER.debug(
                "Device %s setting auto mode via fmod (TP02/HP02 Link): %s",
                self._log_serial,
                fmod_value,
            )
            await self.send_command("STATE-SET", {"fmod": fmod_value})
        else:
            # Modern devices (TP04+): use dedicated auto key
            auto_value = "ON" if enabled else "OFF"
            _LOGGER.debug(
                "Device %s setting auto mode via auto key: %s",
                self._log_serial,
                auto_value,
            )
            await self.send_command("STATE-SET", {"auto": auto_value})

    async def set_oscillation(self, enabled: bool, angle: int | None = None) -> None:
        """Control fan oscillation with optional angle specification.

        Args:
            enabled: True to enable oscillation, False to disable
            angle: Optional specific oscillation angle in degrees (0-350).
                  If provided, enables oscillation at the specified angle.
                  If None, uses device default oscillation pattern.

        Raises:
            RuntimeError: If device is not connected
            ValueError: If angle is outside valid range (0-350)
            Exception: If command transmission fails

        Note:
            Oscillation distributes airflow across a wider area for more
            effective room coverage. Different Dyson models support different
            oscillation patterns and angle ranges.

            When angle is specified, oscillation is automatically enabled
            regardless of the enabled parameter value.

        Example:
            Control oscillation for optimal air distribution:

            >>> # Enable default oscillation pattern
            >>> await device.set_oscillation(True)
            >>>
            >>> # Set specific oscillation angle (if supported)
            >>> await device.set_oscillation(True, angle=90)  # 90-degree sweep
            >>>
            >>> # Disable oscillation for focused airflow
            >>> await device.set_oscillation(False)
            >>>
            >>> # Check if oscillation is currently active
            >>> if device.oscillation_enabled:
            >>>     print("Device is oscillating")
        """
        data = {"oson": "ON" if enabled else "OFF"}

        if enabled and angle is not None:
            # Set specific oscillation angle
            angle_str = f"{angle:04d}"
            data["ancp"] = angle_str

        await self.send_command("STATE-SET", data)

    async def set_humidifier_mode(self, enabled: bool, auto_mode: bool = False) -> None:
        """Set humidifier mode on/off with optional auto mode."""
        hume_value = "HUMD" if enabled else "OFF"
        # Only set auto mode if humidifier is enabled
        haut_value = "ON" if (enabled and auto_mode) else "OFF"
        await self.send_command("STATE-SET", {"hume": hume_value, "haut": haut_value})

    async def set_target_humidity(self, humidity: int) -> None:
        """Set target humidity percentage (30-70% in 10% steps).

        Args:
            humidity: Target humidity percentage (30-70%)
        """
        if not 30 <= humidity <= 70:
            raise ValueError("Target humidity must be between 30% and 70%")

        # Convert humidity percentage to device format (4-digit string)
        humidity_value = f"{humidity:04d}"
        await self.send_command("STATE-SET", {"humt": humidity_value})

    async def set_target_temperature(
        self,
        temperature: float,
        temperature_unit: str = UnitOfTemperature.CELSIUS,
    ) -> None:
        """Set the heating target in the supplied Celsius or Fahrenheit unit.

        Celsius remains the default for existing callers. Climate and fan
        entities explicitly supply their unit, selected from HA at setup.
        """
        if temperature_unit == UnitOfTemperature.CELSIUS:
            min_temp, max_temp = 1, 37
        elif temperature_unit == UnitOfTemperature.FAHRENHEIT:
            min_temp, max_temp = 33.8, 98.6
        else:
            raise ValueError("Heating targets must use Celsius or Fahrenheit")
        if not min_temp <= temperature <= max_temp:
            raise ValueError(
                f"Target temperature must be between {min_temp}{temperature_unit} "
                f"and {max_temp}{temperature_unit}"
            )

        # Convert directly from the caller's unit to Dyson's Kelvin x 10 format.
        temp_value = units_to_decikelvin(temperature, temperature_unit)
        await self.send_command(
            "STATE-SET",
            {
                "hmod": "HEAT",
                "hmax": f"{temp_value:04d}",
            },
        )

    async def set_continuous_monitoring(self, enabled: bool) -> None:
        """Set continuous monitoring on/off."""
        data = {"rhtm": "ON" if enabled else "OFF"}
        product_state = self._state_data.get("product-state", {})
        if "fmod" in product_state:
            # Link devices require fmod alongside rhtm for this command.
            data["fmod"] = self.get_state_value(product_state, "fmod")
        await self.send_command("STATE-SET", data)

    # Robot Vacuum Control Methods
    # ============================

    async def robot_start_clean(
        self,
        cleaning_mode: str = "global",
        full_clean_type: str = "immediate",
        cleaning_programme: dict | None = None,
    ) -> None:
        """Start a robot vacuum cleaning operation.

        Sends a START command via MQTT. Pass ``cleaning_mode="global"`` for a
        full-home clean (equivalent to pressing the button on the dock), or
        ``cleaning_mode="zoneConfigured"`` together with a ``cleaning_programme``
        dict for zone-specific cleaning, or ``"spotZoneConfigured"`` with
        a rectangle programme for Spot+Scrub.

        Args:
            cleaning_mode: ``"global"``, ``"zoneConfigured"``, or
                ``"spotZoneConfigured"``.
            full_clean_type: Clean trigger type; ``"immediate"`` for on-demand.
            cleaning_programme: Zone cleaning plan dict required when
                a zone or target cleaning mode.

        Raises:
            RuntimeError: If disconnected or a JDM start is active or unconfirmed.
            Exception: If command transmission fails.
        """
        if not self.is_connected:
            raise RuntimeError(f"Device {self.serial_number} is not connected")

        _LOGGER.info(
            "Sending start clean command to robot %s (mode=%s)",
            mask_serial(self.serial_number),
            cleaning_mode,
        )

        from .const import ROBOT_CMD_START

        command_data: dict = {
            "msg": ROBOT_CMD_START,
            "cleaningMode": cleaning_mode,
            "mode-reason": (
                "RAPP" if cleaning_mode == "spotZoneConfigured" else "LAPP"
            ),
            "time": self._get_command_timestamp(),
        }
        if cleaning_mode != "spotZoneConfigured":
            command_data["fullCleanType"] = full_clean_type
        if cleaning_programme is not None:
            command_data["cleaningProgramme"] = cleaning_programme

        if not uses_jdm_commands(self):
            await self._send_robot_command(command_data)
            return

        async with self._robot_start_lock:
            clean_id = self.robot_clean_id
            if self._robot_start_pending:
                if self.robot_session_active or (
                    clean_id and clean_id != self._robot_start_previous_clean_id
                ):
                    self._robot_start_pending = False
                else:
                    raise RuntimeError("The previous robot start is not confirmed")
            if self.robot_session_active:
                raise RuntimeError("The robot already has an active cleaning session")
            if cleaning_mode != "spotZoneConfigured":
                # The robot needs its room rows armed before a room or global run.
                from .spot_scrub import arm_room_preferences

                await arm_room_preferences(self)
            self._robot_start_previous_clean_id = clean_id
            self._robot_start_pending = True
            await self._send_robot_command(command_data)

    async def robot_pause(self) -> None:
        """Pause robot vacuum cleaning operation.

        Sends PAUSE command via MQTT to suspend current cleaning.
        Robot will remain in place and can be resumed later.

        Raises:
            RuntimeError: If device is not connected
            Exception: If command transmission fails
        """
        if not self.is_connected:
            raise RuntimeError(f"Device {self.serial_number} is not connected")

        _LOGGER.info(
            "Sending pause command to robot %s", mask_serial(self.serial_number)
        )

        from .const import ROBOT_CMD_PAUSE

        command_data = {
            "msg": ROBOT_CMD_PAUSE,
            "time": self._get_command_timestamp(),
        }
        if uses_jdm_commands(self):
            mode = self.robot_current_cleaning_mode
            if not mode:
                raise RuntimeError("The current cleaning mode is not known")
            if mode == "spotZoneConfigured":
                if self.connection_status != CONNECTION_STATUS_CLOUD:
                    raise RuntimeError("Target cleaning requires a cloud connection")
                command_data["cleaningMode"] = mode
                command_data["mode-reason"] = "RAPP"

        await self._send_robot_command(command_data)

    async def robot_resume(self) -> None:
        """Resume robot vacuum cleaning operation.

        Sends RESUME command via MQTT to continue paused cleaning.
        Robot will continue from where it was paused.

        Raises:
            RuntimeError: If device is not connected
            Exception: If command transmission fails
        """
        if not self.is_connected:
            raise RuntimeError(f"Device {self.serial_number} is not connected")

        _LOGGER.info(
            "Sending resume command to robot %s", mask_serial(self.serial_number)
        )

        from .const import ROBOT_CMD_RESUME

        command_data = {
            "msg": ROBOT_CMD_RESUME,
            "time": self._get_command_timestamp(),
        }
        if uses_jdm_commands(self):
            mode = self.robot_current_cleaning_mode
            if not mode:
                raise RuntimeError("The current cleaning mode is not known")
            if mode == "spotZoneConfigured":
                if self.connection_status != CONNECTION_STATUS_CLOUD:
                    raise RuntimeError("Target cleaning requires a cloud connection")
                command_data["cleaningMode"] = mode
                command_data["mode-reason"] = "RAPP"

        await self._send_robot_command(command_data)

    async def robot_cancel_drying(self) -> None:
        """Request cancellation of the dock's mop drying cycle."""
        await self._send_robot_command(
            {
                "msg": "ABORT-DOCK-ACTION",
                "action": "DRY_MOP",
                "mode-reason": "RAPP",
                "time": self._get_command_timestamp(),
            }
        )

    async def robot_abort(self) -> None:
        """Abort robot vacuum cleaning and return to dock.

        Sends ABORT command via MQTT to stop cleaning and return to dock.
        This cancels the current cleaning session.

        Raises:
            RuntimeError: If device is not connected
            Exception: If command transmission fails
        """
        if not self.is_connected:
            raise RuntimeError(f"Device {self.serial_number} is not connected")

        _LOGGER.info(
            "Sending abort command to robot %s", mask_serial(self.serial_number)
        )

        from .const import ROBOT_CMD_ABORT

        command_data = {
            "msg": ROBOT_CMD_ABORT,
            "time": self._get_command_timestamp(),
        }

        await self._send_robot_command(command_data)

    async def robot_request_state(self) -> None:
        """Request current robot vacuum state.

        Sends REQUEST-CURRENT-STATE command to get immediate status update.
        Robot will respond with complete state information on status topic.

        Raises:
            RuntimeError: If device is not connected
            Exception: If command transmission fails
        """
        if not self.is_connected:
            raise RuntimeError(f"Device {self.serial_number} is not connected")

        _LOGGER.debug("Requesting current state from robot %s", self._log_serial)

        from .const import ROBOT_CMD_REQUEST_STATE

        command_data = {
            "msg": ROBOT_CMD_REQUEST_STATE,
            "time": self._get_command_timestamp(),
        }

        await self._send_robot_command(command_data)

    async def _send_robot_command(self, command_data: dict[str, Any]) -> None:
        """Send robot vacuum command via MQTT.

        Sends command to robot vacuum using device-specific MQTT topic.
        Uses existing MQTT client infrastructure with JSON message format.

        Args:
            command_data: Command dictionary with msg, time, and optional data

        Raises:
            RuntimeError: If device is not connected or MQTT client unavailable
            Exception: If command transmission fails
        """
        if not self.is_connected or not self._mqtt_client:
            raise RuntimeError(f"Device {self.serial_number} MQTT not available")

        # Use existing command topic format for robot vacuums
        topic = f"{self.mqtt_prefix}/{self.serial_number}/command"
        message = json.dumps(command_data)

        _LOGGER.debug(
            "Sending robot command to %s on topic %s: %s",
            self._log_serial,
            topic,
            (
                {"msg": command_data["msg"], "cleaningMode": "spotZoneConfigured"}
                if command_data.get("cleaningMode") == "spotZoneConfigured"
                else command_data
            ),
        )

        try:
            # Use asyncio to make MQTT publish non-blocking
            import asyncio

            loop = asyncio.get_event_loop()

            # Publish command using existing MQTT infrastructure
            def _publish_command():
                result = self._mqtt_client.publish(topic, message)
                result.wait_for_publish(timeout=5.0)  # 5 second timeout
                if (
                    command_data.get("cleaningMode") == "spotZoneConfigured"
                    or command_data.get("msg") == "ABORT-DOCK-ACTION"
                ) and not result.is_published():
                    raise RuntimeError("Robot command was not published")

            await loop.run_in_executor(None, _publish_command)

            _LOGGER.debug("Robot command sent successfully to %s", self._log_serial)

        except Exception as ex:
            _LOGGER.error(
                "Failed to send robot command to %s: %s", self._log_serial, ex
            )
            raise

    async def set_direction(self, direction: str) -> None:
        """Set fan direction (forward/reverse).

        Args:
            direction: Direction to set ("forward" or "reverse")
        """
        # Map Home Assistant direction to Dyson direction values
        # Based on libdyson-neon: fdir="ON" = front airflow = forward direction
        #                         fdir="OFF" = no front airflow = reverse direction
        direction_value = "ON" if direction.lower() == "forward" else "OFF"

        await self.send_command("STATE-SET", {"fdir": direction_value})

        _LOGGER.debug(
            "Set fan direction to %s (%s) for %s",
            direction,
            direction_value,
            self._log_serial,
        )

    async def set_heating_mode(self, mode: str) -> None:
        """Set heating mode.

        Args:
            mode: Heating mode to set ("HEAT", "OFF")
        """
        await self.send_command("STATE-SET", {"hmod": mode})

        _LOGGER.debug(
            "Set heating mode to %s for %s",
            mode,
            self._log_serial,
        )

    async def set_focus_mode(self, enabled: bool) -> None:
        """Set focus/diffuse airflow mode (older HP02-type devices only).

        Args:
            enabled: True for focused beam airflow, False for diffuse airflow
        """
        value = "ON" if enabled else "OFF"
        await self.send_command("STATE-SET", {"ffoc": value})

        _LOGGER.debug(
            "Set focus mode to %s for %s",
            value,
            self._log_serial,
        )

    async def set_fan_state(self, state: str) -> None:
        """Set fan state.

        Args:
            state: Fan state to set ("OFF", "FAN")
        """
        await self.send_command("STATE-SET", {"fnst": state})

        _LOGGER.debug(
            "Set fan state to %s for %s",
            state,
            self._log_serial,
        )

    async def set_water_hardness(self, hardness: str) -> None:
        """Set water hardness level for humidifier.

        Args:
            hardness: Water hardness level ("soft", "medium", "hard")
        """
        # Map hardness level to device values (same encoding as libdyson-neon)
        hardness_map = {
            "soft": "2025",
            "medium": "1350",
            "hard": "0675",
        }

        if hardness not in hardness_map:
            raise ValueError(
                f"Invalid water hardness: {hardness}. Must be one of {list(hardness_map.keys())}"
            )

        await self.send_command("STATE-SET", {"wath": hardness_map[hardness]})

        _LOGGER.debug(
            "Set water hardness to %s (%s) for %s",
            hardness,
            hardness_map[hardness],
            self._log_serial,
        )

    async def set_robot_power(
        self, power_level: str, model_type: str = "generic"
    ) -> None:
        """Set robot vacuum power level.

        Args:
            power_level: Power level value (model-specific)
            model_type: Robot model type ("360eye", "heurist", "vis_nav", or "generic")
        """
        # Build the robot command data structure
        command_data = {
            "msg": "STATE-SET",
            "time": self._get_command_timestamp(),
            "data": {
                "fPwr": int(power_level) if model_type != "360eye" else power_level
            },
        }

        await self._send_robot_command(command_data)

        _LOGGER.debug(
            "Set %s robot power to %s for %s",
            model_type,
            power_level,
            self._log_serial,
        )


class _PreferredConnectionCandidate(DysonDevice):
    """Isolate a preferred MQTT handshake from the active fallback client."""

    def __init__(self, owner: DysonDevice) -> None:
        super().__init__(
            owner.hass,
            owner.serial_number,
            owner.host,
            owner.credential,
            owner.mqtt_prefix,
            owner.capabilities,
            owner.connection_type,
            owner.cloud_host,
            owner.cloud_credential,
            owner.device_category,
            owner._mqtt_client_id,
        )
        self._owner = owner
        self._promotion_lock = owner._connection_callback_lock
        self.promoted = False

    def promote(self) -> mqtt.Client | None:
        """Transfer a live candidate to its owner and return the old client."""
        with self._promotion_lock:
            if (
                not self._connected
                or self._mqtt_client is None
                or not self._owner._connected
                or not self._owner._using_fallback
            ):
                return None
            old_client = self._owner._mqtt_client
            if old_client is None:
                return None
            self._owner._mqtt_client = self._mqtt_client
            self.promoted = True
            self._owner._using_fallback = False
            self._owner._current_connection_type = (
                CONNECTION_STATUS_LOCAL
                if self._owner._preferred_connection_type == "local"
                else CONNECTION_STATUS_CLOUD
            )
            self._owner._end_fallback_episode()
            self._owner._on_connect(self._mqtt_client, None, {}, mqtt.CONNACK_ACCEPTED)
            return old_client

    def _on_connect(
        self, client: mqtt.Client, userdata: Any, flags, rc, properties=None, *args
    ) -> None:
        with self._promotion_lock:
            if self.promoted:
                self._owner._on_connect(client, userdata, flags, rc, properties, *args)
            elif client is self._mqtt_client and rc == mqtt.CONNACK_ACCEPTED:
                self._connected = True

    def _on_disconnect(
        self,
        client: mqtt.Client,
        userdata: Any,
        disconnect_flags_or_rc,
        reason_code=None,
        properties=None,
        *args,
    ) -> None:
        with self._promotion_lock:
            if self.promoted:
                self._owner._on_disconnect(
                    client,
                    userdata,
                    disconnect_flags_or_rc,
                    reason_code,
                    properties,
                    *args,
                )
                return
            if client is not self._mqtt_client:
                return
            self._connected = False
            flags = disconnect_flags_or_rc if reason_code is not None else None
            if flags is not None and hasattr(flags, "is_disconnect_packet_from_server"):
                self._rst_during_handshake = not flags.is_disconnect_packet_from_server

    def _on_message(
        self, client: mqtt.Client, userdata: Any, message: mqtt.MQTTMessage
    ) -> None:
        with self._promotion_lock:
            if self.promoted:
                self._owner._on_message(client, userdata, message)
