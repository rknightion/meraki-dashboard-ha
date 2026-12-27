---
layout: default
title: Home
description: Connect your Cisco Meraki Dashboard with Home Assistant for comprehensive monitoring of Meraki MT environmental sensors
image: assets/social-card.png
---

# Meraki Dashboard Home Assistant Integration

Connect your Cisco Meraki Dashboard with Home Assistant to monitor your Meraki MT environmental
sensors - all from your smart home automation platform.

!!! warning "Breaking change in v0.38.0"
    Version 0.38.0 is a **breaking release**. This integration now supports **only Meraki MT
    environmental sensors** — MR wireless access point, MS switch, and MV camera support has been
    **removed entirely**. Upgrading auto-migrates your configuration and removes any non-MT
    devices/entities, raising a repair notice in Settings → Repairs. See
    [Getting Started](getting-started.md) for details.

## What is this integration?

This custom integration provides real-time monitoring of your Cisco Meraki MT environmental
sensors directly within Home Assistant. Monitor temperature, humidity, air quality, and device
health across your entire Meraki organization.

## Quick start

Check the [Home Assistant requirements](getting-started.md#prerequisites) before you start.
{ #quickstart }

1. Get an API key from your [Meraki Dashboard](https://dashboard.meraki.com) profile
   under **API access**.
2. In Home Assistant, open **Settings > Marketplace** and
   [install Meraki Dashboard](getting-started.md#marketplace-installation).
   Restart Home Assistant if prompted.
3. If setup did not open, go to **Settings > Devices & services > Add integration** and
   search for **Meraki MT Sensors**.
4. Enter your API key and select your organisation. You can limit monitoring to specific MT devices.

## Key Features

- **🌡️ Environmental Monitoring**: Track temperature, humidity, CO2, air quality, and more from MT sensors
- **⚡ Ultra-Fast Updates**: 30-second refresh for MT15/MT40 devices with automatic refresh commands
- **🏢 Multi-Site Support**: Automatically organizes devices by network and location
- **⏱️ Smart Polling**: Device-specific update intervals optimized for MT sensors

## Supported Devices

- **MT Series**: Environmental sensors (MT10, MT12, MT14, MT15, MT20, MT30, MT40)

## Setup screens

Enter your Meraki API key and choose the API region for your Dashboard.

<img src="./images/setup1.png" alt="setup1" style="zoom:30%;" />

Select your organisation and the devices to monitor.

<img src="./images/setup2.png" alt="setup2" style="zoom:30%;" />

<img src="./images/setup3.png" alt="setup3" style="zoom:30%;" />

See [Getting started](getting-started.md) for manual installation, configuration and checks.
