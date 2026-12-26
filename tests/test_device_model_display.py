"""Test device model display in entity names."""

import pytest
from homeassistant.core import HomeAssistant

from custom_components.meraki_dashboard.const import SENSOR_TYPE_MT
from custom_components.meraki_dashboard.hubs.network import MerakiNetworkHub
from custom_components.meraki_dashboard.utils.device_info import get_device_display_name
from tests.builders import HubBuilder, MerakiDeviceBuilder


class TestDeviceModelDisplay:
    """Test that device models are displayed correctly."""

    def test_get_device_display_name_with_models(self):
        """Test device display name with different model values."""
        # Test with full model name
        device = {"serial": "Q2XX-0001", "model": "MT11"}
        assert get_device_display_name(device) == "MT11 (Q2XX-0001)"

        # Test with truncated model
        device = {"serial": "Q2XX-0002", "model": "MT"}
        assert get_device_display_name(device) == "MT (Q2XX-0002)"

        # Test with custom name (should ignore model)
        device = {"serial": "Q2XX-0003", "model": "MT14", "name": "Office Sensor"}
        assert get_device_display_name(device) == "Office Sensor"

    @pytest.mark.asyncio
    async def test_network_hub_preserves_device_models(self, hass: HomeAssistant):
        """Test that network hub preserves full model names during device discovery."""
        network_id = "synthetic-network"
        builder = HubBuilder().add_network(network_id)
        sdk = builder.build_mock_api()
        org_hub = await builder.build_organization_hub(hass)
        hub = MerakiNetworkHub(
            org_hub, network_id, "Test Network", SENSOR_TYPE_MT, org_hub.config_entry
        )
        device_builder = MerakiDeviceBuilder().as_mt_device().with_network_id(network_id)
        sdk.organizations.getOrganizationDevices.return_value = [
            device_builder.with_serial(serial).with_model(model).with_name(name).build()
            for serial, model, name in (
                ("Q2XX-0001", "MT11", ""),
                ("Q2XX-0002", "MT14", ""),
                ("Q2XX-0003", "MT20", "Air Quality"),
            )
        ]

        try:
            await hub._async_discover_devices()
        finally:
            await org_hub.async_unload()

        # Verify devices preserve their model information
        assert len(hub.devices) == 3
        assert hub.devices[0]["model"] == "MT11"
        assert hub.devices[1]["model"] == "MT14"
        assert hub.devices[2]["model"] == "MT20"

        # Verify display names would be correct
        assert get_device_display_name(hub.devices[0]) == "MT11 (Q2XX-0001)"
        assert get_device_display_name(hub.devices[1]) == "MT14 (Q2XX-0002)"
        assert get_device_display_name(hub.devices[2]) == "Air Quality"
