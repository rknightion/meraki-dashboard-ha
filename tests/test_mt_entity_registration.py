"""Exercise MT registration through Home Assistant config-entry setup."""

import logging
from datetime import UTC, datetime
from itertools import count
from unittest.mock import AsyncMock, patch

import pytest
from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import STATE_OFF, STATE_ON, STATE_UNAVAILABLE, Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant.common import MockConfigEntry

from custom_components.meraki_dashboard.config_flow import MerakiDashboardConfigFlow
from custom_components.meraki_dashboard.const import (
    CONF_MT_REFRESH_ENABLED,
    DOMAIN,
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
