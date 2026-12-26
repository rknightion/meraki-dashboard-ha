"""Type definitions for Meraki Dashboard integration."""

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
