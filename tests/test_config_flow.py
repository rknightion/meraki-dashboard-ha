"""Test the Meraki Dashboard config flow."""

import json
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from homeassistant import config_entries
from homeassistant.const import CONF_NAME
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.helpers.selector import TextSelectorType
from pytest_homeassistant.common import MockConfigEntry

from custom_components.meraki_dashboard.config_flow import (
    MerakiDashboardConfigFlow,
)
from custom_components.meraki_dashboard.const import (
    CONF_API_KEY,
    CONF_AUTO_DISCOVERY,
    CONF_BASE_URL,
    CONF_DISCOVERY_INTERVAL,
    CONF_EXTENDED_CACHE_TTL,
    CONF_MT_REFRESH_ENABLED,
    CONF_ORGANIZATION_ID,
    CONF_SCAN_INTERVAL,
    DEFAULT_BASE_URL,
    DEFAULT_DISCOVERY_INTERVAL,
    DEFAULT_SCAN_INTERVAL,
    DOMAIN,
)
from tests.fixtures.meraki_api import (
    MOCK_DEVICES_DATA,
    MOCK_NETWORKS_DATA,
    MOCK_ORGANIZATION_DATA,
)


def _async_api_context(api_instance: MagicMock) -> AsyncMock:
    """Create AsyncDashboardAPI context manager mock."""
    async_api_mock = AsyncMock()
    async_api_mock.__aenter__.return_value = api_instance
    async_api_mock.__aexit__.return_value = None
    return async_api_mock


@pytest.fixture(name="mock_dashboard_api")
def mock_dashboard_api():
    """Mock the Meraki Dashboard API."""
    api_mock = MagicMock()

    # Mock organizations
    api_mock.organizations.getOrganizations = AsyncMock(return_value=MOCK_ORGANIZATION_DATA)
    api_mock.organizations.getOrganization = AsyncMock(return_value=MOCK_ORGANIZATION_DATA[0])
    api_mock.organizations.getOrganizationNetworks = AsyncMock(return_value=MOCK_NETWORKS_DATA)

    async def get_org_devices(_org_id, network_ids=None, **_kwargs):
        network_ids = network_ids or _kwargs.get("networkIds") or []
        devices: list[dict] = []
        for network_id in network_ids:
            devices.extend(MOCK_DEVICES_DATA.get(network_id, []))
        return devices

    api_mock.organizations.getOrganizationDevices = AsyncMock(side_effect=get_org_devices)

    return api_mock


@pytest.fixture(name="mock_config_flow")
def mock_config_flow(hass):
    """Create a config flow instance for testing."""
    flow = MerakiDashboardConfigFlow()
    flow.hass = hass
    flow.context = {}
    return flow


class TestMerakiDashboardConfigFlow:
    """Test the config flow."""

    async def test_user_flow_success(
        self, hass: HomeAssistant, mock_config_flow, mock_dashboard_api
    ):
        """Test successful user flow."""

        with patch(
            "custom_components.meraki_dashboard.config_flow.meraki.aio.AsyncDashboardAPI",
            return_value=_async_api_context(mock_dashboard_api),
        ):
            # Test initial step
            result = await mock_config_flow.async_step_user()

            assert result["type"] == FlowResultType.FORM
            assert result["step_id"] == "user"
            assert result.get("errors") == {} or result.get("errors") is None

            # Submit API key
            result = await mock_config_flow.async_step_user(
                {
                    CONF_API_KEY: "a1b2c3d4e5f6789012345678901234567890abcd",
                    CONF_BASE_URL: DEFAULT_BASE_URL,
                }
            )

            assert result["type"] == FlowResultType.FORM
            assert result["step_id"] == "organization"

    async def test_malformed_key_guidance(self, mock_config_flow):
        """Reject a malformed key locally with the format guidance."""
        with patch(
            "custom_components.meraki_dashboard.config_flow.meraki.aio.AsyncDashboardAPI"
        ) as api:
            result = await mock_config_flow.async_step_user({CONF_API_KEY: "1" * 39})
        assert result["step_id"] == "user"
        assert result["errors"] == {"base": "invalid_format"}
        api.assert_not_called()

    async def test_user_flow_invalid_auth(self, hass: HomeAssistant, mock_config_flow):
        """Test user flow with invalid authentication."""

        # Mock API to raise authentication error
        from meraki.exceptions import APIError

        # Create a custom APIError that behaves correctly
        class MockAPIError(APIError):
            def __init__(self, status):
                self.status = status
                self.response = None
                # Don't call super().__init__ as it needs specific parameters

        api_instance = MagicMock()
        api_instance.organizations.getOrganizations = AsyncMock(side_effect=MockAPIError(401))

        with patch(
            "custom_components.meraki_dashboard.config_flow.meraki.aio.AsyncDashboardAPI",
            return_value=_async_api_context(api_instance),
        ):
            result = await mock_config_flow.async_step_user(
                {
                    CONF_API_KEY: "9999999999999999999999999999999999999999",
                    CONF_BASE_URL: DEFAULT_BASE_URL,
                }
            )

            assert result["type"] == FlowResultType.FORM
            assert result["step_id"] == "user"
            assert result["errors"] == {"base": "invalid_auth"}

    async def test_user_flow_no_organizations(
        self, hass: HomeAssistant, mock_config_flow, mock_dashboard_api
    ):
        """Test user flow when no organizations are found."""

        # Mock API to return empty organizations list
        mock_dashboard_api.organizations.getOrganizations.return_value = []

        with patch(
            "custom_components.meraki_dashboard.config_flow.meraki.aio.AsyncDashboardAPI",
            return_value=_async_api_context(mock_dashboard_api),
        ):
            result = await mock_config_flow.async_step_user(
                {
                    CONF_API_KEY: "a1b2c3d4e5f6789012345678901234567890abcd",
                    CONF_BASE_URL: DEFAULT_BASE_URL,
                }
            )

            assert result["type"] == FlowResultType.FORM
            assert result["step_id"] == "user"
            assert result["errors"] == {"base": "no_organizations"}

    async def test_organization_flow_success(
        self, hass: HomeAssistant, mock_config_flow, mock_dashboard_api
    ):
        """Test successful organization selection flow."""

        # Set up flow state
        mock_config_flow._organizations = MOCK_ORGANIZATION_DATA
        mock_config_flow._api_key = "a1b2c3d4e5f6789012345678901234567890abcd"
        mock_config_flow._base_url = DEFAULT_BASE_URL

        # Mock the async_set_unique_id and _abort_if_unique_id_configured
        mock_config_flow.async_set_unique_id = AsyncMock()
        mock_config_flow._abort_if_unique_id_configured = MagicMock()

        with patch(
            "custom_components.meraki_dashboard.config_flow.meraki.aio.AsyncDashboardAPI",
            return_value=_async_api_context(mock_dashboard_api),
        ):
            result = await mock_config_flow.async_step_organization(
                {
                    CONF_ORGANIZATION_ID: MOCK_ORGANIZATION_DATA[0]["id"],
                    CONF_NAME: MOCK_ORGANIZATION_DATA[0]["name"],
                }
            )

            # The actual flow goes to device_selection and then creates entry
            assert result["type"] in [FlowResultType.FORM, FlowResultType.CREATE_ENTRY]

    async def test_organization_flow_no_devices(
        self, hass: HomeAssistant, mock_config_flow, mock_dashboard_api
    ):
        """Test organization flow when no devices are found."""

        # Mock API to return empty devices
        mock_dashboard_api.organizations.getOrganizationDevices.return_value = []
        mock_dashboard_api.organizations.getOrganizationNetworks.return_value = []

        # Set up flow state
        mock_config_flow._organizations = MOCK_ORGANIZATION_DATA
        mock_config_flow._api_key = "a1b2c3d4e5f6789012345678901234567890abcd"
        mock_config_flow._base_url = DEFAULT_BASE_URL

        # Mock the async_set_unique_id and _abort_if_unique_id_configured
        mock_config_flow.async_set_unique_id = AsyncMock()
        mock_config_flow._abort_if_unique_id_configured = MagicMock()

        with patch(
            "custom_components.meraki_dashboard.config_flow.meraki.aio.AsyncDashboardAPI",
            return_value=_async_api_context(mock_dashboard_api),
        ):
            result = await mock_config_flow.async_step_organization(
                {
                    CONF_ORGANIZATION_ID: MOCK_ORGANIZATION_DATA[0]["id"],
                    CONF_NAME: MOCK_ORGANIZATION_DATA[0]["name"],
                }
            )

            # Should still proceed to create entry even with no devices
            assert result["type"] in [FlowResultType.FORM, FlowResultType.CREATE_ENTRY]

    async def test_device_selection_flow(
        self, hass: HomeAssistant, mock_config_flow, mock_dashboard_api
    ):
        """Test device selection flow."""

        # Set up flow state
        mock_config_flow._organization_id = MOCK_ORGANIZATION_DATA[0]["id"]
        mock_config_flow._api_key = "a1b2c3d4e5f6789012345678901234567890abcd"
        mock_config_flow._api = mock_dashboard_api
        mock_config_flow._devices = []

        # Mock async_set_unique_id to avoid mappingproxy error
        mock_config_flow.async_set_unique_id = AsyncMock()
        mock_config_flow._abort_if_unique_id_configured = MagicMock()

        result = await mock_config_flow.async_step_device_selection(
            {
                CONF_SCAN_INTERVAL: DEFAULT_SCAN_INTERVAL // 60,  # Convert to minutes
                CONF_AUTO_DISCOVERY: True,
                CONF_DISCOVERY_INTERVAL: DEFAULT_DISCOVERY_INTERVAL // 60,  # Convert to minutes
            }
        )

        assert result["type"] == FlowResultType.CREATE_ENTRY

    async def test_reauth_flow_success(
        self,
        hass: HomeAssistant,
        mock_config_flow,
        mock_dashboard_api,
        mock_config_entry,
    ):
        """Test successful reauth flow."""

        # Set up reauth context
        mock_config_flow.context = {
            "source": config_entries.SOURCE_REAUTH,
            "entry_id": mock_config_entry.entry_id,
            "unique_id": "test_org_123",
        }
        mock_config_flow.hass = hass
        hass.config_entries._entries[mock_config_entry.entry_id] = mock_config_entry

        result = await mock_config_flow.async_step_reauth()

        assert result["type"] == FlowResultType.FORM
        assert result["step_id"] == "reauth"

    async def test_reauth_flow_invalid_auth(
        self, hass: HomeAssistant, mock_config_flow, mock_config_entry
    ):
        """Test reauth flow with invalid authentication."""

        # Set up reauth context
        mock_config_flow.context = {
            "source": config_entries.SOURCE_REAUTH,
            "entry_id": mock_config_entry.entry_id,
            "unique_id": "test_org_123",
        }
        mock_config_flow.hass = hass
        hass.config_entries._entries[mock_config_entry.entry_id] = mock_config_entry

        from meraki.exceptions import APIError

        # Create a custom APIError that behaves correctly
        class MockAPIError(APIError):
            def __init__(self, status):
                self.status = status
                self.response = None
                # Don't call super().__init__ as it needs specific parameters

        api_instance = MagicMock()
        api_instance.organizations.getOrganization = AsyncMock(side_effect=MockAPIError(401))

        with patch(
            "custom_components.meraki_dashboard.config_flow.meraki.aio.AsyncDashboardAPI",
            return_value=_async_api_context(api_instance),
        ):
            result = await mock_config_flow.async_step_reauth(
                {CONF_API_KEY: "9999999999999999999999999999999999999999"}
            )

            assert result["type"] == FlowResultType.FORM
            assert result["step_id"] == "reauth"
            assert result["errors"] == {"api_key": "invalid_auth"}

    @pytest.mark.parametrize("status", [403, 404])
    async def test_reauth_flow_forbidden(
        self, hass: HomeAssistant, mock_config_flow, mock_config_entry, status: int
    ):
        """Show a permissions error when the key cannot access the organisation."""

        # Set up reauth context
        mock_config_flow.context = {
            "source": config_entries.SOURCE_REAUTH,
            "entry_id": mock_config_entry.entry_id,
            "unique_id": "test_org_123",
        }
        mock_config_flow.hass = hass
        hass.config_entries._entries[mock_config_entry.entry_id] = mock_config_entry

        from meraki.exceptions import APIError

        # Create a custom APIError that behaves correctly
        class MockAPIError(APIError):
            def __init__(self, status):
                self.status = status
                self.response = None
                # Don't call super().__init__ as it needs specific parameters

        api_instance = MagicMock()
        api_instance.organizations.getOrganization = AsyncMock(side_effect=MockAPIError(status))

        with patch(
            "custom_components.meraki_dashboard.config_flow.meraki.aio.AsyncDashboardAPI",
            return_value=_async_api_context(api_instance),
        ):
            result = await mock_config_flow.async_step_reauth(
                {CONF_API_KEY: "8888888888888888888888888888888888888888"}
            )

            assert result["type"] == FlowResultType.FORM
            assert result["step_id"] == "reauth"
            assert result["errors"] == {CONF_API_KEY: "no_access"}

    async def test_options_flow_init(self, hass: HomeAssistant, mock_config_entry):
        """Test options flow initialization without deprecated constructor."""

        from custom_components.meraki_dashboard.config_flow import (
            MerakiDashboardOptionsFlow,
        )

        # Test that MerakiDashboardOptionsFlow can be instantiated without parameters
        # This verifies that we fixed the deprecation warning about setting config_entry
        options_flow = MerakiDashboardOptionsFlow()

        # Verify it's the correct type
        assert isinstance(options_flow, config_entries.OptionsFlow)

        # Verify that async_get_options_flow works without passing config_entry
        from custom_components.meraki_dashboard.config_flow import (
            MerakiDashboardConfigFlow,
        )

        flow_handler = MerakiDashboardConfigFlow.async_get_options_flow(mock_config_entry)

        # Should return an instance of MerakiDashboardOptionsFlow without needing config_entry in constructor
        assert isinstance(flow_handler, MerakiDashboardOptionsFlow)

    async def test_unique_id_handling(
        self, hass: HomeAssistant, mock_config_flow, mock_dashboard_api
    ):
        """Test unique ID handling in config flow."""

        # Set up flow state
        mock_config_flow._organization_id = MOCK_ORGANIZATION_DATA[0]["id"]
        mock_config_flow._api_key = "a1b2c3d4e5f6789012345678901234567890abcd"
        mock_config_flow._api = mock_dashboard_api
        mock_config_flow._devices = []

        # Mock methods to avoid errors
        mock_config_flow.async_set_unique_id = AsyncMock()
        mock_config_flow._abort_if_unique_id_configured = MagicMock()

        result = await mock_config_flow.async_step_device_selection(
            {
                CONF_SCAN_INTERVAL: DEFAULT_SCAN_INTERVAL // 60,  # Convert to minutes
                CONF_AUTO_DISCOVERY: True,
                CONF_DISCOVERY_INTERVAL: DEFAULT_DISCOVERY_INTERVAL // 60,  # Convert to minutes
            }
        )

        # Verify unique ID was set
        mock_config_flow.async_set_unique_id.assert_called_once_with(
            MOCK_ORGANIZATION_DATA[0]["id"]
        )
        assert result["type"] == FlowResultType.CREATE_ENTRY


@pytest.mark.parametrize("locale", ["strings.json", "en", "de", "es", "fr"])
def test_flow_validation_messages_are_translated(locale):
    """Resolve setup, reauth and options validation messages in every catalogue."""
    integration = Path(__file__).parents[1] / "custom_components" / "meraki_dashboard"
    path = (
        integration / locale
        if locale == "strings.json"
        else (integration / "translations" / f"{locale}.json")
    )
    messages = json.loads(path.read_text(encoding="utf-8"))
    for flow, kind, names in (
        ("config", "error", {"no_organizations", "invalid_format", "no_access"}),
        ("config", "abort", {"invalid_org_id", "invalid_device_serial", "invalid_configuration"}),
        ("options", "abort", {"invalid_configuration"}),
    ):
        assert names <= messages[flow][kind].keys()


async def test_setup_and_reauth_mask_api_key(hass, mock_config_flow, mock_config_entry):
    """Do not expose the credential while users enter it."""
    setup = await mock_config_flow.async_step_user()
    mock_config_flow.context = {
        "source": config_entries.SOURCE_REAUTH,
        "entry_id": mock_config_entry.entry_id,
    }
    hass.config_entries._entries[mock_config_entry.entry_id] = mock_config_entry
    reauth = await mock_config_flow.async_step_reauth()

    for result in (setup, reauth):
        field = result["data_schema"].schema[CONF_API_KEY]
        assert getattr(field, "config", {}).get("type") == TextSelectorType.PASSWORD


async def test_device_selection_interval_selectors_use_minute_units(hass, mock_config_flow):
    """Expose minute units on setup scan and discovery interval selectors."""
    mock_config_flow._available_devices = []

    result = await mock_config_flow.async_step_device_selection()

    assert result["type"] == FlowResultType.FORM
    assert result["step_id"] == "device_selection"
    schema = result["data_schema"].schema
    for key in (CONF_SCAN_INTERVAL, CONF_DISCOVERY_INTERVAL):
        assert getattr(schema[key], "config", {}).get("unit_of_measurement") == "minutes"


async def test_reauth_form_passes_organization_name_placeholder(
    hass, mock_config_flow, mock_config_entry
):
    """Pass the entry title as organization_name to the reauth form."""
    mock_config_flow.context = {
        "source": config_entries.SOURCE_REAUTH,
        "entry_id": mock_config_entry.entry_id,
    }
    hass.config_entries._entries[mock_config_entry.entry_id] = mock_config_entry

    result = await mock_config_flow.async_step_reauth()

    assert result["type"] == FlowResultType.FORM
    assert result["step_id"] == "reauth"
    assert result["description_placeholders"]["organization_name"] == mock_config_entry.title


@pytest.mark.usefixtures("enable_custom_integrations")
class TestConfigFlowEdgeCases:
    """Test config flow edge cases."""

    async def test_user_flow_cannot_connect(self, hass: HomeAssistant, mock_config_flow):
        """Test user flow when cannot connect to API."""

        with patch(
            "custom_components.meraki_dashboard.config_flow.meraki.aio.AsyncDashboardAPI"
        ) as mock_api:
            # Mock connection error - the actual flow catches all exceptions and returns 'unknown'
            mock_api.side_effect = ConnectionError("Cannot connect")

            result = await mock_config_flow.async_step_user(
                {
                    CONF_API_KEY: "a1b2c3d4e5f6789012345678901234567890abcd",
                    CONF_BASE_URL: DEFAULT_BASE_URL,
                }
            )

            assert result["type"] == FlowResultType.FORM
            assert result["step_id"] == "user"
            assert result["errors"] == {"base": "unknown"}

    async def test_options_flow_update_api_key_keeps_edits(self, hass: HomeAssistant):
        """Test updating API key through options flow."""
        # Create mock config entry
        config_entry = MockConfigEntry(
            domain=DOMAIN,
            title="Test Organization",
            data={
                CONF_API_KEY: "old_api_key",
                CONF_ORGANIZATION_ID: "123456789",
                CONF_BASE_URL: DEFAULT_BASE_URL,
            },
            options={},
            entry_id="test_entry_id",
        )
        config_entry.add_to_hass(hass)

        # Use framework to initialize options flow
        with patch(
            "custom_components.meraki_dashboard.config_flow.MerakiDashboardOptionsFlow._get_available_hubs",
            return_value={},
        ):
            # Step 1: Initialize options flow
            result = await hass.config_entries.options.async_init(config_entry.entry_id)
            assert result["type"] == FlowResultType.FORM
            assert result["step_id"] == "init"

            # Step 2: Choose to update API key
            result = await hass.config_entries.options.async_configure(
                result["flow_id"],
                user_input={
                    "update_api_key": True,
                    CONF_MT_REFRESH_ENABLED: False,
                    CONF_EXTENDED_CACHE_TTL: 45,
                },
            )

            assert result["type"] == FlowResultType.FORM
            assert result["step_id"] == "api_key"
            key_form = result["data_schema"]

            # Step 3: Provide new API key
            with patch(
                "custom_components.meraki_dashboard.config_flow.meraki.aio.AsyncDashboardAPI"
            ) as mock_api:
                # Mock successful API test
                mock_instance = MagicMock()
                mock_instance.organizations.getOrganizations = AsyncMock(
                    return_value=MOCK_ORGANIZATION_DATA
                )
                mock_instance.organizations.getOrganization = AsyncMock(
                    return_value={"id": config_entry.data[CONF_ORGANIZATION_ID]}
                )
                mock_api.return_value = _async_api_context(mock_instance)

                with patch(
                    "homeassistant.config_entries.ConfigEntries.async_reload"
                ) as mock_reload:
                    result = await hass.config_entries.options.async_configure(
                        result["flow_id"],
                        user_input={
                            CONF_API_KEY: "1" * 40,
                        },
                    )

                    assert result["type"] == FlowResultType.ABORT
                    assert result["reason"] == "api_key_updated"

                    # Verify reload was called
                    mock_reload.assert_called_once()

                assert config_entry.data[CONF_API_KEY] == "1" * 40
                assert config_entry.options.get(CONF_MT_REFRESH_ENABLED) is False
                assert config_entry.options[CONF_EXTENDED_CACHE_TTL] == 45 * 60
                assert key_form.schema[CONF_API_KEY].config["type"] == TextSelectorType.PASSWORD

    @pytest.mark.parametrize(
        ("status", "error"), [(401, "invalid_auth"), (403, "invalid_permissions")]
    )
    async def test_options_flow_rejects_key_without_org_access(
        self, hass: HomeAssistant, status: int, error: str
    ):
        """Reject invalid keys and keys limited to another organisation."""
        # Create mock config entry
        config_entry = MockConfigEntry(
            domain=DOMAIN,
            title="Test Organization",
            data={
                CONF_API_KEY: "old_api_key",
                CONF_ORGANIZATION_ID: "123456789",
                CONF_BASE_URL: DEFAULT_BASE_URL,
            },
            options={},
            entry_id="test_entry_id",
        )
        config_entry.add_to_hass(hass)

        # Create a custom exception that acts like APIError
        class TestAPIError(Exception):
            def __init__(self):
                super().__init__("Access rejected")
                self.status = status

        # Use framework to initialize options flow
        with patch(
            "custom_components.meraki_dashboard.config_flow.MerakiDashboardOptionsFlow._get_available_hubs",
            return_value={},
        ):
            # Step 1: Initialize options flow
            result = await hass.config_entries.options.async_init(config_entry.entry_id)
            assert result["type"] == FlowResultType.FORM
            assert result["step_id"] == "init"

            # Step 2: Choose to update API key
            result = await hass.config_entries.options.async_configure(
                result["flow_id"],
                user_input={
                    "update_api_key": True,
                },
            )

            assert result["type"] == FlowResultType.FORM
            assert result["step_id"] == "api_key"

            mock_instance = MagicMock()
            mock_instance.organizations.getOrganizations = AsyncMock(
                return_value=MOCK_ORGANIZATION_DATA,
                side_effect=TestAPIError() if status == 401 else None,
            )
            mock_instance.organizations.getOrganization = AsyncMock(side_effect=TestAPIError())
            with (
                patch(
                    "custom_components.meraki_dashboard.config_flow.meraki.aio.AsyncDashboardAPI",
                    return_value=_async_api_context(mock_instance),
                ),
                patch("homeassistant.config_entries.ConfigEntries.async_reload") as reload_entry,
            ):
                result = await hass.config_entries.options.async_configure(
                    result["flow_id"], user_input={CONF_API_KEY: "2" * 40}
                )

            assert result["type"] == FlowResultType.FORM
            assert result["step_id"] == "api_key"
            assert result["errors"] == {"base": error}
            assert config_entry.data[CONF_API_KEY] == "old_api_key"
            assert not config_entry.options
            reload_entry.assert_not_called()

    async def test_invalid_base_url(self, hass: HomeAssistant, mock_config_flow):
        """Test user flow with invalid base URL."""

        result = await mock_config_flow.async_step_user(
            {
                CONF_API_KEY: "a1b2c3d4e5f6789012345678901234567890abcd",
                CONF_BASE_URL: "invalid_url",
            }
        )

        assert result["type"] == FlowResultType.FORM
        assert result["step_id"] == "user"
        # Should handle gracefully, might show connection error

    async def test_empty_organization_selection(
        self, hass: HomeAssistant, mock_config_flow, mock_dashboard_api
    ):
        """Test organization flow with empty selection."""

        # Set up flow state
        mock_config_flow._organizations = MOCK_ORGANIZATION_DATA

        # Try to submit without organization selection - this will raise KeyError in actual implementation
        with pytest.raises(KeyError):
            await mock_config_flow.async_step_organization({})

    @pytest.mark.parametrize("error", ["invalid_format", "no_organizations"])
    async def test_regional_setup_retry(self, hass, mock_dashboard_api, error):
        """Retry with the displayed region after either local or Dashboard failure."""
        region = "https://api.meraki.ca/api/v1"
        flow = hass.config_entries.flow
        if error == "no_organizations":
            mock_dashboard_api.organizations.getOrganizations.side_effect = [
                [],
                MOCK_ORGANIZATION_DATA,
            ]
        with patch(
            "custom_components.meraki_dashboard.config_flow.meraki.aio.AsyncDashboardAPI",
            return_value=_async_api_context(mock_dashboard_api),
        ) as api:
            result = await flow.async_init(DOMAIN, context={"source": config_entries.SOURCE_USER})
            result = await flow.async_configure(
                result["flow_id"],
                {
                    CONF_API_KEY: "1" * (39 if error == "invalid_format" else 40),
                    CONF_BASE_URL: region,
                },
            )
            assert result["errors"] == {"base": error}
            retry = result["data_schema"]({CONF_API_KEY: "2" * 40})
            assert retry[CONF_BASE_URL] == region
            result = await flow.async_configure(result["flow_id"], retry)
            assert result["step_id"] == "organization"
            assert api.call_args.kwargs["base_url"] == region

    @pytest.mark.parametrize("existing_entry", [True, False], ids=["early", "late"])
    async def test_duplicate_organisation(self, hass, mock_dashboard_api, existing_entry):
        """Abort before discovery, or on submission if the entry was added later."""
        org_id = MOCK_ORGANIZATION_DATA[0]["id"]
        entry = MockConfigEntry(
            domain=DOMAIN, unique_id=org_id, data={CONF_ORGANIZATION_ID: org_id}
        )
        if existing_entry:
            entry.add_to_hass(hass)

        flow = hass.config_entries.flow
        with patch(
            "custom_components.meraki_dashboard.config_flow.meraki.aio.AsyncDashboardAPI",
            return_value=_async_api_context(mock_dashboard_api),
        ):
            result = await flow.async_init(DOMAIN, context={"source": config_entries.SOURCE_USER})
            result = await flow.async_configure(result["flow_id"], {CONF_API_KEY: "1" * 40})
            assert result["step_id"] == "organization"
            result = await flow.async_configure(result["flow_id"], {CONF_ORGANIZATION_ID: org_id})

            if not existing_entry:
                assert result["step_id"] == "device_selection"
                entry.add_to_hass(hass)
                result = await flow.async_configure(result["flow_id"], {})

        assert result["type"] == FlowResultType.ABORT, result.get("step_id")
        assert result["reason"] == "already_configured"
        if existing_entry:
            mock_dashboard_api.organizations.getOrganizationNetworks.assert_not_called()
            mock_dashboard_api.organizations.getOrganizationDevices.assert_not_called()
