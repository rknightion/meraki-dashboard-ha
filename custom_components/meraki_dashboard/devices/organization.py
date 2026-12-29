"""Organization and hub-level sensor implementations."""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING, Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import UnitOfTime
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.entity import EntityCategory

from ..const import (
    ATTR_ASSURANCE_RECENT_ALERTS,
    ORG_SENSOR_API_CALLS,
    ORG_SENSOR_API_CALLS_PER_MINUTE,
    ORG_SENSOR_API_RATE_LIMIT_QUEUE_DEPTH,
    ORG_SENSOR_API_THROTTLE_EVENTS,
    ORG_SENSOR_API_THROTTLE_WAIT_SECONDS_TOTAL,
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
    ORG_SENSOR_DEVICE_COUNT,
    ORG_SENSOR_FAILED_API_CALLS,
    SIGNAL_ASSURANCE_ALERTS_UPDATED,
)
from ..entities.base import MerakiHubSensorEntity

if TYPE_CHECKING:
    from ..hubs.organization import MerakiOrganizationHub

_LOGGER = logging.getLogger(__name__)

# Organization hub sensor descriptions
ORG_HUB_SENSOR_DESCRIPTIONS: dict[str, SensorEntityDescription] = {
    ORG_SENSOR_API_CALLS: SensorEntityDescription(
        key=ORG_SENSOR_API_CALLS,
        name="API Calls",
        icon="mdi:api",
        state_class=SensorStateClass.TOTAL_INCREASING,
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    ORG_SENSOR_FAILED_API_CALLS: SensorEntityDescription(
        key=ORG_SENSOR_FAILED_API_CALLS,
        name="Failed API Calls",
        icon="mdi:api-off",
        state_class=SensorStateClass.TOTAL_INCREASING,
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    ORG_SENSOR_API_CALLS_PER_MINUTE: SensorEntityDescription(
        key=ORG_SENSOR_API_CALLS_PER_MINUTE,
        name="API Calls per Minute",
        icon="mdi:timer-outline",
        state_class=SensorStateClass.MEASUREMENT,
        entity_category=EntityCategory.DIAGNOSTIC,
        native_unit_of_measurement="calls/min",
    ),
    ORG_SENSOR_API_THROTTLE_EVENTS: SensorEntityDescription(
        key=ORG_SENSOR_API_THROTTLE_EVENTS,
        name="API Throttle Events (1h)",
        icon="mdi:clock-alert-outline",
        state_class=SensorStateClass.MEASUREMENT,
        entity_category=EntityCategory.DIAGNOSTIC,
        native_unit_of_measurement="events",
    ),
    ORG_SENSOR_API_RATE_LIMIT_QUEUE_DEPTH: SensorEntityDescription(
        key=ORG_SENSOR_API_RATE_LIMIT_QUEUE_DEPTH,
        name="API Rate Limit Queue Depth",
        icon="mdi:format-list-numbered",
        state_class=SensorStateClass.MEASUREMENT,
        entity_category=EntityCategory.DIAGNOSTIC,
        native_unit_of_measurement="requests",
    ),
    ORG_SENSOR_API_THROTTLE_WAIT_SECONDS_TOTAL: SensorEntityDescription(
        key=ORG_SENSOR_API_THROTTLE_WAIT_SECONDS_TOTAL,
        name="API Throttle Wait Time",
        icon="mdi:timer-sand",
        state_class=SensorStateClass.TOTAL_INCREASING,
        entity_category=EntityCategory.DIAGNOSTIC,
        native_unit_of_measurement="s",
    ),
    ORG_SENSOR_ASSURANCE_ACTIVE: SensorEntityDescription(
        key=ORG_SENSOR_ASSURANCE_ACTIVE,
        name="Active assurance alerts",
        translation_key=ORG_SENSOR_ASSURANCE_ACTIVE,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    ORG_SENSOR_ASSURANCE_CRITICAL: SensorEntityDescription(
        key=ORG_SENSOR_ASSURANCE_CRITICAL,
        name="Critical assurance alerts",
        translation_key=ORG_SENSOR_ASSURANCE_CRITICAL,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    ORG_SENSOR_ASSURANCE_WARNING: SensorEntityDescription(
        key=ORG_SENSOR_ASSURANCE_WARNING,
        name="Warning assurance alerts",
        translation_key=ORG_SENSOR_ASSURANCE_WARNING,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    ORG_SENSOR_ASSURANCE_INFORMATIONAL: SensorEntityDescription(
        key=ORG_SENSOR_ASSURANCE_INFORMATIONAL,
        name="Informational assurance alerts",
        translation_key=ORG_SENSOR_ASSURANCE_INFORMATIONAL,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    ORG_SENSOR_ASSURANCE_CONFIGURATION: SensorEntityDescription(
        key=ORG_SENSOR_ASSURANCE_CONFIGURATION,
        name="Configuration assurance alerts",
        translation_key=ORG_SENSOR_ASSURANCE_CONFIGURATION,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    ORG_SENSOR_ASSURANCE_CONNECTIVITY: SensorEntityDescription(
        key=ORG_SENSOR_ASSURANCE_CONNECTIVITY,
        name="Connectivity assurance alerts",
        translation_key=ORG_SENSOR_ASSURANCE_CONNECTIVITY,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    ORG_SENSOR_ASSURANCE_DEVICE_HEALTH: SensorEntityDescription(
        key=ORG_SENSOR_ASSURANCE_DEVICE_HEALTH,
        name="Device health assurance alerts",
        translation_key=ORG_SENSOR_ASSURANCE_DEVICE_HEALTH,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    ORG_SENSOR_ASSURANCE_EXPERIENCE: SensorEntityDescription(
        key=ORG_SENSOR_ASSURANCE_EXPERIENCE,
        name="Experience metrics assurance alerts",
        translation_key=ORG_SENSOR_ASSURANCE_EXPERIENCE,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    ORG_SENSOR_ASSURANCE_INSIGHTS: SensorEntityDescription(
        key=ORG_SENSOR_ASSURANCE_INSIGHTS,
        name="Insights assurance alerts",
        translation_key=ORG_SENSOR_ASSURANCE_INSIGHTS,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    ORG_SENSOR_ASSURANCE_OTHER: SensorEntityDescription(
        key=ORG_SENSOR_ASSURANCE_OTHER,
        name="Other assurance alerts",
        translation_key=ORG_SENSOR_ASSURANCE_OTHER,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    ORG_SENSOR_ASSURANCE_RESOLUTION_AGE: SensorEntityDescription(
        key=ORG_SENSOR_ASSURANCE_RESOLUTION_AGE,
        name="Time since last assurance alert resolution",
        translation_key=ORG_SENSOR_ASSURANCE_RESOLUTION_AGE,
        device_class=SensorDeviceClass.DURATION,
        native_unit_of_measurement=UnitOfTime.SECONDS,
        suggested_display_precision=0,
    ),
}

# Network hub sensor descriptions
NETWORK_HUB_SENSOR_DESCRIPTIONS: dict[str, SensorEntityDescription] = {
    ORG_SENSOR_DEVICE_COUNT: SensorEntityDescription(
        key=ORG_SENSOR_DEVICE_COUNT,
        name="Device Count",
        icon="mdi:counter",
        state_class=SensorStateClass.MEASUREMENT,
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
}


class MerakiHubApiCallsSensor(MerakiHubSensorEntity):
    """Sensor for tracking API calls from an organization hub."""

    def __init__(
        self,
        organization_hub: Any,
        description: SensorEntityDescription,
        config_entry_id: str,
    ) -> None:
        """Initialize the API calls sensor."""
        super().__init__(organization_hub, description, config_entry_id, "org")
        self._organization_hub = organization_hub

    # Override HA's cached property to read the current hub counter.
    @property
    def native_value(self) -> int:  # ty: ignore[incompatible-property-override]
        """Return the number of API calls."""
        return self._organization_hub.total_api_calls

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return the state attributes."""
        return {
            "organization_id": self._organization_hub.organization_id,
            "organization_name": self._organization_hub.organization_name,
            "average_api_call_duration": self._organization_hub.average_api_call_duration,
        }


class MerakiHubFailedApiCallsSensor(MerakiHubSensorEntity):
    """Sensor for tracking failed API calls from an organization hub."""

    def __init__(
        self,
        organization_hub: Any,
        description: SensorEntityDescription,
        config_entry_id: str,
    ) -> None:
        """Initialize the failed API calls sensor."""
        super().__init__(organization_hub, description, config_entry_id, "org")
        self._organization_hub = organization_hub

    # Override HA's cached property to read the current hub counter.
    @property
    def native_value(self) -> int:  # ty: ignore[incompatible-property-override]
        """Return the number of failed API calls."""
        return self._organization_hub.failed_api_calls

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return the state attributes."""
        return {
            "organization_id": self._organization_hub.organization_id,
            "organization_name": self._organization_hub.organization_name,
        }


class MerakiHubApiCallsPerMinuteSensor(MerakiHubSensorEntity):
    """Sensor for tracking API calls per minute from an organization hub."""

    def __init__(
        self,
        organization_hub: Any,
        description: SensorEntityDescription,
        config_entry_id: str,
    ) -> None:
        """Initialize the API calls per minute sensor."""
        super().__init__(organization_hub, description, config_entry_id, "org")
        self._organization_hub = organization_hub

    # Override HA's cached property to read the live call rate.
    @property
    def native_value(self) -> int:  # ty: ignore[incompatible-property-override]
        """Return the number of API calls in the last minute."""
        return self._organization_hub.api_calls_per_minute


class MerakiHubApiThrottleEventsSensor(MerakiHubSensorEntity):
    """Sensor for tracking API throttle events from an organization hub."""

    def __init__(
        self,
        organization_hub: Any,
        description: SensorEntityDescription,
        config_entry_id: str,
    ) -> None:
        """Initialize the API throttle events sensor."""
        super().__init__(organization_hub, description, config_entry_id, "org")
        self._organization_hub = organization_hub

    # Override HA's cached property to read the live throttle window.
    @property
    def native_value(self) -> int:  # ty: ignore[incompatible-property-override]
        """Return the number of throttle events in the configured window."""
        return self._organization_hub.api_throttle_events_last_hour

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return the state attributes."""
        return {
            "organization_id": self._organization_hub.organization_id,
            "organization_name": self._organization_hub.organization_name,
            "window_minutes": self._organization_hub.api_throttle_window_minutes,
            "total_throttle_events": self._organization_hub.api_throttle_events_total,
            "last_throttle_wait_seconds": self._organization_hub.api_throttle_last_wait,
        }


class MerakiHubApiRateLimitQueueDepthSensor(MerakiHubSensorEntity):
    """Sensor for tracking API rate limit queue depth."""

    def __init__(
        self,
        organization_hub: Any,
        description: SensorEntityDescription,
        config_entry_id: str,
    ) -> None:
        """Initialize the API queue depth sensor."""
        super().__init__(organization_hub, description, config_entry_id, "org")
        self._organization_hub = organization_hub

    # Override HA's cached property to read the live queue depth.
    @property
    def native_value(self) -> int:  # ty: ignore[incompatible-property-override]
        """Return current queued API calls."""
        return self._organization_hub.api_rate_limit_queue_depth


class MerakiHubApiThrottleWaitSecondsTotalSensor(MerakiHubSensorEntity):
    """Sensor for tracking total wait time caused by throttling."""

    def __init__(
        self,
        organization_hub: Any,
        description: SensorEntityDescription,
        config_entry_id: str,
    ) -> None:
        """Initialize the API throttle wait sensor."""
        super().__init__(organization_hub, description, config_entry_id, "org")
        self._organization_hub = organization_hub

    # Override HA's cached property to read the current wait total.
    @property
    def native_value(self) -> float:  # ty: ignore[incompatible-property-override]
        """Return total throttle wait time in seconds."""
        return round(self._organization_hub.api_throttle_wait_seconds_total, 2)


class MerakiAssuranceSensor(MerakiHubSensorEntity):
    """One count or timing metric from the organisation's Assurance snapshot."""

    _attr_should_poll = False

    def __init__(
        self,
        organization_hub: MerakiOrganizationHub,
        description: SensorEntityDescription,
        config_entry_id: str,
    ) -> None:
        """Bind the description to one metric on the shared organisation hub."""
        super().__init__(organization_hub, description, config_entry_id, "org")
        self._organization_hub = organization_hub

    async def async_added_to_hass(self) -> None:
        """Write a new state after the hub completes each refresh."""
        await super().async_added_to_hass()
        self.async_on_remove(
            async_dispatcher_connect(
                self.hass,
                f"{SIGNAL_ASSURANCE_ALERTS_UPDATED}_{self._config_entry_id}",
                self.async_write_ha_state,
            )
        )

    @property
    def available(self) -> bool:
        """A missing result is unavailable; a measured zero remains valid."""
        return self.native_value is not None

    @property
    def native_value(self) -> int | float | None:  # ty: ignore[incompatible-property-override]
        """Read the latest value from the hub."""
        return self._organization_hub.assurance_alerts.values.get(self.entity_description.key)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Only the total count carries the bounded recent alerts sample."""
        if self.entity_description.key == ORG_SENSOR_ASSURANCE_ACTIVE and self.available:
            return {
                ATTR_ASSURANCE_RECENT_ALERTS: list(
                    self._organization_hub.assurance_alerts.recent_alerts
                )
            }
        return {}


class MerakiNetworkDeviceCountSensor(MerakiHubSensorEntity):
    """Sensor for tracking device count from a network hub."""

    def __init__(
        self,
        network_hub: Any,
        description: SensorEntityDescription,
        config_entry_id: str,
    ) -> None:
        """Initialize the network hub device count sensor."""
        super().__init__(network_hub, description, config_entry_id, "network")
        self._network_hub = network_hub

    # Override HA's cached property to reflect rediscovery.
    @property
    def native_value(self) -> int:  # ty: ignore[incompatible-property-override]
        """Return the number of devices in this network hub."""
        return len(self._network_hub.devices)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return the state attributes."""
        attrs = {
            "network_id": self._network_hub.network_id,
            "network_name": self._network_hub.network_name,
            "device_type": self._network_hub.device_type,
        }

        # Add device models count if available
        if self._network_hub.devices:
            models: dict[str, int] = {}
            for device in self._network_hub.devices:
                model = device.get("model", "Unknown")
                models[model] = models.get(model, 0) + 1
            attrs["device_models"] = models

        return attrs
