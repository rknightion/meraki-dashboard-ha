"""Tests for MT entity registration and instantiation in EntityFactory."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from unittest.mock import MagicMock

import pytest

from custom_components.meraki_dashboard.binary_sensor import MerakiMTBinarySensor
from custom_components.meraki_dashboard.const import (
    MT_EVENT_BUTTON_PRESS,
    MT_SENSOR_ALERT_THRESHOLDS,
    MT_SENSOR_APPARENT_POWER,
    MT_SENSOR_BATTERY,
    MT_SENSOR_BUTTON,
    MT_SENSOR_CO2,
    MT_SENSOR_CURRENT,
    MT_SENSOR_DOOR,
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
    MT_SENSOR_SIGNAL_STRENGTH,
    MT_SENSOR_TEMPERATURE,
    MT_SENSOR_THRESHOLD_EXCEEDED,
    MT_SENSOR_TVOC,
    MT_SENSOR_VOLTAGE,
    MT_SENSOR_WATER,
    MT_SWITCH_OUTLET,
    SENSOR_TYPE_MT,
)
from custom_components.meraki_dashboard.devices.alert_profiles import (
    MerakiMTAlertThresholds,
    MerakiMTThresholdExceeded,
)
from custom_components.meraki_dashboard.devices.mt import MerakiMTSensor
from custom_components.meraki_dashboard.entities.factory import EntityFactory
from tests.builders import MerakiDeviceBuilder

EXPECTED_MT_SENSOR_METRICS = (
    MT_SENSOR_TEMPERATURE,
    MT_SENSOR_HUMIDITY,
    MT_SENSOR_CO2,
    MT_SENSOR_TVOC,
    MT_SENSOR_PM25,
    MT_SENSOR_NO2,
    MT_SENSOR_O3,
    MT_SENSOR_PM10,
    MT_SENSOR_NOISE,
    MT_SENSOR_INDOOR_AIR_QUALITY,
    MT_SENSOR_BATTERY,
    MT_SENSOR_POWER_FACTOR,
    MT_SENSOR_REAL_POWER,
    MT_SENSOR_VOLTAGE,
    MT_SENSOR_CURRENT,
    MT_SENSOR_FREQUENCY,
    MT_SENSOR_APPARENT_POWER,
    MT_SENSOR_SIGNAL_STRENGTH,
    MT_SENSOR_LAST_SEEN,
)

EXPECTED_MT_BINARY_SENSOR_METRICS = (
    MT_SENSOR_WATER,
    MT_SENSOR_DOOR,
)

EXPECTED_MT_ALERT_PROFILE_METRICS = (
    MT_SENSOR_ALERT_THRESHOLDS,
    MT_SENSOR_THRESHOLD_EXCEEDED,
)

EXPECTED_FACTORY_MT_KEYS = frozenset(
    EXPECTED_MT_SENSOR_METRICS
    + EXPECTED_MT_BINARY_SENSOR_METRICS
    + EXPECTED_MT_ALERT_PROFILE_METRICS
)

# Platform modules that register their own MT entities via @EntityFactory.register
# when imported elsewhere in the test session.
PLATFORM_REGISTERED_MT_KEYS = frozenset({MT_EVENT_BUTTON_PRESS, MT_SWITCH_OUTLET})


@pytest.fixture
def mock_coordinator() -> MagicMock:
    """Create a minimal mock coordinator for entity construction."""
    coordinator = MagicMock()
    coordinator.data = {}
    coordinator.last_update_success = True
    return coordinator


@pytest.fixture
def mt_device() -> dict:
    """Create a synthetic MT device payload."""
    return MerakiDeviceBuilder().as_mt_device().build()


@pytest.fixture
def mock_network_hub() -> MagicMock:
    """Create a minimal mock network hub for entity construction."""
    hub = MagicMock()
    hub.network_id = "N_123456789"
    hub.network_name = "Test Network"
    return hub


def test_mt_factory_registered_keys_match_expected_set() -> None:
    """EntityFactory registers the exact MT sensor, binary sensor, and alert-profile keys."""
    capabilities = set(EntityFactory.get_device_capabilities(SENSOR_TYPE_MT))

    assert capabilities >= EXPECTED_FACTORY_MT_KEYS
    assert capabilities <= EXPECTED_FACTORY_MT_KEYS | PLATFORM_REGISTERED_MT_KEYS
    assert MT_SENSOR_BUTTON not in capabilities
    assert not EntityFactory.is_registered(SENSOR_TYPE_MT, MT_SENSOR_BUTTON)
    for metric in EXPECTED_FACTORY_MT_KEYS:
        assert EntityFactory.is_registered(SENSOR_TYPE_MT, metric)


def test_mt_factory_import_is_lazy_and_isolated_keys_exact() -> None:
    """Importing entities.factory alone keeps platform/device modules lazy and registers exact MT keys."""
    script = """
import json
import sys
from custom_components.meraki_dashboard.const import SENSOR_TYPE_MT
from custom_components.meraki_dashboard.entities.factory import EntityFactory

eager = [
    m
    for m in (
        "custom_components.meraki_dashboard.devices.mt",
        "custom_components.meraki_dashboard.sensor",
        "custom_components.meraki_dashboard.binary_sensor",
    )
    if m in sys.modules
]
print(
    json.dumps(
        {
            "eager": eager,
            "capabilities": sorted(EntityFactory.get_device_capabilities(SENSOR_TYPE_MT)),
        }
    )
)
"""
    result = subprocess.run(
        [sys.executable, "-c", script],
        cwd=Path(__file__).resolve().parents[1],
        capture_output=True,
        check=True,
        text=True,
        timeout=20,
    )
    payload = json.loads(result.stdout)
    assert payload["eager"] == []
    assert set(payload["capabilities"]) == EXPECTED_FACTORY_MT_KEYS


@pytest.mark.parametrize("metric", EXPECTED_MT_SENSOR_METRICS)
def test_mt_sensor_factory_creates_expected_entity_without_late_binding(
    metric: str,
    mock_coordinator: MagicMock,
    mt_device: dict,
    mock_network_hub: MagicMock,
) -> None:
    """Every MT sensor key constructs MerakiMTSensor with its own description key."""
    entity = EntityFactory.create_entity(
        SENSOR_TYPE_MT,
        metric,
        mock_coordinator,
        mt_device,
        "entry_1",
        mock_network_hub,
    )
    assert type(entity) is MerakiMTSensor
    assert entity.entity_description.key == metric

    entity_default_hub = EntityFactory.create_entity(
        SENSOR_TYPE_MT,
        metric,
        mock_coordinator,
        mt_device,
        "entry_1",
    )
    assert type(entity_default_hub) is MerakiMTSensor
    assert entity_default_hub.entity_description.key == metric


@pytest.mark.parametrize("metric", EXPECTED_MT_BINARY_SENSOR_METRICS)
def test_mt_binary_sensor_factory_creates_expected_entity_without_late_binding(
    metric: str,
    mock_coordinator: MagicMock,
    mt_device: dict,
    mock_network_hub: MagicMock,
) -> None:
    """Every MT binary sensor key constructs MerakiMTBinarySensor with its own description key."""
    entity = EntityFactory.create_entity(
        SENSOR_TYPE_MT,
        metric,
        mock_coordinator,
        mt_device,
        "entry_1",
        mock_network_hub,
    )
    assert type(entity) is MerakiMTBinarySensor
    assert entity.entity_description.key == metric

    entity_default_hub = EntityFactory.create_entity(
        SENSOR_TYPE_MT,
        metric,
        mock_coordinator,
        mt_device,
        "entry_1",
    )
    assert type(entity_default_hub) is MerakiMTBinarySensor
    assert entity_default_hub.entity_description.key == metric


@pytest.mark.parametrize(
    ("metric", "expected_cls"),
    [
        (MT_SENSOR_ALERT_THRESHOLDS, MerakiMTAlertThresholds),
        (MT_SENSOR_THRESHOLD_EXCEEDED, MerakiMTThresholdExceeded),
    ],
)
def test_mt_alert_profile_factory_constructors_unchanged(
    metric: str,
    expected_cls: type,
    mock_coordinator: MagicMock,
    mt_device: dict,
    mock_network_hub: MagicMock,
) -> None:
    """Alert-profile MT factory constructors remain intact alongside the helper loops."""
    entity = EntityFactory.create_entity(
        SENSOR_TYPE_MT,
        metric,
        mock_coordinator,
        mt_device,
        "entry_1",
        mock_network_hub,
    )
    assert type(entity) is expected_cls
    assert entity.entity_description.key == metric
