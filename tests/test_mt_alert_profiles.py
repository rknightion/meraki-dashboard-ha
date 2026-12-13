"""Exercise the MT alert profile endpoint through the entity platforms."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest

from custom_components.meraki_dashboard import binary_sensor, sensor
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
