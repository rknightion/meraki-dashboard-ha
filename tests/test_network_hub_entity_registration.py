"""Tests for network hub entity unique IDs, rename stability, and migration."""

from __future__ import annotations

from typing import Any
from unittest.mock import AsyncMock, patch

import pytest
from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import STATE_UNAVAILABLE, Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant.common import MockConfigEntry

from custom_components.meraki_dashboard.config_flow import MerakiDashboardConfigFlow
from custom_components.meraki_dashboard.const import (
    DOMAIN,
    MT_SENSOR_TEMPERATURE,
    ORG_SENSOR_API_CALLS,
    ORG_SENSOR_DEVICE_COUNT,
    SENSOR_TYPE_MT,
)
from tests.builders import HubBuilder, MerakiDeviceBuilder, SensorDataBuilder


def _build_setup_fixtures(
    hass: HomeAssistant,
    *,
    org_id: str = "synthetic-organisation",
    network_id: str = "synthetic-network-1",
    network_name: str = "Synthetic Office",
    serial: str = "synthetic-mt-001",
) -> tuple[MockConfigEntry, Any, AsyncMock]:
    """Create a config entry and mocked Meraki SDK for one MT network."""
    device = (
        MerakiDeviceBuilder()
        .as_mt_device()
        .with_model("MT10")
        .with_serial(serial)
        .with_network_id(network_id)
        .with_location(0, 0, "Synthetic address")
        .build()
    )
    builder = HubBuilder().with_organization(org_id).add_network(network_id, name=network_name)
    sdk = builder.build_mock_api()
    sdk.organizations.getOrganizationDevices.return_value = [device]
    sdk.sensor.getOrganizationSensorGatewaysConnectionsLatest = AsyncMock(return_value=[])
    readings = SensorDataBuilder().with_serial(serial).with_metric(MT_SENSOR_TEMPERATURE)
    sdk.sensor.getOrganizationSensorReadingsLatest.return_value = [
        readings.build_api_device(readings.build_api_reading(celsius=21.5))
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
    return entry, sdk, context


def _hub_sensor_entities(
    hass: HomeAssistant,
    entry_id: str,
    network_id: str,
) -> list[er.RegistryEntry]:
    """Return all sensor registry entries attached to a network hub device."""
    device_registry = dr.async_get(hass)
    hub_device = device_registry.async_get_device_by_identifier(
        (DOMAIN, f"{network_id}_{SENSOR_TYPE_MT}"), entry_id
    )
    assert hub_device is not None
    entity_registry = er.async_get(hass)
    return [
        entity
        for entity in er.async_entries_for_device(
            entity_registry, hub_device.id, include_disabled_entities=True
        )
        if entity.config_entry_id == entry_id and entity.domain == Platform.SENSOR
    ]


@pytest.mark.usefixtures("enable_custom_integrations")
async def test_network_hub_device_count_fresh_setup_and_rename_keeps_single_entity(
    hass: HomeAssistant,
) -> None:
    """Fresh setup uses network_id-based unique_id and survives network renames."""
    network_id = "synthetic-network-fresh"
    entry, sdk, context = _build_setup_fixtures(
        hass,
        network_id=network_id,
        network_name="Original Network",
    )
    expected_unique_id = f"{entry.entry_id}_{network_id}_{SENSOR_TYPE_MT}_{ORG_SENSOR_DEVICE_COUNT}"

    try:
        with patch("meraki.aio.AsyncDashboardAPI", return_value=context):
            assert await hass.config_entries.async_setup(entry.entry_id)
            await hass.async_block_till_done()

            entities = _hub_sensor_entities(hass, entry.entry_id, network_id)
            assert len(entities) == 1
            assert entities[0].unique_id == expected_unique_id
            original_entity_id = entities[0].entity_id

            state = hass.states.get(original_entity_id)
            assert state is not None
            assert state.state == "1"

            # Rename the network in Meraki Dashboard and reload the integration.
            sdk.organizations.getOrganizationNetworks.return_value = [
                {
                    "id": network_id,
                    "name": "Renamed Network",
                    "organizationId": "synthetic-organisation",
                    "productTypes": ["sensor"],
                    "timeZone": "America/Los_Angeles",
                    "tags": [],
                    "enrollmentString": None,
                    "url": f"https://n1.meraki.com/{network_id}",
                    "notes": "",
                }
            ]
            assert await hass.config_entries.async_reload(entry.entry_id)
            await hass.async_block_till_done()

        entities_after = _hub_sensor_entities(hass, entry.entry_id, network_id)
        assert len(entities_after) == 1
        assert entities_after[0].entity_id == original_entity_id
        assert entities_after[0].unique_id == expected_unique_id

        state_after = hass.states.get(original_entity_id)
        assert state_after is not None
        assert state_after.state == "1"
        assert state_after.state != STATE_UNAVAILABLE
    finally:
        if entry.state is ConfigEntryState.LOADED:
            assert await hass.config_entries.async_unload(entry.entry_id)
            await hass.async_block_till_done()


@pytest.mark.usefixtures("enable_custom_integrations")
async def test_network_hub_device_count_upgrade_migrates_in_place(
    hass: HomeAssistant,
) -> None:
    """Upgrade without rename migrates the legacy unique_id in place."""
    org_id = "synthetic-organisation"
    network_id = "synthetic-network-upgrade"
    network_name = "Office Network"
    entry, _sdk, context = _build_setup_fixtures(
        hass,
        org_id=org_id,
        network_id=network_id,
        network_name=network_name,
    )

    device_registry = dr.async_get(hass)
    entity_registry = er.async_get(hass)
    org_device = device_registry.async_get_or_create(
        config_entry_id=entry.entry_id,
        identifiers={(DOMAIN, f"{org_id}_org")},
        manufacturer="Cisco Meraki",
        model="Organization",
        name="Synthetic Org",
    )
    hub_device = device_registry.async_get_or_create(
        config_entry_id=entry.entry_id,
        identifiers={(DOMAIN, f"{network_id}_{SENSOR_TYPE_MT}")},
        via_device_id=org_device.id,
        manufacturer="Cisco Meraki",
        model="MT Network Hub",
        name=f"{network_name} MT Hub",
    )
    legacy_entry = entity_registry.async_get_or_create(
        Platform.SENSOR,
        DOMAIN,
        f"{entry.entry_id}_{network_name}_{SENSOR_TYPE_MT}_{ORG_SENSOR_DEVICE_COUNT}",
        config_entry=entry,
        device_id=hub_device.id,
        suggested_object_id="office_network_mt_hub_device_count",
        original_name="Device Count",
    )

    expected_unique_id = f"{entry.entry_id}_{network_id}_{SENSOR_TYPE_MT}_{ORG_SENSOR_DEVICE_COUNT}"

    try:
        with patch("meraki.aio.AsyncDashboardAPI", return_value=context):
            assert await hass.config_entries.async_setup(entry.entry_id)
            await hass.async_block_till_done()

        entities = _hub_sensor_entities(hass, entry.entry_id, network_id)
        assert len(entities) == 1
        assert entities[0].entity_id == legacy_entry.entity_id
        assert entities[0].unique_id == expected_unique_id

        state = hass.states.get(legacy_entry.entity_id)
        assert state is not None
        assert state.state == "1"
    finally:
        if entry.state is ConfigEntryState.LOADED:
            assert await hass.config_entries.async_unload(entry.entry_id)
            await hass.async_block_till_done()


@pytest.mark.usefixtures("enable_custom_integrations")
async def test_network_hub_device_count_upgrade_after_rename_migrates_in_place(
    hass: HomeAssistant,
) -> None:
    """Upgrade after a dashboard rename locates the entry via hub device and preserves entity_id."""
    org_id = "synthetic-organisation"
    network_id = "synthetic-network-renamed-before-upgrade"
    old_name = "Floor_MT_Old"
    new_name = "Floor New"
    serial = "synthetic-mt-renamed"
    entry, _sdk, context = _build_setup_fixtures(
        hass,
        org_id=org_id,
        network_id=network_id,
        network_name=new_name,
        serial=serial,
    )

    device_registry = dr.async_get(hass)
    entity_registry = er.async_get(hass)
    org_device = device_registry.async_get_or_create(
        config_entry_id=entry.entry_id,
        identifiers={(DOMAIN, f"{org_id}_org")},
        manufacturer="Cisco Meraki",
        model="Organization",
        name="Synthetic Org",
    )
    hub_device = device_registry.async_get_or_create(
        config_entry_id=entry.entry_id,
        identifiers={(DOMAIN, f"{network_id}_{SENSOR_TYPE_MT}")},
        via_device_id=org_device.id,
        manufacturer="Cisco Meraki",
        model="MT Network Hub",
        name=f"{old_name} MT Hub",
    )
    mt_device = device_registry.async_get_or_create(
        config_entry_id=entry.entry_id,
        identifiers={(DOMAIN, f"{entry.entry_id}_{serial}")},
        via_device_id=hub_device.id,
        manufacturer="Cisco Meraki",
        model="MT10",
        name="MT Sensor",
    )
    legacy_hub_entry = entity_registry.async_get_or_create(
        Platform.SENSOR,
        DOMAIN,
        f"{entry.entry_id}_{old_name}_{SENSOR_TYPE_MT}_{ORG_SENSOR_DEVICE_COUNT}",
        config_entry=entry,
        device_id=hub_device.id,
        suggested_object_id="floor_old_mt_hub_device_count",
        original_name="Device Count",
    )
    org_entry = entity_registry.async_get_or_create(
        Platform.SENSOR,
        DOMAIN,
        f"{entry.entry_id}_org_{ORG_SENSOR_API_CALLS}",
        config_entry=entry,
        device_id=org_device.id,
    )
    mt_temp_entry = entity_registry.async_get_or_create(
        Platform.SENSOR,
        DOMAIN,
        f"{entry.entry_id}_{serial}_{MT_SENSOR_TEMPERATURE}",
        config_entry=entry,
        device_id=mt_device.id,
    )

    expected_unique_id = f"{entry.entry_id}_{network_id}_{SENSOR_TYPE_MT}_{ORG_SENSOR_DEVICE_COUNT}"

    try:
        with patch("meraki.aio.AsyncDashboardAPI", return_value=context):
            assert await hass.config_entries.async_setup(entry.entry_id)
            await hass.async_block_till_done()

            entities = _hub_sensor_entities(hass, entry.entry_id, network_id)
            assert len(entities) == 1
            assert entities[0].entity_id == legacy_hub_entry.entity_id
            assert entities[0].unique_id == expected_unique_id

            # Organization hub and physical MT entity unique IDs remain unchanged.
            assert (
                entity_registry.async_get(org_entry.entity_id).unique_id  # type: ignore[union-attr]
                == f"{entry.entry_id}_org_{ORG_SENSOR_API_CALLS}"
            )
            assert (
                entity_registry.async_get(mt_temp_entry.entity_id).unique_id  # type: ignore[union-attr]
                == f"{entry.entry_id}_{serial}_{MT_SENSOR_TEMPERATURE}"
            )

            # Reloading again is idempotent.
            assert await hass.config_entries.async_reload(entry.entry_id)
            await hass.async_block_till_done()

        entities_after = _hub_sensor_entities(hass, entry.entry_id, network_id)
        assert len(entities_after) == 1
        assert entities_after[0].entity_id == legacy_hub_entry.entity_id
        assert entities_after[0].unique_id == expected_unique_id
        state = hass.states.get(legacy_hub_entry.entity_id)
        assert state is not None
        assert state.state == "1"
    finally:
        if entry.state is ConfigEntryState.LOADED:
            assert await hass.config_entries.async_unload(entry.entry_id)
            await hass.async_block_till_done()


@pytest.mark.usefixtures("enable_custom_integrations")
async def test_network_hub_device_count_upgrade_deduplicates_existing_duplicate(
    hass: HomeAssistant,
) -> None:
    """Existing pre-upgrade duplicate entries are collapsed without unique_id collision."""
    org_id = "synthetic-organisation"
    network_id = "synthetic-network-dup"
    old_name = "Old Name"
    new_name = "New Name"
    entry, _sdk, context = _build_setup_fixtures(
        hass,
        org_id=org_id,
        network_id=network_id,
        network_name=new_name,
    )

    device_registry = dr.async_get(hass)
    entity_registry = er.async_get(hass)
    org_device = device_registry.async_get_or_create(
        config_entry_id=entry.entry_id,
        identifiers={(DOMAIN, f"{org_id}_org")},
        manufacturer="Cisco Meraki",
        model="Organization",
        name="Synthetic Org",
    )
    hub_device = device_registry.async_get_or_create(
        config_entry_id=entry.entry_id,
        identifiers={(DOMAIN, f"{network_id}_{SENSOR_TYPE_MT}")},
        via_device_id=org_device.id,
        manufacturer="Cisco Meraki",
        model="MT Network Hub",
        name=f"{new_name} MT Hub",
    )
    stale_entry = entity_registry.async_get_or_create(
        Platform.SENSOR,
        DOMAIN,
        f"{entry.entry_id}_{old_name}_{SENSOR_TYPE_MT}_{ORG_SENSOR_DEVICE_COUNT}",
        config_entry=entry,
        device_id=hub_device.id,
        suggested_object_id="old_name_mt_hub_device_count",
        original_name="Device Count",
    )
    active_entry = entity_registry.async_get_or_create(
        Platform.SENSOR,
        DOMAIN,
        f"{entry.entry_id}_{new_name}_{SENSOR_TYPE_MT}_{ORG_SENSOR_DEVICE_COUNT}",
        config_entry=entry,
        device_id=hub_device.id,
        suggested_object_id="new_name_mt_hub_device_count",
        original_name="Device Count",
    )

    expected_unique_id = f"{entry.entry_id}_{network_id}_{SENSOR_TYPE_MT}_{ORG_SENSOR_DEVICE_COUNT}"

    try:
        with patch("meraki.aio.AsyncDashboardAPI", return_value=context):
            assert await hass.config_entries.async_setup(entry.entry_id)
            await hass.async_block_till_done()

            entities = _hub_sensor_entities(hass, entry.entry_id, network_id)
            assert len(entities) == 1
            assert entities[0].entity_id == active_entry.entity_id
            assert entities[0].unique_id == expected_unique_id
            assert entity_registry.async_get(stale_entry.entity_id) is None

            # Reloading again remains idempotent.
            assert await hass.config_entries.async_reload(entry.entry_id)
            await hass.async_block_till_done()

        entities_after = _hub_sensor_entities(hass, entry.entry_id, network_id)
        assert len(entities_after) == 1
        assert entities_after[0].entity_id == active_entry.entity_id
        assert entities_after[0].unique_id == expected_unique_id
        state = hass.states.get(active_entry.entity_id)
        assert state is not None
        assert state.state == "1"
    finally:
        if entry.state is ConfigEntryState.LOADED:
            assert await hass.config_entries.async_unload(entry.entry_id)
            await hass.async_block_till_done()


@pytest.mark.usefixtures("enable_custom_integrations")
async def test_network_hub_device_count_deduplicates_when_target_already_exists(
    hass: HomeAssistant,
) -> None:
    """When the target unique_id already exists, any stale legacy duplicate is removed."""
    org_id = "synthetic-organisation"
    network_id = "synthetic-network-target-dup"
    new_name = "Current Name"
    entry, _sdk, context = _build_setup_fixtures(
        hass,
        org_id=org_id,
        network_id=network_id,
        network_name=new_name,
    )

    device_registry = dr.async_get(hass)
    entity_registry = er.async_get(hass)
    org_device = device_registry.async_get_or_create(
        config_entry_id=entry.entry_id,
        identifiers={(DOMAIN, f"{org_id}_org")},
        manufacturer="Cisco Meraki",
        model="Organization",
        name="Synthetic Org",
    )
    hub_device = device_registry.async_get_or_create(
        config_entry_id=entry.entry_id,
        identifiers={(DOMAIN, f"{network_id}_{SENSOR_TYPE_MT}")},
        via_device_id=org_device.id,
        manufacturer="Cisco Meraki",
        model="MT Network Hub",
        name=f"{new_name} MT Hub",
    )
    expected_unique_id = f"{entry.entry_id}_{network_id}_{SENSOR_TYPE_MT}_{ORG_SENSOR_DEVICE_COUNT}"
    canonical_entry = entity_registry.async_get_or_create(
        Platform.SENSOR,
        DOMAIN,
        expected_unique_id,
        config_entry=entry,
        device_id=hub_device.id,
        suggested_object_id="current_name_mt_hub_device_count",
        original_name="Device Count",
    )
    stale_entry = entity_registry.async_get_or_create(
        Platform.SENSOR,
        DOMAIN,
        f"{entry.entry_id}_Stale Name_{SENSOR_TYPE_MT}_{ORG_SENSOR_DEVICE_COUNT}",
        config_entry=entry,
        device_id=hub_device.id,
        suggested_object_id="stale_name_mt_hub_device_count",
        original_name="Device Count",
    )

    try:
        with patch("meraki.aio.AsyncDashboardAPI", return_value=context):
            assert await hass.config_entries.async_setup(entry.entry_id)
            await hass.async_block_till_done()

        entities = _hub_sensor_entities(hass, entry.entry_id, network_id)
        assert len(entities) == 1
        assert entities[0].entity_id == canonical_entry.entity_id
        assert entities[0].unique_id == expected_unique_id
        assert entity_registry.async_get(stale_entry.entity_id) is None
    finally:
        if entry.state is ConfigEntryState.LOADED:
            assert await hass.config_entries.async_unload(entry.entry_id)
            await hass.async_block_till_done()
