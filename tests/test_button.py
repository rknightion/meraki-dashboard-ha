"""Test Meraki Dashboard button entities."""

import asyncio
from datetime import UTC, datetime, timedelta
from typing import Any, cast
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from freezegun import freeze_time
from homeassistant.components.button.const import DATA_COMPONENT, ButtonService
from homeassistant.components.button.const import DOMAIN as BUTTON_DOMAIN
from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import ATTR_ENTITY_ID, Platform
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import entity_registry as er
from homeassistant.setup import async_setup_component
from pytest_homeassistant.common import MockConfigEntry, async_fire_time_changed

from custom_components.meraki_dashboard.button import (
    MerakiDiscoverDevicesButton,
    MerakiUpdateSensorDataButton,
    async_setup_entry,
)
from custom_components.meraki_dashboard.config_flow import MerakiDashboardConfigFlow
from custom_components.meraki_dashboard.const import (
    CONF_AUTO_DISCOVERY,
    CONF_MT_REFRESH_ENABLED,
    DEFAULT_BASE_URL,
    DOMAIN,
    MT_SENSOR_SIGNAL_STRENGTH,
    MT_SENSOR_TEMPERATURE,
    SENSOR_TYPE_MT,
)
from custom_components.meraki_dashboard.coordinator import MerakiSensorCoordinator
from custom_components.meraki_dashboard.hubs.network import MerakiNetworkHub
from custom_components.meraki_dashboard.hubs.organization import MerakiOrganizationHub
from custom_components.meraki_dashboard.types import MerakiDeviceData
from tests.builders import HubBuilder, MerakiDeviceBuilder, SensorDataBuilder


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

    async def test_press_handles_coordinator_addition_during_refresh(
        self, mock_org_hub, mock_config_entry, hass
    ):
        """Adding a coordinator while awaiting a refresh does not raise RuntimeError."""
        mock_org_hub.hass = hass
        entry_data: dict[str, dict[str, MagicMock]] = {"coordinators": {}}
        hass.data[DOMAIN] = {mock_config_entry.entry_id: entry_data}

        started = asyncio.Event()
        release = asyncio.Event()

        async def blocking_refresh() -> bool:
            started.set()
            await release.wait()
            return True

        coord1 = MagicMock()
        coord1.async_request_manual_refresh = AsyncMock(side_effect=blocking_refresh)
        coord_existing = MagicMock()
        coord_existing.async_request_manual_refresh = AsyncMock(return_value=True)
        coord_added = MagicMock()
        coord_added.async_request_manual_refresh = AsyncMock(return_value=True)
        entry_data["coordinators"]["coord1"] = coord1
        entry_data["coordinators"]["coord_existing"] = coord_existing

        button = MerakiUpdateSensorDataButton(mock_org_hub, mock_config_entry)
        press_task = hass.async_create_task(button.async_press(), eager_start=True)
        await started.wait()

        # Simulate runtime discovery adding a coordinator while coord1 refresh is in flight.
        entry_data["coordinators"]["coord_added"] = coord_added
        release.set()

        await asyncio.wait_for(press_task, timeout=2)
        coord1.async_request_manual_refresh.assert_awaited_once()
        coord_existing.async_request_manual_refresh.assert_awaited_once()
        coord_added.async_request_manual_refresh.assert_not_awaited()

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

    @pytest.mark.usefixtures("enable_custom_integrations")
    @pytest.mark.parametrize("with_existing_hub", [True, False])
    async def test_manual_discovery_throttles_repeated_presses_before_inventory_fetch(
        self, hass: HomeAssistant, with_existing_hub: bool
    ):
        """Repeated presses within 30 seconds do not issue organization inventory API calls."""
        network_id = "synthetic-network-throttle"
        existing_device = (
            MerakiDeviceBuilder()
            .as_mt_device()
            .with_model("MT11")
            .with_serial("SYNTHETIC-MT-THROTTLE-1")
            .with_network_id(network_id)
            .build()
        )
        added_device = (
            MerakiDeviceBuilder()
            .as_mt_device()
            .with_model("MT11")
            .with_serial("SYNTHETIC-MT-THROTTLE-2")
            .with_network_id(network_id)
            .build()
        )
        builder = HubBuilder().with_organization("synthetic-organisation").add_network(network_id)
        sdk = builder.build_mock_api()
        initial_devices = [existing_device] if with_existing_hub else []
        sdk.organizations.getOrganizationDevices.return_value = initial_devices
        sdk.sensor.getOrganizationSensorGatewaysConnectionsLatest = AsyncMock(return_value=[])
        sdk.sensor.getOrganizationSensorReadingsLatest.return_value = []

        config = builder.build_config_entry(hass)
        options = dict(config.options)
        options[CONF_AUTO_DISCOVERY] = False
        options[CONF_MT_REFRESH_ENABLED] = False
        entry = MockConfigEntry(
            domain=DOMAIN,
            data=dict(config.data),
            options=options,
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

                discover_button_id = er.async_get(hass).async_get_entity_id(
                    Platform.BUTTON, DOMAIN, f"{entry.entry_id}_discover_devices"
                )
                assert discover_button_id is not None

                sdk.organizations.getOrganizationDevices.reset_mock()
                sdk.organizations.getOrganizationDevices.return_value = [
                    *initial_devices,
                    added_device,
                ]

                with freeze_time(
                    datetime.now(UTC) + timedelta(seconds=5), real_asyncio=True
                ) as clock:
                    # Press within 30s of setup: throttled before calling getOrganizationDevices.
                    await hass.services.async_call(
                        BUTTON_DOMAIN,
                        ButtonService.PRESS,
                        {ATTR_ENTITY_ID: discover_button_id},
                        blocking=True,
                    )
                    await hass.async_block_till_done()
                    assert sdk.organizations.getOrganizationDevices.await_count == 0

                    # Press after 30s: performs exactly one organization-wide inventory fetch.
                    clock.tick(timedelta(seconds=60))
                    await hass.services.async_call(
                        BUTTON_DOMAIN,
                        ButtonService.PRESS,
                        {ATTR_ENTITY_ID: discover_button_id},
                        blocking=True,
                    )
                    await hass.async_block_till_done()
                    assert sdk.organizations.getOrganizationDevices.await_count == 1

                    # Repeat press within 30s of the completed discovery: zero extra API calls.
                    clock.tick(timedelta(seconds=10))
                    await hass.services.async_call(
                        BUTTON_DOMAIN,
                        ButtonService.PRESS,
                        {ATTR_ENTITY_ID: discover_button_id},
                        blocking=True,
                    )
                    await hass.async_block_till_done()
                    assert sdk.organizations.getOrganizationDevices.await_count == 1
        finally:
            if entry.state is ConfigEntryState.LOADED:
                assert await hass.config_entries.async_unload(entry.entry_id)
                await hass.async_block_till_done()

    @pytest.mark.usefixtures("enable_custom_integrations")
    async def test_manual_discovery_coalesces_concurrent_presses(self, hass: HomeAssistant):
        """Concurrent presses share a single in-flight discovery and one inventory request."""
        network_id = "synthetic-network-concurrent"
        existing_device = (
            MerakiDeviceBuilder()
            .as_mt_device()
            .with_model("MT11")
            .with_serial("SYNTHETIC-MT-CONCURRENT-1")
            .with_network_id(network_id)
            .build()
        )
        added_device = (
            MerakiDeviceBuilder()
            .as_mt_device()
            .with_model("MT11")
            .with_serial("SYNTHETIC-MT-CONCURRENT-2")
            .with_network_id(network_id)
            .build()
        )
        builder = HubBuilder().with_organization("synthetic-organisation").add_network(network_id)
        sdk = builder.build_mock_api()
        sdk.organizations.getOrganizationDevices.return_value = [existing_device]
        sdk.sensor.getOrganizationSensorGatewaysConnectionsLatest = AsyncMock(return_value=[])
        temp = (
            SensorDataBuilder()
            .with_serial(added_device["serial"])
            .with_metric(MT_SENSOR_TEMPERATURE)
            .with_current_timestamp()
        )
        sdk.sensor.getOrganizationSensorReadingsLatest.return_value = [
            temp.build_api_device(temp.build_api_reading(celsius=20.0))
        ]

        config = builder.build_config_entry(hass)
        options = dict(config.options)
        options[CONF_AUTO_DISCOVERY] = False
        options[CONF_MT_REFRESH_ENABLED] = False
        entry = MockConfigEntry(
            domain=DOMAIN,
            data=dict(config.data),
            options=options,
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

                discover_button_id = er.async_get(hass).async_get_entity_id(
                    Platform.BUTTON, DOMAIN, f"{entry.entry_id}_discover_devices"
                )
                assert discover_button_id is not None

                sdk.organizations.getOrganizationDevices.reset_mock()

                entered = asyncio.Event()
                release = asyncio.Event()

                async def _slow_inventory(*_args, **_kwargs):
                    entered.set()
                    await release.wait()
                    return [existing_device, added_device]

                sdk.organizations.getOrganizationDevices.side_effect = _slow_inventory

                with freeze_time(datetime.now(UTC) + timedelta(minutes=1), real_asyncio=True):
                    press_one = hass.async_create_task(
                        hass.services.async_call(
                            BUTTON_DOMAIN,
                            ButtonService.PRESS,
                            {ATTR_ENTITY_ID: discover_button_id},
                            blocking=True,
                        )
                    )
                    await asyncio.wait_for(entered.wait(), timeout=2)

                    press_two = hass.async_create_task(
                        hass.services.async_call(
                            BUTTON_DOMAIN,
                            ButtonService.PRESS,
                            {ATTR_ENTITY_ID: discover_button_id},
                            blocking=True,
                        )
                    )
                    await asyncio.sleep(0)
                    release.set()

                    await asyncio.wait_for(asyncio.gather(press_one, press_two), timeout=5)
                    await hass.async_block_till_done()

                assert sdk.organizations.getOrganizationDevices.await_count == 1
                hub = hass.data[DOMAIN][entry.entry_id]["network_hubs"][
                    f"{network_id}_{SENSOR_TYPE_MT}"
                ]
                assert {device["serial"] for device in hub.devices} == {
                    existing_device["serial"],
                    added_device["serial"],
                }
        finally:
            if entry.state is ConfigEntryState.LOADED:
                assert await hass.config_entries.async_unload(entry.entry_id)
                await hass.async_block_till_done()

    @pytest.mark.usefixtures("enable_custom_integrations")
    async def test_manual_discovery_cancelled_and_awaited_before_unload(self, hass: HomeAssistant):
        """Unloading while manual discovery is in flight cancels it before hubs unload."""
        existing_network = "synthetic-network-unload-existing"
        untracked_network = "synthetic-network-unload-new"
        existing_device = (
            MerakiDeviceBuilder()
            .as_mt_device()
            .with_model("MT11")
            .with_serial("SYNTHETIC-MT-UNLOAD-1")
            .with_network_id(existing_network)
            .build()
        )
        added_mt40 = (
            MerakiDeviceBuilder()
            .as_mt_device()
            .with_model("MT40")
            .with_serial("SYNTHETIC-MT-UNLOAD-2")
            .with_network_id(untracked_network)
            .build()
        )
        builder = (
            HubBuilder()
            .with_organization("synthetic-organisation")
            .add_network(existing_network)
            .add_network(untracked_network)
        )
        sdk = builder.build_mock_api()
        sdk.organizations.getOrganizationDevices.return_value = [existing_device]
        sdk.sensor.getOrganizationSensorGatewaysConnectionsLatest = AsyncMock(return_value=[])
        sdk.sensor.getOrganizationSensorReadingsLatest.return_value = []

        config = builder.build_config_entry(hass)
        options = dict(config.options)
        options[CONF_AUTO_DISCOVERY] = False
        options[CONF_MT_REFRESH_ENABLED] = True
        entry = MockConfigEntry(
            domain=DOMAIN,
            data=dict(config.data),
            options=options,
            version=MerakiDashboardConfigFlow.VERSION,
            minor_version=MerakiDashboardConfigFlow.MINOR_VERSION,
        )
        entry.add_to_hass(hass)
        context = AsyncMock()
        context.__aenter__.return_value = sdk
        context.__aexit__.return_value = None

        release = asyncio.Event()
        press_task: asyncio.Task[None] | None = None
        unload_task: asyncio.Task[bool] | None = None
        try:
            with patch("meraki.aio.AsyncDashboardAPI", return_value=context):
                assert await hass.config_entries.async_setup(entry.entry_id)
                await hass.async_block_till_done()

                discover_button_id = er.async_get(hass).async_get_entity_id(
                    Platform.BUTTON, DOMAIN, f"{entry.entry_id}_discover_devices"
                )
                assert discover_button_id is not None

                org_hub = hass.data[DOMAIN][entry.entry_id]["organization_hub"]
                existing_hub = hass.data[DOMAIN][entry.entry_id]["network_hubs"][
                    f"{existing_network}_{SENSOR_TYPE_MT}"
                ]

                events: list[str] = []
                create_hubs_calls = 0
                discovery_task: asyncio.Task[None] | None = None
                orig_create_hubs = org_hub.async_create_network_hubs
                orig_org_unload = org_hub.async_unload
                orig_hub_unload = existing_hub.async_unload

                async def _spy_create_hubs(*args, **kwargs):
                    nonlocal create_hubs_calls
                    create_hubs_calls += 1
                    events.append("create_hubs")
                    return await orig_create_hubs(*args, **kwargs)

                async def _spy_org_unload():
                    assert discovery_task is not None
                    events.append(
                        "org_unload_after_cancel"
                        if discovery_task.done() and discovery_task.cancelled()
                        else "org_unload_while_discovery_running"
                    )
                    return await orig_org_unload()

                async def _spy_hub_unload():
                    assert discovery_task is not None
                    events.append(
                        "hub_unload_after_cancel"
                        if discovery_task.done() and discovery_task.cancelled()
                        else "hub_unload_while_discovery_running"
                    )
                    return await orig_hub_unload()

                org_hub.async_create_network_hubs = _spy_create_hubs
                org_hub.async_unload = _spy_org_unload
                existing_hub.async_unload = _spy_hub_unload

                entered = asyncio.Event()

                async def _slow_inventory(*_args, **_kwargs):
                    entered.set()
                    await release.wait()
                    return [existing_device, added_mt40]

                sdk.organizations.getOrganizationDevices.side_effect = _slow_inventory

                with freeze_time(datetime.now(UTC) + timedelta(minutes=1), real_asyncio=True):
                    press_task = hass.async_create_task(
                        hass.services.async_call(
                            BUTTON_DOMAIN,
                            ButtonService.PRESS,
                            {ATTR_ENTITY_ID: discover_button_id},
                            blocking=True,
                        )
                    )
                    await asyncio.wait_for(entered.wait(), timeout=2)

                    tracked_tasks = list(hass.data[DOMAIN][entry.entry_id]["tasks"])
                    assert len(tracked_tasks) == 1
                    discovery_task = tracked_tasks[0]
                    assert not discovery_task.done()

                    unload_task = hass.async_create_task(
                        hass.config_entries.async_unload(entry.entry_id)
                    )

                    # Discovery must be cancelled and unwound before the blocked SDK call returns.
                    with pytest.raises(asyncio.CancelledError):
                        await asyncio.wait_for(asyncio.shield(press_task), timeout=2)
                    assert discovery_task.done() and discovery_task.cancelled()

                    release.set()
                    assert await asyncio.wait_for(unload_task, timeout=5)
                    await hass.async_block_till_done()

                assert events == ["org_unload_after_cancel", "hub_unload_after_cancel"]
                assert create_hubs_calls == 0
                assert org_hub.network_hubs == {}
                assert entry.entry_id not in hass.data.get(DOMAIN, {})
        finally:
            release.set()
            if press_task is not None:
                await asyncio.gather(press_task, return_exceptions=True)
            if unload_task is not None and not unload_task.done():
                await asyncio.gather(unload_task, return_exceptions=True)
            if entry.state is ConfigEntryState.LOADED:
                assert await hass.config_entries.async_unload(entry.entry_id)
                await hass.async_block_till_done()

    @pytest.mark.usefixtures("enable_custom_integrations")
    async def test_manual_discovery_shares_single_readings_fetch_across_multiple_networks(
        self, hass: HomeAssistant, monkeypatch: pytest.MonkeyPatch
    ):
        """One discovery pass refreshes both MT caches once across all hubs."""
        monkeypatch.setattr(MerakiOrganizationHub, "_cache_now", lambda _hub: 0.0)
        existing_net_1 = "synthetic-network-existing-1"
        existing_net_2 = "synthetic-network-existing-2"
        empty_net_1 = "synthetic-network-empty-1"
        empty_net_2 = "synthetic-network-empty-2"

        existing_dev_1 = (
            MerakiDeviceBuilder()
            .as_mt_device()
            .with_model("MT11")
            .with_serial("SYNTHETIC-MT-MULTI-EX1")
            .with_network_id(existing_net_1)
            .build()
        )
        existing_dev_2 = (
            MerakiDeviceBuilder()
            .as_mt_device()
            .with_model("MT11")
            .with_serial("SYNTHETIC-MT-MULTI-EX2")
            .with_network_id(existing_net_2)
            .build()
        )
        added_existing_1 = (
            MerakiDeviceBuilder()
            .as_mt_device()
            .with_model("MT11")
            .with_serial("SYNTHETIC-MT-MULTI-NEW1")
            .with_network_id(existing_net_1)
            .build()
        )
        added_existing_2 = (
            MerakiDeviceBuilder()
            .as_mt_device()
            .with_model("MT11")
            .with_serial("SYNTHETIC-MT-MULTI-NEW2")
            .with_network_id(existing_net_2)
            .build()
        )
        added_empty_1 = (
            MerakiDeviceBuilder()
            .as_mt_device()
            .with_model("MT11")
            .with_serial("SYNTHETIC-MT-MULTI-EMPTY1")
            .with_network_id(empty_net_1)
            .build()
        )
        added_empty_2 = (
            MerakiDeviceBuilder()
            .as_mt_device()
            .with_model("MT11")
            .with_serial("SYNTHETIC-MT-MULTI-EMPTY2")
            .with_network_id(empty_net_2)
            .build()
        )

        builder = (
            HubBuilder()
            .with_organization("synthetic-organisation")
            .add_network(existing_net_1, "Existing 1")
            .add_network(existing_net_2, "Existing 2")
            .add_network(empty_net_1, "Empty 1")
            .add_network(empty_net_2, "Empty 2")
        )
        sdk = builder.build_mock_api()
        sdk.organizations.getOrganizationDevices.return_value = [existing_dev_1, existing_dev_2]
        gateways_api = AsyncMock(return_value=[])
        sdk.sensor.getOrganizationSensorGatewaysConnectionsLatest = gateways_api

        def _reading_row(serial: str, celsius: float) -> dict[str, Any]:
            sb = (
                SensorDataBuilder()
                .with_serial(serial)
                .with_metric(MT_SENSOR_TEMPERATURE)
                .with_current_timestamp()
            )
            return sb.build_api_device(sb.build_api_reading(celsius=celsius))

        sdk.sensor.getOrganizationSensorReadingsLatest.return_value = [
            _reading_row(existing_dev_1["serial"], 20.0),
            _reading_row(existing_dev_2["serial"], 20.5),
        ]

        config = builder.build_config_entry(hass)
        options = dict(config.options)
        options[CONF_AUTO_DISCOVERY] = False
        options[CONF_MT_REFRESH_ENABLED] = False
        entry = MockConfigEntry(
            domain=DOMAIN,
            data=dict(config.data),
            options=options,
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

                discover_button_id = er.async_get(hass).async_get_entity_id(
                    Platform.BUTTON, DOMAIN, f"{entry.entry_id}_discover_devices"
                )
                assert discover_button_id is not None

                sdk.sensor.getOrganizationSensorReadingsLatest.reset_mock()
                sdk.organizations.getOrganizationDevices.return_value = [
                    existing_dev_1,
                    existing_dev_2,
                    added_existing_1,
                    added_existing_2,
                    added_empty_1,
                    added_empty_2,
                ]
                sdk.sensor.getOrganizationSensorReadingsLatest.return_value = [
                    _reading_row(existing_dev_1["serial"], 21.9),
                    _reading_row(existing_dev_2["serial"], 22.1),
                    _reading_row(added_existing_1["serial"], 23.5),
                    _reading_row(added_existing_2["serial"], 24.5),
                    _reading_row(added_empty_1["serial"], 25.5),
                    _reading_row(added_empty_2["serial"], 26.5),
                ]
                gateways_api.reset_mock()
                gateways_api.return_value = [
                    {"sensor": {"serial": added_empty_2["serial"]}, "rssi": -45}
                ]

                with freeze_time(
                    datetime.now(UTC) + timedelta(minutes=1),
                    real_asyncio=True,
                    tick=True,
                ):
                    await hass.services.async_call(
                        BUTTON_DOMAIN,
                        ButtonService.PRESS,
                        {ATTR_ENTITY_ID: discover_button_id},
                        blocking=True,
                    )
                    await hass.async_block_till_done()

                assert sdk.sensor.getOrganizationSensorReadingsLatest.await_count == 1
                assert gateways_api.await_count == 1

                entity_registry = er.async_get(hass)
                rssi_id = entity_registry.async_get_entity_id(
                    Platform.SENSOR,
                    DOMAIN,
                    f"{entry.entry_id}_{added_empty_2['serial']}_{MT_SENSOR_SIGNAL_STRENGTH}",
                )
                assert rssi_id is not None
                rssi_state = hass.states.get(rssi_id)
                assert rssi_state is not None
                assert rssi_state.state == "-45"
                expected_temps = {
                    existing_dev_1["serial"]: "21.9",
                    existing_dev_2["serial"]: "22.1",
                    added_existing_1["serial"]: "23.5",
                    added_existing_2["serial"]: "24.5",
                    added_empty_1["serial"]: "25.5",
                    added_empty_2["serial"]: "26.5",
                }
                for serial, expected_state in expected_temps.items():
                    entity_id = entity_registry.async_get_entity_id(
                        Platform.SENSOR,
                        DOMAIN,
                        f"{entry.entry_id}_{serial}_{MT_SENSOR_TEMPERATURE}",
                    )
                    assert entity_id is not None
                    state = hass.states.get(entity_id)
                    assert state is not None
                    assert state.state == expected_state
        finally:
            if entry.state is ConfigEntryState.LOADED:
                assert await hass.config_entries.async_unload(entry.entry_id)
                await hass.async_block_till_done()

    @pytest.mark.usefixtures("enable_custom_integrations")
    async def test_single_hub_discovery_outside_button_still_invalidates_readings_cache(
        self, hass: HomeAssistant
    ):
        """Direct single-hub discovery invalidates warm org readings so new sensors populate."""
        network_id = "synthetic-network-single"
        existing_dev = (
            MerakiDeviceBuilder()
            .as_mt_device()
            .with_model("MT11")
            .with_serial("SYNTHETIC-MT-SINGLE-1")
            .with_network_id(network_id)
            .build()
        )
        added_dev = (
            MerakiDeviceBuilder()
            .as_mt_device()
            .with_model("MT11")
            .with_serial("SYNTHETIC-MT-SINGLE-2")
            .with_network_id(network_id)
            .build()
        )
        builder = HubBuilder().with_organization("synthetic-organisation").add_network(network_id)
        sdk = builder.build_mock_api()
        sdk.organizations.getOrganizationDevices.return_value = [existing_dev]
        sdk.sensor.getOrganizationSensorGatewaysConnectionsLatest = AsyncMock(return_value=[])

        def _reading_row(serial: str, celsius: float) -> dict[str, Any]:
            sb = (
                SensorDataBuilder()
                .with_serial(serial)
                .with_metric(MT_SENSOR_TEMPERATURE)
                .with_current_timestamp()
            )
            return sb.build_api_device(sb.build_api_reading(celsius=celsius))

        sdk.sensor.getOrganizationSensorReadingsLatest.return_value = [
            _reading_row(existing_dev["serial"], 20.0),
        ]

        config = builder.build_config_entry(hass)
        options = dict(config.options)
        options[CONF_AUTO_DISCOVERY] = False
        options[CONF_MT_REFRESH_ENABLED] = False
        entry = MockConfigEntry(
            domain=DOMAIN,
            data=dict(config.data),
            options=options,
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

                hub = hass.data[DOMAIN][entry.entry_id]["network_hubs"][
                    f"{network_id}_{SENSOR_TYPE_MT}"
                ]
                sdk.sensor.getOrganizationSensorReadingsLatest.reset_mock()
                sdk.organizations.getOrganizationDevices.return_value = [existing_dev, added_dev]
                sdk.sensor.getOrganizationSensorReadingsLatest.return_value = [
                    _reading_row(existing_dev["serial"], 20.0),
                    _reading_row(added_dev["serial"], 24.5),
                ]

                with freeze_time(
                    datetime.now(UTC) + timedelta(minutes=1),
                    real_asyncio=True,
                    tick=True,
                ):
                    await hub._async_discover_devices(manual=True)
                    await hass.async_block_till_done()

                assert sdk.sensor.getOrganizationSensorReadingsLatest.await_count == 1
                entity_id = er.async_get(hass).async_get_entity_id(
                    Platform.SENSOR,
                    DOMAIN,
                    f"{entry.entry_id}_{added_dev['serial']}_{MT_SENSOR_TEMPERATURE}",
                )
                assert entity_id is not None
                state = hass.states.get(entity_id)
                assert state is not None
                assert state.state == "24.5"
        finally:
            if entry.state is ConfigEntryState.LOADED:
                assert await hass.config_entries.async_unload(entry.entry_id)
                await hass.async_block_till_done()

    @pytest.mark.usefixtures("enable_custom_integrations")
    @pytest.mark.parametrize("throttle_offset_seconds", [20, 10])
    async def test_manual_discovery_honours_org_throttle_and_empty_networks(
        self, hass: HomeAssistant, throttle_offset_seconds: int
    ):
        """Manual discovery honours the 30s org throttle and updates empty networks consistently."""
        net_a = "synthetic-network-throttle-a"
        net_b = "synthetic-network-throttle-b"
        net_empty = "synthetic-network-throttle-empty"

        dev_a = (
            MerakiDeviceBuilder()
            .as_mt_device()
            .with_model("MT11")
            .with_serial("SYNTHETIC-MT-THROT-A1")
            .with_network_id(net_a)
            .build()
        )
        dev_b = (
            MerakiDeviceBuilder()
            .as_mt_device()
            .with_model("MT11")
            .with_serial("SYNTHETIC-MT-THROT-B1")
            .with_network_id(net_b)
            .build()
        )
        added_a = (
            MerakiDeviceBuilder()
            .as_mt_device()
            .with_model("MT11")
            .with_serial("SYNTHETIC-MT-THROT-A2")
            .with_network_id(net_a)
            .build()
        )
        added_empty = (
            MerakiDeviceBuilder()
            .as_mt_device()
            .with_model("MT11")
            .with_serial("SYNTHETIC-MT-THROT-E1")
            .with_network_id(net_empty)
            .build()
        )

        builder = (
            HubBuilder()
            .with_organization("synthetic-organisation")
            .add_network(net_a, "Network A")
            .add_network(net_b, "Network B")
            .add_network(net_empty, "Network Empty")
        )
        sdk = builder.build_mock_api()
        sdk.organizations.getOrganizationDevices.return_value = [dev_a, dev_b]
        sdk.sensor.getOrganizationSensorGatewaysConnectionsLatest = AsyncMock(return_value=[])
        sdk.sensor.getOrganizationSensorReadingsLatest.return_value = []

        config = builder.build_config_entry(hass)
        options = dict(config.options)
        options[CONF_AUTO_DISCOVERY] = False
        options[CONF_MT_REFRESH_ENABLED] = False
        entry = MockConfigEntry(
            domain=DOMAIN,
            data=dict(config.data),
            options=options,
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

                discover_button_id = er.async_get(hass).async_get_entity_id(
                    Platform.BUTTON, DOMAIN, f"{entry.entry_id}_discover_devices"
                )
                assert discover_button_id is not None

                network_hubs = hass.data[DOMAIN][entry.entry_id]["network_hubs"]
                hub_a = network_hubs[f"{net_a}_{SENSOR_TYPE_MT}"]
                hub_b = network_hubs[f"{net_b}_{SENSOR_TYPE_MT}"]
                assert f"{net_empty}_{SENSOR_TYPE_MT}" not in network_hubs

                sdk.organizations.getOrganizationDevices.reset_mock()

                with freeze_time(
                    datetime.now(UTC) + timedelta(seconds=40),
                    real_asyncio=True,
                    tick=True,
                ) as clock:
                    # Another hub refreshes inventory after initial throttle; hub_a stays eligible.
                    await hub_b._async_discover_devices(datetime.now(UTC), manual=True)
                    assert sdk.organizations.getOrganizationDevices.await_count == 1
                    assert hub_a._should_discover_devices() is True

                    sdk.organizations.getOrganizationDevices.return_value = [
                        dev_a,
                        dev_b,
                        added_a,
                        added_empty,
                    ]

                    # Press inside the 30s org throttle (both 10s warm-cache and 20s expired-cache).
                    clock.tick(timedelta(seconds=throttle_offset_seconds))
                    await hass.services.async_call(
                        BUTTON_DOMAIN,
                        ButtonService.PRESS,
                        {ATTR_ENTITY_ID: discover_button_id},
                        blocking=True,
                    )
                    await hass.async_block_till_done()
                    assert sdk.organizations.getOrganizationDevices.await_count == 1
                    assert {device["serial"] for device in hub_a.devices} == {dev_a["serial"]}
                    assert f"{net_empty}_{SENSOR_TYPE_MT}" not in network_hubs

                    # Advance past the 30s org throttle (+35s total): refreshes once consistently.
                    clock.tick(timedelta(seconds=35 - throttle_offset_seconds))
                    await hass.services.async_call(
                        BUTTON_DOMAIN,
                        ButtonService.PRESS,
                        {ATTR_ENTITY_ID: discover_button_id},
                        blocking=True,
                    )
                    await hass.async_block_till_done()
                    assert sdk.organizations.getOrganizationDevices.await_count == 2
                    assert {device["serial"] for device in hub_a.devices} == {
                        dev_a["serial"],
                        added_a["serial"],
                    }
                    assert f"{net_empty}_{SENSOR_TYPE_MT}" in network_hubs
                    assert {
                        device["serial"]
                        for device in network_hubs[f"{net_empty}_{SENSOR_TYPE_MT}"].devices
                    } == {added_empty["serial"]}
        finally:
            if entry.state is ConfigEntryState.LOADED:
                assert await hass.config_entries.async_unload(entry.entry_id)
                await hass.async_block_till_done()

    @pytest.mark.usefixtures("enable_custom_integrations")
    async def test_manual_discovery_reuses_single_fetch_when_hub_pass_exceeds_cache_ttl(
        self, hass: HomeAssistant
    ):
        """A multi-hub manual discovery pass reuses one inventory fetch past the 15s cache TTL."""
        net_a = "synthetic-network-slow-a"
        net_b = "synthetic-network-slow-b"

        dev_a = (
            MerakiDeviceBuilder()
            .as_mt_device()
            .with_model("MT11")
            .with_serial("SYNTHETIC-MT-SLOW-A1")
            .with_network_id(net_a)
            .build()
        )
        dev_b = (
            MerakiDeviceBuilder()
            .as_mt_device()
            .with_model("MT11")
            .with_serial("SYNTHETIC-MT-SLOW-B1")
            .with_network_id(net_b)
            .build()
        )
        added_a = (
            MerakiDeviceBuilder()
            .as_mt_device()
            .with_model("MT11")
            .with_serial("SYNTHETIC-MT-SLOW-A2")
            .with_network_id(net_a)
            .build()
        )
        added_b = (
            MerakiDeviceBuilder()
            .as_mt_device()
            .with_model("MT11")
            .with_serial("SYNTHETIC-MT-SLOW-B2")
            .with_network_id(net_b)
            .build()
        )

        builder = (
            HubBuilder()
            .with_organization("synthetic-organisation")
            .add_network(net_a, "Slow A")
            .add_network(net_b, "Slow B")
        )
        sdk = builder.build_mock_api()
        sdk.organizations.getOrganizationDevices.return_value = [dev_a, dev_b]
        sdk.sensor.getOrganizationSensorGatewaysConnectionsLatest = AsyncMock(return_value=[])
        sdk.sensor.getOrganizationSensorReadingsLatest.return_value = []

        config = builder.build_config_entry(hass)
        options = dict(config.options)
        options[CONF_AUTO_DISCOVERY] = False
        options[CONF_MT_REFRESH_ENABLED] = False
        entry = MockConfigEntry(
            domain=DOMAIN,
            data=dict(config.data),
            options=options,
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

                discover_button_id = er.async_get(hass).async_get_entity_id(
                    Platform.BUTTON, DOMAIN, f"{entry.entry_id}_discover_devices"
                )
                assert discover_button_id is not None

                network_hubs = hass.data[DOMAIN][entry.entry_id]["network_hubs"]
                hub_a = network_hubs[f"{net_a}_{SENSOR_TYPE_MT}"]
                hub_b = network_hubs[f"{net_b}_{SENSOR_TYPE_MT}"]

                sdk.organizations.getOrganizationDevices.reset_mock()
                sdk.organizations.getOrganizationDevices.return_value = [
                    dev_a,
                    dev_b,
                    added_a,
                    added_b,
                ]

                with freeze_time(
                    datetime.now(UTC) + timedelta(seconds=40),
                    real_asyncio=True,
                    tick=True,
                ) as clock:

                    async def _advance_past_cache_ttl(*_args, **_kwargs):
                        clock.tick(timedelta(seconds=20))
                        return []

                    sdk.sensor.getOrganizationSensorReadingsLatest.side_effect = (
                        _advance_past_cache_ttl
                    )

                    await hass.services.async_call(
                        BUTTON_DOMAIN,
                        ButtonService.PRESS,
                        {ATTR_ENTITY_ID: discover_button_id},
                        blocking=True,
                    )
                    await hass.async_block_till_done()

                assert sdk.organizations.getOrganizationDevices.await_count == 1
                assert {device["serial"] for device in hub_a.devices} == {
                    dev_a["serial"],
                    added_a["serial"],
                }
                assert {device["serial"] for device in hub_b.devices} == {
                    dev_b["serial"],
                    added_b["serial"],
                }
        finally:
            if entry.state is ConfigEntryState.LOADED:
                assert await hass.config_entries.async_unload(entry.entry_id)
                await hass.async_block_till_done()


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
