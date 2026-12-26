---
layout: default
title: API Optimization & Performance
kind: explanation
reader: operator
---

# API Optimization & Performance

The Meraki Dashboard integration implements a **tiered refresh system** and a suite of performance optimizations to minimize API usage, maximize reliability, and provide real-time data where it matters most.

## Tiered Refresh System

The integration uses device-specific refresh intervals optimized for each device type:

| Device Type | Interval | Notes |
|---|---|---|
| Environmental Sensors (MT), with MT15/MT40 | 30 seconds | Fast refresh mode with automatic refresh commands |
| Environmental Sensors (MT), without MT15/MT40 | 10 minutes (recommended) | Standard temperature, humidity, air quality readings |
| Device Discovery | 1 hour | Finds new MT devices and updates network topology |

A single org-wide sensor-readings call (and a single org-wide gateway-connections call) is made
per refresh cycle and shared across all MT network hubs via a short-TTL cache, rather than one
call per network hub.

### MT device discovery

At setup, the integration fetches one organisation-wide inventory of MT sensors. Each network hub
starts from its own slice of that snapshot and applies your device selection. During rediscovery,
hubs that need a fresh inventory can share a recent organisation-wide snapshot. Each hub keeps its
own discovery schedule.

If a temporary inventory error prevents setup, Home Assistant waits to retry instead of loading the
entry with no network hubs. If Meraki rejects the credentials, Home Assistant asks you to
reauthenticate instead.

### Organisation assurance alerts

The [organisation sensors](supported-entities.md#organization-level-sensors) report active,
non-dismissed Dashboard Assurance alerts across the organisation. A successful empty response
reports zero. If the API cannot supply active alerts, the counts are unavailable instead. Alert
categories use the Dashboard taxonomy, with unrecognised categories counted as Other.

The active total includes at most ten recent alerts, newest first. Only the alert type, category,
severity and start time are recorded in the `recent_alerts` attribute. All active alerts contribute
to the counts, even when they do not appear in that attribute.

Time since last assurance alert resolution measures how long ago the newest resolution occurred.
It is not the time an alert took to resolve. It is unavailable if the API reports no resolution in
the last 24 hours. The alert sensors refresh on the organisation's dynamic interval, separate from
MT sensor readings.

### MT Fast Refresh Mode
For MT15 and MT40 devices, the integration provides ultra-fast sensor updates:
- **Data Updates:** Every 30 seconds via standard API polling
- **Refresh Commands:** Automatic refresh commands sent every 30 seconds to MT15/MT40 devices
- **Smart Error Handling:** Per-device error tracking prevents log flooding
- **Automatic Detection:** Refresh service only runs when MT15/MT40 devices are present

### Benefits
- ~67% reduction in org-level API calls (for non-fast-refresh devices)
- Near real-time updates for supported MT sensors
- Improved performance and reliability
- Per-hub intervals for device types
- Automatic optimization based on device capabilities

## Performance Optimizations

### 1. Performance Monitoring & Metrics
- `performance_monitor()` decorator for tracking function execution time
- Global performance metrics tracking (API calls, errors, duration)
- `get_performance_metrics()` to retrieve stats
- Integration setup logs performance metrics

### 2. API Call Optimization & Caching
- Short-lived caches for organisation-wide readings and gateway connections
- Batch API calls for concurrent operations
- Shared inventory for [MT device discovery](#mt-device-discovery)
- Smart error handling and rate limiting

### 3. Device Capability Filtering
- Only create sensors/entities for metrics the device supports
- Model-based and data-driven filtering

### 4. Enhanced Logging & Debugging
- Performance metrics logged during setup and updates
- API call duration tracking
- Detailed entity creation logging
- Suppressed verbose third-party library logging (Meraki SDK, urllib3, httpx)

### 5. Network Hub & Coordinator Optimizations
- Performance monitoring on coordinator updates
- Success rate and update duration tracking
- Periodic performance stats logging
- Consistent device info structure
- Improved error handling

### 6. Device Name Sanitization
- Consistent device/entity naming for display and entity IDs

## Configuration & Monitoring

- **Performance metrics:** Available via `get_performance_metrics()`
- **Debug logs:** Show cache hits/misses, entity creation, and API call stats

## Future Optimizations
- Dynamic update intervals based on device activity
- Smart cache invalidation
- Batch entity updates
- Connection pooling for API calls

## Troubleshooting & Best Practices
- Use longer intervals for less critical hubs
- Monitor API usage in Meraki Dashboard
- Enable debug logging for detailed performance info

---

For more details, see the [FAQ](faq.md).
