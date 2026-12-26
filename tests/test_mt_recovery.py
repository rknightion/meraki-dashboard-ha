"""Exercise Home Assistant recovery with only the Meraki SDK replaced."""

from itertools import count
from unittest.mock import AsyncMock, patch

import pytest
from homeassistant.config_entries import SOURCE_REAUTH, ConfigEntryState
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import UpdateFailed
from pytest_homeassistant.common import MockConfigEntry

from custom_components.meraki_dashboard.config_flow import MerakiDashboardConfigFlow
from custom_components.meraki_dashboard.const import DOMAIN, MT_SENSOR_TEMPERATURE
from custom_components.meraki_dashboard.hubs.organization import MerakiOrganizationHub
from tests.builders import HubBuilder, MerakiDeviceBuilder, SensorDataBuilder

SERIAL = "synthetic-mt-recovery"


@pytest.fixture
async def recovery_entry(hass: HomeAssistant, enable_custom_integrations: None):
    """Provide an unloaded entry and advance beyond the cache lifetime between polls."""
    network = "synthetic-network"
    builder = HubBuilder().with_organization("synthetic-organisation").add_network(network)
    config = builder.build_config_entry(hass)
    entry = MockConfigEntry(
        domain=DOMAIN,
        data=dict(config.data),
        options=dict(config.options),
        version=MerakiDashboardConfigFlow.VERSION,
        minor_version=MerakiDashboardConfigFlow.MINOR_VERSION,
    )
    entry.add_to_hass(hass)
    sdk = builder.build_mock_api()
    sdk.organizations.getOrganizationDevices.return_value = [
        MerakiDeviceBuilder().as_mt_device().with_serial(SERIAL).with_network_id(network).build()
    ]
    sdk.sensor.getOrganizationSensorGatewaysConnectionsLatest = AsyncMock(return_value=[])
    readings = SensorDataBuilder().with_serial(SERIAL).with_metric(MT_SENSOR_TEMPERATURE)
    sdk.sensor.getOrganizationSensorReadingsLatest.return_value = [
        readings.build_api_device(readings.build_api_reading(celsius=21.5))
    ]
    context = AsyncMock()
    context.__aenter__.return_value = sdk
    with (
        patch("meraki.aio.AsyncDashboardAPI", return_value=context),
        patch.object(MerakiOrganizationHub, "_cache_now", side_effect=count(step=3600)),
    ):
        yield entry, sdk, context
        for flow in hass.config_entries.flow.async_progress_by_handler(DOMAIN):
            hass.config_entries.flow.async_abort(flow["flow_id"])
        await hass.config_entries.async_unload(entry.entry_id)
        await hass.async_block_till_done()


@pytest.mark.parametrize("phase", ["setup", "poll"])
async def test_mt_recovery_reauth(hass: HomeAssistant, recovery_entry, api_error_401, phase):
    """A rejected key opens a native reauthentication flow for this entry."""
    entry, sdk, context = recovery_entry
    if phase == "setup":
        sdk.organizations.getOrganization.side_effect = api_error_401
        await hass.config_entries.async_setup(entry.entry_id)
    else:
        assert await hass.config_entries.async_setup(entry.entry_id)
        (coordinator,) = hass.data[DOMAIN][entry.entry_id]["coordinators"].values()
        sdk.sensor.getOrganizationSensorReadingsLatest.side_effect = api_error_401
        await coordinator.async_refresh()
    await hass.async_block_till_done()
    (flow,) = hass.config_entries.flow.async_progress_by_handler(DOMAIN)
    assert flow["context"]["source"] == SOURCE_REAUTH
    assert flow["context"]["entry_id"] == entry.entry_id
    if phase == "setup":
        context.__aexit__.assert_awaited_once()


async def test_mt_recovery_setup_retry(hass: HomeAssistant, recovery_entry):
    """Home Assistant retries setup after a connection failure."""
    entry, sdk, context = recovery_entry
    sdk.organizations.getOrganization.side_effect = ConnectionError()
    await hass.config_entries.async_setup(entry.entry_id)
    assert entry.state is ConfigEntryState.SETUP_RETRY
    context.__aexit__.assert_awaited_once()


async def test_mt_recovery_readings(hass: HomeAssistant, recovery_entry):
    """A failed reading preserves prior data, but a successful empty poll replaces it."""
    entry, sdk, _ = recovery_entry
    assert await hass.config_entries.async_setup(entry.entry_id)
    (coordinator,) = hass.data[DOMAIN][entry.entry_id]["coordinators"].values()
    readings = sdk.sensor.getOrganizationSensorReadingsLatest
    readings.return_value = {"errors": ["unavailable"]}
    await coordinator.async_refresh()
    assert not coordinator.last_update_success
    assert isinstance(coordinator.last_exception, UpdateFailed)
    assert coordinator.success_rate < 100
    assert coordinator.data[SERIAL]["readings"][0][MT_SENSOR_TEMPERATURE] == {"celsius": 21.5}

    readings.return_value = []
    await coordinator.async_refresh()
    assert coordinator.last_update_success
    assert coordinator.data == {}
