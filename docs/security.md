---
layout: default
title: Security
description: API key scope, credential storage, data flow, writes to the Dashboard, and how to report a vulnerability
kind: explanation
reader: operator
---

# Security

This page covers what the Meraki Dashboard integration needs access to, where it stores that
access, what leaves your Home Assistant instance, and - the question that matters most for blast
radius - whether it ever writes back to your Meraki organization.

## API key scope

The integration authenticates to the Meraki Dashboard API with a single API key, entered during
[setup](getting-started.md#configuration) and validated against `getOrganizations` before
anything else runs. The key needs **organization read access** to the organizations, networks,
and MT devices you want to monitor.

!!! warning "This integration is not strictly read-only"
    [Getting Started](getting-started.md#security-considerations) recommends using a read-only
    API key "where possible." Regular polling only needs read access. For read-only operation,
    disable MT15/MT40 fast refresh and leave MT40 outlet control off.

## MT40 outlet control can cut power

**Experimental, pending hardware testing.** Enabling
[outlet control](getting-started.md#mt40-outlet-control) adds an **Outlet** switch for each selected
MT40 with a serial number. Only enable it if it is safe for Home Assistant users and automations to
disconnect the attached equipment.

Turning the outlet on or off requires a key with write access. The integration sends
`enableDownstreamPower` or `disableDownstreamPower` to `POST /devices/{serial}/sensor/commands`.
It refuses to send a command unless one valid remote lockout reading confirms the physical lockout
is off. The reading must be no more than 60 minutes old or 60 seconds in the future. If Home
Assistant reports that lockout is on or unknown, check the physical lockout and wait for a fresh
reading. Home Assistant also reports an error if Dashboard refuses the command or cannot confirm
completion. Check API write access and the outlet before retrying: a pending command may still take
effect. The switch shows reported downstream power, so its state can lag until the next reading.
When the switch is available, its state is unknown if that reading is missing, duplicated, null or
outside the same time limits.

## MT fast refresh writes to the dashboard

For MT15 and MT40 devices only, the integration's fast refresh service issues a Meraki
**action batch** every 30 seconds: an authenticated `POST` to
`/organizations/{org_id}/actionBatches` with one `create` action per device against
`/devices/{serial}/sensor/commands`, body `{"operation": "refreshData"}`. This is a genuine write
against your Meraki organization - it triggers each MT15/MT40 device to take an immediate sensor
reading. It does not change device configuration, network settings, or any other Dashboard
resource. Fast refresh is independent of outlet control.
This write path only runs when MT15 or MT40 devices are present and fast refresh is active - see
[MT Fast Refresh Mode](device-support.md#mt-fast-refresh-mode-mt15-mt40-only).

## Where the API key is stored

Home Assistant stores the API key as plain text in the integration's config entry, not in
`configuration.yaml`. Backups that include your Home Assistant configuration can also contain the
key. Keep those backups private and enable backup encryption where available.
[Diagnostics downloads](#diagnostics-downloads) do not include the API key.

- Never share your API key in logs, screenshots, or issue reports.
- Consider IP restrictions on the API key at the Meraki Dashboard level if your Home Assistant
  instance has a stable egress address.
- Rotate the key via Settings → Devices & Services → Meraki Dashboard → Configure → *Update API
  Key* if you suspect it has leaked; this updates the stored credential without re-adding devices.

## What data leaves your Home Assistant instance

Only outbound calls to the Meraki Dashboard API (or your configured
[regional endpoint](getting-started.md#regional-api-endpoints)) - organization, network, and MT
sensor-reading data flows in; refresh and outlet commands flow out. The integration
does not call any third-party service, telemetry endpoint, or analytics platform. What you do with
the resulting entities (automations, external database exports, remote dashboards) is under your
control, not the integration's.

## Diagnostics downloads

Home Assistant's built-in diagnostics download (Settings → Devices & Services → Meraki Dashboard →
Download Diagnostics) reports device models and counts, entity counts, and whether the most recent
coordinator update succeeded. Hub labels let you match a hub to its coordinator within one report.
The download omits the API key and redacts the entry title, organisation and network names and IDs,
hub and coordinator names, and error details. Review the file before sharing it publicly.

## Logging

Standard operation logs at `INFO` and above; `DEBUG` logging (see
[Enable debug logging](troubleshooting.md#enable-debug-logging)) adds detailed API call and cache
information. The Meraki Python SDK and `urllib3`/`requests` libraries are suppressed to `ERROR`
level by default so their (more verbose, less curated) request logs don't appear at `INFO`. The
API key itself is never logged. Debug-level logs can include network names, device serials, and
device models as part of normal operational tracing - avoid pasting debug logs into public issue
reports without reviewing them first, and redact serials/network names if you'd rather not
disclose your topology.

## Reporting a vulnerability

This repository does not currently publish a `SECURITY.md`. Report a suspected vulnerability by
opening an issue on the
[GitHub issue tracker](https://github.com/rknightion/meraki-dashboard-ha/issues). For anything
you'd rather not disclose publicly before a fix ships, check whether the repository's **Security**
tab offers **Report a vulnerability** (GitHub private vulnerability reporting) before filing a
public issue.
