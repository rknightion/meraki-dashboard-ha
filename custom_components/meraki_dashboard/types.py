"""Type definitions for Meraki Dashboard integration."""
# ruff: noqa: N802, N803

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, ParamSpec, Protocol, TypedDict, TypeVar

P = ParamSpec("P")
R_co = TypeVar("R_co", covariant=True)


class NamedCallable(Protocol[P, R_co]):
    """Callable with the function name used by logging decorators."""

    @property
    def __name__(self) -> str:
        """Return the function name."""
        ...

    def __call__(self, *args: P.args, **kwargs: P.kwargs) -> R_co:
        """Call the wrapped function."""
        ...


# Device and API Response Types
class MerakiDeviceData(TypedDict, total=False):
    """Type definition for Meraki device data."""

    serial: str
    name: str
    model: str
    networkId: str
    network_id: str
    network_name: str
    mac: str | None
    lat: str | int | float | None
    lng: str | int | float | None
    address: str | None
    notes: str | None
    tags: str | list[str] | None
    lanIp: str | None
    configurationUpdatedAt: str | None
    firmware: str | None
    url: str | None


# Sensor metric value types
class TemperatureReading(TypedDict):
    """Temperature sensor reading."""

    celsius: float
    fahrenheit: float | None


class HumidityReading(TypedDict):
    """Humidity sensor reading."""

    relativePercentage: float


class ConcentrationReading(TypedDict):
    """Concentration-based sensor reading (CO2, PM2.5, TVOC)."""

    concentration: float


class BatteryReading(TypedDict):
    """Battery sensor reading."""

    percentage: float


class PowerReading(TypedDict):
    """Power sensor reading."""

    value: float
    unit: str  # "W", "kW", "mW"
    draw: float | None  # Alternative field


class ElectricalReading(TypedDict):
    """Electrical measurement reading (voltage, current, etc)."""

    value: float
    unit: str | None


class NoiseReading(TypedDict, total=False):
    """Noise sensor reading with multiple possible formats."""

    ambient: float | None
    concentration: float | None
    level: float | dict[str, float] | None


class AirQualityReading(TypedDict):
    """Indoor air quality reading."""

    score: int


class BinarySensorReading(TypedDict):
    """Binary sensor reading (door, water, button)."""

    open: bool
    detected: bool | None
    pressed: bool | None


class SensorReading(TypedDict, total=False):
    """Type definition for sensor readings."""

    ts: str
    metric: str
    value: float | None
    temperature: TemperatureReading | None
    humidity: HumidityReading | None
    co2: ConcentrationReading | None
    battery: BatteryReading | None
    realPower: PowerReading | None
    apparentPower: PowerReading | None
    voltage: ElectricalReading | None
    current: ElectricalReading | None
    frequency: ElectricalReading | None
    powerFactor: ElectricalReading | None
    pm25: ConcentrationReading | None
    tvoc: ConcentrationReading | None
    noise: NoiseReading | float | None
    indoorAirQuality: AirQualityReading | None
    button: BinarySensorReading | None
    door: BinarySensorReading | None
    water: BinarySensorReading | None
    remoteLockoutSwitch: BinarySensorReading | None
    downstreamPower: BinarySensorReading | None


class MTAlertThreshold(TypedDict):
    """A profile limit with the field used to interpret its value."""

    field: str
    value: float | bool | str
    direction: str | None


class MTAlertProfileData(TypedDict):
    """Thresholds for reported metrics and the result of comparing current readings."""

    thresholds: dict[str, list[MTAlertThreshold] | None]
    threshold_exceeded: bool | None


class MTDeviceData(TypedDict, total=False):
    """Type definition for MT device sensor data."""

    serial: str
    readings: list[SensorReading]
    alert_profile: MTAlertProfileData


class NetworkData(TypedDict, total=False):
    """Type definition for network data."""

    id: str
    organizationId: str
    name: str
    productTypes: list[str]
    timeZone: str
    tags: list[str] | None
    enrollmentString: str | None
    url: str | None
    notes: str | None


class AssuranceAlertSummary(TypedDict):
    """Small recorder-safe projection of an active alert."""

    type: str
    category: str
    severity: str
    started_at: str


@dataclass(frozen=True, slots=True)
class AssuranceAlertsData:
    """Latest organisation alert counts, timing and bounded recent alerts."""

    values: dict[str, int | float] = field(default_factory=dict)
    recent_alerts: tuple[AssuranceAlertSummary, ...] = ()


class OrganizationData(TypedDict, total=False):
    """Type definition for organization data."""

    id: str
    name: str
    url: str | None
    api: dict[str, Any] | None
    licensing: dict[str, Any] | None
    cloud: dict[str, Any] | None


class DeviceStatus(TypedDict, total=False):
    """Type definition for device status."""

    serial: str
    name: str
    status: str
    lastReportedAt: str | None
    productType: str
    model: str
    networkId: str
    publicIp: str | None
    mac: str | None
    lanIp: str | None
    gateway: str | None
    ipType: str | None
    primaryDns: str | None
    secondaryDns: str | None
    usingCellularFailover: bool | None


class LicenseInfo(TypedDict, total=False):
    """Type definition for license information."""

    id: str
    licenseType: str
    licenseKey: str
    orderNumber: str | None
    deviceSerial: str | None
    networkId: str | None
    state: str
    seatCount: int | None
    totalDurationInDays: int | None
    durationInDays: int | None
    permanentlyQueuedLicenses: list[dict[str, Any]] | None
    claimDate: str | None
    activationDate: str | None


class UplinkStatus(TypedDict, total=False):
    """Type definition for uplink status."""

    networkId: str
    serial: str
    model: str
    lastReportedAt: str
    uplinks: list[dict[str, Any]]


class GatewayConnectionData(TypedDict):
    """Type definition for MT gateway connection data (RSSI + last-seen)."""

    rssi: int | None
    last_connected_at: str | None


# Coordinator Data Types - Device-specific structures
class MTCoordinatorData(TypedDict):
    """Coordinator data structure for MT (Environmental) devices.

    Structure: {device_serial: device_data}
    """

    # Dynamic keys - each key is a device serial number
    # Value is the device's sensor data
    __root__: dict[DeviceSerial, MTDeviceData]


class OrganizationCoordinatorData(TypedDict, total=False):
    """Coordinator data structure for organization-level data."""

    device_statuses: list[DeviceStatus]
    license_inventory: list[LicenseInfo]
    uplink_status: list[UplinkStatus]
    alerts: list[dict[str, Any]]
    api_usage: dict[str, Any]
    networks: list[NetworkData]
    organization_data: dict[str, Any]


# Type aliases for clarity
DeviceSerial = str

# Union type for all coordinator data types
CoordinatorData = (
    dict[DeviceSerial, MTDeviceData]  # MT devices use serial as key
    | OrganizationCoordinatorData
    | dict[str, Any]  # Fallback for legacy code
)


# Protocol Types for API interfaces
class MerakiApiClient(Protocol):
    """Protocol for Meraki API client."""

    _session: Any

    @property
    def organizations(self) -> Any:
        """Get organizations API endpoints."""
        ...

    @property
    def networks(self) -> Any:
        """Get networks API endpoints."""
        ...

    @property
    def devices(self) -> Any:
        """Get devices API endpoints."""
        ...

    @property
    def sensor(self) -> Any:
        """Get sensor API endpoints."""
        ...


class OrganizationApi(Protocol):
    """Protocol for organization API endpoints."""

    async def getOrganizationDevices(self, organizationId: str, **kwargs) -> list[MerakiDeviceData]:
        """Get organization devices."""
        ...

    async def getOrganizationDevicesAvailabilities(
        self, organizationId: str, **kwargs
    ) -> list[DeviceStatus]:
        """Get organization device availabilities."""
        ...

    async def getOrganizationDevicesStatusesOverview(
        self, organizationId: str, **kwargs
    ) -> dict[str, Any]:
        """Get organization device statuses overview."""
        ...

    async def getOrganizationLicensesOverview(
        self, organizationId: str, **kwargs
    ) -> dict[str, Any]:
        """Get organization licenses overview."""
        ...

    async def getOrganizationSensorReadingsLatest(
        self, organizationId: str, **kwargs
    ) -> dict[str, list[MTDeviceData]]:
        """Get latest sensor readings."""
        ...

    async def getOrganizationDevicesUplinksAddressesByDevice(
        self, organizationId: str, **kwargs
    ) -> list[UplinkStatus]:
        """Get uplink addresses by device."""
        ...


class SensorApi(Protocol):
    """Protocol for sensor API endpoints."""

    async def getDeviceSensorReadingsLatest(self, serial: str) -> list[SensorReading]:
        """Get latest sensor readings for device."""
        ...


# Hub and Coordinator Interface Types
class NetworkHubProtocol(Protocol):
    """Protocol for network hub interface."""

    network_id: str
    network_name: str
    device_type: str
    devices: list[MerakiDeviceData]

    async def async_get_sensor_data(self) -> dict[str, MTDeviceData]:
        """Get MT sensor data for this network hub."""
        ...


class OrganizationHubProtocol(Protocol):
    """Protocol for organization hub interface."""

    organization_id: str
    organization_name: str
    device_statuses: list[DeviceStatus]
    license_data: dict[str, Any]

    async def async_update_organization_data(self) -> dict[str, Any]:
        """Update organization data."""
        ...


# Configuration Types
class HubConfiguration(TypedDict, total=False):
    """Type definition for hub configuration."""

    scan_interval: int
    discovery_interval: int
    auto_discovery: bool


class IntegrationConfig(TypedDict, total=False):
    """Type definition for integration configuration."""

    api_key: str
    organization_id: str
    base_url: str
    scan_intervals: dict[str, int]
    discovery_intervals: dict[str, int]
    hub_configs: dict[str, HubConfiguration]
    auto_discovery: bool


# Error and Response Types
class ApiErrorResponse(TypedDict, total=False):
    """Type definition for API error responses."""

    errors: list[str]
    message: str | None
    status: int | None


# Union types for common use cases
DeviceDataUnion = MerakiDeviceData | MTDeviceData
ApiResponseUnion = list[Any] | dict[str, Any]
SensorDataUnion = SensorReading | MTDeviceData

# Type aliases for clarity
NetworkId = str
OrganizationId = str
EntityId = str
