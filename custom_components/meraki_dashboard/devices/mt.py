"""MT (Environmental Sensor) device implementations."""

from __future__ import annotations

import datetime
import logging
import math
from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import (
    CONCENTRATION_MICROGRAMS_PER_CUBIC_METER,
    CONCENTRATION_PARTS_PER_MILLION,
    PERCENTAGE,
    SIGNAL_STRENGTH_DECIBELS_MILLIWATT,
    EntityCategory,
    UnitOfElectricCurrent,
    UnitOfElectricPotential,
    UnitOfEnergy,
    UnitOfFrequency,
    UnitOfPower,
    UnitOfSoundPressure,
    UnitOfTemperature,
)
from homeassistant.core import callback
from homeassistant.helpers.device_registry import DeviceInfo

from ..const import (
    MT_READING_MAX_AGE_SECONDS,
    MT_SENSOR_APPARENT_POWER,
    MT_SENSOR_BATTERY,
    MT_SENSOR_BUTTON,
    MT_SENSOR_CO2,
    MT_SENSOR_CURRENT,
    MT_SENSOR_FREQUENCY,
    MT_SENSOR_HUMIDITY,
    MT_SENSOR_INDOOR_AIR_QUALITY,
    MT_SENSOR_LAST_SEEN,
    MT_SENSOR_NO2,
    MT_SENSOR_NOISE,
    MT_SENSOR_O3,
    MT_SENSOR_PM10,
    MT_SENSOR_PM25,
    MT_SENSOR_POWER_FACTOR,
    MT_SENSOR_REAL_POWER,
    MT_SENSOR_SIGNAL_STRENGTH,
    MT_SENSOR_TEMPERATURE,
    MT_SENSOR_TVOC,
    MT_SENSOR_VOLTAGE,
)
from ..coordinator import MerakiSensorCoordinator
from ..data.transformers import transformer_registry
from ..entities.base import MerakiRestoreSensorEntity, MerakiSensorEntity
from ..types import CoordinatorData
from ..utils.mt_readings import is_fresh_reading, reading_timestamp
from ..utils.sanitization import sanitize_attribute_value

_LOGGER = logging.getLogger(__name__)

# Sensor descriptions for all possible MT metrics
MT_SENSOR_DESCRIPTIONS: dict[str, SensorEntityDescription] = {
    MT_SENSOR_APPARENT_POWER: SensorEntityDescription(
        key=MT_SENSOR_APPARENT_POWER,
        name="Apparent Power",
        device_class=SensorDeviceClass.APPARENT_POWER,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement="VA",
    ),
    MT_SENSOR_BATTERY: SensorEntityDescription(
        key=MT_SENSOR_BATTERY,
        name="Battery",
        device_class=SensorDeviceClass.BATTERY,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=PERCENTAGE,
    ),
    MT_SENSOR_BUTTON: SensorEntityDescription(
        key=MT_SENSOR_BUTTON,
        name="Button",
        icon="mdi:gesture-tap-button",
    ),
    MT_SENSOR_CO2: SensorEntityDescription(
        key=MT_SENSOR_CO2,
        name="CO2",
        device_class=SensorDeviceClass.CO2,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=CONCENTRATION_PARTS_PER_MILLION,
    ),
    MT_SENSOR_CURRENT: SensorEntityDescription(
        key=MT_SENSOR_CURRENT,
        name="Current",
        device_class=SensorDeviceClass.CURRENT,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=UnitOfElectricCurrent.AMPERE,
        suggested_display_precision=2,
    ),
    MT_SENSOR_FREQUENCY: SensorEntityDescription(
        key=MT_SENSOR_FREQUENCY,
        name="Frequency",
        device_class=SensorDeviceClass.FREQUENCY,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=UnitOfFrequency.HERTZ,
        suggested_display_precision=2,
    ),
    MT_SENSOR_HUMIDITY: SensorEntityDescription(
        key=MT_SENSOR_HUMIDITY,
        name="Humidity",
        device_class=SensorDeviceClass.HUMIDITY,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=PERCENTAGE,
        suggested_display_precision=1,
    ),
    MT_SENSOR_INDOOR_AIR_QUALITY: SensorEntityDescription(
        key=MT_SENSOR_INDOOR_AIR_QUALITY,
        name="Indoor Air Quality",
        device_class=SensorDeviceClass.AQI,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    MT_SENSOR_NOISE: SensorEntityDescription(
        key=MT_SENSOR_NOISE,
        name="Noise",
        device_class=SensorDeviceClass.SOUND_PRESSURE,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=UnitOfSoundPressure.DECIBEL,
    ),
    MT_SENSOR_NO2: SensorEntityDescription(
        key=MT_SENSOR_NO2,
        name="NO2",
        device_class=SensorDeviceClass.NITROGEN_DIOXIDE,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=CONCENTRATION_MICROGRAMS_PER_CUBIC_METER,
    ),
    MT_SENSOR_O3: SensorEntityDescription(
        key=MT_SENSOR_O3,
        name="Ozone",
        device_class=SensorDeviceClass.OZONE,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=CONCENTRATION_MICROGRAMS_PER_CUBIC_METER,
    ),
    MT_SENSOR_PM10: SensorEntityDescription(
        key=MT_SENSOR_PM10,
        name="PM10",
        device_class=SensorDeviceClass.PM10,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=CONCENTRATION_MICROGRAMS_PER_CUBIC_METER,
    ),
    MT_SENSOR_PM25: SensorEntityDescription(
        key=MT_SENSOR_PM25,
        name="PM2.5",
        device_class=SensorDeviceClass.PM25,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=CONCENTRATION_MICROGRAMS_PER_CUBIC_METER,
    ),
    MT_SENSOR_POWER_FACTOR: SensorEntityDescription(
        key=MT_SENSOR_POWER_FACTOR,
        name="Power Factor",
        device_class=SensorDeviceClass.POWER_FACTOR,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=3,
    ),
    MT_SENSOR_REAL_POWER: SensorEntityDescription(
        key=MT_SENSOR_REAL_POWER,
        name="Real Power",
        device_class=SensorDeviceClass.POWER,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=UnitOfPower.WATT,
    ),
    MT_SENSOR_TEMPERATURE: SensorEntityDescription(
        key=MT_SENSOR_TEMPERATURE,
        name="Temperature",
        device_class=SensorDeviceClass.TEMPERATURE,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        suggested_display_precision=1,
    ),
    MT_SENSOR_TVOC: SensorEntityDescription(
        key=MT_SENSOR_TVOC,
        name="TVOC",
        device_class=SensorDeviceClass.VOLATILE_ORGANIC_COMPOUNDS,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=CONCENTRATION_MICROGRAMS_PER_CUBIC_METER,
        suggested_display_precision=0,
    ),
    MT_SENSOR_VOLTAGE: SensorEntityDescription(
        key=MT_SENSOR_VOLTAGE,
        name="Voltage",
        device_class=SensorDeviceClass.VOLTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=UnitOfElectricPotential.VOLT,
        suggested_display_precision=1,
    ),
    # Gateway-connection metrics (merged in from
    # getOrganizationSensorGatewaysConnectionsLatest). Diagnostic entities.
    # Enabled by default: the DIAGNOSTIC category already tucks these into the
    # device's Diagnostic section, and sensor-to-gateway RSSI / last-seen is the
    # data used to spot MT sensors that are out of range of an online gateway.
    MT_SENSOR_SIGNAL_STRENGTH: SensorEntityDescription(
        key=MT_SENSOR_SIGNAL_STRENGTH,
        name="Signal Strength",
        device_class=SensorDeviceClass.SIGNAL_STRENGTH,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=SIGNAL_STRENGTH_DECIBELS_MILLIWATT,
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    MT_SENSOR_LAST_SEEN: SensorEntityDescription(
        key=MT_SENSOR_LAST_SEEN,
        name="Last Seen",
        device_class=SensorDeviceClass.TIMESTAMP,
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
}

# Energy sensor descriptions for power sensors
MT_ENERGY_SENSOR_DESCRIPTIONS: dict[str, SensorEntityDescription] = {
    f"{MT_SENSOR_REAL_POWER}_energy": SensorEntityDescription(
        key=f"{MT_SENSOR_REAL_POWER}_energy",
        name="Energy",
        device_class=SensorDeviceClass.ENERGY,
        state_class=SensorStateClass.TOTAL_INCREASING,
        native_unit_of_measurement=UnitOfEnergy.WATT_HOUR,
        suggested_display_precision=1,
    ),
}


class MerakiMTSensor(MerakiSensorEntity):
    """Representation of a Meraki MT sensor.

    Each instance represents a single metric from a Meraki MT device,
    such as temperature, humidity, etc.
    """

    def __init__(
        self,
        coordinator: MerakiSensorCoordinator,
        device: dict[str, Any],
        description: SensorEntityDescription,
        config_entry_id: str,
        network_hub: Any,
    ) -> None:
        """Initialize the MT sensor."""
        super().__init__(coordinator, device, description, config_entry_id, network_hub)

    @property
    def device_info(self) -> DeviceInfo:
        """Return device information for device registry."""
        device_info = super().device_info

        # Store for _attr_device_info access in tests
        self._attr_device_info = device_info

        return device_info

    # HA's base property is cached. Read current coordinator data on each access.
    @property
    def native_value(self) -> Any:  # ty: ignore[incompatible-property-override]
        """Return the state of the sensor."""
        device_data = self._coordinator_device_data()
        if not device_data:
            return None

        # Use transformer to process data consistently
        transformed_data = transformer_registry.transform_device_data("MT", device_data)

        # Return the value for our specific metric
        return transformed_data.get(self.entity_description.key)

    @property
    def available(self) -> bool:
        """Return True if entity is available."""
        if not super().available:
            return False

        # MT-specific availability check: we need actual readings
        device_data = self._coordinator_device_data()
        if not device_data:
            return False

        readings = device_data.get("readings", [])
        key = self.entity_description.key
        # Event readings and gateway diagnostics have different lifecycles.
        if key in (MT_SENSOR_BUTTON, MT_SENSOR_SIGNAL_STRENGTH, MT_SENSOR_LAST_SEEN):
            return len(readings) > 0

        # The latest-reading endpoint can return an old value for one metric
        # even when another metric from the same device is still reporting.
        return any(
            reading.get("metric") == key and is_fresh_reading(reading) for reading in readings
        )

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return the state attributes."""
        attrs = super().extra_state_attributes.copy()

        # Add MAC address if available (sanitized to remove control chars)
        if mac_address := self._device.get("mac"):
            attrs["mac_address"] = sanitize_attribute_value(mac_address)

        # For temperature sensors, also include Fahrenheit value
        if self.entity_description.key == "temperature":
            device_data = self._coordinator_device_data()
            if device_data:
                readings = device_data.get("readings", [])
                for reading in readings:
                    if reading.get("metric") == "temperature":
                        temp_data = reading.get("temperature") or {}
                        fahrenheit = temp_data.get("fahrenheit")
                        if fahrenheit is not None:
                            attrs["temperature_fahrenheit"] = fahrenheit
                        break

        return attrs


class MerakiMTEnergySensor(MerakiRestoreSensorEntity):
    """Representation of a Meraki MT energy sensor.

    This sensor integrates power measurements over time to provide energy consumption
    in watt-hours, following Home Assistant conventions for energy sensors.
    """

    def __init__(
        self,
        coordinator: MerakiSensorCoordinator,
        device: dict[str, Any],
        description: SensorEntityDescription,
        config_entry_id: str,
        network_hub: Any,
        power_sensor_key: str,
    ) -> None:
        """Initialize the energy sensor."""
        super().__init__(coordinator, device, description, config_entry_id, network_hub)
        self._power_sensor_key = power_sensor_key

        # Energy tracking state
        self._energy_value = 0.0
        self._last_power_value: float | None = None
        self._last_power_timestamp: datetime.datetime | None = None
        self._last_accepted_timestamp: datetime.datetime | None = None
        self._last_coordinator_data: CoordinatorData | None = None

    async def async_added_to_hass(self) -> None:
        """Handle entity being added to hass."""
        await super().async_added_to_hass()

        # Restore previous energy value
        if (last_state := await self.async_get_last_state()) is not None:
            if last_state.state not in (None, "unknown", "unavailable"):
                try:
                    # Handle various numeric types that might be restored
                    value = last_state.state
                    if isinstance(value, str):
                        # Check if the old state was in kWh and convert to Wh
                        unit = last_state.attributes.get("unit_of_measurement", "Wh")
                        if unit == "kWh":
                            self._energy_value = float(value) * 1000  # Convert kWh to Wh
                        else:
                            self._energy_value = float(value)
                    elif isinstance(value, int | float):
                        self._energy_value = float(value)
                    else:
                        # Handle Decimal or other numeric types
                        self._energy_value = float(str(value))

                    _LOGGER.debug(
                        "Restored energy value for %s: %s Wh",
                        self._device_serial,
                        self._energy_value,
                    )
                except (ValueError, TypeError):
                    _LOGGER.warning(
                        "Could not restore energy value for %s: %s",
                        self._device_serial,
                        last_state.state,
                    )
                    self._energy_value = 0.0

            else:
                # HA retains native sensor data even if the displayed state is
                # unavailable. Recover the total without restoring continuity.
                stored = await self.async_get_last_sensor_data()
                if stored is not None and stored.native_unit_of_measurement in (
                    "Wh",
                    "kWh",
                ):
                    try:
                        restored = float(str(stored.native_value))
                        if stored.native_unit_of_measurement == "kWh":
                            restored *= 1000
                        if math.isfinite(restored):
                            self._energy_value = restored
                    except (ValueError, TypeError):
                        pass

        # Store the restored state in the base class attribute
        self._restored_state = self._energy_value

    # device_info property is inherited from base class

    @callback
    def _handle_coordinator_update(self) -> None:
        """Break integration continuity before HA writes an unavailable state."""
        if not self.available:
            self._last_power_value = None
            self._last_power_timestamp = None
            self._last_coordinator_data = None
        super()._handle_coordinator_update()

    # HA's base property is cached. Keep the current energy reading live.
    @property
    def native_value(self) -> float | None:  # ty: ignore[incompatible-property-override]
        """Return the current energy value."""
        if not self.available:
            self._last_power_value = None
            self._last_power_timestamp = None
            self._last_coordinator_data = None
            return self._energy_value

        # Only calculate energy if we have new data from the coordinator.
        if self.coordinator.data != self._last_coordinator_data:
            self._calculate_energy()
            self._last_coordinator_data = self.coordinator.data.copy()

        return self._energy_value

    def _fresh_power_sample(self) -> tuple[float, datetime.datetime] | None:
        """Return the source power and its own fresh timestamp."""
        device_data = self._coordinator_device_data()
        if not device_data:
            return None
        for reading in device_data.get("readings", []):
            if reading.get("metric") != self._power_sensor_key:
                continue
            if not is_fresh_reading(reading):
                return None
            timestamp = reading_timestamp(reading)
            power = reading.get("value")
            if power is None:
                power_data = reading.get(self._power_sensor_key, {})
                if isinstance(power_data, dict):
                    power = power_data.get("draw")
            if (
                isinstance(power, (int, float))
                and not isinstance(power, bool)
                and math.isfinite(power)
                and timestamp is not None
            ):
                return float(power), timestamp
            return None
        return None

    def _calculate_energy(self) -> None:
        """Calculate energy from fresh power readings."""
        sample = self._fresh_power_sample()
        if sample is None:
            self._last_power_value = None
            self._last_power_timestamp = None
            return
        current_power, current_timestamp = sample

        if (
            self._last_accepted_timestamp is not None
            and current_timestamp <= self._last_accepted_timestamp
        ):
            return

        # Calculate energy using Riemann sum integration
        if self._last_power_value is not None and self._last_power_timestamp is not None:
            time_delta = (current_timestamp - self._last_power_timestamp).total_seconds()

            # Never integrate across a gap longer than the freshness window.
            if 30 <= time_delta <= MT_READING_MAX_AGE_SECONDS:
                # Use trapezoidal rule for integration
                avg_power = (current_power + self._last_power_value) / 2
                energy_delta = avg_power * time_delta / 3600  # Convert seconds to hours
                self._energy_value += energy_delta

                _LOGGER.debug(
                    "Energy calculation for %s: power %.1fW -> %.1fW, time delta %.0fs, energy delta %.3fWh, total %.1fWh",
                    self._device_serial,
                    self._last_power_value,
                    current_power,
                    time_delta,
                    energy_delta,
                    self._energy_value,
                )

        # Update last values
        self._last_power_value = current_power
        self._last_power_timestamp = current_timestamp
        self._last_accepted_timestamp = current_timestamp

    @property
    def available(self) -> bool:
        """Return True if entity is available."""
        return super().available and self._fresh_power_sample() is not None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return the state attributes."""
        attrs = super().extra_state_attributes.copy()
        attrs["power_sensor"] = self._power_sensor_key
        return attrs
