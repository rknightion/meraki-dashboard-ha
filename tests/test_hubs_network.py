"""Tests for MerakiNetworkHub."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from unittest.mock import AsyncMock, Mock, patch

import pytest
from freezegun import freeze_time
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr
from pytest_homeassistant.common import MockConfigEntry, async_capture_events

from custom_components.meraki_dashboard.const import (
    CONF_AUTO_DISCOVERY,
    CONF_DISCOVERY_INTERVAL,
    CONF_HUB_AUTO_DISCOVERY,
    CONF_HUB_DISCOVERY_INTERVALS,
    CONF_SELECTED_DEVICES,
    DOMAIN,
    EVENT_BUTTON_PRESSED,
    EVENT_DEVICE_ID,
    EVENT_TYPE,
    EVENT_VALUE,
    MT_SENSOR_BUTTON,
    MT_SENSOR_DOOR,
    MT_SENSOR_WATER,
    SENSOR_TYPE_MT,
)
from custom_components.meraki_dashboard.hubs.network import MerakiNetworkHub
from custom_components.meraki_dashboard.hubs.organization import MerakiOrganizationHub
from custom_components.meraki_dashboard.utils.cache import clear_api_cache
from tests.builders import HubBuilder, MerakiDeviceBuilder, SensorDataBuilder


@pytest.fixture
def mock_organization_hub():
    """Mock organization hub."""
    org_hub = Mock()
    org_hub.hass = Mock()
    org_hub.hass.loop = Mock()
    org_hub.hass.loop.time = Mock(return_value=0.0)
    org_hub.dashboard = Mock()
    org_hub.organization_id = "test_org_id"
    org_hub.total_api_calls = 0
    org_hub.failed_api_calls = 0
    org_hub._track_api_call_duration = Mock()
    org_hub.async_api_call = AsyncMock()
    org_hub.async_get_sensor_inventory = AsyncMock(return_value={})
    org_hub.async_get_all_sensor_readings = AsyncMock(return_value={})
    org_hub.async_get_all_gateway_connections = AsyncMock(return_value={})
    org_hub.networks = []
    return org_hub


@pytest.fixture
def mock_config_entry():
    """Mock config entry."""
    config_entry = Mock(spec=ConfigEntry)
    config_entry.data = {
        "api_key": "test_api_key",
        "organization_id": "test_org_id",
    }
    config_entry.options = {}
    config_entry.entry_id = "test_entry_id"
    return config_entry


@pytest.fixture
def network_hub(mock_organization_hub, mock_config_entry):
    """Create network hub fixture."""
    # Clear API cache before each test to prevent interference
    from custom_components.meraki_dashboard.utils.cache import clear_api_cache

    clear_api_cache()

    return MerakiNetworkHub(
        organization_hub=mock_organization_hub,
        network_id="test_network_id",
        network_name="Test Network",
        device_type=SENSOR_TYPE_MT,
        config_entry=mock_config_entry,
    )


async def test_poll_emits_mt_events_without_registry_iteration(
    hass: HomeAssistant, mock_organization_hub
):
    """Deliver door, water and late-registered button events without scanning HA devices."""
    entry = MockConfigEntry(domain=DOMAIN)
    entry.add_to_hass(hass)
    other_entry = MockConfigEntry(domain=DOMAIN)
    other_entry.add_to_hass(hass)
    mock_organization_hub.hass = hass
    mock_organization_hub.async_api_call.return_value = []
    hub = MerakiNetworkHub(
        mock_organization_hub, "test-network", "Test Network", SENSOR_TYPE_MT, entry
    )
    registry = dr.async_get(hass)
    events = async_capture_events(hass, EVENT_TYPE)
    registry_iterations = 0
    registry_devices_type = type(registry.devices)
    original_iter = registry_devices_type.__iter__

    def count_registry_iteration(devices):
        nonlocal registry_iterations
        registry_iterations += 1
        return original_iter(devices)

    def register(owner: ConfigEntry, serial: str) -> str:
        return registry.async_get_or_create(
            config_entry_id=owner.entry_id, identifiers={(DOMAIN, f"{owner.entry_id}_{serial}")}
        ).id

    # An earlier registration of the same serial must not receive this entry's events.
    register(other_entry, "test-sensor-MT20")

    before = {}
    after = {}
    expected = {}
    for model, metric, field, initial_value, changed_value, event_type in (
        ("MT20", MT_SENSOR_DOOR, "open", False, True, "door_opened"),
        ("MT12", MT_SENSOR_WATER, "present", False, True, "water_detected"),
        ("MT30", MT_SENSOR_BUTTON, "pressType", "short", "long", EVENT_BUTTON_PRESSED),
    ):
        serial = f"test-sensor-{model}"
        hub.devices.append(
            MerakiDeviceBuilder().as_mt_device().with_model(model).with_serial(serial).build()
        )
        builder = SensorDataBuilder().with_serial(serial).with_metric(metric)
        for snapshot, ts, value in (
            (before, "2024-01-01T00:00:00Z", initial_value),
            (after, "2024-01-01T00:01:00Z", changed_value),
        ):
            reading = builder.with_timestamp(ts).build_api_reading(**{field: value})
            snapshot[serial] = builder.build_api_device(reading)
        if metric != MT_SENSOR_BUTTON:
            expected[register(entry, serial)] = (event_type, changed_value)

    async def poll(readings):
        mock_organization_hub.async_get_all_sensor_readings.return_value = readings
        with patch.object(registry_devices_type, "__iter__", count_registry_iteration):
            assert (await hub.async_get_sensor_data()).keys() == readings.keys()
        await hass.async_block_till_done()

    await poll(before)
    assert not events
    expected[register(entry, "test-sensor-MT30")] = (EVENT_BUTTON_PRESSED, "long")
    await poll(after)

    assert registry_iterations == 0, "MT polls must not iterate the device registry"
    assert len(events) == len(expected)
    assert {
        event.data[EVENT_DEVICE_ID]: (event.data[EVENT_TYPE], event.data[EVENT_VALUE])
        for event in events
    } == expected


class TestMerakiNetworkHub:
    """Test MerakiNetworkHub class."""

    def test_initialization(self, network_hub, mock_organization_hub, mock_config_entry):
        """Test network hub initialization."""
        assert network_hub.organization_hub is mock_organization_hub
        assert network_hub.hass is mock_organization_hub.hass
        assert network_hub.dashboard is mock_organization_hub.dashboard
        assert network_hub.organization_id == "test_org_id"
        assert network_hub.network_id == "test_network_id"
        assert network_hub.network_name == "Test Network"
        assert network_hub.device_type == SENSOR_TYPE_MT
        assert network_hub.config_entry is mock_config_entry
        assert network_hub.hub_name == "Test Network_MT"
        assert network_hub.devices == []
        assert network_hub._selected_devices == set()
        assert network_hub._last_discovery_time is None
        assert network_hub._discovery_in_progress is False
        assert network_hub.wireless_data == {}
        assert network_hub.switch_data == {}
        assert network_hub.camera_data == {}
        assert network_hub._discovery_unsub is None

    def test_initialization_mt_device_creates_event_handler(
        self, mock_organization_hub, mock_config_entry
    ):
        """Test MT device type creates event handler."""
        hub = MerakiNetworkHub(
            organization_hub=mock_organization_hub,
            network_id="test_network_id",
            network_name="Test Network",
            device_type=SENSOR_TYPE_MT,
            config_entry=mock_config_entry,
        )
        assert hasattr(hub, "event_service")

    def test_initialization_non_mt_device_no_event_handler(
        self, mock_organization_hub, mock_config_entry
    ):
        """Test non-MT device types don't create event handler.

        The integration is MT-only now (no MR/MS hubs are ever created by
        ``MerakiOrganizationHub.async_create_network_hubs``), but
        ``MerakiNetworkHub`` itself still only special-cases
        ``device_type == SENSOR_TYPE_MT`` in its constructor, so a
        non-MT literal still exercises that branch.
        """
        hub = MerakiNetworkHub(
            organization_hub=mock_organization_hub,
            network_id="test_network_id",
            network_name="Test Network",
            device_type="MR",
            config_entry=mock_config_entry,
        )
        assert not hasattr(hub, "event_service")

    def test_average_discovery_duration_empty(self, network_hub):
        """Test average discovery duration with no discoveries."""
        assert network_hub.average_discovery_duration == 0.0

    def test_track_discovery_duration(self, network_hub):
        """Test discovery duration tracking."""
        network_hub._track_discovery_duration(1.5)
        network_hub._track_discovery_duration(2.0)
        network_hub._track_discovery_duration(1.0)

        assert network_hub.average_discovery_duration == 1.5
        assert len(network_hub._discovery_durations) == 3

    def test_track_discovery_duration_limit(self, network_hub):
        """Test discovery duration tracking with limit."""
        # Add 51 durations to test the limit
        for i in range(51):
            network_hub._track_discovery_duration(float(i))

        # Should only keep the last 50
        assert len(network_hub._discovery_durations) == 50
        assert network_hub._discovery_durations[0] == 1.0  # First should be removed

    async def test_async_setup_mt_success(self, network_hub):
        """Test successful MT hub setup."""
        network_hub.config_entry.options = {
            CONF_SELECTED_DEVICES: ["device1", "device2"],
            CONF_AUTO_DISCOVERY: True,
            CONF_DISCOVERY_INTERVAL: 60,
        }

        with patch.object(
            network_hub, "_async_discover_devices", new_callable=AsyncMock
        ) as mock_discover:
            mock_discover.return_value = None

            result = await network_hub.async_setup()

        assert result is True
        mock_discover.assert_called_once()
        # Timer is not set up during tests (pytest check in code)
        assert network_hub._selected_devices == {"device1", "device2"}

    async def test_async_setup_discovery_disabled(self, network_hub):
        """Test setup with auto-discovery disabled."""
        network_hub.config_entry.options = {CONF_AUTO_DISCOVERY: False}

        with patch.object(
            network_hub, "_async_discover_devices", new_callable=AsyncMock
        ) as mock_discover:
            result = await network_hub.async_setup()

        assert result is True
        mock_discover.assert_called_once()  # Still called once for initial discovery
        assert network_hub._discovery_unsub is None

    async def test_async_setup_hub_specific_auto_discovery(self, network_hub):
        """Test setup with hub-specific auto-discovery settings."""
        hub_key = f"{network_hub.network_id}_{network_hub.device_type}"
        network_hub.config_entry.options = {
            CONF_AUTO_DISCOVERY: False,  # Global disabled
            CONF_HUB_AUTO_DISCOVERY: {hub_key: True},  # But enabled for this hub
            CONF_HUB_DISCOVERY_INTERVALS: {hub_key: 30},
        }

        with patch.object(
            network_hub, "_async_discover_devices", new_callable=AsyncMock
        ) as mock_discover:
            result = await network_hub.async_setup()

        assert result is True
        mock_discover.assert_called_once()
        # Timer is not set up during tests (pytest check in code)

    async def test_async_setup_exception(self, network_hub):
        """Test setup with exception."""
        with patch.object(
            network_hub,
            "_async_discover_devices",
            side_effect=Exception("Discovery error"),
        ):
            result = await network_hub.async_setup()

        assert result is False

    def test_should_discover_devices_first_time(self, network_hub):
        """Test should discover devices on first run."""
        assert network_hub._should_discover_devices() is True

    def test_should_discover_devices_in_progress(self, network_hub):
        """Test should not discover when discovery in progress."""
        network_hub._discovery_in_progress = True
        assert network_hub._should_discover_devices() is False

    def test_should_discover_devices_too_soon(self, network_hub):
        """Test should not discover too soon after last discovery."""
        network_hub._last_discovery_time = datetime.now(UTC)
        assert network_hub._should_discover_devices() is False

    def test_should_discover_devices_after_interval(self, network_hub):
        """Test should discover after minimum interval."""
        network_hub._last_discovery_time = datetime.now(UTC) - timedelta(seconds=35)
        assert network_hub._should_discover_devices() is True

    async def test_async_discover_devices_mt_success(self, network_hub):
        """Test successful MT device discovery."""
        devices = [
            {
                "serial": "device1",
                "name": "MT Device 1",
                "model": "MT40",
                "productType": "sensor",
            },
            {
                "serial": "device2",
                "name": "MT Device 2",
                "model": "MT30",
                "productType": "sensor",
            },
        ]
        network_hub.organization_hub.async_get_sensor_inventory.return_value = {
            network_hub.network_id: devices
        }

        await network_hub._async_discover_devices()

        assert len(network_hub.devices) == 2
        assert network_hub.devices[0]["serial"] == "device1"
        assert network_hub._last_discovery_time is not None
        assert network_hub._discovery_in_progress is False

    async def test_async_discover_devices_with_selected_devices(self, network_hub):
        """Test device discovery with selected devices filter."""
        network_hub.config_entry.options = {CONF_SELECTED_DEVICES: ["device1"]}
        devices = [
            {
                "serial": "device1",
                "name": "MT Device 1",
                "model": "MT40",
                "productType": "sensor",
            },
            {
                "serial": "device2",
                "name": "MT Device 2",
                "model": "MT30",
                "productType": "sensor",
            },
        ]
        network_hub.organization_hub.async_get_sensor_inventory.return_value = {
            network_hub.network_id: devices
        }

        await network_hub._async_discover_devices()

        # Should only include selected device
        assert len(network_hub.devices) == 1
        assert network_hub.devices[0]["serial"] == "device1"

    async def test_async_discover_devices_skip_when_in_progress(self, network_hub):
        """Test skipping discovery when already in progress."""
        network_hub._discovery_in_progress = True

        await network_hub._async_discover_devices()

        network_hub.organization_hub.async_get_sensor_inventory.assert_not_called()

    async def test_async_discover_devices_skip_too_soon(self, network_hub):
        """Test skipping discovery when called too soon."""
        network_hub._last_discovery_time = datetime.now(UTC)

        await network_hub._async_discover_devices()

        network_hub.organization_hub.async_get_sensor_inventory.assert_not_called()

    async def test_async_discover_devices_api_error(self, network_hub):
        """Test device discovery with API error."""
        from custom_components.meraki_dashboard.exceptions import MerakiApiError

        inventory = network_hub.organization_hub.async_get_sensor_inventory
        inventory.side_effect = MerakiApiError("Inventory unavailable")

        await network_hub._async_discover_devices()

        assert network_hub.devices == []
        assert network_hub._discovery_in_progress is False

    async def test_async_get_sensor_data_mt_success(self, network_hub):
        """Test successful MT sensor data retrieval.

        ``async_get_sensor_data`` now delegates to the org hub's org-wide
        ``async_get_all_sensor_readings`` (no per-hub ``serials=`` filter) and
        filters the result to this hub's own devices client-side.
        """
        network_hub.devices = [
            {"serial": "device1", "name": "MT Device 1"},
            {"serial": "device2", "name": "MT Device 2"},
        ]

        network_hub.organization_hub.async_get_all_sensor_readings = AsyncMock(
            return_value={
                "device1": {
                    "serial": "device1",
                    "readings": [
                        {
                            "metric": "temperature",
                            "value": 22.5,
                            "ts": "2023-01-01T12:00:00Z",
                        }
                    ],
                },
                "device2": {
                    "serial": "device2",
                    "readings": [
                        {
                            "metric": "humidity",
                            "value": 45.0,
                            "ts": "2023-01-01T12:00:00Z",
                        }
                    ],
                },
                # Belongs to a different hub - must be filtered out.
                "device3": {"serial": "device3", "readings": []},
            }
        )
        network_hub.organization_hub.async_get_all_gateway_connections = AsyncMock(return_value={})

        result = await network_hub.async_get_sensor_data()

        assert len(result) == 2
        assert "device1" in result
        assert "device2" in result
        assert "device3" not in result
        assert result["device1"]["readings"][0]["metric"] == "temperature"

    async def test_async_get_sensor_data_merges_gateway_connection(self, network_hub):
        """Test gateway RSSI/last-seen are merged into the MT reading."""
        network_hub.devices = [{"serial": "device1", "name": "MT Device 1"}]

        network_hub.organization_hub.async_get_all_sensor_readings = AsyncMock(
            return_value={"device1": {"serial": "device1", "readings": []}}
        )
        network_hub.organization_hub.async_get_all_gateway_connections = AsyncMock(
            return_value={"device1": {"rssi": -55, "last_connected_at": "2023-01-01T12:00:00Z"}}
        )

        result = await network_hub.async_get_sensor_data()

        assert result["device1"]["rssi"] == -55
        assert result["device1"]["last_connected_at"] == "2023-01-01T12:00:00Z"

    async def test_async_get_sensor_data_no_devices(self, network_hub):
        """Test sensor data retrieval with no devices."""
        network_hub.devices = []

        result = await network_hub.async_get_sensor_data()

        assert result == {}

    async def test_async_get_sensor_data_api_error(self, network_hub, api_error_500):
        """A server failure must reach the coordinator rather than look like no devices."""
        from custom_components.meraki_dashboard.exceptions import MerakiApiError

        network_hub.devices = [{"serial": "device1", "name": "MT Device 1"}]
        network_hub.organization_hub.async_get_all_sensor_readings.side_effect = api_error_500
        with pytest.raises(MerakiApiError):
            await network_hub.async_get_sensor_data()

    def test_is_recent_reading_true(self, network_hub):
        """Test is_recent_reading returns True for recent reading."""
        recent_time = datetime.now(UTC) - timedelta(minutes=2)
        reading = {"ts": recent_time.isoformat()}

        assert network_hub._is_recent_reading(reading, minutes=5) is True

    def test_is_recent_reading_false(self, network_hub):
        """Test is_recent_reading returns False for old reading."""
        old_time = datetime.now(UTC) - timedelta(minutes=10)
        reading = {"ts": old_time.isoformat()}

        assert network_hub._is_recent_reading(reading, minutes=5) is False

    def test_is_recent_reading_invalid_timestamp(self, network_hub):
        """Test is_recent_reading with invalid timestamp."""
        reading = {"ts": "invalid-timestamp"}

        assert network_hub._is_recent_reading(reading, minutes=5) is False

    def test_is_recent_reading_no_timestamp(self, network_hub):
        """Test is_recent_reading with no timestamp."""
        reading = {}

        assert network_hub._is_recent_reading(reading, minutes=5) is False

    async def test_async_unload(self, network_hub):
        """Test network hub unload."""
        mock_unsub = Mock()
        network_hub._discovery_unsub = mock_unsub

        await network_hub.async_unload()

        mock_unsub.assert_called_once()
        assert network_hub._discovery_unsub is None

    async def test_async_unload_no_timer(self, network_hub):
        """Test unload with no timer set."""
        network_hub._discovery_unsub = None

        # Should not raise exception
        await network_hub.async_unload()


class TestNetworkHubEdgeCases:
    """Test edge cases and error conditions."""

    async def test_discover_devices_empty_response(self, network_hub):
        """Test device discovery with empty API response."""
        await network_hub._async_discover_devices()

        assert network_hub.devices == []
        assert network_hub._last_discovery_time is not None

    async def test_discover_devices_mixed_product_types(self, network_hub):
        """Test device discovery filters by product type."""
        devices = [
            {
                "serial": "device1",
                "name": "MT Device",
                "model": "MT40",
                "productType": "sensor",  # Should be included
            },
            {
                "serial": "device2",
                "name": "MR Device",
                "model": "MR36",
                "productType": "wireless",  # Should be excluded for MT hub
            },
        ]
        network_hub.organization_hub.async_get_sensor_inventory.return_value = {
            network_hub.network_id: devices
        }

        await network_hub._async_discover_devices()

        assert len(network_hub.devices) == 1
        assert network_hub.devices[0]["serial"] == "device1"

    async def test_sensor_data_with_event_handler(self, network_hub):
        """Test sensor data retrieval with event handler processing."""
        network_hub.devices = [{"serial": "device1", "name": "MT Device 1"}]

        network_hub.organization_hub.async_get_all_sensor_readings = AsyncMock(
            return_value={
                "device1": {
                    "serial": "device1",
                    "readings": [
                        {
                            "metric": "door",
                            "value": True,
                            "ts": "2023-01-01T12:00:00Z",
                        }
                    ],
                }
            }
        )
        network_hub.organization_hub.async_get_all_gateway_connections = AsyncMock(return_value={})

        # Mock event service
        network_hub.event_service = Mock()
        network_hub.event_service.track_sensor_changes = AsyncMock()

        await network_hub.async_get_sensor_data()

        # Should call event service
        network_hub.event_service.track_sensor_changes.assert_called_once()

    def test_hub_name_generation_special_characters(self, mock_organization_hub, mock_config_entry):
        """Test hub name generation with special characters."""
        hub = MerakiNetworkHub(
            organization_hub=mock_organization_hub,
            network_id="test_network_id",
            network_name="Test Network (Main)",
            device_type=SENSOR_TYPE_MT,
            config_entry=mock_config_entry,
        )

        assert hub.hub_name == "Test Network (Main)_MT"

    async def test_device_sanitization(self, network_hub):
        """Test device data sanitization during discovery."""
        devices = [
            {
                "serial": "device1",
                "name": "MT@Device#1",  # Contains special characters
                "model": "MT40",
                "productType": "sensor",
                "tags": ["tag1", "tag2"],
            }
        ]
        network_hub.organization_hub.async_get_sensor_inventory.return_value = {
            network_hub.network_id: devices
        }

        await network_hub._async_discover_devices()

        # Device is no longer sanitized during discovery, it's kept as-is
        assert len(network_hub.devices) == 1
        assert network_hub.devices[0]["name"] == "MT@Device#1"  # Original name preserved
        assert network_hub.devices[0]["network_id"] == "test_network_id"
        assert network_hub.devices[0]["network_name"] == "Test Network"


class TestDiscoveryCacheExpiry:
    """Test local discovery cache expiry alignment with periodic ticks."""

    @staticmethod
    def _build_org_hub(
        hass: HomeAssistant,
        network_ids: list[str],
        *,
        discovery_interval: int = 300,
        hub_intervals: dict[str, int] | None = None,
    ):
        builder = (
            HubBuilder()
            .with_organization("synthetic-org")
            .with_discovery_interval(discovery_interval)
        )
        for network_id in network_ids:
            builder.add_network(network_id, f"Network {network_id}")
        options: dict[str, object] = {CONF_DISCOVERY_INTERVAL: discovery_interval}
        if hub_intervals is not None:
            options[CONF_HUB_DISCOVERY_INTERVALS] = hub_intervals
        base_entry = builder.build_config_entry(hass)
        entry = MockConfigEntry(
            domain=DOMAIN,
            data=dict(base_entry.data),
            options=options,
        )
        entry.add_to_hass(hass)
        sdk = builder.build_mock_api()
        org_hub = MerakiOrganizationHub(
            hass=hass,
            api_key="synthetic-api-key",
            organization_id="synthetic-org",
            config_entry=entry,
        )
        org_hub.dashboard = sdk
        org_hub.networks = list(builder._hub_data["networks"])
        return org_hub, sdk

    async def test_periodic_discovery_refreshes_after_nonzero_fetch_duration(
        self, hass: HomeAssistant
    ):
        """A nonzero fetch duration must not make the next periodic tick hit stale cache."""
        clear_api_cache()
        interval_seconds = 300
        fetch_duration = timedelta(seconds=5)
        network_id = "synthetic-network-a"
        device_1 = (
            MerakiDeviceBuilder()
            .as_mt_device()
            .with_network_id(network_id)
            .with_serial("SYNTHETIC-MT-0001")
            .build()
        )
        device_2 = (
            MerakiDeviceBuilder()
            .as_mt_device()
            .with_network_id(network_id)
            .with_serial("SYNTHETIC-MT-0002")
            .build()
        )
        device_3 = (
            MerakiDeviceBuilder()
            .as_mt_device()
            .with_network_id(network_id)
            .with_serial("SYNTHETIC-MT-0003")
            .build()
        )
        current_devices = [device_1]

        with freeze_time("2026-01-01T12:00:00Z", real_asyncio=True) as clock:
            org_hub, sdk = self._build_org_hub(
                hass, [network_id], discovery_interval=interval_seconds
            )

            async def get_devices(_org_id, **_kwargs):
                clock.tick(fetch_duration)
                return [dict(device) for device in current_devices]

            sdk.organizations.getOrganizationDevices.side_effect = get_devices
            try:
                hubs = await org_hub.async_create_network_hubs()
                hub = hubs[f"{network_id}_{SENSOR_TYPE_MT}"]
                assert {device["serial"] for device in hub.devices} == {"SYNTHETIC-MT-0001"}
                sdk.organizations.getOrganizationDevices.reset_mock()

                # Advance past setup cache expiry to start periodic tick 1.
                clock.tick(timedelta(seconds=interval_seconds + 1))
                tick1_at = datetime.now(UTC)
                current_devices = [device_1, device_2]
                await hub._async_discover_devices(tick1_at)
                assert sdk.organizations.getOrganizationDevices.await_count == 1
                assert {device["serial"] for device in hub.devices} == {
                    "SYNTHETIC-MT-0001",
                    "SYNTHETIC-MT-0002",
                }

                # An in-between call (past MIN_DISCOVERY_INTERVAL_SECONDS) uses cache cleanly.
                current_devices = [device_1, device_2, device_3]
                clock.tick(timedelta(seconds=120))
                await hub._async_discover_devices(datetime.now(UTC))
                assert sdk.organizations.getOrganizationDevices.await_count == 1
                assert {device["serial"] for device in hub.devices} == {
                    "SYNTHETIC-MT-0001",
                    "SYNTHETIC-MT-0002",
                }

                # Advance to tick2_at = tick1_at + interval_seconds (accounting for 5s + 120s).
                clock.tick(timedelta(seconds=175))
                tick2_at = datetime.now(UTC)
                assert tick2_at == tick1_at + timedelta(seconds=interval_seconds)
                await hub._async_discover_devices(tick2_at)

                assert sdk.organizations.getOrganizationDevices.await_count == 2
                assert {device["serial"] for device in hub.devices} == {
                    "SYNTHETIC-MT-0001",
                    "SYNTHETIC-MT-0002",
                    "SYNTHETIC-MT-0003",
                }
            finally:
                await org_hub.async_unload()
                clear_api_cache()

    async def test_periodic_discovery_reuses_snapshot_refreshed_by_another_hub(
        self, hass: HomeAssistant
    ):
        """Next tick expires local cache and reuses a snapshot another hub just refreshed."""
        clear_api_cache()
        interval_seconds = 300
        fetch_duration = timedelta(seconds=5)
        network_a = "synthetic-network-a"
        network_b = "synthetic-network-b"
        device_a1 = (
            MerakiDeviceBuilder()
            .as_mt_device()
            .with_network_id(network_a)
            .with_serial("SYNTHETIC-MT-A001")
            .build()
        )
        device_a2 = (
            MerakiDeviceBuilder()
            .as_mt_device()
            .with_network_id(network_a)
            .with_serial("SYNTHETIC-MT-A002")
            .build()
        )
        device_b1 = (
            MerakiDeviceBuilder()
            .as_mt_device()
            .with_network_id(network_b)
            .with_serial("SYNTHETIC-MT-B001")
            .build()
        )
        current_devices = [device_a1, device_b1]

        with freeze_time("2026-01-01T12:00:00Z", real_asyncio=True) as clock:
            org_hub, sdk = self._build_org_hub(
                hass, [network_a, network_b], discovery_interval=interval_seconds
            )

            async def get_devices(_org_id, **_kwargs):
                clock.tick(fetch_duration)
                return [dict(device) for device in current_devices]

            sdk.organizations.getOrganizationDevices.side_effect = get_devices
            try:
                hubs = await org_hub.async_create_network_hubs()
                hub_a = hubs[f"{network_a}_{SENSOR_TYPE_MT}"]
                hub_b = hubs[f"{network_b}_{SENSOR_TYPE_MT}"]
                sdk.organizations.getOrganizationDevices.reset_mock()

                # Tick 1 for hub_a at +301s (takes 5s).
                clock.tick(timedelta(seconds=interval_seconds + 1))
                tick1_a = datetime.now(UTC)
                await hub_a._async_discover_devices(tick1_a)
                assert sdk.organizations.getOrganizationDevices.await_count == 1

                # 10s before hub_a's next tick, hub_b triggers a fresh org inventory fetch.
                clock.tick(timedelta(seconds=285))
                current_devices = [device_a1, device_a2, device_b1]
                await hub_b._async_discover_devices(datetime.now(UTC), manual=True)
                assert sdk.organizations.getOrganizationDevices.await_count == 2

                # At hub_a's exact next periodic tick, hub_a's local cache is expired and
                # it picks up the new device from hub_b's shared inventory without an extra API call.
                clock.tick(timedelta(seconds=5))
                tick2_a = datetime.now(UTC)
                assert tick2_a == tick1_a + timedelta(seconds=interval_seconds)
                await hub_a._async_discover_devices(tick2_a)

                assert sdk.organizations.getOrganizationDevices.await_count == 2
                assert {device["serial"] for device in hub_a.devices} == {
                    "SYNTHETIC-MT-A001",
                    "SYNTHETIC-MT-A002",
                }
            finally:
                await org_hub.async_unload()
                clear_api_cache()

    async def test_periodic_discovery_preserves_cadence_and_manual_bypass(
        self, hass: HomeAssistant
    ):
        """Custom hub cadence, scheduled callback delay, and manual bypass work together."""
        clear_api_cache()
        hub_interval = 420
        fetch_duration = timedelta(seconds=5)
        network_id = "synthetic-network-c"
        device_1 = (
            MerakiDeviceBuilder()
            .as_mt_device()
            .with_network_id(network_id)
            .with_serial("SYNTHETIC-MT-C001")
            .build()
        )
        device_2 = (
            MerakiDeviceBuilder()
            .as_mt_device()
            .with_network_id(network_id)
            .with_serial("SYNTHETIC-MT-C002")
            .build()
        )
        device_3 = (
            MerakiDeviceBuilder()
            .as_mt_device()
            .with_network_id(network_id)
            .with_serial("SYNTHETIC-MT-C003")
            .build()
        )
        current_devices = [device_1]

        with freeze_time("2026-01-01T12:00:00Z", real_asyncio=True) as clock:
            org_hub, sdk = self._build_org_hub(
                hass,
                [network_id],
                discovery_interval=300,
                hub_intervals={f"{network_id}_{SENSOR_TYPE_MT}": hub_interval},
            )

            async def get_devices(_org_id, **_kwargs):
                clock.tick(fetch_duration)
                return [dict(device) for device in current_devices]

            sdk.organizations.getOrganizationDevices.side_effect = get_devices
            try:
                hubs = await org_hub.async_create_network_hubs()
                hub = hubs[f"{network_id}_{SENSOR_TYPE_MT}"]
                sdk.organizations.getOrganizationDevices.reset_mock()

                # Simulate HA scheduling tick 1 at scheduled_at while task starts 2s later.
                clock.tick(timedelta(seconds=hub_interval + 1))
                scheduled_at = datetime.now(UTC)
                clock.tick(timedelta(seconds=2))
                await hub._async_discover_devices(scheduled_at)
                assert sdk.organizations.getOrganizationDevices.await_count == 1

                # Next tick at scheduled_at + hub_interval (accounting for 2s + 5s) refreshes.
                current_devices = [device_1, device_2]
                clock.tick(timedelta(seconds=hub_interval - 7))
                tick2_at = datetime.now(UTC)
                assert tick2_at == scheduled_at + timedelta(seconds=hub_interval)
                await hub._async_discover_devices(tick2_at)
                assert sdk.organizations.getOrganizationDevices.await_count == 2
                assert {device["serial"] for device in hub.devices} == {
                    "SYNTHETIC-MT-C001",
                    "SYNTHETIC-MT-C002",
                }

                # Manual discovery in between bypasses local cache immediately.
                current_devices = [device_1, device_2, device_3]
                clock.tick(timedelta(seconds=60))
                await hub._async_discover_devices(manual=True)
                assert sdk.organizations.getOrganizationDevices.await_count == 3
                assert {device["serial"] for device in hub.devices} == {
                    "SYNTHETIC-MT-C001",
                    "SYNTHETIC-MT-C002",
                    "SYNTHETIC-MT-C003",
                }

                # Still cached before hub_interval (420s) elapses from manual start.
                clock.tick(timedelta(seconds=360))
                await hub._async_discover_devices(datetime.now(UTC))
                assert sdk.organizations.getOrganizationDevices.await_count == 3
            finally:
                await org_hub.async_unload()
                clear_api_cache()
