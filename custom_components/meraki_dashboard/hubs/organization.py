"""Organization-level hub for managing Meraki organizations."""

from __future__ import annotations

import asyncio
import logging
import math
import threading
from collections import deque
from collections.abc import Callable, Mapping
from datetime import UTC, datetime, timedelta
from typing import TYPE_CHECKING, Any, cast

import meraki.aio
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import ConfigEntryAuthFailed, ConfigEntryNotReady, HomeAssistantError
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.helpers.event import async_track_time_interval
from meraki.exceptions import APIError, AsyncAPIError

from ..const import (
    API_PRIORITY_HIGH,
    API_PRIORITY_LOW,
    API_RATE_LIMIT_MAX_CONCURRENT,
    API_RATE_LIMIT_PER_SECOND,
    API_THROTTLE_WINDOW_MINUTES,
    CONF_BASE_URL,
    CONF_DYNAMIC_DATA_INTERVAL,
    CONF_MT40_OUTLET_CONTROL,
    DEFAULT_BASE_URL,
    DEVICE_TYPE_SCAN_INTERVALS,
    DOMAIN,
    DYNAMIC_DATA_REFRESH_INTERVAL,
    MIN_SCAN_INTERVAL,
    ORG_SENSOR_ASSURANCE_ACTIVE,
    SEMI_STATIC_DATA_REFRESH_INTERVAL,
    SENSOR_TYPE_MT,
    SIGNAL_ASSURANCE_ALERTS_UPDATED,
    USER_AGENT,
)
from ..data.transformers import transformer_registry
from ..exceptions import APIError as IntegrationAPIError
from ..exceptions import MerakiApiError
from ..types import (
    AssuranceAlertsData,
    MerakiApiClient,
    MerakiDeviceData,
    NetworkData,
)
from ..utils import cache_api_response, get_cached_api_response
from ..utils.device_info import device_matches_type
from ..utils.error_handling import RAISE_ON_ERROR, handle_api_errors
from ..utils.rate_limiter import MerakiRateLimiter
from ..utils.retry import with_standard_retries

if TYPE_CHECKING:
    from ..types import GatewayConnectionData, MTDeviceData
    from .network import MerakiNetworkHub

_LOGGER = logging.getLogger(__name__)

# Bounded, cancellable 429 retry: one retry, honouring a *capped* Retry-After so
# a hostile/huge header can't stall the coordinator (see Task C2).
_MAX_429_RETRIES = 1
_RETRY_AFTER_CAP_SECONDS = 30

# Share overlapping rediscovery misses without outliving the 30-second hub guard.
_SENSOR_INVENTORY_CACHE_TTL = 15
# Signal strength and last seen are diagnostics, not live sensor readings.
_GATEWAY_CONNECTIONS_CACHE_TTL = 600

# Thread-safe cache for logging configuration
_LOGGING_LOCK = threading.Lock()
_LOGGING_CONFIGURED_FOR_LEVELS: dict[int, bool] = {}


def _configure_third_party_logging() -> None:
    """Configure third-party library logging based on our component's logging level.

    This function adjusts the logging level for the Meraki library to match
    our component's logging configuration. Thread-safe and level-aware.
    """
    # Get our component's logger level
    component_logger = logging.getLogger("custom_components.meraki_dashboard")
    component_level = component_logger.getEffectiveLevel()

    with _LOGGING_LOCK:
        # Check if we've already configured for this level
        if _LOGGING_CONFIGURED_FOR_LEVELS.get(component_level, False):
            return

        # Configure third-party library logging to prevent spam
        third_party_loggers = [
            "meraki",
            "urllib3",
            "urllib3.connectionpool",
            "requests",
            "requests.packages.urllib3",
            "requests.packages.urllib3.connectionpool",
            "httpcore",
            "httpx",
        ]

        for logger_name in third_party_loggers:
            logger = logging.getLogger(logger_name)
            # Only configure if not already set explicitly
            if logger.level == logging.NOTSET:
                # Set based on our component level
                if component_level <= logging.DEBUG:
                    logger.setLevel(logging.INFO)  # Meraki DEBUG is very verbose
                else:
                    logger.setLevel(logging.ERROR)  # Suppress most third-party logs
                # Prevent propagation when not in debug mode
                logger.propagate = component_level <= logging.DEBUG

        _LOGGING_CONFIGURED_FOR_LEVELS[component_level] = True


def _observe_poll_failure(task: asyncio.Task[Any]) -> None:
    """Retrieve any failure even if all shielded waiters were cancelled."""
    if not task.cancelled():
        task.exception()


def _parse_api_time(value: Any) -> datetime | None:
    """Parse an ISO 8601 API timestamp, or return None."""
    if not isinstance(value, str):
        return None
    try:
        return datetime.fromisoformat(value)
    except ValueError:
        return None


class MerakiOrganizationHub:
    """Organization-level hub for managing metadata and shared resources.

    This hub handles organization-level information and shared resources
    that don't belong to specific networks or device types. It serves as
    the central coordinator for all network hubs within an organization.

    Attributes:
        hass: Home Assistant instance
        organization_id: Meraki organization ID
        organization_name: Human-readable organization name
        dashboard: Meraki Dashboard API client
        networks: List of networks in the organization
        network_hubs: Dictionary of network hubs by hub ID
        total_api_calls: Total number of API calls made
        failed_api_calls: Number of failed API calls
        last_api_call_error: Last API error message
    """

    def __init__(
        self,
        hass: HomeAssistant,
        api_key: str,
        organization_id: str,
        config_entry: ConfigEntry,
    ) -> None:
        """Initialize the organization hub.

        Args:
            hass: Home Assistant instance
            api_key: Meraki Dashboard API key
            organization_id: Organization ID to monitor
            config_entry: Configuration entry for this integration
        """
        self.hass = hass
        self._api_key = api_key
        self._base_url = config_entry.data.get(CONF_BASE_URL, DEFAULT_BASE_URL)
        self.organization_id = organization_id
        self.config_entry = config_entry
        self.dashboard: MerakiApiClient | None = None
        self._dashboard_context: Any | None = None

        # Organization metadata
        self.organization_name: str | None = None
        self.networks: list[NetworkData] = []

        # Hub diagnostic metrics with performance tracking
        self.last_api_call_error: str | None = None
        self.total_api_calls = 0
        self.failed_api_calls = 0
        self._api_call_durations: deque[float] = deque(maxlen=100)
        self._last_setup_time: datetime | None = None

        # Shared rate limiter for Meraki API calls. budget_fraction defaults to
        # 0.8, deliberately leaving ~20% headroom under the org's per-second
        # ceiling so bursts don't trip Meraki's 429.
        self._rate_limiter = MerakiRateLimiter(
            max_calls_per_second=API_RATE_LIMIT_PER_SECOND,
            max_concurrent=API_RATE_LIMIT_MAX_CONCURRENT,
            throttle_window_minutes=API_THROTTLE_WINDOW_MINUTES,
        )
        self._initial_refresh_task: asyncio.Task | None = None

        # Network hub coordinators poll independently, so overlapping misses
        # share one task per endpoint. Cache lifetimes start at request time so
        # slow readings fetches do not skip the next 30-second poll.
        self._sensor_readings_cache_ttl: float = float(
            max(MIN_SCAN_INTERVAL, DEVICE_TYPE_SCAN_INTERVALS.get(SENSOR_TYPE_MT, 30))
        )
        self._sensor_readings_cache: tuple[float, dict[str, MTDeviceData]] | None = None
        self._gateway_connections_cache: tuple[float, dict[str, GatewayConnectionData]] | None = (
            None
        )
        self._sensor_readings_task: asyncio.Task[dict[str, MTDeviceData]] | None = None
        self._gateway_connections_task: asyncio.Task[dict[str, GatewayConnectionData]] | None = None

        # Network hubs managed by this organization hub
        self._sensor_inventory_lock = asyncio.Lock()
        self._last_inventory_discovery_time: datetime | None = None
        self._unloading = False
        self.network_hubs: dict[str, MerakiNetworkHub] = {}

        # Assurance polling state
        self.assurance_alerts = AssuranceAlertsData()
        self._assurance_refresh_task: asyncio.Task[None] | None = None
        self._dynamic_data_unsub: Callable[[], None] | None = None

    @property
    def average_api_call_duration(self) -> float:
        """Get the average API call duration in seconds."""
        if not self._api_call_durations:
            return 0.0
        return sum(self._api_call_durations) / len(self._api_call_durations)

    @property
    def api_calls_per_minute(self) -> int:
        """Return the number of API calls in the last minute."""
        return self._rate_limiter.calls_last_minute()

    @property
    def api_throttle_events_last_hour(self) -> int:
        """Return throttle events in the configured window."""
        return self._rate_limiter.throttle_events_last_window()

    @property
    def api_throttle_events_total(self) -> int:
        """Return total throttle events since startup."""
        return self._rate_limiter.total_throttle_events

    @property
    def api_throttle_wait_seconds_total(self) -> float:
        """Return total wait time from throttling."""
        return self._rate_limiter.throttle_wait_seconds_total

    @property
    def api_throttle_last_wait(self) -> float:
        """Return the most recent throttle wait duration."""
        return self._rate_limiter.last_throttle_wait_seconds

    @property
    def api_rate_limit_queue_depth(self) -> int:
        """Return current rate limit queue depth."""
        return self._rate_limiter.queue_depth

    @property
    def api_throttle_window_minutes(self) -> int:
        """Return the throttle window length in minutes."""
        return API_THROTTLE_WINDOW_MINUTES

    @property
    def base_url(self) -> str:
        """Get the base URL for the Meraki API."""
        return self._base_url

    def _track_api_call_duration(self, duration: float) -> None:
        """Track API call duration for performance monitoring."""
        self._api_call_durations.append(duration)

    def _cache_now(self) -> float:
        """Monotonic clock used for the org-wide MT poll caches.

        Separated from ``async_api_call``'s duration timing so the cache TTL is
        driven by a single, easily-stubbed source in tests.
        """
        return self.hass.loop.time()

    @staticmethod
    def _extract_status(err: Exception) -> int | None:
        """Best-effort HTTP status extraction from a Meraki SDK error."""
        for attr in ("status", "status_code", "statusCode"):
            value = getattr(err, attr, None)
            if isinstance(value, int):
                return value
        return None

    @staticmethod
    def _extract_retry_after(err: Exception, cap_seconds: float) -> float:
        """Parse a capped Retry-After wait from a 429 error's response headers."""
        response = getattr(err, "response", None)
        headers = getattr(response, "headers", None)
        retry_after: float | None = None
        if isinstance(headers, Mapping):
            raw = headers.get("Retry-After") or headers.get("retry-after")
            if raw is not None:
                try:
                    retry_after = float(raw)
                except (ValueError, TypeError):
                    retry_after = None
        if retry_after is None or math.isnan(retry_after) or retry_after < 0:
            retry_after = float(cap_seconds)
        # Cap so a hostile/huge header can never stall the coordinator.
        return min(retry_after, float(cap_seconds))

    async def _api_call_with_retry(
        self,
        api_call: Callable[..., Any],
        *args: Any,
        max_retries: int = _MAX_429_RETRIES,
        cap_seconds: float = _RETRY_AFTER_CAP_SECONDS,
        **kwargs: Any,
    ) -> Any:
        """Invoke an API call with ONE bounded, cancellable 429 retry.

        The Meraki SDK client is built with ``wait_on_rate_limit=False`` and
        ``retry_4xx_error=False`` so it never blocks internally; we own the
        retry here. Non-429 errors propagate immediately. The ``asyncio.sleep``
        is cancellable, so a coordinator shutdown mid-wait unwinds cleanly.
        """
        attempt = 0
        while True:
            try:
                result = api_call(*args, **kwargs)
                if asyncio.iscoroutine(result):
                    result = await result
                return result
            except (APIError, AsyncAPIError) as err:
                status = self._extract_status(err)
                if status != 429 or attempt >= max_retries:
                    raise
                wait_seconds = self._extract_retry_after(err, cap_seconds)
                _LOGGER.debug(
                    "429 from Meraki API; retrying once after %.1fs (attempt %d/%d)",
                    wait_seconds,
                    attempt + 1,
                    max_retries,
                )
                await asyncio.sleep(wait_seconds)
                attempt += 1

    async def async_api_call(
        self,
        api_call: Callable[..., Any],
        *args: Any,
        priority: int,
        **kwargs: Any,
    ) -> Any:
        """Execute an API call via the shared rate limiter + bounded 429 retry."""
        start_time = self.hass.loop.time()

        async def _invoke() -> Any:
            return await self._api_call_with_retry(api_call, *args, **kwargs)

        try:
            result = await self._rate_limiter.submit(_invoke, priority=priority)
            self.total_api_calls += 1
            duration = self.hass.loop.time() - start_time
            self._track_api_call_duration(duration)
            return result
        except Exception as err:
            self.failed_api_calls += 1
            self.last_api_call_error = str(err)
            raise

    async def async_set_outlet_power(self, serial: str, *, enabled: bool) -> None:
        """Send one sensor command and check its outcome without replaying the write."""
        if self.config_entry.options.get(CONF_MT40_OUTLET_CONTROL) is not True:
            raise HomeAssistantError("MT40 outlet control is disabled")
        if self.dashboard is None:
            raise HomeAssistantError("Meraki Dashboard is unavailable")

        sensor = self.dashboard.sensor
        operation = "enableDownstreamPower" if enabled else "disableDownstreamPower"
        try:
            result = await self.async_api_call(
                sensor.createDeviceSensorCommand, serial, operation, priority=API_PRIORITY_HIGH
            )
            # A queued command can still fail at the device. Poll only its status.
            for attempt in range(6):
                if not isinstance(result, dict) or result.get("errors"):
                    break
                status = result.get("status")
                if status == "completed":
                    return
                command_id = result.get("commandId")
                if status not in ("pending", "in_progress") or not command_id:
                    break
                if attempt == 5:
                    raise HomeAssistantError(
                        "MT40 command still pending. Check the outlet before retrying."
                    )
                await asyncio.sleep(1)
                result = await self.async_api_call(
                    sensor.getDeviceSensorCommand, serial, command_id, priority=API_PRIORITY_HIGH
                )
        except HomeAssistantError:
            raise
        except Exception:  # noqa: BLE001 - Do not expose Dashboard response details to users.
            raise HomeAssistantError(
                "MT40 command could not be confirmed. Check API write access and outlet state."
            ) from None
        raise HomeAssistantError(
            "MT40 command failed. Check the hardware lockout and API write access."
        )

    def invalidate_sensor_readings_cache(self) -> None:
        """Clear readings and gateway diagnostics before polling newly discovered devices."""
        self._sensor_readings_cache = None
        self._gateway_connections_cache = None

    async def async_get_all_sensor_readings(self) -> dict[str, MTDeviceData]:
        """Fetch latest MT readings for the WHOLE org in one call (no serials filter).

        Fixes SCALE-13: one org-wide
        ``getOrganizationSensorReadingsLatest(org_id, total_pages="all",
        perPage=1000)`` call, returning ``{serial: reading}`` for every sensor
        serial in the org (callers filter to their devices client-side). Result
        is served from a short-TTL cache so N per-hub coordinators coalesce to
        one API call.
        """
        if self.dashboard is None:
            return {}

        now = self._cache_now()
        if self._sensor_readings_cache is not None:
            fetched_at, cached = self._sensor_readings_cache
            if now - fetched_at < self._sensor_readings_cache_ttl:
                return cached

        task = self._sensor_readings_task
        if task is None or task.done():
            task = self.hass.async_create_task(
                self._async_fetch_sensor_readings(self.dashboard, now)
            )
            task.add_done_callback(_observe_poll_failure)
            self._sensor_readings_task = task
        return await asyncio.shield(task)

    async def _async_fetch_sensor_readings(
        self, dashboard: MerakiApiClient, requested_at: float
    ) -> dict[str, MTDeviceData]:
        """Fetch and cache readings on behalf of all waiting hubs."""
        readings = await self.async_api_call(
            dashboard.sensor.getOrganizationSensorReadingsLatest,
            self.organization_id,
            priority=API_PRIORITY_HIGH,
            total_pages="all",
            perPage=1000,
        )
        # Guard the SDK's exhausted-retry error dict ({"errors": [...]}). Raising
        # here (rather than returning {}) keeps prior entity state instead of
        # fabricating "no data" (see Task C2/#437/#429).
        if not isinstance(readings, list):
            raise MerakiApiError(f"Unexpected sensor readings response: {type(readings)!r}")

        self.last_api_call_error = None
        result: dict[str, MTDeviceData] = {
            r["serial"]: cast("MTDeviceData", r)
            for r in readings
            if isinstance(r, dict) and r.get("serial")
        }
        self._sensor_readings_cache = (requested_at, result)
        return result

    async def async_get_all_gateway_connections(
        self,
    ) -> dict[str, GatewayConnectionData]:
        """Fetch per-sensor gateway connectivity (RSSI + last-seen) for the org.

        One org-wide ``getOrganizationSensorGatewaysConnectionsLatest(org_id,
        total_pages="all")`` call, returning
        ``{serial: {"rssi": int | None, "last_connected_at": str | None}}``.
        A sensor heard by several gateways uses its most recently reported row.
        Successful results are cached for ten minutes.
        """
        if self.dashboard is None:
            return {}

        now = self._cache_now()
        if self._gateway_connections_cache is not None:
            fetched_at, cached = self._gateway_connections_cache
            if now - fetched_at < _GATEWAY_CONNECTIONS_CACHE_TTL:
                return cached

        task = self._gateway_connections_task
        if task is None or task.done():
            task = self.hass.async_create_task(
                self._async_fetch_gateway_connections(self.dashboard, now)
            )
            task.add_done_callback(_observe_poll_failure)
            self._gateway_connections_task = task
        return await asyncio.shield(task)

    async def _async_fetch_gateway_connections(
        self, dashboard: MerakiApiClient, requested_at: float
    ) -> dict[str, GatewayConnectionData]:
        """Fetch and cache gateway connections on behalf of all waiting hubs."""
        rows = await self.async_api_call(
            dashboard.sensor.getOrganizationSensorGatewaysConnectionsLatest,
            self.organization_id,
            priority=API_PRIORITY_LOW,
            total_pages="all",
        )
        # Unlike readings/latest (bare list), the gateways/connections/latest
        # endpoint returns the newer paginated envelope
        # ``{"items": [...], "meta": {...}}``. The SDK's legacy paginator returns
        # that dict verbatim, so unwrap ``items`` before validating. A dict WITHOUT
        # ``items`` is the SDK's exhausted-retry error shape ({"errors": [...]}) —
        # that must still raise so prior entity state is kept (never fabricate 0).
        if isinstance(rows, dict) and "items" in rows:
            rows = rows["items"]
        if not isinstance(rows, list):
            raise MerakiApiError(f"Unexpected gateway connections response: {type(rows)!r}")

        self.last_api_call_error = None
        result: dict[str, GatewayConnectionData] = {}
        latest_report: dict[str, datetime | None] = {}
        for row in rows:
            if not isinstance(row, dict):
                continue
            # Shape (getOrganizationSensorGatewaysConnectionsLatest):
            # {"sensor": {"serial": ...}, "gateway": {"serial": ...},
            #  "network": {...}, "rssi": int, "lastReportedAt": ISO8601,
            #  "lastConnectedAt": ISO8601 (optional)}.
            # The MT serial is nested under ``sensor`` — NOT a top-level key.
            sensor = row.get("sensor")
            serial = sensor.get("serial") if isinstance(sensor, dict) else None
            if not serial:
                continue
            # One row per sensor and gateway pair: keep the most recently
            # reported one. A row without lastReportedAt never replaces one with it.
            reported_at = _parse_api_time(row.get("lastReportedAt"))
            if serial in latest_report:
                previous = latest_report[serial]
                if reported_at is None or (previous is not None and reported_at <= previous):
                    continue
            latest_report[serial] = reported_at
            # RSSI + last-seen sit at the top level of each row. Absent values
            # stay None (never 0). lastConnectedAt is optional in the API, so
            # fall back to the required lastReportedAt (when the pair last
            # reported RSSI).
            result[serial] = {
                "rssi": row.get("rssi"),
                "last_connected_at": row.get("lastConnectedAt") or row.get("lastReportedAt"),
            }
        self._gateway_connections_cache = (requested_at, result)
        return result

    @with_standard_retries("setup")
    @handle_api_errors(
        convert_auth_errors=True,
        convert_connection_errors=True,
        reraise_on=(ConfigEntryAuthFailed,),
    )
    async def async_setup(self) -> bool:
        """Set up the organization hub and create network hubs.

        Returns:
            bool: True if setup successful, False otherwise

        Raises:
            ConfigEntryAuthFailed: If API key is invalid
            ConfigEntryNotReady: If connection fails for other reasons
        """
        setup_start_time = datetime.now(UTC)
        self._unloading = False

        try:
            # Configure third-party logging based on current component logging level
            _configure_third_party_logging()

            # Initialize the Meraki Dashboard API client with proper configuration
            api_start_time = self.hass.loop.time()
            # The organisation hub owns the runtime SDK client and its lifecycle.
            dashboard = meraki.aio.AsyncDashboardAPI(  # noqa: TID251
                self._api_key,
                base_url=self._base_url,
                caller=USER_AGENT,
                log_file_prefix=None,  # Disable file logging
                print_console=False,  # Disable console logging from SDK
                output_log=False,  # Disable SDK output logging
                suppress_logging=True,  # Suppress verbose SDK logging
                maximum_concurrent_requests=API_RATE_LIMIT_MAX_CONCURRENT,
                # We own rate limiting + a single bounded 429 retry ourselves
                # (see _api_call_with_retry), so disable the SDK's blocking
                # wait-and-retry which would stall the event loop unboundedly.
                wait_on_rate_limit=False,
                retry_4xx_error=False,
            )
            self._dashboard_context = dashboard
            enter = getattr(dashboard, "__aenter__", None)
            if enter is not None:
                entered = enter()
                self.dashboard = await entered if asyncio.iscoroutine(entered) else entered
            else:
                self.dashboard = dashboard
            api_duration = self.hass.loop.time() - api_start_time
            self._track_api_call_duration(api_duration)

            # Verify connection and get organization info
            if self.dashboard is not None:
                org_info = await self.async_api_call(
                    self.dashboard.organizations.getOrganization,
                    self.organization_id,
                    priority=API_PRIORITY_HIGH,
                )

                self.organization_name = org_info.get("name")
                _LOGGER.debug("Connected to Meraki organization: %s", self.organization_name)

                # Get all networks for the organization
                self.networks = await self.async_api_call(
                    self.dashboard.organizations.getOrganizationNetworks,
                    self.organization_id,
                    priority=API_PRIORITY_HIGH,
                    total_pages="all",
                )
            else:
                raise ConfigEntryNotReady("Dashboard API not initialized")

            _LOGGER.debug("Found %d networks in organization", len(self.networks))
            self.last_api_call_error = None

            # Assurance polling is optional telemetry, not a setup dependency.
            interval = self.config_entry.options.get(
                CONF_DYNAMIC_DATA_INTERVAL, DYNAMIC_DATA_REFRESH_INTERVAL
            )
            self._dynamic_data_unsub = async_track_time_interval(
                self.hass, self._schedule_assurance_refresh, timedelta(seconds=interval)
            )
            self._schedule_assurance_refresh()

            # Track setup completion time
            self._last_setup_time = datetime.now(UTC)
            setup_duration = (self._last_setup_time - setup_start_time).total_seconds()
            _LOGGER.debug(
                "Organization hub setup completed in %.2f seconds with average API call duration: %.2f seconds",
                setup_duration,
                self.average_api_call_duration,
            )

            return True

        except Exception as err:
            if isinstance(err, (ConfigEntryAuthFailed, ConfigEntryNotReady)):
                raise

            if isinstance(err, (APIError, AsyncAPIError)):
                status = (
                    getattr(err, "status", None)
                    or getattr(err, "status_code", None)
                    or getattr(err, "statusCode", None)
                )
                if status in (401, 403):
                    self.last_api_call_error = str(err)
                    _LOGGER.error(
                        "Authentication failed during organization hub setup: %s",
                        err,
                    )
                    raise ConfigEntryAuthFailed(str(err)) from err

            self.last_api_call_error = str(err)
            _LOGGER.error("Unexpected error during organization hub setup: %s", err, exc_info=err)
            raise ConfigEntryNotReady from err

    @with_standard_retries("discovery")
    @handle_api_errors(default_return=RAISE_ON_ERROR)
    async def async_get_sensor_inventory(
        self, *, refresh: bool = False
    ) -> dict[str, list[MerakiDeviceData]]:
        """Fetch an organisation-wide MT snapshot, grouped by network ID."""
        async with self._sensor_inventory_lock:
            cache_key = f"sensor_inventory_{self.config_entry.entry_id}"
            if not refresh and (cached := get_cached_api_response(cache_key)) is not None:
                return cached
            if self.dashboard is None:
                raise MerakiApiError("Dashboard API not initialized")

            rows = await self.async_api_call(
                self.dashboard.organizations.getOrganizationDevices,
                self.organization_id,
                priority=API_PRIORITY_LOW,
                productTypes=["sensor"],
                perPage=1000,
                total_pages="all",
            )
            if isinstance(rows, dict):
                rows = rows.get("items")
            if not isinstance(rows, list):
                raise MerakiApiError("Unexpected sensor inventory response")

            devices_by_network: dict[str, list[MerakiDeviceData]] = {}
            for device in rows:
                if not isinstance(device, dict) or not device_matches_type(device, SENSOR_TYPE_MT):
                    continue
                network_id = device.get("networkId")
                if isinstance(network_id, str) and network_id:
                    devices_by_network.setdefault(network_id, []).append(
                        cast("MerakiDeviceData", device)
                    )
            cache_api_response(cache_key, devices_by_network, ttl=_SENSOR_INVENTORY_CACHE_TTL)
            self._last_inventory_discovery_time = datetime.now(UTC)
            return devices_by_network

    def should_discover_inventory(self) -> bool:
        """Return True when the discovery throttle permits a fresh org-wide inventory fetch."""
        from .network import MIN_DISCOVERY_INTERVAL_SECONDS

        if self._sensor_inventory_lock.locked():
            return False
        if self._last_inventory_discovery_time is None:
            return True
        elapsed = (datetime.now(UTC) - self._last_inventory_discovery_time).total_seconds()
        return elapsed >= MIN_DISCOVERY_INTERVAL_SECONDS

    def has_untracked_mt_networks(self, network_hubs: Mapping[str, Any]) -> bool:
        """Return True if any organization network does not yet have an MT hub."""
        enabled_device_types = self.config_entry.options.get(
            "enabled_device_types", [SENSOR_TYPE_MT]
        )
        if SENSOR_TYPE_MT not in enabled_device_types:
            return False
        return any(
            f"{network['id']}_{SENSOR_TYPE_MT}" not in network_hubs for network in self.networks
        )

    async def async_create_network_hubs(
        self,
        *,
        refresh: bool = True,
        devices_by_network: dict[str, list[MerakiDeviceData]] | None = None,
    ) -> dict[str, MerakiNetworkHub]:
        """Create network hubs for each network with MT devices not yet tracked.

        Returns:
            dict: Dictionary mapping hub IDs to MerakiNetworkHub instances
        """
        from .network import MerakiNetworkHub

        if self._unloading:
            return self.network_hubs

        if not self.networks:
            _LOGGER.warning("No networks found in organization")
            return self.network_hubs

        enabled_device_types = self.config_entry.options.get(
            "enabled_device_types", [SENSOR_TYPE_MT]
        )
        if SENSOR_TYPE_MT not in enabled_device_types:
            return self.network_hubs

        if devices_by_network is None:
            try:
                devices_by_network = await self.async_get_sensor_inventory(refresh=refresh)
            except (ConfigEntryAuthFailed, ConfigEntryNotReady):
                raise
            except Exception as err:
                raise ConfigEntryNotReady("Unable to fetch Meraki sensor inventory") from err

        if self._unloading:
            return self.network_hubs

        created_count = 0
        domain_hubs: dict[str, MerakiNetworkHub] | None = None
        entry_data = self.hass.data.get(DOMAIN, {}).get(self.config_entry.entry_id)
        if (
            isinstance(entry_data, dict)
            and entry_data.get("unloading") is not True
            and entry_data.get("organization_hub", self) is self
            and isinstance(entry_data.get("network_hubs"), dict)
        ):
            domain_hubs = entry_data["network_hubs"]

        for network in self.networks:
            if self._unloading:
                break
            network_id = network["id"]
            network_name = network["name"]
            hub_id = f"{network_id}_{SENSOR_TYPE_MT}"
            if hub_id in self.network_hubs:
                continue

            devices = devices_by_network.get(network_id)
            if not devices:
                continue

            hub = MerakiNetworkHub(
                self, network_id, network_name, SENSOR_TYPE_MT, self.config_entry
            )
            if await hub.async_setup(initial_devices=devices):
                if self._unloading:
                    await hub.async_unload()
                    break
                self.network_hubs[hub_id] = hub
                if domain_hubs is not None:
                    domain_hubs[hub_id] = hub
                created_count += 1
                _LOGGER.debug(
                    "Created network hub %s with %d devices", hub.hub_name, len(hub.devices)
                )
            else:
                _LOGGER.warning("Failed to set up network hub for %s MT devices", network_name)

        _LOGGER.debug(
            "Created %d network hubs across %d networks (total: %d)",
            created_count,
            len(self.networks),
            len(self.network_hubs),
        )

        return self.network_hubs

    @callback
    def _schedule_assurance_refresh(self, _now: datetime | None = None) -> None:
        """Start a refresh unless the previous tick is still running."""
        if self._assurance_refresh_task is None or self._assurance_refresh_task.done():
            self._assurance_refresh_task = self.hass.async_create_task(
                self.async_refresh_assurance_alerts()
            )

    @handle_api_errors(convert_auth_errors=False, convert_connection_errors=False)
    @with_standard_retries()
    async def _async_fetch_assurance_rows(
        self, method: Callable[..., Any], **kwargs: Any
    ) -> list[Any] | None:
        """Read one optional Assurance endpoint, accepting both SDK shapes."""
        response = await self.async_api_call(
            method, self.organization_id, priority=API_PRIORITY_LOW, **kwargs
        )
        rows = response.get("items") if isinstance(response, dict) else response
        return rows if isinstance(rows, list) else None

    async def async_refresh_assurance_alerts(self) -> None:
        """Refresh organisation alert entities independently of MT polling."""
        if self.dashboard is None:
            return

        async def fetch_optional(method: Callable[..., Any], **kwargs: Any) -> list[Any] | None:
            try:
                return await self._async_fetch_assurance_rows(method, **kwargs)
            except IntegrationAPIError as err:
                _LOGGER.debug("Assurance read unavailable (%s)", type(err).__name__)
                return None

        api = self.dashboard.organizations
        cache_key = f"assurance_taxonomy_{self.config_entry.entry_id}"
        taxonomy = get_cached_api_response(cache_key)
        if taxonomy is None:
            taxonomy = await fetch_optional(api.getOrganizationAssuranceAlertsTaxonomyTypes)
            if taxonomy is not None:
                cache_api_response(cache_key, taxonomy, ttl=SEMI_STATIC_DATA_REFRESH_INTERVAL)

        active, resolved = await asyncio.gather(
            fetch_optional(
                api.getOrganizationAssuranceAlerts,
                active=True,
                resolved=False,
                dismissed=False,
                sortBy="startedAt",
                sortOrder="descending",
                perPage=300,
                total_pages="all",
            ),
            fetch_optional(
                api.getOrganizationAssuranceAlertsOverviewByType,
                active=False,
                resolved=True,
                perPage=1000,
                total_pages="all",
            ),
        )
        # No tsStart: that may exclude alerts that started before the window
        # but resolved inside it. Compare the latest resolution locally.
        data = transformer_registry.transform_device_data(
            "organization",
            {
                "type": ORG_SENSOR_ASSURANCE_ACTIVE,
                "taxonomy": taxonomy,
                "active": active,
                "resolved": resolved,
                "now": datetime.now(UTC),
            },
        ).get(ORG_SENSOR_ASSURANCE_ACTIVE)
        self.assurance_alerts = (
            data if isinstance(data, AssuranceAlertsData) else AssuranceAlertsData()
        )
        async_dispatcher_send(
            self.hass, f"{SIGNAL_ASSURANCE_ALERTS_UPDATED}_{self.config_entry.entry_id}"
        )

    async def async_unload(self) -> None:
        """Unload the organization hub and clean up resources."""
        _LOGGER.debug("Unloading organization hub")
        self._unloading = True

        # Cancel assurance polling
        if self._dynamic_data_unsub:
            self._dynamic_data_unsub()
            self._dynamic_data_unsub = None

        if self._assurance_refresh_task is not None:
            if not self._assurance_refresh_task.done():
                self._assurance_refresh_task.cancel()
                await asyncio.gather(self._assurance_refresh_task, return_exceptions=True)
            self._assurance_refresh_task = None

        # Unload all network hubs
        for hub in list(self.network_hubs.values()):
            await hub.async_unload()

        self.network_hubs.clear()

        if self._initial_refresh_task and not self._initial_refresh_task.done():
            self._initial_refresh_task.cancel()
            await asyncio.gather(self._initial_refresh_task, return_exceptions=True)
        self._initial_refresh_task = None

        # Shared polls can outlive a cancelled coordinator refresh.
        pending_polls = [
            task
            for task in (self._sensor_readings_task, self._gateway_connections_task)
            if task is not None and not task.done()
        ]
        for task in pending_polls:
            task.cancel()
        if pending_polls:
            await asyncio.gather(*pending_polls, return_exceptions=True)
        self._sensor_readings_task = None
        self._gateway_connections_task = None
        self.invalidate_sensor_readings_cache()

        # Stop rate limiter workers
        await self._rate_limiter.stop()

        # Close the dashboard session if supported
        if self._dashboard_context is not None:
            exit_method = getattr(self._dashboard_context, "__aexit__", None)
            if exit_method is not None:
                result = exit_method(None, None, None)
                if asyncio.iscoroutine(result):
                    await result
            else:
                close_method = getattr(self._dashboard_context, "close", None)
                if close_method is not None:
                    result = close_method()
                    if asyncio.iscoroutine(result):
                        await result

        self.dashboard = None
        self._dashboard_context = None
        _LOGGER.debug("Organization hub unloaded successfully")
