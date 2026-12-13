"""Test MT30 button presses on the real Home Assistant event platform."""

from datetime import timedelta
from unittest.mock import AsyncMock, patch

import pytest
from homeassistant.components.event import EventEntityStateAttribute
from homeassistant.const import STATE_UNKNOWN, Platform
from homeassistant.core import Event, EventStateChangedData, HomeAssistant, State, callback
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.event import async_track_state_change_event
from homeassistant.util import dt as dt_util
from pytest_homeassistant.common import MockConfigEntry, async_capture_events

from custom_components.meraki_dashboard.config_flow import MerakiDashboardConfigFlow
from custom_components.meraki_dashboard.const import (
    CONF_API_KEY,
    CONF_ORGANIZATION_ID,
    DOMAIN,
    EVENT_BUTTON_PRESSED,
    EVENT_DEVICE_SERIAL,
    EVENT_PRESS_TYPE,
    EVENT_TYPE,
    EVENT_VALUE,
    MT_EVENT_BUTTON_PRESS,
    MT_SENSOR_BUTTON,
)
from tests.builders import HubBuilder, MerakiDeviceBuilder, SensorDataBuilder
from tests.builders.device_builder import DeviceStatusBuilder


@pytest.mark.usefixtures("enable_custom_integrations")
@pytest.mark.parametrize("has_initial_press", [True, False])
async def test_mt30_button_press_entity(
    hass: HomeAssistant, caplog, monkeypatch, has_initial_press
):
    """Deliver a new batch to the device's event entity, but never replay a snapshot."""
    button = (
        MerakiDeviceBuilder()
        .as_mt_device()
        .with_model("MT30")
        .with_serial("MT-BUTTON-TEST")
        .with_name("Test button")
        .with_location(0, 0, "Test address")
        .build()
    )
    other = (
        MerakiDeviceBuilder()
        .as_mt_device()
        .with_model("MT12")
        .with_serial("MT-LEAK-TEST")
        .with_name("Test leak sensor")
        .with_location(0, 0, "Test address")
        .build()
    )
    serial = button["serial"]
    org_id = "test-org"
    sdk = HubBuilder().with_organization(org_id).add_network(button["networkId"]).build_mock_api()
    sdk.organizations.getOrganizationDevices.return_value = [button, other]
    sdk.organizations.getOrganizationDevicesAvailabilities.return_value = [
        DeviceStatusBuilder()
        .with_serial(device["serial"])
        .with_network_id(device["networkId"])
        .build()
        for device in (button, other)
    ]
    sdk.sensor.getOrganizationSensorGatewaysConnectionsLatest = AsyncMock(return_value=[])
    latest = sdk.sensor.getOrganizationSensorReadingsLatest
    start = dt_util.utcnow() - timedelta(seconds=5)

    def press(kind: str, seconds: int):
        return (
            SensorDataBuilder()
            .as_button_press(kind)
            .with_timestamp(start + timedelta(seconds=seconds))
            .build()
        )

    baseline = press("long", 0)
    short = press("short", 1)
    long = press("long", 2)
    long_again = press("long", 3)
    latest.return_value = [
        {
            "serial": serial,
            "readings": [baseline]
            if has_initial_press
            else [SensorDataBuilder().as_battery().build()],
        }
    ]

    config_entry = MockConfigEntry(
        domain=DOMAIN,
        version=MerakiDashboardConfigFlow.VERSION,
        minor_version=MerakiDashboardConfigFlow.MINOR_VERSION,
        data={CONF_API_KEY: "a" * 40, CONF_ORGANIZATION_ID: org_id},
    )
    config_entry.add_to_hass(hass)
    bus_events = async_capture_events(hass, EVENT_TYPE)
    client = AsyncMock()
    client.__aenter__.return_value = sdk
    client.__aexit__.return_value = None

    with patch("meraki.aio.AsyncDashboardAPI", return_value=client):
        assert await hass.config_entries.async_setup(config_entry.entry_id)
        await hass.async_block_till_done()
        try:
            registry = er.async_get(hass)
            unique_id = f"{config_entry.entry_id}_{serial}"
            entity_id = registry.async_get_entity_id(
                Platform.EVENT, DOMAIN, f"{unique_id}_{MT_EVENT_BUTTON_PRESS}"
            )
            assert entity_id is not None
            assert (
                registry.async_get_entity_id(
                    Platform.EVENT,
                    DOMAIN,
                    f"{config_entry.entry_id}_{other['serial']}_{MT_EVENT_BUTTON_PRESS}",
                )
                is None
            )
            initial_state = hass.states.get(entity_id)
            assert initial_state is not None and initial_state.state == STATE_UNKNOWN
            if has_initial_press:
                legacy_id = registry.async_get_entity_id(
                    Platform.SENSOR, DOMAIN, f"{unique_id}_{MT_SENSOR_BUTTON}"
                )
                assert legacy_id is not None and hass.states.get(legacy_id) is not None
                legacy_entry = registry.async_get(legacy_id)
                event_entry = registry.async_get(entity_id)
                assert legacy_entry and event_entry and event_entry.device_id
                assert legacy_entry.device_id == event_entry.device_id
                assert "The MT Button sensor is deprecated" in caplog.text

            states: list[State] = []

            @callback
            def capture_state(event: Event[EventStateChangedData]) -> None:
                if (state := event.data["new_state"]) is not None:
                    states.append(state)

            config_entry.async_on_unload(
                async_track_state_change_event(hass, entity_id, capture_state)
            )
            entry_data = hass.data[DOMAIN][config_entry.entry_id]
            coordinator = next(iter(entry_data["coordinators"].values()))
            cache_clock = hass.loop.time()
            monkeypatch.setattr(entry_data["organization_hub"], "_cache_now", lambda: cache_clock)

            async def poll(readings):
                nonlocal cache_clock
                cache_clock += 3600
                latest.return_value = [{"serial": serial, "readings": readings}]
                await coordinator.async_refresh()
                await hass.async_block_till_done()

            await poll([long, short])
            await poll([baseline, short, long])
            await poll([long_again, long])

            assert [
                (
                    state.attributes[EventEntityStateAttribute.EVENT_TYPE],
                    state.attributes[EVENT_PRESS_TYPE],
                )
                for state in states
            ] == [(EVENT_BUTTON_PRESSED, kind) for kind in ("short", "long", "long")]
            assert states[0].state < states[1].state < states[2].state
            assert hass.states.get(entity_id) == states[-1]
            assert [
                (event.data[EVENT_TYPE], event.data[EVENT_DEVICE_SERIAL], event.data[EVENT_VALUE])
                for event in bus_events
            ] == [
                (EVENT_BUTTON_PRESSED, serial, kind)
                for kind in (("short", "long", "long") if has_initial_press else ("long", "long"))
            ]
        finally:
            assert await hass.config_entries.async_unload(config_entry.entry_id)
            await hass.async_block_till_done()
