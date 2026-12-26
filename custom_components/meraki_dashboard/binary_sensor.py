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
from .entities.base import MerakiBinarySensorEntity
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
    added_unique_ids: set[str] = set()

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

        new_entities: list[BinarySensorEntity] = []
        for entity in candidates:
            unique_id = entity.unique_id
            if unique_id is not None and unique_id in added_unique_ids:
                continue
            if unique_id is not None:
                added_unique_ids.add(unique_id)
            new_entities.append(entity)
        return new_entities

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

    # device_info property is inherited from base class

    # HA's base property is cached. Read current coordinator data on each access.
    @property
    def is_on(self) -> bool | None:  # ty: ignore[incompatible-property-override]
        """Return true if the binary sensor is on."""
        device_data = self._coordinator_device_data()
        if not device_data:
            return None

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
        elif isinstance(value, int | float):
            return value > 0
        elif isinstance(value, str):
            return value.lower() in ("true", "1", "on", "yes", "detected")

        return bool(value)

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
        if key == MT_SENSOR_DOWNSTREAM_POWER:
            return any(
                reading.get("metric") == MT_SENSOR_DOWNSTREAM_POWER and is_fresh_reading(reading)
                for reading in readings
            )
        # Event-driven and configuration-state sensors stay available once a
        # reading for their own metric has arrived, regardless of age.
        return any(reading.get("metric") == key for reading in readings)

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
