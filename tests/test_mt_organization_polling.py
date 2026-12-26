"""Exercise organisation-wide polling through the MT network hubs."""

import asyncio
from collections.abc import AsyncIterator
from unittest.mock import AsyncMock, MagicMock, Mock, patch

import pytest
from homeassistant.core import HomeAssistant
from httpx import Response
from meraki.exceptions import APIError

from custom_components.meraki_dashboard.const import MT_SENSOR_TEMPERATURE
from custom_components.meraki_dashboard.hubs.organization import MerakiOrganizationHub
from tests.builders import HubBuilder, MerakiDeviceBuilder, SensorDataBuilder

NETWORK_A = "synthetic-network-a"
NETWORK_B = "synthetic-network-b"


def _latest_temperature_row(serial: str, network_id: str, celsius: float) -> dict[str, object]:
    """Put a builder's sample into the SDK's latest-readings shape."""
    sample = (
        SensorDataBuilder()
        .with_serial(serial)
        .with_network(network_id)
        .as_temperature(celsius)
        .build()
    )
    return {
        "serial": sample["serial"],
        "network": {"id": sample["networkId"]},
        "readings": [
            {
                "metric": sample["metric"],
                "ts": sample["ts"],
                MT_SENSOR_TEMPERATURE: {"celsius": sample["value"]},
            }
        ],
    }


@pytest.fixture
async def polling_org(
    hass: HomeAssistant,
) -> AsyncIterator[tuple[MerakiOrganizationHub, MagicMock]]:
    """Use real hubs and the shared limiter, with only the SDK replaced."""
    builder = (
        HubBuilder()
        .with_organization("synthetic-organisation")
        .add_network(NETWORK_A, "Synthetic network A", product_types=["sensor"])
        .add_network(NETWORK_B, "Synthetic network B", product_types=["sensor"])
    )
    api = builder.build_mock_api()
    api.sensor.getOrganizationSensorGatewaysConnectionsLatest = AsyncMock(return_value=[])
    context = AsyncMock()
    context.__aenter__.return_value = api
    hub = await builder.build_organization_hub(hass)
    try:
        with patch("meraki.aio.AsyncDashboardAPI", return_value=context):
            assert await hub.async_setup()
        yield hub, api
    finally:
        await hub.async_unload()


async def test_networks_share_one_organization_poll_without_losing_devices(polling_org):
    """Across the readings page limit, each hub still gets only its own devices and values."""
    org, api = polling_org
    # The vendor spec allows at most 1,000 readings rows per page. Put the
    # second network on the next page to detect a first-page-only fetch.
    page_size = 1_000
    expected = {
        NETWORK_A: {f"synthetic-mt-{i:04d}": 18.5 for i in range(page_size)},
        NETWORK_B: {"synthetic-mt-last": 24.25},
    }
    device_builder = MerakiDeviceBuilder().as_mt_device()
    inventory = {
        network: [
            device_builder.with_network_id(network).with_serial(serial).build() for serial in values
        ]
        for network, values in expected.items()
    }
    rows = [
        _latest_temperature_row(serial, network, celsius)
        for network, values in expected.items()
        for serial, celsius in values.items()
    ]

    def get_devices(_org_id, *, networkIds, **_kwargs):  # noqa: N803 - Meraki SDK keyword.
        return [device for network in networkIds for device in inventory[network]]

    def get_readings(_org_id, *, total_pages=1, **_kwargs):
        return rows if total_pages == "all" else rows[:page_size]

    api.organizations.getOrganizationDevices.side_effect = get_devices
    readings_api = api.sensor.getOrganizationSensorReadingsLatest
    readings_api.side_effect = get_readings

    hubs = await org.async_create_network_hubs()
    by_network = {hub.network_id: hub for hub in hubs.values()}
    assert by_network.keys() == expected.keys()
    for network, hub in by_network.items():
        data = await hub.async_get_sensor_data()
        assert {
            serial: row["readings"][0][MT_SENSOR_TEMPERATURE] for serial, row in data.items()
        } == {serial: {"celsius": celsius} for serial, celsius in expected[network].items()}
    # Request count is the organisation API budget, not a timing benchmark.
    assert readings_api.await_count == 1


@pytest.mark.parametrize(("retry_after", "expected_wait"), [("2", 2), ("NaN", 30), ("90", 30)])
async def test_organization_poll_recovers_after_rate_limit_retry_is_exhausted(
    polling_org, retry_after, expected_wait
):
    """Honour bounded Retry-After, then let the next poll recover from failure."""
    org, api = polling_org
    serial = "synthetic-mt-retry"
    row = _latest_temperature_row(serial, NETWORK_A, 21.5)
    response = Response(
        429, headers={"Retry-After": retry_after}, json={"errors": ["Too Many Requests"]}
    )
    error = APIError(
        {"tags": ["sensor"], "operation": "getOrganizationSensorReadingsLatest"}, response
    )
    readings_api = api.sensor.getOrganizationSensorReadingsLatest
    readings_api.side_effect = [error, error, [row]]

    # Replace only the organisation hub's sleep, not the limiter or event loop clock.
    retry_clock = Mock(wraps=asyncio, sleep=AsyncMock())
    with (
        patch("custom_components.meraki_dashboard.hubs.organization.asyncio", retry_clock),
        pytest.raises(APIError),
    ):
        await org.async_get_all_sensor_readings()
    retry_clock.sleep.assert_awaited_once_with(expected_wait)
    assert readings_api.await_count == 2

    recovered = await org.async_get_all_sensor_readings()
    assert recovered[serial]["readings"][0][MT_SENSOR_TEMPERATURE] == {"celsius": 21.5}
    assert readings_api.await_count == 3
