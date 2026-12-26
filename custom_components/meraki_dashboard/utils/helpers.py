"""Helper utilities for Meraki Dashboard integration."""

from __future__ import annotations

from collections.abc import Iterator, Mapping

from homeassistant.helpers.device_registry import DeviceEntry, DeviceRegistry


def iter_registry_devices(device_registry: DeviceRegistry) -> Iterator[DeviceEntry]:
    """Iterate device entries from a current collection or older mapping."""
    devices = device_registry.devices
    return iter(devices.values() if isinstance(devices, Mapping) else devices)


def find_device_by_identifier(
    device_registry: DeviceRegistry, identifier: tuple[str, str]
) -> DeviceEntry | None:
    """Return the registered device carrying an identifier, or None.

    Home Assistant 2026.10 deprecates unscoped ``async_get_device`` lookups.
    """
    for device in iter_registry_devices(device_registry):
        if identifier in device.identifiers:
            return device
    return None
