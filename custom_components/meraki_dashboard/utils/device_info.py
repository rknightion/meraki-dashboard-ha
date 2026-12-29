"""Device information builder utilities for Meraki Dashboard integration."""

from __future__ import annotations

import logging
from collections.abc import Mapping
from typing import TYPE_CHECKING, Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr

from ..const import (
    DEVICE_TYPE_MAPPINGS,
    DOMAIN,
    MT_SENSOR_NO2,
    MT_SENSOR_O3,
    MT_SENSOR_PM10,
    PRODUCT_TYPE_TO_DEVICE_TYPE,
    SENSOR_TYPE_MT,
)
from .helpers import find_device_by_identifier
from .sanitization import sanitize_attribute_value

if TYPE_CHECKING:
    from ..types import MerakiDeviceData

_LOGGER = logging.getLogger(__name__)


def resolve_via_device_id(
    hass: HomeAssistant | None,
    identifier: tuple[str, str],
    config_entry_id: str | None = None,
    *,
    device_registry: dr.DeviceRegistry | None = None,
) -> str | None:
    """Resolve a parent device identifier to its Home Assistant registry ID."""
    if device_registry is None:
        if not isinstance(hass, HomeAssistant) or not isinstance(getattr(hass, "data", None), dict):
            return None
        if dr.DATA_REGISTRY not in hass.data:
            return None
        device_registry = dr.async_get(hass)

    if not isinstance(device_registry, dr.DeviceRegistry):
        return None

    parent = (
        device_registry.async_get_device_by_identifier(identifier, config_entry_id)
        if config_entry_id
        else find_device_by_identifier(device_registry, identifier)
    )
    if parent is not None and isinstance(parent.id, str):
        return parent.id
    return None


def _device_type_from_model(model: str) -> str | None:
    """Determine device type from model prefixes."""
    if not model:
        return None

    normalized_model = model.upper()
    for device_type, type_config in DEVICE_TYPE_MAPPINGS.items():
        for prefix in type_config.get("model_prefixes", []):
            if normalized_model.startswith(prefix.upper()):
                return device_type
    return None


def _device_type_from_product_type(product_type: str | None) -> str | None:
    """Determine device type from productType field."""
    if not product_type:
        return None

    return PRODUCT_TYPE_TO_DEVICE_TYPE.get(product_type.lower())


def determine_device_type(device: Mapping[str, Any] | MerakiDeviceData) -> str | None:
    """Determine device type from model and product type."""
    model_value = device.get("model")
    model = model_value if isinstance(model_value, str) else ""
    device_type = _device_type_from_model(model)
    if device_type:
        return device_type

    product_type_value = device.get("productType")
    product_type = product_type_value if isinstance(product_type_value, str) else None
    return _device_type_from_product_type(product_type)


def device_matches_type(device: Mapping[str, Any] | MerakiDeviceData, device_type: str) -> bool:
    """Return True when the device matches the requested type."""
    resolved_type = determine_device_type(device)
    if resolved_type:
        return resolved_type == device_type
    return False


class DeviceInfoBuilder:
    """Builder for creating consistent device information across entity types."""

    def __init__(self, domain: str = DOMAIN) -> None:
        """Initialize the device info builder.

        Args:
            domain: Integration domain (default: DOMAIN constant).
        """
        self.domain = domain
        self._info: dict[str, Any] = {}

    def for_organization(
        self, org_id: str, name: str, base_url: str | None = None
    ) -> DeviceInfoBuilder:
        """Build device info for an organization hub.

        Args:
            org_id: Organization ID.
            name: Organization name.
            base_url: Optional Meraki dashboard base URL.

        Returns:
            Self for method chaining.
        """
        self._info = {
            "identifiers": {(self.domain, f"{org_id}_org")},
            "manufacturer": "Cisco Meraki",
            "name": sanitize_attribute_value(name),
            "model": "Organization",
        }

        if base_url:
            self._info["configuration_url"] = f"{base_url}/o/{org_id}/manage/organization/overview"

        return self

    def for_network_hub(
        self,
        network_id: str,
        device_type: str,
        name: str,
        org_id: str | None = None,
        base_url: str | None = None,
        via_device_id: str | None = None,
        *,
        hass: HomeAssistant | None = None,
        device_registry: dr.DeviceRegistry | None = None,
        config_entry_id: str | None = None,
    ) -> DeviceInfoBuilder:
        """Build device info for a network hub.

        Args:
            network_id: Network ID.
            device_type: Device type (e.g., 'MT').
            name: Network hub name.
            org_id: Optional organization ID used to resolve parent registry ID.
            base_url: Optional Meraki dashboard base URL.
            via_device_id: Optional explicit Home Assistant parent device registry ID.
            hass: Optional Home Assistant instance for resolving the parent device ID.
            device_registry: Optional Home Assistant device registry instance.
            config_entry_id: Optional config entry ID scoping the parent lookup.

        Returns:
            Self for method chaining.
        """
        self._info = {
            "identifiers": {(self.domain, f"{network_id}_{device_type}")},
            "manufacturer": "Cisco Meraki",
            "name": sanitize_attribute_value(name),
            "model": f"{device_type.upper()} Network Hub",
        }

        if via_device_id:
            self._info["via_device_id"] = via_device_id
        elif org_id:
            resolved_via_device_id = resolve_via_device_id(
                hass,
                (self.domain, f"{org_id}_org"),
                config_entry_id,
                device_registry=device_registry,
            )
            if resolved_via_device_id:
                self._info["via_device_id"] = resolved_via_device_id

        if base_url and network_id:
            self._info["configuration_url"] = f"{base_url}/n/{network_id}/manage/nodes/list"

        return self

    def for_device(
        self,
        device_data: MerakiDeviceData | dict[str, Any],
        config_entry_id: str,
        network_id: str | None = None,
        device_type: str | None = None,
        base_url: str | None = None,
        via_device_id: str | None = None,
        *,
        hass: HomeAssistant | None = None,
        device_registry: dr.DeviceRegistry | None = None,
    ) -> DeviceInfoBuilder:
        """Build device info for an individual device.

        Args:
            device_data: Device data dictionary containing serial, model, etc.
            config_entry_id: Config entry ID for unique identification.
            network_id: Optional network ID used to resolve parent registry ID.
            device_type: Optional device type used to resolve parent registry ID.
            base_url: Optional Meraki dashboard base URL.
            via_device_id: Optional explicit Home Assistant parent device registry ID.
            hass: Optional Home Assistant instance for resolving the parent device ID.
            device_registry: Optional Home Assistant device registry instance.

        Returns:
            Self for method chaining.
        """
        device_serial = device_data.get("serial", "")
        device_name = device_data.get("name", device_serial)
        device_model = device_data.get("model", "")

        # Handle missing model - try to infer from other fields
        if not device_model:
            # Check productType as fallback
            product_type = str(device_data.get("productType", "")).lower()
            if product_type == "sensor" and device_type == "MT":
                device_model = "MT"
                _LOGGER.debug(
                    "Device %s has no model, using generic 'MT' based on productType='sensor'",
                    device_serial,
                )
            elif device_type:
                # Use device type as last resort
                device_model = device_type
                _LOGGER.debug(
                    "Device %s has no model, using device type '%s' as fallback",
                    device_serial,
                    device_type,
                )
            else:
                device_model = "Unknown"

        # Sanitize all API-sourced values to remove control characters
        self._info = {
            "identifiers": {(self.domain, f"{config_entry_id}_{device_serial}")},
            "manufacturer": "Cisco Meraki",
            "name": sanitize_attribute_value(device_name),
            "model": sanitize_attribute_value(device_model),
            "serial_number": sanitize_attribute_value(device_serial),
        }

        # Add MAC address connection if available (sanitized)
        mac_address = device_data.get("mac")
        if mac_address:
            self._info["connections"] = {("mac", sanitize_attribute_value(mac_address))}

        # Set configuration URL - prefer lanIp if available (sanitized)
        lan_ip = device_data.get("lanIp")
        if lan_ip:
            self._info["configuration_url"] = f"http://{sanitize_attribute_value(lan_ip)}"
        elif base_url and device_serial:
            self._info["configuration_url"] = f"{base_url}/manage/nodes/new_list/{device_serial}"

        # Set via_device_id reference from explicit registry ID or resolved parent
        if via_device_id:
            self._info["via_device_id"] = via_device_id
        elif network_id and device_type:
            resolved_via_device_id = resolve_via_device_id(
                hass,
                (self.domain, f"{network_id}_{device_type}"),
                config_entry_id,
                device_registry=device_registry,
            )
            if resolved_via_device_id:
                self._info["via_device_id"] = resolved_via_device_id

        return self

    def with_configuration_url(self, url: str) -> DeviceInfoBuilder:
        """Add or override configuration URL.

        Args:
            url: Configuration URL.

        Returns:
            Self for method chaining.
        """
        self._info["configuration_url"] = url
        return self

    def with_via_device_id(self, via_device_id: str) -> DeviceInfoBuilder:
        """Add or override Home Assistant parent device registry ID.

        Args:
            via_device_id: Parent device registry ID.

        Returns:
            Self for method chaining.
        """
        if via_device_id:
            self._info["via_device_id"] = via_device_id
        return self

    def with_connections(self, connection_type: str, connection_id: str) -> DeviceInfoBuilder:
        """Add a connection identifier.

        Args:
            connection_type: Connection type (e.g., 'mac').
            connection_id: Connection identifier value.

        Returns:
            Self for method chaining.
        """
        if "connections" not in self._info:
            self._info["connections"] = set()
        self._info["connections"].add((connection_type, sanitize_attribute_value(connection_id)))
        return self

    def with_sw_version(self, version: str) -> DeviceInfoBuilder:
        """Add software version.

        Args:
            version: Software version string.

        Returns:
            Self for method chaining.
        """
        self._info["sw_version"] = sanitize_attribute_value(version)
        return self

    def with_hw_version(self, version: str) -> DeviceInfoBuilder:
        """Add hardware version.

        Args:
            version: Hardware version string.

        Returns:
            Self for method chaining.
        """
        self._info["hw_version"] = sanitize_attribute_value(version)
        return self

    def build(self) -> dict[str, Any]:
        """Build and return the device info dictionary.

        Returns:
            Device info dictionary ready for use in Home Assistant entities.
        """
        return self._info.copy()

    def validate(self) -> bool:
        """Validate that required fields are present.

        Returns:
            True if device info has minimum required fields.
        """
        return bool(
            self._info.get("identifiers")
            and self._info.get("manufacturer")
            and self._info.get("name")
        )


def create_organization_device_info(
    org_id: str, org_name: str, base_url: str | None = None
) -> dict[str, Any]:
    """Create device info for an organization hub.

    Args:
        org_id: Organization ID.
        org_name: Organization name.
        base_url: Optional Meraki dashboard base URL.

    Returns:
        Device info dictionary.
    """
    return DeviceInfoBuilder().for_organization(org_id, org_name, base_url).build()


def create_network_hub_device_info(
    network_id: str,
    device_type: str,
    network_name: str,
    org_id: str | None = None,
    base_url: str | None = None,
    via_device_id: str | None = None,
    *,
    hass: HomeAssistant | None = None,
    device_registry: dr.DeviceRegistry | None = None,
    config_entry_id: str | None = None,
) -> dict[str, Any]:
    """Create device info for a network hub.

    Args:
        network_id: Network ID.
        device_type: Device type (e.g., 'MT').
        network_name: Network name.
        org_id: Optional organization ID used to resolve parent registry ID.
        base_url: Optional Meraki dashboard base URL.
        via_device_id: Optional explicit Home Assistant parent device registry ID.
        hass: Optional Home Assistant instance for resolving the parent device ID.
        device_registry: Optional Home Assistant device registry instance.
        config_entry_id: Optional config entry ID scoping the parent lookup.

    Returns:
        Device info dictionary.
    """
    return (
        DeviceInfoBuilder()
        .for_network_hub(
            network_id,
            device_type,
            network_name,
            org_id,
            base_url,
            via_device_id,
            hass=hass,
            device_registry=device_registry,
            config_entry_id=config_entry_id,
        )
        .build()
    )


def create_device_info(
    device_data: MerakiDeviceData | dict[str, Any],
    config_entry_id: str,
    network_id: str,
    device_type: str,
    base_url: str | None = None,
    via_device_id: str | None = None,
    *,
    hass: HomeAssistant | None = None,
    device_registry: dr.DeviceRegistry | None = None,
) -> dict[str, Any]:
    """Create device info for an individual device.

    Args:
        device_data: Device data dictionary.
        config_entry_id: Config entry ID.
        network_id: Network ID.
        device_type: Device type.
        base_url: Optional Meraki dashboard base URL.
        via_device_id: Optional explicit Home Assistant parent device registry ID.
        hass: Optional Home Assistant instance for resolving the parent device ID.
        device_registry: Optional Home Assistant device registry instance.

    Returns:
        Device info dictionary.
    """
    return (
        DeviceInfoBuilder()
        .for_device(
            device_data,
            config_entry_id,
            network_id,
            device_type,
            base_url,
            via_device_id,
            hass=hass,
            device_registry=device_registry,
        )
        .build()
    )


def get_device_display_name(device: dict[str, Any] | MerakiDeviceData) -> str:
    """Get the best available display name for a device.

    Prioritizes API-provided names, falls back to serial number or MAC address.
    All values are sanitized to remove control characters.

    Args:
        device: Device dictionary from the API

    Returns:
        A suitable display name for the device (sanitized)
    """
    # Try various name fields in order of preference
    name = device.get("name") or device.get("deviceName")

    if name and isinstance(name, str) and name.strip():
        return sanitize_attribute_value(name.strip())

    # Fall back to serial number
    if serial := device.get("serial"):
        model = device.get("model", "Device")
        return sanitize_attribute_value(f"{model} ({serial})")

    # Last resort: MAC address
    if mac := device.get("mac"):
        return sanitize_attribute_value(f"Device ({mac})")

    return "Unknown Device"


_MT_READING_ONLY_METRICS = frozenset({MT_SENSOR_NO2, MT_SENSOR_O3, MT_SENSOR_PM10})

_MT_ALL_CAPABILITIES: frozenset[str] = frozenset(
    {
        "temperature",
        "humidity",
        "battery",
        "water",
        "indoorAirQuality",
        "tvoc",
        "noise",
        "pm25",
        "co2",
        "door",
        "button",
        "realPower",
        "apparentPower",
        "voltage",
        "current",
        "frequency",
        "powerFactor",
        "downstreamPower",
        "remoteLockoutSwitch",
    }
)

_MT_MODEL_CAPABILITIES: dict[str, frozenset[str]] = {
    # Temperature and humidity sensor
    "MT10": frozenset({"temperature", "humidity", "battery"}),
    # Temperature probe sensor (external probe)
    "MT11": frozenset({"temperature", "battery"}),
    # Water leak detection sensor
    "MT12": frozenset({"water", "battery"}),
    # Indoor air quality sensor
    "MT14": frozenset(
        {
            "temperature",
            "humidity",
            "battery",
            "indoorAirQuality",
            "tvoc",
            "noise",
            "pm25",
        }
    ),
    # Indoor air quality with CO2 sensor
    "MT15": frozenset(
        {
            "temperature",
            "humidity",
            "indoorAirQuality",
            "pm25",
            "noise",
            "tvoc",
            "co2",
        }
    ),
    # Door/open-close sensor
    "MT20": frozenset({"door", "battery"}),
    # Smart automation button
    "MT30": frozenset({"button", "battery"}),
    # Smart power controller (energy switch) with binary sensors
    "MT40": frozenset(
        {
            "realPower",
            "apparentPower",
            "voltage",
            "current",
            "frequency",
            "powerFactor",
            "downstreamPower",
            "remoteLockoutSwitch",
        }
    ),
}


def create_device_capability_filter(device_model: str, device_type: str) -> set[str]:
    """Create device capability filter based on model and type.

    Args:
        device_model: Device model (e.g., "MT11", "MT15")
        device_type: Device type ("MT")

    Returns:
        Set of supported sensor/metric keys for this device
    """
    if device_type == "MT":
        # MT (Environmental) sensors have model-specific capabilities
        # These keys must match the API metric names, not the sensor description keys
        return set(_MT_MODEL_CAPABILITIES.get(device_model, _MT_ALL_CAPABILITIES))

    return set()


def discover_device_capabilities_from_readings(
    device_serial: str, sensor_readings: dict[str, Any]
) -> set[str]:
    """Dynamically discover device capabilities from actual sensor readings.

    This is the preferred method as it uses real API data to determine
    what metrics each device actually provides.

    Args:
        device_serial: Device serial number
        sensor_readings: Raw sensor readings from getOrganizationSensorReadingsLatest

    Returns:
        Set of discovered metric keys
    """
    capabilities = set()

    # Handle various response formats
    if isinstance(sensor_readings, dict):
        # Check if this is the coordinator data format (serial -> data mapping)
        if device_serial in sensor_readings:
            device_data = sensor_readings[device_serial]
            if isinstance(device_data, dict) and "readings" in device_data:
                readings = device_data.get("readings", [])
                for reading in readings:
                    if metric := reading.get("metric"):
                        # Normalize metric names like "noise.ambient.level" to "noise"
                        if metric.startswith("noise."):
                            capabilities.add("noise")
                        else:
                            capabilities.add(metric)
        # Single device reading
        elif sensor_readings.get("serial") == device_serial and (
            readings := sensor_readings.get("readings", [])
        ):
            for reading in readings:
                if metric := reading.get("metric"):
                    # Normalize metric names like "noise.ambient.level" to "noise"
                    if metric.startswith("noise."):
                        capabilities.add("noise")
                    else:
                        capabilities.add(metric)
    elif isinstance(sensor_readings, list):
        # Multiple device readings
        for device_reading in sensor_readings:
            if device_reading.get("serial") == device_serial and (
                readings := device_reading.get("readings", [])
            ):
                for reading in readings:
                    if metric := reading.get("metric"):
                        # Normalize metric names like "noise.ambient.level" to "noise"
                        if metric.startswith("noise."):
                            capabilities.add("noise")
                        else:
                            capabilities.add(metric)

    return capabilities


def get_device_capabilities(
    device: dict[str, Any], coordinator_data: dict[str, Any] | None = None
) -> set[str]:
    """Get device capabilities using dynamic discovery with fallback.

    Tries dynamic discovery first, falls back to model-based capabilities.

    Args:
        device: Device information
        coordinator_data: Current coordinator data with sensor readings (if available)

    Returns:
        Set of capability/metric keys
    """
    device_serial = device.get("serial", "")
    device_model = device.get("model", "")

    # Determine device type from model or productType
    device_type = determine_device_type(device) or ""

    # Try dynamic discovery first if we have coordinator data
    if coordinator_data and device_serial:
        discovered = discover_device_capabilities_from_readings(device_serial, coordinator_data)
        if discovered:
            return discovered

    # Fall back to model-based capabilities
    return create_device_capability_filter(device_model, device_type)


def should_create_entity(
    device: dict[str, Any],
    metric_key: str,
    coordinator_data: dict[str, Any] | None = None,
    always_create: bool = False,
) -> bool:
    """Determine if an entity should be created for a device/metric combination.

    Uses device capabilities to filter entities, preventing creation of
    entities for metrics the device doesn't support.

    Args:
        device: Device information
        metric_key: The metric/sensor key to check (from sensor description)
        coordinator_data: Current coordinator data (optional)
        always_create: Override capability checking

    Returns:
        True if entity should be created
    """
    if always_create:
        return True

    device_model = device.get("model", "")
    device_type = determine_device_type(device)

    # For MT devices, we need to check capabilities more carefully
    # The metric_key comes from sensor descriptions which use EntityType values
    # These need to be mapped to the API metric names for capability checking
    if device_type == SENSOR_TYPE_MT:
        # These air-quality metrics need evidence from this device, even when
        # the model is known or discovery would otherwise fall back to a table.
        if metric_key in _MT_READING_ONLY_METRICS:
            if not coordinator_data or not (serial := device.get("serial")):
                return False
            return metric_key in discover_device_capabilities_from_readings(
                serial, coordinator_data
            )

        # Known MT models have a fixed capability map, so create every supported
        # entity even when the first readings payload omits some metrics.
        if isinstance(device_model, str) and device_model in _MT_MODEL_CAPABILITIES:
            return metric_key in _MT_MODEL_CAPABILITIES[device_model]

        # Unknown MT models fall back to _MT_ALL_CAPABILITIES, so keep
        # intersecting with discovered readings when any are present.
        model_capabilities = create_device_capability_filter(device_model, "MT")

        # Get dynamically discovered capabilities
        discovered_capabilities = get_device_capabilities(device, coordinator_data)

        # If we have discovered capabilities, use the intersection with model capabilities
        # This prevents creating sensors for metrics the device doesn't actually support
        if discovered_capabilities:
            # Only use capabilities that are both discovered AND in the model definition
            actual_capabilities = discovered_capabilities & model_capabilities

            # Handle special cases where sensor keys don't exactly match API metrics
            if metric_key == "noise" and any("noise" in cap for cap in actual_capabilities):
                return True
            # Check if the metric key matches any capability
            return metric_key in actual_capabilities

        # Fall back to model-based capabilities if no dynamic discovery
        # Handle noise sensor special case (API uses "noise.ambient.level")
        if metric_key == "noise" and "noise" in model_capabilities:
            return True

        return metric_key in model_capabilities

    # For other device types without specific handling
    capabilities = get_device_capabilities(device, coordinator_data)

    # If no capabilities detected, only allow basic sensors based on device type
    if not capabilities:
        # Be permissive when the model is missing, but not when it is unknown.
        return not device_model

    # Check if this metric is in the device's capabilities
    return metric_key in capabilities
