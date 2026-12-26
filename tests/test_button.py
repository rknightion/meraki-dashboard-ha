"""Test Meraki Dashboard button entities."""

import asyncio
from datetime import UTC, datetime, timedelta
from typing import cast
from unittest.mock import AsyncMock, MagicMock

import pytest
from freezegun import freeze_time
from homeassistant.components.button.const import DATA_COMPONENT, ButtonService
from homeassistant.components.button.const import DOMAIN as BUTTON_DOMAIN
from homeassistant.const import ATTR_ENTITY_ID
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.setup import async_setup_component
from pytest_homeassistant.common import async_fire_time_changed

from custom_components.meraki_dashboard.button import (
    MerakiDiscoverDevicesButton,
    MerakiUpdateSensorDataButton,
    async_setup_entry,
)
from custom_components.meraki_dashboard.const import (
    CONF_AUTO_DISCOVERY,
    DEFAULT_BASE_URL,
    DOMAIN,
    SENSOR_TYPE_MT,
)
from custom_components.meraki_dashboard.coordinator import MerakiSensorCoordinator
from custom_components.meraki_dashboard.hubs.network import MerakiNetworkHub
from custom_components.meraki_dashboard.types import MerakiDeviceData
from tests.builders import MerakiDeviceBuilder


@pytest.fixture(name="mock_org_hub")
def mock_org_hub():
    """Mock organization hub."""
    hub = MagicMock()
    hub.hass = MagicMock()
    return hub


@pytest.fixture(name="mock_coordinator")
def mock_coordinator():
    """Mock sensor coordinator."""
    coordinator = MagicMock()
    coordinator.async_request_refresh = AsyncMock()
    return coordinator


@pytest.fixture(name="mock_network_hub")
def mock_network_hub():
    """Mock network hub."""
    hub = MagicMock()
    hub._async_discover_devices = AsyncMock()
    return hub


@pytest.fixture
async def register_press(hass):
    """Register a real button and return its blocking service call."""
    assert await async_setup_component(hass, BUTTON_DOMAIN, {})

    async def register(button):
        await hass.data[DATA_COMPONENT].async_add_entities([button])
        await hass.async_block_till_done()

        async def press():
            await hass.services.async_call(
                BUTTON_DOMAIN,
                ButtonService.PRESS,
                {ATTR_ENTITY_ID: button.entity_id},
                blocking=True,
            )

        return press

    return register


@pytest.fixture
async def manual_hub(hass, mock_config_entry):
    """Provide a real MT hub over a controllable inventory and readings source."""
    entry = mock_config_entry
    entry.add_to_hass(hass)
    hass.config_entries.async_update_entry(entry, options={CONF_AUTO_DISCOVERY: False})
    org = MagicMock(
        hass=hass,
        organization_id="test_org",
        organization_name="Test Org",
        base_url=DEFAULT_BASE_URL,
    )
    org.async_get_sensor_inventory = AsyncMock(return_value={})
    org.async_get_all_sensor_readings = AsyncMock(return_value={})
    org.async_get_all_gateway_connections = AsyncMock(return_value={})
    org.async_api_call = AsyncMock(return_value=[])
    hub = MerakiNetworkHub(org, "test_network", "Test Network", SENSOR_TYPE_MT, entry)
    hass.data[DOMAIN] = {entry.entry_id: {"network_hubs": {"test_network_MT": hub}}}
    try:
        yield org, hub
    finally:
        await hub.async_unload()


class TestMerakiUpdateSensorDataButton:
    """Test MerakiUpdateSensorDataButton entity."""

    def test_initialization(self, mock_org_hub, mock_config_entry):
        """Test button initialization."""
        button = MerakiUpdateSensorDataButton(mock_org_hub, mock_config_entry)

        assert button.name == "Update sensor data"
        assert button.unique_id.endswith("_update_sensor_data")
        assert button.icon == "mdi:refresh"
        assert button.has_entity_name is True

    @pytest.mark.parametrize("deferred", [False, True])
    async def test_manual_refresh_reports_failed_poll(
        self, hass, mock_config_entry, manual_hub, register_press, deferred
    ):
        """A real failed coordinator poll reaches the caller, even after debouncing."""
        org, hub = manual_hub
        device = cast("MerakiDeviceData", MerakiDeviceBuilder().as_mt_device().build())
        assert await hub.async_setup(initial_devices=[device])
        coordinator = MerakiSensorCoordinator(hass, hub, hub.devices, 300, mock_config_entry)
        hass.data[DOMAIN][mock_config_entry.entry_id]["coordinators"] = {"coord": coordinator}
        button = MerakiUpdateSensorDataButton(org, mock_config_entry)
        press = await register_press(button)

        try:
            if deferred:
                await press()
                org.async_get_all_sensor_readings.assert_awaited_once()
            org.async_get_all_sensor_readings.side_effect = RuntimeError("Readings failed")

            with pytest.raises(HomeAssistantError, match="update sensor data"):
                if deferred:
                    request = hass.async_create_task(button.async_press(), eager_start=True)
                    async_fire_time_changed(hass, datetime.now(UTC) + timedelta(minutes=1))
                    await asyncio.wait_for(request, timeout=2)
                else:
                    await press()
            assert coordinator.last_update_success is False
        finally:
            await coordinator.async_shutdown()

    async def test_press_no_coordinators(self, mock_org_hub, mock_config_entry, hass):
        """Test button press with no coordinators."""
        # Set up mock hass data with no coordinators
        mock_org_hub.hass = hass
        hass.data[DOMAIN] = {mock_config_entry.entry_id: {"coordinators": {}}}

        button = MerakiUpdateSensorDataButton(mock_org_hub, mock_config_entry)

        # Press the button (should not raise an error)
        await button.async_press()

    def test_availability(self, mock_org_hub, mock_config_entry, mock_coordinator, hass):
        """Test button availability."""
        mock_org_hub.hass = hass

        # Test with coordinators
        hass.data[DOMAIN] = {
            mock_config_entry.entry_id: {"coordinators": {"coord1": mock_coordinator}}
        }
        button = MerakiUpdateSensorDataButton(mock_org_hub, mock_config_entry)
        assert button.available is True

        # Test without coordinators
        hass.data[DOMAIN] = {mock_config_entry.entry_id: {"coordinators": {}}}
        button = MerakiUpdateSensorDataButton(mock_org_hub, mock_config_entry)
        assert button.available is False


class TestMerakiDiscoverDevicesButton:
    """Test MerakiDiscoverDevicesButton entity."""

    def test_initialization(self, mock_org_hub, mock_config_entry):
        """Test button initialization."""
        button = MerakiDiscoverDevicesButton(mock_org_hub, mock_config_entry)

        assert button.name == "Discover devices"
        assert button.unique_id.endswith("_discover_devices")
        assert button.icon == "mdi:magnify-scan"
        assert button.has_entity_name is True

    async def test_press_with_network_hubs(
        self, mock_org_hub, mock_config_entry, mock_network_hub, hass
    ):
        """Test button press with network hubs available."""
        # Set up mock hass data
        mock_org_hub.hass = hass
        hass.data[DOMAIN] = {
            mock_config_entry.entry_id: {"network_hubs": {"hub1": mock_network_hub}}
        }

        button = MerakiDiscoverDevicesButton(mock_org_hub, mock_config_entry)

        # Press the button
        await button.async_press()

        # Verify discovery was triggered
        mock_network_hub._async_discover_devices.assert_called_once()

    async def test_press_no_network_hubs(self, mock_org_hub, mock_config_entry, hass):
        """Test button press with no network hubs."""
        # Set up mock hass data with no network hubs
        mock_org_hub.hass = hass
        hass.data[DOMAIN] = {mock_config_entry.entry_id: {"network_hubs": {}}}

        button = MerakiDiscoverDevicesButton(mock_org_hub, mock_config_entry)

        # Press the button (should not raise an error)
        await button.async_press()

    @pytest.mark.parametrize("auto_discovery", [True, False])
    def test_manual_discovery_availability(
        self, mock_org_hub, mock_config_entry, mock_network_hub, hass, auto_discovery
    ):
        """Button availability allows discovering on empty networks when org networks exist (#810)."""
        mock_org_hub.hass = hass
        mock_org_hub.networks = [{"id": "net1"}]
        mock_config_entry.add_to_hass(hass)
        hass.config_entries.async_update_entry(
            mock_config_entry, options={CONF_AUTO_DISCOVERY: auto_discovery}
        )
        entry_data = {"network_hubs": {"hub1": mock_network_hub}}
        hass.data[DOMAIN] = {mock_config_entry.entry_id: entry_data}
        button = MerakiDiscoverDevicesButton(mock_org_hub, mock_config_entry)
        assert button.available is True

        button.org_hub = None
        assert button.available is False
        button.org_hub = mock_org_hub
        entry_data["network_hubs"].clear()
        assert button.available is True
        mock_org_hub.networks = []
        assert button.available is False

    async def test_manual_discovery_finds_added_sensor(
        self, mock_config_entry, manual_hub, register_press
    ):
        """A press after the throttle sees past the old cached inventory."""
        org, hub = manual_hub
        original = cast("MerakiDeviceData", MerakiDeviceBuilder().as_mt_device().build())
        added = cast(
            "MerakiDeviceData",
            MerakiDeviceBuilder().as_mt_device().with_serial("Q2XX-XXXX-0002").build(),
        )
        with freeze_time(real_asyncio=True) as clock:
            assert await hub.async_setup(initial_devices=[original])
            org.async_get_sensor_inventory.return_value = {hub.network_id: [original, added]}
            press = await register_press(MerakiDiscoverDevicesButton(org, mock_config_entry))

            await press()
            assert {device["serial"] for device in hub.devices} == {original["serial"]}
            clock.tick(timedelta(minutes=1))
            await press()
            assert {device["serial"] for device in hub.devices} == {
                original["serial"],
                added["serial"],
            }

    async def test_manual_discovery_reports_api_failure(
        self, mock_config_entry, manual_hub, register_press
    ):
        """The service raises for an inventory error, while the timer does not."""
        org, hub = manual_hub
        org.hass.config_entries.async_update_entry(
            mock_config_entry, options={CONF_AUTO_DISCOVERY: True}
        )
        org.async_get_sensor_inventory.side_effect = RuntimeError("Inventory failed")
        await hub._async_discover_devices(datetime.now(UTC))
        press = await register_press(MerakiDiscoverDevicesButton(org, mock_config_entry))

        with pytest.raises(HomeAssistantError, match="discover devices"):
            await press()


class TestButtonSetup:
    """Test button platform setup."""

    async def test_async_setup_entry(self, hass: HomeAssistant, mock_config_entry):
        """Test button platform setup."""
        # Mock organization hub
        mock_org_hub = MagicMock()
        mock_org_hub.hass = hass

        # Set up domain data
        hass.data[DOMAIN] = {
            mock_config_entry.entry_id: {
                "organization_hub": mock_org_hub,
            }
        }

        # Mock async_add_entities
        mock_add_entities = MagicMock()

        # Call setup
        await async_setup_entry(hass, mock_config_entry, mock_add_entities)

        # Verify entities were added
        mock_add_entities.assert_called_once()
        entities = mock_add_entities.call_args[0][0]
        assert len(entities) == 2
        assert isinstance(entities[0], MerakiUpdateSensorDataButton)
        assert isinstance(entities[1], MerakiDiscoverDevicesButton)

    async def test_async_setup_entry_error(self, hass: HomeAssistant, mock_config_entry):
        """Test button platform setup with error."""
        # Don't set up domain data to trigger an error
        mock_add_entities = MagicMock()

        # Call setup (should not raise an error)
        await async_setup_entry(hass, mock_config_entry, mock_add_entities)

        # Verify no entities were added
        mock_add_entities.assert_not_called()
