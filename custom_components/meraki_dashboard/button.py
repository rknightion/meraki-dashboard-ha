"""Support for Meraki Dashboard buttons."""

from __future__ import annotations

import logging
from typing import Any, cast

from homeassistant.components.button import ButtonEntityDescription
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import async_setup_network_hub_runtime
from .const import DOMAIN, SIGNAL_DEVICES_DISCOVERED
from .entities.base import MerakiButtonEntity
from .hubs.organization import MerakiOrganizationHub
from .utils.device_info import DeviceInfoBuilder

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Meraki Dashboard button platform."""
    try:
        # Get the organization hub from the domain data
        domain_data = hass.data[DOMAIN][config_entry.entry_id]
        organization_hub = domain_data["organization_hub"]
        entities = [
            MerakiUpdateSensorDataButton(organization_hub, config_entry),
            MerakiDiscoverDevicesButton(organization_hub, config_entry),
        ]

        async_add_entities(entities, True)

        _LOGGER.debug("Created %d button entities", len(entities))

    except Exception as err:
        _LOGGER.error("Error setting up Meraki Dashboard button platform: %s", err, exc_info=err)


class MerakiUpdateSensorDataButton(MerakiButtonEntity):
    """Button to manually trigger sensor data update across all coordinators."""

    def __init__(
        self,
        org_hub: Any,  # MerakiOrganizationHub
        config_entry: ConfigEntry,
    ) -> None:
        """Initialize the button.

        Args:
            org_hub: MerakiOrganizationHub instance
            config_entry: Configuration entry
        """
        # Create description for this button
        description = ButtonEntityDescription(
            key="update_sensor_data", name="Update sensor data", icon="mdi:refresh"
        )

        # Store org hub reference
        self.org_hub = org_hub
        self._config_entry = config_entry
        self.hass = org_hub.hass

        # Initialize parent with domain data
        domain_data = self.hass.data[DOMAIN][config_entry.entry_id]
        super().__init__(description, config_entry.entry_id, domain_data)

        # Override device info to organization level
        self._attr_device_info = cast(
            DeviceInfo,
            DeviceInfoBuilder()
            .for_organization(
                org_hub.organization_id,
                f"{org_hub.organization_name} Organization",
                org_hub.base_url,
            )
            .build(),
        )

    async def async_press(self) -> None:
        """Handle button press to update sensor data."""
        try:
            _LOGGER.info("Manual organization-wide sensor update requested")

            # Get coordinators from domain data
            domain_data = self.hass.data[DOMAIN][self._config_entry.entry_id]
            coordinators = domain_data.get("coordinators", {})

            if not coordinators:
                _LOGGER.warning("No coordinators found for sensor data update")
                return

            all_succeeded = True
            for coordinator in coordinators.values():
                if not await coordinator.async_request_manual_refresh():
                    all_succeeded = False

        except Exception as err:
            raise HomeAssistantError(
                "Could not update sensor data. Check the integration logs."
            ) from err

        if not all_succeeded:
            raise HomeAssistantError("Could not update sensor data. Check the integration logs.")
        _LOGGER.info("Updated sensor data for %d coordinators", len(coordinators))

    # HA's base property is cached. Read current coordinators on each access.
    @property
    def available(self) -> bool:  # ty: ignore[incompatible-property-override]
        """Return True if entity is available."""
        # Check if we have any coordinators
        domain_data = self.hass.data[DOMAIN][self._config_entry.entry_id]
        coordinators = domain_data.get("coordinators", {})
        return len(coordinators) > 0


class MerakiDiscoverDevicesButton(MerakiButtonEntity):
    """Button to manually trigger device discovery across all network hubs."""

    def __init__(
        self,
        org_hub: Any,  # MerakiOrganizationHub
        config_entry: ConfigEntry,
    ) -> None:
        """Initialize the button.

        Args:
            org_hub: MerakiOrganizationHub instance
            config_entry: Configuration entry
        """
        # Create description for this button
        description = ButtonEntityDescription(
            key="discover_devices", name="Discover devices", icon="mdi:magnify-scan"
        )

        # Store org hub reference
        self.org_hub = org_hub
        self._config_entry = config_entry
        self.hass = org_hub.hass

        # Initialize parent with domain data
        domain_data = self.hass.data[DOMAIN][config_entry.entry_id]
        super().__init__(description, config_entry.entry_id, domain_data)

        # Override device info to organization level
        self._attr_device_info = cast(
            DeviceInfo,
            DeviceInfoBuilder()
            .for_organization(
                org_hub.organization_id,
                f"{org_hub.organization_name} Organization",
                org_hub.base_url,
            )
            .build(),
        )

    async def async_press(self) -> None:
        """Handle button press to discover devices."""
        try:
            _LOGGER.info("Manual organization-wide device discovery requested")

            # Get network hubs from domain data
            domain_data = self.hass.data[DOMAIN][self._config_entry.entry_id]
            network_hubs = domain_data.get("network_hubs", {})
            is_real_org_hub = isinstance(self.org_hub, MerakiOrganizationHub)

            if is_real_org_hub:
                await self.org_hub.async_get_sensor_inventory(refresh=True)

            existing_hub_ids = set(network_hubs)
            discovery_count = 0
            for network_hub in list(network_hubs.values()):
                await network_hub._async_discover_devices(manual=True)
                discovery_count += 1

            if is_real_org_hub:
                all_hubs = await self.org_hub.async_create_network_hubs(refresh=False)
                new_hubs = {
                    hub_id: hub
                    for hub_id, hub in all_hubs.items()
                    if hub_id not in existing_hub_ids
                }
                if new_hubs:
                    for hub in new_hubs.values():
                        await async_setup_network_hub_runtime(
                            self.hass,
                            self._config_entry,
                            self.org_hub,
                            hub,
                            initial_setup=False,
                        )
                    async_dispatcher_send(
                        self.hass,
                        f"{SIGNAL_DEVICES_DISCOVERED}_{self._config_entry.entry_id}",
                    )
                    discovery_count += len(new_hubs)

            if discovery_count == 0:
                _LOGGER.warning("No network hubs found for device discovery")
                return

            _LOGGER.info("Completed device discovery for %d network hubs", discovery_count)

        except Exception as err:
            raise HomeAssistantError(
                "Could not discover devices. Check the integration logs."
            ) from err

    # HA's base property is cached. Read current hubs on each access.
    @property
    def available(self) -> bool:  # ty: ignore[incompatible-property-override]
        """Return True if entity is available."""
        if self.org_hub is None:
            return False

        # Allow discovery when network hubs exist or when the org has networks to scan.
        domain_data = self.hass.data.get(DOMAIN, {}).get(self._config_entry.entry_id)
        if not domain_data:
            return False
        network_hubs = domain_data.get("network_hubs", {})
        return bool(network_hubs) or bool(getattr(self.org_hub, "networks", ()))
