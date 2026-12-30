---
kind: reference
reader: user
---

# Device Support

!!! warning "Breaking change in v0.38.0"
    This integration now supports **only Meraki MT environmental sensors**. MR wireless access
    point, MS switch, and MV camera support has been **removed entirely** as of v0.38.0. Upgrading
    auto-migrates your configuration and removes any non-MT devices/entities.

## Supported Device Types

### MT - Environmental Sensors

Environmental monitoring sensors providing real-time data about physical spaces.

**Supported Metrics:**
- Temperature (°C/°F)
- Humidity (%)
- Air Quality (CO₂, PM2.5, TVOC)
- Noise levels (dB)
- Water detection
- Door status
- Button press events
- Power metrics (voltage, current, power factor)
- Signal strength (RSSI) and last-seen connectivity

**Common Models:** MT10, MT12, MT14, MT15, MT20, MT30, MT40

#### MT Model Specifications

| Model | Type | Sensors |
|-------|------|---------|
| MT10  | Temperature & Humidity | Temperature, Humidity, Battery |
| MT11  | Temperature Probe | Temperature (external probe), Battery |
| MT12  | Water Leak Detection | Water Detection, Battery |
| MT14  | Indoor Air Quality | Temperature, Humidity, Indoor Air Quality, PM2.5, TVOC, Noise, Battery |
| MT15  | Indoor Air Quality + CO2 | Temperature, Humidity, Indoor Air Quality, CO2, PM2.5, TVOC, Noise |
| MT20  | Door/Open-Close Sensor | Door Status (Open/Closed), Battery |
| MT30  | Smart Automation Button | Button Press Events, Battery |
| MT40  | Smart Power Controller | Real Power, Apparent Power, Voltage, Current, Frequency, Power Factor, Downstream Power, Remote Lockout Switch, optional [outlet control](security.md#mt40-outlet-control-can-cut-power) |

!!! note "MT20/MT30 event timing"
    Door (MT20) and button (MT30) events are surfaced by **polling** the Meraki API on your
    configured interval, not by a push/webhook mechanism. A brief press or state change between
    polls can be missed or reported late. Meraki webhooks would be more reliable for these
    event-driven devices, but wiring up a webhook receiver is out of scope for this integration
    today.

#### MT30 button press automations

Use the MT30 **Button press** event entity as a trigger in Home Assistant. It updates once
for each new press returned by Meraki. The `event_type` attribute is `button_pressed` and
`press_type` is `short` or `long`. If your automation uses a state trigger, watch the entity's
state, not the `press_type` attribute. That way, two successive presses of the same type can
both trigger it. The state records when Home Assistant received the event, not when you pressed
the button.

The deprecated **Button** sensor (`button`) has been removed in v0.43.0; any existing
registry entry is left for Home Assistant to show as no longer provided. Move automations that
used it to the **Button press** (`button_press`) event entity. Automations that use
`button_pressed` on the `meraki_dashboard_event` bus event can continue to do so.

#### MT Fast Refresh Mode (MT15 & MT40 Only)

MT15 and MT40 devices support ultra-fast sensor updates through a special refresh API:

**How It Works:**
1. **Automatic Detection** - The integration detects MT15/MT40 devices at startup
2. **Refresh Service** - Sends refresh commands every 30 seconds by default to trigger sensor updates
3. **Data Polling** - Fetches updated data every 30 seconds by default
4. **Smart Error Handling** - Tracks errors per device, only warns after 3 consecutive failures

**Configuration:**
- **With MT15/MT40**: Set the per-hub update interval to 30 seconds
- **Without MT15/MT40**: Set the per-hub update interval to 600 seconds
- The refresh service starts automatically - no manual configuration needed

**Performance Notes:**
- Fast refresh sends one action batch per network at each refresh interval, with commands for its
  selected MT15 and MT40 devices
- Monitor your Meraki Dashboard API rate limits
- Consider using fast refresh only for critical sensors

**Update Intervals by Model:**

| Model | Fast Refresh | Recommended Interval |
|-------|--------------|---------------------|
| MT15  | ✅ 30 seconds | 30 seconds (with fast refresh) |
| MT40  | ✅ 30 seconds | 30 seconds (with fast refresh) |
| MT10  | ❌ Not supported | 10 minutes |
| MT12  | ❌ Not supported | 10 minutes |
| MT14  | ❌ Not supported | 10 minutes |
| MT20  | ❌ Not supported | 10 minutes |
| MT30  | ❌ Not supported | 10 minutes |

## Minimal Health Diagnostics

Alongside MT sensors, the integration keeps a small set of organization/network health entities
for visibility into the integration itself:

- Organization API-call status (total/failed API calls, rate-limit state)
- Per-network device count

These are not tied to any specific removed device family - they reflect the health of the
integration's own connection to the Meraki Dashboard API.

## Entity Creation

Entities are created based on device capabilities:

- Known MT models (`MT10`, `MT11`, `MT12`, `MT14`, `MT15`, `MT20`, `MT30`, `MT40`) register
  all model-supported metrics immediately at setup, even when the initial readings payload is
  partial or omits metrics that have not reported yet
- Nitrogen dioxide (NO₂), ozone (O₃) and PM10 are exceptions: they are not assumed for any model.
  The integration creates each sensor only if that device's readings include its metric at setup
- For other metrics on unknown MT models, sensor and binary sensor registration filters the
  integration's capability list by the metric names in the setup readings when any are present.
  Otherwise it uses the full list. A later reading does not create a missing entity until the
  integration is reloaded
- Signal strength, last seen, and alert profile entities (`alert_thresholds` and
  `threshold_exceeded`) are always created for MT devices
- The button press event entity uses model capabilities without filtering by readings
- Entities follow consistent naming patterns

## Metric Availability

Not all MT models support all metrics:

- Check the model specification table above for specific capabilities
- Some metrics require specific firmware versions

### Stale MT readings

Periodic MT measurement entities (including MT40 downstream power) become unavailable
when their own reading timestamp is missing, invalid, more than one minute in the future,
or too old, or when their metric is omitted from the latest readings payload. Battery level
is reported about every 6 hours, so it expires after 18 hours. Every other periodic
measurement expires after 60 minutes, based on the normal 20-minute cloud reporting interval.
Both limits are independent of the integration's polling interval and gateway connectivity
status. A small future-clock tolerance avoids treating minor clock differences as an outage.
See the [Cisco MT40 reporting FAQ](https://documentation.meraki.com/IoT/MT_-_Sensors/Product_Information/MT_Overviews_and_Datasheets/MT40_Smart_Power_Controller_FAQ).

Event-driven door and water binary sensors and the MT40 remote lockout switch binary sensor stay
`unavailable` until a successful poll returns a reading for their own metric (including after a
Home Assistant restart or integration reload). Once at least one reading arrives, regardless of its
age, the entity stays available and retains its last known state if later polls omit that metric
while still returning data for the device. It becomes `unavailable` again when a poll fails, when
the coordinator has no data, or when the device itself is absent or empty in the latest payload
(for example, if the device is offline or reports no readings); when polling and device data
recover, the retained state returns. Gateway diagnostics require at least one device reading in the
payload, and the MT30 `button_press` event entity remains available.

MT energy entities require fresh, valid source power readings. They preserve
their accumulated total across missing or stale readings, including restoration
from Home Assistant's stored native sensor data after a restart. After a gap,
a new sample establishes a new integration anchor; previously accepted timestamps
do not count again during the same entity lifetime. Energy is not estimated for
unobserved periods.

## Binary Sensors

Certain MT metrics create binary sensors:

- Door open/closed
- Water detected/not detected
- Downstream power / remote lockout switch (MT40)

### MT alert profiles

Set thresholds and assign your sensors to a profile in Meraki Dashboard. Home Assistant
reads the profiles for each MT network and caches them. See the
[alert profile cache settings](getting-started.md#alert-profile-cache).

The **Alert thresholds** sensor counts the configured conditions for metrics your device
reports. Its `thresholds` attribute lists the limits with their original units or field
names, including separate upper and lower limits when configured. A reported metric with
no threshold has a `null` entry, not zero.

Both profile sensors use the last known door and water readings when a poll reports other
metrics for the device but omits those events. If the device reports no readings, both
sensors are unavailable.

**Threshold exceeded** turns on when the latest reading matches any applicable condition
across your assigned profiles. Numeric limits use strict comparisons, so a reading equal
to the limit does not trigger the sensor. This is an instantaneous comparison, not Meraki's
alert status. It does not apply alert schedules or wait for a condition's configured duration.
No assigned profile, inaccessible profile data or a condition that cannot be evaluated can
make the sensor unavailable rather than off. For example, a qualitative limit is visible in
`thresholds` but cannot be compared to a numeric reading. An indoor air quality score limit
is not compared if Meraki does not supply a direction.

## Device Attributes

Each device entity includes attributes:

- Network ID and name
- Device serial number
- Model information
- Last reported timestamp
- Additional device-specific metadata

## Limitations

- Real-time data subject to API polling intervals
- Historical data not available through integration
- API rate limits may affect update frequency
- MT20/MT30 button and door events are polled, not pushed (see the note above)

## No Longer Supported (removed in v0.38.0)

- MR Series Wireless Access Points
- MS Series Switches
- MV Series Cameras

If you rely on MR/MS/MV monitoring, do not upgrade to v0.38.0 or later until you have an alternative in
place - these platforms are gone, not deprecated.

## Troubleshooting Device Support

If devices aren't appearing:

1. Verify device is online in Meraki Dashboard
2. Check API key has access to the device's network
3. Ensure device firmware is up to date
4. Review Home Assistant logs for errors

## Next Steps

- [Entity Naming](supported-entities.md#entity-naming) - Understanding entity IDs
- [Getting Started](getting-started.md) - Installation and configuration
- [FAQ](faq.md) - Common device-related questions
