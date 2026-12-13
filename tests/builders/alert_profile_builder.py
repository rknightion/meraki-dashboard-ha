"""Build synthetic payloads for the network sensor alert profile endpoint."""

from __future__ import annotations

from typing import Any


class AlertProfileBuilder:
    """Build a profile with explicitly enrolled devices and conditions."""

    def __init__(self, *serials: str) -> None:
        """Initialise the assigned device list."""
        self._serials = serials
        self._conditions: list[dict[str, Any]] = []

    def with_condition(
        self, metric: str, *, direction: str | None = None, **fields: Any
    ) -> AlertProfileBuilder:
        """Append a limit using Meraki's metric-specific field names."""
        condition = {"metric": metric, "threshold": {metric: fields}}
        if direction is not None:
            condition["direction"] = direction
        self._conditions.append(condition)
        return self

    def build(self) -> dict[str, Any]:
        """Return the profile as it appears in the network response."""
        return {"serials": list(self._serials), "conditions": self._conditions.copy()}
