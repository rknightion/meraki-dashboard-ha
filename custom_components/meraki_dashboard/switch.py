"""Opt-in outlet control for Meraki MT40 power monitors."""

from __future__ import annotations

from typing import Any, cast

from homeassistant.components.switch import SwitchDeviceClass, SwitchEntity, SwitchEntityDescription
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import (
    CONF_MT40_OUTLET_CONTROL,
    DOMAIN,
    MT_SENSOR_DOWNSTREAM_POWER,
    MT_SENSOR_REMOTE_LOCKOUT_SWITCH,
    MT_SWITCH_OUTLET,
    SENSOR_TYPE_MT,
    SIGNAL_DEVICES_DISCOVERED,
)
from .coordinator import MerakiSensorCoordinator
from .data.transformers import transformer_registry
from .entities.base import MerakiCoordinatorEntity, PlatformEntityTracker
from .entities.factory import EntityFactory
from .utils.mt_readings import is_fresh_reading


async def async_setup_entry(
    hass: HomeAssistant, config_entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    """Only expose controls for explicitly enabled entries and known MT40s."""
    if config_entry.options.get(CONF_MT40_OUTLET_CONTROL) is not True:
        entity_registry = er.async_get(hass)
        for entry in er.async_entries_for_config_entry(entity_registry, config_entry.entry_id):
            if entry.domain == Platform.SWITCH:
                entity_registry.async_remove(entry.entity_id)
        return

    entity_tracker = PlatformEntityTracker[SwitchEntity](hass, Platform.SWITCH)

    def _collect_entities() -> list[SwitchEntity]:
        candidates = [
            cast(
                SwitchEntity,
                EntityFactory.create_entity(
                    SENSOR_TYPE_MT, MT_SWITCH_OUTLET, coordinator, device, config_entry.entry_id
                ),
            )
            for coordinator in hass.data[DOMAIN][config_entry.entry_id]["coordinators"].values()
            if coordinator.network_hub.device_type == SENSOR_TYPE_MT
            for device in coordinator.network_hub.devices
            if device.get("serial") and device.get("model") == "MT40"
        ]
        return entity_tracker.filter_new(candidates)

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


class MerakiMT40Outlet(MerakiCoordinatorEntity, SwitchEntity):
    """Report measured downstream power, never an assumed command outcome."""

    def _reading(self, metric: str) -> bool | None:
        data = self._coordinator_device_data()
        if not data:
            return None
        readings = [r for r in data.get("readings", []) if r.get("metric") == metric]
        if len(readings) != 1 or not is_fresh_reading(readings[0]):
            return None
        value = transformer_registry.transform_device_data(
            SENSOR_TYPE_MT, {"readings": readings}
        ).get(metric)
        return value if isinstance(value, bool) else None

    @property
    def is_on(self) -> bool | None:  # ty: ignore[incompatible-property-override]
        """Return the last fresh outlet state."""
        return self._reading(MT_SENSOR_DOWNSTREAM_POWER)

    async def _set_power(self, *, enabled: bool) -> None:
        if not self.available or self._reading(MT_SENSOR_REMOTE_LOCKOUT_SWITCH) is not False:
            raise HomeAssistantError(
                "MT40 remote control is locked or the lockout state is unknown"
            )
        await self.coordinator.network_hub.organization_hub.async_set_outlet_power(
            self._device_serial, enabled=enabled
        )

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Supply power to the downstream device."""
        await self._set_power(enabled=True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Disconnect power from the downstream device."""
        await self._set_power(enabled=False)


@EntityFactory.register(SENSOR_TYPE_MT, MT_SWITCH_OUTLET)
def create_mt40_outlet(
    coordinator: MerakiSensorCoordinator, device: dict[str, Any], config_entry_id: str
) -> MerakiMT40Outlet:
    """Attach the switch to the device that reports the power readings."""
    return MerakiMT40Outlet(
        coordinator,
        device,
        SwitchEntityDescription(
            key=MT_SWITCH_OUTLET,
            translation_key=MT_SWITCH_OUTLET,
            device_class=SwitchDeviceClass.OUTLET,
        ),
        config_entry_id,
        coordinator.network_hub,
    )
