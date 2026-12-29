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

    def get_devices(_org_id, *, networkIds=None, **_kwargs):  # noqa: N803 - Meraki SDK keyword.
        return [device for network in networkIds or inventory for device in inventory[network]]

    async def get_readings(_org_id, *, total_pages=1, **_kwargs):
        await asyncio.sleep(0)
        return rows if total_pages == "all" else rows[:page_size]

    async def get_gateways(*_args, **_kwargs):
        await asyncio.sleep(0)
        return []

    api.organizations.getOrganizationDevices.side_effect = get_devices
    readings_api = api.sensor.getOrganizationSensorReadingsLatest
    readings_api.side_effect = get_readings
    gateways_api = api.sensor.getOrganizationSensorGatewaysConnectionsLatest
    gateways_api.side_effect = get_gateways

    hubs = await org.async_create_network_hubs()
    by_network = {hub.network_id: hub for hub in hubs.values()}
    assert by_network.keys() == expected.keys()
    results = await asyncio.gather(*(hub.async_get_sensor_data() for hub in by_network.values()))
    for network, data in zip(by_network, results, strict=True):
        assert {
            serial: row["readings"][0][MT_SENSOR_TEMPERATURE] for serial, row in data.items()
        } == {serial: {"celsius": celsius} for serial, celsius in expected[network].items()}
    # Request count is the organisation API budget, not a timing benchmark.
    assert (readings_api.await_count, gateways_api.await_count) == (1, 1)


async def test_org_poll_coalescing_recovers_from_shared_failure(polling_org):
    """All waiters see the failed fetch, and the next caller can try again."""
    org, api = polling_org
    gateways_api = api.sensor.getOrganizationSensorGatewaysConnectionsLatest

    async def unavailable(*_args, **_kwargs):
        await asyncio.sleep(0)
        raise ConnectionError("synthetic failure")

    gateways_api.side_effect = unavailable
    results = await asyncio.gather(
        org.async_get_all_gateway_connections(),
        org.async_get_all_gateway_connections(),
        return_exceptions=True,
    )
    assert all(isinstance(result, ConnectionError) for result in results)
    assert gateways_api.await_count == 1

    gateways_api.side_effect = None
    gateways_api.return_value = {"items": [{"sensor": {"serial": "synthetic-mt"}, "rssi": -45}]}
    assert (await org.async_get_all_gateway_connections())["synthetic-mt"]["rssi"] == -45
    assert gateways_api.await_count == 2


async def test_org_poll_coalescing_isolates_waiter_cancellation(polling_org):
    """A cancelled refresh must not lose the result for another hub."""
    org, api = polling_org
    entered = asyncio.Event()
    release = asyncio.Event()
    serial = "synthetic-mt"
    readings_api = api.sensor.getOrganizationSensorReadingsLatest

    async def get_readings(*_args, **_kwargs):
        entered.set()
        await release.wait()
        return [_latest_temperature_row(serial, NETWORK_A, 21.5)]

    readings_api.side_effect = get_readings
    first = asyncio.create_task(org.async_get_all_sensor_readings())
    second = asyncio.create_task(org.async_get_all_sensor_readings())
    try:
        async with asyncio.timeout(5):
            await entered.wait()
            first.cancel()
            with pytest.raises(asyncio.CancelledError):
                await first
            release.set()
            assert serial in await second
            assert readings_api.await_count == 1
    finally:
        release.set()
        await asyncio.gather(first, second, return_exceptions=True)


async def test_org_poll_coalescing_cancels_shared_fetch_on_unload(polling_org, monkeypatch):
    """Unload cancels pending polls and discards cached gateway data."""
    org, api = polling_org
    monkeypatch.setattr(org, "_cache_now", lambda: 0.0)
    serial = "synthetic-mt-gateway"
    gateways_api = api.sensor.getOrganizationSensorGatewaysConnectionsLatest
    gateways_api.return_value = [{"sensor": {"serial": serial}, "rssi": -45}]
    assert (await org.async_get_all_gateway_connections())[serial]["rssi"] == -45
    entered = asyncio.Event()
    release = asyncio.Event()
    readings_api = api.sensor.getOrganizationSensorReadingsLatest

    async def get_readings(*_args, **_kwargs):
        entered.set()
        await release.wait()
        return [_latest_temperature_row("synthetic-mt-before-unload", NETWORK_A, 21.5)]

    readings_api.side_effect = get_readings
    poll = asyncio.create_task(org.async_get_all_sensor_readings())
    try:
        await asyncio.wait_for(entered.wait(), timeout=5)
        unload = asyncio.create_task(org.async_unload())
        try:
            with pytest.raises(asyncio.CancelledError):
                await asyncio.wait_for(asyncio.shield(poll), timeout=2)
        finally:
            release.set()
            await unload
    finally:
        release.set()
        await asyncio.gather(poll, return_exceptions=True)

    context = AsyncMock()
    context.__aenter__.return_value = api
    with patch("meraki.aio.AsyncDashboardAPI", return_value=context):
        assert await org.async_setup()
    readings_api.side_effect = None
    readings_api.return_value = [_latest_temperature_row("synthetic-mt-recovered", NETWORK_A, 22)]
    assert set(await org.async_get_all_sensor_readings()) == {"synthetic-mt-recovered"}
    assert readings_api.await_count == 2
    gateways_api.return_value = [{"sensor": {"serial": serial}, "rssi": -60}]
    assert (await org.async_get_all_gateway_connections())[serial]["rssi"] == -60


async def test_org_poll_coalescing_keeps_thirty_second_poll_cadence(polling_org):
    """Slow responses do not delay readings, and diagnostics last ten minutes."""
    org, api = polling_org
    serial = "synthetic-mt-cadence"
    device = (
        MerakiDeviceBuilder().as_mt_device().with_network_id(NETWORK_A).with_serial(serial).build()
    )

    def get_devices(_org_id, *, networkIds=None, **_kwargs):  # noqa: N803 - SDK keyword.
        return [device] if networkIds is None or NETWORK_A in networkIds else []

    api.organizations.getOrganizationDevices.side_effect = get_devices
    (hub,) = (await org.async_create_network_hubs()).values()
    clock = 0.0

    async def get_readings(*_args, **_kwargs):
        nonlocal clock
        clock += 7
        return [_latest_temperature_row(serial, NETWORK_A, 18 + clock / 30)]

    async def get_gateways(*_args, **_kwargs):
        nonlocal clock
        clock += 4
        return []

    readings_api = api.sensor.getOrganizationSensorReadingsLatest
    readings_api.side_effect = get_readings
    gateways_api = api.sensor.getOrganizationSensorGatewaysConnectionsLatest
    gateways_api.side_effect = get_gateways
    with patch.object(org, "_cache_now", side_effect=lambda: clock):
        for start in (0.0, 30.0, 60.0):
            clock = start
            assert serial in await hub.async_get_sensor_data()
        assert (readings_api.await_count, gateways_api.await_count) == (3, 1)

        # The first gateway request started at t=7, after the readings request.
        # At t=599, another readings fetch advances the gateway check to t=606.
        clock = 599.0
        assert serial in await hub.async_get_sensor_data()
        assert (readings_api.await_count, gateways_api.await_count) == (4, 1)

        clock = 607.0
        assert serial in await hub.async_get_sensor_data()
        assert gateways_api.await_count == 2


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
