"""Base entity classes for Meraki Dashboard integration.

This module provides a strict, single inheritance hierarchy for all Meraki entities.
All entities MUST inherit from these base classes - no exceptions.
"""

from __future__ import annotations

import logging
from collections.abc import Callable, Iterable
from typing import Any, Generic, TypeVar, cast

from homeassistant.components.binary_sensor import BinarySensorEntity
from homeassistant.components.button import ButtonEntity
from homeassistant.components.sensor import (
    RestoreSensor,
    SensorEntity,
    SensorEntityDescription,
)
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity import Entity, EntityDescription
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from ..const import (
    ATTR_LAST_REPORTED_AT,
    ATTR_MODEL,
    ATTR_NETWORK_ID,
    ATTR_NETWORK_NAME,
    ATTR_SERIAL,
    DOMAIN,
)
from ..coordinator import MerakiSensorCoordinator
from ..utils.device_info import DeviceInfoBuilder, determine_device_type
from ..utils.sanitization import sanitize_attribute_value

_LOGGER = logging.getLogger(__name__)


class MerakiEntity(Entity):
    """Base for ALL Meraki entities - no exceptions.

    This is the root of the entity hierarchy. Every entity in the integration
    MUST inherit from this class or one of its subclasses.
    """

    _attr_has_entity_name = True

    def __init__(
        self,
        description: EntityDescription,
        config_entry_id: str,
    ) -> None:
        """Initialize the Meraki entity."""
        self.entity_description = description
        self._config_entry_id = config_entry_id
        self._attr_unique_id = self._generate_unique_id()

    def _generate_unique_id(self) -> str:
        """Generate unique ID for the entity."""
        return f"{self._config_entry_id}_{self.entity_description.key}"

    # Return a fresh dictionary rather than inheriting HA's cached property.
    @property
    def extra_state_attributes(self) -> dict[str, Any]:  # ty: ignore[incompatible-property-override]
        """Return common extra state attributes."""
        return {}


class MerakiCoordinatorEntity(MerakiEntity, CoordinatorEntity[MerakiSensorCoordinator]):
    """Base for ALL coordinator-based entities.

    This class should be used for all entities that get their data from a coordinator.
    """

    def __init__(
        self,
        coordinator: MerakiSensorCoordinator,
        device: dict[str, Any],
        description: EntityDescription,
        config_entry_id: str,
        network_hub: Any,
    ) -> None:
        """Initialize the coordinator-based Meraki entity."""
        # Initialize CoordinatorEntity first
        CoordinatorEntity.__init__(self, coordinator)

        # Set device info
        self._device = device
        self._device_serial = device.get("serial", "unknown")
        self._network_hub = network_hub

        # Initialize MerakiEntity
        MerakiEntity.__init__(self, description, config_entry_id)

    def _generate_unique_id(self) -> str:
        """Generate unique ID for device entities."""
        return f"{self._config_entry_id}_{self._device_serial}_{self.entity_description.key}"

    def _coordinator_device_data(self) -> dict[str, Any] | None:
        """Get this device's payload from the mixed coordinator data."""
        if (data := self.coordinator.data) is None:
            return None
        device_data = data.get(self._device_serial)
        # Consumers read the original, dict-shaped coordinator payload without mutating it.
        return cast(dict[str, Any], device_data) if isinstance(device_data, dict) else None

    @property
    def available(self) -> bool:
        """Return if entity is available."""
        # Basic availability: coordinator has successfully updated at least once
        if not self.coordinator.last_update_success:
            return False

        # If coordinator has no data at all, entity is unavailable
        if self.coordinator.data is None:
            return False

        # For device-specific entities, check if the device's data exists
        # Network-level sensors use dummy serials starting with "network_"
        if hasattr(self, "_device_serial") and self._device_serial:
            if self._device_serial.startswith("network_"):
                # Network-level entity - just needs coordinator data
                return True
            else:
                # Device-specific entity - needs device data
                return self._coordinator_device_data() is not None

        # Default to available if we have coordinator data
        return True

    # HA's base property is cached. Resolve the integration's device information on access.
    @property
    def device_info(self) -> DeviceInfo:  # ty: ignore[incompatible-property-override]
        """Return device information for device registry."""
        attr_device_info = getattr(self, "_attr_device_info", None)
        if attr_device_info:
            return cast(DeviceInfo, attr_device_info)

        raw_network_id = self._device.get("networkId") or self._device.get("network_id")
        if isinstance(raw_network_id, str) and raw_network_id:
            network_id = raw_network_id
        else:
            hub_network_id = getattr(self._network_hub, "network_id", None)
            network_id = (
                hub_network_id if isinstance(hub_network_id, str) and hub_network_id else "unknown"
            )

        device_type = self._get_device_type()
        if device_type == "unknown":
            hub_device_type = getattr(self._network_hub, "device_type", None)
            if isinstance(hub_device_type, str) and hub_device_type:
                device_type = hub_device_type

        # Get base URL if available
        base_url = None
        if hasattr(self._network_hub, "organization_hub"):
            base_url = getattr(
                self._network_hub.organization_hub,
                "base_url",
                "https://dashboard.meraki.com",
            ).replace("/api/v1", "")

        hass = self.hass or getattr(self._network_hub, "hass", None)

        # Build device info using builder
        return cast(
            DeviceInfo,
            DeviceInfoBuilder()
            .for_device(
                self._device,
                self._config_entry_id,
                network_id,
                device_type,
                base_url,
                hass=hass,
            )
            .build(),
        )

    def _get_device_type(self) -> str:
        """Get device type from model."""
        device_type = determine_device_type(self._device)
        if device_type:
            return device_type
        return "unknown"

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return common device-level extra state attributes."""
        attributes = super().extra_state_attributes.copy()

        network_name = getattr(self._network_hub, "network_name", "Unknown Network")
        network_id = self._device.get("networkId", "unknown")

        # Sanitize all attribute values to remove control characters
        attributes.update(
            {
                ATTR_NETWORK_ID: sanitize_attribute_value(network_id),
                ATTR_NETWORK_NAME: sanitize_attribute_value(network_name),
                ATTR_SERIAL: sanitize_attribute_value(self._device_serial),
                ATTR_MODEL: sanitize_attribute_value(self._device.get("model", "Unknown")),
            }
        )

        # Add last reported timestamp if available in coordinator data
        if device_data := self._coordinator_device_data():
            readings = device_data.get("readings")
            if readings and isinstance(readings, list) and len(readings) > 0:
                last_reading = readings[-1]  # Most recent reading
                if "ts" in last_reading:
                    attributes[ATTR_LAST_REPORTED_AT] = sanitize_attribute_value(last_reading["ts"])

        return attributes


class MerakiSensorEntity(MerakiCoordinatorEntity, SensorEntity):
    """Base for ALL sensor entities.

    All sensor entities MUST inherit from this class.
    """

    def __init__(
        self,
        coordinator: MerakiSensorCoordinator,
        device: dict[str, Any],
        description: SensorEntityDescription,
        config_entry_id: str,
        network_hub: Any,
    ) -> None:
        """Initialize the sensor entity."""
        super().__init__(coordinator, device, description, config_entry_id, network_hub)


class MerakiBinarySensorEntity(MerakiCoordinatorEntity, BinarySensorEntity):
    """Base for ALL binary sensor entities.

    All binary sensor entities MUST inherit from this class.
    """

    def __init__(
        self,
        coordinator: MerakiSensorCoordinator,
        device: dict[str, Any],
        description: EntityDescription,
        config_entry_id: str,
        network_hub: Any,
    ) -> None:
        """Initialize the binary sensor entity."""
        super().__init__(coordinator, device, description, config_entry_id, network_hub)


class MerakiButtonEntity(MerakiEntity, ButtonEntity):
    """Base for ALL button entities.

    All button entities MUST inherit from this class.
    Note: Buttons typically don't need coordinators as they perform actions.
    """

    def __init__(
        self,
        description: EntityDescription,
        config_entry_id: str,
        integration_data: dict[str, Any] | None = None,
    ) -> None:
        """Initialize the button entity."""
        super().__init__(description, config_entry_id)


class MerakiRestoreSensorEntity(MerakiCoordinatorEntity, RestoreSensor):
    """Base for ALL sensor entities that need state restoration.

    Use this for sensors that accumulate values (like energy meters).
    """

    def __init__(
        self,
        coordinator: MerakiSensorCoordinator,
        device: dict[str, Any],
        description: SensorEntityDescription,
        config_entry_id: str,
        network_hub: Any,
    ) -> None:
        """Initialize the restorable sensor entity."""
        super().__init__(coordinator, device, description, config_entry_id, network_hub)
        self._restored_state: Any = None

    async def async_added_to_hass(self) -> None:
        """Restore last known state when entity is added."""
        await super().async_added_to_hass()

        # Restore previous state if available
        if (last_state := await self.async_get_last_state()) is not None:
            self._restored_state = last_state.state
            _LOGGER.debug(
                "Restored state for %s: %s",
                self.entity_id,
                self._restored_state,
            )


class MerakiHubEntity(MerakiEntity):
    """Base for ALL hub-level entities.

    Hub entities represent organization or network-level information
    and don't typically need coordinators.
    """

    def __init__(
        self,
        hub: Any,
        description: EntityDescription,
        config_entry_id: str,
        hub_type: str = "org",
    ) -> None:
        """Initialize the hub entity."""
        self._hub = hub
        self._hub_type = hub_type
        super().__init__(description, config_entry_id)

    def _generate_unique_id(self) -> str:
        """Generate unique ID for hub entities."""
        if self._hub_type == "org":
            return f"{self._config_entry_id}_org_{self.entity_description.key}"
        network_id = getattr(self._hub, "network_id", None)
        device_type = getattr(self._hub, "device_type", None)
        if (
            isinstance(network_id, str)
            and network_id
            and isinstance(device_type, str)
            and device_type
        ):
            return (
                f"{self._config_entry_id}_{network_id}_{device_type}_{self.entity_description.key}"
            )
        return f"{self._config_entry_id}_{self._hub_type}_{self.entity_description.key}"

    # Hub entities supply their own availability instead of HA's cached field.
    @property
    def available(self) -> bool:  # ty: ignore[incompatible-property-override]
        """Return if entity is available."""
        return True

    # HA's base property is cached. Resolve device information from the current hub.
    @property
    def device_info(self) -> DeviceInfo | None:  # ty: ignore[incompatible-property-override]
        """Return device information for hub entities."""
        if self._hub_type == "org":
            # Organization hub device info
            organization_name = getattr(self._hub, "organization_name", "Organization")
            organization_id = getattr(self._hub, "organization_id", "unknown")
            base_url = getattr(self._hub, "base_url", "https://dashboard.meraki.com").replace(
                "/api/v1", ""
            )

            return cast(
                DeviceInfo,
                DeviceInfoBuilder()
                .for_organization(organization_id, f"{organization_name} Organization", base_url)
                .build(),
            )

        elif hasattr(self._hub, "network_name"):
            # Network hub device info
            network_name = self._hub.network_name
            network_id = getattr(self._hub, "network_id", "unknown")
            device_type = getattr(self._hub, "device_type", "unknown")
            org_id = self._config_entry_id  # Using config entry ID as org reference

            base_url = None
            if hasattr(self._hub, "organization_hub"):
                base_url = getattr(
                    self._hub.organization_hub,
                    "base_url",
                    "https://dashboard.meraki.com",
                ).replace("/api/v1", "")
                # Get actual org ID if available
                org_id = getattr(self._hub.organization_hub, "organization_id", org_id)

            hass = self.hass or getattr(self._hub, "hass", None)

            return cast(
                DeviceInfo,
                DeviceInfoBuilder()
                .for_network_hub(
                    network_id,
                    device_type,
                    f"{network_name} {device_type.upper()} Hub",
                    org_id,
                    base_url,
                    hass=hass,
                    config_entry_id=self._config_entry_id,
                )
                .build(),
            )

        return None


class MerakiHubSensorEntity(MerakiHubEntity, SensorEntity):
    """Base for ALL hub-level sensor entities.

    Use this for organization and network-level sensors.
    """

    def __init__(
        self,
        hub: Any,
        description: SensorEntityDescription,
        config_entry_id: str,
        hub_type: str = "org",
    ) -> None:
        """Initialize the hub sensor entity."""
        super().__init__(hub, description, config_entry_id, hub_type)


EntityT = TypeVar("EntityT", bound=Entity)


class PlatformEntityTracker(Generic[EntityT]):
    """Track submitted platform entities while allowing removed ones to re-register."""

    def __init__(self, hass: HomeAssistant, platform: Platform) -> None:
        """Initialize the tracker for one entity platform."""
        self._hass = hass
        self._platform = platform
        self._tracked: dict[str, EntityT] = {}

    def filter_new(self, candidates: Iterable[EntityT]) -> list[EntityT]:
        """Return candidates that are not currently active or registered in Home Assistant."""
        entity_registry = er.async_get(self._hass)
        new_entities: list[EntityT] = []
        for entity in candidates:
            unique_id = entity.unique_id
            if unique_id is None:
                new_entities.append(entity)
                continue

            previous = self._tracked.get(unique_id)
            if previous is not None and (
                previous.registry_entry is None
                or entity_registry.async_get_entity_id(self._platform, DOMAIN, unique_id)
                is not None
            ):
                continue

            self._tracked[unique_id] = entity
            entity.async_on_remove(self._make_release_callback(unique_id, entity))
            new_entities.append(entity)
        return new_entities

    def _make_release_callback(self, unique_id: str, entity: EntityT) -> Callable[[], None]:
        """Release a unique ID when its entity is removed from the entity registry."""

        @callback
        def _release() -> None:
            if self._tracked.get(unique_id) is not entity:
                return
            entity_registry = er.async_get(self._hass)
            if entity_registry.async_get_entity_id(self._platform, DOMAIN, unique_id) is None:
                self._tracked.pop(unique_id, None)

        return _release
