"""Config flow for Meraki Dashboard integration."""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING, Any

import meraki.aio
from homeassistant import config_entries
from homeassistant.config_entries import ConfigFlowResult
from homeassistant.const import CONF_NAME
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import selector
from homeassistant.helpers.selector import Selector
from homeassistant.helpers.translation import async_get_translations
from meraki.exceptions import APIError, AsyncAPIError

from .config.schemas import (
    APIKeyConfig,
    BaseURLConfig,
    DeviceSerialConfig,
    MerakiConfigSchema,
    OrganizationIDConfig,
    resolve_hub_scan_interval,
)
from .const import (
    CONF_API_KEY,
    CONF_AUTO_DISCOVERY,
    CONF_BASE_URL,
    CONF_DISCOVERY_INTERVAL,
    CONF_DYNAMIC_DATA_INTERVAL,
    CONF_ENABLED_DEVICE_TYPES,
    CONF_EXTENDED_CACHE_TTL,
    CONF_HUB_AUTO_DISCOVERY,
    CONF_HUB_DISCOVERY_INTERVAL,
    CONF_HUB_DISCOVERY_INTERVALS,
    CONF_HUB_SCAN_INTERVAL,
    CONF_HUB_SCAN_INTERVALS,
    CONF_HUB_SELECTION,
    CONF_MT40_OUTLET_CONTROL,
    CONF_MT_REFRESH_ENABLED,
    CONF_MT_REFRESH_INTERVAL,
    CONF_ORGANIZATION_ID,
    CONF_SCAN_INTERVAL,
    CONF_SELECTED_DEVICES,
    CONF_SEMI_STATIC_DATA_INTERVAL,
    CONF_STANDARD_CACHE_TTL,
    CONF_STATIC_DATA_INTERVAL,
    DEFAULT_BASE_URL,
    DEFAULT_DISCOVERY_INTERVAL,
    DEFAULT_DISCOVERY_INTERVAL_MINUTES,
    DEFAULT_EXTENDED_CACHE_TTL,
    DEFAULT_NAME,
    DEFAULT_SCAN_INTERVAL,
    DEFAULT_SCAN_INTERVAL_MINUTES,
    DEFAULT_STANDARD_CACHE_TTL,
    DEVICE_TYPE_MIN_SCAN_INTERVALS,
    DEVICE_TYPE_SCAN_INTERVALS,
    DOMAIN,
    MIN_DISCOVERY_INTERVAL_MINUTES,
    MIN_SCAN_INTERVAL_MINUTES,
    MT_REFRESH_COMMAND_INTERVAL,
    MT_REFRESH_MAX_INTERVAL,
    MT_REFRESH_MIN_INTERVAL,
    REGIONAL_BASE_URLS,
    SENSOR_TYPE_MT,
    USER_AGENT,
)
from .exceptions import ConfigurationError
from .utils import sanitize_device_name
from .utils.device_info import determine_device_type, get_device_display_name

if TYPE_CHECKING:
    # The locked Home Assistant aliases voluptuous to probatio before loading integrations.
    import probatio as vol
else:
    # Older Home Assistant versions still supply voluptuous directly.
    import voluptuous as vol

_LOGGER = logging.getLogger(__name__)

MERAKI_API_ERRORS = (APIError, AsyncAPIError)
_API_KEY_SELECTOR = selector.TextSelector(
    selector.TextSelectorConfig(type=selector.TextSelectorType.PASSWORD)
)


def _extract_error_status(err: Exception) -> int | None:
    """Extract an HTTP status code from a Meraki SDK error."""
    status = (
        getattr(err, "status", None)
        or getattr(err, "status_code", None)
        or getattr(err, "statusCode", None)
    )
    if status is not None:
        return status

    response = getattr(err, "response", None)
    if response is not None:
        return getattr(response, "status", None) or getattr(response, "status_code", None)
    return None


# Sentinel value for finishing hub configuration
HUB_SELECTION_DONE = "__done__"

_DEFAULT_COMMON_TRANSLATIONS: dict[str, str] = {
    "device": "Device",
    "environmental_sensors": "Environmental Sensors",
    "hub_list_item": "• **{hub_name}** ({device_label}): {device_count} devices",
    "hub_select_option_label": "{hub_name} ({device_label}, {device_count} devices)",
    "hub_selection_done": "Finish (no more networks)",
    "hub_settings_explanation": (
        "**Network-Specific Settings:**\n\n"
        "You can configure each network's auto-discovery, update interval and discovery interval on the network "
        "selection screen. If you go to that screen, nothing is saved until you choose **Finish** and submit the form."
    ),
    "mt_environmental_sensors": "MT - Environmental Sensors",
    "no_networks_configured": (
        "No networks configured yet. Networks will appear here after initial setup."
    ),
    "unknown_device": "Unknown Device",
    "unknown_network": "Unknown Network",
}


async def _async_get_common_translations(hass: HomeAssistant | None) -> dict[str, str]:
    """Return localized common strings for the active Home Assistant language."""
    translations = dict(_DEFAULT_COMMON_TRANSLATIONS)
    if hass is None:
        return translations

    language = getattr(getattr(hass, "config", None), "language", None) or "en"
    try:
        raw_translations = await async_get_translations(
            hass,
            language,
            "common",
            integrations=[DOMAIN],
        )
    except Exception:  # noqa: BLE001 - Fall back to English defaults if translation loading fails.
        _LOGGER.debug("Could not load common translations for language %s", language)
        return translations

    prefix = f"component.{DOMAIN}.common."
    for key in _DEFAULT_COMMON_TRANSLATIONS:
        if translated := raw_translations.get(f"{prefix}{key}"):
            translations[key] = translated

    return translations


# Configure third-party logging for config flow (temporary, less verbose)
# Only show errors during setup to prevent spam
loggers_to_configure = [
    "meraki",
    "urllib3",
    "urllib3.connectionpool",
    "requests",
    "requests.packages.urllib3",
    "requests.packages.urllib3.connectionpool",
    "httpcore",
    "httpx",
]

for logger_name in loggers_to_configure:
    logger = logging.getLogger(logger_name)
    logger.setLevel(logging.ERROR)
    logger.propagate = False


class MerakiDashboardConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Meraki Dashboard.

    This class manages the configuration flow for setting up the integration,
    including API key validation, organization selection, and device selection.
    """

    VERSION = 3
    MINOR_VERSION = 0
    # Explicit class-level attribute for compatibility with older HA versions
    domain = DOMAIN

    def __init__(self) -> None:
        """Initialize the config flow."""
        super().__init__()
        self._api_key: str | None = None
        self._base_url: str = DEFAULT_BASE_URL
        self._organizations: list[dict[str, Any]] = []
        self._organization_id: str | None = None
        self._available_devices: list[dict[str, Any]] = []

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Handle the initial step - API key entry.

        This is the first step where users enter their Meraki API key.
        The key is validated by attempting to retrieve organizations.
        """
        errors = {}

        if user_input is not None:
            try:
                # Keep the validated region on the retry form even if the key is malformed.
                base_url = user_input.get(CONF_BASE_URL, self._base_url)
                BaseURLConfig(base_url)
                self._base_url = base_url
                APIKeyConfig(user_input[CONF_API_KEY])

                # Test the API key before a runtime hub exists.
                async with meraki.aio.AsyncDashboardAPI(  # noqa: TID251
                    user_input[CONF_API_KEY],
                    base_url=self._base_url,
                    caller=USER_AGENT,
                    log_file_prefix=None,  # Disable file logging
                    print_console=False,  # Disable console logging from SDK
                    output_log=False,  # Disable SDK output logging
                    suppress_logging=True,  # Suppress verbose SDK logging
                ) as dashboard:
                    self._organizations = await dashboard.organizations.getOrganizations()

                if not self._organizations:
                    errors["base"] = "no_organizations"
                else:
                    self._api_key = user_input[CONF_API_KEY]
                    return await self.async_step_organization()

            except ConfigurationError as err:
                errors["base"] = "invalid_format"
                _LOGGER.error("Configuration validation error: %s", err)
            except MERAKI_API_ERRORS as err:
                status = _extract_error_status(err)
                if status == 401:
                    errors["base"] = "invalid_auth"
                else:
                    errors["base"] = "cannot_connect"
                _LOGGER.error("Error connecting to Meraki Dashboard: %s", err)
            except Exception as err:  # pylint: disable=broad-except
                status = _extract_error_status(err)
                if status == 401:
                    _LOGGER.debug("Authentication failed during setup: %s", err)
                    errors["base"] = "invalid_auth"
                else:
                    _LOGGER.exception("Unexpected exception")
                    errors["base"] = "unknown"

        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_API_KEY): _API_KEY_SELECTOR,
                    vol.Optional(CONF_BASE_URL, default=self._base_url): selector.SelectSelector(
                        selector.SelectSelectorConfig(
                            options=[
                                selector.SelectOptionDict(value=url, label=region)
                                for region, url in REGIONAL_BASE_URLS.items()
                            ],
                            mode=selector.SelectSelectorMode.DROPDOWN,
                        )
                    ),
                }
            ),
            errors=errors,
        )

    async def async_step_organization(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle organization selection.

        After API key validation, users select which organization to monitor.
        The integration then attempts to discover available devices.
        """
        if user_input is not None:
            # Find the selected organization
            org_id = user_input[CONF_ORGANIZATION_ID]
            organization = next((org for org in self._organizations if org["id"] == org_id), None)

            if organization:
                # Validate organization ID format
                try:
                    OrganizationIDConfig(org_id)
                except ConfigurationError as err:
                    _LOGGER.error("Invalid organization ID format: %s", err)
                    return self.async_abort(reason="invalid_org_id")

                await self.async_set_unique_id(org_id)
                self._abort_if_unique_id_configured()
                self._organization_id = org_id

                # Discover available devices before a runtime hub exists.
                try:
                    async with meraki.aio.AsyncDashboardAPI(  # noqa: TID251
                        self._api_key,
                        base_url=self._base_url,
                        caller=USER_AGENT,
                        log_file_prefix=None,  # Disable file logging
                        print_console=False,  # Disable console logging from SDK
                        output_log=False,  # Disable SDK output logging
                        suppress_logging=True,  # Suppress verbose SDK logging
                    ) as dashboard:
                        # Get all networks for the organization
                        networks = await dashboard.organizations.getOrganizationNetworks(
                            org_id,
                            total_pages="all",
                        )

                        network_name_map = {
                            network["id"]: network.get("name", "Unknown")
                            for network in networks
                            if network.get("id")
                        }

                        # Get all devices across networks (paginated)
                        self._available_devices = []
                        if network_name_map:
                            devices = await dashboard.organizations.getOrganizationDevices(
                                org_id,
                                networkIds=list(network_name_map.keys()),
                                perPage=1000,
                                total_pages="all",
                            )
                        else:
                            devices = []

                        for device in devices:
                            device_type = determine_device_type(device)
                            # Only MT (environmental sensor) devices are supported
                            if device_type == SENSOR_TYPE_MT:
                                # Store network name for display
                                device["network_name"] = network_name_map.get(
                                    device.get("networkId"), "Unknown"
                                )
                                self._available_devices.append(device)

                    if self._available_devices:
                        # Store name for use in device selection step
                        self._name = user_input.get(CONF_NAME, organization["name"])
                        # Show device selection step
                        return await self.async_step_device_selection()

                except Exception:  # pylint: disable=broad-except
                    _LOGGER.exception("Failed to get devices, using auto-discovery")

                # Recheck before skipping device selection: an entry may have been added during discovery.
                self._abort_if_unique_id_configured()

                return self.async_create_entry(
                    title=user_input.get(CONF_NAME, organization["name"]),
                    data={
                        CONF_API_KEY: self._api_key,
                        CONF_BASE_URL: self._base_url,
                        CONF_ORGANIZATION_ID: org_id,
                    },
                    options={
                        CONF_SCAN_INTERVAL: DEVICE_TYPE_SCAN_INTERVALS.get(
                            SENSOR_TYPE_MT, DEFAULT_SCAN_INTERVAL
                        ),
                        CONF_AUTO_DISCOVERY: True,
                        CONF_DISCOVERY_INTERVAL: DEFAULT_DISCOVERY_INTERVAL,
                        CONF_SELECTED_DEVICES: [],
                        # Initialize empty hub-specific intervals (will be populated when hubs are created)
                        CONF_HUB_SCAN_INTERVALS: {},
                        CONF_HUB_DISCOVERY_INTERVALS: {},
                        CONF_HUB_AUTO_DISCOVERY: {},
                        CONF_ENABLED_DEVICE_TYPES: [SENSOR_TYPE_MT],
                        # MT refresh service defaults
                        CONF_MT_REFRESH_ENABLED: True,
                        CONF_MT_REFRESH_INTERVAL: MT_REFRESH_COMMAND_INTERVAL,
                    },
                )

        # Create organization selector
        org_selector = selector.SelectSelector(
            selector.SelectSelectorConfig(
                options=[
                    selector.SelectOptionDict(
                        value=org["id"],
                        label=org["name"],
                    )
                    for org in self._organizations
                ],
                mode=selector.SelectSelectorMode.DROPDOWN,
            )
        )

        return self.async_show_form(
            step_id="organization",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_ORGANIZATION_ID): org_selector,
                    vol.Optional(CONF_NAME): str,
                }
            ),
        )

    async def async_step_device_selection(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle device selection step.

        Users can select specific devices to monitor or leave empty to
        monitor all devices. Also configures update intervals and auto-discovery.
        """
        if user_input is not None:
            await self.async_set_unique_id(self._organization_id)
            self._abort_if_unique_id_configured()

            selected_devices = user_input.get(CONF_SELECTED_DEVICES, [])

            # Validate selected devices
            try:
                for serial in selected_devices:
                    DeviceSerialConfig(serial)
            except ConfigurationError as err:
                _LOGGER.error("Invalid device serial: %s", err)
                return self.async_abort(reason="invalid_device_serial")

            # Validate complete configuration before creating entry
            try:
                config_data = {
                    CONF_API_KEY: self._api_key,
                    CONF_BASE_URL: self._base_url,
                    CONF_ORGANIZATION_ID: self._organization_id,
                }
                config_options = {
                    CONF_SCAN_INTERVAL: int(
                        user_input.get(
                            CONF_SCAN_INTERVAL,
                            DEFAULT_SCAN_INTERVAL_MINUTES[SENSOR_TYPE_MT],
                        )
                        * 60  # Convert minutes to seconds (float → int)
                    ),
                    CONF_AUTO_DISCOVERY: user_input.get(CONF_AUTO_DISCOVERY, True),
                    CONF_DISCOVERY_INTERVAL: int(
                        user_input.get(CONF_DISCOVERY_INTERVAL, DEFAULT_DISCOVERY_INTERVAL_MINUTES)
                        * 60  # Convert minutes to seconds (float → int)
                    ),
                    CONF_SELECTED_DEVICES: selected_devices,
                    # Initialize empty hub-specific intervals (will be populated when hubs are created)
                    CONF_HUB_SCAN_INTERVALS: {},
                    CONF_HUB_DISCOVERY_INTERVALS: {},
                    CONF_HUB_AUTO_DISCOVERY: {},
                    CONF_ENABLED_DEVICE_TYPES: [SENSOR_TYPE_MT],
                    # MT refresh service defaults
                    CONF_MT_REFRESH_ENABLED: user_input.get(CONF_MT_REFRESH_ENABLED, True),
                    CONF_MT_REFRESH_INTERVAL: MT_REFRESH_COMMAND_INTERVAL,
                }

                # Validate the complete configuration
                MerakiConfigSchema.from_config_entry(config_data, config_options)
            except ConfigurationError as err:
                _LOGGER.error("Configuration validation failed: %s", err)
                return self.async_abort(reason="invalid_configuration")

            return self.async_create_entry(
                title=user_input.get(CONF_NAME, DEFAULT_NAME),
                data=config_data,
                options=config_options,
            )

        # Create device selector
        common = await _async_get_common_translations(self.hass)
        device_options = []
        for device in self._available_devices:
            device_name = sanitize_device_name(
                device.get("name") or f"{device.get('model', 'MT')} {device['serial'][-4:]}"
            )
            network_name = device.get("network_name") or common["unknown_network"]
            device_options.append(
                selector.SelectOptionDict(
                    value=device["serial"],
                    label=f"{device_name} ({network_name})",
                )
            )

        device_selector = selector.SelectSelector(
            selector.SelectSelectorConfig(
                options=device_options,
                mode=selector.SelectSelectorMode.DROPDOWN,
                multiple=True,
            )
        )

        return self.async_show_form(
            step_id="device_selection",
            data_schema=vol.Schema(
                {
                    vol.Optional(CONF_NAME, default=getattr(self, "_name", DEFAULT_NAME)): str,
                    vol.Optional(CONF_SELECTED_DEVICES): device_selector,
                    vol.Optional(
                        CONF_SCAN_INTERVAL,
                        default=DEFAULT_SCAN_INTERVAL_MINUTES[SENSOR_TYPE_MT],
                    ): selector.NumberSelector(
                        selector.NumberSelectorConfig(
                            min=MIN_SCAN_INTERVAL_MINUTES,
                            max=60,
                            step=0.5,
                            unit_of_measurement="minutes",
                            mode=selector.NumberSelectorMode.BOX,
                        )
                    ),
                    vol.Optional(
                        CONF_MT_REFRESH_ENABLED,
                        default=True,
                    ): selector.BooleanSelector(),
                    vol.Optional(CONF_AUTO_DISCOVERY, default=True): bool,
                    vol.Optional(
                        CONF_DISCOVERY_INTERVAL,
                        default=DEFAULT_DISCOVERY_INTERVAL_MINUTES,
                    ): selector.NumberSelector(
                        selector.NumberSelectorConfig(
                            min=MIN_DISCOVERY_INTERVAL_MINUTES,
                            max=1440,
                            step=1,
                            unit_of_measurement="minutes",
                            mode=selector.NumberSelectorMode.BOX,
                        )
                    ),
                }
            ),
            description_placeholders={
                "device_count": str(len(self._available_devices)),
            },
        )

    @staticmethod
    @callback
    def async_get_options_flow(
        config_entry: config_entries.ConfigEntry,
    ) -> MerakiDashboardOptionsFlow:
        """Create the options flow."""
        return MerakiDashboardOptionsFlow()

    async def async_step_reauth(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Handle reauthentication flow when API key becomes invalid."""
        # Get the config entry that needs reauthentication
        reauth_entry = self._get_reauth_entry()
        errors: dict[str, str] = {}

        # Native reauth starts with the full entry data, including the rejected key.
        # Only the form submission contains the key without the organisation ID.
        if user_input is not None and CONF_ORGANIZATION_ID not in user_input:
            # Test the new API key
            api_key = user_input[CONF_API_KEY]
            base_url = reauth_entry.data.get(CONF_BASE_URL, DEFAULT_BASE_URL)

            try:
                # Reauth must verify the new key independently of the runtime client.
                async with meraki.aio.AsyncDashboardAPI(  # noqa: TID251
                    api_key=api_key,
                    base_url=base_url,
                    single_request_timeout=30,
                    wait_on_rate_limit=True,
                    suppress_logging=True,
                    print_console=False,
                    output_log=False,
                    caller=USER_AGENT,
                ) as dashboard:
                    # Test API access with the organization we're configured for
                    org_id = reauth_entry.data[CONF_ORGANIZATION_ID]
                    await dashboard.organizations.getOrganization(org_id)

                # Update the config entry with the new API key
                new_data = dict(reauth_entry.data)
                new_data[CONF_API_KEY] = api_key

                self.hass.config_entries.async_update_entry(
                    reauth_entry,
                    data=new_data,
                )

                await self.hass.config_entries.async_reload(reauth_entry.entry_id)

                return self.async_abort(reason="reauth_successful")

            except MERAKI_API_ERRORS as err:
                status = _extract_error_status(err)
                if status == 401:
                    errors[CONF_API_KEY] = "invalid_auth"
                elif status in (403, 404):
                    errors[CONF_API_KEY] = "no_access"
                else:
                    errors["base"] = "cannot_connect"
            except Exception as err:  # noqa: BLE001 - SDK errors can wrap the HTTP status.
                errors["base"] = "invalid_auth" if _extract_error_status(err) == 401 else "unknown"

        return self.async_show_form(
            step_id="reauth",
            data_schema=vol.Schema({vol.Required(CONF_API_KEY): _API_KEY_SELECTOR}),
            errors=errors,
            description_placeholders={
                "organization_name": reauth_entry.title,
            },
        )


class MerakiDashboardOptionsFlow(config_entries.OptionsFlow):
    """Handle options flow for Meraki Dashboard integration."""

    def __init__(self) -> None:
        """Initialize the options flow state."""
        self._pending_options: dict[str, Any] = {}
        self._hubs_info: dict[str, dict[str, Any]] = {}
        self._selected_hub_id: str | None = None

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Manage the options."""
        if user_input is not None:
            current_options = dict(self.config_entry.options or {})
            options = dict(current_options)

            # Copy hub dictionaries to avoid mutating existing options in place
            options[CONF_HUB_SCAN_INTERVALS] = dict(
                current_options.get(CONF_HUB_SCAN_INTERVALS, {})
            )
            options[CONF_HUB_DISCOVERY_INTERVALS] = dict(
                current_options.get(CONF_HUB_DISCOVERY_INTERVALS, {})
            )
            options[CONF_HUB_AUTO_DISCOVERY] = dict(
                current_options.get(CONF_HUB_AUTO_DISCOVERY, {})
            )

            # MT is the only supported device family; always written as such.
            options[CONF_ENABLED_DEVICE_TYPES] = [SENSOR_TYPE_MT]

            # Apply global option updates
            for key in (
                CONF_MT40_OUTLET_CONTROL,
                CONF_MT_REFRESH_ENABLED,
                CONF_SCAN_INTERVAL,
                CONF_AUTO_DISCOVERY,
                CONF_DISCOVERY_INTERVAL,
                CONF_SELECTED_DEVICES,
                CONF_STATIC_DATA_INTERVAL,
                CONF_SEMI_STATIC_DATA_INTERVAL,
                CONF_DYNAMIC_DATA_INTERVAL,
            ):
                if key in user_input:
                    options[key] = user_input[key]

            if CONF_MT_REFRESH_INTERVAL in user_input:
                options[CONF_MT_REFRESH_INTERVAL] = int(user_input[CONF_MT_REFRESH_INTERVAL])

            for key in (
                CONF_STANDARD_CACHE_TTL,
                CONF_EXTENDED_CACHE_TTL,
            ):
                if key in user_input:
                    options[key] = int(user_input[key] * 60)

            options.pop("update_api_key", None)

            self._pending_options = options
            if user_input.get("update_api_key"):
                return await self.async_step_api_key()

            self._hubs_info = await self._get_available_hubs()

            if self._hubs_info:
                return await self.async_step_hub_select()

            return self._finalize_options()

        # Get current hub information from hass.data if available
        hubs_info = await self._get_available_hubs()
        current_options = dict(self.config_entry.options or {})
        common = await _async_get_common_translations(self.hass)

        # Create an ordered schema dictionary
        schema_dict: dict[vol.Marker, Selector] = {}

        # 1. Allow selecting specific MT devices to monitor
        available_devices = await self._get_available_devices()
        device_type_labels = {
            SENSOR_TYPE_MT: common["environmental_sensors"],
        }
        device_options: list[selector.SelectOptionDict] = []
        for device in available_devices:
            device_name = get_device_display_name(device)
            network_name = device.get("network_name") or common["unknown_network"]
            device_type = device.get("device_type", "")
            device_label = device_type_labels.get(device_type, device_type or common["device"])
            serial = device.get("serial")
            if not serial:
                continue

            device_options.append(
                selector.SelectOptionDict(
                    value=serial,
                    label=f"{device_name} ({network_name} - {device_label})",
                )
            )

        selected_devices = current_options.get(CONF_SELECTED_DEVICES, [])
        known_serials = {option["value"] for option in device_options}
        for serial in selected_devices:
            if serial in known_serials:
                continue
            device_options.append(
                selector.SelectOptionDict(
                    value=serial,
                    label=f"{serial} ({common['unknown_device']})",
                )
            )

        if device_options:
            schema_dict[
                vol.Optional(
                    CONF_SELECTED_DEVICES,
                    default=selected_devices,
                )
            ] = selector.SelectSelector(
                selector.SelectSelectorConfig(
                    options=device_options,
                    mode=selector.SelectSelectorMode.DROPDOWN,
                    multiple=True,
                )
            )

        schema_dict[
            vol.Optional(
                CONF_MT40_OUTLET_CONTROL,
                default=current_options.get(CONF_MT40_OUTLET_CONTROL, False),
            )
        ] = selector.BooleanSelector()

        # 2. Add MT refresh service configuration
        schema_dict[
            vol.Optional(
                CONF_MT_REFRESH_ENABLED,
                default=current_options.get(CONF_MT_REFRESH_ENABLED, True),
            )
        ] = selector.BooleanSelector()

        # Only show interval selector if MT refresh is enabled
        mt_refresh_enabled = current_options.get(CONF_MT_REFRESH_ENABLED, True)
        if mt_refresh_enabled:
            schema_dict[
                vol.Optional(
                    CONF_MT_REFRESH_INTERVAL,
                    default=current_options.get(
                        CONF_MT_REFRESH_INTERVAL, MT_REFRESH_COMMAND_INTERVAL
                    ),
                )
            ] = selector.NumberSelector(
                selector.NumberSelectorConfig(
                    min=MT_REFRESH_MIN_INTERVAL,
                    max=MT_REFRESH_MAX_INTERVAL,
                    step=1,
                    unit_of_measurement="seconds",
                    mode=selector.NumberSelectorMode.BOX,
                )
            )

        # 3. Set cache lifetimes for unavailable or successfully fetched MT alert profiles.
        schema_dict[
            vol.Optional(
                CONF_STANDARD_CACHE_TTL,
                default=current_options.get(CONF_STANDARD_CACHE_TTL, DEFAULT_STANDARD_CACHE_TTL)
                // 60,  # Convert to minutes for display
            )
        ] = selector.NumberSelector(
            selector.NumberSelectorConfig(
                min=1,
                max=60,
                step=1,
                unit_of_measurement="minutes",
                mode=selector.NumberSelectorMode.BOX,
            )
        )

        schema_dict[
            vol.Optional(
                CONF_EXTENDED_CACHE_TTL,
                default=current_options.get(CONF_EXTENDED_CACHE_TTL, DEFAULT_EXTENDED_CACHE_TTL)
                // 60,  # Convert to minutes for display
            )
        ] = selector.NumberSelector(
            selector.NumberSelectorConfig(
                min=1,
                max=120,
                step=1,
                unit_of_measurement="minutes",
                mode=selector.NumberSelectorMode.BOX,
            )
        )

        # 4. Add update API key checkbox
        schema_dict[vol.Optional("update_api_key", default=False)] = selector.BooleanSelector()

        # Build enhanced description placeholders
        description_placeholders = {}

        if hubs_info:
            # Add hub information to placeholders
            hub_details = []
            mt_device_labels = {
                SENSOR_TYPE_MT: common["mt_environmental_sensors"],
            }

            for _hub_key, hub_info in sorted(hubs_info.items()):
                hub_name = hub_info["network_name"]
                device_type = hub_info["device_type"]
                device_count = hub_info["device_count"]

                device_label = mt_device_labels.get(device_type, device_type)

                # Add to hub list
                hub_details.append(
                    common["hub_list_item"].format(
                        hub_name=hub_name,
                        device_label=device_label,
                        device_count=device_count,
                    )
                )

            description_placeholders["hub_list"] = "\n".join(hub_details)
            description_placeholders["has_hubs"] = "true"
            description_placeholders["hub_settings_explanation"] = common[
                "hub_settings_explanation"
            ]
        else:
            description_placeholders["hub_list"] = common["no_networks_configured"]
            description_placeholders["has_hubs"] = "false"
            description_placeholders["hub_settings_explanation"] = ""

        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema(schema_dict),
            description_placeholders=description_placeholders,
        )

    async def async_step_hub_select(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Select a hub to configure."""
        self._ensure_pending_options()

        if not self._hubs_info:
            self._hubs_info = await self._get_available_hubs()

        if user_input is not None:
            selection = user_input[CONF_HUB_SELECTION]
            if selection == HUB_SELECTION_DONE or not self._hubs_info:
                return self._finalize_options()

            self._selected_hub_id = selection
            return await self.async_step_hub_settings()

        if not self._hubs_info:
            return self._finalize_options()

        common = await _async_get_common_translations(self.hass)
        device_type_labels = {
            SENSOR_TYPE_MT: common["environmental_sensors"],
        }

        hub_options = []
        hub_details = []

        for hub_key, hub_info in sorted(
            self._hubs_info.items(),
            key=lambda item: (
                item[1].get("network_name", ""),
                item[1].get("device_type", ""),
            ),
        ):
            hub_name = hub_info["network_name"]
            device_type = hub_info["device_type"]
            device_count = hub_info["device_count"]
            device_label = device_type_labels.get(device_type, device_type)

            hub_options.append(
                selector.SelectOptionDict(
                    value=hub_key,
                    label=common["hub_select_option_label"].format(
                        hub_name=hub_name,
                        device_label=device_label,
                        device_count=device_count,
                    ),
                )
            )
            hub_details.append(
                common["hub_list_item"].format(
                    hub_name=hub_name,
                    device_label=device_label,
                    device_count=device_count,
                )
            )

        hub_options.append(
            selector.SelectOptionDict(
                value=HUB_SELECTION_DONE,
                label=common["hub_selection_done"],
            )
        )

        schema = vol.Schema(
            {
                vol.Required(
                    CONF_HUB_SELECTION,
                    default=HUB_SELECTION_DONE,
                ): selector.SelectSelector(
                    selector.SelectSelectorConfig(
                        options=hub_options,
                        mode=selector.SelectSelectorMode.DROPDOWN,
                    )
                )
            }
        )

        return self.async_show_form(
            step_id="hub_select",
            data_schema=schema,
            description_placeholders={
                "hub_list": "\n".join(hub_details),
            },
        )

    async def async_step_hub_settings(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Configure settings for a specific hub."""
        self._ensure_pending_options()

        if not self._selected_hub_id:
            return await self.async_step_hub_select()

        hub_info = self._hubs_info.get(self._selected_hub_id)
        if not hub_info:
            _LOGGER.debug("Selected hub %s no longer available", self._selected_hub_id)
            return await self.async_step_hub_select()

        common = await _async_get_common_translations(self.hass)
        device_type = hub_info["device_type"]
        device_type_labels = {
            SENSOR_TYPE_MT: common["environmental_sensors"],
        }
        device_label = device_type_labels.get(device_type, device_type)

        options = self._ensure_pending_options()
        hub_scan_intervals = options.setdefault(CONF_HUB_SCAN_INTERVALS, {})
        hub_discovery_intervals = options.setdefault(CONF_HUB_DISCOVERY_INTERVALS, {})
        hub_auto_discovery = options.setdefault(CONF_HUB_AUTO_DISCOVERY, {})

        if user_input is not None:
            hub_auto_discovery[self._selected_hub_id] = user_input[CONF_HUB_AUTO_DISCOVERY]
            hub_scan_intervals[self._selected_hub_id] = int(user_input[CONF_HUB_SCAN_INTERVAL])
            hub_discovery_intervals[self._selected_hub_id] = int(
                user_input[CONF_HUB_DISCOVERY_INTERVAL] * 60
            )

            self._pending_options = options
            return await self.async_step_hub_select()

        current_scan_seconds = resolve_hub_scan_interval(
            self.config_entry.data,
            options,
            self._selected_hub_id,
            device_type,
        )
        current_discovery_minutes = (
            hub_discovery_intervals.get(self._selected_hub_id, DEFAULT_DISCOVERY_INTERVAL) // 60
        )
        current_auto_discovery = hub_auto_discovery.get(self._selected_hub_id, True)

        min_scan_seconds = DEVICE_TYPE_MIN_SCAN_INTERVALS.get(device_type, 60)
        step_value = 1
        max_scan_seconds = 3600

        schema = vol.Schema(
            {
                vol.Required(
                    CONF_HUB_AUTO_DISCOVERY, default=current_auto_discovery
                ): selector.BooleanSelector(selector.BooleanSelectorConfig()),
                vol.Required(
                    CONF_HUB_SCAN_INTERVAL, default=current_scan_seconds
                ): selector.NumberSelector(
                    selector.NumberSelectorConfig(
                        min=min_scan_seconds,
                        max=max_scan_seconds,
                        step=step_value,
                        unit_of_measurement="seconds",
                        mode=selector.NumberSelectorMode.BOX,
                    )
                ),
                vol.Required(
                    CONF_HUB_DISCOVERY_INTERVAL, default=current_discovery_minutes
                ): selector.NumberSelector(
                    selector.NumberSelectorConfig(
                        min=MIN_DISCOVERY_INTERVAL_MINUTES,
                        max=1440,
                        step=1,
                        unit_of_measurement="minutes",
                        mode=selector.NumberSelectorMode.BOX,
                    )
                ),
            }
        )

        return self.async_show_form(
            step_id="hub_settings",
            data_schema=schema,
            description_placeholders={
                "hub_name": hub_info["network_name"],
                "device_label": device_label,
                "device_count": hub_info["device_count"],
                "min_scan_seconds": str(min_scan_seconds),
                "min_discovery_minutes": str(MIN_DISCOVERY_INTERVAL_MINUTES),
            },
        )

    def _ensure_pending_options(self) -> dict[str, Any]:
        """Ensure pending options are populated with current values."""
        if not self._pending_options:
            current_options = dict(self.config_entry.options or {})
            self._pending_options = dict(current_options)
            self._pending_options[CONF_HUB_SCAN_INTERVALS] = dict(
                current_options.get(CONF_HUB_SCAN_INTERVALS, {})
            )
            self._pending_options[CONF_HUB_DISCOVERY_INTERVALS] = dict(
                current_options.get(CONF_HUB_DISCOVERY_INTERVALS, {})
            )
            self._pending_options[CONF_HUB_AUTO_DISCOVERY] = dict(
                current_options.get(CONF_HUB_AUTO_DISCOVERY, {})
            )

        return self._pending_options

    def _finalize_options(self) -> ConfigFlowResult:
        """Validate and finalize option updates."""
        options = self._ensure_pending_options()
        try:
            MerakiConfigSchema.from_config_entry(dict(self.config_entry.data), options)
        except ConfigurationError as err:
            _LOGGER.error("Invalid options configuration: %s", err)
            return self.async_abort(reason="invalid_configuration")

        return self.async_create_entry(title="", data=options)

    async def async_step_api_key(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle API key update step."""
        errors: dict[str, str] = {}

        if user_input is not None:
            entry = self.config_entry
            api_key = user_input[CONF_API_KEY]
            base_url = entry.data.get(CONF_BASE_URL, DEFAULT_BASE_URL)

            try:
                # Verify the new key without changing the runtime client.
                async with meraki.aio.AsyncDashboardAPI(  # noqa: TID251
                    api_key=api_key,
                    base_url=base_url,
                    suppress_logging=True,
                    print_console=False,
                    output_log=False,
                ) as dashboard:
                    await dashboard.organizations.getOrganization(entry.data[CONF_ORGANIZATION_ID])
            except Exception as err:  # noqa: BLE001 - SDK errors can wrap the HTTP status.
                status = _extract_error_status(err)
                if status == 401:
                    errors["base"] = "invalid_auth"
                elif status in (403, 404):
                    errors["base"] = "invalid_permissions"
                elif isinstance(err, MERAKI_API_ERRORS):
                    errors["base"] = "cannot_connect"
                else:
                    errors["base"] = "unknown"
            else:
                options = self._ensure_pending_options()
                data = {**entry.data, CONF_API_KEY: api_key}
                try:
                    MerakiConfigSchema.from_config_entry(data, options)
                except ConfigurationError:
                    return self.async_abort(reason="invalid_configuration")

                self.hass.config_entries.async_update_entry(entry, data=data, options=options)
                # A loaded entry's update listener reloads it. Failed setup has no listener.
                if not entry.update_listeners:
                    await self.hass.config_entries.async_reload(entry.entry_id)
                return self.async_abort(reason="api_key_updated")

        return self.async_show_form(
            step_id="api_key",
            data_schema=vol.Schema({vol.Required(CONF_API_KEY): _API_KEY_SELECTOR}),
            errors=errors,
        )

    async def _get_available_hubs(self) -> dict[str, dict[str, Any]]:
        """Get information about available hubs from the integration data."""
        try:
            integration_data = self.hass.data.get(DOMAIN, {}).get(self.config_entry.entry_id)
            if not integration_data:
                return {}

            network_hubs = integration_data.get("network_hubs", {})
            hubs_info = {}

            for hub_id, hub in network_hubs.items():
                network_name = getattr(hub, "network_name", None)
                if not network_name:
                    network_name = (await _async_get_common_translations(self.hass))[
                        "unknown_network"
                    ]
                hubs_info[hub_id] = {
                    "name": hub.hub_name,
                    "device_type": hub.device_type,
                    "network_name": network_name,
                    "device_count": len(hub.devices),
                }

            return hubs_info
        except Exception:  # noqa: BLE001 - Fall back to legacy options if hub discovery fails.
            _LOGGER.debug("Could not get hub information, using legacy configuration")
            return {}

    async def _get_available_devices(self) -> list[dict[str, Any]]:
        """Get available devices for selection from network hubs."""
        try:
            integration_data = self.hass.data.get(DOMAIN, {}).get(self.config_entry.entry_id)
            if not integration_data:
                return []

            network_hubs = integration_data.get("network_hubs", {})
            devices: list[dict[str, Any]] = []
            unknown_network: str | None = None

            for hub in network_hubs.values():
                network_name = getattr(hub, "network_name", None)
                if not network_name:
                    if unknown_network is None:
                        unknown_network = (await _async_get_common_translations(self.hass))[
                            "unknown_network"
                        ]
                    network_name = unknown_network
                device_type = getattr(hub, "device_type", "")
                for device in hub.discovered_devices:
                    serial = device.get("serial")
                    if not serial:
                        continue
                    devices.append(
                        {
                            **device,
                            "network_name": network_name,
                            "device_type": device_type,
                        }
                    )

            return devices
        except Exception:  # noqa: BLE001 - Show an empty selection if discovery fails.
            _LOGGER.debug("Could not get device information for selection list")
            return []
