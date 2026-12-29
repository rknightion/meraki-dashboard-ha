---
kind: guide
reader: operator
---

# Getting Started

This guide covers installing, configuring, and verifying the Meraki Dashboard Home Assistant integration so you can start monitoring your Cisco Meraki MT environmental sensors.

!!! warning "Breaking change in v0.38.0"
    Version 0.38.0 supports **only MT environmental sensors**. MR/MS/MV support has been removed.
    If you are upgrading from an earlier version, the integration automatically migrates your
    config entry to MT-only and removes any non-MT devices/entities, raising a repair notice in
    Settings → Repairs. See the [overview breaking-change notice](index.md) and [FAQ migration section](faq.md#migration-updates) for the full details.

## Prerequisites

Before you begin, ensure you have:

- Home Assistant 2026.12.0 or newer
- A Cisco Meraki Dashboard account with API access
- Your Meraki API key
- At least one Meraki organization with MT environmental sensors

Before updating the integration, upgrade Home Assistant to at least 2026.12.0. Earlier versions
are unsupported and the integration may fail to load.

## Installation

### Marketplace installation

Meraki Dashboard is in the built-in [Marketplace](https://www.home-assistant.io/integrations/marketplace/#installing-a-repository)
catalogue. You need Home Assistant administrator access to install it.
{ #installing-via-hacs-recommended }

1. Open **Settings > Marketplace**. On first use, read the community software warning
   and accept it if you want to proceed.
2. Search for **Meraki Dashboard** and open the `meraki-dashboard-ha` repository.
3. Select **Install**, check the version and select **Install** again.
4. Restart Home Assistant if prompted, then [configure Meraki MT Sensors](#configuration).

Marketplace updates appear under **Settings > Updates**.

### Manual Installation

1. Download `meraki_dashboard.zip` from the [latest GitHub release](https://github.com/rknightion/meraki-dashboard-ha/releases/latest)
2. Verify its build provenance or SHA-256 checksum (see below)
3. Extract the archive's contents into `custom_components/meraki_dashboard/` in your Home Assistant configuration directory
4. Restart Home Assistant

**Directory Structure:**
```text
custom_components/
└── meraki_dashboard/
    ├── __init__.py
    ├── manifest.json
    ├── config_flow.py
    └── ... (other files)
```

#### Verify the release archive

Each release attaches a SHA-256 checksum manifest (`SHA256SUMS`) and a build provenance bundle
(`SHA256SUMS.intoto.jsonl`) alongside `meraki_dashboard.zip`.

To verify with the GitHub CLI that `meraki_dashboard.zip` was built by this repository's
release workflow:

```sh
gh attestation verify meraki_dashboard.zip --repo rknightion/meraki-dashboard-ha
```

To verify offline using the provenance bundle attached to the release:

```sh
wget https://github.com/rknightion/meraki-dashboard-ha/releases/latest/download/SHA256SUMS.intoto.jsonl
gh attestation verify meraki_dashboard.zip --bundle SHA256SUMS.intoto.jsonl --repo rknightion/meraki-dashboard-ha
```

To verify only the SHA-256 checksum without `gh`:

```sh
wget https://github.com/rknightion/meraki-dashboard-ha/releases/latest/download/SHA256SUMS
sha256sum -c SHA256SUMS
```

## Configuration

### Obtaining Your Meraki API Key

1. **Get your Meraki API Key**:
   - Log in to the [Meraki Dashboard](https://dashboard.meraki.com)
   - Navigate to Organization → Settings
   - Under "Dashboard API access", enable API access
   - Generate a new API key

2. **Configure the Integration**:
   - If setup did not open automatically, go to **Settings > Devices & services > Add integration**
     and search for **Meraki MT Sensors**.
   - Enter your API key and choose your API region if it differs from the default.

### Organisation and sensor selection

After entering your API key:

1. Select the organisation you want to monitor.
2. If sensors were found, select specific MT sensors or leave the selection empty to monitor all of them.

You can change the selection under **Configure**. The picker includes discovered sensors even
when they were excluded from the current selection.
An organisation can only be configured once. If it is already configured, setup stops before
discovering its devices; use the existing integration entry to change its settings.

### Advanced Configuration Options

#### Scan Intervals

Configure how often the integration polls for updates:

| Device Type | Default Scan Interval |
|---|---|
| MT (Environmental Sensors) | 30 seconds |

An update interval chosen during setup applies to network hubs that do not have a per-hub override.
To change the polling interval for an individual network hub, set its scan interval under **Configure**.
On the network selection screen, choose a network to change its auto-discovery and intervals.
After configuring your networks, choose **Finish (no more networks)** and submit the form to save
all pending changes. Closing the flow before then discards them.

#### Regional API Endpoints

If you're using a regional Meraki dashboard:

| Region | API Endpoint |
|---|---|
| Global (default) | `https://api.meraki.com/api/v1` |
| Canada | `https://api.meraki.ca/api/v1` |
| China | `https://api.meraki.cn/api/v1` |
| India | `https://api.meraki.in/api/v1` |
| US Government | `https://api.gov-meraki.com/api/v1` |

#### Device Discovery

- **Auto-discovery**: Automatically detect new MT sensors on existing network hubs and register
  their entities without reloading the integration.
- **Discovery interval**: How often to check for new devices (default: 1 hour).
- **Discover devices**: Check existing network hubs and previously empty networks in the
  organisation on demand, even when auto-discovery is off, creating any new network hub and
  entities without reloading. Repeated presses within 30 seconds are skipped, and concurrent
  presses share one discovery pass. See
  [adding devices or networks](faq.md#what-if-i-add-new-devices-or-networks) for device selection
  and newly created Meraki networks.

#### Alert profile cache

Under **Configure**, the cache settings control MT alert profile requests:

| Setting | Default | Meaning |
|---|---|---|
| `standard_cache_ttl` | 15 minutes | Wait before retrying unavailable profiles. |
| `extended_cache_ttl` | 30 minutes | Cache successfully fetched profiles. |

Longer cache durations delay retries or visibility of profile changes. The former long cache TTL
control is no longer used; adjust the two settings above instead.

#### MT40 outlet control

Under **Configure**, use the experimental outlet control option for selected MT40 devices:

| Setting | Default | Meaning |
|---|---|---|
| `mt40_outlet_control` | Off | **Allow MT40 outlet switching (experimental, requires write access)**. |

Turning this option off removes the Outlet switches for that integration entry when it reloads.
MT40 monitoring continues without outlet control.

See [MT40 outlet control](security.md#mt40-outlet-control-can-cut-power) for access requirements,
operation and safety considerations.

#### Updating the API key

Under **Configure**, select **Update API Key** and enter a key with access to the configured
organisation. The integration validates it before saving the key and other edits made on the
options screen. If validation fails, the existing key and options remain in place.

## Post-Installation Verification

After installation and configuration:

1. Check the Home Assistant logs for any errors
2. Confirm the integration appears in your integrations list
3. Verify entities are being created for your devices
4. Go to Settings → Devices & Services to see your Meraki hubs

## Performance Optimization

### API Call Optimization

The integration uses intelligent caching and batching:

- Discovery and sensor readings use caches shared across network hubs; see
  [API Optimization](api-optimization.md#tiered-refresh-system)
- Device-specific scan intervals optimize API usage

### Entity Management

- Known MT models create all model-supported entities at setup (see [Entity Creation](device-support.md#entity-creation))
- Unused entities can be disabled in the UI
- Network-level aggregation sensors available

## Security Considerations

- API keys are stored securely in Home Assistant
- Never share your API key in logs or screenshots
- Use read-only API keys when possible
- Consider IP restrictions on your Meraki API key

## Troubleshooting

### Common Issues

**Invalid API Key:**
- Verify key is correct and has proper permissions

**No Organizations Found:**
- Check API key permissions

**Missing Devices:**
- Ensure devices are online and accessible

**Rate Limiting:**
- Adjust scan intervals if hitting API limits

**Integration not loading:**
- Check Home Assistant logs for errors
- Verify your Meraki API key and permissions
- Ensure network connectivity to the Meraki Dashboard API

### Getting Help

If you encounter issues:

- Check the [FAQ](faq.md) for common problems
- Review the Home Assistant logs
- Ensure your API key has the correct permissions
- Verify network connectivity to the Meraki Dashboard API

## Next Steps

- [Device Support](device-support.md) - Learn about supported devices, metrics, and MT fast refresh
- [API Optimization](api-optimization.md) - Performance and optimization details
- [FAQ](faq.md) - Common questions and detailed troubleshooting
- [Contributing](https://github.com/rknightion/meraki-dashboard-ha/blob/main/CONTRIBUTING.md) - Working on the integration
