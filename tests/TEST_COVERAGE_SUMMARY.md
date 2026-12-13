# MT test coverage summary

The integration serves Meraki MT environmental sensors. This page maps the polling and entity
contracts to their tests. It does not track test counts or coverage targets.

## Discovery and polling

The organisation hub fetches the latest readings across networks. Each network hub exposes only
its own devices, so a shared fetch must not mix readings between networks. The
[organisation polling tests](test_mt_organization_polling.py) put a device beyond the SDK's first
page and check both networks' readings from a single successful request. They also check that an
exhausted HTTP 429 retry fails the poll and that the next poll can serve readings again.

The [gateway connection tests](test_mt_gateway_connections.py) cover a separate data source.
Missing gateway data must not erase temperature readings or turn a missing signal strength into
zero.

## Entity coverage

The [sensor platform tests](test_sensor_platform_extended.py) and
[binary sensor platform tests](test_binary_sensor_extended.py) cover MT setup and state. The
[air quality](test_mt_air_quality_metrics.py) and [connectivity](test_mt_connectivity_entities.py)
tests check the factory entries and how values are handled for their metric families.

The [platform registration test](test_mt_entity_registration.py) checks the Home Assistant entity
registry when a discovered device reports no supported metrics. Last seen, signal strength and the
profile entities still register, but readings-based entities do not. The
[alert profile tests](test_mt_alert_profiles.py) cover assigned thresholds and comparisons. The
[Assurance tests](test_assurance_alerts.py) cover separate organisation-level alert sensors.

## Running the tests

```sh
just test filter="tests/test_mt_entity_registration.py tests/test_mt_organization_polling.py" </dev/null
```

Use [the builders](builders/) for synthetic inventory and readings. These tests replace the Meraki
SDK client at the boundary. They do not use a live organisation, validate the SDK's pagination
implementation or measure performance on hardware.
