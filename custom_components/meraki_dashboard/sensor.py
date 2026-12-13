"""Support for Meraki Dashboard sensors."""

from __future__ import annotations

import logging
from typing import Any, cast

from homeassistant.components.sensor import PLATFORM_SCHEMA, SensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import (
    DOMAIN,
    MT_SENSOR_ALERT_THRESHOLDS,
    MT_SENSOR_BUTTON,
    MT_SENSOR_LAST_SEEN,
    MT_SENSOR_SIGNAL_STRENGTH,
    SENSOR_TYPE_MT,
)
from .devices.mt import MT_ENERGY_SENSOR_DESCRIPTIONS, MT_SENSOR_DESCRIPTIONS
from .devices.organization import (
    NETWORK_HUB_SENSOR_DESCRIPTIONS,
    ORG_HUB_SENSOR_DESCRIPTIONS,
)
from .entities.factory import (
    EntityFactory,
    create_device_entity,
    create_network_entity,
    create_organization_entity,
)
from .utils import should_create_entity

_LOGGER = logging.getLogger(__name__)

# Platform schema (kept for compatibility)
PLATFORM_SCHEMA = PLATFORM_SCHEMA.extend({})


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Meraki Dashboard sensors from a config entry."""
    _LOGGER.debug("Setting up Meraki Dashboard sensor platform")

    # Get domain data - handle case where integration data doesn't exist
    if DOMAIN not in hass.data or config_entry.entry_id not in hass.data[DOMAIN]:
        _LOGGER.warning("No integration data found for sensor setup")
        async_add_entities([], True)
        return

    # Get the domain data
    domain_data = hass.data[DOMAIN][config_entry.entry_id]
    organization_hub = domain_data["organization_hub"]

    entities: list[SensorEntity] = []

    # Create organization-level sensors
    _LOGGER.debug("Creating organization hub sensors")
    for description in ORG_HUB_SENSOR_DESCRIPTIONS.values():
        try:
            entity = create_organization_entity(
                description.key, organization_hub, description, config_entry.entry_id
            )
            entities.append(entity)
        except ValueError:
            _LOGGER.warning("Unknown organization sensor type: %s", description.key)

    # Process each network hub
    network_hubs = domain_data["network_hubs"]
    for network_hub in network_hubs.values():
        _LOGGER.debug(
            "Processing network hub: %s (type: %s)",
            network_hub.hub_name,
            network_hub.device_type,
        )

        # Create network hub device count sensor
        for description in NETWORK_HUB_SENSOR_DESCRIPTIONS.values():
            try:
                entity = create_network_entity(
                    "network_device_count",
                    network_hub,
                    description,
                    config_entry.entry_id,
                )
                entities.append(entity)
            except ValueError:
                _LOGGER.warning("Unknown network sensor type: network_device_count")

        # Create MT device sensors
        if network_hub.device_type == SENSOR_TYPE_MT:
            await _setup_mt_sensors(hass, network_hub, config_entry, entities)

    if any(entity.entity_description.key == MT_SENSOR_BUTTON for entity in entities):
        _LOGGER.warning(
            "The MT Button sensor is deprecated and will be removed in a later release. "
            "Use the Button press event entity in your automations instead"
        )

    _LOGGER.debug("Created %d sensor entities", len(entities))
    async_add_entities(entities, True)


async def _setup_mt_sensors(
    hass: HomeAssistant,
    network_hub: Any,
    config_entry: ConfigEntry,
    entities: list[SensorEntity],
) -> None:
    """Set up MT sensor entities."""
    _LOGGER.debug("Setting up MT sensors for %s", network_hub.hub_name)

    # Get the coordinator for this network from domain data
    domain_data = hass.data[DOMAIN][config_entry.entry_id]
    coordinators = domain_data["coordinators"]
    coordinator = None

    # Find the coordinator for this hub
    for coord in coordinators.values():
        if coord.network_hub == network_hub:
            coordinator = coord
            break

    if not coordinator:
        _LOGGER.warning("No coordinator found for MT network %s", network_hub.hub_name)
        return

    # Create sensors for each MT device
    for device in network_hub.devices:
        device_serial = device.get("serial")
        if not device_serial:
            continue

        _LOGGER.debug(
            "Creating sensors for MT device: %s (model: %s)",
            device_serial,
            device.get("model", "MISSING"),
        )

        # Keep the profile entity ID stable even if an assignment changes while polling.
        entities.append(
            cast(
                SensorEntity,
                EntityFactory.create_entity(
                    SENSOR_TYPE_MT,
                    MT_SENSOR_ALERT_THRESHOLDS,
                    coordinator,
                    device,
                    config_entry.entry_id,
                    network_hub,
                ),
            )
        )

        # Create regular sensors for each metric that the device supports.
        # Signal strength (RSSI) and last-seen are always created for MT
        # devices: they come from the org-wide gateway-connections fetch
        # (merged onto MTDeviceData), not from the per-metric readings-based
        # capability discovery that should_create_entity() otherwise uses, so
        # the entity always exists and reflects "no gateway row" as an
        # unavailable/None value rather than being absent entirely.
        entities_created_for_device = 0
        for description in MT_SENSOR_DESCRIPTIONS.values():
            always_create = description.key in (
                MT_SENSOR_SIGNAL_STRENGTH,
                MT_SENSOR_LAST_SEEN,
            )
            # Retain the deprecated sensor for button-capable models even when
            # the latest-readings payload cannot expose a legacy button state.
            capability_data = None if description.key == MT_SENSOR_BUTTON else coordinator.data
            if always_create or should_create_entity(device, description.key, capability_data):
                try:
                    entity = create_device_entity(
                        "mt_sensor",
                        coordinator,
                        device,
                        description,
                        config_entry.entry_id,
                        network_hub,
                    )
                    entities.append(entity)
                    entities_created_for_device += 1
                    _LOGGER.debug(
                        "Created %s sensor for device %s",
                        description.key,
                        device_serial,
                    )
                except ValueError as e:
                    _LOGGER.warning("Failed to create MT sensor %s: %s", description.key, e)

        # Create energy sensors for power-monitoring devices
        # Check if the device has any power sensors that can be used for energy calculation
        for description in MT_ENERGY_SENSOR_DESCRIPTIONS.values():
            # Extract the base power sensor key from the energy sensor key
            power_sensor_key = description.key.replace("_energy", "")
            if should_create_entity(device, power_sensor_key, coordinator.data):
                try:
                    entity = create_device_entity(
                        "mt_energy_sensor",
                        coordinator,
                        device,
                        description,
                        config_entry.entry_id,
                        network_hub,
                        power_sensor_key=power_sensor_key,
                    )
                    entities.append(entity)
                    entities_created_for_device += 1
                    _LOGGER.debug(
                        "Created %s energy sensor for device %s",
                        description.key,
                        device_serial,
                    )
                except ValueError as e:
                    _LOGGER.warning("Failed to create MT energy sensor %s: %s", description.key, e)

        if entities_created_for_device == 0:
            _LOGGER.debug(
                "No sensors created for device %s (model: %s) - no supported metrics found",
                device_serial,
                device.get("model", "Unknown"),
            )

    _LOGGER.debug("Created MT sensors for %d devices", len(network_hub.devices))
