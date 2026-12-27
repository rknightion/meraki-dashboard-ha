"""Regression tests for setup scan interval precedence and defaults."""

from __future__ import annotations

from datetime import timedelta
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from homeassistant import config_entries
from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import CONF_NAME
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from pytest_homeassistant.common import MockConfigEntry

from custom_components.meraki_dashboard.config_flow import MerakiDashboardConfigFlow
from custom_components.meraki_dashboard.const import (
    CONF_API_KEY,
    CONF_AUTO_DISCOVERY,
    CONF_BASE_URL,
    CONF_DISCOVERY_INTERVAL,
    CONF_HUB_SCAN_INTERVAL,
    CONF_HUB_SCAN_INTERVALS,
    CONF_HUB_SELECTION,
    CONF_ORGANIZATION_ID,
    CONF_SCAN_INTERVAL,
    DEFAULT_BASE_URL,
    DOMAIN,
    SENSOR_TYPE_MT,
)
from tests.builders import HubBuilder, MerakiDeviceBuilder

_SYNTHETIC_API_KEY = "0123456789abcdef0123456789abcdef01234567"


def _async_api_context(api_instance: MagicMock) -> AsyncMock:
    """Wrap a mock API client in an async context manager."""
    context = AsyncMock()
    context.__aenter__.return_value = api_instance
    context.__aexit__.return_value = None
    return context


async def _get_hub_scan_interval_default(hass: HomeAssistant, entry_id: str, hub_id: str) -> int:
    """Open the options flow hub settings step and return the displayed default."""
    result = await hass.config_entries.options.async_init(entry_id)
    assert result["type"] is FlowResultType.FORM
    assert result["step_id"] == "init"

    result = await hass.config_entries.options.async_configure(result["flow_id"], user_input={})
    assert result["type"] is FlowResultType.FORM
    assert result["step_id"] == "hub_select"

    result = await hass.config_entries.options.async_configure(
        result["flow_id"], user_input={CONF_HUB_SELECTION: hub_id}
    )
    assert result["type"] is FlowResultType.FORM
    assert result["step_id"] == "hub_settings"

    schema = result["data_schema"].schema
    for key in schema:
        if getattr(key, "schema", None) == CONF_HUB_SCAN_INTERVAL:
            default_value = key.default() if callable(key.default) else key.default
            return int(default_value)
    raise AssertionError(f"{CONF_HUB_SCAN_INTERVAL} missing from hub_settings schema")


@pytest.mark.usefixtures("enable_custom_integrations")
async def test_setup_scan_interval_non_default_reaches_coordinator(
    hass: HomeAssistant,
) -> None:
    """A non-default setup scan interval reaches the polling scheduler and options default."""
    network_id = "N_111111111"
    hub_id = f"{network_id}_{SENSOR_TYPE_MT}"
    device = (
        MerakiDeviceBuilder()
        .as_mt_device()
        .with_serial("Q2MT-0001-0001")
        .with_network_id(network_id)
        .build()
    )

    builder = (
        HubBuilder()
        .with_organization("123456", "Synthetic Org")
        .add_network(network_id, "Branch Office", product_types=["sensor"])
    )
    sdk = builder.build_mock_api()
    sdk.organizations.getOrganizationDevices = AsyncMock(return_value=[device])

    entry_id: str | None = None
    try:
        with patch("meraki.aio.AsyncDashboardAPI", return_value=_async_api_context(sdk)):
            result = await hass.config_entries.flow.async_init(
                DOMAIN, context={"source": config_entries.SOURCE_USER}
            )
            result = await hass.config_entries.flow.async_configure(
                result["flow_id"],
                {
                    CONF_API_KEY: _SYNTHETIC_API_KEY,
                    CONF_BASE_URL: DEFAULT_BASE_URL,
                },
            )
            result = await hass.config_entries.flow.async_configure(
                result["flow_id"],
                {
                    CONF_ORGANIZATION_ID: "123456",
                    CONF_NAME: "Synthetic Org",
                },
            )
            assert result["type"] is FlowResultType.FORM
            assert result["step_id"] == "device_selection"

            result = await hass.config_entries.flow.async_configure(
                result["flow_id"],
                {
                    CONF_SCAN_INTERVAL: 10,  # 10 minutes = 600 seconds
                    CONF_AUTO_DISCOVERY: True,
                    CONF_DISCOVERY_INTERVAL: 60,
                },
            )
            await hass.async_block_till_done()

        assert result["type"] is FlowResultType.CREATE_ENTRY
        entry = result["result"]
        assert entry is not None
        entry_id = entry.entry_id
        assert entry.options[CONF_SCAN_INTERVAL] == 600
        assert entry.state is ConfigEntryState.LOADED

        coordinator = hass.data[DOMAIN][entry_id]["coordinators"][hub_id]
        assert coordinator.scan_interval == 600
        assert coordinator.update_interval == timedelta(seconds=600)

        assert await _get_hub_scan_interval_default(hass, entry_id, hub_id) == 600
    finally:
        if entry_id is not None:
            await hass.config_entries.async_unload(entry_id)


@pytest.mark.usefixtures("enable_custom_integrations")
async def test_setup_scan_interval_per_hub_override_remains_authoritative(
    hass: HomeAssistant,
) -> None:
    """Explicit per-hub overrides win while non-overridden hubs use setup scan_interval."""
    network_a = "N_111111111"
    network_b = "N_222222222"
    hub_a = f"{network_a}_{SENSOR_TYPE_MT}"
    hub_b = f"{network_b}_{SENSOR_TYPE_MT}"
    devices = [
        MerakiDeviceBuilder()
        .as_mt_device()
        .with_serial("Q2MT-0001-0001")
        .with_network_id(network_a)
        .build(),
        MerakiDeviceBuilder()
        .as_mt_device()
        .with_serial("Q2MT-0002-0002")
        .with_network_id(network_b)
        .build(),
    ]

    builder = (
        HubBuilder()
        .with_organization("123456", "Synthetic Org")
        .add_network(network_a, "Hub A", product_types=["sensor"])
        .add_network(network_b, "Hub B", product_types=["sensor"])
    )
    sdk = builder.build_mock_api()
    sdk.organizations.getOrganizationDevices = AsyncMock(return_value=devices)

    entry = MockConfigEntry(
        domain=DOMAIN,
        title="Synthetic Org",
        data={
            CONF_API_KEY: _SYNTHETIC_API_KEY,
            CONF_BASE_URL: DEFAULT_BASE_URL,
            CONF_ORGANIZATION_ID: "123456",
        },
        options={
            CONF_SCAN_INTERVAL: 600,
            CONF_HUB_SCAN_INTERVALS: {hub_a: 45},
        },
        version=MerakiDashboardConfigFlow.VERSION,
        minor_version=MerakiDashboardConfigFlow.MINOR_VERSION,
    )
    entry.add_to_hass(hass)

    try:
        with patch("meraki.aio.AsyncDashboardAPI", return_value=_async_api_context(sdk)):
            assert await hass.config_entries.async_setup(entry.entry_id)
            await hass.async_block_till_done()

        coordinators = hass.data[DOMAIN][entry.entry_id]["coordinators"]
        assert coordinators[hub_a].scan_interval == 45
        assert coordinators[hub_a].update_interval == timedelta(seconds=45)
        assert coordinators[hub_b].scan_interval == 600
        assert coordinators[hub_b].update_interval == timedelta(seconds=600)

        assert await _get_hub_scan_interval_default(hass, entry.entry_id, hub_a) == 45
        assert await _get_hub_scan_interval_default(hass, entry.entry_id, hub_b) == 600
    finally:
        if entry.state is ConfigEntryState.LOADED:
            await hass.config_entries.async_unload(entry.entry_id)


@pytest.mark.usefixtures("enable_custom_integrations")
async def test_setup_scan_interval_legacy_data_key_is_honoured(
    hass: HomeAssistant,
) -> None:
    """An explicit setup CONF_SCAN_INTERVAL stored in entry.data is honoured."""
    network_id = "N_111111111"
    hub_id = f"{network_id}_{SENSOR_TYPE_MT}"
    device = (
        MerakiDeviceBuilder()
        .as_mt_device()
        .with_serial("Q2MT-0001-0001")
        .with_network_id(network_id)
        .build()
    )

    builder = (
        HubBuilder()
        .with_organization("123456", "Synthetic Org")
        .add_network(network_id, "Legacy Data Hub", product_types=["sensor"])
    )
    sdk = builder.build_mock_api()
    sdk.organizations.getOrganizationDevices = AsyncMock(return_value=[device])

    entry = MockConfigEntry(
        domain=DOMAIN,
        title="Synthetic Org",
        data={
            CONF_API_KEY: _SYNTHETIC_API_KEY,
            CONF_BASE_URL: DEFAULT_BASE_URL,
            CONF_ORGANIZATION_ID: "123456",
            CONF_SCAN_INTERVAL: 180,
        },
        options={},
        version=MerakiDashboardConfigFlow.VERSION,
        minor_version=MerakiDashboardConfigFlow.MINOR_VERSION,
    )
    entry.add_to_hass(hass)

    try:
        with patch("meraki.aio.AsyncDashboardAPI", return_value=_async_api_context(sdk)):
            assert await hass.config_entries.async_setup(entry.entry_id)
            await hass.async_block_till_done()

        coordinator = hass.data[DOMAIN][entry.entry_id]["coordinators"][hub_id]
        assert coordinator.scan_interval == 180
        assert coordinator.update_interval == timedelta(seconds=180)
        assert await _get_hub_scan_interval_default(hass, entry.entry_id, hub_id) == 180
    finally:
        if entry.state is ConfigEntryState.LOADED:
            await hass.config_entries.async_unload(entry.entry_id)


@pytest.mark.usefixtures("enable_custom_integrations")
async def test_setup_scan_interval_omitted_and_no_device_setup_uses_mt_default(
    hass: HomeAssistant,
) -> None:
    """Omitted scan_interval and no-device setup fall back to the MT default."""
    network_a = "N_111111111"
    network_b = "N_222222222"
    hub_a = f"{network_a}_{SENSOR_TYPE_MT}"
    hub_b = f"{network_b}_{SENSOR_TYPE_MT}"
    devices = [
        MerakiDeviceBuilder()
        .as_mt_device()
        .with_serial("Q2MT-0001-0001")
        .with_network_id(network_a)
        .build(),
        MerakiDeviceBuilder()
        .as_mt_device()
        .with_serial("Q2MT-0002-0002")
        .with_network_id(network_b)
        .build(),
    ]

    builder = (
        HubBuilder()
        .with_organization("123456", "Synthetic Org")
        .add_network(network_a, "Hub A", product_types=["sensor"])
        .add_network(network_b, "Hub B", product_types=["sensor"])
    )
    sdk = builder.build_mock_api()
    sdk.organizations.getOrganizationDevices = AsyncMock(return_value=devices)

    entry = MockConfigEntry(
        domain=DOMAIN,
        title="Synthetic Org",
        data={
            CONF_API_KEY: _SYNTHETIC_API_KEY,
            CONF_BASE_URL: DEFAULT_BASE_URL,
            CONF_ORGANIZATION_ID: "123456",
        },
        options={
            CONF_HUB_SCAN_INTERVALS: {hub_a: 120},
        },
        version=MerakiDashboardConfigFlow.VERSION,
        minor_version=MerakiDashboardConfigFlow.MINOR_VERSION,
    )
    entry.add_to_hass(hass)

    expected_mt_default = 30
    try:
        with patch("meraki.aio.AsyncDashboardAPI", return_value=_async_api_context(sdk)):
            assert await hass.config_entries.async_setup(entry.entry_id)
            await hass.async_block_till_done()

        coordinators = hass.data[DOMAIN][entry.entry_id]["coordinators"]
        assert coordinators[hub_a].scan_interval == 120
        assert coordinators[hub_a].update_interval == timedelta(seconds=120)
        assert coordinators[hub_b].scan_interval == expected_mt_default
        assert coordinators[hub_b].update_interval == timedelta(seconds=expected_mt_default)
        assert await _get_hub_scan_interval_default(hass, entry.entry_id, hub_b) == (
            expected_mt_default
        )
    finally:
        if entry.state is ConfigEntryState.LOADED:
            await hass.config_entries.async_unload(entry.entry_id)

    # Setup when no devices are returned should also use the MT default rather than 300s.
    empty_sdk = builder.build_mock_api()
    empty_sdk.organizations.getOrganizationDevices = AsyncMock(return_value=[])
    no_device_entry_id: str | None = None
    try:
        with patch("meraki.aio.AsyncDashboardAPI", return_value=_async_api_context(empty_sdk)):
            result = await hass.config_entries.flow.async_init(
                DOMAIN, context={"source": config_entries.SOURCE_USER}
            )
            result = await hass.config_entries.flow.async_configure(
                result["flow_id"],
                {
                    CONF_API_KEY: _SYNTHETIC_API_KEY,
                    CONF_BASE_URL: DEFAULT_BASE_URL,
                },
            )
            result = await hass.config_entries.flow.async_configure(
                result["flow_id"],
                {
                    CONF_ORGANIZATION_ID: "123456",
                    CONF_NAME: "Empty Org",
                },
            )
            await hass.async_block_till_done()

        assert result["type"] is FlowResultType.CREATE_ENTRY
        created_entry = result["result"]
        assert created_entry is not None
        no_device_entry_id = created_entry.entry_id
        assert created_entry.options[CONF_SCAN_INTERVAL] == expected_mt_default
    finally:
        if no_device_entry_id is not None:
            await hass.config_entries.async_unload(no_device_entry_id)
