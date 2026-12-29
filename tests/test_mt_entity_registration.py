"""Exercise MT registration through Home Assistant config-entry setup."""

import logging
import zlib
from datetime import UTC, datetime, timedelta
from itertools import count
from unittest.mock import AsyncMock, patch

import pytest
from freezegun import freeze_time
from homeassistant.components.button.const import DOMAIN as BUTTON_DOMAIN
from homeassistant.components.button.const import ButtonService
from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import ATTR_ENTITY_ID, STATE_OFF, STATE_ON, STATE_UNAVAILABLE, Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant.common import MockConfigEntry

from custom_components.meraki_dashboard.config_flow import MerakiDashboardConfigFlow
from custom_components.meraki_dashboard.const import (
    CONF_AUTO_DISCOVERY,
    CONF_MT40_OUTLET_CONTROL,
    CONF_MT_REFRESH_ENABLED,
    CONF_SELECTED_DEVICES,
    DOMAIN,
    MT_EVENT_BUTTON_PRESS,
    MT_SENSOR_ALERT_THRESHOLDS,
    MT_SENSOR_APPARENT_POWER,
    MT_SENSOR_BATTERY,
    MT_SENSOR_BUTTON,
    MT_SENSOR_CO2,
    MT_SENSOR_CURRENT,
    MT_SENSOR_DOOR,
    MT_SENSOR_DOWNSTREAM_POWER,
    MT_SENSOR_FREQUENCY,
    MT_SENSOR_HUMIDITY,
    MT_SENSOR_INDOOR_AIR_QUALITY,
    MT_SENSOR_LAST_SEEN,
    MT_SENSOR_NO2,
    MT_SENSOR_NOISE,
    MT_SENSOR_O3,
    MT_SENSOR_PM10,
    MT_SENSOR_PM25,
    MT_SENSOR_POWER_FACTOR,
    MT_SENSOR_REAL_POWER,
    MT_SENSOR_REMOTE_LOCKOUT_SWITCH,
    MT_SENSOR_SIGNAL_STRENGTH,
    MT_SENSOR_TEMPERATURE,
    MT_SENSOR_THRESHOLD_EXCEEDED,
    MT_SENSOR_TVOC,
    MT_SENSOR_VOLTAGE,
    MT_SENSOR_WATER,
    MT_SWITCH_OUTLET,
    ORG_SENSOR_DEVICE_COUNT,
    SENSOR_TYPE_MT,
)
from tests.builders import HubBuilder, MerakiDeviceBuilder, SensorDataBuilder


@pytest.mark.usefixtures("enable_custom_integrations")
async def test_mt_with_no_supported_metrics_registers_diagnostics_only(hass: HomeAssistant):
    """An unknown MT model still gets diagnostics when none of its readings are supported."""
    serial = "synthetic-mt-no-supported-metrics"
    network = "synthetic-network"
    device = (
        MerakiDeviceBuilder()
        .as_mt_device()
        .with_model("MT99")
        .with_serial(serial)
        .with_network_id(network)
        .with_location(0, 0, "Synthetic address")
        .build()
    )
    builder = HubBuilder().with_organization("synthetic-organisation").add_network(network)
    sdk = builder.build_mock_api()
    sdk.organizations.getOrganizationDevices.return_value = [device]
    sdk.sensor.getOrganizationSensorGatewaysConnectionsLatest = AsyncMock(return_value=[])
    # Known MT models create all model-supported entities even on partial or
    # mismatched first payloads (#828); unknown models still filter by readings.
    readings = SensorDataBuilder().with_serial(serial).with_metric("unsupportedMetric")
    sdk.sensor.getOrganizationSensorReadingsLatest.return_value = [
        readings.build_api_device(readings.build_api_reading(value=1))
    ]

    config = builder.build_config_entry(hass)
    entry = MockConfigEntry(
        domain=DOMAIN,
        data=dict(config.data),
        options=dict(config.options),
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

        device_uid = f"{entry.entry_id}_{serial}"
        registered_device = dr.async_get(hass).async_get_device_by_identifier(
            (DOMAIN, device_uid), entry.entry_id
        )
        assert registered_device is not None
        entities = er.async_entries_for_device(
            er.async_get(hass), registered_device.id, include_disabled_entities=True
        )
        assert {
            (entity.domain, entity.unique_id)
            for entity in entities
            if entity.domain in (Platform.SENSOR, Platform.BINARY_SENSOR)
        } == {
            (Platform.SENSOR, f"{device_uid}_{MT_SENSOR_LAST_SEEN}"),
            (Platform.SENSOR, f"{device_uid}_{MT_SENSOR_SIGNAL_STRENGTH}"),
            (Platform.SENSOR, f"{device_uid}_{MT_SENSOR_ALERT_THRESHOLDS}"),
            (Platform.BINARY_SENSOR, f"{device_uid}_{MT_SENSOR_THRESHOLD_EXCEEDED}"),
        }
    finally:
        if entry.state is ConfigEntryState.LOADED:
            assert await hass.config_entries.async_unload(entry.entry_id)
            await hass.async_block_till_done()


@pytest.mark.usefixtures("enable_custom_integrations")
async def test_mt_device_registration_links_parent_without_via_device_deprecation(
    hass: HomeAssistant, caplog: pytest.LogCaptureFixture
):
    """Native config entry setup links MT devices via parent registry IDs without via_device."""
    serial = "synthetic-mt-parent-link"
    org_id = "synthetic-organisation"
    network = "synthetic-network"
    device = (
        MerakiDeviceBuilder()
        .as_mt_device()
        .with_model("MT20")
        .with_serial(serial)
        .with_network_id(network)
        .with_location(0, 0, "Synthetic address")
        .build()
    )
    builder = HubBuilder().with_organization(org_id).add_network(network)
    sdk = builder.build_mock_api()
    sdk.organizations.getOrganizationDevices.return_value = [device]
    sdk.sensor.getOrganizationSensorGatewaysConnectionsLatest = AsyncMock(return_value=[])
    readings = SensorDataBuilder().with_serial(serial).with_metric(MT_SENSOR_DOOR)
    sdk.sensor.getOrganizationSensorReadingsLatest.return_value = [
        readings.build_api_device(readings.build_api_reading(open=False))
    ]

    config = builder.build_config_entry(hass)
    entry = MockConfigEntry(
        domain=DOMAIN,
        data=dict(config.data),
        options=dict(config.options),
        version=MerakiDashboardConfigFlow.VERSION,
        minor_version=MerakiDashboardConfigFlow.MINOR_VERSION,
    )
    entry.add_to_hass(hass)
    context = AsyncMock()
    context.__aenter__.return_value = sdk
    context.__aexit__.return_value = None

    try:
        with (
            caplog.at_level(logging.WARNING),
            patch("meraki.aio.AsyncDashboardAPI", return_value=context),
        ):
            assert await hass.config_entries.async_setup(entry.entry_id)
            await hass.async_block_till_done()

        bad_records = [
            record
            for record in caplog.records
            if record.levelno >= logging.ERROR
            or "via_device" in record.getMessage()
            or (record.exc_text and "via_device" in record.exc_text)
        ]
        assert bad_records == []

        device_registry = dr.async_get(hass)
        org_device = device_registry.async_get_device_by_identifier(
            (DOMAIN, f"{org_id}_org"), entry.entry_id
        )
        hub_device = device_registry.async_get_device_by_identifier(
            (DOMAIN, f"{network}_{SENSOR_TYPE_MT}"), entry.entry_id
        )
        device_uid = f"{entry.entry_id}_{serial}"
        mt_device = device_registry.async_get_device_by_identifier(
            (DOMAIN, device_uid), entry.entry_id
        )
        assert org_device is not None
        assert org_device.via_device_id is None
        assert hub_device is not None
        assert hub_device.via_device_id == org_device.id
        assert mt_device is not None
        assert mt_device.via_device_id == hub_device.id

        entities = er.async_entries_for_device(
            er.async_get(hass), mt_device.id, include_disabled_entities=True
        )
        assert {
            (entity.domain, entity.unique_id)
            for entity in entities
            if entity.domain in (Platform.SENSOR, Platform.BINARY_SENSOR)
        } >= {
            (Platform.SENSOR, f"{device_uid}_{MT_SENSOR_LAST_SEEN}"),
            (Platform.SENSOR, f"{device_uid}_{MT_SENSOR_SIGNAL_STRENGTH}"),
            (Platform.SENSOR, f"{device_uid}_{MT_SENSOR_ALERT_THRESHOLDS}"),
            (Platform.BINARY_SENSOR, f"{device_uid}_{MT_SENSOR_THRESHOLD_EXCEEDED}"),
            (Platform.BINARY_SENSOR, f"{device_uid}_{MT_SENSOR_DOOR}"),
        }
    finally:
        if entry.state is ConfigEntryState.LOADED:
            assert await hass.config_entries.async_unload(entry.entry_id)
            await hass.async_block_till_done()


@pytest.mark.usefixtures("enable_custom_integrations")
async def test_mt_device_registration_completes_when_parent_is_absent(
    hass: HomeAssistant, caplog: pytest.LogCaptureFixture
):
    """MT entity registration completes without a false link when the hub parent is absent."""
    serial = "synthetic-mt-absent-parent"
    org_id = "synthetic-organisation"
    network = "synthetic-network"
    device = (
        MerakiDeviceBuilder()
        .as_mt_device()
        .with_model("MT20")
        .with_serial(serial)
        .with_network_id(network)
        .with_location(0, 0, "Synthetic address")
        .build()
    )
    builder = HubBuilder().with_organization(org_id).add_network(network)
    sdk = builder.build_mock_api()
    sdk.organizations.getOrganizationDevices.return_value = [device]
    sdk.sensor.getOrganizationSensorGatewaysConnectionsLatest = AsyncMock(return_value=[])
    readings = SensorDataBuilder().with_serial(serial).with_metric(MT_SENSOR_DOOR)
    sdk.sensor.getOrganizationSensorReadingsLatest.return_value = [
        readings.build_api_device(readings.build_api_reading(open=False))
    ]

    config = builder.build_config_entry(hass)
    entry = MockConfigEntry(
        domain=DOMAIN,
        data=dict(config.data),
        options=dict(config.options),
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

            assert await hass.config_entries.async_unload_platforms(entry, [Platform.BINARY_SENSOR])
            await hass.async_block_till_done()

            device_registry = dr.async_get(hass)
            device_uid = f"{entry.entry_id}_{serial}"
            mt_device = device_registry.async_get_device_by_identifier(
                (DOMAIN, device_uid), entry.entry_id
            )
            hub_device = device_registry.async_get_device_by_identifier(
                (DOMAIN, f"{network}_{SENSOR_TYPE_MT}"), entry.entry_id
            )
            assert mt_device is not None
            assert hub_device is not None
            device_registry.async_remove_device(mt_device.id)
            device_registry.async_remove_device(hub_device.id)

            caplog.clear()
            with caplog.at_level(logging.WARNING):
                await hass.config_entries.async_forward_entry_setups(
                    entry, [Platform.BINARY_SENSOR]
                )
                await hass.async_block_till_done()

        bad_records = [
            record
            for record in caplog.records
            if record.levelno >= logging.ERROR
            or "via_device" in record.getMessage()
            or (record.exc_text and "via_device" in record.exc_text)
        ]
        assert bad_records == []

        assert (
            device_registry.async_get_device_by_identifier(
                (DOMAIN, f"{network}_{SENSOR_TYPE_MT}"), entry.entry_id
            )
            is None
        )
        reregistered_mt = device_registry.async_get_device_by_identifier(
            (DOMAIN, device_uid), entry.entry_id
        )
        assert reregistered_mt is not None
        assert reregistered_mt.via_device_id is None

        entities = er.async_entries_for_device(
            er.async_get(hass), reregistered_mt.id, include_disabled_entities=True
        )
        assert {
            (entity.domain, entity.unique_id)
            for entity in entities
            if entity.domain == Platform.BINARY_SENSOR
        } >= {
            (Platform.BINARY_SENSOR, f"{device_uid}_{MT_SENSOR_THRESHOLD_EXCEEDED}"),
            (Platform.BINARY_SENSOR, f"{device_uid}_{MT_SENSOR_DOOR}"),
        }
    finally:
        if entry.state is ConfigEntryState.LOADED:
            assert await hass.config_entries.async_unload(entry.entry_id)
            await hass.async_block_till_done()


def _mt_reading(
    serial: str, metric: str, timestamp: datetime, **fields: object
) -> dict[str, object]:
    """Build a fresh API reading entry for one MT metric."""
    builder = SensorDataBuilder().with_serial(serial).with_metric(metric).with_timestamp(timestamp)
    return builder.build_api_reading(**fields)


@pytest.mark.usefixtures("enable_custom_integrations")
async def test_mt15_partial_first_poll_creates_all_supported_entities(
    hass: HomeAssistant, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A known MT15 creates all supported entities on a partial first poll and reports later ones."""
    serial = "synthetic-mt15-partial"
    network = "synthetic-network"
    device = (
        MerakiDeviceBuilder()
        .as_mt_device()
        .with_model("MT15")
        .with_serial(serial)
        .with_network_id(network)
        .with_location(0, 0, "Synthetic address")
        .build()
    )
    builder = HubBuilder().with_organization("synthetic-organisation").add_network(network)
    sdk = builder.build_mock_api()
    sdk.organizations.getOrganizationDevices.return_value = [device]
    sdk.sensor.getOrganizationSensorGatewaysConnectionsLatest = AsyncMock(return_value=[])

    now = datetime.now(UTC)
    sdk.sensor.getOrganizationSensorReadingsLatest.return_value = [
        SensorDataBuilder()
        .with_serial(serial)
        .build_api_device(_mt_reading(serial, MT_SENSOR_TEMPERATURE, now, celsius=21.5))
    ]

    config = builder.build_config_entry(hass)
    entry = MockConfigEntry(
        domain=DOMAIN,
        data=dict(config.data),
        options={**config.options, CONF_MT_REFRESH_ENABLED: False},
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

        device_uid = f"{entry.entry_id}_{serial}"
        registry = er.async_get(hass)
        registered_device = dr.async_get(hass).async_get_device_by_identifier(
            (DOMAIN, device_uid), entry.entry_id
        )
        assert registered_device is not None

        entities = er.async_entries_for_device(
            registry, registered_device.id, include_disabled_entities=True
        )
        expected_supported_sensors = {
            MT_SENSOR_TEMPERATURE,
            MT_SENSOR_HUMIDITY,
            MT_SENSOR_INDOOR_AIR_QUALITY,
            MT_SENSOR_PM25,
            MT_SENSOR_NOISE,
            MT_SENSOR_TVOC,
            MT_SENSOR_CO2,
        }
        expected_diagnostic_sensors = {
            MT_SENSOR_LAST_SEEN,
            MT_SENSOR_SIGNAL_STRENGTH,
            MT_SENSOR_ALERT_THRESHOLDS,
        }
        assert {
            (entity.domain, entity.unique_id)
            for entity in entities
            if entity.domain in (Platform.SENSOR, Platform.BINARY_SENSOR)
        } == {
            *(
                (Platform.SENSOR, f"{device_uid}_{metric}")
                for metric in (expected_supported_sensors | expected_diagnostic_sensors)
            ),
            (Platform.BINARY_SENSOR, f"{device_uid}_{MT_SENSOR_THRESHOLD_EXCEEDED}"),
        }

        unsupported_metrics = (
            MT_SENSOR_BATTERY,
            MT_SENSOR_WATER,
            MT_SENSOR_DOOR,
            MT_SENSOR_REAL_POWER,
            f"{MT_SENSOR_REAL_POWER}_energy",
            MT_SENSOR_NO2,
            MT_SENSOR_O3,
            MT_SENSOR_PM10,
            MT_SENSOR_BUTTON,
        )
        for metric in unsupported_metrics:
            assert (
                registry.async_get_entity_id(Platform.SENSOR, DOMAIN, f"{device_uid}_{metric}")
                is None
            )
            assert (
                registry.async_get_entity_id(
                    Platform.BINARY_SENSOR, DOMAIN, f"{device_uid}_{metric}"
                )
                is None
            )

        def state_for(domain: Platform, metric: str) -> str:
            entity_id = registry.async_get_entity_id(domain, DOMAIN, f"{device_uid}_{metric}")
            assert entity_id is not None
            state = hass.states.get(entity_id)
            assert state is not None
            return state.state

        assert float(state_for(Platform.SENSOR, MT_SENSOR_TEMPERATURE)) == pytest.approx(21.5)
        for omitted_metric in expected_supported_sensors - {MT_SENSOR_TEMPERATURE}:
            assert state_for(Platform.SENSOR, omitted_metric) == STATE_UNAVAILABLE

        entry_data = hass.data[DOMAIN][entry.entry_id]
        coordinator = next(iter(entry_data["coordinators"].values()))
        cache_clock = hass.loop.time() + 3600
        monkeypatch.setattr(entry_data["organization_hub"], "_cache_now", lambda: cache_clock)

        later = datetime.now(UTC)
        sdk.sensor.getOrganizationSensorReadingsLatest.return_value = [
            SensorDataBuilder()
            .with_serial(serial)
            .build_api_device(
                _mt_reading(serial, MT_SENSOR_TEMPERATURE, later, celsius=22.0),
                _mt_reading(serial, MT_SENSOR_HUMIDITY, later, relativePercentage=48.0),
                _mt_reading(serial, MT_SENSOR_INDOOR_AIR_QUALITY, later, score=91),
                _mt_reading(serial, MT_SENSOR_PM25, later, concentration=12.0),
                _mt_reading(serial, MT_SENSOR_NOISE, later, ambient={"level": 42}),
                _mt_reading(serial, MT_SENSOR_TVOC, later, concentration=130.0),
                _mt_reading(serial, MT_SENSOR_CO2, later, concentration=550.0),
            )
        ]

        with patch("meraki.aio.AsyncDashboardAPI", return_value=context):
            await coordinator.async_refresh()
            await hass.async_block_till_done()

        assert float(state_for(Platform.SENSOR, MT_SENSOR_TEMPERATURE)) == pytest.approx(22.0)
        assert float(state_for(Platform.SENSOR, MT_SENSOR_HUMIDITY)) == pytest.approx(48.0)
        assert float(state_for(Platform.SENSOR, MT_SENSOR_INDOOR_AIR_QUALITY)) == pytest.approx(
            91.0
        )
        assert float(state_for(Platform.SENSOR, MT_SENSOR_PM25)) == pytest.approx(12.0)
        assert float(state_for(Platform.SENSOR, MT_SENSOR_NOISE)) == pytest.approx(42.0)
        assert float(state_for(Platform.SENSOR, MT_SENSOR_TVOC)) == pytest.approx(130.0)
        assert float(state_for(Platform.SENSOR, MT_SENSOR_CO2)) == pytest.approx(550.0)
    finally:
        if entry.state is ConfigEntryState.LOADED:
            assert await hass.config_entries.async_unload(entry.entry_id)
            await hass.async_block_till_done()


@pytest.mark.usefixtures("enable_custom_integrations")
@pytest.mark.parametrize("model", ["MT15", "MT99"])
async def test_mt_air_quality_entities_require_device_readings(
    hass: HomeAssistant, model: str
) -> None:
    """Known and unknown MT models get these sensors only when they report them."""
    reporting = "synthetic-mt-air-quality"
    non_reporting = "synthetic-mt-temperature-only"
    network = "synthetic-network"
    concentrations = {MT_SENSOR_NO2: 21.0, MT_SENSOR_O3: 33.5, MT_SENSOR_PM10: 0.0}
    builder = HubBuilder().with_organization("synthetic-organisation").add_network(network)
    sdk = builder.build_mock_api()
    sdk.organizations.getOrganizationDevices.return_value = [
        MerakiDeviceBuilder()
        .as_mt_device()
        .with_model(model)
        .with_serial(serial)
        .with_network_id(network)
        .with_location(0, 0, "Synthetic address")
        .build()
        for serial in (reporting, non_reporting)
    ]
    sdk.sensor.getOrganizationSensorGatewaysConnectionsLatest = AsyncMock(return_value=[])
    now = datetime.now(UTC)
    sdk.sensor.getOrganizationSensorReadingsLatest.return_value = [
        SensorDataBuilder()
        .with_serial(reporting)
        .build_api_device(
            _mt_reading(reporting, MT_SENSOR_TEMPERATURE, now, celsius=21.5),
            *(
                _mt_reading(reporting, metric, now, concentration=value)
                for metric, value in concentrations.items()
            ),
        ),
        SensorDataBuilder()
        .with_serial(non_reporting)
        .build_api_device(_mt_reading(non_reporting, MT_SENSOR_TEMPERATURE, now, celsius=21.5)),
    ]

    config = builder.build_config_entry(hass)
    entry = MockConfigEntry(
        domain=DOMAIN,
        data=dict(config.data),
        options={**config.options, CONF_MT_REFRESH_ENABLED: False},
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

        registry = er.async_get(hass)
        for serial in (reporting, non_reporting):
            assert registry.async_get_entity_id(
                Platform.SENSOR, DOMAIN, f"{entry.entry_id}_{serial}_{MT_SENSOR_TEMPERATURE}"
            )
        for metric, value in concentrations.items():
            assert (
                registry.async_get_entity_id(
                    Platform.SENSOR, DOMAIN, f"{entry.entry_id}_{non_reporting}_{metric}"
                )
                is None
            )
            entity_id = registry.async_get_entity_id(
                Platform.SENSOR, DOMAIN, f"{entry.entry_id}_{reporting}_{metric}"
            )
            assert entity_id is not None, f"{model} reported {metric} but has no sensor entity"
            state = hass.states.get(entity_id)
            assert state is not None
            assert float(state.state) == pytest.approx(value)
    finally:
        if entry.state is ConfigEntryState.LOADED:
            assert await hass.config_entries.async_unload(entry.entry_id)
            await hass.async_block_till_done()


@pytest.mark.usefixtures("enable_custom_integrations")
async def test_mt40_partial_first_poll_creates_energy_and_binary_entities(
    hass: HomeAssistant, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A known MT40 creates derived energy and binary entities even when omitted initially."""
    serial = "synthetic-mt40-partial"
    network = "synthetic-network"
    device = (
        MerakiDeviceBuilder()
        .as_mt_device()
        .with_model("MT40")
        .with_serial(serial)
        .with_network_id(network)
        .with_location(0, 0, "Synthetic address")
        .build()
    )
    builder = HubBuilder().with_organization("synthetic-organisation").add_network(network)
    sdk = builder.build_mock_api()
    sdk.organizations.getOrganizationDevices.return_value = [device]
    sdk.sensor.getOrganizationSensorGatewaysConnectionsLatest = AsyncMock(return_value=[])

    now = datetime.now(UTC)
    sdk.sensor.getOrganizationSensorReadingsLatest.return_value = [
        SensorDataBuilder()
        .with_serial(serial)
        .build_api_device(_mt_reading(serial, MT_SENSOR_VOLTAGE, now, level=120.5))
    ]

    config = builder.build_config_entry(hass)
    entry = MockConfigEntry(
        domain=DOMAIN,
        data=dict(config.data),
        options={**config.options, CONF_MT_REFRESH_ENABLED: False},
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

        device_uid = f"{entry.entry_id}_{serial}"
        registry = er.async_get(hass)
        registered_device = dr.async_get(hass).async_get_device_by_identifier(
            (DOMAIN, device_uid), entry.entry_id
        )
        assert registered_device is not None

        energy_key = f"{MT_SENSOR_REAL_POWER}_energy"
        expected_sensors = {
            MT_SENSOR_REAL_POWER,
            energy_key,
            MT_SENSOR_APPARENT_POWER,
            MT_SENSOR_VOLTAGE,
            MT_SENSOR_CURRENT,
            MT_SENSOR_FREQUENCY,
            MT_SENSOR_POWER_FACTOR,
            MT_SENSOR_LAST_SEEN,
            MT_SENSOR_SIGNAL_STRENGTH,
            MT_SENSOR_ALERT_THRESHOLDS,
        }
        expected_binary_sensors = {
            MT_SENSOR_DOWNSTREAM_POWER,
            MT_SENSOR_REMOTE_LOCKOUT_SWITCH,
            MT_SENSOR_THRESHOLD_EXCEEDED,
        }
        entities = er.async_entries_for_device(
            registry, registered_device.id, include_disabled_entities=True
        )
        assert {
            (entity.domain, entity.unique_id)
            for entity in entities
            if entity.domain in (Platform.SENSOR, Platform.BINARY_SENSOR)
        } == {
            *((Platform.SENSOR, f"{device_uid}_{metric}") for metric in expected_sensors),
            *(
                (Platform.BINARY_SENSOR, f"{device_uid}_{metric}")
                for metric in expected_binary_sensors
            ),
        }

        for metric in (
            MT_SENSOR_TEMPERATURE,
            MT_SENSOR_HUMIDITY,
            MT_SENSOR_BATTERY,
            MT_SENSOR_WATER,
            MT_SENSOR_DOOR,
            MT_SENSOR_CO2,
        ):
            assert (
                registry.async_get_entity_id(Platform.SENSOR, DOMAIN, f"{device_uid}_{metric}")
                is None
            )
            assert (
                registry.async_get_entity_id(
                    Platform.BINARY_SENSOR, DOMAIN, f"{device_uid}_{metric}"
                )
                is None
            )

        def state_for(domain: Platform, metric: str) -> str:
            entity_id = registry.async_get_entity_id(domain, DOMAIN, f"{device_uid}_{metric}")
            assert entity_id is not None
            state = hass.states.get(entity_id)
            assert state is not None
            return state.state

        assert float(state_for(Platform.SENSOR, MT_SENSOR_VOLTAGE)) == pytest.approx(120.5)
        for omitted_sensor in (
            MT_SENSOR_REAL_POWER,
            energy_key,
            MT_SENSOR_APPARENT_POWER,
            MT_SENSOR_CURRENT,
            MT_SENSOR_FREQUENCY,
            MT_SENSOR_POWER_FACTOR,
        ):
            assert state_for(Platform.SENSOR, omitted_sensor) == STATE_UNAVAILABLE
        for omitted_binary in (MT_SENSOR_DOWNSTREAM_POWER, MT_SENSOR_REMOTE_LOCKOUT_SWITCH):
            assert state_for(Platform.BINARY_SENSOR, omitted_binary) == STATE_UNAVAILABLE

        entry_data = hass.data[DOMAIN][entry.entry_id]
        coordinator = next(iter(entry_data["coordinators"].values()))
        cache_clock = hass.loop.time() + 3600
        monkeypatch.setattr(entry_data["organization_hub"], "_cache_now", lambda: cache_clock)

        later = datetime.now(UTC)
        sdk.sensor.getOrganizationSensorReadingsLatest.return_value = [
            SensorDataBuilder()
            .with_serial(serial)
            .build_api_device(
                _mt_reading(serial, MT_SENSOR_REAL_POWER, later, draw=120.0),
                _mt_reading(serial, MT_SENSOR_APPARENT_POWER, later, draw=125.0),
                _mt_reading(serial, MT_SENSOR_VOLTAGE, later, level=121.0),
                _mt_reading(serial, MT_SENSOR_CURRENT, later, draw=1.05),
                _mt_reading(serial, MT_SENSOR_FREQUENCY, later, level=60.0),
                _mt_reading(serial, MT_SENSOR_POWER_FACTOR, later, percentage=96.0),
                _mt_reading(serial, MT_SENSOR_DOWNSTREAM_POWER, later, enabled=True),
                _mt_reading(serial, MT_SENSOR_REMOTE_LOCKOUT_SWITCH, later, locked=False),
            )
        ]

        with patch("meraki.aio.AsyncDashboardAPI", return_value=context):
            await coordinator.async_refresh()
            await hass.async_block_till_done()

        assert float(state_for(Platform.SENSOR, MT_SENSOR_REAL_POWER)) == pytest.approx(120.0)
        assert float(state_for(Platform.SENSOR, energy_key)) == pytest.approx(0.0)
        assert float(state_for(Platform.SENSOR, MT_SENSOR_APPARENT_POWER)) == pytest.approx(125.0)
        assert float(state_for(Platform.SENSOR, MT_SENSOR_VOLTAGE)) == pytest.approx(121.0)
        assert float(state_for(Platform.SENSOR, MT_SENSOR_CURRENT)) == pytest.approx(1.05)
        assert float(state_for(Platform.SENSOR, MT_SENSOR_FREQUENCY)) == pytest.approx(60.0)
        assert float(state_for(Platform.SENSOR, MT_SENSOR_POWER_FACTOR)) == pytest.approx(96.0)
        assert state_for(Platform.BINARY_SENSOR, MT_SENSOR_DOWNSTREAM_POWER) == STATE_ON
        assert state_for(Platform.BINARY_SENSOR, MT_SENSOR_REMOTE_LOCKOUT_SWITCH) == STATE_OFF
    finally:
        if entry.state is ConfigEntryState.LOADED:
            assert await hass.config_entries.async_unload(entry.entry_id)
            await hass.async_block_till_done()


def _mt_device(serial: str, model: str, network_id: str) -> dict[str, object]:
    """Build a synthetic MT device for registration tests."""
    digest = zlib.crc32(serial.encode())
    mac = f"02:00:{(digest >> 24) & 0xFF:02x}:{(digest >> 16) & 0xFF:02x}:{(digest >> 8) & 0xFF:02x}:{digest & 0xFF:02x}"
    return (
        MerakiDeviceBuilder()
        .as_mt_device()
        .with_model(model)
        .with_serial(serial)
        .with_mac(mac)
        .with_network_id(network_id)
        .with_location(0, 0, "Synthetic address")
        .build()
    )


def _device_entity_keys(hass: HomeAssistant, entry_id: str, serial: str) -> set[tuple[str, str]]:
    """Return registered (domain, unique_id) pairs for a serial under an entry."""
    device_registry = dr.async_get(hass)
    entity_registry = er.async_get(hass)
    device_entry = device_registry.async_get_device_by_identifier(
        (DOMAIN, f"{entry_id}_{serial}"), entry_id
    )
    if device_entry is None:
        return set()
    return {
        (entity.domain, entity.unique_id)
        for entity in er.async_entries_for_device(
            entity_registry, device_entry.id, include_disabled_entities=True
        )
    }


@pytest.mark.usefixtures("enable_custom_integrations")
async def test_dynamic_mt_discovery_on_existing_and_empty_networks(
    hass: HomeAssistant, caplog: pytest.LogCaptureFixture
):
    """Discovery adds entities on existing and previously empty networks without reloading."""
    org_id = "synthetic-organisation"
    existing_network = "synthetic-network-existing"
    empty_network = "synthetic-network-empty"
    existing_serial = "SYNTHETIC-MT-EXISTING"
    added_mt40_serial = "SYNTHETIC-MT-ADDED-MT40"
    added_mt30_serial = "SYNTHETIC-MT-ADDED-MT30"
    first_empty_serial = "SYNTHETIC-MT-FIRST-EMPTY"

    existing_device = _mt_device(existing_serial, "MT11", existing_network)
    added_mt40 = _mt_device(added_mt40_serial, "MT40", existing_network)
    added_mt30 = _mt_device(added_mt30_serial, "MT30", existing_network)
    first_empty_device = _mt_device(first_empty_serial, "MT20", empty_network)

    builder = (
        HubBuilder()
        .with_organization(org_id)
        .add_network(existing_network, "Existing Network")
        .add_network(empty_network, "Empty Network")
    )
    sdk = builder.build_mock_api()
    sdk.organizations.getOrganizationDevices.return_value = [existing_device]
    sdk.sensor.getOrganizationSensorGatewaysConnectionsLatest = AsyncMock(return_value=[])
    existing_temp = (
        SensorDataBuilder()
        .with_serial(existing_serial)
        .with_metric(MT_SENSOR_TEMPERATURE)
        .with_current_timestamp()
    )
    sdk.sensor.getOrganizationSensorReadingsLatest.return_value = [
        existing_temp.build_api_device(existing_temp.build_api_reading(celsius=21.5))
    ]

    config = builder.build_config_entry(hass)
    options = dict(config.options)
    options[CONF_AUTO_DISCOVERY] = False
    options[CONF_MT_REFRESH_ENABLED] = False
    options[CONF_MT40_OUTLET_CONTROL] = True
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

            entry_data = hass.data[DOMAIN][entry.entry_id]
            initial_org_hub = entry_data["organization_hub"]
            assert set(entry_data["network_hubs"]) == {f"{existing_network}_{SENSOR_TYPE_MT}"}

            entity_registry = er.async_get(hass)
            discover_button_id = entity_registry.async_get_entity_id(
                Platform.BUTTON, DOMAIN, f"{entry.entry_id}_discover_devices"
            )
            assert discover_button_id is not None

            # Update inventory and readings after setup without reloading.
            sdk.organizations.getOrganizationDevices.return_value = [
                existing_device,
                added_mt40,
                added_mt30,
                first_empty_device,
            ]
            mt40_readings = SensorDataBuilder().with_serial(added_mt40_serial)
            mt30_readings = SensorDataBuilder().with_serial(added_mt30_serial)
            mt20_readings = SensorDataBuilder().with_serial(first_empty_serial)
            sdk.sensor.getOrganizationSensorReadingsLatest.return_value = [
                existing_temp.build_api_device(existing_temp.build_api_reading(celsius=21.5)),
                mt40_readings.build_api_device(
                    mt40_readings.with_metric(MT_SENSOR_REAL_POWER)
                    .with_current_timestamp()
                    .build_api_reading(draw=42.0),
                    mt40_readings.with_metric(MT_SENSOR_DOWNSTREAM_POWER)
                    .with_current_timestamp()
                    .build_api_reading(enabled=True),
                    mt40_readings.with_metric(MT_SENSOR_REMOTE_LOCKOUT_SWITCH)
                    .with_current_timestamp()
                    .build_api_reading(locked=False),
                ),
                mt30_readings.build_api_device(
                    mt30_readings.with_metric(MT_SENSOR_BATTERY)
                    .with_current_timestamp()
                    .build_api_reading(percentage=90),
                ),
                mt20_readings.build_api_device(
                    mt20_readings.with_metric(MT_SENSOR_DOOR)
                    .with_current_timestamp()
                    .build_api_reading(open=False),
                    mt20_readings.with_metric(MT_SENSOR_BATTERY)
                    .with_current_timestamp()
                    .build_api_reading(percentage=95),
                ),
            ]

            with freeze_time(datetime.now(UTC) + timedelta(minutes=1), real_asyncio=True) as clock:
                await hass.services.async_call(
                    BUTTON_DOMAIN,
                    ButtonService.PRESS,
                    {ATTR_ENTITY_ID: discover_button_id},
                    blocking=True,
                )
                await hass.async_block_till_done()

                # No reload occurred.
                assert entry.state is ConfigEntryState.LOADED
                assert hass.data[DOMAIN][entry.entry_id]["organization_hub"] is initial_org_hub

                device_registry = dr.async_get(hass)
                org_device = device_registry.async_get_device_by_identifier(
                    (DOMAIN, f"{org_id}_org"), entry.entry_id
                )
                assert org_device is not None
                existing_hub_device = device_registry.async_get_device_by_identifier(
                    (DOMAIN, f"{existing_network}_{SENSOR_TYPE_MT}"), entry.entry_id
                )
                assert existing_hub_device is not None

                # Entities created for newly discovered sensors on the existing network.
                mt40_uid = f"{entry.entry_id}_{added_mt40_serial}"
                assert {
                    (Platform.SENSOR, f"{mt40_uid}_{MT_SENSOR_REAL_POWER}"),
                    (Platform.SENSOR, f"{mt40_uid}_{MT_SENSOR_ALERT_THRESHOLDS}"),
                    (Platform.BINARY_SENSOR, f"{mt40_uid}_{MT_SENSOR_DOWNSTREAM_POWER}"),
                    (Platform.BINARY_SENSOR, f"{mt40_uid}_{MT_SENSOR_THRESHOLD_EXCEEDED}"),
                    (Platform.SWITCH, f"{mt40_uid}_{MT_SWITCH_OUTLET}"),
                }.issubset(_device_entity_keys(hass, entry.entry_id, added_mt40_serial))

                added_mt40_device_entry = device_registry.async_get_device_by_identifier(
                    (DOMAIN, mt40_uid), entry.entry_id
                )
                assert added_mt40_device_entry is not None
                assert added_mt40_device_entry.via_device_id == existing_hub_device.id

                mt30_uid = f"{entry.entry_id}_{added_mt30_serial}"
                assert {
                    (Platform.SENSOR, f"{mt30_uid}_{MT_SENSOR_BATTERY}"),
                    (Platform.EVENT, f"{mt30_uid}_{MT_EVENT_BUTTON_PRESS}"),
                }.issubset(_device_entity_keys(hass, entry.entry_id, added_mt30_serial))

                # Empty network gained a hub, coordinator, network device, count sensor, and entities.
                empty_hub_id = f"{empty_network}_{SENSOR_TYPE_MT}"
                assert empty_hub_id in hass.data[DOMAIN][entry.entry_id]["network_hubs"]
                assert empty_hub_id in hass.data[DOMAIN][entry.entry_id]["coordinators"]
                empty_hub = hass.data[DOMAIN][entry.entry_id]["network_hubs"][empty_hub_id]

                empty_hub_device = device_registry.async_get_device_by_identifier(
                    (DOMAIN, empty_hub_id), entry.entry_id
                )
                assert empty_hub_device is not None
                assert empty_hub_device.via_device_id == org_device.id

                first_empty_device_entry = device_registry.async_get_device_by_identifier(
                    (DOMAIN, f"{entry.entry_id}_{first_empty_serial}"), entry.entry_id
                )
                assert first_empty_device_entry is not None
                assert first_empty_device_entry.via_device_id == empty_hub_device.id

                assert (
                    entity_registry.async_get_entity_id(
                        Platform.SENSOR,
                        DOMAIN,
                        f"{entry.entry_id}_{empty_hub.network_id}_{empty_hub.device_type}_{ORG_SENSOR_DEVICE_COUNT}",
                    )
                    is not None
                )

                mt20_uid = f"{entry.entry_id}_{first_empty_serial}"
                assert {
                    (Platform.SENSOR, f"{mt20_uid}_{MT_SENSOR_BATTERY}"),
                    (Platform.SENSOR, f"{mt20_uid}_{MT_SENSOR_LAST_SEEN}"),
                    (Platform.SENSOR, f"{mt20_uid}_{MT_SENSOR_SIGNAL_STRENGTH}"),
                    (Platform.BINARY_SENSOR, f"{mt20_uid}_{MT_SENSOR_DOOR}"),
                    (Platform.BINARY_SENSOR, f"{mt20_uid}_{MT_SENSOR_THRESHOLD_EXCEEDED}"),
                }.issubset(_device_entity_keys(hass, entry.entry_id, first_empty_serial))

                # Repeat discovery must not duplicate entities or log unique_id collisions.
                before_count = len(
                    er.async_entries_for_config_entry(entity_registry, entry.entry_id)
                )
                clock.tick(timedelta(minutes=1))
                await hass.services.async_call(
                    BUTTON_DOMAIN,
                    ButtonService.PRESS,
                    {ATTR_ENTITY_ID: discover_button_id},
                    blocking=True,
                )
                await hass.async_block_till_done()

                after_count = len(
                    er.async_entries_for_config_entry(entity_registry, entry.entry_id)
                )
                assert after_count == before_count
                assert "does not generate unique IDs" not in caplog.text
    finally:
        if entry.state is ConfigEntryState.LOADED:
            assert await hass.config_entries.async_unload(entry.entry_id)
            await hass.async_block_till_done()
        assert entry.entry_id not in hass.data.get(DOMAIN, {})


@pytest.mark.usefixtures("enable_custom_integrations")
async def test_dynamic_mt_discovery_preserves_exclusions(hass: HomeAssistant):
    """Excluded MT sensors remain excluded across existing and empty networks."""
    existing_network = "synthetic-network-existing"
    empty_network = "synthetic-network-empty"
    selected_serial = "SYNTHETIC-MT-SELECTED"
    excluded_existing_serial = "SYNTHETIC-MT-EXCLUDED-EXISTING"
    excluded_empty_serial = "SYNTHETIC-MT-EXCLUDED-EMPTY"

    selected_device = _mt_device(selected_serial, "MT11", existing_network)
    excluded_existing = _mt_device(excluded_existing_serial, "MT20", existing_network)
    excluded_empty = _mt_device(excluded_empty_serial, "MT20", empty_network)

    builder = (
        HubBuilder()
        .with_organization("synthetic-organisation")
        .add_network(existing_network, "Existing Network")
        .add_network(empty_network, "Empty Network")
    )
    sdk = builder.build_mock_api()
    sdk.organizations.getOrganizationDevices.return_value = [selected_device]
    sdk.sensor.getOrganizationSensorGatewaysConnectionsLatest = AsyncMock(return_value=[])
    selected_temp = (
        SensorDataBuilder()
        .with_serial(selected_serial)
        .with_metric(MT_SENSOR_TEMPERATURE)
        .with_current_timestamp()
    )
    sdk.sensor.getOrganizationSensorReadingsLatest.return_value = [
        selected_temp.build_api_device(selected_temp.build_api_reading(celsius=22.0))
    ]

    config = builder.build_config_entry(hass)
    options = dict(config.options)
    options[CONF_AUTO_DISCOVERY] = False
    options[CONF_MT_REFRESH_ENABLED] = False
    options[CONF_SELECTED_DEVICES] = [selected_serial]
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

            sdk.organizations.getOrganizationDevices.return_value = [
                selected_device,
                excluded_existing,
                excluded_empty,
            ]
            with freeze_time(datetime.now(UTC) + timedelta(minutes=1), real_asyncio=True):
                await hass.services.async_call(
                    BUTTON_DOMAIN,
                    ButtonService.PRESS,
                    {ATTR_ENTITY_ID: discover_button_id},
                    blocking=True,
                )
                await hass.async_block_till_done()

            assert _device_entity_keys(hass, entry.entry_id, excluded_existing_serial) == set()
            assert _device_entity_keys(hass, entry.entry_id, excluded_empty_serial) == set()
            existing_hub = hass.data[DOMAIN][entry.entry_id]["network_hubs"][
                f"{existing_network}_{SENSOR_TYPE_MT}"
            ]
            assert [d["serial"] for d in existing_hub.devices] == [selected_serial]
            assert {d["serial"] for d in existing_hub.discovered_devices} == {
                selected_serial,
                excluded_existing_serial,
            }
    finally:
        if entry.state is ConfigEntryState.LOADED:
            assert await hass.config_entries.async_unload(entry.entry_id)
            await hass.async_block_till_done()


@pytest.mark.usefixtures("enable_custom_integrations")
async def test_dynamic_mt_discovery_all_networks_initially_empty(hass: HomeAssistant):
    """An organization with no MT sensors at setup discovers its first sensor later."""
    network_id = "synthetic-network-only"
    first_serial = "SYNTHETIC-MT-FIRST"
    first_device = _mt_device(first_serial, "MT10", network_id)

    builder = HubBuilder().with_organization("synthetic-organisation").add_network(network_id)
    sdk = builder.build_mock_api()
    sdk.organizations.getOrganizationDevices.return_value = []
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

            assert hass.data[DOMAIN][entry.entry_id]["network_hubs"] == {}
            discover_button_id = er.async_get(hass).async_get_entity_id(
                Platform.BUTTON, DOMAIN, f"{entry.entry_id}_discover_devices"
            )
            assert discover_button_id is not None
            button_state = hass.states.get(discover_button_id)
            assert button_state is not None
            assert button_state.state != STATE_UNAVAILABLE

            sdk.organizations.getOrganizationDevices.return_value = [first_device]
            temp_reading = (
                SensorDataBuilder()
                .with_serial(first_serial)
                .with_metric(MT_SENSOR_TEMPERATURE)
                .with_current_timestamp()
            )
            humidity_reading = (
                SensorDataBuilder()
                .with_serial(first_serial)
                .with_metric(MT_SENSOR_HUMIDITY)
                .with_current_timestamp()
            )
            sdk.sensor.getOrganizationSensorReadingsLatest.return_value = [
                temp_reading.build_api_device(
                    temp_reading.build_api_reading(celsius=20.5),
                    humidity_reading.build_api_reading(relativePercentage=48.0),
                )
            ]

            with freeze_time(datetime.now(UTC) + timedelta(minutes=1), real_asyncio=True):
                await hass.services.async_call(
                    BUTTON_DOMAIN,
                    ButtonService.PRESS,
                    {ATTR_ENTITY_ID: discover_button_id},
                    blocking=True,
                )
                await hass.async_block_till_done()

            hub_id = f"{network_id}_{SENSOR_TYPE_MT}"
            assert hub_id in hass.data[DOMAIN][entry.entry_id]["network_hubs"]
            assert hub_id in hass.data[DOMAIN][entry.entry_id]["coordinators"]

            first_uid = f"{entry.entry_id}_{first_serial}"
            assert {
                (Platform.SENSOR, f"{first_uid}_{MT_SENSOR_TEMPERATURE}"),
                (Platform.SENSOR, f"{first_uid}_{MT_SENSOR_HUMIDITY}"),
                (Platform.SENSOR, f"{first_uid}_{MT_SENSOR_LAST_SEEN}"),
                (Platform.SENSOR, f"{first_uid}_{MT_SENSOR_SIGNAL_STRENGTH}"),
            }.issubset(_device_entity_keys(hass, entry.entry_id, first_serial))
    finally:
        if entry.state is ConfigEntryState.LOADED:
            assert await hass.config_entries.async_unload(entry.entry_id)
            await hass.async_block_till_done()


@pytest.mark.usefixtures("enable_custom_integrations")
async def test_removed_mt_sensor_reregisters_when_it_returns_without_reload(
    hass: HomeAssistant, caplog: pytest.LogCaptureFixture
):
    """Sensors removed by orphan cleanup re-register across all platforms when they return."""
    org_id = "synthetic-organisation"
    network_id = "synthetic-network-returning"
    stay_serial = "SYNTHETIC-MT-STAY"
    returning_mt40_serial = "SYNTHETIC-MT-RETURN-MT40"
    returning_mt30_serial = "SYNTHETIC-MT-RETURN-MT30"

    stay_device = _mt_device(stay_serial, "MT11", network_id)
    returning_mt40 = _mt_device(returning_mt40_serial, "MT40", network_id)
    returning_mt30 = _mt_device(returning_mt30_serial, "MT30", network_id)

    builder = HubBuilder().with_organization(org_id).add_network(network_id, "Returning Network")
    sdk = builder.build_mock_api()
    sdk.organizations.getOrganizationDevices.return_value = [
        stay_device,
        returning_mt40,
        returning_mt30,
    ]
    sdk.sensor.getOrganizationSensorGatewaysConnectionsLatest = AsyncMock(return_value=[])

    def _readings_for(include_returning: bool) -> list[dict[str, object]]:
        stay_temp = (
            SensorDataBuilder()
            .with_serial(stay_serial)
            .with_metric(MT_SENSOR_TEMPERATURE)
            .with_current_timestamp()
        )
        rows = [stay_temp.build_api_device(stay_temp.build_api_reading(celsius=21.0))]
        if include_returning:
            mt40_builder = SensorDataBuilder().with_serial(returning_mt40_serial)
            mt30_builder = SensorDataBuilder().with_serial(returning_mt30_serial)
            rows.extend(
                [
                    mt40_builder.build_api_device(
                        mt40_builder.with_metric(MT_SENSOR_REAL_POWER)
                        .with_current_timestamp()
                        .build_api_reading(draw=50.0),
                        mt40_builder.with_metric(MT_SENSOR_DOWNSTREAM_POWER)
                        .with_current_timestamp()
                        .build_api_reading(enabled=True),
                        mt40_builder.with_metric(MT_SENSOR_REMOTE_LOCKOUT_SWITCH)
                        .with_current_timestamp()
                        .build_api_reading(locked=False),
                    ),
                    mt30_builder.build_api_device(
                        mt30_builder.with_metric(MT_SENSOR_BATTERY)
                        .with_current_timestamp()
                        .build_api_reading(percentage=88),
                    ),
                ]
            )
        return rows

    sdk.sensor.getOrganizationSensorReadingsLatest.return_value = _readings_for(True)

    config = builder.build_config_entry(hass)
    options = dict(config.options)
    options[CONF_AUTO_DISCOVERY] = False
    options[CONF_MT_REFRESH_ENABLED] = False
    options[CONF_MT40_OUTLET_CONTROL] = True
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

            entry_data = hass.data[DOMAIN][entry.entry_id]
            initial_org_hub = entry_data["organization_hub"]
            hub_id = f"{network_id}_{SENSOR_TYPE_MT}"
            coordinator = entry_data["coordinators"][hub_id]
            discover_button_id = er.async_get(hass).async_get_entity_id(
                Platform.BUTTON, DOMAIN, f"{entry.entry_id}_discover_devices"
            )
            assert discover_button_id is not None

            mt40_uid = f"{entry.entry_id}_{returning_mt40_serial}"
            mt30_uid = f"{entry.entry_id}_{returning_mt30_serial}"
            expected_mt40_entities = {
                (Platform.SENSOR, f"{mt40_uid}_{MT_SENSOR_REAL_POWER}"),
                (Platform.SENSOR, f"{mt40_uid}_{MT_SENSOR_ALERT_THRESHOLDS}"),
                (Platform.BINARY_SENSOR, f"{mt40_uid}_{MT_SENSOR_DOWNSTREAM_POWER}"),
                (Platform.BINARY_SENSOR, f"{mt40_uid}_{MT_SENSOR_THRESHOLD_EXCEEDED}"),
                (Platform.SWITCH, f"{mt40_uid}_{MT_SWITCH_OUTLET}"),
            }
            expected_mt30_entities = {
                (Platform.SENSOR, f"{mt30_uid}_{MT_SENSOR_BATTERY}"),
                (Platform.BINARY_SENSOR, f"{mt30_uid}_{MT_SENSOR_THRESHOLD_EXCEEDED}"),
                (Platform.EVENT, f"{mt30_uid}_{MT_EVENT_BUTTON_PRESS}"),
            }
            assert expected_mt40_entities.issubset(
                _device_entity_keys(hass, entry.entry_id, returning_mt40_serial)
            )
            assert expected_mt30_entities.issubset(
                _device_entity_keys(hass, entry.entry_id, returning_mt30_serial)
            )

            # Remove both sensors for two discovery + cleanup cycles so orphan cleanup deletes them.
            sdk.organizations.getOrganizationDevices.return_value = [stay_device]
            sdk.sensor.getOrganizationSensorReadingsLatest.return_value = _readings_for(False)

            with freeze_time(datetime.now(UTC) + timedelta(minutes=1), real_asyncio=True) as clock:
                for _ in range(2):
                    await hass.services.async_call(
                        BUTTON_DOMAIN,
                        ButtonService.PRESS,
                        {ATTR_ENTITY_ID: discover_button_id},
                        blocking=True,
                    )
                    await coordinator.async_refresh()
                    await hass.async_block_till_done()
                    clock.tick(timedelta(minutes=1))

                assert _device_entity_keys(hass, entry.entry_id, returning_mt40_serial) == set()
                assert _device_entity_keys(hass, entry.entry_id, returning_mt30_serial) == set()

                # Return both sensors and discover again without reloading the config entry.
                sdk.organizations.getOrganizationDevices.return_value = [
                    stay_device,
                    returning_mt40,
                    returning_mt30,
                ]
                sdk.sensor.getOrganizationSensorReadingsLatest.return_value = _readings_for(True)

                await hass.services.async_call(
                    BUTTON_DOMAIN,
                    ButtonService.PRESS,
                    {ATTR_ENTITY_ID: discover_button_id},
                    blocking=True,
                )
                await hass.async_block_till_done()

            assert entry.state is ConfigEntryState.LOADED
            assert hass.data[DOMAIN][entry.entry_id]["organization_hub"] is initial_org_hub
            assert expected_mt40_entities.issubset(
                _device_entity_keys(hass, entry.entry_id, returning_mt40_serial)
            )
            assert expected_mt30_entities.issubset(
                _device_entity_keys(hass, entry.entry_id, returning_mt30_serial)
            )
            assert "does not generate unique IDs" not in caplog.text
    finally:
        if entry.state is ConfigEntryState.LOADED:
            assert await hass.config_entries.async_unload(entry.entry_id)
            await hass.async_block_till_done()


@pytest.mark.usefixtures("enable_custom_integrations")
async def test_mt30_registration_excludes_deprecated_button_sensor(hass: HomeAssistant) -> None:
    """An MT30 registers the Button press event entity without the removed Button sensor."""
    serial = "synthetic-mt30-registration"
    network = "synthetic-network"
    device = (
        MerakiDeviceBuilder()
        .as_mt_device()
        .with_model("MT30")
        .with_serial(serial)
        .with_network_id(network)
        .with_location(0, 0, "Synthetic address")
        .build()
    )
    builder = HubBuilder().with_organization("synthetic-organisation").add_network(network)
    sdk = builder.build_mock_api()
    sdk.organizations.getOrganizationDevices.return_value = [device]
    sdk.sensor.getOrganizationSensorGatewaysConnectionsLatest = AsyncMock(return_value=[])
    sdk.sensor.getOrganizationSensorReadingsLatest.return_value = [
        SensorDataBuilder()
        .with_serial(serial)
        .build_api_device(
            SensorDataBuilder().as_button_press("short").with_timestamp(datetime.now(UTC)).build()
        )
    ]

    config = builder.build_config_entry(hass)
    entry = MockConfigEntry(
        domain=DOMAIN,
        data=dict(config.data),
        options={**config.options, CONF_MT_REFRESH_ENABLED: False},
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

        device_uid = f"{entry.entry_id}_{serial}"
        registry = er.async_get(hass)
        registered_device = dr.async_get(hass).async_get_device_by_identifier(
            (DOMAIN, device_uid), entry.entry_id
        )
        assert registered_device is not None

        entities = er.async_entries_for_device(
            registry, registered_device.id, include_disabled_entities=True
        )
        assert {
            (entity.domain, entity.unique_id)
            for entity in entities
            if entity.domain in (Platform.SENSOR, Platform.BINARY_SENSOR, Platform.EVENT)
        } == {
            (Platform.EVENT, f"{device_uid}_{MT_EVENT_BUTTON_PRESS}"),
            (Platform.SENSOR, f"{device_uid}_{MT_SENSOR_BATTERY}"),
            (Platform.SENSOR, f"{device_uid}_{MT_SENSOR_LAST_SEEN}"),
            (Platform.SENSOR, f"{device_uid}_{MT_SENSOR_SIGNAL_STRENGTH}"),
            (Platform.SENSOR, f"{device_uid}_{MT_SENSOR_ALERT_THRESHOLDS}"),
            (Platform.BINARY_SENSOR, f"{device_uid}_{MT_SENSOR_THRESHOLD_EXCEEDED}"),
        }
        assert (
            registry.async_get_entity_id(
                Platform.SENSOR, DOMAIN, f"{device_uid}_{MT_SENSOR_BUTTON}"
            )
            is None
        )
    finally:
        if entry.state is ConfigEntryState.LOADED:
            assert await hass.config_entries.async_unload(entry.entry_id)
            await hass.async_block_till_done()


@pytest.mark.usefixtures("enable_custom_integrations")
@pytest.mark.parametrize(
    (
        "model",
        "metric",
        "initial_fields",
        "expected_initial_state",
        "updated_fields",
        "expected_updated_state",
        "fallback_metric",
        "fallback_fields",
    ),
    [
        (
            "MT20",
            MT_SENSOR_DOOR,
            {"open": True},
            STATE_ON,
            {"open": False},
            STATE_OFF,
            MT_SENSOR_BATTERY,
            {"percentage": 92},
        ),
        (
            "MT12",
            MT_SENSOR_WATER,
            {"present": True},
            STATE_ON,
            {"present": False},
            STATE_OFF,
            MT_SENSOR_BATTERY,
            {"percentage": 88},
        ),
        (
            "MT40",
            MT_SENSOR_REMOTE_LOCKOUT_SWITCH,
            {"locked": False},
            STATE_OFF,
            {"locked": True},
            STATE_ON,
            MT_SENSOR_VOLTAGE,
            {"level": 120.5},
        ),
    ],
)
async def test_mt_event_and_config_binary_sensors_stay_available_when_omitted(
    hass: HomeAssistant,
    monkeypatch: pytest.MonkeyPatch,
    model: str,
    metric: str,
    initial_fields: dict[str, bool],
    expected_initial_state: str,
    updated_fields: dict[str, bool],
    expected_updated_state: str,
    fallback_metric: str,
    fallback_fields: dict[str, object],
) -> None:
    """Event-driven and config-state binary sensors keep their state when omitted."""
    serial = f"synthetic-{model.lower()}-omitted"
    network = "synthetic-network"
    device = (
        MerakiDeviceBuilder()
        .as_mt_device()
        .with_model(model)
        .with_serial(serial)
        .with_network_id(network)
        .with_location(0, 0, "Synthetic address")
        .build()
    )
    builder = HubBuilder().with_organization("synthetic-organisation").add_network(network)
    sdk = builder.build_mock_api()
    sdk.organizations.getOrganizationDevices.return_value = [device]
    sdk.sensor.getOrganizationSensorGatewaysConnectionsLatest = AsyncMock(return_value=[])

    now = datetime.now(UTC)
    sdk.sensor.getOrganizationSensorReadingsLatest.return_value = [
        SensorDataBuilder()
        .with_serial(serial)
        .build_api_device(
            _mt_reading(serial, metric, now, **initial_fields),
            _mt_reading(serial, fallback_metric, now, **fallback_fields),
        )
    ]

    config = builder.build_config_entry(hass)
    entry = MockConfigEntry(
        domain=DOMAIN,
        data=dict(config.data),
        options={**config.options, CONF_MT_REFRESH_ENABLED: False},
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

        device_uid = f"{entry.entry_id}_{serial}"
        registry = er.async_get(hass)
        entity_id = registry.async_get_entity_id(
            Platform.BINARY_SENSOR, DOMAIN, f"{device_uid}_{metric}"
        )
        assert entity_id is not None

        def current_state() -> str:
            state = hass.states.get(entity_id)
            assert state is not None
            return state.state

        assert current_state() == expected_initial_state

        entry_data = hass.data[DOMAIN][entry.entry_id]
        coordinator = next(iter(entry_data["coordinators"].values()))
        cache_clock = count(start=int(hass.loop.time()) + 3600, step=3600)
        monkeypatch.setattr(entry_data["organization_hub"], "_cache_now", lambda: next(cache_clock))

        # Subsequent successful payload omits the event/config binary metric.
        later = datetime.now(UTC)
        sdk.sensor.getOrganizationSensorReadingsLatest.return_value = [
            SensorDataBuilder()
            .with_serial(serial)
            .build_api_device(_mt_reading(serial, fallback_metric, later, **fallback_fields))
        ]
        with patch("meraki.aio.AsyncDashboardAPI", return_value=context):
            await coordinator.async_refresh()
            await hass.async_block_till_done()

        assert current_state() == expected_initial_state

        # New reading updates state and a later omission keeps the new state.
        sdk.sensor.getOrganizationSensorReadingsLatest.return_value = [
            SensorDataBuilder()
            .with_serial(serial)
            .build_api_device(_mt_reading(serial, metric, later, **updated_fields))
        ]
        with patch("meraki.aio.AsyncDashboardAPI", return_value=context):
            await coordinator.async_refresh()
            await hass.async_block_till_done()

        assert current_state() == expected_updated_state

        sdk.sensor.getOrganizationSensorReadingsLatest.return_value = [
            SensorDataBuilder()
            .with_serial(serial)
            .build_api_device(_mt_reading(serial, fallback_metric, later, **fallback_fields))
        ]
        with patch("meraki.aio.AsyncDashboardAPI", return_value=context):
            await coordinator.async_refresh()
            await hass.async_block_till_done()

        assert current_state() == expected_updated_state

        # Failed coordinator update drops availability; recovery restores the retained state.
        sdk.sensor.getOrganizationSensorReadingsLatest.side_effect = RuntimeError("poll failed")
        with patch("meraki.aio.AsyncDashboardAPI", return_value=context):
            await coordinator.async_refresh()
            await hass.async_block_till_done()

        assert current_state() == STATE_UNAVAILABLE

        sdk.sensor.getOrganizationSensorReadingsLatest.side_effect = None
        with patch("meraki.aio.AsyncDashboardAPI", return_value=context):
            await coordinator.async_refresh()
            await hass.async_block_till_done()

        assert current_state() == expected_updated_state

        # Device disappearing from coordinator payload drops availability.
        sdk.sensor.getOrganizationSensorReadingsLatest.return_value = []
        with patch("meraki.aio.AsyncDashboardAPI", return_value=context):
            await coordinator.async_refresh()
            await hass.async_block_till_done()

        assert current_state() == STATE_UNAVAILABLE
    finally:
        if entry.state is ConfigEntryState.LOADED:
            assert await hass.config_entries.async_unload(entry.entry_id)
            await hass.async_block_till_done()
