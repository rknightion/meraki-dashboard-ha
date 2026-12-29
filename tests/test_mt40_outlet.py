"""Exercise MT40 control through Home Assistant, with a synthetic Dashboard."""

from unittest.mock import AsyncMock, call, patch

import pytest
from homeassistant.const import (
    ATTR_ENTITY_ID,
    SERVICE_TURN_OFF,
    SERVICE_TURN_ON,
    STATE_ON,
    Platform,
)
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.translation import async_get_translations
from pytest_homeassistant.common import MockConfigEntry

from custom_components.meraki_dashboard.config_flow import MerakiDashboardConfigFlow
from custom_components.meraki_dashboard.const import (
    CONF_API_KEY,
    CONF_MT40_OUTLET_CONTROL,
    CONF_MT_REFRESH_ENABLED,
    CONF_ORGANIZATION_ID,
    DOMAIN,
    MT_SENSOR_DOWNSTREAM_POWER,
    MT_SENSOR_REMOTE_LOCKOUT_SWITCH,
)
from tests.builders import HubBuilder, MerakiDeviceBuilder, SensorDataBuilder


@pytest.mark.usefixtures("enable_custom_integrations")
@pytest.mark.parametrize("locale", ["en", "de", "es", "fr"])
async def test_mt40_outlet_options_field_has_description(hass: HomeAssistant, locale: str) -> None:
    """Home Assistant can load help text for the MT40 outlet toggle."""
    translations = await async_get_translations(hass, locale, "options", integrations=[DOMAIN])
    key = f"component.{DOMAIN}.options.step.init.data_description.{CONF_MT40_OUTLET_CONTROL}"
    assert translations.get(key, "").strip(), f"{locale}: missing MT40 outlet field description"


@pytest.mark.usefixtures("enable_custom_integrations")
@pytest.mark.parametrize(
    ("enabled", "locked"), [(False, False), (True, True), (True, None), (True, False)]
)
async def test_mt40_outlet(hass: HomeAssistant, enabled, locked):
    """Only an opted-in, unlocked MT40 can receive power commands."""
    device = (
        MerakiDeviceBuilder().as_mt_device().with_model("MT40").with_serial("TEST-OUTLET").build()
    )
    serial = device["serial"]
    sdk = (
        HubBuilder().with_organization("test-org").add_network(device["networkId"]).build_mock_api()
    )
    sdk.organizations.getOrganizationDevices.return_value = [device]
    sdk.sensor.getOrganizationSensorGatewaysConnectionsLatest = AsyncMock(return_value=[])
    power = (
        SensorDataBuilder().with_metric(MT_SENSOR_DOWNSTREAM_POWER).with_current_timestamp().build()
    )
    power[MT_SENSOR_DOWNSTREAM_POWER] = {"enabled": True}
    lock = (
        SensorDataBuilder()
        .with_metric(MT_SENSOR_REMOTE_LOCKOUT_SWITCH)
        .with_current_timestamp()
        .build()
    )
    lock[MT_SENSOR_REMOTE_LOCKOUT_SWITCH] = {"locked": locked}
    sdk.sensor.getOrganizationSensorReadingsLatest.return_value = [
        {"serial": serial, "readings": [power, lock]}
    ]
    write = sdk.sensor.createDeviceSensorCommand = AsyncMock(return_value={"status": "completed"})
    client = AsyncMock()
    client.__aenter__.return_value = sdk
    client.__aexit__.return_value = None
    entry = MockConfigEntry(
        domain=DOMAIN,
        version=MerakiDashboardConfigFlow.VERSION,
        minor_version=MerakiDashboardConfigFlow.MINOR_VERSION,
        data={CONF_API_KEY: "a" * 40, CONF_ORGANIZATION_ID: "test-org"},
        options={CONF_MT_REFRESH_ENABLED: False},
    )
    entry.add_to_hass(hass)
    with patch("meraki.aio.AsyncDashboardAPI", return_value=client):
        if enabled:
            flow = await hass.config_entries.options.async_init(entry.entry_id)
            await hass.config_entries.options.async_configure(
                flow["flow_id"], user_input={CONF_MT40_OUTLET_CONTROL: True}
            )
            assert entry.options[CONF_MT40_OUTLET_CONTROL] is True
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()
        try:
            switches = hass.states.async_all(Platform.SWITCH)
            write.assert_not_awaited()
            if not enabled:
                assert switches == []
                return
            (outlet,) = switches
            assert outlet.state == STATE_ON

            async def command(service):
                await hass.services.async_call(
                    Platform.SWITCH, service, {ATTR_ENTITY_ID: outlet.entity_id}, blocking=True
                )

            if locked is not False:
                with pytest.raises(HomeAssistantError, match="lockout"):
                    await command(SERVICE_TURN_OFF)
                write.assert_not_awaited()
                return

            await command(SERVICE_TURN_OFF)
            await command(SERVICE_TURN_ON)
            assert write.await_args_list == [
                call(serial, "disableDownstreamPower"),
                call(serial, "enableDownstreamPower"),
            ]
            write.return_value = {"status": "pending", "commandId": "test-command"}
            sdk.sensor.getDeviceSensorCommand = AsyncMock(return_value={"status": "failed"})
            with pytest.raises(HomeAssistantError, match="command failed"):
                await command(SERVICE_TURN_OFF)
            sdk.sensor.getDeviceSensorCommand.assert_awaited_once_with(serial, "test-command")
            write.side_effect = PermissionError
            with pytest.raises(HomeAssistantError, match="write access"):
                await command(SERVICE_TURN_ON)
        finally:
            assert await hass.config_entries.async_unload(entry.entry_id)
            await hass.async_block_till_done()
