"""Expose physical MT button presses as Home Assistant events."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, cast

from homeassistant.components.event import EventDeviceClass, EventEntity, EventEntityDescription
from homeassistant.core import callback
from homeassistant.helpers.dispatcher import async_dispatcher_connect

from .const import (
    DOMAIN,
    EVENT_BUTTON_PRESSED,
    EVENT_PRESS_TYPE,
    EVENT_VALUE,
    MT_EVENT_BUTTON_PRESS,
    MT_SENSOR_BUTTON,
    SENSOR_TYPE_MT,
    SIGNAL_DEVICES_DISCOVERED,
)
from .entities.base import MerakiCoordinatorEntity
from .entities.factory import EntityFactory
from .services import EventFilter, EventSubscriber
from .utils.device_info import should_create_entity

if TYPE_CHECKING:
    from homeassistant.config_entries import ConfigEntry
    from homeassistant.core import HomeAssistant
    from homeassistant.helpers.entity_platform import AddEntitiesCallback

    from .coordinator import MerakiSensorCoordinator

MT_EVENT_DESCRIPTIONS = {
    MT_EVENT_BUTTON_PRESS: EventEntityDescription(
        key=MT_EVENT_BUTTON_PRESS,
        translation_key=MT_EVENT_BUTTON_PRESS,
        device_class=EventDeviceClass.BUTTON,
        event_types=[EVENT_BUTTON_PRESSED],
    ),
}


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up physical button press entities for this config entry."""
    added_unique_ids: set[str] = set()

    def _collect_entities() -> list[EventEntity]:
        candidates = [
            cast(
                EventEntity,
                EntityFactory.create_entity(
                    SENSOR_TYPE_MT,
                    MT_EVENT_BUTTON_PRESS,
                    coordinator,
                    device,
                    config_entry.entry_id,
                ),
            )
            for coordinator in hass.data[DOMAIN][config_entry.entry_id]["coordinators"].values()
            if coordinator.network_hub.device_type == SENSOR_TYPE_MT
            for device in coordinator.network_hub.devices
            # Use model capabilities alone. A button can be idle at setup.
            if device.get("serial") and should_create_entity(device, MT_SENSOR_BUTTON)
        ]
        new_entities: list[EventEntity] = []
        for entity in candidates:
            unique_id = entity.unique_id
            if unique_id is not None and unique_id in added_unique_ids:
                continue
            if unique_id is not None:
                added_unique_ids.add(unique_id)
            new_entities.append(entity)
        return new_entities

    async_add_entities(_collect_entities())

    @callback
    def _handle_discovered_devices() -> None:
        new_entities = _collect_entities()
        if new_entities:
            async_add_entities(new_entities)

    config_entry.async_on_unload(
        async_dispatcher_connect(
            hass,
            f"{SIGNAL_DEVICES_DISCOVERED}_{config_entry.entry_id}",
            _handle_discovered_devices,
        )
    )


class MerakiMTButtonPressEvent(EventEntity, MerakiCoordinatorEntity, EventSubscriber):
    """Report each MT button press without collapsing multiple presses into a poll."""

    def __init__(
        self,
        coordinator: MerakiSensorCoordinator,
        device: dict[str, Any],
        config_entry_id: str,
    ) -> None:
        """Attach the event to the same Home Assistant device as its sensors."""
        super().__init__(
            coordinator,
            device,
            MT_EVENT_DESCRIPTIONS[MT_EVENT_BUTTON_PRESS],
            config_entry_id,
            coordinator.network_hub,
        )

    @property
    def available(self) -> bool:
        """Keep the last observed event visible even if a poll fails."""
        return True

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Do not change event state when only polling diagnostics change."""
        return {}

    async def async_added_to_hass(self) -> None:
        """Keep the coordinator polling and listen for this device's presses."""
        await super().async_added_to_hass()
        event_service = self.coordinator.network_hub.event_service
        self.async_on_remove(
            event_service.subscribe(
                EVENT_BUTTON_PRESSED,
                self,
                EventFilter(device_serials=[self._device_serial]),
            )
        )

    async def handle_event(self, event_type: str, data: dict[str, Any]) -> None:
        """Publish one state change per press, including consecutive presses of the same type."""
        self._trigger_event(event_type, {EVENT_PRESS_TYPE: data[EVENT_VALUE]})
        self.async_write_ha_state()


@EntityFactory.register(SENSOR_TYPE_MT, MT_EVENT_BUTTON_PRESS)
def create_mt_button_press_event(
    coordinator: MerakiSensorCoordinator, device: dict[str, Any], config_entry_id: str
) -> MerakiMTButtonPressEvent:
    """Create the MT button press event entity."""
    return MerakiMTButtonPressEvent(coordinator, device, config_entry_id)
