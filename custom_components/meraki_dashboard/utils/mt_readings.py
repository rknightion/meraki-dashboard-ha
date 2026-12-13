"""Timestamp helpers for periodic MT readings."""

from __future__ import annotations

import datetime
from typing import Any

from ..const import (
    MT_BATTERY_READING_MAX_AGE_SECONDS,
    MT_READING_FUTURE_SKEW_SECONDS,
    MT_READING_MAX_AGE_SECONDS,
    MT_SENSOR_BATTERY,
)


def reading_timestamp(reading: dict[str, Any]) -> datetime.datetime | None:
    """Return an aware timestamp for an individual metric."""
    raw = reading.get("ts")
    if not isinstance(raw, str):
        return None
    try:
        # Keep the landed timestamp normalisation and accepted input shapes.
        timestamp = datetime.datetime.fromisoformat(raw.replace("Z", "+00:00"))  # noqa: FURB162
    except ValueError:
        return None
    return timestamp if timestamp.tzinfo is not None else None


def is_fresh_reading(reading: dict[str, Any]) -> bool:
    """Check a periodic reading against the cloud reporting grace period."""
    timestamp = reading_timestamp(reading)
    if timestamp is None:
        return False
    max_age = (
        MT_BATTERY_READING_MAX_AGE_SECONDS
        if reading.get("metric") == MT_SENSOR_BATTERY
        else MT_READING_MAX_AGE_SECONDS
    )
    age = (datetime.datetime.now(datetime.UTC) - timestamp).total_seconds()
    return -MT_READING_FUTURE_SKEW_SECONDS <= age <= max_age
