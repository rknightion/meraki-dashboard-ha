"""Regression tests for the availability of periodic MT measurements."""

import logging
from datetime import UTC, datetime, timedelta
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from freezegun import freeze_time
from homeassistant.const import STATE_UNAVAILABLE
from homeassistant.core import State
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator
from pytest_homeassistant.common import (
    mock_restore_cache_with_extra_data,
)

from custom_components.meraki_dashboard.binary_sensor import (
    MT_BINARY_SENSOR_DESCRIPTIONS,
    MerakiMTBinarySensor,
)
from custom_components.meraki_dashboard.const import (
    MT_SENSOR_BATTERY,
    MT_SENSOR_BUTTON,
    MT_SENSOR_CURRENT,
    MT_SENSOR_DOOR,
    MT_SENSOR_DOWNSTREAM_POWER,
    MT_SENSOR_LAST_SEEN,
    MT_SENSOR_REAL_POWER,
    MT_SENSOR_REMOTE_LOCKOUT_SWITCH,
    MT_SENSOR_SIGNAL_STRENGTH,
    MT_SENSOR_WATER,
)
from custom_components.meraki_dashboard.coordinator import MerakiSensorCoordinator
from custom_components.meraki_dashboard.devices.mt import (
    MT_ENERGY_SENSOR_DESCRIPTIONS,
    MT_SENSOR_DESCRIPTIONS,
    MerakiMTEnergySensor,
    MerakiMTSensor,
)
from tests.builders.device_builder import MerakiDeviceBuilder
from tests.builders.sensor_builder import SensorDataBuilder


def test_stale_power_is_unavailable_even_with_fresh_current():
    """A fresh reading of another metric must not hide stale power."""
    now = datetime.now(UTC)
    device = MerakiDeviceBuilder().as_mt_device().with_model("MT40").build()
    serial = device["serial"]
    stale = (
        SensorDataBuilder()
        .with_serial(serial)
        .with_metric(MT_SENSOR_REAL_POWER)
        .with_value(100.0)
        .with_timestamp(now - timedelta(days=2))
        .build()
    )
    fresh = (
        SensorDataBuilder().with_serial(serial).as_power_current(2.0).with_timestamp(now).build()
    )
    stale[MT_SENSOR_REAL_POWER] = {"draw": 100.0}
    fresh[MT_SENSOR_CURRENT] = {"draw": 2.0}
    coordinator = MagicMock()
    coordinator.last_update_success = True
    coordinator.data = {serial: {"readings": [stale, fresh]}}
    hub = MagicMock()
    power = MerakiMTSensor(
        coordinator,
        device,
        MT_SENSOR_DESCRIPTIONS[MT_SENSOR_REAL_POWER],
        "test_entry",
        hub,
    )
    current = MerakiMTSensor(
        coordinator,
        device,
        MT_SENSOR_DESCRIPTIONS[MT_SENSOR_CURRENT],
        "test_entry",
        hub,
    )

    assert current.native_value == 2.0
    assert power.native_value == 100.0
    assert current.available is True
    assert power.available is False


def test_energy_does_not_integrate_across_stale_gap():
    """Keep accumulated energy across an outage and resume on the next pair."""
    device = MerakiDeviceBuilder().as_mt_device().with_model("MT40").build()
    serial = device["serial"]
    coordinator = MagicMock()
    coordinator.last_update_success = True
    energy = MerakiMTEnergySensor(
        coordinator,
        device,
        MT_ENERGY_SENSOR_DESCRIPTIONS[f"{MT_SENSOR_REAL_POWER}_energy"],
        "test_entry",
        MagicMock(),
        MT_SENSOR_REAL_POWER,
    )

    def publish_power():
        reading = (
            SensorDataBuilder()
            .with_serial(serial)
            .with_metric(MT_SENSOR_REAL_POWER)
            .with_timestamp(datetime.now(UTC))
            .build()
        )
        reading.pop("value", None)
        reading[MT_SENSOR_REAL_POWER] = {"draw": 120.0}
        coordinator.data = {serial: {"readings": [reading]}}

    with freeze_time("2026-01-01T12:00:00Z") as clock:
        publish_power()
        assert energy.native_value == 0.0
        clock.tick(timedelta(minutes=20))
        publish_power()
        assert energy.native_value == pytest.approx(40.0)

        clock.tick(timedelta(minutes=70))
        publish_power()
        assert energy.native_value == pytest.approx(40.0)

        clock.tick(timedelta(minutes=20))
        publish_power()
        assert energy.native_value == pytest.approx(80.0)
        assert energy.available is True


async def test_energy_recovery_after_unavailable_state(hass):
    """HA skips native_value on unavailable updates; don't bridge that gap."""
    device = MerakiDeviceBuilder().as_mt_device().with_model("MT40").build()
    serial = device["serial"]
    coordinator = DataUpdateCoordinator(
        hass, logging.getLogger(__name__), name="test_mt", config_entry=None
    )
    energy = MerakiMTEnergySensor(
        coordinator,
        device,
        MT_ENERGY_SENSOR_DESCRIPTIONS[f"{MT_SENSOR_REAL_POWER}_energy"],
        "test_entry",
        MagicMock(),
        MT_SENSOR_REAL_POWER,
    )
    energy.hass = hass
    energy.entity_id = "sensor.test_mt_energy"
    states = []

    def write_state():
        # Exercise HA's real unavailable-state short circuit at the write boundary.
        states.append(energy._stringify_state(energy.available))

    def publish_power():
        reading = (
            SensorDataBuilder()
            .with_serial(serial)
            .with_metric(MT_SENSOR_REAL_POWER)
            .with_timestamp(datetime.now(UTC))
            .build()
        )
        reading.pop("value", None)
        reading[MT_SENSOR_REAL_POWER] = {"draw": 120.0}
        coordinator.async_set_updated_data({serial: {"readings": [reading]}})

    with patch.object(energy, "async_write_ha_state", side_effect=write_state):
        remove_listener = coordinator.async_add_listener(energy._handle_coordinator_update)
        try:
            with freeze_time("2026-01-01T12:00:00Z") as clock:
                publish_power()
                clock.tick(timedelta(minutes=20))
                publish_power()
                assert float(states[-1]) == pytest.approx(40.0)
                clock.tick(timedelta(minutes=10))
                coordinator.async_set_updated_data({serial: {"readings": []}})
                assert states[-1] == STATE_UNAVAILABLE
                clock.tick(timedelta(minutes=10))
                publish_power()
                assert float(states[-1]) == pytest.approx(40.0)
                clock.tick(timedelta(minutes=20))
                publish_power()
                assert float(states[-1]) == pytest.approx(80.0)
        finally:
            remove_listener()
            await coordinator.async_shutdown()


def test_downstream_power_availability_follows_own_reading():
    """A stale switch reading must not look live while another metric is fresh."""
    device = MerakiDeviceBuilder().as_mt_device().with_model("MT40").build()
    serial = device["serial"]
    coordinator = MagicMock()
    coordinator.last_update_success = True
    sensor = MerakiMTBinarySensor(
        coordinator,
        device,
        MT_BINARY_SENSOR_DESCRIPTIONS[MT_SENSOR_DOWNSTREAM_POWER],
        "test_entry",
        MagicMock(),
    )
    with freeze_time("2026-01-01T12:00:00Z") as clock:
        reading = (
            SensorDataBuilder()
            .with_serial(serial)
            .with_metric(MT_SENSOR_DOWNSTREAM_POWER)
            .with_timestamp(datetime.now(UTC))
            .build()
        )
        reading[MT_SENSOR_DOWNSTREAM_POWER] = {"enabled": True}
        coordinator.data = {serial: {"readings": [reading]}}
        assert sensor.available is True
        assert sensor.is_on is True

        clock.tick(timedelta(hours=2))
        fresh = (
            SensorDataBuilder()
            .with_serial(serial)
            .as_power_current(2.0)
            .with_timestamp(datetime.now(UTC))
            .build()
        )
        fresh[MT_SENSOR_CURRENT] = {"draw": 2.0}
        coordinator.data = {serial: {"readings": [reading, fresh]}}
        assert sensor.available is False

        reading = {**reading, "ts": datetime.now(UTC).isoformat()}
        coordinator.data = {serial: {"readings": [reading, fresh]}}
        assert sensor.available is True


@pytest.mark.parametrize(
    ("timestamp", "expected"),
    [
        ("2026-01-01T12:00:00Z", True),
        ("2026-01-01T11:00:00+00:00", True),
        ("2026-01-01T10:59:59Z", False),
        ("2026-01-01T14:30:00+03:00", True),
        ("2026-01-01T12:00:01Z", True),
        ("2026-01-01T12:01:00Z", True),
        ("2026-01-01T12:01:01Z", False),
        ("2026-01-01T11:50:00", False),
        ("invalid", False),
        (None, False),
    ],
)
def test_periodic_timestamp_availability(timestamp, expected):
    """Power and energy agree on a valid, fresh metric timestamp."""
    device = MerakiDeviceBuilder().as_mt_device().with_model("MT40").build()
    serial = device["serial"]
    reading = SensorDataBuilder().with_serial(serial).with_metric(MT_SENSOR_REAL_POWER).build()
    reading.pop("value", None)
    reading[MT_SENSOR_REAL_POWER] = {"draw": 120.0}
    if timestamp is None:
        reading.pop("ts", None)
    else:
        reading["ts"] = timestamp
    coordinator = MagicMock()
    coordinator.last_update_success = True
    coordinator.data = {serial: {"readings": [reading]}}
    hub = MagicMock()
    power = MerakiMTSensor(
        coordinator,
        device,
        MT_SENSOR_DESCRIPTIONS[MT_SENSOR_REAL_POWER],
        "test_entry",
        hub,
    )
    energy = MerakiMTEnergySensor(
        coordinator,
        device,
        MT_ENERGY_SENSOR_DESCRIPTIONS[f"{MT_SENSOR_REAL_POWER}_energy"],
        "test_entry",
        hub,
        MT_SENSOR_REAL_POWER,
    )
    with freeze_time("2026-01-01T12:00:00Z"):
        assert power.available is expected
        assert energy.available is expected


@pytest.mark.parametrize(
    ("metric", "payload"),
    [
        (MT_SENSOR_DOOR, {"open": True}),
        (MT_SENSOR_WATER, {"present": True}),
        (MT_SENSOR_REMOTE_LOCKOUT_SWITCH, {"locked": True}),
    ],
)
def test_nonperiodic_binary_reading_remains_available(metric, payload):
    """Do not expire persistent event/configuration state simply due to age."""
    device = MerakiDeviceBuilder().as_mt_device().build()
    serial = device["serial"]
    reading = SensorDataBuilder().with_metric(metric).build()
    reading["ts"] = "2026-01-01T10:00:00Z"
    reading[metric] = payload
    coordinator = MagicMock()
    coordinator.last_update_success = True
    coordinator.data = {serial: {"readings": [reading]}}
    sensor = MerakiMTBinarySensor(
        coordinator,
        device,
        MT_BINARY_SENSOR_DESCRIPTIONS[metric],
        "test_entry",
        MagicMock(),
    )
    with freeze_time("2026-01-01T12:00:00Z"):
        assert sensor.available is True
        assert sensor.is_on is True


def test_old_gateway_diagnostics_remain_available():
    """Last seen and RSSI are diagnostic history rather than live measurements."""
    device = MerakiDeviceBuilder().as_mt_device().build()
    serial = device["serial"]
    reading = SensorDataBuilder().with_metric(MT_SENSOR_REAL_POWER).build()
    reading["ts"] = "2026-01-01T10:00:00Z"
    coordinator = MagicMock()
    coordinator.last_update_success = True
    coordinator.data = {
        serial: {
            "readings": [reading],
            "rssi": -70,
            "last_connected_at": "2026-01-01T10:00:00Z",
        }
    }
    with freeze_time("2026-01-01T12:00:00Z"):
        for metric in (MT_SENSOR_SIGNAL_STRENGTH, MT_SENSOR_LAST_SEEN):
            sensor = MerakiMTSensor(
                coordinator,
                device,
                MT_SENSOR_DESCRIPTIONS[metric],
                "test_entry",
                MagicMock(),
            )
            assert sensor.available is True
            assert sensor.native_value is not None


def _energy_sample_fixture():
    """Build an energy entity and a publisher for nested MT40 readings."""
    device = MerakiDeviceBuilder().as_mt_device().with_model("MT40").build()
    serial = device["serial"]
    coordinator = MagicMock()
    coordinator.last_update_success = True
    energy = MerakiMTEnergySensor(
        coordinator,
        device,
        MT_ENERGY_SENSOR_DESCRIPTIONS[f"{MT_SENSOR_REAL_POWER}_energy"],
        "test_entry",
        MagicMock(),
        MT_SENSOR_REAL_POWER,
    )

    def publish(timestamp, power):
        reading = (
            SensorDataBuilder()
            .with_serial(serial)
            .with_metric(MT_SENSOR_REAL_POWER)
            .with_timestamp(timestamp)
            .build()
        )
        reading.pop("value", None)
        reading[MT_SENSOR_REAL_POWER] = {"draw": power}
        coordinator.data = {serial: {"readings": [reading]}}

    return energy, publish


def test_energy_ignores_duplicate_and_out_of_order_samples():
    """Do not integrate twice or replace the last accepted power anchor."""
    energy, publish = _energy_sample_fixture()
    with freeze_time("2026-01-01T12:00:00Z") as clock:
        publish(datetime.now(UTC), 120.0)
        assert energy.native_value == 0.0
        clock.tick(timedelta(minutes=20))
        anchor = datetime.now(UTC)
        publish(anchor, 120.0)
        assert energy.native_value == pytest.approx(40.0)
        assert energy.native_value == pytest.approx(40.0)
        publish(anchor, 999.0)
        assert energy.native_value == pytest.approx(40.0)
        publish(anchor - timedelta(minutes=5), 999.0)
        assert energy.native_value == pytest.approx(40.0)
        clock.tick(timedelta(minutes=20))
        publish(datetime.now(UTC), 120.0)
        assert energy.native_value == pytest.approx(80.0)


@pytest.mark.parametrize(
    "invalid_power", [float("nan"), float("inf"), -float("inf"), True, "120", None]
)
def test_energy_invalid_power_breaks_continuity(invalid_power):
    """Reject non-finite and nonnumeric samples without corrupting total."""
    energy, publish = _energy_sample_fixture()
    with freeze_time("2026-01-01T12:00:00Z") as clock:
        publish(datetime.now(UTC), 120.0)
        assert energy.native_value == 0.0
        clock.tick(timedelta(minutes=20))
        publish(datetime.now(UTC), 120.0)
        assert energy.native_value == pytest.approx(40.0)
        clock.tick(timedelta(minutes=10))
        publish(datetime.now(UTC), invalid_power)
        assert energy.available is False
        assert energy.native_value == pytest.approx(40.0)
        clock.tick(timedelta(minutes=10))
        publish(datetime.now(UTC), 120.0)
        assert energy.native_value == pytest.approx(40.0)
        clock.tick(timedelta(minutes=20))
        publish(datetime.now(UTC), 120.0)
        assert energy.native_value == pytest.approx(80.0)


def test_old_button_event_remains_available():
    """An old button event is not a periodic measurement."""
    device = MerakiDeviceBuilder().as_mt_device().with_model("MT30").build()
    serial = device["serial"]
    coordinator = MagicMock()
    coordinator.last_update_success = True
    with freeze_time("2026-01-01T12:00:00Z"):
        reading = (
            SensorDataBuilder()
            .with_serial(serial)
            .with_metric(MT_SENSOR_BUTTON)
            .with_timestamp(datetime.now(UTC) - timedelta(days=2))
            .build()
        )
        reading.pop("value", None)
        reading[MT_SENSOR_BUTTON] = {"pressType": "short"}
        coordinator.data = {serial: {"readings": [reading]}}
        sensor = MerakiMTSensor(
            coordinator,
            device,
            MT_SENSOR_DESCRIPTIONS[MT_SENSOR_BUTTON],
            "test_entry",
            MagicMock(),
        )
        assert sensor.available is True
        # Button value parsing is independent of the freshness contract.
        coordinator.last_update_success = False
        assert sensor.available is False


@pytest.mark.parametrize(
    ("age", "expected"),
    [
        (timedelta(hours=5, minutes=59), True),
        (timedelta(hours=18), True),
        (timedelta(hours=18, seconds=1), False),
    ],
)
def test_battery_reading_uses_six_hour_reporting_grace_period(age, expected):
    """MT battery telemetry reports every 6 hours and stays available up to 18 hours."""
    device = MerakiDeviceBuilder().as_mt_device().with_model("MT10").build()
    serial = device["serial"]
    coordinator = MagicMock()
    coordinator.last_update_success = True
    with freeze_time("2026-01-01T18:00:00Z"):
        reading = (
            SensorDataBuilder()
            .with_serial(serial)
            .with_metric(MT_SENSOR_BATTERY)
            .with_timestamp(datetime.now(UTC) - age)
            .build()
        )
        reading.pop("value", None)
        reading[MT_SENSOR_BATTERY] = {"percentage": 97}
        coordinator.data = {serial: {"readings": [reading]}}
        sensor = MerakiMTSensor(
            coordinator,
            device,
            MT_SENSOR_DESCRIPTIONS[MT_SENSOR_BATTERY],
            "test_entry",
            MagicMock(),
        )
        assert sensor.available is expected
        if expected:
            assert sensor.native_value == 97


@pytest.mark.parametrize("replay_offset", [-20, 0])
def test_energy_replay_after_unavailable(replay_offset):
    """A discontinuity must not permit replay of previously counted samples."""
    energy, publish = _energy_sample_fixture()
    with freeze_time("2026-01-01T12:00:00Z") as clock:
        publish(datetime.now(UTC), 120.0)
        assert energy.native_value == 0.0
        clock.tick(timedelta(minutes=20))
        anchor = datetime.now(UTC)
        publish(anchor, 120.0)
        assert energy.native_value == pytest.approx(40.0)

        publish(anchor, float("nan"))
        assert energy.available is False
        assert energy.native_value == pytest.approx(40.0)

        clock.tick(timedelta(minutes=1))
        publish(anchor + timedelta(minutes=replay_offset), 120.0)
        assert energy.native_value == pytest.approx(40.0)
        publish(anchor, 120.0)
        assert energy.native_value == pytest.approx(40.0)

        clock.tick(timedelta(minutes=19))
        publish(datetime.now(UTC), 120.0)
        assert energy.native_value == pytest.approx(40.0)
        clock.tick(timedelta(minutes=20))
        publish(datetime.now(UTC), 120.0)
        assert energy.native_value == pytest.approx(80.0)


async def test_energy_restore_after_unavailable(hass):
    """Restore native accumulated energy when the last HA state was unavailable."""
    energy, publish = _energy_sample_fixture()
    entity_id = "sensor.test_mt_energy"
    with freeze_time("2026-01-01T12:00:00Z") as clock:
        publish(datetime.now(UTC), 120.0)
        assert energy.native_value == 0.0
        clock.tick(timedelta(minutes=20))
        publish(datetime.now(UTC), 120.0)
        assert energy.native_value == pytest.approx(40.0)

        clock.tick(timedelta(minutes=10))
        publish(datetime.now(UTC), None)
        assert energy.available is False
        assert energy._stringify_state(energy.available) == STATE_UNAVAILABLE
        stored = energy.extra_restore_state_data.as_dict()
        assert stored["native_value"] == pytest.approx(40.0)
        mock_restore_cache_with_extra_data(hass, [(State(entity_id, STATE_UNAVAILABLE), stored)])

        restored, publish_restored = _energy_sample_fixture()
        restored.hass = hass
        restored.entity_id = entity_id
        publish_restored(datetime.now(UTC), None)
        await restored.async_added_to_hass()
        assert restored.available is False
        assert restored.native_value == pytest.approx(40.0)

        clock.tick(timedelta(minutes=10))
        publish_restored(datetime.now(UTC), 120.0)
        assert restored.native_value == pytest.approx(40.0)
        clock.tick(timedelta(minutes=20))
        publish_restored(datetime.now(UTC), 120.0)
        assert restored.native_value == pytest.approx(80.0)


def test_energy_tolerates_small_clock_skew():
    """A one-second source clock lead must not erase the integration anchor."""
    energy, publish = _energy_sample_fixture()
    with freeze_time("2026-01-01T12:00:00Z") as clock:
        publish(datetime.now(UTC), 120.0)
        assert energy.native_value == 0.0
        clock.tick(timedelta(minutes=20))
        publish(datetime.now(UTC) + timedelta(seconds=1), 120.0)
        assert energy.available is True
        assert energy.native_value == pytest.approx(120.0 * 1201 / 3600)
        clock.tick(timedelta(seconds=2))
        assert energy.native_value == pytest.approx(120.0 * 1201 / 3600)


@pytest.mark.parametrize(("seconds", "expected"), [(3600, 120.0), (3601, 0.0)])
def test_energy_gap_boundary(seconds, expected):
    """Integrate at the inclusive age boundary, but not beyond it."""
    energy, publish = _energy_sample_fixture()
    with freeze_time("2026-01-01T12:00:00Z") as clock:
        publish(datetime.now(UTC), 120.0)
        assert energy.native_value == 0.0
        clock.tick(timedelta(seconds=seconds))
        publish(datetime.now(UTC), 120.0)
        assert energy.native_value == pytest.approx(expected)


async def test_actual_coordinator_refresh(hass, mock_config_entry):
    """Identical poll payloads expire and failed polls break energy continuity."""
    device = MerakiDeviceBuilder().as_mt_device().with_model("MT40").build()
    serial = device["serial"]
    hub = MagicMock()
    hub.hub_name = "Test Hub"
    hub.device_type = "MT"
    hub.devices = [device]
    hub._last_discovery_time = None
    hub.async_get_sensor_data = AsyncMock()
    coordinator = MerakiSensorCoordinator(hass, hub, [device], 60, mock_config_entry)
    energy = MerakiMTEnergySensor(
        coordinator,
        device,
        MT_ENERGY_SENSOR_DESCRIPTIONS[f"{MT_SENSOR_REAL_POWER}_energy"],
        "test_entry",
        hub,
        MT_SENSOR_REAL_POWER,
    )
    energy.hass = hass
    energy.entity_id = "sensor.test_mt_energy"
    states = []

    def write_state():
        states.append(energy._stringify_state(energy.available))

    def publish(timestamp):
        reading = (
            SensorDataBuilder()
            .with_serial(serial)
            .with_metric(MT_SENSOR_REAL_POWER)
            .with_timestamp(timestamp)
            .build()
        )
        reading.pop("value", None)
        reading[MT_SENSOR_REAL_POWER] = {"draw": 120.0}
        hub.async_get_sensor_data.return_value = {serial: {"readings": [reading]}}

    with patch.object(energy, "async_write_ha_state", side_effect=write_state):
        remove_listener = coordinator.async_add_listener(energy._handle_coordinator_update)
        try:
            with freeze_time("2026-01-01T12:00:00Z", real_asyncio=True) as clock:
                publish(datetime.now(UTC))
                await coordinator.async_refresh()
                assert float(states[-1]) == 0.0
                clock.tick(timedelta(minutes=20))
                publish(datetime.now(UTC))
                await coordinator.async_refresh()
                assert float(states[-1]) == pytest.approx(40.0)

                # Repeated API data must still trigger age reevaluation.
                clock.tick(timedelta(minutes=60, seconds=1))
                await coordinator.async_refresh()
                assert states[-1] == STATE_UNAVAILABLE

                publish(datetime.now(UTC))
                await coordinator.async_refresh()
                assert float(states[-1]) == pytest.approx(40.0)
                clock.tick(timedelta(minutes=20))
                publish(datetime.now(UTC))
                await coordinator.async_refresh()
                assert float(states[-1]) == pytest.approx(80.0)

                hub.async_get_sensor_data.side_effect = RuntimeError("test failure")
                await coordinator.async_refresh()
                assert coordinator.last_update_success is False
                assert states[-1] == STATE_UNAVAILABLE
                hub.async_get_sensor_data.side_effect = None
                clock.tick(timedelta(minutes=20))
                publish(datetime.now(UTC))
                await coordinator.async_refresh()
                assert coordinator.last_update_success is True
                assert float(states[-1]) == pytest.approx(80.0)
                clock.tick(timedelta(minutes=20))
                publish(datetime.now(UTC))
                await coordinator.async_refresh()
                assert float(states[-1]) == pytest.approx(120.0)
        finally:
            remove_listener()
            await coordinator.async_shutdown()
