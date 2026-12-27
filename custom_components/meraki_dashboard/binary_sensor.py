"""Support for Meraki Dashboard binary sensors."""

from __future__ import annotations

import logging
from typing import Any, cast

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
    BinarySensorEntityDescription,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import (
    DOMAIN,
    MT_BINARY_SENSOR_METRICS,
    MT_SENSOR_DOWNSTREAM_POWER,
    MT_SENSOR_THRESHOLD_EXCEEDED,
    SENSOR_TYPE_MT,
    SIGNAL_DEVICES_DISCOVERED,
)
from .coordinator import MerakiSensorCoordinator
from .entities.base import MerakiBinarySensorEntity, PlatformEntityTracker
from .entities.factory import EntityFactory
from .utils import should_create_entity
from .utils.mt_readings import is_fresh_reading

_LOGGER = logging.getLogger(__name__)

# Binary sensor descriptions
MT_BINARY_SENSOR_DESCRIPTIONS: dict[str, BinarySensorEntityDescription] = {
    "water": BinarySensorEntityDescription(
        key="water",
        name="Water Detected",
        device_class=BinarySensorDeviceClass.MOISTURE,
        icon="mdi:water-alert",
    ),
    "door": BinarySensorEntityDescription(
        key="door",
        name="Door Open",
        device_class=BinarySensorDeviceClass.DOOR,
        icon="mdi:door",
    ),
    "downstreamPower": BinarySensorEntityDescription(
        key="downstreamPower",
        name="Downstream Power",
        device_class=BinarySensorDeviceClass.POWER,
        icon="mdi:power-plug",
    ),
    "remoteLockoutSwitch": BinarySensorEntityDescription(
        key="remoteLockoutSwitch",
        name="Remote Lockout Switch",
        device_class=BinarySensorDeviceClass.LOCK,
        icon="mdi:lock",
    ),
}


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Meraki Dashboard binary sensors from a config entry."""
    _LOGGER.debug("Setting up Meraki Dashboard binary sensor platform")

    # Get domain data - handle case where integration data doesn't exist
    if DOMAIN not in hass.data or config_entry.entry_id not in hass.data[DOMAIN]:
        _LOGGER.warning("No integration data found for binary sensor setup")
        async_add_entities([], True)
        return

    # Get the domain data
    domain_data = hass.data[DOMAIN][config_entry.entry_id]
    entity_tracker = PlatformEntityTracker[BinarySensorEntity](hass, Platform.BINARY_SENSOR)

    def _collect_entities() -> list[BinarySensorEntity]:
        candidates: list[BinarySensorEntity] = []
        coordinators = domain_data["coordinators"]

        for network_hub in domain_data["network_hubs"].values():
            if network_hub.device_type != SENSOR_TYPE_MT:
                continue

            coordinator = None
            for coord in coordinators.values():
                if coord.network_hub == network_hub:
                    coordinator = coord
                    break

            if not coordinator:
                _LOGGER.warning(
                    "No coordinator found for %s network %s",
                    network_hub.device_type,
                    network_hub.hub_name,
                )
                continue

            _LOGGER.debug("Processing MT network hub: %s", network_hub.hub_name)
            _setup_mt_binary_sensors(
                candidates,
                coordinator,
                config_entry.entry_id,
                network_hub,
            )

        return entity_tracker.filter_new(candidates)

    entities = _collect_entities()
    _LOGGER.debug("Created %d binary sensor entities", len(entities))
    async_add_entities(entities, True)

    @callback
    def _handle_discovered_devices() -> None:
        new_entities = _collect_entities()
        if not new_entities:
            return
        _LOGGER.debug("Adding %d dynamically discovered binary sensor entities", len(new_entities))
        async_add_entities(new_entities, True)

    config_entry.async_on_unload(
        async_dispatcher_connect(
            hass,
            f"{SIGNAL_DEVICES_DISCOVERED}_{config_entry.entry_id}",
            _handle_discovered_devices,
        )
    )


class MerakiMTBinarySensor(MerakiBinarySensorEntity):
    """Representation of a Meraki MT binary sensor.

    Each instance represents a binary sensor metric from a Meraki MT device,
    such as water detection, door open/close, etc.
    """

    def __init__(
        self,
        coordinator: MerakiSensorCoordinator,
        device: dict[str, Any],
        description: BinarySensorEntityDescription,
        config_entry_id: str,
        network_hub: Any,
    ) -> None:
        """Initialize the MT binary sensor."""
        super().__init__(coordinator, device, description, config_entry_id, network_hub)
        self._has_seen_reading = False
        self._last_known_state: bool | None = None
        self._sync_event_state()

    def _is_periodic_metric(self) -> bool:
        """Return True for periodic binary measurements that must stay fresh."""
        return self.entity_description.key == MT_SENSOR_DOWNSTREAM_POWER

    def _extract_metric_state(self, device_data: dict[str, Any]) -> bool | None:
        """Transform and interpret the binary state from a coordinator device payload."""
        # Use transformer to process data consistently
        from .data.transformers import transformer_registry

        transformed_data = transformer_registry.transform_device_data("MT", device_data)

        # Get the value for our specific metric
        value = transformed_data.get(self.entity_description.key)

        if value is None:
            return None

        # For binary sensors, interpret the value
        if isinstance(value, bool):
            return value
        if isinstance(value, int | float):
            return value > 0
        if isinstance(value, str):
            return value.lower() in ("true", "1", "on", "yes", "detected")

        return bool(value)

    @staticmethod
    def _device_readings(device_data: dict[str, Any] | None) -> list[Any] | None:
        """Return a non-empty readings list from a coordinator device payload."""
        if not device_data:
            return None
        readings = device_data.get("readings")
        if not isinstance(readings, list) or not readings:
            return None
        return readings

    def _sync_event_state(self) -> None:
        """Retain the latest reading for event-driven and configuration-state sensors."""
        if self._is_periodic_metric():
            return
        if not self.coordinator.last_update_success:
            return
        device_data = self._coordinator_device_data()
        readings = self._device_readings(device_data)
        if readings is None or device_data is None:
            return

        key = self.entity_description.key
        if any(isinstance(reading, dict) and reading.get("metric") == key for reading in readings):
            self._has_seen_reading = True
            self._last_known_state = self._extract_metric_state(device_data)

    @callback
    def _handle_coordinator_update(self) -> None:
        """Retain event-driven and configuration-state readings before writing HA state."""
        self._sync_event_state()
        super()._handle_coordinator_update()

    # device_info property is inherited from base class

    # HA's base property is cached. Read current coordinator data on each access.
    @property
    def is_on(self) -> bool | None:  # ty: ignore[incompatible-property-override]
        """Return true if the binary sensor is on."""
        device_data = self._coordinator_device_data()
        if self._is_periodic_metric():
            if not device_data:
                return None
            return self._extract_metric_state(device_data)

        self._sync_event_state()
        if self._device_readings(device_data) is None:
            return None
        return self._last_known_state

    @property
    def available(self) -> bool:
        """Return True if entity is available."""
        if not super().available:
            return False

        # MT-specific availability check: we need actual readings
        readings = self._device_readings(self._coordinator_device_data())
        if readings is None:
            return False

        if self._is_periodic_metric():
            return any(
                isinstance(reading, dict)
                and reading.get("metric") == MT_SENSOR_DOWNSTREAM_POWER
                and is_fresh_reading(reading)
                for reading in readings
            )

        self._sync_event_state()
        # Event-driven and configuration-state sensors stay available once a
        # reading for their own metric has arrived, regardless of age, as long
        # as the current payload includes at least one reading for the device.
        return self._has_seen_reading

    # extra_state_attributes property is inherited from base class


def _setup_mt_binary_sensors(
    entities: list[BinarySensorEntity],
    coordinator: MerakiSensorCoordinator,
    config_entry_id: str,
    network_hub: Any,
) -> None:
    """Create MT binary sensors for a network hub."""
    coordinator_payload = (
        cast(dict[str, Any], coordinator.data) if isinstance(coordinator.data, dict) else None
    )
    for device in network_hub.devices:
        device_serial = device.get("serial")
        if not device_serial:
            continue

        _LOGGER.debug(
            "Creating binary sensors for MT device: %s (model: %s)",
            device_serial,
            device.get("model", "MISSING"),
        )

        # Create even without a profile so later assignments do not require a reload.
        entities.append(
            cast(
                BinarySensorEntity,
                EntityFactory.create_entity(
                    SENSOR_TYPE_MT,
                    MT_SENSOR_THRESHOLD_EXCEEDED,
                    coordinator,
                    device,
                    config_entry_id,
                    network_hub,
                ),
            )
        )

        entities_created_for_device = 0
        for metric in MT_BINARY_SENSOR_METRICS:
            if metric in MT_BINARY_SENSOR_DESCRIPTIONS and should_create_entity(
                device, metric, coordinator_payload
            ):
                description = MT_BINARY_SENSOR_DESCRIPTIONS[metric]
                entities.append(
                    MerakiMTBinarySensor(
                        coordinator,
                        device,
                        description,
                        config_entry_id,
                        network_hub,
                    )
                )
                entities_created_for_device += 1
                _LOGGER.debug(
                    "Created %s binary sensor for device %s",
                    metric,
                    device_serial,
                )

        if entities_created_for_device == 0:
            _LOGGER.debug(
                "No binary sensors created for device %s (model: %s) - no supported metrics found",
                device_serial,
                device.get("model", "Unknown"),
            )
