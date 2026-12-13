"""Synthetic alert rows in the three Assurance endpoint shapes."""

from typing import Any


def assurance_alert_type(alert_type: str, category: str) -> dict[str, Any]:
    """Build a row from the taxonomy types endpoint."""
    return {
        "type": alert_type,
        "title": "Fixture alert type",
        "categoryType": category,
        "severities": [{"type": "warning"}],
        "deviceTypes": ["MT"],
    }


def assurance_active_alert(
    alert_type: str, severity: str, category: str, started_at: str
) -> dict[str, Any]:
    """Build a row from the individual alerts endpoint."""
    return {
        "id": f"fixture-{alert_type}-{started_at}",
        "type": alert_type,
        "categoryType": category,
        "severity": severity,
        "startedAt": started_at,
        "resolvedAt": None,
        "title": "Fixture alert title",
        "description": "This description should never be written to an entity.",
        "network": {"id": "fixture-network", "name": "Fixture", "url": "https://example.invalid"},
    }


def assurance_resolved_group(last_resolved_at: str | None) -> dict[str, Any]:
    """Build an aggregate row from the by-type overview endpoint."""
    return {
        "type": "fixture_type",
        "categoryType": "connectivity",
        "severity": "warning",
        "lastAlertedAt": "2026-01-01T08:00:00Z",
        "lastResolvedAt": last_resolved_at,
        "count": 1,
        "networkCount": 1,
        "deviceTypes": ["MT"],
        "deviceTags": [],
        "networks": [],
    }
