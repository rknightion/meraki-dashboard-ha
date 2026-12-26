"""Exercise Home Assistant recovery with only the Meraki SDK replaced."""

import asyncio
from datetime import UTC, datetime, timedelta
from itertools import count
from unittest.mock import AsyncMock, patch

import pytest
from homeassistant.config_entries import SOURCE_REAUTH, ConfigEntryState
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import UpdateFailed
from pytest_homeassistant.common import MockConfigEntry

from custom_components.meraki_dashboard.config_flow import MerakiDashboardConfigFlow
from custom_components.meraki_dashboard.const import (
    CONF_HUB_DISCOVERY_INTERVALS,
    CONF_SELECTED_DEVICES,
    DOMAIN,
    MT_SENSOR_TEMPERATURE,
    SENSOR_TYPE_MT,
)
from custom_components.meraki_dashboard.hubs.organization import MerakiOrganizationHub
from tests.builders import HubBuilder, MerakiDeviceBuilder, SensorDataBuilder

SERIAL = "SYNTHETIC-MT-RECOVERY"
NETWORK = "synthetic-network"


@pytest.fixture
async def recovery_entry(hass: HomeAssistant, enable_custom_integrations: None):
    """Provide an unloaded entry and advance beyond the cache lifetime between polls."""
    builder = HubBuilder().with_organization("synthetic-organisation").add_network(NETWORK)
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
        MerakiDeviceBuilder().as_mt_device().with_serial(SERIAL).with_network_id(NETWORK).build()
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


async def test_mt_inventory_retry_then_recovers(hass: HomeAssistant, recovery_entry):
    """An SDK error payload is not an empty inventory; Home Assistant must retry."""
    entry, sdk, context = recovery_entry
    inventory_api = sdk.organizations.getOrganizationDevices
    devices = inventory_api.return_value
    inventory_api.return_value = {"errors": ["synthetic inventory failure"]}

    await hass.config_entries.async_setup(entry.entry_id)
    assert entry.state is ConfigEntryState.SETUP_RETRY
    assert entry.entry_id not in hass.data.get(DOMAIN, {})
    context.__aexit__.assert_awaited_once()

    inventory_api.return_value = devices
    assert await hass.config_entries.async_reload(entry.entry_id)
    assert entry.state is ConfigEntryState.LOADED
    (hub,) = hass.data[DOMAIN][entry.entry_id]["network_hubs"].values()
    assert [device["serial"] for device in hub.devices] == [SERIAL]


async def test_mt_inventory_shared_by_setup_and_rediscovery(hass: HomeAssistant, recovery_entry):
    """Setup and overlapping rediscovery misses each use one org-wide SDK invocation."""
    entry, sdk, _ = recovery_entry
    second_network = "synthetic-network-second"
    empty_network = "synthetic-network-empty"
    serial_b = "SYNTHETIC-MT-SECOND"
    network_builder = HubBuilder().add_network(second_network).add_network(empty_network)
    sdk.organizations.getOrganizationNetworks.return_value.extend(
        network_builder.build_mock_api().organizations.getOrganizationNetworks.return_value
    )
    hass.config_entries.async_update_entry(
        entry,
        options={
            **entry.options,
            CONF_SELECTED_DEVICES: [SERIAL, serial_b],
            CONF_HUB_DISCOVERY_INTERVALS: {
                f"{NETWORK}_{SENSOR_TYPE_MT}": 120,
                f"{second_network}_{SENSOR_TYPE_MT}": 180,
            },
        },
    )
    devices = [
        *sdk.organizations.getOrganizationDevices.return_value,
        MerakiDeviceBuilder()
        .as_mt_device()
        .with_network_id(second_network)
        .with_serial(serial_b)
        .build(),
        MerakiDeviceBuilder()
        .as_mt_device()
        .with_network_id(NETWORK)
        .with_serial("synthetic-mt-excluded")
        .build(),
    ]

    async def get_devices(_org_id, **kwargs):
        await asyncio.sleep(0)
        network_ids = kwargs.get("networkIds")
        return [
            device.copy()
            for device in devices
            if not network_ids or device["networkId"] in network_ids
        ]

    inventory_api = sdk.organizations.getOrganizationDevices
    inventory_api.side_effect = get_devices
    assert await hass.config_entries.async_setup(entry.entry_id)
    hubs = hass.data[DOMAIN][entry.entry_id]["network_hubs"].values()
    by_network = {hub.network_id: hub for hub in hubs}
    assert {
        network: [(device["serial"], device["network_id"]) for device in hub.devices]
        for network, hub in by_network.items()
    } == {NETWORK: [(SERIAL, NETWORK)], second_network: [(serial_b, second_network)]}
    inventory_api.assert_awaited_once_with(
        entry.data["organization_id"], productTypes=["sensor"], perPage=1000, total_pages="all"
    )

    inventory_api.reset_mock()
    devices[0]["name"] = "Rediscovered sensor"
    devices[1]["name"] = "Rediscovered second sensor"
    later = datetime.now(UTC) + timedelta(seconds=200)
    with (
        patch(
            "custom_components.meraki_dashboard.hubs.network.datetime", wraps=datetime
        ) as hub_clock,
        patch(
            "custom_components.meraki_dashboard.utils.cache.datetime", wraps=datetime
        ) as cache_clock,
    ):
        hub_clock.now.return_value = cache_clock.now.return_value = later
        await asyncio.gather(*(hub._async_discover_devices() for hub in hubs))

    assert [device["name"] for device in by_network[NETWORK].devices] == ["Rediscovered sensor"]
    assert [device["name"] for device in by_network[second_network].devices] == [
        "Rediscovered second sensor"
    ]
    inventory_api.assert_awaited_once_with(
        entry.data["organization_id"], productTypes=["sensor"], perPage=1000, total_pages="all"
    )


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
