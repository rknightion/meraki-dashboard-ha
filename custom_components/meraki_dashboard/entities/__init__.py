"""Entity base classes and factory for Meraki Dashboard integration."""

from .factory import (
    EntityFactory,
    create_device_entity,
    create_network_entity,
    create_organization_entity,
)

__all__ = [
    "EntityFactory",
    "create_device_entity",
    "create_network_entity",
    "create_organization_entity",
]
