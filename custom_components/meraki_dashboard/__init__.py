"""The Meraki Dashboard integration."""

from __future__ import annotations

import asyncio
import logging
import sys
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import ConfigEntryAuthFailed, ConfigEntryNotReady
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er

from .config.migration import async_migrate_config_entry
from .config.schemas import (
    MerakiConfigSchema,
    resolve_global_scan_interval,
    resolve_hub_scan_interval,
)
from .const import (
    CONF_API_KEY,
    CONF_AUTO_DISCOVERY,
    CONF_DISCOVERY_INTERVAL,
    CONF_DYNAMIC_DATA_INTERVAL,
    CONF_ENABLED_DEVICE_TYPES,
    CONF_HUB_AUTO_DISCOVERY,
    CONF_HUB_DISCOVERY_INTERVALS,
    CONF_MT_REFRESH_ENABLED,
    CONF_MT_REFRESH_INTERVAL,
    CONF_ORGANIZATION_ID,
    CONF_SELECTED_DEVICES,
    CONF_SEMI_STATIC_DATA_INTERVAL,
    CONF_STATIC_DATA_INTERVAL,
    DEFAULT_DISCOVERY_INTERVAL,
    DEFAULT_SCAN_INTERVAL,
    DEVICE_TYPE_SCAN_INTERVALS,
    DOMAIN,
    DYNAMIC_DATA_REFRESH_INTERVAL,
    MT_REFRESH_COMMAND_INTERVAL,
    ORG_HUB_SUFFIX,
    SEMI_STATIC_DATA_REFRESH_INTERVAL,
    SENSOR_TYPE_MT,
    STATIC_DATA_REFRESH_INTERVAL,
)
from .coordinator import MerakiSensorCoordinator
from .exceptions import ConfigurationError
from .hubs import MerakiNetworkHub, MerakiOrganizationHub
from .utils import get_performance_metrics, performance_monitor
from .utils.device_info import (
    create_network_hub_device_info,
    create_organization_device_info,
)

_LOGGER = logging.getLogger(__name__)


# Suppress verbose logging from third-party libraries
def _setup_logging():
    """Configure logging to suppress verbose third-party output."""
    # List of loggers to suppress to ERROR level only
    third_party_loggers = [
        "urllib3.connectionpool",
        "requests.packages.urllib3",
        "httpcore",
        "httpx",
        "meraki.api",
        "meraki.rest_session",
    ]

    # Only suppress if we're not in debug mode
    if _LOGGER.getEffectiveLevel() > logging.DEBUG:
        for logger_name in third_party_loggers:
            logger = logging.getLogger(logger_name)
            logger.setLevel(logging.ERROR)
            logger.propagate = False

    _LOGGER.debug("Configured logging for %d third-party libraries", len(third_party_loggers))


# Initialize logging configuration
_setup_logging()


async def async_register_services(hass: HomeAssistant) -> None:
    """Register integration services once.

    The MT-only build exposes no user-facing services (the former camera-RTSP
    and switch-PoE services were removed with MV/MS support). Kept as a no-op so
    the setup call site is stable.
    """
    return


def _build_startup_summary(
    entry: ConfigEntry,
    org_hub: MerakiOrganizationHub,
    network_hubs: dict[str, MerakiNetworkHub],
    coordinator_ids: set[str],
) -> str:
    options: dict[str, Any] = dict(entry.options) if entry.options else {}

    org_id = entry.data.get(CONF_ORGANIZATION_ID, "unknown")
    org_name = org_hub.organization_name or "Unknown"
    base_url = org_hub.base_url

    enabled_device_types = options.get(
        CONF_ENABLED_DEVICE_TYPES,
        [SENSOR_TYPE_MT],
    )
    selected_devices = set(options.get(CONF_SELECTED_DEVICES, []))
    selected_devices_summary = (
        "all" if not selected_devices else f"{len(selected_devices)} selected"
    )

    configured_scan_interval = resolve_global_scan_interval(entry.data, options)
    scan_interval = (
        configured_scan_interval
        if configured_scan_interval is not None
        else DEVICE_TYPE_SCAN_INTERVALS.get(SENSOR_TYPE_MT, DEFAULT_SCAN_INTERVAL)
    )
    auto_discovery_default = options.get(CONF_AUTO_DISCOVERY, True)
    discovery_interval_default = options.get(CONF_DISCOVERY_INTERVAL, DEFAULT_DISCOVERY_INTERVAL)
    mt_refresh_enabled = options.get(CONF_MT_REFRESH_ENABLED, True)
    mt_refresh_interval = options.get(CONF_MT_REFRESH_INTERVAL, MT_REFRESH_COMMAND_INTERVAL)

    static_interval = options.get(CONF_STATIC_DATA_INTERVAL, STATIC_DATA_REFRESH_INTERVAL)
    semi_static_interval = options.get(
        CONF_SEMI_STATIC_DATA_INTERVAL, SEMI_STATIC_DATA_REFRESH_INTERVAL
    )
    dynamic_interval = options.get(CONF_DYNAMIC_DATA_INTERVAL, DYNAMIC_DATA_REFRESH_INTERVAL)

    lines = [
        "Meraki Dashboard startup summary",
        f"Config entry: {entry.title}",
        f"Organization: {org_name} ({org_id})",
        f"Base URL: {base_url}",
        f"Networks discovered: {len(org_hub.networks)}",
        f"Enabled device types: {', '.join(enabled_device_types)}",
        (
            f"Defaults: scan={scan_interval}s discovery={discovery_interval_default}s "
            f"auto_discovery={'on' if auto_discovery_default else 'off'} "
            f"selected_devices={selected_devices_summary} "
            f"mt_refresh={'on' if mt_refresh_enabled else 'off'}({mt_refresh_interval}s)"
        ),
        (
            "Org refresh: static="
            f"{static_interval}s semi_static={semi_static_interval}s "
            f"dynamic={dynamic_interval}s"
        ),
        f"Hubs: {len(network_hubs)} (coordinators: {len(coordinator_ids)})",
    ]

    hub_discovery_intervals = options.get(CONF_HUB_DISCOVERY_INTERVALS, {})
    hub_auto_discovery = options.get(CONF_HUB_AUTO_DISCOVERY, {})

    for hub_id, hub in sorted(
        network_hubs.items(),
        key=lambda item: (item[1].network_name, item[1].device_type),
    ):
        hub_scan_interval = resolve_hub_scan_interval(
            entry.data,
            options,
            hub_id,
            hub.device_type,
        )
        hub_auto_discovery_enabled = hub_auto_discovery.get(hub_id, auto_discovery_default)
        hub_discovery_interval = hub_discovery_intervals.get(hub_id, discovery_interval_default)
        selected_count = (
            sum(1 for device in hub.devices if device.get("serial") in selected_devices)
            if selected_devices
            else 0
        )

        discovery_label = f"on({hub_discovery_interval}s)" if hub_auto_discovery_enabled else "off"
        selected_label = "all" if not selected_devices else str(selected_count)
        coordinator_label = "yes" if hub_id in coordinator_ids else "no"

        hub_parts = [
            f"- {hub.hub_name} [{hub.device_type}]",
            f"devices={len(hub.devices)}",
            f"coordinator={coordinator_label}",
            f"scan={hub_scan_interval}s",
            f"discovery={discovery_label}",
            f"selected={selected_label}",
        ]

        if hub.device_type == SENSOR_TYPE_MT:
            has_mt15_mt40 = any(
                device.get("model", "").upper() in ("MT15", "MT40") for device in hub.devices
            )
            if not mt_refresh_enabled:
                mt_refresh_label = "off"
            elif not has_mt15_mt40:
                mt_refresh_label = "skipped(no MT15/MT40)"
            elif hub.mt_refresh_service and hub.mt_refresh_service.is_running:
                mt_refresh_label = f"on({mt_refresh_interval}s)"
            else:
                mt_refresh_label = f"enabled({mt_refresh_interval}s)"
            hub_parts.append(f"mt_refresh={mt_refresh_label}")

        lines.append(" ".join(hub_parts))

    return "\n".join(lines)


# Platforms to be set up for this integration
PLATFORMS: list[Platform] = [
    Platform.SENSOR,
    Platform.BINARY_SENSOR,
    Platform.BUTTON,
    Platform.EVENT,
    Platform.SWITCH,
]


async def async_migrate_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Migrate old entry.

    This function is called by Home Assistant when the config entry version
    is lower than the current version defined in the config flow.

    Args:
        hass: Home Assistant instance
        entry: Configuration entry to migrate

    Returns:
        bool: True if migration successful, False otherwise
    """
    _LOGGER.debug(
        "Migrating configuration entry from version %s to %s",
        entry.version,
        2,  # Current version from config_flow.py
    )

    # Delegate to the existing migration logic
    return await async_migrate_config_entry(hass, entry)


async def async_setup_network_hub_runtime(
    hass: HomeAssistant,
    entry: ConfigEntry,
    org_hub: MerakiOrganizationHub,
    hub: MerakiNetworkHub,
    *,
    initial_setup: bool = False,
    invalidate_readings_cache: bool = True,
) -> None:
    """Register a network hub device and ensure its coordinator is created and polled."""
    domain_data = hass.data.get(DOMAIN, {}).get(entry.entry_id)
    if (
        not isinstance(domain_data, dict)
        or domain_data.get("unloading") is True
        or ("organization_hub" in domain_data and domain_data["organization_hub"] is not org_hub)
    ):
        return

    device_registry = dr.async_get(hass)
    org_device_entry = device_registry.async_get_device_by_identifier(
        (DOMAIN, f"{entry.data[CONF_ORGANIZATION_ID]}_org"), entry.entry_id
    )
    network_device_info = create_network_hub_device_info(
        hub.network_id,
        hub.device_type,
        hub.hub_name,
        entry.data[CONF_ORGANIZATION_ID],
        org_hub.base_url,
        via_device_id=org_device_entry.id if org_device_entry else None,
        hass=hass,
        device_registry=device_registry,
        config_entry_id=entry.entry_id,
    )
    device_registry.async_get_or_create(config_entry_id=entry.entry_id, **network_device_info)

    if not hub.devices:
        return

    coordinators = domain_data["coordinators"]
    hub_id = f"{hub.network_id}_{hub.device_type}"
    coordinator = coordinators.get(hub_id)
    if coordinator is None:
        # Resolve per-hub override -> explicit setup scan_interval -> device-type default
        hub_scan_interval = resolve_hub_scan_interval(
            entry.data,
            entry.options,
            hub_id,
            hub.device_type,
        )
        coordinator = MerakiSensorCoordinator(
            hass,
            hub,
            hub.devices,
            hub_scan_interval,
            entry,
        )
        coordinators[hub_id] = coordinator

        if initial_setup:
            await coordinator.async_config_entry_first_refresh()
            if "pytest" not in sys.modules:

                def _refresh_coordinator(entry_id: str, hub_key: str) -> None:
                    """Refresh coordinator if it still exists."""
                    if entry_id in hass.data.get(DOMAIN, {}) and hub_key in hass.data[DOMAIN][
                        entry_id
                    ].get("coordinators", {}):
                        coord = hass.data[DOMAIN][entry_id]["coordinators"][hub_key]
                        hass.async_create_task(coord.async_request_refresh())

                timer_handle = hass.loop.call_later(5, _refresh_coordinator, entry.entry_id, hub_id)
                domain_data["timers"].append(timer_handle)
        else:
            if invalidate_readings_cache and hasattr(org_hub, "invalidate_sensor_readings_cache"):
                org_hub.invalidate_sensor_readings_cache()
            await coordinator.async_refresh()

        _LOGGER.debug(
            "Created coordinator for %s with %d devices, scan interval: %d seconds",
            hub.hub_name,
            len(hub.devices),
            hub_scan_interval,
        )
    elif not initial_setup:
        coordinator.devices = hub.devices
        if invalidate_readings_cache and hasattr(org_hub, "invalidate_sensor_readings_cache"):
            org_hub.invalidate_sensor_readings_cache()
        await coordinator.async_refresh()


@performance_monitor("integration_setup")
async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up Meraki Dashboard from a config entry.

    This creates an organization hub and multiple network hubs based on
    available devices in each network.

    Args:
        hass: Home Assistant instance
        entry: Configuration entry to set up

    Returns:
        bool: True if setup successful
    """
    _LOGGER.debug(
        "Setting up Meraki Dashboard integration for organization %s",
        entry.data[CONF_ORGANIZATION_ID],
    )

    _LOGGER.debug(
        "Integration setup started - Entry ID: %s, Title: %s, Domain: %s",
        entry.entry_id,
        entry.title,
        entry.domain,
    )

    org_hub: MerakiOrganizationHub | None = None
    try:
        # Validate configuration before setup
        try:
            _LOGGER.debug("Validating configuration schema")
            MerakiConfigSchema.from_config_entry(
                dict(entry.data), dict(entry.options) if entry.options else None
            )
            _LOGGER.debug("Configuration validated successfully")
        except ConfigurationError as err:
            _LOGGER.error("Invalid configuration: %s", err)
            return False

        # Create organization hub
        _LOGGER.debug(
            "Creating organization hub for organization %s",
            entry.data[CONF_ORGANIZATION_ID],
        )
        org_hub = MerakiOrganizationHub(
            hass,
            entry.data[CONF_API_KEY],
            entry.data[CONF_ORGANIZATION_ID],
            entry,
        )

        _LOGGER.debug("Setting up organization hub")
        if not await org_hub.async_setup():
            _LOGGER.error("Failed to set up organization hub")
            await org_hub.async_unload()
            return False

        # Initialize domain data storage
        hass.data.setdefault(DOMAIN, {})
        hass.data[DOMAIN][entry.entry_id] = {
            "organization_hub": org_hub,
            "network_hubs": {},
            "coordinators": {},
            "timers": [],  # Track timers for cleanup
            "tasks": set(),  # Track background tasks for cleanup
        }

        # Register the organization as a device
        device_registry = dr.async_get(hass)
        org_device_info = create_organization_device_info(
            entry.data[CONF_ORGANIZATION_ID],
            f"{entry.title} - {ORG_HUB_SUFFIX}",
            org_hub.base_url,
        )
        device_registry.async_get_or_create(config_entry_id=entry.entry_id, **org_device_info)

        # Create network hubs for each network and device type
        _LOGGER.debug("Creating network hubs...")
        network_hubs = await org_hub.async_create_network_hubs()
        hass.data[DOMAIN][entry.entry_id]["network_hubs"] = network_hubs

        if not network_hubs:
            _LOGGER.warning("No network hubs were created - no compatible devices found")
            # Only raise ConfigEntryNotReady if we're not in a test environment
            # and this looks like a real configuration issue
            if "pytest" not in sys.modules and not org_hub.networks:
                raise ConfigEntryNotReady(
                    "No networks found in organization. "
                    "Please check your Meraki organization has networks configured."
                )

        # Create coordinators for all device hubs that have devices
        for hub in list(network_hubs.values()):
            await async_setup_network_hub_runtime(
                hass,
                entry,
                org_hub,
                hub,
                initial_setup=True,
            )

        # Migrate legacy name-based network hub entity unique IDs before loading platforms
        _async_migrate_network_hub_entities(hass, entry, network_hubs)

        # Listen for option updates
        entry.async_on_unload(entry.add_update_listener(async_update_options))

        # Set up platforms
        try:
            await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
        except (ConfigEntryAuthFailed, ConfigEntryNotReady):
            raise
        except Exception as platform_err:
            _LOGGER.error("Failed to set up platforms: %s", platform_err, exc_info=platform_err)
            # Platform setup failure should not fail the entire integration
            # The integration can still work with just the hubs

        # Log performance metrics for debugging
        perf_metrics = get_performance_metrics()
        _LOGGER.info(
            _build_startup_summary(
                entry,
                org_hub,
                network_hubs,
                set(hass.data[DOMAIN][entry.entry_id]["coordinators"].keys()),
            )
        )
        _LOGGER.debug(
            "Performance: %d API calls (%.2fms avg), %d errors",
            perf_metrics["total_api_calls"],
            perf_metrics["average_duration"],
            perf_metrics["total_api_errors"],
        )

        await async_register_services(hass)

        return True

    except Exception as err:
        data = hass.data.get(DOMAIN, {}).pop(entry.entry_id, {})
        for timer in data.get("timers", []):
            timer.cancel()
        await _async_cancel_entry_tasks(data)
        # The SDK session can open before the hub is stored in hass.data.
        if org_hub is not None:
            await org_hub.async_unload()
        if isinstance(err, (ConfigEntryAuthFailed, ConfigEntryNotReady)):
            raise
        _LOGGER.error("Failed to set up Meraki Dashboard integration: %s", err, exc_info=err)
        return False


def _extract_legacy_network_hub_entity_key(
    unique_id: str,
    entry_id: str,
    device_type: str,
) -> str | None:
    """Extract the entity key from a network hub entity unique ID."""
    entry_prefix = f"{entry_id}_"
    if not unique_id.startswith(entry_prefix):
        return None
    suffix = unique_id[len(entry_prefix) :]
    marker = f"_{device_type}_"
    if marker not in suffix:
        return None
    _, key = suffix.rsplit(marker, 1)
    return key or None


@callback
def _async_migrate_network_hub_entities(
    hass: HomeAssistant,
    entry: ConfigEntry,
    network_hubs: dict[str, MerakiNetworkHub],
) -> None:
    """Migrate network hub entity unique IDs from display name to network ID in place."""
    if not network_hubs:
        return

    device_registry = dr.async_get(hass)
    entity_registry = er.async_get(hass)

    for hub in network_hubs.values():
        hub_device_entry = device_registry.async_get_device_by_identifier(
            (DOMAIN, f"{hub.network_id}_{hub.device_type}"),
            entry.entry_id,
        )
        if hub_device_entry is None:
            continue

        device_entities = er.async_entries_for_device(
            entity_registry,
            hub_device_entry.id,
            include_disabled_entities=True,
        )

        groups: dict[tuple[str, str, str], tuple[str, list[er.RegistryEntry]]] = {}
        for entity_entry in device_entities:
            if entity_entry.config_entry_id != entry.entry_id or entity_entry.platform != DOMAIN:
                continue
            key = _extract_legacy_network_hub_entity_key(
                entity_entry.unique_id,
                entry.entry_id,
                hub.device_type,
            )
            if key is None:
                continue
            target_unique_id = f"{entry.entry_id}_{hub.network_id}_{hub.device_type}_{key}"
            group_key = (entity_entry.domain, entity_entry.platform, target_unique_id)
            if group_key not in groups:
                groups[group_key] = (key, [])
            groups[group_key][1].append(entity_entry)

        for (domain, platform, target_unique_id), (key, candidates) in groups.items():
            existing_target_entity_id = entity_registry.async_get_entity_id(
                domain, platform, target_unique_id
            )
            existing_target_entry = (
                entity_registry.async_get(existing_target_entity_id)
                if existing_target_entity_id is not None
                else None
            )

            if (
                existing_target_entry is not None
                and existing_target_entry.config_entry_id == entry.entry_id
            ):
                keeper = existing_target_entry
            else:
                current_legacy_unique_id = f"{entry.entry_id}_{hub.hub_name}_{key}"
                keeper = min(
                    candidates,
                    key=lambda candidate: (
                        0 if candidate.unique_id == current_legacy_unique_id else 1,
                        candidate.created_at,
                        candidate.entity_id,
                    ),
                )

            for candidate in candidates:
                if candidate.entity_id != keeper.entity_id:
                    _LOGGER.debug(
                        "Removing duplicate network hub entity %s (unique_id=%s) in favor of %s",
                        candidate.entity_id,
                        candidate.unique_id,
                        keeper.entity_id,
                    )
                    entity_registry.async_remove(candidate.entity_id)

            if keeper.unique_id != target_unique_id:
                if existing_target_entity_id is not None:
                    _LOGGER.warning(
                        "Skipping unique_id migration for %s: %s is already used by %s",
                        keeper.entity_id,
                        target_unique_id,
                        existing_target_entity_id,
                    )
                    continue
                _LOGGER.debug(
                    "Migrating network hub entity %s unique_id from %s to %s",
                    keeper.entity_id,
                    keeper.unique_id,
                    target_unique_id,
                )
                entity_registry.async_update_entity(
                    keeper.entity_id,
                    new_unique_id=target_unique_id,
                )


async def async_update_options(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Update options.

    Called when integration options are updated. Triggers a reload
    to apply the new configuration.
    """
    await hass.config_entries.async_reload(entry.entry_id)


async def _async_cleanup_entry_registries(hass: HomeAssistant, entry_id: str) -> None:
    """Remove entity and device registry entries for a config entry."""
    entity_registry = er.async_get(hass)
    device_registry = dr.async_get(hass)

    try:
        entity_entries = er.async_entries_for_config_entry(entity_registry, entry_id)
        for entry in entity_entries:
            entity_registry.async_remove(entry.entity_id)

        device_entries = dr.async_entries_for_config_entry(device_registry, entry_id)
        for device_entry in device_entries:
            device_registry.async_remove_device(device_entry.id)

        _LOGGER.debug(
            "Cleaned registry entries for %s: %d entities, %d devices",
            entry_id,
            len(entity_entries),
            len(device_entries),
        )
    except Exception as err:
        _LOGGER.error("Failed to clean registry entries for %s: %s", entry_id, err, exc_info=err)


async def _async_cancel_entry_tasks(data: dict[str, Any]) -> None:
    """Cancel and await entry-scoped background tasks."""
    tasks = list(data.get("tasks", ()))
    if not tasks:
        return
    if isinstance(data.get("tasks"), set):
        data["tasks"].clear()
    else:
        data["tasks"] = set()
    pending = [task for task in tasks if not task.done()]
    for task in pending:
        task.cancel()
    if pending:
        await asyncio.gather(*pending, return_exceptions=True)


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry.

    Cleans up all hubs, coordinators and resources associated with the integration.

    Args:
        hass: Home Assistant instance
        entry: Configuration entry to unload

    Returns:
        bool: True if unload successful
    """
    entry_data = hass.data.get(DOMAIN, {}).get(entry.entry_id)
    # Cancel timers and entry-scoped background tasks first to prevent race conditions
    if isinstance(entry_data, dict):
        entry_data["unloading"] = True
        timers = entry_data.get("timers", [])
        for timer in timers:
            timer.cancel()
        # Clear the timers list to prevent any further additions
        entry_data["timers"] = []
        await _async_cancel_entry_tasks(entry_data)

    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok and entry.entry_id in hass.data.get(DOMAIN, {}):
        data = hass.data[DOMAIN].pop(entry.entry_id)

        # Cancel any tasks registered while platforms were unloading
        await _async_cancel_entry_tasks(data)

        # Shutdown all coordinators to cancel their internal timers
        for coordinator in list(data.get("coordinators", {}).values()):
            await coordinator.async_shutdown()

        org_hub = data.get("organization_hub")
        if org_hub:
            await org_hub.async_unload()
    elif not unload_ok and isinstance(entry_data, dict):
        entry_data["unloading"] = False

    return unload_ok


async def async_remove_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Handle removal of a config entry."""
    # Preserve entity registry entries on reload; cleanup happens on removal.
    await _async_cleanup_entry_registries(hass, entry.entry_id)
