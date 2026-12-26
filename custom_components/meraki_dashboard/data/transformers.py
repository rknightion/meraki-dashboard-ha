"""Data transformation infrastructure for Meraki Dashboard integration."""

from __future__ import annotations

import logging
from abc import ABC, abstractmethod
from collections.abc import Callable
from datetime import datetime
from typing import Any

from homeassistant.util import dt as dt_util

from ..const import (
    ASSURANCE_CATEGORY_METRICS,
    ASSURANCE_OTHER,
    ASSURANCE_RECENT_LIMIT,
    ASSURANCE_RESOLUTION_WINDOW_HOURS,
    ASSURANCE_SEVERITY_METRICS,
    ORG_SENSOR_ASSURANCE_ACTIVE,
    ORG_SENSOR_ASSURANCE_RESOLUTION_AGE,
)
from ..types import AssuranceAlertsData, AssuranceAlertSummary

_LOGGER = logging.getLogger(__name__)


class DataTransformer(ABC):
    """Abstract base class for data transformers."""

    @abstractmethod
    def transform(self, raw_data: dict[str, Any]) -> dict[str, Any]:
        """Transform raw API data to internal format.

        Args:
            raw_data: Raw data from API response

        Returns:
            Transformed data ready for entity consumption
        """


def _optional_float(value: Any) -> float | None:
    """Convert an MT reading value to float, keeping null as None (unknown)."""
    if value is None or isinstance(value, bool):
        return None
    try:
        return float(value)
    except (ValueError, TypeError):
        return None


class SafeExtractor:
    """Utility class for safe data extraction from API responses."""

    @staticmethod
    def get_nested_value(data: dict[str, Any], *keys: str, default: Any = None) -> Any:
        """Safely extract nested values from dictionaries."""
        current = data
        for key in keys:
            if not isinstance(current, dict) or key not in current:
                return default
            current = current[key]
        return current


class MTSensorDataTransformer(DataTransformer):
    """Transformer for MT (Environmental) sensor data."""

    def transform(self, raw_data: dict[str, Any]) -> dict[str, Any]:
        """Transform MT sensor readings to standardized format."""
        transformed: dict[str, Any] = {}

        readings = raw_data.get("readings", [])

        for reading in readings:
            metric = reading.get("metric")
            if not metric:
                continue

            # Transform specific MT metrics based on API format
            if metric == "temperature":
                value = self._extract_temperature_value(reading)
                if value is not None:
                    transformed[metric] = value

            elif metric == "humidity":
                value = self._extract_humidity_value(reading)
                if value is not None:
                    transformed[metric] = value

            elif metric == "co2":
                value = self._extract_co2_value(reading)
                if value is not None:
                    transformed[metric] = value

            elif metric == "battery":
                value = self._extract_battery_value(reading)
                if value is not None:
                    transformed[metric] = value

            elif metric in ["pm25", "tvoc", "no2", "o3", "pm10"]:
                value = self._extract_concentration_value(reading, metric)
                if value is not None:
                    transformed[metric] = value

            elif metric == "noise":
                value = self._extract_noise_value(reading, metric)
                if value is not None:
                    transformed[metric] = value

            elif metric in ["realPower", "apparentPower"]:
                value = self._extract_power_value(reading, metric)
                if value is not None:
                    transformed[metric] = value

            elif metric in ["voltage", "current", "frequency", "powerFactor"]:
                value = self._extract_electrical_value(reading, metric)
                if value is not None:
                    transformed[metric] = value

            elif metric == "indoorAirQuality":
                value = self._extract_iaq_value(reading)
                if value is not None:
                    transformed[metric] = value

            elif metric == "motion":
                # Motion is a binary sensor
                transformed[metric] = self._extract_motion_value(reading)

            elif metric in [
                "button",
                "door",
                "water",
                "remoteLockoutSwitch",
                "downstreamPower",
            ]:
                # Binary sensors
                binary_value = self._extract_binary_value(reading, metric)
                if binary_value is not None:
                    transformed[metric] = binary_value

        # Surface gateway-connection values that the network hub merged onto the
        # raw reading (RSSI + last-seen). Kept as literals here to mirror
        # MT_SENSOR_SIGNAL_STRENGTH / MT_SENSOR_LAST_SEEN without a const import
        # dependency in this module. Absent values are dropped (never 0).
        if raw_data.get("rssi") is not None:
            transformed["signalStrength"] = raw_data["rssi"]
        if raw_data.get("last_connected_at") is not None:
            # TIMESTAMP sensors need a tz-aware datetime, not the raw ISO string.
            last_seen = dt_util.parse_datetime(str(raw_data["last_connected_at"]))
            if last_seen is not None:
                transformed["lastSeen"] = last_seen

        # Add metadata
        transformed["_timestamp"] = raw_data.get("ts")
        transformed["_serial"] = raw_data.get("serial")

        return transformed

    def _extract_temperature_value(self, reading: dict[str, Any]) -> float | None:
        """Extract temperature value from API format."""
        temp_data = reading.get("temperature")
        if temp_data is None or not isinstance(temp_data, dict):
            return None
        return _optional_float(temp_data.get("celsius"))

    def _extract_humidity_value(self, reading: dict[str, Any]) -> float | None:
        """Extract humidity value from API format."""
        humidity_data = reading.get("humidity")
        if humidity_data is None or not isinstance(humidity_data, dict):
            return None
        return _optional_float(humidity_data.get("relativePercentage"))

    def _extract_co2_value(self, reading: dict[str, Any]) -> float | None:
        """Extract CO2 value from API format."""
        co2_data = reading.get("co2")
        if co2_data is None or not isinstance(co2_data, dict):
            return None
        return _optional_float(co2_data.get("concentration"))

    def _extract_battery_value(self, reading: dict[str, Any]) -> float | None:
        """Extract battery value from API format."""
        battery_data = reading.get("battery")
        if battery_data is None or not isinstance(battery_data, dict):
            return None
        return _optional_float(battery_data.get("percentage"))

    def _extract_concentration_value(self, reading: dict[str, Any], metric: str) -> float | None:
        """Extract concentration value for metrics like PM2.5, TVOC."""
        metric_data = reading.get(metric)
        if metric_data is None or not isinstance(metric_data, dict):
            return None
        return _optional_float(metric_data.get("concentration"))

    def _extract_noise_value(self, reading: dict[str, Any], metric: str) -> float | None:
        """Extract noise value from API format."""
        # API returns noise as nested structure: {"ambient": {"level": 48}}
        noise_data = reading.get("noise")
        if noise_data is None or not isinstance(noise_data, dict):
            return None
        ambient_data = noise_data.get("ambient")
        if ambient_data is None or not isinstance(ambient_data, dict):
            return None
        return _optional_float(ambient_data.get("level"))

    def _extract_power_value(self, reading: dict[str, Any], metric: str) -> float | None:
        """Extract power value from API format."""
        # API returns power metrics with "draw" field in watts
        power_data = reading.get(metric)
        if power_data is None or not isinstance(power_data, dict):
            return None
        return _optional_float(power_data.get("draw"))

    def _extract_electrical_value(self, reading: dict[str, Any], metric: str) -> float | None:
        """Extract electrical metrics value from API format."""
        metric_data = reading.get(metric)
        if metric_data is None or not isinstance(metric_data, dict):
            return None

        # Different metrics use different field names
        if metric in ["voltage", "frequency"]:
            # These use "level" field
            return _optional_float(metric_data.get("level"))
        elif metric == "current":
            # Current uses "draw" field
            return _optional_float(metric_data.get("draw"))
        elif metric == "powerFactor":
            # Power factor uses "percentage" field
            return _optional_float(metric_data.get("percentage"))

        return None

    def _extract_iaq_value(self, reading: dict[str, Any]) -> float | None:
        """Extract indoor air quality score from API format."""
        iaq_data = reading.get("indoorAirQuality")
        if iaq_data is None or not isinstance(iaq_data, dict):
            return None
        return _optional_float(iaq_data.get("score"))

    def _extract_motion_value(self, reading: dict[str, Any]) -> bool:
        """Extract motion sensor value from API format."""
        motion_data = reading.get("motion")
        if motion_data is None or not isinstance(motion_data, dict):
            return False
        return bool(motion_data.get("detected", False))

    def _extract_binary_value(self, reading: dict[str, Any], metric: str) -> bool | None:
        """Extract binary sensor values from API format.

        A null reading (nullable since API 1.76) is unknown (None), not off.
        """
        metric_data = reading.get(metric)
        if metric_data is None or not isinstance(metric_data, dict):
            return None

        # Each binary sensor has specific field names
        if metric == "downstreamPower":
            value = metric_data.get("enabled")
        elif metric == "remoteLockoutSwitch":
            locked = metric_data.get("locked")
            return locked if isinstance(locked, bool) else None
        elif metric == "water":
            value = metric_data.get("present")
        elif metric in ["door", "button"]:
            # These use either "open" or "detected" fields
            value = metric_data.get("open", metric_data.get("detected"))
        else:
            return None

        return None if value is None else bool(value)


class OrganizationDataTransformer(DataTransformer):
    """Transformer for organization-level data."""

    def transform(self, raw_data: dict[str, Any]) -> dict[str, Any]:
        """Transform organization data to standardized format."""
        if raw_data.get("type") == ORG_SENSOR_ASSURANCE_ACTIVE:
            return {
                ORG_SENSOR_ASSURANCE_ACTIVE: transformer_registry.transform(
                    ORG_SENSOR_ASSURANCE_ACTIVE, raw_data
                )
            }
        return {}


class TransformerRegistry:
    """Registry for entity-specific data transformers.

    This registry supports:
    - Device-level transformers for complete device data transformation
    - Entity-specific transformers for individual metric transformation
    - Decorator-based registration for easy extension
    """

    def __init__(self) -> None:
        """Initialize the transformer registry."""
        self._device_transformers: dict[str, DataTransformer] = {}
        self._entity_transformers: dict[str, Callable[[Any], Any]] = {}
        self._register_default_transformers()

    def _register_default_transformers(self) -> None:
        """Register default transformers for each device type."""
        self._device_transformers["MT"] = MTSensorDataTransformer()
        self._device_transformers["organization"] = OrganizationDataTransformer()

    @classmethod
    def register(cls, entity_type: str) -> Callable:
        """Register a transformer for an entity or metric key."""

        def decorator(func: Callable[[Any], Any]) -> Callable[[Any], Any]:
            # Get the global instance
            instance = transformer_registry
            instance._entity_transformers[entity_type] = func
            return func

        return decorator

    def register_device_transformer(self, device_type: str, transformer: DataTransformer):
        """Register a transformer for a specific device type."""
        self._device_transformers[device_type] = transformer

    def get_device_transformer(self, device_type: str) -> DataTransformer | None:
        """Get transformer for a specific device type."""
        return self._device_transformers.get(device_type)

    def transform_device_data(self, device_type: str, raw_data: dict[str, Any]) -> dict[str, Any]:
        """Transform complete device data using the appropriate transformer."""
        transformer = self.get_device_transformer(device_type)
        if transformer:
            try:
                return transformer.transform(raw_data)
            except Exception as e:  # noqa: BLE001 - Registry transformers can fail; keep raw data.
                _LOGGER.error("Error transforming data for device type %s: %s", device_type, e)
                return raw_data
        else:
            _LOGGER.warning("No transformer found for device type: %s", device_type)
            return raw_data

    def transform(self, entity_type: str, raw_value: Any) -> Any:
        """Transform raw API value to entity value.

        Args:
            entity_type: The entity/metric type (temperature, humidity, etc.)
            raw_value: The raw value from the API

        Returns:
            Transformed value ready for entity consumption
        """
        transformer = self._entity_transformers.get(entity_type)
        if transformer:
            try:
                return transformer(raw_value)
            except Exception as e:  # noqa: BLE001 - Keep the raw reading if conversion fails.
                _LOGGER.error("Error transforming value for entity type %s: %s", entity_type, e)
                return raw_value
        return raw_value

    def list_device_transformers(self) -> list[str]:
        """List all registered device transformer types."""
        return list(self._device_transformers.keys())

    def list_entity_transformers(self) -> list[str]:
        """List all registered entity transformer types."""
        return list(self._entity_transformers.keys())


# Global transformer registry instance
transformer_registry = TransformerRegistry()


def _assurance_timestamp(value: object) -> datetime | None:
    """Read a timezone-aware timestamp, ignoring malformed values."""
    if not isinstance(value, str):
        return None
    try:
        result = datetime.fromisoformat(value)
    except ValueError:
        return None
    return result if result.tzinfo is not None else None


@TransformerRegistry.register(ORG_SENSOR_ASSURANCE_ACTIVE)
def transform_assurance_alerts(payload: dict[str, Any]) -> AssuranceAlertsData:
    """Count complete active results but retain only a bounded alert sample."""
    taxonomy = {
        row["type"]: row["categoryType"]
        for row in payload["taxonomy"] or []
        if isinstance(row, dict)
        and isinstance(row.get("type"), str)
        and isinstance(row.get("categoryType"), str)
    }
    values: dict[str, int | float] = {}
    recent: list[AssuranceAlertSummary] = []
    if (active := payload["active"]) is not None:
        values = dict.fromkeys(
            (*ASSURANCE_SEVERITY_METRICS.values(), *ASSURANCE_CATEGORY_METRICS.values()), 0
        )
        values[ORG_SENSOR_ASSURANCE_ACTIVE] = 0
        for row in active:
            if not isinstance(row, dict) or not isinstance(alert_type := row.get("type"), str):
                continue
            category = taxonomy.get(alert_type, row.get("categoryType"))
            if not isinstance(category, str) or category not in ASSURANCE_CATEGORY_METRICS:
                category = ASSURANCE_OTHER
            severity = row.get("severity")
            if isinstance(severity, str) and severity in ASSURANCE_SEVERITY_METRICS:
                values[ASSURANCE_SEVERITY_METRICS[severity]] += 1
            else:
                severity = ASSURANCE_OTHER
            values[ASSURANCE_CATEGORY_METRICS[category]] += 1
            values[ORG_SENSOR_ASSURANCE_ACTIVE] += 1

            # The active query is sorted newest first by startedAt.
            if (
                len(recent) < ASSURANCE_RECENT_LIMIT
                and (started_at := _assurance_timestamp(row.get("startedAt"))) is not None
            ):
                recent.append(
                    AssuranceAlertSummary(
                        type=alert_type[:80],
                        category=category,
                        severity=severity,
                        started_at=started_at.isoformat(),
                    )
                )

    now = payload["now"]
    latest = max(
        (
            stamp
            for row in payload["resolved"] or []
            if isinstance(row, dict)
            and (stamp := _assurance_timestamp(row.get("lastResolvedAt"))) is not None
            and stamp <= now
        ),
        default=None,
    )
    if latest is not None:
        age = (now - latest).total_seconds()
        if age <= ASSURANCE_RESOLUTION_WINDOW_HOURS * 3600:
            values[ORG_SENSOR_ASSURANCE_RESOLUTION_AGE] = age

    return AssuranceAlertsData(values, tuple(recent))
