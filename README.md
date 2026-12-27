# Meraki Dashboard integration for Home Assistant

[![HACS Default](https://img.shields.io/badge/HACS-Default-41BDF5.svg?style=flat-square)](https://github.com/hacs/integration)
[![GitHub Release](https://img.shields.io/github/release/rknightion/meraki-dashboard-ha.svg?style=flat-square)](https://github.com/rknightion/meraki-dashboard-ha/releases)
[![Tests](https://github.com/rknightion/meraki-dashboard-ha/actions/workflows/tests.yml/badge.svg)](https://github.com/rknightion/meraki-dashboard-ha/actions/workflows/tests.yml)
[![OpenSSF Scorecard](https://api.scorecard.dev/projects/github.com/rknightion/meraki-dashboard-ha/badge)](https://scorecard.dev/viewer/?uri=github.com/rknightion/meraki-dashboard-ha)
[![Documentation](https://img.shields.io/badge/docs-m7kni.io-003f40.svg?style=flat-square)](https://m7kni.io/meraki-dashboard-ha/)
[![Licence](https://img.shields.io/github/license/rknightion/meraki-dashboard-ha.svg?style=flat-square)](LICENSE)

Home Assistant custom integration (installable from the default HACS repository) for **Cisco Meraki MT environmental sensors** via the Meraki Dashboard API. It exposes temperature, humidity, air quality (CO2, PM2.5, PM10, TVOC, NO2, O3, IAQ), noise, water leak, door status, button presses, energy and MT40 power metrics as native Home Assistant devices and entities, with automatic multi-network discovery and optional 30-second fast refresh for MT15 and MT40 sensors.

**Scope:** MT environmental sensors only. If you need Prometheus metrics and Grafana alerting across MR, MS, MX, MV and MT devices, use [meraki-dashboard-exporter](https://github.com/rknightion/meraki-dashboard-exporter) instead - see [When to use this integration](https://m7kni.io/meraki-dashboard-ha/comparison/).

> [!WARNING]
> **Breaking change - v0.38.0 and later are MT-only.** Support for MR wireless access points, MS switches and MV cameras has been removed entirely. Upgrading automatically migrates your config entry to MT-only, removes non-MT devices and entities from the Home Assistant registries, and raises a repair notice in **Settings -> Repairs** ("Meraki Dashboard is now MT-only"). Your MT sensors and their history are not affected. If you rely on MR, MS or MV monitoring, do not upgrade until you have an alternative in place.
>
> **MT20/MT30 polling caveat:** Door (MT20) and button (MT30) events are surfaced by polling the Meraki API on your configured interval rather than by webhook. A brief button press or door open/close between polls can be missed or reported late.

## Quick start

### Prerequisites

- Home Assistant **2026.12.0** or newer (upgrade Home Assistant before updating the integration)
- Cisco Meraki Dashboard account with an organisation-level API key (Profile -> API access)
- At least one Meraki network with MT environmental sensors

### Install via HACS (recommended)

This integration is in the **default** HACS repository.
If you are new to HACS, [install and configure HACS](https://www.hacs.xyz/docs/use/download/prerequisites/) first.

[![Open your Home Assistant instance to install the Meraki Dashboard integration from HACS.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=rknightion&repository=meraki-dashboard-ha&category=integration)

1. Open **HACS** in the Home Assistant sidebar and search for **Meraki Dashboard**.
2. Open the integration, select **Download**, then restart Home Assistant.
3. Go to **Settings -> Devices & Services -> Add Integration** and search for **Meraki MT Sensors**.
4. Enter your Meraki API key (and choose a regional Dashboard base URL if needed).
5. Select your organisation, optionally narrow to specific MT devices, and confirm your polling intervals.

### Manual installation

1. Download the latest `meraki_dashboard.zip` release from [GitHub Releases](https://github.com/rknightion/meraki-dashboard-ha/releases/latest), verify its build provenance or SHA-256 checksum, and extract its contents into `custom_components/meraki_dashboard/` in your Home Assistant configuration directory:

```sh
wget https://github.com/rknightion/meraki-dashboard-ha/releases/latest/download/meraki_dashboard.zip
gh attestation verify meraki_dashboard.zip --repo rknightion/meraki-dashboard-ha
unzip meraki_dashboard.zip -d /config/custom_components/meraki_dashboard/
```

See [Getting started](https://m7kni.io/meraki-dashboard-ha/getting-started/#verify-the-release-archive) for offline bundle (`SHA256SUMS.intoto.jsonl`) and SHA-256 checksum (`SHA256SUMS`) verification commands.

2. Restart Home Assistant and add the integration under **Settings -> Devices & Services**.

## Architecture

A single organisation hub shares one cached organisation-wide sensor-readings call per refresh across every MT network hub, avoiding redundant API calls across multi-site organisations.

```mermaid
flowchart LR
    API["Meraki Dashboard API (Cloud)"] -->|"Org-wide readings + rate limiter"| OrgHub["Organization Hub (cache and diagnostics)"]
    OrgHub --> NetHub["Network Hubs (one per MT network)"]
    NetHub --> Entities["Home Assistant Entities (sensor, binary_sensor, event, button)"]
    NetHub -.->|"Optional 30s Action Batches (MT15 / MT40)"| API
```

See [Architecture](https://m7kni.io/meraki-dashboard-ha/architecture/) and [API optimisation](https://m7kni.io/meraki-dashboard-ha/api-optimization/) for coordinator, caching and rate-limiting details.

## Supported MT models

| Model | Type | Exposed metrics and entities | Fast refresh |
| --- | --- | --- | --- |
| MT10 | Temperature and humidity | Temperature, humidity, battery | No |
| MT11 | Temperature probe | External probe temperature, battery | No |
| MT12 | Water leak sensor | Water detection (`binary_sensor`), battery | No |
| MT14 | Indoor air quality | Temperature, humidity, PM2.5, TVOC, noise, battery | No |
| MT15 | Indoor air quality and CO2 | Temperature, humidity, CO2, PM2.5, TVOC, noise, IAQ, battery | Yes (30s) |
| MT20 | Open/close door sensor | Door status (`binary_sensor`, polled), battery | No |
| MT30 | Smart automation button | Button press (`event`, polled), battery | No |
| MT40 | Smart power controller | Real/apparent power, energy (`Wh`), voltage, current, frequency, power factor, downstream power, remote lockout switch | Yes (30s) |

MR wireless access points, MS switches and MV cameras are no longer supported (removed in v0.38.0).

### Key capabilities

- **Multi-network discovery:** Automatically discovers MT sensors across all networks in an organisation, with optional filtering to selected devices.
- **Device-centric entities:** Registers each physical MT sensor as a Home Assistant device across `sensor`, `binary_sensor`, `event` and `button` platforms, with stale-reading availability tracking.
- **MT15/MT40 fast refresh:** Optionally sends batched refresh commands via the Meraki Action Batches API every 30 seconds instead of waiting for Meraki's default 20-minute cadence.
- **Alert profiles and energy:** Exposes Meraki alert profile sensors (`alert_thresholds` and `threshold_exceeded`) and cumulative MT40 energy (`Wh`).
- **Minimal health diagnostics:** Keeps organisation and network diagnostic entities (API call counts, throttle state, device counts) for integration visibility.
- **Regional Dashboard support:** Supports regional Meraki Dashboard API base URLs in the config flow.

For the full generated entity reference and model details, see [Supported entities](https://m7kni.io/meraki-dashboard-ha/supported-entities/) and [Device support](https://m7kni.io/meraki-dashboard-ha/device-support/).

## Configuration options

After initial setup, select **Configure** on the integration entry to adjust:

- **Update interval:** How often to poll sensor readings.
- **Auto-discovery and discovery interval:** Whether and how often to scan for newly added MT devices.
- **MT15/MT40 fast refresh:** Enable or adjust the refresh command cadence for MT15 and MT40 devices.

Entity IDs follow `sensor.<device_name>_<metric>` and `binary_sensor.<device_name>_<metric>`, with `serial`, `model`, `network_id`, `network_name` and `last_reported_at` attributes where available. See [Getting started](https://m7kni.io/meraki-dashboard-ha/getting-started/) and [Entity naming](https://m7kni.io/meraki-dashboard-ha/supported-entities/#entity-naming).

## Examples

### Water leak automation (MT12)

```yaml
automation:
  - alias: "Basement water leak alert"
    trigger:
      - platform: state
        entity_id: binary_sensor.basement_mt12_water_detection
        to: "on"
    action:
      - service: notify.mobile_app
        data:
          title: "Water leak detected"
          message: "Water detected by the basement MT12 sensor."
```

### Dashboard card (MT15)

```yaml
type: entities
title: Office environment
entities:
  - entity: sensor.office_mt15_temperature
    name: Temperature
  - entity: sensor.office_mt15_humidity
    name: Humidity
  - entity: sensor.office_mt15_co2
    name: CO2
  - entity: sensor.office_mt15_indoor_air_quality
    name: Air quality
```

## Troubleshooting

### Enable debug logging

Add the following to `configuration.yaml` to inspect discovery, API calls, entity creation and update intervals:

```yaml
logger:
  default: warning
  logs:
    custom_components.meraki_dashboard: debug
```

### Common issues

- **No devices found:** Confirm the API key has organisation-level access, MT devices are online in Meraki Dashboard and they have reported data recently.
- **Authentication errors:** If Meraki rejects the API key during setup or polling, follow the Home Assistant reauthentication prompt to enter a valid key.
- **Connection errors:** Home Assistant retries setup automatically. If a poll fails, the integration keeps the previous readings, but entities may be unavailable until the next successful poll.
- **Missing sensor readings:** Entities are created only for metrics reported by that MT model; periodic metrics become unavailable if readings go stale.
- **Slow updates or missed door/button events:** Standard MT sensors report every 20 minutes by default, and MT20/MT30 events are polled rather than pushed. Lower the update interval or enable MT15/MT40 fast refresh where supported.
- **MR, MS or MV devices disappeared after upgrading:** Expected in v0.38.0 and later - see the breaking-change notice above and the repair notice in **Settings -> Repairs**.

See the [Troubleshooting guide](https://m7kni.io/meraki-dashboard-ha/troubleshooting/) and [FAQ](https://m7kni.io/meraki-dashboard-ha/faq/) for further guidance.

## Documentation and development

Full user documentation lives at [m7kni.io/meraki-dashboard-ha](https://m7kni.io/meraki-dashboard-ha/).

To contribute, follow [CONTRIBUTING.md](CONTRIBUTING.md) and the [Development guide](contributing/development.md) to set up Python 3.14, `uv` and `just`. Run `just setup` to install the locked tools and `just check` to run the same checks as CI. The test suite uses mocked Meraki responses and does not need an API key.

## Licence

Licensed under the Apache License 2.0 - see [LICENSE](LICENSE) for details.

## Disclaimer

This integration is not affiliated with, endorsed by, or sponsored by Cisco Systems, Inc. or Cisco Meraki. All product and company names are trademarks or registered trademarks of their respective holders.
