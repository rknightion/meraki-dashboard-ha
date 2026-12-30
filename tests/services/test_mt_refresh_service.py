"""Tests for MT refresh service."""

import logging
from datetime import UTC, datetime, timedelta
from unittest.mock import AsyncMock, Mock, call, patch

import pytest
from homeassistant.core import HomeAssistant
from meraki.exceptions import APIError
from pytest_homeassistant.common import MockConfigEntry, async_fire_time_changed

from custom_components.meraki_dashboard.const import (
    API_PRIORITY_LOW,
    CONF_API_KEY,
    CONF_AUTO_DISCOVERY,
    CONF_MT_REFRESH_ENABLED,
    CONF_MT_REFRESH_INTERVAL,
    CONF_ORGANIZATION_ID,
    DOMAIN,
    MT_REFRESH_COMMAND_INTERVAL,
    SENSOR_TYPE_MT,
)
from custom_components.meraki_dashboard.hubs.network import MerakiNetworkHub
from custom_components.meraki_dashboard.hubs.organization import MerakiOrganizationHub
from custom_components.meraki_dashboard.services.mt_refresh_service import (
    MTRefreshService,
)
from tests.builders import HubBuilder, MerakiDeviceBuilder


class TestMTRefreshService:
    """Test the MT refresh service."""

    @pytest.fixture
    def mock_network_hub(self):
        """Create a mock network hub."""
        hub = Mock()
        hub.network_name = "Test Network"
        hub.devices = [
            {"serial": "Q2XX-TEST-0001", "model": "MT15"},
            {"serial": "Q2XX-TEST-0002", "model": "MT40"},
            {"serial": "Q2XX-TEST-0003", "model": "MT14"},  # Not MT15/MT40
        ]
        hub.dashboard = Mock()
        return hub

    @pytest.fixture
    async def mt_refresh_service(self, hass: HomeAssistant, mock_network_hub) -> MTRefreshService:
        """Create an MT refresh service instance."""
        return MTRefreshService(hass, mock_network_hub)

    def test_init_default_interval(self, hass: HomeAssistant, mock_network_hub):
        """Test initialization with default interval."""
        service = MTRefreshService(hass, mock_network_hub)

        assert service.hass == hass
        assert service.network_hub == mock_network_hub
        assert service.dashboard == mock_network_hub.dashboard
        assert service._refresh_interval == MT_REFRESH_COMMAND_INTERVAL
        assert service._running is False
        assert service._batch_attempts == 0
        assert service._batch_successes == 0
        assert service._batch_failures == 0

    def test_init_custom_interval(self, hass: HomeAssistant, mock_network_hub):
        """Test initialization with custom interval."""
        service = MTRefreshService(hass, mock_network_hub, interval=15)

        assert service._refresh_interval == 15

    async def test_get_mt15_mt40_devices(
        self, mt_refresh_service: MTRefreshService, mock_network_hub
    ):
        """Test filtering MT15 and MT40 devices."""
        mt_devices = mt_refresh_service._get_mt15_mt40_devices()

        assert len(mt_devices) == 2
        assert all(d.get("model") in ("MT15", "MT40") for d in mt_devices)
        assert mt_devices[0]["serial"] == "Q2XX-TEST-0001"
        assert mt_devices[1]["serial"] == "Q2XX-TEST-0002"

    async def test_get_mt15_mt40_devices_empty(self, hass: HomeAssistant, mock_network_hub):
        """Test filtering when no MT15/MT40 devices exist."""
        mock_network_hub.devices = [
            {"serial": "Q2XX-TEST-0003", "model": "MT14"},
            {"serial": "Q2XX-TEST-0004", "model": "MT12"},
        ]
        service = MTRefreshService(hass, mock_network_hub)

        mt_devices = service._get_mt15_mt40_devices()

        assert len(mt_devices) == 0

    async def test_async_start_default_interval(self, hass: HomeAssistant, mock_network_hub):
        """Test starting the service with default interval."""
        service = MTRefreshService(hass, mock_network_hub)

        with patch.object(
            service, "_async_refresh_devices", new_callable=AsyncMock
        ) as mock_refresh:
            await service.async_start()

            assert service._running is True
            assert service._refresh_timer is not None
            assert service._refresh_interval == MT_REFRESH_COMMAND_INTERVAL
            mock_refresh.assert_called_once()

        # Cancel the scheduled interval timer so the HA harness does not flag a
        # lingering timer at teardown.
        await service.async_stop()

    async def test_async_start_custom_interval(self, hass: HomeAssistant, mock_network_hub):
        """Test starting the service with custom interval."""
        service = MTRefreshService(hass, mock_network_hub)

        with patch.object(
            service, "_async_refresh_devices", new_callable=AsyncMock
        ) as mock_refresh:
            await service.async_start(interval=10)

            assert service._running is True
            assert service._refresh_interval == 10
            mock_refresh.assert_called_once()

        # Cancel the scheduled interval timer so the HA harness does not flag a
        # lingering timer at teardown.
        await service.async_stop()

    async def test_async_start_already_running(self, hass: HomeAssistant, mock_network_hub):
        """Test starting the service when it's already running."""
        service = MTRefreshService(hass, mock_network_hub)
        service._running = True

        with patch.object(
            service, "_async_refresh_devices", new_callable=AsyncMock
        ) as mock_refresh:
            await service.async_start()

            # Should not call refresh again
            mock_refresh.assert_not_called()

    async def test_async_stop(self, hass: HomeAssistant, mock_network_hub):
        """Test stopping the service."""
        service = MTRefreshService(hass, mock_network_hub)

        with patch.object(service, "_async_refresh_devices", new_callable=AsyncMock):
            await service.async_start()
            assert service._running is True

            await service.async_stop()
            assert service._running is False
            assert service._refresh_timer is None

    async def test_async_stop_not_running(self, hass: HomeAssistant, mock_network_hub):
        """Test stopping the service when it's not running."""
        service = MTRefreshService(hass, mock_network_hub)
        service._running = False

        await service.async_stop()
        # Should not raise an error
        assert service._running is False

    # NOTE: The following tests were removed because the implementation changed
    # from per-device refresh to batch-based refresh using Action Batches API.
    # The old methods _send_refresh_command, _async_refresh_single_device, and
    # _handle_refresh_error no longer exist.

    async def test_async_refresh_devices(
        self, mt_refresh_service: MTRefreshService, mock_network_hub
    ):
        """Test refreshing all MT15/MT40 devices using batch API."""
        # Mock the organization hub for batch API
        org_hub = Mock()
        org_hub._api_key = "test_api_key"
        org_hub.organization_id = "test_org"
        org_hub.base_url = "https://api.meraki.com/api/v1"
        mock_network_hub.organization_hub = org_hub

        mt_refresh_service._running = True

        # Mock the _send_action_batch method to simulate successful batch
        async def mock_send_batch(devices):
            mt_refresh_service._batch_attempts += 1
            mt_refresh_service._batch_successes += 1

        with patch.object(mt_refresh_service, "_send_action_batch", side_effect=mock_send_batch):
            await mt_refresh_service._async_refresh_devices(datetime.now(UTC))

        # Should have attempted one batch with 2 devices (MT15 and MT40)
        assert mt_refresh_service._batch_attempts == 1
        assert mt_refresh_service._batch_successes == 1

    async def test_async_refresh_devices_not_running(
        self, mt_refresh_service: MTRefreshService, mock_network_hub
    ):
        """Test that refresh doesn't happen when service is not running."""
        mt_refresh_service._running = False
        await mt_refresh_service._async_refresh_devices(datetime.now(UTC))

        # Should not have attempted any batches
        assert mt_refresh_service._batch_attempts == 0

    async def test_async_refresh_devices_no_dashboard(self, hass: HomeAssistant, mock_network_hub):
        """Test refresh when dashboard is None."""
        mock_network_hub.dashboard = None
        service = MTRefreshService(hass, mock_network_hub)
        service._running = True

        await service._async_refresh_devices(datetime.now(UTC))

        # Should not crash, just return early
        assert service._batch_attempts == 0

    async def test_async_refresh_devices_no_mt_devices(self, hass: HomeAssistant, mock_network_hub):
        """Test refresh when no MT15/MT40 devices exist."""
        mock_network_hub.devices = [{"serial": "Q2XX-TEST-0003", "model": "MT14"}]
        service = MTRefreshService(hass, mock_network_hub)
        service._running = True

        await service._async_refresh_devices(datetime.now(UTC))

        # Should not attempt any refreshes
        assert service._batch_attempts == 0

    def test_gateway_unavailable_logs_debug_not_error(
        self, mt_refresh_service: MTRefreshService, caplog
    ):
        """The benign 'no suitable gateway' 400 must not log ERROR every cycle."""
        import logging

        body = '{"errors":["A suitable gateway was not available for sending this command."]}'

        with caplog.at_level(logging.DEBUG):
            mt_refresh_service._handle_batch_response(400, body)

        assert mt_refresh_service._batch_failures == 1
        assert mt_refresh_service._consecutive_gateway_failures == 1
        # No ERROR-level record for this benign, self-healing condition.
        assert not [r for r in caplog.records if r.levelno >= logging.ERROR]

    def test_gateway_unavailable_warns_once_after_threshold(
        self, mt_refresh_service: MTRefreshService, caplog
    ):
        """A sustained gateway outage warns exactly once, then stays quiet."""
        import logging

        from custom_components.meraki_dashboard.services.mt_refresh_service import (
            CONSECUTIVE_FAILURE_THRESHOLD,
        )

        body = '{"errors":["A suitable gateway was not available for sending this command."]}'

        with caplog.at_level(logging.WARNING):
            for _ in range(CONSECUTIVE_FAILURE_THRESHOLD + 5):
                mt_refresh_service._handle_batch_response(400, body)

        warnings = [r for r in caplog.records if r.levelno == logging.WARNING]
        assert len(warnings) == 1

    def test_non_gateway_failure_still_logs_error(
        self, mt_refresh_service: MTRefreshService, caplog
    ):
        """Genuine API errors (not the gateway case) still surface as ERROR."""
        import logging

        with caplog.at_level(logging.DEBUG):
            mt_refresh_service._handle_batch_response(403, '{"errors":["Invalid API key"]}')

        assert [r for r in caplog.records if r.levelno >= logging.ERROR]

    def test_batch_success_resets_gateway_streak(self, mt_refresh_service: MTRefreshService):
        """A successful batch clears the consecutive-failure streak."""
        body = '{"errors":["A suitable gateway was not available for sending this command."]}'

        mt_refresh_service._handle_batch_response(400, body)
        assert mt_refresh_service._consecutive_gateway_failures == 1

        mt_refresh_service._handle_batch_response(201, '{"id":"batch123"}')
        assert mt_refresh_service._consecutive_gateway_failures == 0
        assert mt_refresh_service._batch_successes == 1

    def test_is_running_property(self, mt_refresh_service: MTRefreshService):
        """Test is_running property."""
        assert mt_refresh_service.is_running is False

        mt_refresh_service._running = True
        assert mt_refresh_service.is_running is True

        mt_refresh_service._running = False
        assert mt_refresh_service.is_running is False


class TestMTRefreshServiceIntegration:
    """Integration tests for MT refresh service with network hub."""

    async def test_service_with_real_hub_setup(
        self, hass: HomeAssistant, mock_config_entry: MockConfigEntry
    ) -> None:
        """Refresh eligible devices on setup and on schedule, but not after unload."""
        network_id = "test-refresh-network"
        org_id = mock_config_entry.data[CONF_ORGANIZATION_ID]
        interval_seconds = 12
        entry = MockConfigEntry(
            domain=DOMAIN,
            data=mock_config_entry.data,
            options={
                CONF_AUTO_DISCOVERY: False,
                CONF_MT_REFRESH_ENABLED: True,
                CONF_MT_REFRESH_INTERVAL: interval_seconds,
            },
        )
        hub_builder = (
            HubBuilder()
            .with_organization(org_id)
            .with_api_key(entry.data[CONF_API_KEY])
            .add_network(network_id, "Test Network", product_types=["sensor"])
        )
        sdk = hub_builder.build_mock_api()
        network_hub = await hub_builder.build_network_hub(hass, network_id, SENSOR_TYPE_MT, entry)
        org_hub = network_hub.organization_hub
        devices = [
            MerakiDeviceBuilder()
            .as_mt_device()
            .with_model(model)
            .with_serial(serial)
            .with_network_id(network_id)
            .build()
            for model, serial in (("MT15", "TEST-REFRESH-MT15"), ("MT14", "TEST-REFRESH-MT14"))
        ]
        batch = sdk.organizations.createOrganizationActionBatch
        expected_batch = call(
            org_id,
            [
                {
                    "resource": "/devices/TEST-REFRESH-MT15/sensor/commands",
                    "operation": "create",
                    "body": {"operation": "refreshData"},
                }
            ],
            confirmed=True,
            synchronous=False,
        )
        step = timedelta(seconds=interval_seconds + 1)

        try:
            try:
                assert await network_hub.async_setup(initial_devices=devices)
                assert batch.await_args_list == [expected_batch]

                first_deadline = datetime.now(UTC) + step
                async_fire_time_changed(hass, first_deadline)
                await hass.async_block_till_done(wait_background_tasks=True)
                assert batch.await_args_list == [expected_batch, expected_batch]
            finally:
                await network_hub.async_unload()

            # Firing a time change does not advance the wall clock.
            async_fire_time_changed(hass, first_deadline + step)
            await hass.async_block_till_done(wait_background_tasks=True)
            assert batch.await_args_list == [expected_batch, expected_batch], (
                "Unexpected MT refresh after network hub unload"
            )
        finally:
            await org_hub.async_unload()

    async def test_concurrent_refresh_commands(self, hass: HomeAssistant) -> None:
        """Send one refresh batch to all ten devices."""
        serials = [f"Q2XX-TEST-{i:04d}" for i in range(10)]
        hub_builder = HubBuilder()
        sdk = hub_builder.build_mock_api()
        org_hub = await hub_builder.build_organization_hub(hass)
        mock_hub = Mock(
            network_name="Test Network",
            devices=[
                MerakiDeviceBuilder().as_mt_device().with_model("MT15").with_serial(serial).build()
                for serial in serials
            ],
            dashboard=sdk,
            organization_hub=org_hub,
        )
        service = MTRefreshService(hass, mock_hub)
        service._running = True

        try:
            await service._async_refresh_devices(datetime.now(UTC))

            batch = sdk.organizations.createOrganizationActionBatch
            batch.assert_awaited_once()
            assert batch.await_args is not None
            actions = batch.await_args.args[1]
            assert len(actions) == len(serials)
            assert {action["resource"] for action in actions} == {
                f"/devices/{serial}/sensor/commands" for serial in serials
            }
            assert service._batch_attempts == 1
            assert service._batch_successes == 1
        finally:
            await org_hub.async_unload()


def _make_fake_aiohttp_session() -> AsyncMock:
    """Build a fake aiohttp.ClientSession async context manager returning 201."""
    mock_response = AsyncMock()
    mock_response.status = 201
    mock_response.text = AsyncMock(return_value='{"id": "batch_1"}')

    post_cm = AsyncMock()
    post_cm.__aenter__.return_value = mock_response
    post_cm.__aexit__.return_value = None

    mock_session = Mock()
    mock_session.post.return_value = post_cm

    session_cm = AsyncMock()
    session_cm.__aenter__.return_value = mock_session
    session_cm.__aexit__.return_value = None
    return session_cm


def _build_refresh_harness(hass: HomeAssistant):
    """Build an org hub, MT network hub, and refresh service with builder fixtures."""
    network_id = "N_123456789"
    hub_builder = (
        HubBuilder()
        .with_organization("test_org_123", "Test Organization")
        .add_network(network_id, "Test Network", product_types=["sensor"])
    )
    config_entry = hub_builder.build_config_entry(hass)
    sdk = hub_builder.build_mock_api()
    sdk.organizations.createOrganizationActionBatch = AsyncMock(return_value={"id": "batch_1"})

    org_hub = MerakiOrganizationHub(
        hass=hass,
        api_key=config_entry.data[CONF_API_KEY],
        organization_id=config_entry.data[CONF_ORGANIZATION_ID],
        config_entry=config_entry,
    )
    org_hub.dashboard = sdk

    mt15 = (
        MerakiDeviceBuilder()
        .as_mt_device()
        .with_model("MT15")
        .with_serial("Q2XX-MT15-0001")
        .with_network_id(network_id)
        .build()
    )
    mt40 = (
        MerakiDeviceBuilder()
        .as_mt_device()
        .with_model("MT40")
        .with_serial("Q2XX-MT40-0002")
        .with_network_id(network_id)
        .build()
    )

    network_hub = MerakiNetworkHub(
        org_hub, network_id, "Test Network", SENSOR_TYPE_MT, config_entry
    )
    network_hub.devices = [mt15, mt40]
    service = network_hub.mt_refresh_service
    assert service is not None
    return org_hub, sdk, service


class TestMTRefreshServiceRateLimiterAndSession:
    """Regression tests pinning rate-limiter, API counter, and session reuse."""

    @pytest.fixture(autouse=True)
    def block_mt_action_batch(self):
        """Allow the real _send_action_batch to run in these regression tests."""
        yield

    async def test_mt_refresh_uses_rate_limiter_and_increments_api_counters(
        self, hass: HomeAssistant
    ):
        """MT fast-refresh must submit through the rate limiter and bump API counters."""
        org_hub, sdk, service = _build_refresh_harness(hass)
        service._running = True
        try:
            with (
                patch.object(
                    org_hub._rate_limiter,
                    "submit",
                    wraps=org_hub._rate_limiter.submit,
                ) as submit_spy,
                patch("aiohttp.ClientSession", return_value=_make_fake_aiohttp_session()),
            ):
                await service._async_refresh_devices(datetime.now(UTC))

            assert submit_spy.await_count == 1
            assert submit_spy.await_args is not None
            assert submit_spy.await_args.kwargs["priority"] == API_PRIORITY_LOW
            assert org_hub.total_api_calls == 1
            assert org_hub.api_calls_per_minute == 1
            assert sdk.organizations.createOrganizationActionBatch.await_count == 1
            assert sdk.organizations.createOrganizationActionBatch.await_args == call(
                "test_org_123",
                [
                    {
                        "resource": "/devices/Q2XX-MT15-0001/sensor/commands",
                        "operation": "create",
                        "body": {"operation": "refreshData"},
                    },
                    {
                        "resource": "/devices/Q2XX-MT40-0002/sensor/commands",
                        "operation": "create",
                        "body": {"operation": "refreshData"},
                    },
                ],
                confirmed=True,
                synchronous=False,
            )
            assert service._batch_attempts == 1
            assert service._batch_successes == 1
            assert service._batch_failures == 0
        finally:
            await service.async_stop()
            await org_hub.async_unload()

    async def test_mt_refresh_reuses_existing_session_across_ticks(self, hass: HomeAssistant):
        """Multiple MT fast-refresh ticks must reuse the SDK session, not create ClientSession."""
        org_hub, sdk, service = _build_refresh_harness(hass)
        service._running = True
        try:
            with patch(
                "aiohttp.ClientSession", return_value=_make_fake_aiohttp_session()
            ) as client_session_mock:
                await service._async_refresh_devices(datetime.now(UTC))
                await service._async_refresh_devices(datetime.now(UTC))

            assert client_session_mock.call_count == 0
            assert service.dashboard is org_hub.dashboard
            assert sdk.organizations.createOrganizationActionBatch.await_count == 2
            assert org_hub.total_api_calls == 2
            assert service._batch_attempts == 2
            assert service._batch_successes == 2
        finally:
            await service.async_stop()
            await org_hub.async_unload()


def _make_sdk_api_error(status: int, body: dict[str, object]) -> APIError:
    """Build a meraki.exceptions.APIError for a mocked HTTP error response."""
    response = Mock()
    response.status_code = status
    response.reason_phrase = "Error"
    response.json.return_value = body
    response.text = str(body)
    return APIError(
        {"tags": ["organizations"], "operation": "createOrganizationActionBatch"}, response
    )


class TestMTRefreshServiceErrorIsolation:
    """Tests for SDK error translation and per-network isolation."""

    async def test_gateway_unavailable_sdk_error_then_success(self, hass: HomeAssistant, caplog):
        """A gateway failure stays quiet and the next batch succeeds without losing diagnostics."""
        org_hub, sdk, service = _build_refresh_harness(hass)
        sdk.organizations.createOrganizationActionBatch.side_effect = [
            _make_sdk_api_error(
                400,
                {"errors": ["A suitable gateway was not available for sending this command."]},
            ),
            {"id": "batch_recovered"},
        ]

        with caplog.at_level(logging.DEBUG):
            try:
                await service.async_start()

                assert org_hub.total_api_calls == 0
                assert org_hub.failed_api_calls == 1
                assert service._batch_attempts == 1
                assert service._batch_failures == 1
                assert service._consecutive_gateway_failures == 1

                await service._async_refresh_devices()

                assert org_hub.total_api_calls == 1
                assert org_hub.failed_api_calls == 1
                assert service._consecutive_gateway_failures == 0
            finally:
                await service.async_stop()
                await org_hub.async_unload()

        assert not [r for r in caplog.records if r.levelno >= logging.ERROR]
        assert "2 attempts, 1 successful, 1 failed" in caplog.text

    async def test_per_network_failure_isolation_on_shared_org_hub(self, hass: HomeAssistant):
        """A failure in one network's batch does not block another network on the same org hub."""
        net1_id = "N_111111111"
        net2_id = "N_222222222"
        hub_builder = (
            HubBuilder()
            .with_organization("test_org_123", "Test Organization")
            .add_network(net1_id, "Network One", product_types=["sensor"])
            .add_network(net2_id, "Network Two", product_types=["sensor"])
        )
        config_entry = hub_builder.build_config_entry(hass)
        sdk = hub_builder.build_mock_api()
        sdk.organizations.createOrganizationActionBatch = AsyncMock(
            side_effect=[
                _make_sdk_api_error(500, {"errors": ["Internal error"]}),
                {"id": "batch_net2"},
            ]
        )

        org_hub = MerakiOrganizationHub(
            hass=hass,
            api_key=config_entry.data[CONF_API_KEY],
            organization_id=config_entry.data[CONF_ORGANIZATION_ID],
            config_entry=config_entry,
        )
        org_hub.dashboard = sdk

        dev1 = (
            MerakiDeviceBuilder()
            .as_mt_device()
            .with_model("MT15")
            .with_serial("Q2XX-NET1-0001")
            .with_network_id(net1_id)
            .build()
        )
        dev2 = (
            MerakiDeviceBuilder()
            .as_mt_device()
            .with_model("MT40")
            .with_serial("Q2XX-NET2-0002")
            .with_network_id(net2_id)
            .build()
        )

        net1_hub = MerakiNetworkHub(org_hub, net1_id, "Network One", SENSOR_TYPE_MT, config_entry)
        net1_hub.devices = [dev1]
        net2_hub = MerakiNetworkHub(org_hub, net2_id, "Network Two", SENSOR_TYPE_MT, config_entry)
        net2_hub.devices = [dev2]

        svc1 = net1_hub.mt_refresh_service
        svc2 = net2_hub.mt_refresh_service
        assert svc1 is not None
        assert svc2 is not None
        svc1._running = True
        svc2._running = True

        try:
            await svc1._async_refresh_devices(datetime.now(UTC))
            await svc2._async_refresh_devices(datetime.now(UTC))

            assert svc1._batch_attempts == 1
            assert svc1._batch_failures == 1
            assert svc1._batch_successes == 0
            assert svc2._batch_attempts == 1
            assert svc2._batch_failures == 0
            assert svc2._batch_successes == 1
            assert org_hub.failed_api_calls == 1
            assert org_hub.total_api_calls == 1
        finally:
            await svc1.async_stop()
            await svc2.async_stop()
            await org_hub.async_unload()
