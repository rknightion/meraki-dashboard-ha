"""Read-only view of Cisco Meraki MT alert profile conditions."""

from __future__ import annotations

from math import isfinite
from typing import TYPE_CHECKING, Any

from ..const import (
    MT_ALERT_ABOVE,
    MT_ALERT_BELOW,
    MT_ALERT_MATCH,
    MT_SENSOR_APPARENT_POWER,
    MT_SENSOR_CO2,
    MT_SENSOR_CURRENT,
    MT_SENSOR_DOOR,
    MT_SENSOR_FREQUENCY,
    MT_SENSOR_HUMIDITY,
    MT_SENSOR_INDOOR_AIR_QUALITY,
    MT_SENSOR_NOISE,
    MT_SENSOR_PM25,
    MT_SENSOR_POWER_FACTOR,
    MT_SENSOR_REAL_POWER,
    MT_SENSOR_TEMPERATURE,
    MT_SENSOR_THRESHOLD_EXCEEDED,
    MT_SENSOR_TVOC,
    MT_SENSOR_UPSTREAM_POWER,
    MT_SENSOR_VOLTAGE,
    MT_SENSOR_WATER,
)
from ..types import MTAlertThreshold
from ..utils.mt_readings import is_fresh_reading
from .transformers import SafeExtractor, TransformerRegistry

if TYPE_CHECKING:
    from ..types import MTAlertProfileData, SensorReading

# The list-profiles endpoint nests each condition's limit under threshold[metric].
# Field names also appear in readings/latest (except qualitative limits).
_VALUE_PATHS = {
    MT_SENSOR_APPARENT_POWER: ("draw",),
    MT_SENSOR_CO2: ("concentration",),
    MT_SENSOR_CURRENT: ("draw",),
    MT_SENSOR_DOOR: ("open",),
    MT_SENSOR_FREQUENCY: ("level",),
    MT_SENSOR_HUMIDITY: ("relativePercentage",),
    MT_SENSOR_INDOOR_AIR_QUALITY: ("score",),
    MT_SENSOR_NOISE: ("ambient", "level"),
    MT_SENSOR_PM25: ("concentration",),
    MT_SENSOR_POWER_FACTOR: ("percentage",),
    MT_SENSOR_REAL_POWER: ("draw",),
    MT_SENSOR_TEMPERATURE: ("celsius",),
    MT_SENSOR_TVOC: ("concentration",),
    MT_SENSOR_UPSTREAM_POWER: ("outageDetected",),
    MT_SENSOR_VOLTAGE: ("level",),
    MT_SENSOR_WATER: ("present",),
}
_BINARY_METRICS = {MT_SENSOR_DOOR, MT_SENSOR_UPSTREAM_POWER, MT_SENSOR_WATER}
_UPPER_LIMIT_METRICS = {MT_SENSOR_CO2, MT_SENSOR_NOISE, MT_SENSOR_PM25, MT_SENSOR_TVOC}


def _number(value: Any) -> float | None:
    return (
        value
        if isinstance(value, int | float) and not isinstance(value, bool) and isfinite(value)
        else None
    )


def _parse_threshold(metric: str, condition: dict[str, Any]) -> MTAlertThreshold | None:
    target = condition.get("threshold")
    if not isinstance(target, dict):
        return None
    path = _VALUE_PATHS[metric]
    value = SafeExtractor.get_nested_value(target, metric, *path)
    if metric in _BINARY_METRICS:
        return (
            MTAlertThreshold(field=path[-1], value=True, direction=MT_ALERT_MATCH)
            if value is True
            else None
        )

    direction = condition.get("direction")
    if direction not in (MT_ALERT_ABOVE, MT_ALERT_BELOW):
        direction = MT_ALERT_ABOVE if direction is None and metric in _UPPER_LIMIT_METRICS else None
    if (number := _number(value)) is not None:
        return MTAlertThreshold(field=path[-1], value=number, direction=direction)
    if (
        metric == MT_SENSOR_TEMPERATURE
        and (fahrenheit := _number(SafeExtractor.get_nested_value(target, metric, "fahrenheit")))
        is not None
    ):
        return MTAlertThreshold(field="fahrenheit", value=fahrenheit, direction=direction)
    quality = SafeExtractor.get_nested_value(target, metric, *path[:-1], "quality")
    if quality in ("fair", "good", "inadequate", "poor"):
        return MTAlertThreshold(field="quality", value=quality, direction=direction)
    return None


@TransformerRegistry.register(MT_SENSOR_THRESHOLD_EXCEEDED)
def transform_alert_profiles(rows: list[Any]) -> dict[str, dict[str, list[MTAlertThreshold]]]:
    """Index recognised thresholds by enrolled serial, without caching other profile fields."""
    profiles: dict[str, dict[str, list[MTAlertThreshold]]] = {}
    for row in rows:
        if not isinstance(row, dict) or not isinstance(serials := row.get("serials"), list):
            continue
        conditions = row.get("conditions")
        parsed: dict[str, list[MTAlertThreshold]] = {}
        if isinstance(conditions, list):
            for condition in conditions:
                if not isinstance(condition, dict):
                    continue
                metric = condition.get("metric")
                if (
                    isinstance(metric, str)
                    and metric in _VALUE_PATHS
                    and (threshold := _parse_threshold(metric, condition)) is not None
                ):
                    parsed.setdefault(metric, []).append(threshold)
        for serial in {item for item in serials if isinstance(item, str) and item}:
            enrolled = profiles.setdefault(serial, {})
            for metric, thresholds in parsed.items():
                enrolled.setdefault(metric, []).extend(thresholds)
    return profiles


def _compare(metric: str, reading: dict[str, Any], threshold: MTAlertThreshold) -> bool | None:
    direction = threshold["direction"]
    path = _VALUE_PATHS[metric]
    value = SafeExtractor.get_nested_value(reading, metric, *path)
    if direction == MT_ALERT_MATCH:
        # Door/water events do not expire like periodic measurements.
        return value == threshold["value"] if isinstance(value, bool) else None
    if threshold["field"] == "quality" or not is_fresh_reading(reading):
        return None
    if threshold["field"] == "fahrenheit":
        fahrenheit = _number(SafeExtractor.get_nested_value(reading, metric, "fahrenheit"))
        if fahrenheit is None and (celsius := _number(value)) is not None:
            fahrenheit = celsius * 9 / 5 + 32
        value = fahrenheit
    limit = _number(threshold["value"])
    current = _number(value)
    if limit is None or current is None:
        return None
    if direction == MT_ALERT_ABOVE:
        return current > limit
    if direction == MT_ALERT_BELOW:
        return current < limit
    return None


def evaluate_alert_profile(
    readings: list[SensorReading], profile: dict[str, list[MTAlertThreshold]]
) -> MTAlertProfileData:
    """Expose limits for reported metrics and compare them with the latest readings."""
    thresholds: dict[str, list[MTAlertThreshold] | None] = {}
    results: set[bool | None] = set()
    # readings/latest returns a single reading per metric, not a time series.
    for reading in readings:
        if not isinstance(reading, dict):
            continue
        metric = reading.get("metric")
        if not isinstance(metric, str) or metric not in _VALUE_PATHS:
            continue
        limits = profile.get(metric)
        thresholds[metric] = limits
        if limits:
            raw_reading = dict(reading)
            results.update(_compare(metric, raw_reading, limit) for limit in limits)
    exceeded = True if True in results else False if results == {False} else None
    return {"thresholds": thresholds, "threshold_exceeded": exceeded}
