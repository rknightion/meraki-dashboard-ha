"""Exercise the MT alert profile endpoint through the entity platforms."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from unittest.mock import AsyncMock, patch

import pytest
from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import STATE_UNAVAILABLE, Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant.common import MockConfigEntry

from custom_components.meraki_dashboard import binary_sensor, sensor
from custom_components.meraki_dashboard.config_flow import MerakiDashboardConfigFlow
from custom_components.meraki_dashboard.const import (
    ATTR_THRESHOLDS,
    DOMAIN,
    MT_ALERT_ABOVE,
    MT_ALERT_BELOW,
    MT_SENSOR_ALERT_THRESHOLDS,
    MT_SENSOR_CO2,
    MT_SENSOR_DOOR,
    MT_SENSOR_HUMIDITY,
    MT_SENSOR_TEMPERATURE,
    MT_SENSOR_THRESHOLD_EXCEEDED,
    MT_SENSOR_WATER,
    SENSOR_TYPE_MT,
)
from custom_components.meraki_dashboard.coordinator import MerakiSensorCoordinator
from custom_components.meraki_dashboard.exceptions import MerakiAuthenticationError
from custom_components.meraki_dashboard.hubs.network import MerakiNetworkHub
from tests.builders.alert_profile_builder import AlertProfileBuilder
from tests.builders.device_builder import MerakiDeviceBuilder
from tests.builders.hub_builder import HubBuilder
from tests.builders.sensor_builder import SensorDataBuilder

SERIAL = "test-mt-one"
NETWORK = "test-network"


def reading(metric, **fields):
    """Build the nested payload for a single metric."""
    return SensorDataBuilder().with_metric(metric).build_api_reading(**fields)


@pytest.fixture
async def profile_device(hass, org_hub_factory):
    """Wire the real hub, coordinator and platforms against the SDK fake."""
    entry = HubBuilder().build_config_entry(hass)
    org_hub = await org_hub_factory(config_entry=entry)
    network_hub = MerakiNetworkHub(org_hub, NETWORK, "Test Network", SENSOR_TYPE_MT, entry)
    org_hub.dashboard.sensor.getOrganizationSensorGatewaysConnectionsLatest.return_value = []

    async def setup(profiles, *readings, model="MT10"):
        network_hub.devices = [
            MerakiDeviceBuilder()
            .as_mt_device()
            .with_model(model)
            .with_serial(SERIAL)
            .with_network_id(NETWORK)
            .build()
        ]
        coordinator = MerakiSensorCoordinator(hass, network_hub, network_hub.devices, 60, entry)
        hass.data[DOMAIN] = {
            entry.entry_id: {
                "organization_hub": org_hub,
                "network_hubs": {NETWORK: network_hub},
                "coordinators": {NETWORK: coordinator},
            }
        }
        endpoint = org_hub.dashboard.sensor.getNetworkSensorAlertsProfiles
        if isinstance(profiles, Exception):
            endpoint.side_effect = profiles
        else:
            endpoint.return_value = profiles
        org_hub.dashboard.sensor.getOrganizationSensorReadingsLatest.return_value = [
            SensorDataBuilder().with_serial(SERIAL).build_api_device(*readings)
        ]
        await coordinator.async_refresh()
        entities = {}

        def add_entities(platform_entities, _update_before_add=False):
            entities.update((entity.entity_description.key, entity) for entity in platform_entities)

        await sensor.async_setup_entry(hass, entry, add_entities)
        await binary_sensor.async_setup_entry(hass, entry, add_entities)
        return entities, coordinator, endpoint

    yield setup
    await network_hub.async_unload()
    hass.data.pop(DOMAIN, None)


@pytest.mark.parametrize(
    ("temperature", "exceeded"), [(-1, True), (0, False), (20, False), (21, True)]
)
async def test_assigned_thresholds_are_cached_and_compared(profile_device, temperature, exceeded):
    """Combine multiple enrolled limits and keep real zero distinct from an absent threshold."""
    profiles = [
        AlertProfileBuilder(SERIAL)
        .with_condition(MT_SENSOR_TEMPERATURE, direction=MT_ALERT_BELOW, celsius=0)
        .with_condition(MT_SENSOR_CO2, concentration=1000)
        .build(),
        AlertProfileBuilder(SERIAL)
        .with_condition(MT_SENSOR_TEMPERATURE, direction=MT_ALERT_ABOVE, fahrenheit=68)
        .build(),
        AlertProfileBuilder("test-unenrolled")
        .with_condition(MT_SENSOR_HUMIDITY, direction=MT_ALERT_ABOVE, relativePercentage=2)
        .build(),
    ]
    entities, coordinator, endpoint = await profile_device(
        {"items": profiles},
        reading(MT_SENSOR_TEMPERATURE, celsius=temperature),
        reading(MT_SENSOR_HUMIDITY, relativePercentage=42),
    )
    await coordinator.async_refresh()
    endpoint.assert_awaited_once_with(NETWORK)

    limits = entities[MT_SENSOR_ALERT_THRESHOLDS]
    assert limits.available
    assert limits.native_value == 2
    assert limits.extra_state_attributes[ATTR_THRESHOLDS] == {
        MT_SENSOR_TEMPERATURE: [
            {"field": "celsius", "value": 0, "direction": MT_ALERT_BELOW},
            {"field": "fahrenheit", "value": 68, "direction": MT_ALERT_ABOVE},
        ],
        MT_SENSOR_HUMIDITY: None,
    }
    threshold = entities[MT_SENSOR_THRESHOLD_EXCEEDED]
    assert threshold.available
    assert threshold.is_on is exceeded


@pytest.mark.parametrize(
    "response",
    [
        [AlertProfileBuilder("test-unenrolled").build()],
        {"errors": ["test error"]},
        MerakiAuthenticationError("test access denied"),
    ],
)
async def test_no_assigned_profile_is_unavailable(profile_device, response):
    """Neither an unassigned profile nor a failed fetch marks a sensor as safe."""
    entities, _, _ = await profile_device(response, reading(MT_SENSOR_TEMPERATURE, celsius=18))
    assert entities[MT_SENSOR_TEMPERATURE].native_value == 18
    assert not entities[MT_SENSOR_ALERT_THRESHOLDS].available
    assert not entities[MT_SENSOR_THRESHOLD_EXCEEDED].available
    assert entities[MT_SENSOR_THRESHOLD_EXCEEDED].is_on is None


async def test_missing_threshold_is_none(profile_device):
    """An enrolled device with an empty threshold has no limit to compare."""
    profile = AlertProfileBuilder(SERIAL).with_condition(MT_SENSOR_TEMPERATURE).build()
    entities, _, _ = await profile_device([profile], reading(MT_SENSOR_TEMPERATURE, celsius=18))
    limits = entities[MT_SENSOR_ALERT_THRESHOLDS]
    assert limits.available
    assert limits.extra_state_attributes[ATTR_THRESHOLDS] == {MT_SENSOR_TEMPERATURE: None}
    assert not entities[MT_SENSOR_THRESHOLD_EXCEEDED].available
    assert entities[MT_SENSOR_THRESHOLD_EXCEEDED].is_on is None


async def test_stale_reading_leaves_comparison_unavailable(profile_device):
    """A stale measurement does not hide the configured threshold or trigger an alert."""
    profile = (
        AlertProfileBuilder(SERIAL)
        .with_condition(MT_SENSOR_TEMPERATURE, direction=MT_ALERT_ABOVE, celsius=20)
        .build()
    )
    stale_reading = (
        SensorDataBuilder()
        .with_metric(MT_SENSOR_TEMPERATURE)
        .with_timestamp(datetime.now(UTC) - timedelta(days=1))
        .build_api_reading(celsius=40)
    )
    entities, _, _ = await profile_device([profile], stale_reading)
    assert entities[MT_SENSOR_ALERT_THRESHOLDS].available
    assert entities[MT_SENSOR_ALERT_THRESHOLDS].native_value == 1
    assert not entities[MT_SENSOR_THRESHOLD_EXCEEDED].available


@pytest.mark.parametrize("opened", [False, True])
async def test_door_condition_uses_boolean_equality(profile_device, opened):
    """A door event has no numeric comparison direction in the profile."""
    profile = AlertProfileBuilder(SERIAL).with_condition(MT_SENSOR_DOOR, open=True).build()
    entities, _, _ = await profile_device(
        [profile], reading(MT_SENSOR_DOOR, open=opened), model="MT20"
    )
    threshold = entities[MT_SENSOR_THRESHOLD_EXCEEDED]
    assert threshold.available
    assert threshold.is_on is opened


@pytest.mark.parametrize(
    ("model", "metric", "field", "mixed"),
    [
        ("MT20", MT_SENSOR_DOOR, "open", False),
        ("MT20", MT_SENSOR_DOOR, "open", True),
        ("MT12", MT_SENSOR_WATER, "present", True),
    ],
)
async def test_retained_profile_event(profile_device, model, metric, field, mixed):
    """A missing event still counts and can trip a profile, but not on an empty poll."""
    profile = AlertProfileBuilder(SERIAL).with_condition(metric, **{field: True})
    if mixed:
        profile.with_condition(MT_SENSOR_TEMPERATURE, direction=MT_ALERT_ABOVE, celsius=30)
    entities, coordinator, _ = await profile_device(
        [profile.build()], reading(metric, **{field: True}), model=model
    )
    threshold = entities[MT_SENSOR_THRESHOLD_EXCEEDED]
    limits = entities[MT_SENSOR_ALERT_THRESHOLDS]
    assert threshold.is_on is True
    assert limits.native_value == 1

    async def poll(*readings):
        org = coordinator.hub.organization_hub
        org.dashboard.sensor.getOrganizationSensorReadingsLatest.return_value = [
            SensorDataBuilder().with_serial(SERIAL).build_api_device(*readings)
        ]
        org.invalidate_sensor_readings_cache()
        await coordinator.async_refresh()
        assert coordinator.last_update_success
        assert coordinator.data[SERIAL]["readings"] == list(readings)

    await poll(reading(MT_SENSOR_TEMPERATURE, celsius=18))
    assert threshold.available
    assert threshold.is_on is True
    assert limits.native_value == (2 if mixed else 1)
    assert metric in limits.extra_state_attributes[ATTR_THRESHOLDS]

    await poll(reading(metric, **{field: False}))
    assert threshold.is_on is False
    assert limits.native_value == 1
    await poll()
    assert not threshold.available
    assert not limits.available


@pytest.mark.usefixtures("enable_custom_integrations")
async def test_reload_clears_cached_alert_profile_failure_for_entry_only(hass: HomeAssistant):
    """Reloading an entry drops its cached alert profile failure without touching other entries."""
    shared_network = "synthetic-network-shared"
    serial_a = "SYNTHETIC-MT-A"
    serial_b = "SYNTHETIC-MT-B"
    key_a = "0" * 39 + "1"
    key_b = "0" * 39 + "2"

    def build_entry_and_sdk(org_id: str, api_key: str, serial: str):
        builder = (
            HubBuilder().with_api_key(api_key).with_organization(org_id).add_network(shared_network)
        )
        config = builder.build_config_entry(hass)
        entry = MockConfigEntry(
            domain=DOMAIN,
            data=dict(config.data),
            options=dict(config.options),
            version=MerakiDashboardConfigFlow.VERSION,
            minor_version=MerakiDashboardConfigFlow.MINOR_VERSION,
        )

        sdk = builder.build_mock_api()
        sdk.organizations.getOrganizationDevices.return_value = [
            MerakiDeviceBuilder()
            .as_mt_device()
            .with_model("MT10")
            .with_serial(serial)
            .with_network_id(shared_network)
            .build()
        ]
        sdk.sensor.getOrganizationSensorGatewaysConnectionsLatest = AsyncMock(return_value=[])
        sdk.sensor.getOrganizationSensorReadingsLatest.return_value = [
            SensorDataBuilder()
            .with_serial(serial)
            .build_api_device(reading(MT_SENSOR_TEMPERATURE, celsius=25))
        ]
        context = AsyncMock()
        context.__aenter__.return_value = sdk
        context.__aexit__.return_value = None
        return entry, sdk, context

    entry_a, sdk_a, context_a = build_entry_and_sdk("synthetic-org-a", key_a, serial_a)
    entry_b, sdk_b, context_b = build_entry_and_sdk("synthetic-org-b", key_b, serial_b)
    sdk_a.sensor.getNetworkSensorAlertsProfiles.return_value = {"errors": ["synthetic failure"]}
    sdk_b.sensor.getNetworkSensorAlertsProfiles.return_value = [
        AlertProfileBuilder(serial_b)
        .with_condition(MT_SENSOR_TEMPERATURE, direction=MT_ALERT_ABOVE, celsius=20)
        .build()
    ]
    contexts = {key_a: context_a, key_b: context_b}

    try:
        with patch(
            "meraki.aio.AsyncDashboardAPI",
            side_effect=lambda api_key, **_kwargs: contexts[api_key],
        ):
            entry_a.add_to_hass(hass)
            assert await hass.config_entries.async_setup(entry_a.entry_id)
            entry_b.add_to_hass(hass)
            assert await hass.config_entries.async_setup(entry_b.entry_id)
            await hass.async_block_till_done()

            entity_reg = er.async_get(hass)
            limits_a_id = entity_reg.async_get_entity_id(
                Platform.SENSOR,
                DOMAIN,
                f"{entry_a.entry_id}_{serial_a}_{MT_SENSOR_ALERT_THRESHOLDS}",
            )
            exceeded_a_id = entity_reg.async_get_entity_id(
                Platform.BINARY_SENSOR,
                DOMAIN,
                f"{entry_a.entry_id}_{serial_a}_{MT_SENSOR_THRESHOLD_EXCEEDED}",
            )
            limits_b_id = entity_reg.async_get_entity_id(
                Platform.SENSOR,
                DOMAIN,
                f"{entry_b.entry_id}_{serial_b}_{MT_SENSOR_ALERT_THRESHOLDS}",
            )
            exceeded_b_id = entity_reg.async_get_entity_id(
                Platform.BINARY_SENSOR,
                DOMAIN,
                f"{entry_b.entry_id}_{serial_b}_{MT_SENSOR_THRESHOLD_EXCEEDED}",
            )
            assert limits_a_id is not None
            assert exceeded_a_id is not None
            assert limits_b_id is not None
            assert exceeded_b_id is not None

            def state_of(entity_id: str) -> str:
                state = hass.states.get(entity_id)
                assert state is not None
                return state.state

            assert sdk_a.sensor.getNetworkSensorAlertsProfiles.await_count == 1
            assert state_of(limits_a_id) == STATE_UNAVAILABLE
            assert state_of(exceeded_a_id) == STATE_UNAVAILABLE
            assert sdk_b.sensor.getNetworkSensorAlertsProfiles.await_count == 1
            assert state_of(limits_b_id) == "1"
            assert state_of(exceeded_b_id) == "on"

            # Recover the API and verify normal polling keeps the deliberate cache TTL delay.
            sdk_a.sensor.getNetworkSensorAlertsProfiles.return_value = [
                AlertProfileBuilder(serial_a)
                .with_condition(MT_SENSOR_TEMPERATURE, direction=MT_ALERT_ABOVE, celsius=20)
                .build()
            ]
            (coord_a,) = hass.data[DOMAIN][entry_a.entry_id]["coordinators"].values()
            await coord_a.async_refresh()
            await hass.async_block_till_done()
            assert sdk_a.sensor.getNetworkSensorAlertsProfiles.await_count == 1
            assert state_of(limits_a_id) == STATE_UNAVAILABLE

            # Reloading entry A drops its cached failure and restores alert entities.
            assert await hass.config_entries.async_reload(entry_a.entry_id)
            await hass.async_block_till_done()
            assert sdk_a.sensor.getNetworkSensorAlertsProfiles.await_count == 2
            assert state_of(limits_a_id) == "1"
            assert state_of(exceeded_a_id) == "on"

            # Entry B's cached alert data remains untouched across entry A's reload.
            (coord_b,) = hass.data[DOMAIN][entry_b.entry_id]["coordinators"].values()
            await coord_b.async_refresh()
            await hass.async_block_till_done()
            assert sdk_b.sensor.getNetworkSensorAlertsProfiles.await_count == 1
            assert state_of(limits_b_id) == "1"
            assert state_of(exceeded_b_id) == "on"
    finally:
        for entry in (entry_a, entry_b):
            if entry.state is ConfigEntryState.LOADED:
                assert await hass.config_entries.async_unload(entry.entry_id)
        await hass.async_block_till_done()
