"""Home Assistant entities backed by Meraki MT alert profiles."""

from __future__ import annotations

from typing import Any

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntityDescription,
)
from homeassistant.components.sensor import SensorEntityDescription
from homeassistant.helpers.entity import EntityCategory

from ..const import ATTR_THRESHOLDS, MT_SENSOR_ALERT_THRESHOLDS, MT_SENSOR_THRESHOLD_EXCEEDED
from ..entities.base import MerakiBinarySensorEntity, MerakiSensorEntity

MT_ALERT_PROFILE_SENSOR_DESCRIPTIONS = {
    MT_SENSOR_ALERT_THRESHOLDS: SensorEntityDescription(
        key=MT_SENSOR_ALERT_THRESHOLDS,
        name="Alert thresholds",
        translation_key=MT_SENSOR_ALERT_THRESHOLDS,
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
}
MT_ALERT_PROFILE_BINARY_SENSOR_DESCRIPTIONS = {
    MT_SENSOR_THRESHOLD_EXCEEDED: BinarySensorEntityDescription(
        key=MT_SENSOR_THRESHOLD_EXCEEDED,
        name="Threshold exceeded",
        translation_key=MT_SENSOR_THRESHOLD_EXCEEDED,
        device_class=BinarySensorDeviceClass.PROBLEM,
    ),
}


class MerakiMTAlertThresholds(MerakiSensorEntity):
    """Count configured limits and expose their values by metric."""

    @property
    def native_value(self) -> int | None:  # ty: ignore[incompatible-property-override]
        """Return the number of limits applicable to this device's reported metrics."""
        profile = (self._coordinator_device_data() or {}).get("alert_profile")
        if profile is None:
            return None
        return sum(len(limits) for limits in profile["thresholds"].values() if limits is not None)

    @property
    def available(self) -> bool:
        """Return false when no profile is assigned or profile data could not be fetched."""
        return super().available and "alert_profile" in (self._coordinator_device_data() or {})

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Include limits while preserving nulls for reported metrics with no limit."""
        attrs = super().extra_state_attributes
        profile = (self._coordinator_device_data() or {}).get("alert_profile")
        attrs[ATTR_THRESHOLDS] = profile["thresholds"] if profile is not None else None
        return attrs


class MerakiMTThresholdExceeded(MerakiBinarySensorEntity):
    """Show whether an assigned profile condition matches the current reading."""

    @property
    def is_on(self) -> bool | None:  # ty: ignore[incompatible-property-override]
        """Return unknown rather than off when the profile cannot be evaluated."""
        profile = (self._coordinator_device_data() or {}).get("alert_profile")
        return profile[MT_SENSOR_THRESHOLD_EXCEEDED] if profile is not None else None

    @property
    def available(self) -> bool:
        """Require an actual comparison result, including a valid off result."""
        return super().available and self.is_on is not None
