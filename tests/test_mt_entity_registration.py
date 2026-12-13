"""Exercise MT registration through Home Assistant config-entry setup."""

from unittest.mock import AsyncMock, patch

import pytest
from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant.common import MockConfigEntry

from custom_components.meraki_dashboard.config_flow import MerakiDashboardConfigFlow
from custom_components.meraki_dashboard.const import (
    DOMAIN,
    MT_SENSOR_ALERT_THRESHOLDS,
    MT_SENSOR_LAST_SEEN,
    MT_SENSOR_SIGNAL_STRENGTH,
    MT_SENSOR_TEMPERATURE,
    MT_SENSOR_THRESHOLD_EXCEEDED,
)
from tests.builders import HubBuilder, MerakiDeviceBuilder, SensorDataBuilder


@pytest.mark.usefixtures("enable_custom_integrations")
async def test_mt_with_no_supported_metrics_registers_diagnostics_only(hass: HomeAssistant):
    """A discovered MT still gets diagnostics when none of its readings are supported."""
    serial = "synthetic-mt-no-supported-metrics"
    network = "synthetic-network"
    device = (
        MerakiDeviceBuilder()
        .as_mt_device()
        .with_model("MT20")
        .with_serial(serial)
        .with_network_id(network)
        .with_location(0, 0, "Synthetic address")
        .build()
    )
    builder = HubBuilder().with_organization("synthetic-organisation").add_network(network)
    sdk = builder.build_mock_api()
    sdk.organizations.getOrganizationDevices.return_value = [device]
    sdk.sensor.getOrganizationSensorGatewaysConnectionsLatest = AsyncMock(return_value=[])
    # A temperature row is not an MT20 capability. No rows at all would instead
    # make the integration fall back to the model's door and battery capabilities.
    readings = SensorDataBuilder().with_serial(serial).with_metric(MT_SENSOR_TEMPERATURE)
    sdk.sensor.getOrganizationSensorReadingsLatest.return_value = [
        readings.build_api_device(readings.build_api_reading(celsius=21.5))
    ]

    config = builder.build_config_entry(hass)
    entry = MockConfigEntry(
        domain=DOMAIN,
        data=dict(config.data),
        options=dict(config.options),
        version=MerakiDashboardConfigFlow.VERSION,
        minor_version=MerakiDashboardConfigFlow.MINOR_VERSION,
    )
    entry.add_to_hass(hass)
    context = AsyncMock()
    context.__aenter__.return_value = sdk
    context.__aexit__.return_value = None

    try:
        with patch("meraki.aio.AsyncDashboardAPI", return_value=context):
            assert await hass.config_entries.async_setup(entry.entry_id)
            await hass.async_block_till_done()

        device_uid = f"{entry.entry_id}_{serial}"
        registered_device = dr.async_get(hass).async_get_device_by_identifier(
            (DOMAIN, device_uid), entry.entry_id
        )
        assert registered_device is not None
        entities = er.async_entries_for_device(
            er.async_get(hass), registered_device.id, include_disabled_entities=True
        )
        assert {
            (entity.domain, entity.unique_id)
            for entity in entities
            if entity.domain in (Platform.SENSOR, Platform.BINARY_SENSOR)
        } == {
            (Platform.SENSOR, f"{device_uid}_{MT_SENSOR_LAST_SEEN}"),
            (Platform.SENSOR, f"{device_uid}_{MT_SENSOR_SIGNAL_STRENGTH}"),
            (Platform.SENSOR, f"{device_uid}_{MT_SENSOR_ALERT_THRESHOLDS}"),
            (Platform.BINARY_SENSOR, f"{device_uid}_{MT_SENSOR_THRESHOLD_EXCEEDED}"),
        }
    finally:
        if entry.state is ConfigEntryState.LOADED:
            assert await hass.config_entries.async_unload(entry.entry_id)
            await hass.async_block_till_done()
