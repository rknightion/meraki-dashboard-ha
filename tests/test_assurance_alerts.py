"""Exercise the Assurance SDK endpoints through Home Assistant sensor states."""

import json
from datetime import UTC, datetime, timedelta
from pathlib import Path
from unittest.mock import AsyncMock, patch

import pytest
from freezegun import freeze_time
from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import STATE_UNAVAILABLE
from homeassistant.core import HomeAssistant, State
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant.common import MockConfigEntry, async_fire_time_changed

from custom_components.meraki_dashboard.config_flow import MerakiDashboardConfigFlow
from custom_components.meraki_dashboard.const import (
    ATTR_ASSURANCE_RECENT_ALERTS,
    CONF_DYNAMIC_DATA_INTERVAL,
    DOMAIN,
    ORG_SENSOR_API_CALLS,
    ORG_SENSOR_ASSURANCE_ACTIVE,
    ORG_SENSOR_ASSURANCE_CONFIGURATION,
    ORG_SENSOR_ASSURANCE_CONNECTIVITY,
    ORG_SENSOR_ASSURANCE_CRITICAL,
    ORG_SENSOR_ASSURANCE_DEVICE_HEALTH,
    ORG_SENSOR_ASSURANCE_EXPERIENCE,
    ORG_SENSOR_ASSURANCE_INFORMATIONAL,
    ORG_SENSOR_ASSURANCE_INSIGHTS,
    ORG_SENSOR_ASSURANCE_OTHER,
    ORG_SENSOR_ASSURANCE_RESOLUTION_AGE,
    ORG_SENSOR_ASSURANCE_WARNING,
)
from custom_components.meraki_dashboard.exceptions import MerakiAuthenticationError

from .builders.assurance_alerts import (
    assurance_active_alert,
    assurance_alert_type,
    assurance_resolved_group,
)
from .builders.hub_builder import HubBuilder

_POLL_SECONDS = 450


@pytest.fixture
async def assurance_entry(hass: HomeAssistant, enable_custom_integrations: None):
    """Set up the real platforms with only the SDK client replaced."""
    builder = HubBuilder()
    config = builder.build_config_entry(hass)
    entry = MockConfigEntry(
        domain=DOMAIN,
        data=dict(config.data),
        options={**config.options, CONF_DYNAMIC_DATA_INTERVAL: _POLL_SECONDS},
        version=MerakiDashboardConfigFlow.VERSION,
        minor_version=MerakiDashboardConfigFlow.MINOR_VERSION,
    )
    entry.add_to_hass(hass)
    sdk = builder.build_mock_api()
    context = AsyncMock()
    context.__aenter__.return_value = sdk
    context.__aexit__.return_value = None

    async def setup() -> None:
        with patch("meraki.aio.AsyncDashboardAPI", return_value=context):
            assert await hass.config_entries.async_setup(entry.entry_id)
            await hass.async_block_till_done()

    yield entry, sdk.organizations, setup

    if entry.state is ConfigEntryState.LOADED:
        await hass.config_entries.async_unload(entry.entry_id)
        await hass.async_block_till_done()


def _state(hass: HomeAssistant, entry: MockConfigEntry, key: str) -> State:
    entity_id = er.async_get(hass).async_get_entity_id(
        "sensor", DOMAIN, f"{entry.entry_id}_org_{key}"
    )
    assert entity_id is not None, f"Missing organisation sensor for {key}"
    state = hass.states.get(entity_id)
    assert state is not None
    return state


async def test_active_counts_and_bounded_recent_alerts(
    hass: HomeAssistant, assurance_entry
) -> None:
    """Count all active rows, classify by taxonomy, and record only the newest sample."""
    entry, api, setup = assurance_entry
    api.getOrganizationAssuranceAlertsTaxonomyTypes.return_value = [
        assurance_alert_type("fixture_connectivity", "connectivity")
    ]
    newest = assurance_active_alert(
        "fixture_connectivity", "critical", "configuration", "2026-01-01T08:00:59Z"
    )
    older = [
        assurance_active_alert(
            "fixture_unknown", "warning", "unlisted", f"2026-01-01T08:00:{i:02}Z"
        )
        for i in range(20, -1, -1)
    ]
    api.getOrganizationAssuranceAlerts.return_value = {"items": [newest, *older, None]}

    await setup()

    expected = {
        ORG_SENSOR_ASSURANCE_ACTIVE: "22",
        ORG_SENSOR_ASSURANCE_CRITICAL: "1",
        ORG_SENSOR_ASSURANCE_WARNING: "21",
        ORG_SENSOR_ASSURANCE_INFORMATIONAL: "0",
        ORG_SENSOR_ASSURANCE_CONNECTIVITY: "1",
        ORG_SENSOR_ASSURANCE_CONFIGURATION: "0",
        ORG_SENSOR_ASSURANCE_DEVICE_HEALTH: "0",
        ORG_SENSOR_ASSURANCE_EXPERIENCE: "0",
        ORG_SENSOR_ASSURANCE_INSIGHTS: "0",
        ORG_SENSOR_ASSURANCE_OTHER: "21",
    }
    for key, value in expected.items():
        assert _state(hass, entry, key).state == value
    assert _state(hass, entry, ORG_SENSOR_API_CALLS).state != STATE_UNAVAILABLE
    recent = _state(hass, entry, ORG_SENSOR_ASSURANCE_ACTIVE).attributes[
        ATTR_ASSURANCE_RECENT_ALERTS
    ]
    assert len(recent) == 10
    assert recent[0] == {
        "type": "fixture_connectivity",
        "severity": "critical",
        "category": "connectivity",
        "started_at": "2026-01-01T08:00:59+00:00",
    }
    assert [sample["started_at"] for sample in recent[1:]] == [
        f"2026-01-01T08:00:{i:02}+00:00" for i in range(20, 11, -1)
    ]
    api.getOrganizationAssuranceAlertsTaxonomyTypes.assert_awaited_once()
    query = api.getOrganizationAssuranceAlerts.await_args.kwargs
    assert query["active"] is True
    assert query["dismissed"] is False
    assert 4 <= query["perPage"] <= 300  # The active-alert endpoint rejects larger pages.
    assert query["total_pages"] == "all"


@pytest.mark.parametrize("access_denied", [False, True])
async def test_resolution_expires_and_count_failure_is_not_zero(
    hass: HomeAssistant, assurance_entry, access_denied: bool
) -> None:
    """Use lastResolvedAt, exclude old/missing/future rows and publish refreshed states."""
    entry, api, setup = assurance_entry
    outside = assurance_resolved_group("2025-12-29T09:00:00Z")
    inside = assurance_resolved_group("2026-01-01T11:55:00Z")
    future = assurance_resolved_group("2027-01-01T11:55:00Z")
    api.getOrganizationAssuranceAlertsOverviewByType.return_value = {
        "items": [outside, inside, future, assurance_resolved_group(None)]
    }

    with freeze_time("2026-01-01T12:00:00Z", real_asyncio=True) as clock:
        await setup()
        timing = _state(hass, entry, ORG_SENSOR_ASSURANCE_RESOLUTION_AGE)
        assert float(timing.state) == 300
        assert _state(hass, entry, ORG_SENSOR_ASSURANCE_ACTIVE).state == "0"
        assert (
            api.getOrganizationAssuranceAlertsOverviewByType.await_args.kwargs["resolved"] is True
        )

        api.getOrganizationAssuranceAlertsOverviewByType.return_value = [
            outside,
            future,
            assurance_resolved_group("not a date"),
        ]
        if access_denied:
            api.getOrganizationAssuranceAlerts.side_effect = MerakiAuthenticationError(
                "test Assurance access denied"
            )
        else:
            api.getOrganizationAssuranceAlerts.return_value = {"errors": ["test error"]}
        step = timedelta(seconds=_POLL_SECONDS + 1)
        async_fire_time_changed(hass, datetime.now(UTC) + step)
        clock.tick(step)
        await hass.async_block_till_done()

        assert _state(hass, entry, ORG_SENSOR_ASSURANCE_RESOLUTION_AGE).state == STATE_UNAVAILABLE
        assert _state(hass, entry, ORG_SENSOR_ASSURANCE_ACTIVE).state == STATE_UNAVAILABLE
        api.getOrganizationAssuranceAlertsTaxonomyTypes.assert_awaited_once()

        assert await hass.config_entries.async_unload(entry.entry_id)
        api.getOrganizationAssuranceAlerts.reset_mock()
        async_fire_time_changed(hass, datetime.now(UTC) + step)
        clock.tick(step)
        await hass.async_block_till_done()
        api.getOrganizationAssuranceAlerts.assert_not_awaited()


@pytest.mark.parametrize("locale", ["en", "de", "es", "fr"])
def test_assurance_translation_keys(locale: str) -> None:
    """All new entity keys resolve to a translated sensor name."""
    translations = (
        Path(__file__).resolve().parents[1] / "custom_components" / DOMAIN / "translations"
    )
    names = json.loads((translations / f"{locale}.json").read_text(encoding="utf-8"))["entity"][
        "sensor"
    ]
    for key in (
        ORG_SENSOR_ASSURANCE_ACTIVE,
        ORG_SENSOR_ASSURANCE_CRITICAL,
        ORG_SENSOR_ASSURANCE_WARNING,
        ORG_SENSOR_ASSURANCE_INFORMATIONAL,
        ORG_SENSOR_ASSURANCE_CONFIGURATION,
        ORG_SENSOR_ASSURANCE_CONNECTIVITY,
        ORG_SENSOR_ASSURANCE_DEVICE_HEALTH,
        ORG_SENSOR_ASSURANCE_EXPERIENCE,
        ORG_SENSOR_ASSURANCE_INSIGHTS,
        ORG_SENSOR_ASSURANCE_OTHER,
        ORG_SENSOR_ASSURANCE_RESOLUTION_AGE,
    ):
        assert names[key]["name"].strip()
