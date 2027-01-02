---
layout: default
title: Changelog
description: Release history and changelog for the Meraki Dashboard Home Assistant Integration
---

# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.43.5](https://github.com/rknightion/meraki-dashboard-ha/compare/v0.43.4...v0.43.5) (2027-01-02)


### Miscellaneous Chores

* **ci:** retire the trigger-docs-sync workflow ([#944](https://github.com/rknightion/meraki-dashboard-ha/issues/944)) ([5620fed](https://github.com/rknightion/meraki-dashboard-ha/commit/5620fedbf92686f6f34191fb3ed33cf63919679b))
* **deps:** update rknightion/.github action to v1.70.0 ([#923](https://github.com/rknightion/meraki-dashboard-ha/issues/923)) ([832265c](https://github.com/rknightion/meraki-dashboard-ha/commit/832265c0eb2958b20262e4dd80a79d9fefe24fa7))
* **deps:** update rknightion/.github action to v1.71.0 ([#932](https://github.com/rknightion/meraki-dashboard-ha/issues/932)) ([2ca5411](https://github.com/rknightion/meraki-dashboard-ha/commit/2ca541112d7284af7d4a3c23e754f8f89e24d480))
* **deps:** update rknightion/.github action to v1.72.0 ([#935](https://github.com/rknightion/meraki-dashboard-ha/issues/935)) ([82fd0cc](https://github.com/rknightion/meraki-dashboard-ha/commit/82fd0cc5e7788e2ab49a21ff0440a03b56b1fa03))
* **deps:** update rknightion/.github action to v1.72.1 ([#942](https://github.com/rknightion/meraki-dashboard-ha/issues/942)) ([9dab14a](https://github.com/rknightion/meraki-dashboard-ha/commit/9dab14ad90649c4c7d6e91c561a5016882a21fde))
* **deps:** update tufin/oasdiff docker tag to v1.47.0 ([#940](https://github.com/rknightion/meraki-dashboard-ha/issues/940)) ([0256d52](https://github.com/rknightion/meraki-dashboard-ha/commit/0256d52d1feb1cd932277570e7b596db5cb9904e))
* **vended:** sync from rknightion/.github main ([#943](https://github.com/rknightion/meraki-dashboard-ha/issues/943)) ([2100347](https://github.com/rknightion/meraki-dashboard-ha/commit/2100347cb199621c6e7e879a997297a5988fd907))
* **vended:** sync from rknightion/.github main ([#945](https://github.com/rknightion/meraki-dashboard-ha/issues/945)) ([b0039ca](https://github.com/rknightion/meraki-dashboard-ha/commit/b0039ca5fd2fbf8885c243e99e0e1921b79a0292))

## [0.43.4](https://github.com/rknightion/meraki-dashboard-ha/compare/v0.43.3...v0.43.4) (2026-12-30)


### Bug Fixes

* retain regional setup and alert state through partial responses ([#929](https://github.com/rknightion/meraki-dashboard-ha/issues/929)) ([48c94d4](https://github.com/rknightion/meraki-dashboard-ha/commit/48c94d4bddb7c574a1e485b73ad70529ad77188e))

## [0.43.3](https://github.com/rknightion/meraki-dashboard-ha/compare/v0.43.2...v0.43.3) (2026-12-29)


### Miscellaneous Chores

* **vended:** sync from rknightion/.github main ([#921](https://github.com/rknightion/meraki-dashboard-ha/issues/921)) ([0667db2](https://github.com/rknightion/meraki-dashboard-ha/commit/0667db24f666254e0c7b5c13070fcfed4ebdab6f))

## [0.43.2](https://github.com/rknightion/meraki-dashboard-ha/compare/v0.43.1...v0.43.2) (2026-12-29)


### Bug Fixes

* cache gateway diagnostics separately from live MT readings ([#913](https://github.com/rknightion/meraki-dashboard-ha/issues/913)) ([ffc4a4f](https://github.com/rknightion/meraki-dashboard-ha/commit/ffc4a4f6dbca5d5abf0f2e5ca6fd6ae3aeae1f49))
* explain outlet control and when network options are saved ([#911](https://github.com/rknightion/meraki-dashboard-ha/issues/911)) ([ce03aef](https://github.com/rknightion/meraki-dashboard-ha/commit/ce03aefa31b2a2689973b8cd2ca0821ca480c1fd))
* register MT air-quality sensors when the device reports a reading ([#915](https://github.com/rknightion/meraki-dashboard-ha/issues/915)) ([42c08b4](https://github.com/rknightion/meraki-dashboard-ha/commit/42c08b4b8701115fd75f1d518854f202a2d44883))
* remove MT40 outlet switches when control is disabled ([#912](https://github.com/rknightion/meraki-dashboard-ha/issues/912)) ([b3c6dc8](https://github.com/rknightion/meraki-dashboard-ha/commit/b3c6dc8c8e24e2b119800dd64094318727561d29))
* report access errors and detect duplicate organisations before discovery ([#914](https://github.com/rknightion/meraki-dashboard-ha/issues/914)) ([a12172a](https://github.com/rknightion/meraki-dashboard-ha/commit/a12172a48548a30ae6bd089ade785bf6141be20e))


### Documentation

* install Meraki Dashboard from the Home Assistant Marketplace ([#889](https://github.com/rknightion/meraki-dashboard-ha/issues/889)) ([9dda2cc](https://github.com/rknightion/meraki-dashboard-ha/commit/9dda2cc21300cbebef5cfb180ff4b5feb7a1baa2))
* refresh documentation for changes since v0.43.1 ([#920](https://github.com/rknightion/meraki-dashboard-ha/issues/920)) ([da6756a](https://github.com/rknightion/meraki-dashboard-ha/commit/da6756ada84ae71a1c97df2a683806dccf0fb435))
* update HACS installation steps ([#887](https://github.com/rknightion/meraki-dashboard-ha/issues/887)) ([773db74](https://github.com/rknightion/meraki-dashboard-ha/commit/773db744c1782e4785161d1906fd6e4b82862ceb))


### Miscellaneous Chores

* **deps:** lock file maintenance ([#890](https://github.com/rknightion/meraki-dashboard-ha/issues/890)) ([a7b394b](https://github.com/rknightion/meraki-dashboard-ha/commit/a7b394b0f9f6ae4603077c4d919eae7229a70fd5))
* **deps:** update homeassistant to v2026.12.4 ([#900](https://github.com/rknightion/meraki-dashboard-ha/issues/900)) ([1f77874](https://github.com/rknightion/meraki-dashboard-ha/commit/1f77874aaae3727a7501dc17d9a7eb10c325a26c))
* **deps:** update rknightion/.github action to v1.69.10 ([#896](https://github.com/rknightion/meraki-dashboard-ha/issues/896)) ([d870488](https://github.com/rknightion/meraki-dashboard-ha/commit/d870488a31edd699a993396d63bb564c53c6d966))
* **deps:** update rknightion/.github action to v1.69.11 ([#897](https://github.com/rknightion/meraki-dashboard-ha/issues/897)) ([40237d5](https://github.com/rknightion/meraki-dashboard-ha/commit/40237d51253f52c50ba427c05e37a896c0040b78))
* **deps:** update rknightion/.github action to v1.69.12 ([#899](https://github.com/rknightion/meraki-dashboard-ha/issues/899)) ([18e3618](https://github.com/rknightion/meraki-dashboard-ha/commit/18e3618c1cd6bf7461b8619c627efcc1d48ab9ce))
* **deps:** update rknightion/.github action to v1.69.13 ([#901](https://github.com/rknightion/meraki-dashboard-ha/issues/901)) ([bc4177b](https://github.com/rknightion/meraki-dashboard-ha/commit/bc4177be5883ff6603c496079fcf5e7f961612dd))
* **deps:** update rknightion/.github action to v1.69.4 ([#882](https://github.com/rknightion/meraki-dashboard-ha/issues/882)) ([d70145c](https://github.com/rknightion/meraki-dashboard-ha/commit/d70145ca8d8edb2c90cf8e1178b0fa6a0bb200bf))
* **deps:** update rknightion/.github action to v1.69.5 ([#884](https://github.com/rknightion/meraki-dashboard-ha/issues/884)) ([b28c2ea](https://github.com/rknightion/meraki-dashboard-ha/commit/b28c2ea1a5058eb97b95772358915b05b7361e96))
* **deps:** update rknightion/.github action to v1.69.7 ([#885](https://github.com/rknightion/meraki-dashboard-ha/issues/885)) ([5089f44](https://github.com/rknightion/meraki-dashboard-ha/commit/5089f44ff873121a2695e683247de3b0bb8a1634))
* **deps:** update rknightion/.github action to v1.69.8 ([#886](https://github.com/rknightion/meraki-dashboard-ha/issues/886)) ([421e890](https://github.com/rknightion/meraki-dashboard-ha/commit/421e890bb918e10e6fbe3756e75cc9e43317e495))
* **vended:** sync from rknightion/.github main ([#898](https://github.com/rknightion/meraki-dashboard-ha/issues/898)) ([bf44e2c](https://github.com/rknightion/meraki-dashboard-ha/commit/bf44e2c58485379a91b33b566854db3715e6198b))
* **vended:** sync from rknightion/.github main ([#910](https://github.com/rknightion/meraki-dashboard-ha/issues/910)) ([adde97e](https://github.com/rknightion/meraki-dashboard-ha/commit/adde97ef23e5eafe27bbefd471ba7287edeb0d58))


### Code Refactoring

* remove unused integration symbols and redundant registry lookups ([#917](https://github.com/rknightion/meraki-dashboard-ha/issues/917)) ([8d6ab7c](https://github.com/rknightion/meraki-dashboard-ha/commit/8d6ab7c75cbde21cb020a74d312d15d190ca2613))
* remove write-only MT refresh failure counters ([#919](https://github.com/rknightion/meraki-dashboard-ha/issues/919)) ([16194c2](https://github.com/rknightion/meraki-dashboard-ha/commit/16194c2c9ee4992213d786a463086603650a8c2e))

## [0.43.1](https://github.com/rknightion/meraki-dashboard-ha/compare/v0.43.0...v0.43.1) (2026-12-27)


### Bug Fixes

* **config-flow:** add minute units to setup intervals and organization_name to reauth descriptions ([#876](https://github.com/rknightion/meraki-dashboard-ha/issues/876)) ([1c1d47d](https://github.com/rknightion/meraki-dashboard-ha/commit/1c1d47d73523c62f5066cce2e24fbbc36c6bdc31))
* **discovery:** enforce 30s org throttle and reuse single snapshot across manual discovery ([#879](https://github.com/rknightion/meraki-dashboard-ha/issues/879)) ([6e07325](https://github.com/rknightion/meraki-dashboard-ha/commit/6e073255495269eb01cf4a386e436564fba02400))

## [0.43.0](https://github.com/rknightion/meraki-dashboard-ha/compare/v0.42.0...v0.43.0) (2026-12-27)


### Features

* add opt-in MT40 outlet control ([#815](https://github.com/rknightion/meraki-dashboard-ha/issues/815)) ([7a0a7c2](https://github.com/rknightion/meraki-dashboard-ha/commit/7a0a7c27b075cb761b55bca08ea70a746ef48cde))
* **mt:** register Home Assistant entities dynamically for newly discovered MT sensors ([#839](https://github.com/rknightion/meraki-dashboard-ha/issues/839)) ([75c6ca7](https://github.com/rknightion/meraki-dashboard-ha/commit/75c6ca77f43d6e6be27b898d5746478a7f968bd0))


### Bug Fixes

* **api:** deliver SDK-side cancellation to queued API callers ([#852](https://github.com/rknightion/meraki-dashboard-ha/issues/852)) ([9aad1c2](https://github.com/rknightion/meraki-dashboard-ha/commit/9aad1c25ef4af07db8666f191977b2809293973b))
* detect coroutine functions without deprecated asyncio api ([#826](https://github.com/rknightion/meraki-dashboard-ha/issues/826)) ([03f8287](https://github.com/rknightion/meraki-dashboard-ha/commit/03f8287fa8bcc8bcafd4e15b539446d522ccf136))
* **device-registry:** resolve registered parent via_device_id instead of deprecated via_device ([#834](https://github.com/rknightion/meraki-dashboard-ha/issues/834)) ([3cc54ab](https://github.com/rknightion/meraki-dashboard-ha/commit/3cc54ab30a34a8d563b9b30154ff9525e4b92999))
* **diagnostics:** report the coordinator update outcome ([#802](https://github.com/rknightion/meraki-dashboard-ha/issues/802)) ([2a8e1c0](https://github.com/rknightion/meraki-dashboard-ha/commit/2a8e1c0eb4b836acfb0403e92b0b19e78557679a))
* **docs:** derive supported device types from integration constants ([#873](https://github.com/rknightion/meraki-dashboard-ha/issues/873)) ([3501fc9](https://github.com/rknightion/meraki-dashboard-ha/commit/3501fc992f75156909629b73f627662192e36498))
* honour setup scan interval when no per-hub override is set ([#854](https://github.com/rknightion/meraki-dashboard-ha/issues/854)) ([8abea7c](https://github.com/rknightion/meraki-dashboard-ha/commit/8abea7cd705ce343541ba189cd3dbf7fd3d5e67c))
* **hubs:** align discovery cache expiry with interval start ([#857](https://github.com/rknightion/meraki-dashboard-ha/issues/857)) ([aa8664c](https://github.com/rknightion/meraki-dashboard-ha/commit/aa8664c3a9ee457de67fe37f1933e4bd3c621dd2))
* **hub:** stabilise network hub entity unique IDs across network renames ([#841](https://github.com/rknightion/meraki-dashboard-ha/issues/841)) ([524fc88](https://github.com/rknightion/meraki-dashboard-ha/commit/524fc88f7fa3bc5ef2f841650b1d39a7d1f0ba93))
* **i18n:** localise options flow strings and remove stale multi-device locale copy ([#845](https://github.com/rknightion/meraki-dashboard-ha/issues/845)) ([9f4984b](https://github.com/rknightion/meraki-dashboard-ha/commit/9f4984b80df6c53780b531b073c9987e769877cc))
* keep sensor choices and pending edits through options changes ([#809](https://github.com/rknightion/meraki-dashboard-ha/issues/809)) ([443af21](https://github.com/rknightion/meraki-dashboard-ha/commit/443af215193d04cc812868807102573ef72ea536))
* **mt:** create all model-supported entities for known MT models on partial first poll ([#838](https://github.com/rknightion/meraki-dashboard-ha/issues/838)) ([13cdf70](https://github.com/rknightion/meraki-dashboard-ha/commit/13cdf70973da62f417d7ec073e7d52242d2c0516))
* **mt:** invalidate cached alert profile entries on config entry unload/reload ([#835](https://github.com/rknightion/meraki-dashboard-ha/issues/835)) ([2912894](https://github.com/rknightion/meraki-dashboard-ha/commit/29128942052d041cc53f3404a59618114c2851b5))
* **mt:** retain event and config binary sensor availability when omitted ([#865](https://github.com/rknightion/meraki-dashboard-ha/issues/865)) ([73e0fdc](https://github.com/rknightion/meraki-dashboard-ha/commit/73e0fdc33d9f1a7164bbf49ea557dbcb8d4248fd))
* **mt:** route fast-refresh action batches through org hub rate limiter and SDK session ([#869](https://github.com/rknightion/meraki-dashboard-ha/issues/869)) ([e8943ad](https://github.com/rknightion/meraki-dashboard-ha/commit/e8943ad294f6dae4168ecde035549f13d90f381d))
* **pre-commit:** drop global files filter and scope hooks ([#863](https://github.com/rknightion/meraki-dashboard-ha/issues/863)) ([2915952](https://github.com/rknightion/meraki-dashboard-ha/commit/2915952347e23f46e0f4d214d54f2ba2351e3f6e))
* **release:** keep installation notes stable across reruns ([#805](https://github.com/rknightion/meraki-dashboard-ha/issues/805)) ([f75431c](https://github.com/rknightion/meraki-dashboard-ha/commit/f75431cfe664a69059fc5f658ac7d80cacb5c1ac))
* restore native reauthentication and retry failed readings ([#803](https://github.com/rknightion/meraki-dashboard-ha/issues/803)) ([d366d29](https://github.com/rknightion/meraki-dashboard-ha/commit/d366d29409cddbec76173d60b8843f4ee54b6300))
* share organisation polling and honour retry delays ([#807](https://github.com/rknightion/meraki-dashboard-ha/issues/807)) ([bd33516](https://github.com/rknightion/meraki-dashboard-ha/commit/bd33516a5027b410562c7b51d8ed2b0365906eeb))
* use supported Home Assistant concentration units ([#827](https://github.com/rknightion/meraki-dashboard-ha/issues/827)) ([800cf43](https://github.com/rknightion/meraki-dashboard-ha/commit/800cf43a3b2593a630be27a3abff44be5f795d0c))


### Performance Improvements

* avoid device registry scans during sensor polling ([#814](https://github.com/rknightion/meraki-dashboard-ha/issues/814)) ([480f94b](https://github.com/rknightion/meraki-dashboard-ha/commit/480f94b2228dae8013ffa7ea0ad3eca12ebd6be7))


### Documentation

* align MT-only breaking-change references with v0.38.0 ([#760](https://github.com/rknightion/meraki-dashboard-ha/issues/760)) ([25d4dd9](https://github.com/rknightion/meraki-dashboard-ha/commit/25d4dd9ba85543aaa9d022d54e7012e1db31db14))
* **entities:** include MT40 outlet switch in generated entity reference ([#843](https://github.com/rknightion/meraki-dashboard-ha/issues/843)) ([0a46689](https://github.com/rknightion/meraki-dashboard-ha/commit/0a4668974d85e1267ff370a2651937e209bc2271))
* keep diagram labels readable in dark mode ([#718](https://github.com/rknightion/meraki-dashboard-ha/issues/718)) ([3637f1f](https://github.com/rknightion/meraki-dashboard-ha/commit/3637f1f974327379967523b79d56ccdd794f7782))
* keep project-specific checks and remove repeated instructions ([#727](https://github.com/rknightion/meraki-dashboard-ha/issues/727)) ([5f04870](https://github.com/rknightion/meraki-dashboard-ha/commit/5f04870e5b3bf05dc7d8736648ed5c3733369d85))
* optimise README and visuals for GitHub discoverability ([#757](https://github.com/rknightion/meraki-dashboard-ha/issues/757)) ([9fa6b75](https://github.com/rknightion/meraki-dashboard-ha/commit/9fa6b75cdbb185d264ff360112bfc8a864b9b1e6))
* refresh documentation for changes since 6fec1d163456 ([#825](https://github.com/rknightion/meraki-dashboard-ha/issues/825)) ([b04716e](https://github.com/rknightion/meraki-dashboard-ha/commit/b04716e3bbe130b704df16b4a48f478e2e9f030c))
* refresh documentation for changes since 88a70c4cec82 ([#849](https://github.com/rknightion/meraki-dashboard-ha/issues/849)) ([e2bb08b](https://github.com/rknightion/meraki-dashboard-ha/commit/e2bb08b553bc36356ef9d3140176e52472b35039))
* refresh documentation for changes since b04716e3bbe1 ([#837](https://github.com/rknightion/meraki-dashboard-ha/issues/837)) ([88a70c4](https://github.com/rknightion/meraki-dashboard-ha/commit/88a70c4cec82e50fe55ed4f718f65f08fc51f62e))
* refresh documentation for changes since f0ffd5b0bf03 ([#816](https://github.com/rknightion/meraki-dashboard-ha/issues/816)) ([6fec1d1](https://github.com/rknightion/meraki-dashboard-ha/commit/6fec1d163456f8274ee68d63759ca7e8bde52b7c))
* refresh documentation for changes since v0.42.0 ([#808](https://github.com/rknightion/meraki-dashboard-ha/issues/808)) ([f0ffd5b](https://github.com/rknightion/meraki-dashboard-ha/commit/f0ffd5b0bf03b6b586bbab236f59999b10b956f4))
* render model intervals as a table and repair support links ([#717](https://github.com/rknightion/meraki-dashboard-ha/issues/717)) ([0b82ae5](https://github.com/rknightion/meraki-dashboard-ha/commit/0b82ae5515f7f3d4ff044a4513ada41334169730))


### Miscellaneous Chores

* **deps:** lock file maintenance ([#713](https://github.com/rknightion/meraki-dashboard-ha/issues/713)) ([344485b](https://github.com/rknightion/meraki-dashboard-ha/commit/344485b9870a892f7abe81331f28684f9363fd89))
* **deps:** lock file maintenance ([#715](https://github.com/rknightion/meraki-dashboard-ha/issues/715)) ([9b0363e](https://github.com/rknightion/meraki-dashboard-ha/commit/9b0363e6803b12dd957e4a2ac15e9b33f61b0b1a))
* **deps:** lock file maintenance ([#716](https://github.com/rknightion/meraki-dashboard-ha/issues/716)) ([c8f6d77](https://github.com/rknightion/meraki-dashboard-ha/commit/c8f6d77022beddc91e3e87393fb2153057b81589))
* **deps:** lock file maintenance ([#761](https://github.com/rknightion/meraki-dashboard-ha/issues/761)) ([97c8c77](https://github.com/rknightion/meraki-dashboard-ha/commit/97c8c77e53821a817fc63b766f95af1eda058729))
* **deps:** lock file maintenance, hold habluetooth below 10 ([#762](https://github.com/rknightion/meraki-dashboard-ha/issues/762)) ([b2c005b](https://github.com/rknightion/meraki-dashboard-ha/commit/b2c005b8e67d8333515f4b3b6986d34611d58d37))
* **deps:** update codecov/codecov-action action to v7.2.0 ([#798](https://github.com/rknightion/meraki-dashboard-ha/issues/798)) ([0f71fb8](https://github.com/rknightion/meraki-dashboard-ha/commit/0f71fb895c23decc0abd1f0ca325b63cca318aff))
* **deps:** update dependency just to v1.60.0 ([#753](https://github.com/rknightion/meraki-dashboard-ha/issues/753)) ([972628b](https://github.com/rknightion/meraki-dashboard-ha/commit/972628b4eb10158c99cf61809030ac8464261cad))
* **deps:** update dependency ruff to v0.17.8 ([#741](https://github.com/rknightion/meraki-dashboard-ha/issues/741)) ([8cab57e](https://github.com/rknightion/meraki-dashboard-ha/commit/8cab57e33836d60db16ff2f84d2689040ab985b9))
* **deps:** update dependency ty to v1.5.0 ([#737](https://github.com/rknightion/meraki-dashboard-ha/issues/737)) ([d481617](https://github.com/rknightion/meraki-dashboard-ha/commit/d481617f9b7b94bc625f8aebefbebde5348e7f01))
* **deps:** update googleapis/release-please-action action to v5.0.3 ([#719](https://github.com/rknightion/meraki-dashboard-ha/issues/719)) ([6e3f700](https://github.com/rknightion/meraki-dashboard-ha/commit/6e3f7002c1b8c9bbabe0fab35b77c807dea109bc))
* **deps:** update googleapis/release-please-action action to v5.0.4 ([#743](https://github.com/rknightion/meraki-dashboard-ha/issues/743)) ([c2f9a4f](https://github.com/rknightion/meraki-dashboard-ha/commit/c2f9a4f00869574cc6740295f172c89b7ebf96fd))
* **deps:** update homeassistant and pytest-homeassistant to v2026.12.3 ([#754](https://github.com/rknightion/meraki-dashboard-ha/issues/754)) ([cd2be3f](https://github.com/rknightion/meraki-dashboard-ha/commit/cd2be3f428ffdbfb10379c541b840f35b983e100))
* **deps:** update rknightion/.github action to v1.50.1 ([#720](https://github.com/rknightion/meraki-dashboard-ha/issues/720)) ([013c910](https://github.com/rknightion/meraki-dashboard-ha/commit/013c9105f77a850f5de4ddedf7b8b5912c34263d))
* **deps:** update rknightion/.github action to v1.50.1 ([#721](https://github.com/rknightion/meraki-dashboard-ha/issues/721)) ([cbd1304](https://github.com/rknightion/meraki-dashboard-ha/commit/cbd1304c09eb5326cecc86a0a3996cf6c063fa6a))
* **deps:** update rknightion/.github action to v1.50.2 ([#723](https://github.com/rknightion/meraki-dashboard-ha/issues/723)) ([568b441](https://github.com/rknightion/meraki-dashboard-ha/commit/568b441bbaaf20a1db57f33107fb540058688ee2))
* **deps:** update rknightion/.github action to v1.50.2 ([#724](https://github.com/rknightion/meraki-dashboard-ha/issues/724)) ([8744f0b](https://github.com/rknightion/meraki-dashboard-ha/commit/8744f0b3adc3ac8e89f68af9ebfd66d57b083f26))
* **deps:** update rknightion/.github action to v1.50.3 ([#728](https://github.com/rknightion/meraki-dashboard-ha/issues/728)) ([6d2feae](https://github.com/rknightion/meraki-dashboard-ha/commit/6d2feae7827a7219c06d7a7394992738ede1b5c9))
* **deps:** update rknightion/.github action to v1.50.3 ([#729](https://github.com/rknightion/meraki-dashboard-ha/issues/729)) ([50e57c3](https://github.com/rknightion/meraki-dashboard-ha/commit/50e57c3a786bb4346a3ac7e2057aea1fea368989))
* **deps:** update rknightion/.github action to v1.50.4 ([#732](https://github.com/rknightion/meraki-dashboard-ha/issues/732)) ([a841e5d](https://github.com/rknightion/meraki-dashboard-ha/commit/a841e5d72ac1a7f1f57e3aa2b3fc1c8b4e83898f))
* **deps:** update rknightion/.github action to v1.50.4 ([#733](https://github.com/rknightion/meraki-dashboard-ha/issues/733)) ([94d2725](https://github.com/rknightion/meraki-dashboard-ha/commit/94d27257dbaf2f9a8d6aa588696c909307f582c4))
* **deps:** update rknightion/.github action to v1.50.5 ([#738](https://github.com/rknightion/meraki-dashboard-ha/issues/738)) ([7822914](https://github.com/rknightion/meraki-dashboard-ha/commit/7822914712f23f9a354c49585aae305cf28617f3))
* **deps:** update rknightion/.github action to v1.50.5 ([#739](https://github.com/rknightion/meraki-dashboard-ha/issues/739)) ([6540da8](https://github.com/rknightion/meraki-dashboard-ha/commit/6540da86f753e442e4303c0d66cfb9c3f3b0841e))
* **deps:** update rknightion/.github action to v1.50.6 ([#744](https://github.com/rknightion/meraki-dashboard-ha/issues/744)) ([3f93757](https://github.com/rknightion/meraki-dashboard-ha/commit/3f937573c6f6852d5d038da86bca23f59e900c9d))
* **deps:** update rknightion/.github action to v1.50.6 ([#745](https://github.com/rknightion/meraki-dashboard-ha/issues/745)) ([770aac0](https://github.com/rknightion/meraki-dashboard-ha/commit/770aac0cbf4dc668eab746a95dfa312e4053a58a))
* **deps:** update rknightion/.github action to v1.51.0 ([#747](https://github.com/rknightion/meraki-dashboard-ha/issues/747)) ([a570223](https://github.com/rknightion/meraki-dashboard-ha/commit/a5702238ab989edec22af03a6c6df98b7c5ecf60))
* **deps:** update rknightion/.github action to v1.51.0 ([#748](https://github.com/rknightion/meraki-dashboard-ha/issues/748)) ([e97f4b8](https://github.com/rknightion/meraki-dashboard-ha/commit/e97f4b8a5211c19c90f797b18a6c233acf89f9f7))
* **deps:** update rknightion/.github action to v1.52.0 ([#749](https://github.com/rknightion/meraki-dashboard-ha/issues/749)) ([7efe287](https://github.com/rknightion/meraki-dashboard-ha/commit/7efe2879cc9a4b4c9cf86e7ab99afe607233a8f9))
* **deps:** update rknightion/.github action to v1.52.0 ([#750](https://github.com/rknightion/meraki-dashboard-ha/issues/750)) ([ab07059](https://github.com/rknightion/meraki-dashboard-ha/commit/ab070599668caca1711ade39d11d917525702e17))
* **deps:** update rknightion/.github action to v1.52.2 ([#755](https://github.com/rknightion/meraki-dashboard-ha/issues/755)) ([68291e2](https://github.com/rknightion/meraki-dashboard-ha/commit/68291e28f707f803198d3318658137c670f88f03))
* **deps:** update rknightion/.github action to v1.52.2 ([#756](https://github.com/rknightion/meraki-dashboard-ha/issues/756)) ([383c1f6](https://github.com/rknightion/meraki-dashboard-ha/commit/383c1f69619fff24f842bedafda66368f041c577))
* **deps:** update rknightion/.github action to v1.52.3 ([#758](https://github.com/rknightion/meraki-dashboard-ha/issues/758)) ([100c826](https://github.com/rknightion/meraki-dashboard-ha/commit/100c826bcdda08d92d4337b203711ec1de6146bb))
* **deps:** update rknightion/.github action to v1.52.3 ([#759](https://github.com/rknightion/meraki-dashboard-ha/issues/759)) ([1898fc2](https://github.com/rknightion/meraki-dashboard-ha/commit/1898fc2253153fb9edd6dfd678d1aff7f0f7ed46))
* **deps:** update rknightion/.github action to v1.53.0 ([#763](https://github.com/rknightion/meraki-dashboard-ha/issues/763)) ([1eba88c](https://github.com/rknightion/meraki-dashboard-ha/commit/1eba88c132f5388f48c269abe48c60a5a9892c6d))
* **deps:** update rknightion/.github action to v1.54.0 ([#767](https://github.com/rknightion/meraki-dashboard-ha/issues/767)) ([4f85da5](https://github.com/rknightion/meraki-dashboard-ha/commit/4f85da5b3618313f4f5301426c40c6877748728d))
* **deps:** update rknightion/.github action to v1.54.1 ([#776](https://github.com/rknightion/meraki-dashboard-ha/issues/776)) ([4f9fbe6](https://github.com/rknightion/meraki-dashboard-ha/commit/4f9fbe601bf00b317d19206467e660088d2c5047))
* **deps:** update rknightion/.github action to v1.54.2 ([#777](https://github.com/rknightion/meraki-dashboard-ha/issues/777)) ([505da56](https://github.com/rknightion/meraki-dashboard-ha/commit/505da5697ca35e4808987a2efb92719e2ec979d9))
* **deps:** update rknightion/.github action to v1.56.0 ([#783](https://github.com/rknightion/meraki-dashboard-ha/issues/783)) ([d59975a](https://github.com/rknightion/meraki-dashboard-ha/commit/d59975a222b73007b45a82a96dddef8230556d35))
* **deps:** update rknightion/.github action to v1.58.0 ([#788](https://github.com/rknightion/meraki-dashboard-ha/issues/788)) ([528fe48](https://github.com/rknightion/meraki-dashboard-ha/commit/528fe482312c0769facd50ec9c88051a2a2297cb))
* **deps:** update rknightion/.github action to v1.60.0 ([#789](https://github.com/rknightion/meraki-dashboard-ha/issues/789)) ([fe34e89](https://github.com/rknightion/meraki-dashboard-ha/commit/fe34e892e6b9641b9606cee7f70df1d187b669fc))
* **deps:** update rknightion/.github action to v1.61.0 ([#791](https://github.com/rknightion/meraki-dashboard-ha/issues/791)) ([aa9667b](https://github.com/rknightion/meraki-dashboard-ha/commit/aa9667b853bf188db9032a1aa730b10e8a3503aa))
* **deps:** update rknightion/.github action to v1.63.0 ([#792](https://github.com/rknightion/meraki-dashboard-ha/issues/792)) ([9c5480c](https://github.com/rknightion/meraki-dashboard-ha/commit/9c5480c0b69b6cf273e70be1822a5ba47e166da5))
* **deps:** update rknightion/.github action to v1.64.0 ([#794](https://github.com/rknightion/meraki-dashboard-ha/issues/794)) ([fb9f9a2](https://github.com/rknightion/meraki-dashboard-ha/commit/fb9f9a2b01655f746f83f7f061a7ad19c6cf6337))
* **deps:** update rknightion/.github action to v1.64.2 ([#796](https://github.com/rknightion/meraki-dashboard-ha/issues/796)) ([e4e9562](https://github.com/rknightion/meraki-dashboard-ha/commit/e4e9562d81d32b61db5880c86f34c69c63122cd2))
* **deps:** update rknightion/.github action to v1.64.3 ([#797](https://github.com/rknightion/meraki-dashboard-ha/issues/797)) ([97de425](https://github.com/rknightion/meraki-dashboard-ha/commit/97de4257d88cc41703b3019239053ef632edf626))
* **deps:** update rknightion/.github action to v1.64.4 ([#799](https://github.com/rknightion/meraki-dashboard-ha/issues/799)) ([6f659d3](https://github.com/rknightion/meraki-dashboard-ha/commit/6f659d3eddd1e8bdc1d3092281845c316a843271))
* **deps:** update rknightion/.github action to v1.65.0 ([#800](https://github.com/rknightion/meraki-dashboard-ha/issues/800)) ([ff3b9d3](https://github.com/rknightion/meraki-dashboard-ha/commit/ff3b9d3439bd0ce18fe603bfee46fb617f8e7b15))
* **deps:** update rknightion/.github action to v1.65.1 ([#801](https://github.com/rknightion/meraki-dashboard-ha/issues/801)) ([c25211c](https://github.com/rknightion/meraki-dashboard-ha/commit/c25211c4be9dc2ac3dd3f8ec043d775957f1af7c))
* **deps:** update rknightion/.github action to v1.65.3 ([#806](https://github.com/rknightion/meraki-dashboard-ha/issues/806)) ([5c1a241](https://github.com/rknightion/meraki-dashboard-ha/commit/5c1a24135f66c64d449d330d047563f60e4d5bfd))
* **deps:** update rknightion/.github action to v1.67.1 ([#818](https://github.com/rknightion/meraki-dashboard-ha/issues/818)) ([815bad2](https://github.com/rknightion/meraki-dashboard-ha/commit/815bad2b805c761e1180f7b97084fad10fd1ec56))
* **deps:** update rknightion/.github action to v1.67.2 ([#823](https://github.com/rknightion/meraki-dashboard-ha/issues/823)) ([59babe4](https://github.com/rknightion/meraki-dashboard-ha/commit/59babe4de8612c8340bab1871125ea0dadffba9f))
* **deps:** update rknightion/.github action to v1.68.0 ([#840](https://github.com/rknightion/meraki-dashboard-ha/issues/840)) ([af7634a](https://github.com/rknightion/meraki-dashboard-ha/commit/af7634a5fcaeb395f725423bd56575130eaa3854))
* **deps:** update rknightion/.github action to v1.68.1 ([#850](https://github.com/rknightion/meraki-dashboard-ha/issues/850)) ([77353b2](https://github.com/rknightion/meraki-dashboard-ha/commit/77353b2d5f56c5eca0442fa80891095fbfe80506))
* **deps:** update rknightion/.github action to v1.69.1 ([#866](https://github.com/rknightion/meraki-dashboard-ha/issues/866)) ([b05c882](https://github.com/rknightion/meraki-dashboard-ha/commit/b05c882cdb3aecd6fa9f4f2152683576a501cd45))
* **docs:** add local just docs-check recipe matching CI ([#874](https://github.com/rknightion/meraki-dashboard-ha/issues/874)) ([d244d70](https://github.com/rknightion/meraki-dashboard-ha/commit/d244d70a3fc5f1cc3eca76a50b4680c49ec360fa))
* **renovate:** hold the devcontainer Python image below 3.15 ([#722](https://github.com/rknightion/meraki-dashboard-ha/issues/722)) ([5fde3dc](https://github.com/rknightion/meraki-dashboard-ha/commit/5fde3dcaf7bdb4b2c4ddd70b98b0b91fa2733991))
* **vended:** sync from rknightion/.github main ([#725](https://github.com/rknightion/meraki-dashboard-ha/issues/725)) ([ea4ecaa](https://github.com/rknightion/meraki-dashboard-ha/commit/ea4ecaa43af3ea8048da8b10b094586af88cd67f))
* **vended:** sync from rknightion/.github main ([#726](https://github.com/rknightion/meraki-dashboard-ha/issues/726)) ([3422bb4](https://github.com/rknightion/meraki-dashboard-ha/commit/3422bb43d5a14a4b48cc9ed8c855926cadb34ac4))
* **vended:** sync from rknightion/.github main ([#730](https://github.com/rknightion/meraki-dashboard-ha/issues/730)) ([e536e31](https://github.com/rknightion/meraki-dashboard-ha/commit/e536e31d6b53dcb73beb3fc0cecc29c3e22d7aa8))
* **vended:** sync from rknightion/.github main ([#731](https://github.com/rknightion/meraki-dashboard-ha/issues/731)) ([32960ab](https://github.com/rknightion/meraki-dashboard-ha/commit/32960ab48674074563ed85dd32d765e1d3005286))
* **vended:** sync from rknightion/.github main ([#734](https://github.com/rknightion/meraki-dashboard-ha/issues/734)) ([0a7a8dd](https://github.com/rknightion/meraki-dashboard-ha/commit/0a7a8ddd7595d2dd00dbf192aa1f0100d25a87ec))
* **vended:** sync from rknightion/.github main ([#735](https://github.com/rknightion/meraki-dashboard-ha/issues/735)) ([e18fe5c](https://github.com/rknightion/meraki-dashboard-ha/commit/e18fe5c4bff217fea788a7fa733c7c732ba289a0))
* **vended:** sync from rknightion/.github main ([#736](https://github.com/rknightion/meraki-dashboard-ha/issues/736)) ([fcfe025](https://github.com/rknightion/meraki-dashboard-ha/commit/fcfe025f972215890516c03f243432c076665be5))
* **vended:** sync from rknightion/.github main ([#740](https://github.com/rknightion/meraki-dashboard-ha/issues/740)) ([c02d333](https://github.com/rknightion/meraki-dashboard-ha/commit/c02d333c73d316099bdb4202508e0e3ef3ec20a7))
* **vended:** sync from rknightion/.github main ([#742](https://github.com/rknightion/meraki-dashboard-ha/issues/742)) ([cd1bfe1](https://github.com/rknightion/meraki-dashboard-ha/commit/cd1bfe14bd13514088d655fd6c09d524e07dbc64))
* **vended:** sync from rknightion/.github main ([#768](https://github.com/rknightion/meraki-dashboard-ha/issues/768)) ([e4a455e](https://github.com/rknightion/meraki-dashboard-ha/commit/e4a455e843589e34c88475cb304a57dbc22cc614))
* **vended:** sync from rknightion/.github main ([#782](https://github.com/rknightion/meraki-dashboard-ha/issues/782)) ([22f8ea6](https://github.com/rknightion/meraki-dashboard-ha/commit/22f8ea64dfd7eba35c8109db1814af134987127a))
* **vended:** sync from rknightion/.github main ([#784](https://github.com/rknightion/meraki-dashboard-ha/issues/784)) ([c2884ce](https://github.com/rknightion/meraki-dashboard-ha/commit/c2884ce841e61903f7e3715079ef3d467d722cc4))
* **vended:** sync from rknightion/.github main ([#786](https://github.com/rknightion/meraki-dashboard-ha/issues/786)) ([92cf830](https://github.com/rknightion/meraki-dashboard-ha/commit/92cf83061276db4312868c50c8b23c3f525586b6))
* **vended:** sync from rknightion/.github main ([#787](https://github.com/rknightion/meraki-dashboard-ha/issues/787)) ([f85575a](https://github.com/rknightion/meraki-dashboard-ha/commit/f85575abe45b4e55cf264cb9539525f26c0b535d))
* **vended:** sync from rknightion/.github main ([#790](https://github.com/rknightion/meraki-dashboard-ha/issues/790)) ([2b588cf](https://github.com/rknightion/meraki-dashboard-ha/commit/2b588cf8eacd36708e64286dbe2c164cfe3d20c1))
* **vended:** sync from rknightion/.github main ([#793](https://github.com/rknightion/meraki-dashboard-ha/issues/793)) ([7e7d8aa](https://github.com/rknightion/meraki-dashboard-ha/commit/7e7d8aaa9cd316df90c63c7840c99132da583433))
* **vended:** sync from rknightion/.github main ([#813](https://github.com/rknightion/meraki-dashboard-ha/issues/813)) ([8afb856](https://github.com/rknightion/meraki-dashboard-ha/commit/8afb856b29506264b5ba2ae2a00970edfb8f2326))


### Code Refactoring

* **mt:** replace duplicated MT entity factory registrations with table-driven helpers ([#867](https://github.com/rknightion/meraki-dashboard-ha/issues/867)) ([2e563b6](https://github.com/rknightion/meraki-dashboard-ha/commit/2e563b611feb3c8319954bbb34d65eb698bd0c04))
* remove obsolete integration shims and unused types ([#819](https://github.com/rknightion/meraki-dashboard-ha/issues/819)) ([521baea](https://github.com/rknightion/meraki-dashboard-ha/commit/521baeab15e192d450d37b18ad48e09af4f48f6d))
* remove obsolete transformer registrations and hub state ([#822](https://github.com/rknightion/meraki-dashboard-ha/issues/822)) ([81ab9b7](https://github.com/rknightion/meraki-dashboard-ha/commit/81ab9b78c73f581013417f298b40eb9c44d83acd))
* remove remaining unreachable factory batch and hub status helpers ([#833](https://github.com/rknightion/meraki-dashboard-ha/issues/833)) ([11b17ec](https://github.com/rknightion/meraki-dashboard-ha/commit/11b17ec375af2ce35dbd611bc463f45cb6167a5e))
* remove unused retry and exception helpers ([#817](https://github.com/rknightion/meraki-dashboard-ha/issues/817)) ([e83a9e9](https://github.com/rknightion/meraki-dashboard-ha/commit/e83a9e949e7a88dc12e1dfba0a2847c03d03577d))

## [0.42.0](https://github.com/rknightion/meraki-dashboard-ha/compare/v0.41.2...v0.42.0) (2026-12-13)


### Features

* **mt:** add a Button press event and deprecate the Button sensor ([#707](https://github.com/rknightion/meraki-dashboard-ha/issues/707)) ([8af2949](https://github.com/rknightion/meraki-dashboard-ha/commit/8af294941d21dbd39a0dd4cb20ef2b8df81c4631))
* **mt:** expose alert profile thresholds and current exceedance ([#703](https://github.com/rknightion/meraki-dashboard-ha/issues/703)) ([833427f](https://github.com/rknightion/meraki-dashboard-ha/commit/833427f9a226253eb7b78266a498d00847c82472))
* **mt:** surface assurance alert counts and resolution age ([#706](https://github.com/rknightion/meraki-dashboard-ha/issues/706)) ([b61d03a](https://github.com/rknightion/meraki-dashboard-ha/commit/b61d03ad999076c87eb902e6807d835c24f3a278))


### Bug Fixes

* **dev:** point the cloud setup message at just check ([#699](https://github.com/rknightion/meraki-dashboard-ha/issues/699)) ([a5cdec8](https://github.com/rknightion/meraki-dashboard-ha/commit/a5cdec84ae899d48da16ca7e349a0e4cab8ae01f))


### Miscellaneous Chores

* **ci:** record the measured required-check budget ([#708](https://github.com/rknightion/meraki-dashboard-ha/issues/708)) ([557dc83](https://github.com/rknightion/meraki-dashboard-ha/commit/557dc831a2b45ecf4f750a40cc105fc9c40773e9))

## [0.41.2](https://github.com/rknightion/meraki-dashboard-ha/compare/v0.41.1...v0.41.2) (2026-12-13)


### Bug Fixes

* **mt:** fill last_seen from lastReportedAt and keep null readings unknown ([#695](https://github.com/rknightion/meraki-dashboard-ha/issues/695)) ([0e29129](https://github.com/rknightion/meraki-dashboard-ha/commit/0e2912997117e6faf0683a167174dd423263787a))
* **mt:** fire door, water and button events from real readings ([#697](https://github.com/rknightion/meraki-dashboard-ha/issues/697)) ([023679f](https://github.com/rknightion/meraki-dashboard-ha/commit/023679fa6676ae6379a5d8167c7774bddeaa7e01))

## [0.41.1](https://github.com/rknightion/meraki-dashboard-ha/compare/v0.41.0...v0.41.1) (2026-12-13)


### Bug Fixes

* **mt:** allow 18-hour freshness window for MT battery readings ([#693](https://github.com/rknightion/meraki-dashboard-ha/issues/693)) ([2308781](https://github.com/rknightion/meraki-dashboard-ha/commit/2308781bb18e96b949fadd525bd4aa89f5d07e58))


### Miscellaneous Chores

* **deps:** update rknightion/.github action to v1.48.3 ([#683](https://github.com/rknightion/meraki-dashboard-ha/issues/683)) ([d9e5807](https://github.com/rknightion/meraki-dashboard-ha/commit/d9e580763fda422b6616187c6faf806c0a7f2c4e))
* **deps:** update rknightion/.github action to v1.48.3 ([#684](https://github.com/rknightion/meraki-dashboard-ha/issues/684)) ([faff1bb](https://github.com/rknightion/meraki-dashboard-ha/commit/faff1bb124df71616e636d5501874a5e26e55e64))
* **deps:** update rknightion/.github action to v1.49.0 ([#687](https://github.com/rknightion/meraki-dashboard-ha/issues/687)) ([1b84fd5](https://github.com/rknightion/meraki-dashboard-ha/commit/1b84fd5e8dc111bb61506bd3cbf11602e75324cc))
* **deps:** update rknightion/.github action to v1.49.0 ([#688](https://github.com/rknightion/meraki-dashboard-ha/issues/688)) ([174b2cf](https://github.com/rknightion/meraki-dashboard-ha/commit/174b2cf8bff9fc97d1e8fd4d874157c12cee1616))
* **deps:** update rknightion/.github action to v1.49.1 ([#689](https://github.com/rknightion/meraki-dashboard-ha/issues/689)) ([6f6bdbd](https://github.com/rknightion/meraki-dashboard-ha/commit/6f6bdbd9c34835d317cc46ccfe81530507227612))
* **deps:** update rknightion/.github action to v1.49.1 ([#690](https://github.com/rknightion/meraki-dashboard-ha/issues/690)) ([41b6c96](https://github.com/rknightion/meraki-dashboard-ha/commit/41b6c96314c02513985ff292a48ed237ccf24292))
* **deps:** update rknightion/.github action to v1.50.0 ([#691](https://github.com/rknightion/meraki-dashboard-ha/issues/691)) ([ba70acb](https://github.com/rknightion/meraki-dashboard-ha/commit/ba70acb5f8f3ec2436d39d916069e84a88ed7bd6))
* **deps:** update rknightion/.github action to v1.50.0 ([#692](https://github.com/rknightion/meraki-dashboard-ha/issues/692)) ([6a95aa5](https://github.com/rknightion/meraki-dashboard-ha/commit/6a95aa5f85156a8c58483d67d805b81732829c38))
* **vended:** sync from rknightion/.github main ([#685](https://github.com/rknightion/meraki-dashboard-ha/issues/685)) ([46d64fe](https://github.com/rknightion/meraki-dashboard-ha/commit/46d64fea2fb962cec54068d0b3c87eb965c79b4b))

## [0.41.0](https://github.com/rknightion/meraki-dashboard-ha/compare/v0.40.1...v0.41.0) (2026-12-11)


### ⚠ BREAKING CHANGES

* require home assistant 2026.12 ([#637](https://github.com/rknightion/meraki-dashboard-ha/issues/637))

### Features

* require home assistant 2026.12 ([#637](https://github.com/rknightion/meraki-dashboard-ha/issues/637)) ([2275ceb](https://github.com/rknightion/meraki-dashboard-ha/commit/2275ceb22b8538bb8f18ef6b0d98e1ff54054c49))


### Bug Fixes

* **deps:** update dependency ty to v1.3.0 ([#661](https://github.com/rknightion/meraki-dashboard-ha/issues/661)) ([eded3f8](https://github.com/rknightion/meraki-dashboard-ha/commit/eded3f8a83841379020b7990f5fd4ed5d0c2197a))
* **deps:** update homeassistant and pytest-homeassistant to v2026.12.1 ([#662](https://github.com/rknightion/meraki-dashboard-ha/issues/662)) ([70b405a](https://github.com/rknightion/meraki-dashboard-ha/commit/70b405a8723e972ed08845389f603757f941017d))
* handle a null temperature reading in MT attributes ([#603](https://github.com/rknightion/meraki-dashboard-ha/issues/603)) ([e5deb11](https://github.com/rknightion/meraki-dashboard-ha/commit/e5deb11001d569883a307bba16a406920625e44d))
* **mt:** expire stale readings and avoid integrating across outages ([#601](https://github.com/rknightion/meraki-dashboard-ha/issues/601)) ([1a86058](https://github.com/rknightion/meraki-dashboard-ha/commit/1a8605879637977fc29ff14e5471aa4b4eeb4cf3))


### Documentation

* refresh documentation for changes since v0.40.1 ([#672](https://github.com/rknightion/meraki-dashboard-ha/issues/672)) ([a826daa](https://github.com/rknightion/meraki-dashboard-ha/commit/a826daa747dfb7fea9a282f04ed85f20514ff5f1))
* remove extra.js that broke mermaid diagrams ([#650](https://github.com/rknightion/meraki-dashboard-ha/issues/650)) ([e1d5fa1](https://github.com/rknightion/meraki-dashboard-ha/commit/e1d5fa1dc4a4967372075142e1a53d39bb1e0667))


### Miscellaneous Chores

* **ci:** remove codacy coverage reporting ([#624](https://github.com/rknightion/meraki-dashboard-ha/issues/624)) ([a9c025d](https://github.com/rknightion/meraki-dashboard-ha/commit/a9c025d18aac816b4b4b0eac7d1c9f69d01b2b8f))
* **deps:** lock file maintenance ([#655](https://github.com/rknightion/meraki-dashboard-ha/issues/655)) ([88b97ca](https://github.com/rknightion/meraki-dashboard-ha/commit/88b97cafb1f7c31fc676a6455aece6029186ddcb))
* **deps:** update astral-sh/setup-uv action to v10.4.1 ([#606](https://github.com/rknightion/meraki-dashboard-ha/issues/606)) ([be41586](https://github.com/rknightion/meraki-dashboard-ha/commit/be415866da5c9e57b47e2398954138e7066bb008))
* **deps:** update astral-sh/setup-uv action to v10.4.2 ([#635](https://github.com/rknightion/meraki-dashboard-ha/issues/635)) ([5dc7d80](https://github.com/rknightion/meraki-dashboard-ha/commit/5dc7d80318b7caf5f816093b5fee1c36427ec888))
* **deps:** update dependency pytest-homeassistant to v2026.12.2 ([#681](https://github.com/rknightion/meraki-dashboard-ha/issues/681)) ([596c0de](https://github.com/rknightion/meraki-dashboard-ha/commit/596c0de441ae0ea812348da0001e2586759518bc))
* **deps:** update dependency ruff to v0.17.7 ([#678](https://github.com/rknightion/meraki-dashboard-ha/issues/678)) ([0dc789e](https://github.com/rknightion/meraki-dashboard-ha/commit/0dc789e39c06a4aa10286500cccbc27dbd2f8f77))
* **deps:** update dependency ty to v1.1.0 ([#636](https://github.com/rknightion/meraki-dashboard-ha/issues/636)) ([806eb70](https://github.com/rknightion/meraki-dashboard-ha/commit/806eb70c479692a029afbade30c29ce69ca1759b))
* **deps:** update dependency ty to v1.2.0 ([#642](https://github.com/rknightion/meraki-dashboard-ha/issues/642)) ([aec0905](https://github.com/rknightion/meraki-dashboard-ha/commit/aec090554f133533fa1500a96f51f7bad578a458))
* **deps:** update dependency ty to v1.4.0 ([#658](https://github.com/rknightion/meraki-dashboard-ha/issues/658)) ([cfbcc3f](https://github.com/rknightion/meraki-dashboard-ha/commit/cfbcc3f88f31f4e8130a75530c607bf144947f72))
* **deps:** update googleapis/release-please-action action to v5.0.1 ([#666](https://github.com/rknightion/meraki-dashboard-ha/issues/666)) ([67ef8d0](https://github.com/rknightion/meraki-dashboard-ha/commit/67ef8d04eeac361d4af9788be69035e1c9cfb989))
* **deps:** update googleapis/release-please-action action to v5.0.2 ([#675](https://github.com/rknightion/meraki-dashboard-ha/issues/675)) ([21e1567](https://github.com/rknightion/meraki-dashboard-ha/commit/21e1567f98b265b34036da51b6cf514eba261992))
* **deps:** update homeassistant and pytest-homeassistant to v2026.12.2 ([#682](https://github.com/rknightion/meraki-dashboard-ha/issues/682)) ([4661125](https://github.com/rknightion/meraki-dashboard-ha/commit/4661125b7269dd91e494d74b3fff47dcd0749d24))
* **deps:** update rknightion/.github action to v1.40.1 ([#611](https://github.com/rknightion/meraki-dashboard-ha/issues/611)) ([3f65b1e](https://github.com/rknightion/meraki-dashboard-ha/commit/3f65b1e5dbf51a53a615534adef352e548f32906))
* **deps:** update rknightion/.github action to v1.40.1 ([#612](https://github.com/rknightion/meraki-dashboard-ha/issues/612)) ([cd903a0](https://github.com/rknightion/meraki-dashboard-ha/commit/cd903a0ad6756f3766d5d66d04b4ca5af6bca36b))
* **deps:** update rknightion/.github action to v1.41.0 ([#615](https://github.com/rknightion/meraki-dashboard-ha/issues/615)) ([178655d](https://github.com/rknightion/meraki-dashboard-ha/commit/178655d376c73f02ed973e62a93c2e5e43824bdf))
* **deps:** update rknightion/.github action to v1.41.0 ([#616](https://github.com/rknightion/meraki-dashboard-ha/issues/616)) ([052094c](https://github.com/rknightion/meraki-dashboard-ha/commit/052094c80bc0621b958f2b78a24460d368076a66))
* **deps:** update rknightion/.github action to v1.41.2 ([#621](https://github.com/rknightion/meraki-dashboard-ha/issues/621)) ([aafc9ff](https://github.com/rknightion/meraki-dashboard-ha/commit/aafc9ff341b4bf12131f963db9604ae70deab83d))
* **deps:** update rknightion/.github action to v1.41.2 ([#622](https://github.com/rknightion/meraki-dashboard-ha/issues/622)) ([1f25121](https://github.com/rknightion/meraki-dashboard-ha/commit/1f251217ba4397536268e0558fe171ae65962d21))
* **deps:** update rknightion/.github action to v1.42.0 ([#625](https://github.com/rknightion/meraki-dashboard-ha/issues/625)) ([a4f4955](https://github.com/rknightion/meraki-dashboard-ha/commit/a4f4955756c2cd74f4201810e1f3924b1549d0da))
* **deps:** update rknightion/.github action to v1.42.0 ([#626](https://github.com/rknightion/meraki-dashboard-ha/issues/626)) ([4becdb3](https://github.com/rknightion/meraki-dashboard-ha/commit/4becdb379f6d88754233ccbd859eb41c53d5addc))
* **deps:** update rknightion/.github action to v1.42.1 ([#630](https://github.com/rknightion/meraki-dashboard-ha/issues/630)) ([f21ab9a](https://github.com/rknightion/meraki-dashboard-ha/commit/f21ab9aa10c4d4ceaf2d87d90b04a2187c9a88ff))
* **deps:** update rknightion/.github action to v1.42.1 ([#631](https://github.com/rknightion/meraki-dashboard-ha/issues/631)) ([6b20cc0](https://github.com/rknightion/meraki-dashboard-ha/commit/6b20cc00e45e52e127c2571da529dd8cc6350848))
* **deps:** update rknightion/.github action to v1.42.2 ([#632](https://github.com/rknightion/meraki-dashboard-ha/issues/632)) ([0585184](https://github.com/rknightion/meraki-dashboard-ha/commit/0585184c29fdb8222a9ebf18582f6901312369fd))
* **deps:** update rknightion/.github action to v1.42.2 ([#633](https://github.com/rknightion/meraki-dashboard-ha/issues/633)) ([a5ceafb](https://github.com/rknightion/meraki-dashboard-ha/commit/a5ceafb235fad0ec90dfb0aa39e75597eff67c17))
* **deps:** update rknightion/.github action to v1.42.4 ([#640](https://github.com/rknightion/meraki-dashboard-ha/issues/640)) ([6cdc7ec](https://github.com/rknightion/meraki-dashboard-ha/commit/6cdc7ec4a5edb8e6f7586fcafb091746d2a3b451))
* **deps:** update rknightion/.github action to v1.42.4 ([#641](https://github.com/rknightion/meraki-dashboard-ha/issues/641)) ([37e4a47](https://github.com/rknightion/meraki-dashboard-ha/commit/37e4a472926fee0270be7d1d482f09439ded53f4))
* **deps:** update rknightion/.github action to v1.42.5 ([#644](https://github.com/rknightion/meraki-dashboard-ha/issues/644)) ([55ec72d](https://github.com/rknightion/meraki-dashboard-ha/commit/55ec72d25e65a0e05b838dd16eb7a93fa1b49934))
* **deps:** update rknightion/.github action to v1.42.5 ([#645](https://github.com/rknightion/meraki-dashboard-ha/issues/645)) ([be25d82](https://github.com/rknightion/meraki-dashboard-ha/commit/be25d821982fdf807ae7f6c8e27b7b434c967d9b))
* **deps:** update rknightion/.github action to v1.43.0 ([#646](https://github.com/rknightion/meraki-dashboard-ha/issues/646)) ([66ae760](https://github.com/rknightion/meraki-dashboard-ha/commit/66ae76030f884b2f6c20371bc51166f8d9277436))
* **deps:** update rknightion/.github action to v1.43.0 ([#647](https://github.com/rknightion/meraki-dashboard-ha/issues/647)) ([b6ee5c0](https://github.com/rknightion/meraki-dashboard-ha/commit/b6ee5c080b6618cd9eb8e418ff049a249b578b3b))
* **deps:** update rknightion/.github action to v1.44.0 ([#648](https://github.com/rknightion/meraki-dashboard-ha/issues/648)) ([4f8fb9e](https://github.com/rknightion/meraki-dashboard-ha/commit/4f8fb9e61f3e1892278a9ea7186392a941c13768))
* **deps:** update rknightion/.github action to v1.44.0 ([#649](https://github.com/rknightion/meraki-dashboard-ha/issues/649)) ([8eae1ff](https://github.com/rknightion/meraki-dashboard-ha/commit/8eae1ffdc23ffbaee06eea6d0fd1f3b1ce63a694))
* **deps:** update rknightion/.github action to v1.45.0 ([#651](https://github.com/rknightion/meraki-dashboard-ha/issues/651)) ([750abab](https://github.com/rknightion/meraki-dashboard-ha/commit/750abab226418cafdfc8c5a5ffd42ac3eea9bce6))
* **deps:** update rknightion/.github action to v1.45.0 ([#652](https://github.com/rknightion/meraki-dashboard-ha/issues/652)) ([cfb20ac](https://github.com/rknightion/meraki-dashboard-ha/commit/cfb20aced422b193d198cc1ddfbfdcb39fa33a6d))
* **deps:** update rknightion/.github action to v1.45.1 ([#653](https://github.com/rknightion/meraki-dashboard-ha/issues/653)) ([46b463f](https://github.com/rknightion/meraki-dashboard-ha/commit/46b463fa4f6760649265c65fab26d903d613be17))
* **deps:** update rknightion/.github action to v1.45.1 ([#654](https://github.com/rknightion/meraki-dashboard-ha/issues/654)) ([3273949](https://github.com/rknightion/meraki-dashboard-ha/commit/3273949b2e627c4bf1d0b6b65692c2094c780796))
* **deps:** update rknightion/.github action to v1.45.2 ([#659](https://github.com/rknightion/meraki-dashboard-ha/issues/659)) ([4563a73](https://github.com/rknightion/meraki-dashboard-ha/commit/4563a73f82365762af70421bd7b0f614616b8234))
* **deps:** update rknightion/.github action to v1.45.2 ([#660](https://github.com/rknightion/meraki-dashboard-ha/issues/660)) ([bfddb43](https://github.com/rknightion/meraki-dashboard-ha/commit/bfddb43236bce63ead513e81a4fa21ba0fc45fbe))
* **deps:** update rknightion/.github action to v1.47.0 ([#664](https://github.com/rknightion/meraki-dashboard-ha/issues/664)) ([4efbd1f](https://github.com/rknightion/meraki-dashboard-ha/commit/4efbd1f3d854c84a2b52ca901981ebfa2c6d618c))
* **deps:** update rknightion/.github action to v1.47.0 ([#665](https://github.com/rknightion/meraki-dashboard-ha/issues/665)) ([a9c63c2](https://github.com/rknightion/meraki-dashboard-ha/commit/a9c63c26a21d635436cebc47887ba025a004d55e))
* **deps:** update rknightion/.github action to v1.47.1 ([#669](https://github.com/rknightion/meraki-dashboard-ha/issues/669)) ([686b4b8](https://github.com/rknightion/meraki-dashboard-ha/commit/686b4b8a86b83c92b09fcf11cd633b80c0b0343d))
* **deps:** update rknightion/.github action to v1.47.1 ([#670](https://github.com/rknightion/meraki-dashboard-ha/issues/670)) ([c5e627e](https://github.com/rknightion/meraki-dashboard-ha/commit/c5e627eb2b76662f7f8c69656cfc02caf38c6860))
* **deps:** update rknightion/.github action to v1.48.0 ([#673](https://github.com/rknightion/meraki-dashboard-ha/issues/673)) ([ec61510](https://github.com/rknightion/meraki-dashboard-ha/commit/ec6151066dbac4c919e70a402fad10dbb382e93a))
* **deps:** update rknightion/.github action to v1.48.0 ([#674](https://github.com/rknightion/meraki-dashboard-ha/issues/674)) ([35f00dd](https://github.com/rknightion/meraki-dashboard-ha/commit/35f00dd7eea431ebf2a85053b7332e413dcfb29c))
* **deps:** update rknightion/.github action to v1.48.1 ([#676](https://github.com/rknightion/meraki-dashboard-ha/issues/676)) ([dce16d9](https://github.com/rknightion/meraki-dashboard-ha/commit/dce16d9e0bbd49ae6f6ac9d81faafac10622ff0d))
* **deps:** update rknightion/.github action to v1.48.1 ([#677](https://github.com/rknightion/meraki-dashboard-ha/issues/677)) ([e416082](https://github.com/rknightion/meraki-dashboard-ha/commit/e41608234a567fffe570c97ffbcd2df5846c7bd3))
* **deps:** update rknightion/.github action to v1.48.2 ([#679](https://github.com/rknightion/meraki-dashboard-ha/issues/679)) ([8b317c1](https://github.com/rknightion/meraki-dashboard-ha/commit/8b317c19a944afaeefb08ef7cef54af2f3c5259d))
* **deps:** update rknightion/.github action to v1.48.2 ([#680](https://github.com/rknightion/meraki-dashboard-ha/issues/680)) ([f26d366](https://github.com/rknightion/meraki-dashboard-ha/commit/f26d3669185ab346277dbb086adfb1113e0bdf7c))
* re-vendor the Meraki API baseline at 1.76.0 ([#610](https://github.com/rknightion/meraki-dashboard-ha/issues/610)) ([0fe21c3](https://github.com/rknightion/meraki-dashboard-ha/commit/0fe21c30bb9d7c942ca0fe4fbff19f1ff1efd8bb))
* **vended:** sync from rknightion/.github main ([#605](https://github.com/rknightion/meraki-dashboard-ha/issues/605)) ([8b6f351](https://github.com/rknightion/meraki-dashboard-ha/commit/8b6f351d2dc444445987a8a65b02089712c0dadc))
* **vended:** sync from rknightion/.github main ([#607](https://github.com/rknightion/meraki-dashboard-ha/issues/607)) ([4d8f263](https://github.com/rknightion/meraki-dashboard-ha/commit/4d8f263aec96c9ce9786b7f8931173e86f6c73a6))
* **vended:** sync from rknightion/.github main ([#608](https://github.com/rknightion/meraki-dashboard-ha/issues/608)) ([236e74e](https://github.com/rknightion/meraki-dashboard-ha/commit/236e74e386546a2de5f463bf0f05b4302b5dfeb6))
* **vended:** sync from rknightion/.github main ([#617](https://github.com/rknightion/meraki-dashboard-ha/issues/617)) ([4eb4c46](https://github.com/rknightion/meraki-dashboard-ha/commit/4eb4c460d98dd50e25a89529d1e6f1804b21986a))
* **vended:** sync from rknightion/.github main ([#619](https://github.com/rknightion/meraki-dashboard-ha/issues/619)) ([589205d](https://github.com/rknightion/meraki-dashboard-ha/commit/589205d7df78c0e1fae32a92411e3778b517160e))
* **vended:** sync from rknightion/.github main ([#620](https://github.com/rknightion/meraki-dashboard-ha/issues/620)) ([8b8f3b4](https://github.com/rknightion/meraki-dashboard-ha/commit/8b8f3b4a539cbfb023dffa188658e022a12e7166))
* **vended:** sync from rknightion/.github main ([#629](https://github.com/rknightion/meraki-dashboard-ha/issues/629)) ([5430cc7](https://github.com/rknightion/meraki-dashboard-ha/commit/5430cc7240a89d39e4563c7391dca20a89f2f8f7))
* **vended:** sync from rknightion/.github main ([#643](https://github.com/rknightion/meraki-dashboard-ha/issues/643)) ([f40ee06](https://github.com/rknightion/meraki-dashboard-ha/commit/f40ee0661e8c6c317d1fa63cbbd3361600ffd776))
* **vended:** sync from rknightion/.github main ([#668](https://github.com/rknightion/meraki-dashboard-ha/issues/668)) ([58ae45b](https://github.com/rknightion/meraki-dashboard-ha/commit/58ae45b7c237a028db4e557ba40c7b75fad04cdf))
* **vended:** sync from rknightion/.github main ([#671](https://github.com/rknightion/meraki-dashboard-ha/issues/671)) ([4251752](https://github.com/rknightion/meraki-dashboard-ha/commit/42517521b75a2d60d076adacf2acc0b59e5847a1))


### Build System

* **python:** adopt locked ruff checks ([#627](https://github.com/rknightion/meraki-dashboard-ha/issues/627)) ([a376757](https://github.com/rknightion/meraki-dashboard-ha/commit/a37675724e181beae62b1c6b6d2032d98483dafb))

## [0.40.1](https://github.com/rknightion/meraki-dashboard-ha/compare/v0.40.0...v0.40.1) (2026-11-30)


### Bug Fixes

* restore Home Assistant typing and repair reauthentication ([#523](https://github.com/rknightion/meraki-dashboard-ha/issues/523)) ([f1ed778](https://github.com/rknightion/meraki-dashboard-ha/commit/f1ed778b5b6298e018c8d958f396e79c0dc19b05))
* use a minimum version for the meraki requirement in manifest.json ([#591](https://github.com/rknightion/meraki-dashboard-ha/issues/591)) ([eb6c5bd](https://github.com/rknightion/meraki-dashboard-ha/commit/eb6c5bddbeaaace8671433bec4c181ab66c2a813))


### Miscellaneous Chores

* add Cursor Cloud environment ([d99304f](https://github.com/rknightion/meraki-dashboard-ha/commit/d99304f37e82384358f8ca58727f3b857f8e98c3))
* configure Cursor review for Meraki Home Assistant ([#524](https://github.com/rknightion/meraki-dashboard-ha/issues/524)) ([ebf3425](https://github.com/rknightion/meraki-dashboard-ha/commit/ebf34255f253abe769f34fa16c24663f23f52b1a))
* **deps:** lock file maintenance ([#400](https://github.com/rknightion/meraki-dashboard-ha/issues/400)) ([24bf900](https://github.com/rknightion/meraki-dashboard-ha/commit/24bf90030ba8503fbdb7a677d39d96e4f7e9c93a))
* **deps:** lock file maintenance ([#563](https://github.com/rknightion/meraki-dashboard-ha/issues/563)) ([22d64dd](https://github.com/rknightion/meraki-dashboard-ha/commit/22d64dd498aa2d9cc2d286dfe7bfb88bb9970bab))
* **deps:** lock file maintenance ([#566](https://github.com/rknightion/meraki-dashboard-ha/issues/566)) ([7eb362d](https://github.com/rknightion/meraki-dashboard-ha/commit/7eb362db49134a45c5b83537d5e0eb98f4d643dc))
* **deps:** lock file maintenance ([#593](https://github.com/rknightion/meraki-dashboard-ha/issues/593)) ([726ac17](https://github.com/rknightion/meraki-dashboard-ha/commit/726ac17e4c39fb80dec627f3d1cb9d2ec3bb4acd))
* **deps:** update actions/setup-python action to v7.1.0 ([#529](https://github.com/rknightion/meraki-dashboard-ha/issues/529)) ([d14aab9](https://github.com/rknightion/meraki-dashboard-ha/commit/d14aab991fcfa442c7740a73f7b4985a90140839))
* **deps:** update anthropics/claude-code-action action to v1.0.257 ([#470](https://github.com/rknightion/meraki-dashboard-ha/issues/470)) ([778d2f6](https://github.com/rknightion/meraki-dashboard-ha/commit/778d2f62d0ae3321c9426c70792578eedb8c5d73))
* **deps:** update anthropics/claude-code-action action to v1.0.258 ([#478](https://github.com/rknightion/meraki-dashboard-ha/issues/478)) ([32bb050](https://github.com/rknightion/meraki-dashboard-ha/commit/32bb05088f72866bae73df1fb1a550af0e5a1f78))
* **deps:** update anthropics/claude-code-action action to v1.0.259 ([#481](https://github.com/rknightion/meraki-dashboard-ha/issues/481)) ([8f1fb84](https://github.com/rknightion/meraki-dashboard-ha/commit/8f1fb844787adc9fbd49a6c8b421a7d0104af203))
* **deps:** update anthropics/claude-code-action action to v1.0.260 ([#483](https://github.com/rknightion/meraki-dashboard-ha/issues/483)) ([fc0e4fe](https://github.com/rknightion/meraki-dashboard-ha/commit/fc0e4feea58108345c89e7b4557a4da336abf2dc))
* **deps:** update anthropics/claude-code-action action to v1.0.261 ([#485](https://github.com/rknightion/meraki-dashboard-ha/issues/485)) ([82c23e7](https://github.com/rknightion/meraki-dashboard-ha/commit/82c23e7642efb5c2e0aad49807090ba20258e6e1))
* **deps:** update anthropics/claude-code-action action to v1.0.262 ([#486](https://github.com/rknightion/meraki-dashboard-ha/issues/486)) ([5cf94c2](https://github.com/rknightion/meraki-dashboard-ha/commit/5cf94c2887afcd7721704ada524551d11384babc))
* **deps:** update anthropics/claude-code-action action to v1.0.263 ([#487](https://github.com/rknightion/meraki-dashboard-ha/issues/487)) ([2570bbb](https://github.com/rknightion/meraki-dashboard-ha/commit/2570bbb2c0238c7d93e31ace8c2673e1681a8b5e))
* **deps:** update anthropics/claude-code-action action to v1.0.264 ([#489](https://github.com/rknightion/meraki-dashboard-ha/issues/489)) ([3cae217](https://github.com/rknightion/meraki-dashboard-ha/commit/3cae21748947265bc030cdbdc022d45c8a381245))
* **deps:** update anthropics/claude-code-action action to v1.0.265 ([#496](https://github.com/rknightion/meraki-dashboard-ha/issues/496)) ([6682d44](https://github.com/rknightion/meraki-dashboard-ha/commit/6682d44488853bc2733eaa9d79d5f00f245e4f6e))
* **deps:** update anthropics/claude-code-action action to v1.0.266 ([#497](https://github.com/rknightion/meraki-dashboard-ha/issues/497)) ([e0cfba5](https://github.com/rknightion/meraki-dashboard-ha/commit/e0cfba5e78620bb137c56e948dde8bca529b93a9))
* **deps:** update anthropics/claude-code-action action to v1.0.284 ([#528](https://github.com/rknightion/meraki-dashboard-ha/issues/528)) ([134dd91](https://github.com/rknightion/meraki-dashboard-ha/commit/134dd910344dc61ecaf5847d6f86b9b3d39cc793))
* **deps:** update anthropics/claude-code-action action to v1.0.286 ([#546](https://github.com/rknightion/meraki-dashboard-ha/issues/546)) ([27ef245](https://github.com/rknightion/meraki-dashboard-ha/commit/27ef24571e55d0fbda62e7a78ea3a11dd754ba26))
* **deps:** update anthropics/claude-code-action action to v1.0.287 ([#574](https://github.com/rknightion/meraki-dashboard-ha/issues/574)) ([b1bb06f](https://github.com/rknightion/meraki-dashboard-ha/commit/b1bb06f7b44af025fcfa7b162e80faa430925db5))
* **deps:** update anthropics/claude-code-action action to v1.0.288 ([#575](https://github.com/rknightion/meraki-dashboard-ha/issues/575)) ([bfe7b42](https://github.com/rknightion/meraki-dashboard-ha/commit/bfe7b4246c517f4d5adce6cfd50d61ffdac36755))
* **deps:** update anthropics/claude-code-action action to v1.0.289 ([#577](https://github.com/rknightion/meraki-dashboard-ha/issues/577)) ([2abf748](https://github.com/rknightion/meraki-dashboard-ha/commit/2abf7480b3428f91c2f0b1c8f9add36346cc04a1))
* **deps:** update anthropics/claude-code-action action to v1.0.290 ([#584](https://github.com/rknightion/meraki-dashboard-ha/issues/584)) ([7e730df](https://github.com/rknightion/meraki-dashboard-ha/commit/7e730dffd2bfa77e47df43d97565b39be7e17f83))
* **deps:** update astral-sh/setup-uv action to v10.3.1 ([#467](https://github.com/rknightion/meraki-dashboard-ha/issues/467)) ([01c3bb6](https://github.com/rknightion/meraki-dashboard-ha/commit/01c3bb6a7202457cd71fc6f5d478f9a1916b9ce2))
* **deps:** update astral-sh/setup-uv action to v10.3.2 ([#479](https://github.com/rknightion/meraki-dashboard-ha/issues/479)) ([1b78d5a](https://github.com/rknightion/meraki-dashboard-ha/commit/1b78d5aab1e5f6206daeaa23cf31e2fbe482e251))
* **deps:** update astral-sh/setup-uv action to v10.3.3 ([#491](https://github.com/rknightion/meraki-dashboard-ha/issues/491)) ([0ba8cc6](https://github.com/rknightion/meraki-dashboard-ha/commit/0ba8cc6ce493fe5c3f149ece1e0d0d77dc707269))
* **deps:** update astral-sh/setup-uv action to v10.4.0 ([#539](https://github.com/rknightion/meraki-dashboard-ha/issues/539)) ([f4ef715](https://github.com/rknightion/meraki-dashboard-ha/commit/f4ef7158aa75e3e5967ec326be702a38de17070b))
* **deps:** update ghcr.io/rknightion/cursor-cloud-base:1 docker digest to 57dcc7d ([#532](https://github.com/rknightion/meraki-dashboard-ha/issues/532)) ([f30a674](https://github.com/rknightion/meraki-dashboard-ha/commit/f30a674a9b9cae584868f1accfb04a394bd91936))
* **deps:** update mcr.microsoft.com/devcontainers/python docker tag to v3.15 ([#492](https://github.com/rknightion/meraki-dashboard-ha/issues/492)) ([ea28522](https://github.com/rknightion/meraki-dashboard-ha/commit/ea2852283c43bb3fc9e2690053935372535bd7a0))
* **deps:** update rknightion/.github action to v1.25.11 ([#461](https://github.com/rknightion/meraki-dashboard-ha/issues/461)) ([7800f6b](https://github.com/rknightion/meraki-dashboard-ha/commit/7800f6b0d2331e43cd01684bafdd05ee3f055280))
* **deps:** update rknightion/.github action to v1.25.12 ([#463](https://github.com/rknightion/meraki-dashboard-ha/issues/463)) ([a3c0902](https://github.com/rknightion/meraki-dashboard-ha/commit/a3c0902000a002b59ef86fc23ff0e28f0e4cb6b5))
* **deps:** update rknightion/.github action to v1.25.13 ([#464](https://github.com/rknightion/meraki-dashboard-ha/issues/464)) ([02fb5ce](https://github.com/rknightion/meraki-dashboard-ha/commit/02fb5ceb5625e917a7c96d44d7a3b58d5a67c241))
* **deps:** update rknightion/.github action to v1.25.14 ([#465](https://github.com/rknightion/meraki-dashboard-ha/issues/465)) ([c8b0238](https://github.com/rknightion/meraki-dashboard-ha/commit/c8b0238a1cb6c4594085343a65175a070a764566))
* **deps:** update rknightion/.github action to v1.25.15 ([#466](https://github.com/rknightion/meraki-dashboard-ha/issues/466)) ([d97f2b2](https://github.com/rknightion/meraki-dashboard-ha/commit/d97f2b2e7ce032ee4b49d780a2e5c0bcfc2ef068))
* **deps:** update rknightion/.github action to v1.25.16 ([#468](https://github.com/rknightion/meraki-dashboard-ha/issues/468)) ([a090beb](https://github.com/rknightion/meraki-dashboard-ha/commit/a090bebe1d314940d4f60612e0f276d98a80cae8))
* **deps:** update rknightion/.github action to v1.25.17 ([#469](https://github.com/rknightion/meraki-dashboard-ha/issues/469)) ([2ddce80](https://github.com/rknightion/meraki-dashboard-ha/commit/2ddce80e0fb6282a58753d8eadcac010f17e70b0))
* **deps:** update rknightion/.github action to v1.25.18 ([#471](https://github.com/rknightion/meraki-dashboard-ha/issues/471)) ([8f5d340](https://github.com/rknightion/meraki-dashboard-ha/commit/8f5d340dcb6a294901a545ca53ae20e9f42697ff))
* **deps:** update rknightion/.github action to v1.25.19 ([#472](https://github.com/rknightion/meraki-dashboard-ha/issues/472)) ([3f1c95a](https://github.com/rknightion/meraki-dashboard-ha/commit/3f1c95a7bd07f6611cee75431f1d844cfaa28426))
* **deps:** update rknightion/.github action to v1.25.20 ([#473](https://github.com/rknightion/meraki-dashboard-ha/issues/473)) ([cdb5bec](https://github.com/rknightion/meraki-dashboard-ha/commit/cdb5becfcd17e5595d352ddf38d231650bc6ee12))
* **deps:** update rknightion/.github action to v1.25.21 ([#474](https://github.com/rknightion/meraki-dashboard-ha/issues/474)) ([a0979fb](https://github.com/rknightion/meraki-dashboard-ha/commit/a0979fb5a3d8dcc9473881fe6f66a119c28a7b16))
* **deps:** update rknightion/.github action to v1.25.22 ([#475](https://github.com/rknightion/meraki-dashboard-ha/issues/475)) ([be16b10](https://github.com/rknightion/meraki-dashboard-ha/commit/be16b1053081e8705ceadd9848abed448c768982))
* **deps:** update rknightion/.github action to v1.25.23 ([#476](https://github.com/rknightion/meraki-dashboard-ha/issues/476)) ([ffade98](https://github.com/rknightion/meraki-dashboard-ha/commit/ffade987721fb699852604db8cb88e186c1bd1e5))
* **deps:** update rknightion/.github action to v1.25.24 ([#477](https://github.com/rknightion/meraki-dashboard-ha/issues/477)) ([7203aba](https://github.com/rknightion/meraki-dashboard-ha/commit/7203aba3b34e53b27fd8163e6e63ca04fd1ebac1))
* **deps:** update rknightion/.github action to v1.25.25 ([#480](https://github.com/rknightion/meraki-dashboard-ha/issues/480)) ([050f134](https://github.com/rknightion/meraki-dashboard-ha/commit/050f1341a47523f48c17de793c2dd6fe33067163))
* **deps:** update rknightion/.github action to v1.25.26 ([#482](https://github.com/rknightion/meraki-dashboard-ha/issues/482)) ([b58ea18](https://github.com/rknightion/meraki-dashboard-ha/commit/b58ea18b57b32524d6dff3427cef37121ef5f58c))
* **deps:** update rknightion/.github action to v1.25.27 ([#484](https://github.com/rknightion/meraki-dashboard-ha/issues/484)) ([23073d5](https://github.com/rknightion/meraki-dashboard-ha/commit/23073d58d4783bfd7c3d49b61d851f8ad7872490))
* **deps:** update rknightion/.github action to v1.25.28 ([#490](https://github.com/rknightion/meraki-dashboard-ha/issues/490)) ([2c716ef](https://github.com/rknightion/meraki-dashboard-ha/commit/2c716ef0adf2bf128e7a8df9ea279ee9f19442d4))
* **deps:** update rknightion/.github action to v1.25.29 ([#493](https://github.com/rknightion/meraki-dashboard-ha/issues/493)) ([4cc7e9a](https://github.com/rknightion/meraki-dashboard-ha/commit/4cc7e9a9645e98e42aa6b4c9b18c0ccf8eb98bfb))
* **deps:** update rknightion/.github action to v1.25.30 ([#494](https://github.com/rknightion/meraki-dashboard-ha/issues/494)) ([1d2fbc2](https://github.com/rknightion/meraki-dashboard-ha/commit/1d2fbc2f9fae2652624cb63ec4799de086d105bf))
* **deps:** update rknightion/.github action to v1.25.31 ([#495](https://github.com/rknightion/meraki-dashboard-ha/issues/495)) ([1d2d86a](https://github.com/rknightion/meraki-dashboard-ha/commit/1d2d86a497c23cbe75333dae8a5413674bd688c6))
* **deps:** update rknightion/.github action to v1.30.11 ([#530](https://github.com/rknightion/meraki-dashboard-ha/issues/530)) ([45d239e](https://github.com/rknightion/meraki-dashboard-ha/commit/45d239e8410b8217e064dcc185d62987afacc8dc))
* **deps:** update rknightion/.github action to v1.30.12 ([#533](https://github.com/rknightion/meraki-dashboard-ha/issues/533)) ([bad5219](https://github.com/rknightion/meraki-dashboard-ha/commit/bad521972543458e2a078971c7b9ee16256d3eff))
* **deps:** update rknightion/.github action to v1.30.14 ([#534](https://github.com/rknightion/meraki-dashboard-ha/issues/534)) ([5e0d527](https://github.com/rknightion/meraki-dashboard-ha/commit/5e0d527e44e7a8a2154136ddba63312601921d23))
* **deps:** update rknightion/.github action to v1.30.15 ([#535](https://github.com/rknightion/meraki-dashboard-ha/issues/535)) ([8b3fb64](https://github.com/rknightion/meraki-dashboard-ha/commit/8b3fb64ef8cab7d34d3cbf5212cb864f88af551a))
* **deps:** update rknightion/.github action to v1.30.16 ([#537](https://github.com/rknightion/meraki-dashboard-ha/issues/537)) ([af2f147](https://github.com/rknightion/meraki-dashboard-ha/commit/af2f147a883321cc439027c3be833fdbf767afbf))
* **deps:** update rknightion/.github action to v1.30.17 ([#538](https://github.com/rknightion/meraki-dashboard-ha/issues/538)) ([c7fd29a](https://github.com/rknightion/meraki-dashboard-ha/commit/c7fd29ad9b1ea3244d9e05611503957db1d6e5e8))
* **deps:** update rknightion/.github action to v1.30.19 ([#541](https://github.com/rknightion/meraki-dashboard-ha/issues/541)) ([f40dccb](https://github.com/rknightion/meraki-dashboard-ha/commit/f40dccbd91fa4d1660d4d79d90781650faedf20a))
* **deps:** update rknightion/.github action to v1.30.20 ([#542](https://github.com/rknightion/meraki-dashboard-ha/issues/542)) ([6e7ca79](https://github.com/rknightion/meraki-dashboard-ha/commit/6e7ca791da73683c23c2aec5ac1ef4125dd3a7cc))
* **deps:** update rknightion/.github action to v1.30.21 ([#543](https://github.com/rknightion/meraki-dashboard-ha/issues/543)) ([2e2d3f3](https://github.com/rknightion/meraki-dashboard-ha/commit/2e2d3f3265d1b6de9ea0af22af769f088530666e))
* **deps:** update rknightion/.github action to v1.30.22 ([#544](https://github.com/rknightion/meraki-dashboard-ha/issues/544)) ([662b844](https://github.com/rknightion/meraki-dashboard-ha/commit/662b844e61919e780f06ab28ddf4b1b0bd2f74e6))
* **deps:** update rknightion/.github action to v1.30.23 ([#545](https://github.com/rknightion/meraki-dashboard-ha/issues/545)) ([6b38d71](https://github.com/rknightion/meraki-dashboard-ha/commit/6b38d711d818fa2da5fa6ab0f316bdcd4e2e3012))
* **deps:** update rknightion/.github action to v1.30.24 ([#547](https://github.com/rknightion/meraki-dashboard-ha/issues/547)) ([8864700](https://github.com/rknightion/meraki-dashboard-ha/commit/886470028fc2d80b69f31717728cf6f1d66a87de))
* **deps:** update rknightion/.github action to v1.30.25 ([#548](https://github.com/rknightion/meraki-dashboard-ha/issues/548)) ([7dba441](https://github.com/rknightion/meraki-dashboard-ha/commit/7dba441e8b4ce745fe521ddb626ea0f4b74c686a))
* **deps:** update rknightion/.github action to v1.30.26 ([#549](https://github.com/rknightion/meraki-dashboard-ha/issues/549)) ([8949240](https://github.com/rknightion/meraki-dashboard-ha/commit/8949240f13af458681afc86403edbbe1ade02249))
* **deps:** update rknightion/.github action to v1.30.27 ([#550](https://github.com/rknightion/meraki-dashboard-ha/issues/550)) ([1269079](https://github.com/rknightion/meraki-dashboard-ha/commit/1269079f66a6bb76d45e5db952ddb2709a2ede68))
* **deps:** update rknightion/.github action to v1.30.28 ([#551](https://github.com/rknightion/meraki-dashboard-ha/issues/551)) ([9e7c8bf](https://github.com/rknightion/meraki-dashboard-ha/commit/9e7c8bfb20529d6bb9d56f0cabea095fd72a3bdc))
* **deps:** update rknightion/.github action to v1.30.29 ([#552](https://github.com/rknightion/meraki-dashboard-ha/issues/552)) ([8a224ba](https://github.com/rknightion/meraki-dashboard-ha/commit/8a224ba459f4a6d509577616bcc6f63665fe2de8))
* **deps:** update rknightion/.github action to v1.30.30 ([#553](https://github.com/rknightion/meraki-dashboard-ha/issues/553)) ([e64397a](https://github.com/rknightion/meraki-dashboard-ha/commit/e64397aaeeb7a052bcb0f40ed2c6e201fa24e9fe))
* **deps:** update rknightion/.github action to v1.30.31 ([#554](https://github.com/rknightion/meraki-dashboard-ha/issues/554)) ([52b0e48](https://github.com/rknightion/meraki-dashboard-ha/commit/52b0e48071248192f22868da7da0e8a9afdf8344))
* **deps:** update rknightion/.github action to v1.30.32 ([#555](https://github.com/rknightion/meraki-dashboard-ha/issues/555)) ([39ef944](https://github.com/rknightion/meraki-dashboard-ha/commit/39ef944d7e16120f127027efb4e51e0f2de90520))
* **deps:** update rknightion/.github action to v1.30.33 ([#556](https://github.com/rknightion/meraki-dashboard-ha/issues/556)) ([c87f5df](https://github.com/rknightion/meraki-dashboard-ha/commit/c87f5df8a09ffd850e2e29626aa6164d91d7b9a3))
* **deps:** update rknightion/.github action to v1.30.34 ([#557](https://github.com/rknightion/meraki-dashboard-ha/issues/557)) ([838bd16](https://github.com/rknightion/meraki-dashboard-ha/commit/838bd16f7665f6c89bc7836932b80112f29a069e))
* **deps:** update rknightion/.github action to v1.30.36 ([#558](https://github.com/rknightion/meraki-dashboard-ha/issues/558)) ([64cf893](https://github.com/rknightion/meraki-dashboard-ha/commit/64cf893fbfacc25cdbcdad029b9d18213bbdc882))
* **deps:** update rknightion/.github action to v1.31.1 ([#559](https://github.com/rknightion/meraki-dashboard-ha/issues/559)) ([33a33ee](https://github.com/rknightion/meraki-dashboard-ha/commit/33a33ee9362c591d65355ad96d33eaa8822ddabf))
* **deps:** update rknightion/.github action to v1.31.10 ([#568](https://github.com/rknightion/meraki-dashboard-ha/issues/568)) ([009b679](https://github.com/rknightion/meraki-dashboard-ha/commit/009b679f4f8aa24d2caea61874796c967c19eb1c))
* **deps:** update rknightion/.github action to v1.31.11 ([#573](https://github.com/rknightion/meraki-dashboard-ha/issues/573)) ([bfc770a](https://github.com/rknightion/meraki-dashboard-ha/commit/bfc770a86274f3276f059b624dc15a825eabb8e8))
* **deps:** update rknightion/.github action to v1.31.2 ([#560](https://github.com/rknightion/meraki-dashboard-ha/issues/560)) ([ed8c59a](https://github.com/rknightion/meraki-dashboard-ha/commit/ed8c59a54ec2d3e08f866a5616a1a5618f76dcaa))
* **deps:** update rknightion/.github action to v1.31.5 ([#561](https://github.com/rknightion/meraki-dashboard-ha/issues/561)) ([36874a1](https://github.com/rknightion/meraki-dashboard-ha/commit/36874a11dd236643cf7487281eae72d4b134b8a7))
* **deps:** update rknightion/.github action to v1.31.6 ([#562](https://github.com/rknightion/meraki-dashboard-ha/issues/562)) ([896434e](https://github.com/rknightion/meraki-dashboard-ha/commit/896434e13364f1fdc1c6a68fa0db19d82004ecc3))
* **deps:** update rknightion/.github action to v1.31.7 ([#564](https://github.com/rknightion/meraki-dashboard-ha/issues/564)) ([7f77dff](https://github.com/rknightion/meraki-dashboard-ha/commit/7f77dff15541893b81cddc21e419811d3fb13ce6))
* **deps:** update rknightion/.github action to v1.31.8 ([#565](https://github.com/rknightion/meraki-dashboard-ha/issues/565)) ([7629559](https://github.com/rknightion/meraki-dashboard-ha/commit/7629559aecc86a544dcce427bbd434baeaf0008d))
* **deps:** update rknightion/.github action to v1.31.9 ([#567](https://github.com/rknightion/meraki-dashboard-ha/issues/567)) ([4a063a8](https://github.com/rknightion/meraki-dashboard-ha/commit/4a063a89794f3173c3eb5a51c26d44876c043d7b))
* **deps:** update rknightion/.github action to v1.32.0 ([#576](https://github.com/rknightion/meraki-dashboard-ha/issues/576)) ([e5bc8ea](https://github.com/rknightion/meraki-dashboard-ha/commit/e5bc8ea5c6648a947f1d7ff9ddd65569c6916812))
* **deps:** update rknightion/.github action to v1.32.1 ([#578](https://github.com/rknightion/meraki-dashboard-ha/issues/578)) ([8be7487](https://github.com/rknightion/meraki-dashboard-ha/commit/8be7487a1b8d5454f3c244d12f06300d059d058a))
* **deps:** update rknightion/.github action to v1.32.2 ([#579](https://github.com/rknightion/meraki-dashboard-ha/issues/579)) ([c4e6d6a](https://github.com/rknightion/meraki-dashboard-ha/commit/c4e6d6a899eef3c8055bb7e6ad036f157c94bf4b))
* **deps:** update rknightion/.github action to v1.32.3 ([#580](https://github.com/rknightion/meraki-dashboard-ha/issues/580)) ([ef72023](https://github.com/rknightion/meraki-dashboard-ha/commit/ef72023ff4f8ff393b2ff3826081f6524ae70bd0))
* **deps:** update rknightion/.github action to v1.32.4 ([#582](https://github.com/rknightion/meraki-dashboard-ha/issues/582)) ([622af3f](https://github.com/rknightion/meraki-dashboard-ha/commit/622af3feb155c280dd5d3238fc8bd476e76777bb))
* **deps:** update rknightion/.github action to v1.32.5 ([#583](https://github.com/rknightion/meraki-dashboard-ha/issues/583)) ([342ed1a](https://github.com/rknightion/meraki-dashboard-ha/commit/342ed1ab2a520dbe2b7cce0989a5bce9638e0507))
* **deps:** update rknightion/.github action to v1.32.7 ([#587](https://github.com/rknightion/meraki-dashboard-ha/issues/587)) ([0d0478f](https://github.com/rknightion/meraki-dashboard-ha/commit/0d0478f1b5cbb2171c8f09b34f7e7c9917ef32f8))
* **deps:** update rknightion/.github action to v1.35.0 ([#592](https://github.com/rknightion/meraki-dashboard-ha/issues/592)) ([f72ec66](https://github.com/rknightion/meraki-dashboard-ha/commit/f72ec66f6628ab5678b3a35cc432ffeab430d33c))
* **deps:** update rknightion/.github action to v1.39.0 ([#595](https://github.com/rknightion/meraki-dashboard-ha/issues/595)) ([7aae3de](https://github.com/rknightion/meraki-dashboard-ha/commit/7aae3de1514c3557198b0837e869011ef1068df5))
* **deps:** update rknightion/.github action to v1.39.0 ([#596](https://github.com/rknightion/meraki-dashboard-ha/issues/596)) ([c8ef6f1](https://github.com/rknightion/meraki-dashboard-ha/commit/c8ef6f1b49a1c19b2888f7eb122f5428ebeff0fc))
* **deps:** update step-security/harden-runner action to v2.22.3 ([#488](https://github.com/rknightion/meraki-dashboard-ha/issues/488)) ([27cc5ca](https://github.com/rknightion/meraki-dashboard-ha/commit/27cc5cabbbacc242559a98d4fa0aaba47cb6962e))
* **deps:** update step-security/harden-runner action to v2.23.0 ([#531](https://github.com/rknightion/meraki-dashboard-ha/issues/531)) ([4489a73](https://github.com/rknightion/meraki-dashboard-ha/commit/4489a73901f65e91e5b11a2876de4f9042a7b435))
* **loop:** drop the dated archive file name from LOOP.md ([#511](https://github.com/rknightion/meraki-dashboard-ha/issues/511)) ([781d53d](https://github.com/rknightion/meraki-dashboard-ha/commit/781d53d733784708c7595f85937bb1d6c4301376))
* **privacy:** allow the MerakiAuthenticationError class name in the privacy sweep ([22a2a62](https://github.com/rknightion/meraki-dashboard-ha/commit/22a2a628162531f3d116a1379a2f6668bdf884a1))
* remove Bugbot config ([#585](https://github.com/rknightion/meraki-dashboard-ha/issues/585)) ([101cdae](https://github.com/rknightion/meraki-dashboard-ha/commit/101cdae58024d8162d669b37e4f7b1ecb3ac675e))
* remove the .cursor folder ([#586](https://github.com/rknightion/meraki-dashboard-ha/issues/586)) ([aba8f50](https://github.com/rknightion/meraki-dashboard-ha/commit/aba8f50e5952986c333ce42ba56aa7c718176fe9))
* retire legacy review configuration ([c42d036](https://github.com/rknightion/meraki-dashboard-ha/commit/c42d036a3fe304eef6c7eceff38c3065a08aa0f8))
* **tracker:** commit the legacy id map ([#506](https://github.com/rknightion/meraki-dashboard-ha/issues/506)) ([d9fc4d6](https://github.com/rknightion/meraki-dashboard-ha/commit/d9fc4d6ec033464dc405c08198228a0fd7921d56))
* **tracker:** cut over to GitHub issues ([#507](https://github.com/rknightion/meraki-dashboard-ha/issues/507)) ([9a5579e](https://github.com/rknightion/meraki-dashboard-ha/commit/9a5579e0e145b446b590bde12b7c94407c54d74b))
* **tracker:** move the board documents to .github/tracker/history and remove backlog/ ([#510](https://github.com/rknightion/meraki-dashboard-ha/issues/510)) ([a1b2f7b](https://github.com/rknightion/meraki-dashboard-ha/commit/a1b2f7b9fa8d11813dc079f9aae073071268c759)), closes [#509](https://github.com/rknightion/meraki-dashboard-ha/issues/509)
* **tracker:** wire the tracker recipes, PR template and evidence check ([#498](https://github.com/rknightion/meraki-dashboard-ha/issues/498)) ([0bac7f8](https://github.com/rknightion/meraki-dashboard-ha/commit/0bac7f89182281a085430430abe345a499fbe2a6))
* **vended:** sync from rknightion/.github main ([#508](https://github.com/rknightion/meraki-dashboard-ha/issues/508)) ([2cca358](https://github.com/rknightion/meraki-dashboard-ha/commit/2cca3586580425d0e992ad2461565b83f855c19d))
* **vended:** sync from rknightion/.github main ([#512](https://github.com/rknightion/meraki-dashboard-ha/issues/512)) ([6e1ef54](https://github.com/rknightion/meraki-dashboard-ha/commit/6e1ef54b46474ad700e21a9de1faf52c884f99e5))
* **vended:** sync from rknightion/.github main ([#517](https://github.com/rknightion/meraki-dashboard-ha/issues/517)) ([623c23d](https://github.com/rknightion/meraki-dashboard-ha/commit/623c23df233a81551bfe39b593dae25b99a33cbe))
* **vended:** sync from rknightion/.github main ([#536](https://github.com/rknightion/meraki-dashboard-ha/issues/536)) ([38b4d54](https://github.com/rknightion/meraki-dashboard-ha/commit/38b4d543345ab218963c1c357c3616b4788a5ed3))
* **vended:** sync from rknightion/.github main ([#540](https://github.com/rknightion/meraki-dashboard-ha/issues/540)) ([4795a31](https://github.com/rknightion/meraki-dashboard-ha/commit/4795a31a2e8075c377e69df247cd72bf06d84a96))
* **vended:** sync from rknightion/.github main ([#570](https://github.com/rknightion/meraki-dashboard-ha/issues/570)) ([096dce6](https://github.com/rknightion/meraki-dashboard-ha/commit/096dce6523b0df55d3a58ffe5cbd592df5c2cd83))
* **vended:** sync from rknightion/.github main ([#572](https://github.com/rknightion/meraki-dashboard-ha/issues/572)) ([e67940e](https://github.com/rknightion/meraki-dashboard-ha/commit/e67940e596a6943ae4f5e9de6bd55af9b03293e0))
* **vended:** sync from rknightion/.github main ([#588](https://github.com/rknightion/meraki-dashboard-ha/issues/588)) ([3f67062](https://github.com/rknightion/meraki-dashboard-ha/commit/3f670627e27d06fe99699193edb847feb10a170b))
* **vended:** sync from rknightion/.github main ([#594](https://github.com/rknightion/meraki-dashboard-ha/issues/594)) ([660d15e](https://github.com/rknightion/meraki-dashboard-ha/commit/660d15e09ee85df552e80ce0af1898aa72655f25))
* **vended:** sync from rknightion/.github main ([#597](https://github.com/rknightion/meraki-dashboard-ha/issues/597)) ([6fd46a3](https://github.com/rknightion/meraki-dashboard-ha/commit/6fd46a31fc4eb88c46efb35a763930bed5276871))

## [0.40.0](https://github.com/rknightion/meraki-dashboard-ha/compare/v0.39.1...v0.40.0) (2026-10-21)


### Features

* **docs:** take the fleet project icon for the site logo and favicon ([7973a7f](https://github.com/rknightion/meraki-dashboard-ha/commit/7973a7f5af38bcefa7afd34793b1af6bb4ca0516))
* **docs:** take the fleet-generated social card ([2161a1c](https://github.com/rknightion/meraki-dashboard-ha/commit/2161a1c813964d95e8dc6029f954961d90082a67))
* mint release-please token from the OpenBao broker ([d1373f5](https://github.com/rknightion/meraki-dashboard-ha/commit/d1373f5f788da6891b071478b9686cd3803fef35))
* mint the docs-sync token from the OpenBao broker ([03b41d9](https://github.com/rknightion/meraki-dashboard-ha/commit/03b41d9d72730f6854562dec6f752d9aff0b2a41))


### Bug Fixes

* apply CodeRabbit auto-fixes ([c7a0f58](https://github.com/rknightion/meraki-dashboard-ha/commit/c7a0f58c2c9b4f3759d3a9c14ec7d378ef35e36c))
* author is Rob Knight, not Rob Knighton ([a8daaa1](https://github.com/rknightion/meraki-dashboard-ha/commit/a8daaa1dc94d58c054c3c379cf7ccfa1e03f690c))
* **deps:** replace compromised development CA bundles ([e4930b2](https://github.com/rknightion/meraki-dashboard-ha/commit/e4930b2cd0e5c835ce746821dc23b94f8948df05))
* **deps:** update dependency meraki to v4 ([#319](https://github.com/rknightion/meraki-dashboard-ha/issues/319)) ([0b06a32](https://github.com/rknightion/meraki-dashboard-ha/commit/0b06a32a069ab276e4215d6df6978316f80bf49b))
* **deps:** update dependency meraki to v4.3.1 ([#327](https://github.com/rknightion/meraki-dashboard-ha/issues/327)) ([a3ec5d7](https://github.com/rknightion/meraki-dashboard-ha/commit/a3ec5d76d101ea7a33f50390714ead73f875100e))
* **deps:** update dependency meraki to v4.4.0 ([#346](https://github.com/rknightion/meraki-dashboard-ha/issues/346)) ([0acad93](https://github.com/rknightion/meraki-dashboard-ha/commit/0acad930c16f944b06140e2dd88e2fca1462bf9f))
* **deps:** update dependency meraki to v4.5.0 ([#396](https://github.com/rknightion/meraki-dashboard-ha/issues/396)) ([c5d38bb](https://github.com/rknightion/meraki-dashboard-ha/commit/c5d38bbb0007650688e0da8972c4bc07033b519c))
* **deps:** update dependency meraki to v4.6.0 ([#441](https://github.com/rknightion/meraki-dashboard-ha/issues/441)) ([271aab4](https://github.com/rknightion/meraki-dashboard-ha/commit/271aab4e61f87c32e2932fb8cbffde745ccf8526))
* **deps:** update dependency meraki to v4.7.0 ([#455](https://github.com/rknightion/meraki-dashboard-ha/issues/455)) ([7d1b20c](https://github.com/rknightion/meraki-dashboard-ha/commit/7d1b20cdde02977d19566d59d7e70dbf1a399d2f))
* pass the JWT role explicitly for docs-sync ([4aa5ae5](https://github.com/rknightion/meraki-dashboard-ha/commit/4aa5ae50ec022b7a7db02a0ea621f148e096e538))


### Documentation

* add troubleshooting, security and comparison pages ([f32dc47](https://github.com/rknightion/meraki-dashboard-ha/commit/f32dc47cd7c0c8aebf7cb1920f82b1e55d1d2e97))
* adopt canonical routing and bounded root rescue ([0398a67](https://github.com/rknightion/meraki-dashboard-ha/commit/0398a67e23082a596e649a347d1fb0090b97bafc))
* adopt the m7kni.io inverted docs model ([70e69f0](https://github.com/rknightion/meraki-dashboard-ha/commit/70e69f0fc732aa2cd97635d50dbd5deebd2c448e))
* **agents:** custom_components/meraki_dashboard to AGENTS.md standard ([baf9420](https://github.com/rknightion/meraki-dashboard-ha/commit/baf9420973ca22fc158579e56a378c7da7258ab6))
* **agents:** drop stale history, cached facts and restated global rules ([0053828](https://github.com/rknightion/meraki-dashboard-ha/commit/0053828bbc615a7791fb1f366885a414408b4b91))
* **agents:** drop testing rule now owned by the global policy ([7dab662](https://github.com/rknightion/meraki-dashboard-ha/commit/7dab66217cf82b9dc8bf818e57627ed9781f06e2))
* **agents:** meraki-dashboard-ha root to AGENTS.md standard ([d9f195b](https://github.com/rknightion/meraki-dashboard-ha/commit/d9f195ba958edb43f43cbf468dbb8abc2a12d7dd))
* **agents:** remove custom_components/meraki_dashboard/hubs agent file ([c2877d8](https://github.com/rknightion/meraki-dashboard-ha/commit/c2877d887f6748b6fe843c49f13643a8bf6713f0))
* **agents:** review fix custom_components/meraki_dashboard ([694825d](https://github.com/rknightion/meraki-dashboard-ha/commit/694825d06e3e01d8bf532444c896f1ddc11133ca))
* **agents:** review fix meraki-dashboard-ha root ([c680e3b](https://github.com/rknightion/meraki-dashboard-ha/commit/c680e3b7177331cb95e9d41a88c053eaaa1a4f3f))
* **agents:** tests to AGENTS.md standard ([e31bbf2](https://github.com/rknightion/meraki-dashboard-ha/commit/e31bbf28871f85765894840d7674d562f6512a60))
* align recovery contracts and compaction evidence ([300ea2b](https://github.com/rknightion/meraki-dashboard-ha/commit/300ea2b5ba41fc2f9cbe8f105ae80eed4f309a3b))
* **assets:** replace the social card with one for this project ([e9ec4e9](https://github.com/rknightion/meraki-dashboard-ha/commit/e9ec4e96ff138f42e8daf68ec84f30826982faa8))
* **backlog:** sync fan-out protocol — CodeRabbit review gate ([65aacef](https://github.com/rknightion/meraki-dashboard-ha/commit/65aacef251fe8bc09f40c1c39dc2be01ecdcaa83))
* **backlog:** sync fan-out protocol — success criteria vs write authority ([f884e6e](https://github.com/rknightion/meraki-dashboard-ha/commit/f884e6e1484b1e04886f2389f0c575df76ca9335))
* correct archive and index after issue deletion ([62571e6](https://github.com/rknightion/meraki-dashboard-ha/commit/62571e60e6088cbdfb28cba58c71d7fdef154c5a))
* drop unused CDN scripts, including a redundant mermaid ([3be0b2f](https://github.com/rknightion/meraki-dashboard-ha/commit/3be0b2f1bb49027442244aab76ea7db582c405da))
* fix broken internal links ([5b24eef](https://github.com/rknightion/meraki-dashboard-ha/commit/5b24eef5fd459727c7199c9f27e5a764f4093b33))
* publish canonical agent documents ([076767e](https://github.com/rknightion/meraki-dashboard-ha/commit/076767eff592432f5f95a9a0b9928d88a2de1648))
* publish canonical agent documents ([e61c304](https://github.com/rknightion/meraki-dashboard-ha/commit/e61c304ce5df2b466d37cb93ecf5cf078a98240d))
* publish canonical agent documents ([fd2ac60](https://github.com/rknightion/meraki-dashboard-ha/commit/fd2ac60305969173e39ef80e694555721ba5dff1))
* publish canonical agent documents ([b9d3d74](https://github.com/rknightion/meraki-dashboard-ha/commit/b9d3d7435a426a6fe8fa11b406561eb1ba494607))
* publish canonical agent documents ([a58f8aa](https://github.com/rknightion/meraki-dashboard-ha/commit/a58f8aac5af4dc924174596c1f03419e40fae189))
* publish canonical agent documents ([b3fd88b](https://github.com/rknightion/meraki-dashboard-ha/commit/b3fd88b5a2c6d3966d41fbd733361e0e6feb3c0f))
* publish canonical agent documents ([0895c99](https://github.com/rknightion/meraki-dashboard-ha/commit/0895c9934b3d19f03d0a04f958cbd242eb3aa8d7))
* publish canonical agent documents ([3a59fd0](https://github.com/rknightion/meraki-dashboard-ha/commit/3a59fd0c7a32d029549c4e6351d8fdfcd984bc11))
* publish canonical agent documents ([d3acdbf](https://github.com/rknightion/meraki-dashboard-ha/commit/d3acdbf6682b931ef316fcc8bab13d0fee447dd6))
* publish canonical agent documents ([6dd4a09](https://github.com/rknightion/meraki-dashboard-ha/commit/6dd4a095ca934ac56e3fba778fc743bd18eeae4b))
* publish canonical agent documents ([fb7769c](https://github.com/rknightion/meraki-dashboard-ha/commit/fb7769c57aacb5ca0bca1c169a1e06d1266d51e3))
* publish canonical agent documents ([29524fb](https://github.com/rknightion/meraki-dashboard-ha/commit/29524fb72e13ddba8e95e7a6eeca87189e8af007))
* publish canonical agent documents ([e319c27](https://github.com/rknightion/meraki-dashboard-ha/commit/e319c27402da5647765b9c2294ce93446a0bdb31))
* publish canonical agent documents ([62ea7e8](https://github.com/rknightion/meraki-dashboard-ha/commit/62ea7e87cc8a38984523117d3927dcd64b6db376))
* publish canonical agent documents ([8b599da](https://github.com/rknightion/meraki-dashboard-ha/commit/8b599da5bcb27855ecf7c62592f98fef61e76557))
* publish canonical agent documents ([622109a](https://github.com/rknightion/meraki-dashboard-ha/commit/622109a7defeb508394c347e1453f0ca013b003e))
* publish canonical agent documents ([fa3b396](https://github.com/rknightion/meraki-dashboard-ha/commit/fa3b3969bda74c3802418122f11df37da86b4177))
* publish canonical agent documents ([a626678](https://github.com/rknightion/meraki-dashboard-ha/commit/a626678f7190ff394385c4629685efc88d73522d))
* publish canonical agent documents ([48daa57](https://github.com/rknightion/meraki-dashboard-ha/commit/48daa57cf69e6fb672d23cae22b7820f8f1fbc01))
* publish canonical agent documents ([4c57c05](https://github.com/rknightion/meraki-dashboard-ha/commit/4c57c059ecf89008ae612968f41192d8fa1615ae))
* publish canonical agent documents ([e3e1578](https://github.com/rknightion/meraki-dashboard-ha/commit/e3e1578041b65615da1da490fae3913d569a1028))
* publish canonical agent documents ([4d202b8](https://github.com/rknightion/meraki-dashboard-ha/commit/4d202b8ec5b7281efe5f1a781207ca0831589a44))
* publish canonical agent documents ([1e0028a](https://github.com/rknightion/meraki-dashboard-ha/commit/1e0028a043cc66440bc92c1d360a6a1758d4caf7))
* publish canonical agent documents ([6eff5e3](https://github.com/rknightion/meraki-dashboard-ha/commit/6eff5e35f9043ea1c0ec25b80aeda27418bc3218))
* publish canonical agent documents ([06a862d](https://github.com/rknightion/meraki-dashboard-ha/commit/06a862d2303928f4db8a2ec775cb9b85cbc800ff))
* publish canonical agent documents ([32255df](https://github.com/rknightion/meraki-dashboard-ha/commit/32255dfc71e2babb943ca3ed76fb99877f8f7760))
* publish canonical agent documents ([9e4fe5b](https://github.com/rknightion/meraki-dashboard-ha/commit/9e4fe5bea0b9e1aaf580013c109ac22c37af6baa))
* publish canonical agent documents ([801c9a1](https://github.com/rknightion/meraki-dashboard-ha/commit/801c9a1a40c23c7fb0ef0662f454873c727f3d65))
* publish canonical agent documents ([fe42941](https://github.com/rknightion/meraki-dashboard-ha/commit/fe42941d0ea571a13b70d2ccaf76ca1843bcf915))
* publish canonical agent documents ([148350d](https://github.com/rknightion/meraki-dashboard-ha/commit/148350d47067c6b5c620af91a3da3a1eb1beae22))
* publish canonical agent documents ([8f74866](https://github.com/rknightion/meraki-dashboard-ha/commit/8f7486647eb883dbb5014328ef983d56b5dcba65))
* publish canonical agent documents ([cb070f2](https://github.com/rknightion/meraki-dashboard-ha/commit/cb070f227b2e638249f8fd27de56a5f6b7952014))
* publish canonical agent documents ([051f347](https://github.com/rknightion/meraki-dashboard-ha/commit/051f34738c02b6bf31485823d024dd90ec03a46f))
* publish canonical agent documents ([43e234a](https://github.com/rknightion/meraki-dashboard-ha/commit/43e234a483f89640b4deeeceb76e7bf4883bf293))
* publish canonical agent documents ([9811d37](https://github.com/rknightion/meraki-dashboard-ha/commit/9811d3776a69cfe7430a9ef837b7f4ab95f5761e))
* publish canonical agent documents ([c46606c](https://github.com/rknightion/meraki-dashboard-ha/commit/c46606c3c30c0baeac5bfb49ef4aec3b10d73ac4))
* publish canonical agent documents ([0190164](https://github.com/rknightion/meraki-dashboard-ha/commit/019016402250d98b96995ae4f0a78d51d91c8074))
* publish canonical agent documents ([d3bb697](https://github.com/rknightion/meraki-dashboard-ha/commit/d3bb697c89012505cd1b7c968adea5ee9c2edffd))
* publish canonical agent documents ([1ba9414](https://github.com/rknightion/meraki-dashboard-ha/commit/1ba94148adea5dd54d1d7b439fa498b1cc9262e1))
* publish canonical agent documents ([efd2b66](https://github.com/rknightion/meraki-dashboard-ha/commit/efd2b6650f27512b036bf8b02ae12af4ab33b331))
* publish canonical agent documents ([ebaba7e](https://github.com/rknightion/meraki-dashboard-ha/commit/ebaba7ec55e049bc2a223b9dd5b64898e60e8839))
* publish canonical agent documents ([897ad97](https://github.com/rknightion/meraki-dashboard-ha/commit/897ad9787787067859d0c8425c29281f4a0cdd21))
* publish canonical agent documents ([d05d3ee](https://github.com/rknightion/meraki-dashboard-ha/commit/d05d3ee0f174bc168c233c6a8d55c1f841cedbbd))
* publish canonical agent documents ([1edc188](https://github.com/rknightion/meraki-dashboard-ha/commit/1edc188bc070c3bfff1f61197a2bb2c2670609c3))
* publish canonical agent documents ([35c7aff](https://github.com/rknightion/meraki-dashboard-ha/commit/35c7aff6d14acc85ce0695cceaefffa6920aa73b))
* publish public Backlog workspace ([5cf15ad](https://github.com/rknightion/meraki-dashboard-ha/commit/5cf15adabe2337f14ae99da07cda95b31c4f729f))
* put a copy-paste quickstart on the landing page ([708b70c](https://github.com/rknightion/meraki-dashboard-ha/commit/708b70cad6b33095dffec22e5aeb4b81b02794f8))
* re-import fan-out protocol (context-cost rules) ([c2c338f](https://github.com/rknightion/meraki-dashboard-ha/commit/c2c338f9017c5c233c281d7ac116996ac40126a6))
* re-import the fan-out protocol at c1e6cb0 ([50a1ab9](https://github.com/rknightion/meraki-dashboard-ha/commit/50a1ab9962d7b2ce06b6b7d77595d15ac579606c))
* re-render the fan-out protocol from agent-docs ([42aad00](https://github.com/rknightion/meraki-dashboard-ha/commit/42aad000b3734da8732264040cb3bade1a52b3a3))
* re-render the fan-out protocol from agent-docs 711db6c ([e4b6be9](https://github.com/rknightion/meraki-dashboard-ha/commit/e4b6be9a6adfc112182860eb7904256d250b8b1b))
* re-render the fan-out protocol from agent-docs b0d76d8 ([88a53a5](https://github.com/rknightion/meraki-dashboard-ha/commit/88a53a54d1574cd0e67b30b9510152e78247783d))
* **readme:** lead with what the project is ([0b78637](https://github.com/rknightion/meraki-dashboard-ha/commit/0b7863753e01f1aed9d1c8fa9e5fb8d71fe9febf))
* sync agent-docs, a wave's launch message is a file not a chat block ([3cf3fd9](https://github.com/rknightion/meraki-dashboard-ha/commit/3cf3fd9eeabe6df72d984d37c53ca4520d064a7b))
* sync approved fan-out scheduling and route verification ([4beafb1](https://github.com/rknightion/meraki-dashboard-ha/commit/4beafb119f604aa2ae4957346b0fa30caeb276b0))
* sync Astra routing and default wave reports to files ([1cb1ef7](https://github.com/rknightion/meraki-dashboard-ha/commit/1cb1ef77c3a4a5fb80fd00db5856143cd920faca))
* sync authorised Astra root judgement ([7af66d8](https://github.com/rknightion/meraki-dashboard-ha/commit/7af66d85c5f8c59943f6c38586d416f101899dad))
* sync authorised Astra root judgement ([cbeea2d](https://github.com/rknightion/meraki-dashboard-ha/commit/cbeea2d4fe692e463efbeb37cc15ed892d8bb6cc))
* sync cost-aware fan-out routing and prompt guidance ([9eacf62](https://github.com/rknightion/meraki-dashboard-ha/commit/9eacf6287cea3d7f7da127d02a14968fafc81c37))
* sync fan-out async decision-only guidance ([7cf12a8](https://github.com/rknightion/meraki-dashboard-ha/commit/7cf12a8b45280a28778e32cc3387953cf5af5e04))
* sync fan-out protocol from agent-docs ad7abd2 ([22fb8ce](https://github.com/rknightion/meraki-dashboard-ha/commit/22fb8ce8ee671a32ea3cb4136200459ed3362068))
* sync fan-out protocol, delegated root authority for unattended runs ([a233a18](https://github.com/rknightion/meraki-dashboard-ha/commit/a233a187e41c537a2d5297941fa54ac03bffd3b8))
* sync fan-out protocol, explicit add does not bound the commit ([67dae99](https://github.com/rknightion/meraki-dashboard-ha/commit/67dae99e7f5eb9b57bb8ca160124e430c22cb5b8))
* sync fixed Astra low orchestration and rescue routing ([3e24455](https://github.com/rknightion/meraki-dashboard-ha/commit/3e244554903726ba21b39cab8543c74d14bfb35d))
* sync nineteen-worker Codex fan-out guidance ([f844a2b](https://github.com/rknightion/meraki-dashboard-ha/commit/f844a2b1c1766bd9f2a7c62b773642caaa4e3d3c))
* sync optional Astra fan-out routing and run contracts ([3a106c7](https://github.com/rknightion/meraki-dashboard-ha/commit/3a106c70463e000d529d1abdea2b41d09387b54a))
* sync polling and integration contracts ([529fda1](https://github.com/rknightion/meraki-dashboard-ha/commit/529fda1b5ec5deb0d3a590b1219f449702e56e22))
* sync root async question policy ([3ea827a](https://github.com/rknightion/meraki-dashboard-ha/commit/3ea827a6218a71dffc508f26fab4402722a7e41c))
* sync same-session fan-out recovery contract ([441b95e](https://github.com/rknightion/meraki-dashboard-ha/commit/441b95e2b0ef0619b6c0bd4cf08d67c0cf5f1c11))
* sync wave orchestration and existing-root contracts ([f16e341](https://github.com/rknightion/meraki-dashboard-ha/commit/f16e3418b93ea11ad1e18eb237c5e07eddb32303))
* sync wave reliability and worktree contracts ([718c962](https://github.com/rknightion/meraki-dashboard-ha/commit/718c9628ff4f1e27a8b3d41e603f32521a0aeb4e))
* sync wave-root stage authority and lab-Mac GUI gate ([5ed47aa](https://github.com/rknightion/meraki-dashboard-ha/commit/5ed47aaa1959c310a0ba3afa4da0424b09bb09ea))
* **tracker:** align canonical fan-out protocol ([264cd14](https://github.com/rknightion/meraki-dashboard-ha/commit/264cd14ab2c5b75866553bb13d64e4c9b5da9b03))
* **tracker:** correct the canonical owner in the rendered header ([157d5c7](https://github.com/rknightion/meraki-dashboard-ha/commit/157d5c7b3c9863e119f6e27e68f6fec88d250315))
* **tracker:** normalise the closed-issues doc title ([3355243](https://github.com/rknightion/meraki-dashboard-ha/commit/33552431880d5ca688f13e7ba3f0da8a802321dd))
* **tracker:** re-import the fan-out protocol from canonical ([3efe250](https://github.com/rknightion/meraki-dashboard-ha/commit/3efe2501961fb8fe40ef4953d7a835089396c051))
* **tracker:** render agent documents from the canonical source ([6a4f722](https://github.com/rknightion/meraki-dashboard-ha/commit/6a4f72298adb8c3cd26f3a7b9d9fef35c6c191e8))


### Miscellaneous Chores

* add cloud environment setup script ([66398bd](https://github.com/rknightion/meraki-dashboard-ha/commit/66398bd56ee792e373e119fd8a0766b47e79023b))
* add cloud environment setup script (Codex / Claude compatible) ([bc27a31](https://github.com/rknightion/meraki-dashboard-ha/commit/bc27a31263dbe6f37a143ab205eaaa1de1826d36))
* align CodeRabbit review configuration ([e4cb479](https://github.com/rknightion/meraki-dashboard-ha/commit/e4cb479af1dec503bac0c49c30250e979b112ff2))
* **backlog:** add MDH-0007 — migrate the repo task surface to just ([0634839](https://github.com/rknightion/meraki-dashboard-ha/commit/0634839332904ba610edb6fd209a566799c38472))
* **backlog:** close the just migration task ([7292c42](https://github.com/rknightion/meraki-dashboard-ha/commit/7292c42974af651524c03820f42f9194ce6b55d2))
* **backlog:** ratify ci as the sanctioned superset of check ([ec4cf7a](https://github.com/rknightion/meraki-dashboard-ha/commit/ec4cf7a71f7f4b00eb454d6d3107b4c73ecabd5b))
* **backlog:** wire the fleet migration ordering into this task ([088c2fb](https://github.com/rknightion/meraki-dashboard-ha/commit/088c2fb4ab3b30935b5f23b4b030633c296628f5))
* **build:** migrate the task surface to just ([7b233f9](https://github.com/rknightion/meraki-dashboard-ha/commit/7b233f9397ee316ea88bcaf17b22733d5eba799d))
* **deps:** lock file maintenance ([#311](https://github.com/rknightion/meraki-dashboard-ha/issues/311)) ([5ac3a74](https://github.com/rknightion/meraki-dashboard-ha/commit/5ac3a746a3cac799fa4b9bf4276a657951cdbdc8))
* **deps:** lock file maintenance ([#322](https://github.com/rknightion/meraki-dashboard-ha/issues/322)) ([05aeda7](https://github.com/rknightion/meraki-dashboard-ha/commit/05aeda771a31681cd9953fb92eca3a963e4c912b))
* **deps:** lock file maintenance ([#331](https://github.com/rknightion/meraki-dashboard-ha/issues/331)) ([db46c31](https://github.com/rknightion/meraki-dashboard-ha/commit/db46c319bd56f26a733bd232bac199fe59b839a0))
* **deps:** lock file maintenance ([#332](https://github.com/rknightion/meraki-dashboard-ha/issues/332)) ([20941fc](https://github.com/rknightion/meraki-dashboard-ha/commit/20941fc822c7ed73c0da50f050a7e46e1be2750a))
* **deps:** lock file maintenance ([#341](https://github.com/rknightion/meraki-dashboard-ha/issues/341)) ([0729cec](https://github.com/rknightion/meraki-dashboard-ha/commit/0729cecde2e55a28e5132b1c3ecf3560f7206e85))
* **deps:** lock file maintenance ([#342](https://github.com/rknightion/meraki-dashboard-ha/issues/342)) ([947c278](https://github.com/rknightion/meraki-dashboard-ha/commit/947c278af91ef6e2e9bdc56ae4233a0746e8869e))
* **deps:** lock file maintenance ([#351](https://github.com/rknightion/meraki-dashboard-ha/issues/351)) ([dfd5e87](https://github.com/rknightion/meraki-dashboard-ha/commit/dfd5e8739a629a40308d4fd610032a560553245d))
* **deps:** lock file maintenance ([#360](https://github.com/rknightion/meraki-dashboard-ha/issues/360)) ([2e9dc73](https://github.com/rknightion/meraki-dashboard-ha/commit/2e9dc73ab6754952a3418304dc4ec0fde9ab26bc))
* **deps:** lock file maintenance ([#369](https://github.com/rknightion/meraki-dashboard-ha/issues/369)) ([9075ef6](https://github.com/rknightion/meraki-dashboard-ha/commit/9075ef60c81be7accab51e9d17d37ff6b522918b))
* **deps:** lock file maintenance ([#388](https://github.com/rknightion/meraki-dashboard-ha/issues/388)) ([1ec9312](https://github.com/rknightion/meraki-dashboard-ha/commit/1ec93129c5e1fa87ad93f6d3a518bcf428cb77ce))
* **deps:** update actions/checkout action to v7.0.1 ([#334](https://github.com/rknightion/meraki-dashboard-ha/issues/334)) ([a992a0b](https://github.com/rknightion/meraki-dashboard-ha/commit/a992a0b3517c8e4173d1f83a820a2440061281a0))
* **deps:** update actions/setup-python action to v7 ([#333](https://github.com/rknightion/meraki-dashboard-ha/issues/333)) ([68193fb](https://github.com/rknightion/meraki-dashboard-ha/commit/68193fb6a5a374d8fd8eb70591aee5989a64907f))
* **deps:** update anthropics/claude-code-action action to v1.0.165 ([#308](https://github.com/rknightion/meraki-dashboard-ha/issues/308)) ([6831d08](https://github.com/rknightion/meraki-dashboard-ha/commit/6831d083f8d45606ae0a047b81d2b41bcaad688a))
* **deps:** update anthropics/claude-code-action action to v1.0.166 ([#312](https://github.com/rknightion/meraki-dashboard-ha/issues/312)) ([1a4c69b](https://github.com/rknightion/meraki-dashboard-ha/commit/1a4c69bf38ddcc73110548e4aea10edb866d7467))
* **deps:** update anthropics/claude-code-action action to v1.0.167 ([#315](https://github.com/rknightion/meraki-dashboard-ha/issues/315)) ([abd79b6](https://github.com/rknightion/meraki-dashboard-ha/commit/abd79b686e5ea00444c977dafaeb533e517d096d))
* **deps:** update anthropics/claude-code-action action to v1.0.168 ([#316](https://github.com/rknightion/meraki-dashboard-ha/issues/316)) ([5d169e0](https://github.com/rknightion/meraki-dashboard-ha/commit/5d169e031bb1412d8381ec97466a4c100204463e))
* **deps:** update anthropics/claude-code-action action to v1.0.169 ([#318](https://github.com/rknightion/meraki-dashboard-ha/issues/318)) ([ab8c09f](https://github.com/rknightion/meraki-dashboard-ha/commit/ab8c09f96d51476129ac7469d521099d2aa54f27))
* **deps:** update anthropics/claude-code-action action to v1.0.170 ([#320](https://github.com/rknightion/meraki-dashboard-ha/issues/320)) ([631a0c8](https://github.com/rknightion/meraki-dashboard-ha/commit/631a0c8e8fffc1ae4cf97a4c8fa8395835a73598))
* **deps:** update anthropics/claude-code-action action to v1.0.171 ([#321](https://github.com/rknightion/meraki-dashboard-ha/issues/321)) ([369121f](https://github.com/rknightion/meraki-dashboard-ha/commit/369121f6f84db2472bff1af1ed330791083709a6))
* **deps:** update anthropics/claude-code-action action to v1.0.172 ([#323](https://github.com/rknightion/meraki-dashboard-ha/issues/323)) ([43edf69](https://github.com/rknightion/meraki-dashboard-ha/commit/43edf69652abd1efd21d8bee082e831f3874accc))
* **deps:** update anthropics/claude-code-action action to v1.0.173 ([#324](https://github.com/rknightion/meraki-dashboard-ha/issues/324)) ([77a7949](https://github.com/rknightion/meraki-dashboard-ha/commit/77a7949e05ff1f3262e0eb82c0b294d2945353ec))
* **deps:** update anthropics/claude-code-action action to v1.0.174 ([#325](https://github.com/rknightion/meraki-dashboard-ha/issues/325)) ([60f6d61](https://github.com/rknightion/meraki-dashboard-ha/commit/60f6d613cca7069d61b6a17d0ac889a80fe75573))
* **deps:** update anthropics/claude-code-action action to v1.0.175 ([#326](https://github.com/rknightion/meraki-dashboard-ha/issues/326)) ([73975d4](https://github.com/rknightion/meraki-dashboard-ha/commit/73975d45aa2a7227b11cd5e4c836e651008282f9))
* **deps:** update anthropics/claude-code-action action to v1.0.176 ([#328](https://github.com/rknightion/meraki-dashboard-ha/issues/328)) ([9aaac20](https://github.com/rknightion/meraki-dashboard-ha/commit/9aaac202e3a1e0ac0a245571f943e508476503d2))
* **deps:** update anthropics/claude-code-action action to v1.0.177 ([#329](https://github.com/rknightion/meraki-dashboard-ha/issues/329)) ([7fc8593](https://github.com/rknightion/meraki-dashboard-ha/commit/7fc85937350b7d8711646b2e27c5fc4a22253320))
* **deps:** update anthropics/claude-code-action action to v1.0.178 ([#330](https://github.com/rknightion/meraki-dashboard-ha/issues/330)) ([98e4c8a](https://github.com/rknightion/meraki-dashboard-ha/commit/98e4c8a785cc43a27a6eee4009fc5e7f262a0900))
* **deps:** update anthropics/claude-code-action action to v1.0.179 ([#335](https://github.com/rknightion/meraki-dashboard-ha/issues/335)) ([b5d3733](https://github.com/rknightion/meraki-dashboard-ha/commit/b5d3733ad64c190bfb01abb9835d85b59c261cf4))
* **deps:** update anthropics/claude-code-action action to v1.0.180 ([#337](https://github.com/rknightion/meraki-dashboard-ha/issues/337)) ([86ca5b4](https://github.com/rknightion/meraki-dashboard-ha/commit/86ca5b40670d916295447d61a224ae201963a69c))
* **deps:** update anthropics/claude-code-action action to v1.0.181 ([#338](https://github.com/rknightion/meraki-dashboard-ha/issues/338)) ([0ae8b1c](https://github.com/rknightion/meraki-dashboard-ha/commit/0ae8b1c12775ed3c99800cddcf54097979989acd))
* **deps:** update anthropics/claude-code-action action to v1.0.182 ([#339](https://github.com/rknightion/meraki-dashboard-ha/issues/339)) ([dcb696f](https://github.com/rknightion/meraki-dashboard-ha/commit/dcb696fba91497e5d9ed5aa324ee4b9d19154818))
* **deps:** update anthropics/claude-code-action action to v1.0.183 ([#340](https://github.com/rknightion/meraki-dashboard-ha/issues/340)) ([e1e3c68](https://github.com/rknightion/meraki-dashboard-ha/commit/e1e3c688130a9900a07f5e63fc5c24b1774b18ec))
* **deps:** update anthropics/claude-code-action action to v1.0.184 ([#343](https://github.com/rknightion/meraki-dashboard-ha/issues/343)) ([c1c1fbe](https://github.com/rknightion/meraki-dashboard-ha/commit/c1c1fbe96059fd4dc04497ead793501bc4bd5b9f))
* **deps:** update anthropics/claude-code-action action to v1.0.185 ([#344](https://github.com/rknightion/meraki-dashboard-ha/issues/344)) ([4157536](https://github.com/rknightion/meraki-dashboard-ha/commit/4157536c81bb1d37adbf577f3857c7d4bc21e47d))
* **deps:** update anthropics/claude-code-action action to v1.0.186 ([#347](https://github.com/rknightion/meraki-dashboard-ha/issues/347)) ([a02b0ba](https://github.com/rknightion/meraki-dashboard-ha/commit/a02b0baeb523d1b53843946bae900715caf0a2c9))
* **deps:** update anthropics/claude-code-action action to v1.0.187 ([#348](https://github.com/rknightion/meraki-dashboard-ha/issues/348)) ([fcd0395](https://github.com/rknightion/meraki-dashboard-ha/commit/fcd0395d6deb918845d97a8b848dd5845a0f604a))
* **deps:** update anthropics/claude-code-action action to v1.0.188 ([#349](https://github.com/rknightion/meraki-dashboard-ha/issues/349)) ([3beb6c1](https://github.com/rknightion/meraki-dashboard-ha/commit/3beb6c11e35a81e8e22734f24a92387705e4815c))
* **deps:** update anthropics/claude-code-action action to v1.0.189 ([#350](https://github.com/rknightion/meraki-dashboard-ha/issues/350)) ([28e2aa3](https://github.com/rknightion/meraki-dashboard-ha/commit/28e2aa3d407d5eeb248c582699bdb041b51e54cd))
* **deps:** update anthropics/claude-code-action action to v1.0.190 ([#352](https://github.com/rknightion/meraki-dashboard-ha/issues/352)) ([e9cd654](https://github.com/rknightion/meraki-dashboard-ha/commit/e9cd6545bd6a8f54db0484b2d36d78857c829ae8))
* **deps:** update anthropics/claude-code-action action to v1.0.191 ([#353](https://github.com/rknightion/meraki-dashboard-ha/issues/353)) ([d4209f1](https://github.com/rknightion/meraki-dashboard-ha/commit/d4209f1ef820b0338914f7642ccd52056607228c))
* **deps:** update anthropics/claude-code-action action to v1.0.192 ([#355](https://github.com/rknightion/meraki-dashboard-ha/issues/355)) ([bdfa280](https://github.com/rknightion/meraki-dashboard-ha/commit/bdfa280ab3db766628566a028e55d46e5d338dde))
* **deps:** update anthropics/claude-code-action action to v1.0.193 ([#357](https://github.com/rknightion/meraki-dashboard-ha/issues/357)) ([c1e9e5d](https://github.com/rknightion/meraki-dashboard-ha/commit/c1e9e5dc777042fbe915d4e659cb8faf44e9f94f))
* **deps:** update anthropics/claude-code-action action to v1.0.194 ([#361](https://github.com/rknightion/meraki-dashboard-ha/issues/361)) ([baa673a](https://github.com/rknightion/meraki-dashboard-ha/commit/baa673ab00663af0c92e8c216fa51b78b21bc19c))
* **deps:** update anthropics/claude-code-action action to v1.0.195 ([#362](https://github.com/rknightion/meraki-dashboard-ha/issues/362)) ([c410cf8](https://github.com/rknightion/meraki-dashboard-ha/commit/c410cf89eb359d9763d7f1f7d61b5e51b990a6a9))
* **deps:** update anthropics/claude-code-action action to v1.0.196 ([#363](https://github.com/rknightion/meraki-dashboard-ha/issues/363)) ([9141c7d](https://github.com/rknightion/meraki-dashboard-ha/commit/9141c7d25fdc4f1b109528e115590206f74ca5fe))
* **deps:** update anthropics/claude-code-action action to v1.0.197 ([#364](https://github.com/rknightion/meraki-dashboard-ha/issues/364)) ([4c02fd8](https://github.com/rknightion/meraki-dashboard-ha/commit/4c02fd84c7459cf8ea4afaa30fca948f065e7a49))
* **deps:** update anthropics/claude-code-action action to v1.0.198 ([#365](https://github.com/rknightion/meraki-dashboard-ha/issues/365)) ([2daafeb](https://github.com/rknightion/meraki-dashboard-ha/commit/2daafeba56826fab172e1546eb88d438375a72ff))
* **deps:** update anthropics/claude-code-action action to v1.0.199 ([#366](https://github.com/rknightion/meraki-dashboard-ha/issues/366)) ([67506fe](https://github.com/rknightion/meraki-dashboard-ha/commit/67506fe8cebe3e2a623bac1e53aa503b1e042b87))
* **deps:** update anthropics/claude-code-action action to v1.0.200 ([#367](https://github.com/rknightion/meraki-dashboard-ha/issues/367)) ([cddccb7](https://github.com/rknightion/meraki-dashboard-ha/commit/cddccb7c680ee5a7e684ba714c21103d7b432be6))
* **deps:** update anthropics/claude-code-action action to v1.0.201 ([#368](https://github.com/rknightion/meraki-dashboard-ha/issues/368)) ([80af919](https://github.com/rknightion/meraki-dashboard-ha/commit/80af919f4d9f7d04939f921565ca164046978223))
* **deps:** update anthropics/claude-code-action action to v1.0.202 ([#370](https://github.com/rknightion/meraki-dashboard-ha/issues/370)) ([be8d68a](https://github.com/rknightion/meraki-dashboard-ha/commit/be8d68aa4b24e533240bf2ac1dc59bf3ffd75ffa))
* **deps:** update anthropics/claude-code-action action to v1.0.204 ([#371](https://github.com/rknightion/meraki-dashboard-ha/issues/371)) ([30f0a55](https://github.com/rknightion/meraki-dashboard-ha/commit/30f0a55c33e530a1730fd1e77f5162d7ef33b8de))
* **deps:** update anthropics/claude-code-action action to v1.0.205 ([#372](https://github.com/rknightion/meraki-dashboard-ha/issues/372)) ([714bdfe](https://github.com/rknightion/meraki-dashboard-ha/commit/714bdfe84018b6d763d04d2a8d64826155809efc))
* **deps:** update anthropics/claude-code-action action to v1.0.206 ([#373](https://github.com/rknightion/meraki-dashboard-ha/issues/373)) ([7ac82ff](https://github.com/rknightion/meraki-dashboard-ha/commit/7ac82ff8ec95506ab9cd09b05ba92d3d5f869fbf))
* **deps:** update anthropics/claude-code-action action to v1.0.207 ([#374](https://github.com/rknightion/meraki-dashboard-ha/issues/374)) ([1ce0b60](https://github.com/rknightion/meraki-dashboard-ha/commit/1ce0b606f89dc92a20997b262f118681e3004872))
* **deps:** update anthropics/claude-code-action action to v1.0.208 ([#375](https://github.com/rknightion/meraki-dashboard-ha/issues/375)) ([37d27a2](https://github.com/rknightion/meraki-dashboard-ha/commit/37d27a27a1b0419264af9ffb849ef7b463918eb5))
* **deps:** update anthropics/claude-code-action action to v1.0.209 ([#376](https://github.com/rknightion/meraki-dashboard-ha/issues/376)) ([33f2968](https://github.com/rknightion/meraki-dashboard-ha/commit/33f29685485bc0f05de4307c7c063a50ce8637f1))
* **deps:** update anthropics/claude-code-action action to v1.0.210 ([#377](https://github.com/rknightion/meraki-dashboard-ha/issues/377)) ([3660dd7](https://github.com/rknightion/meraki-dashboard-ha/commit/3660dd7ef4fac73a5d84cfe8eda6c8d3d6b8bef3))
* **deps:** update anthropics/claude-code-action action to v1.0.211 ([#390](https://github.com/rknightion/meraki-dashboard-ha/issues/390)) ([19c79d5](https://github.com/rknightion/meraki-dashboard-ha/commit/19c79d51ad40fd9c87c4aca13440b602d435030a))
* **deps:** update anthropics/claude-code-action action to v1.0.212 ([#391](https://github.com/rknightion/meraki-dashboard-ha/issues/391)) ([a332b98](https://github.com/rknightion/meraki-dashboard-ha/commit/a332b984913431891e302394a803cc11c1199f5a))
* **deps:** update anthropics/claude-code-action action to v1.0.213 ([#392](https://github.com/rknightion/meraki-dashboard-ha/issues/392)) ([911ac20](https://github.com/rknightion/meraki-dashboard-ha/commit/911ac20366c5b8744d3a4a07bb26a3e2c3b1fa8f))
* **deps:** update anthropics/claude-code-action action to v1.0.216 ([#394](https://github.com/rknightion/meraki-dashboard-ha/issues/394)) ([607279f](https://github.com/rknightion/meraki-dashboard-ha/commit/607279fd04c7000f62051b6e0db202b6270768d6))
* **deps:** update anthropics/claude-code-action action to v1.0.217 ([#397](https://github.com/rknightion/meraki-dashboard-ha/issues/397)) ([7c6babc](https://github.com/rknightion/meraki-dashboard-ha/commit/7c6babc411d5feffc3d7d568fb19bfa3831a4e8e))
* **deps:** update anthropics/claude-code-action action to v1.0.218 ([#401](https://github.com/rknightion/meraki-dashboard-ha/issues/401)) ([4595384](https://github.com/rknightion/meraki-dashboard-ha/commit/45953841f794580b2d6884d7c6b807e57e43311a))
* **deps:** update anthropics/claude-code-action action to v1.0.219 ([#402](https://github.com/rknightion/meraki-dashboard-ha/issues/402)) ([408337c](https://github.com/rknightion/meraki-dashboard-ha/commit/408337cd3004a4bdccdd1029b592874002b896f5))
* **deps:** update anthropics/claude-code-action action to v1.0.220 ([#403](https://github.com/rknightion/meraki-dashboard-ha/issues/403)) ([d1d6aa6](https://github.com/rknightion/meraki-dashboard-ha/commit/d1d6aa6488433e5e845018f6537bf180e0ade15a))
* **deps:** update anthropics/claude-code-action action to v1.0.221 ([#405](https://github.com/rknightion/meraki-dashboard-ha/issues/405)) ([512e8ef](https://github.com/rknightion/meraki-dashboard-ha/commit/512e8efc820876cf4a59bf7ccc5878006bb4d8eb))
* **deps:** update anthropics/claude-code-action action to v1.0.222 ([#406](https://github.com/rknightion/meraki-dashboard-ha/issues/406)) ([2bc4af9](https://github.com/rknightion/meraki-dashboard-ha/commit/2bc4af93dd3a231b0ba558f3ce3d429b75c9baf8))
* **deps:** update anthropics/claude-code-action action to v1.0.223 ([#407](https://github.com/rknightion/meraki-dashboard-ha/issues/407)) ([a060ec8](https://github.com/rknightion/meraki-dashboard-ha/commit/a060ec82c4dd98aadc6e58d7026981ca39e6aa3d))
* **deps:** update anthropics/claude-code-action action to v1.0.224 ([#409](https://github.com/rknightion/meraki-dashboard-ha/issues/409)) ([f5ff503](https://github.com/rknightion/meraki-dashboard-ha/commit/f5ff5034486923587970cb7261b66e069bcffea1))
* **deps:** update anthropics/claude-code-action action to v1.0.225 ([#410](https://github.com/rknightion/meraki-dashboard-ha/issues/410)) ([0338675](https://github.com/rknightion/meraki-dashboard-ha/commit/0338675955366677320977c6c7b7dde72056cfde))
* **deps:** update anthropics/claude-code-action action to v1.0.226 ([#412](https://github.com/rknightion/meraki-dashboard-ha/issues/412)) ([2061deb](https://github.com/rknightion/meraki-dashboard-ha/commit/2061debd325df813e603fc1e1b7f0a2f237d4cb2))
* **deps:** update anthropics/claude-code-action action to v1.0.227 ([#413](https://github.com/rknightion/meraki-dashboard-ha/issues/413)) ([59b23e9](https://github.com/rknightion/meraki-dashboard-ha/commit/59b23e9fadac140f7b76a930124f1d10264407d0))
* **deps:** update anthropics/claude-code-action action to v1.0.228 ([#415](https://github.com/rknightion/meraki-dashboard-ha/issues/415)) ([95f214b](https://github.com/rknightion/meraki-dashboard-ha/commit/95f214b7f748394ba598d7ae111260cbe15f4afe))
* **deps:** update anthropics/claude-code-action action to v1.0.229 ([#416](https://github.com/rknightion/meraki-dashboard-ha/issues/416)) ([7205c40](https://github.com/rknightion/meraki-dashboard-ha/commit/7205c403fae8fd5c5efeb84a5fe78ebe25c4502c))
* **deps:** update anthropics/claude-code-action action to v1.0.230 ([#418](https://github.com/rknightion/meraki-dashboard-ha/issues/418)) ([52bd0fe](https://github.com/rknightion/meraki-dashboard-ha/commit/52bd0fefa17deaa41b681085ef24f459cecb7311))
* **deps:** update anthropics/claude-code-action action to v1.0.231 ([#419](https://github.com/rknightion/meraki-dashboard-ha/issues/419)) ([c4b7bbe](https://github.com/rknightion/meraki-dashboard-ha/commit/c4b7bbeb79f520910652a8da32970ef8baf12d02))
* **deps:** update anthropics/claude-code-action action to v1.0.232 ([#422](https://github.com/rknightion/meraki-dashboard-ha/issues/422)) ([6b7eec3](https://github.com/rknightion/meraki-dashboard-ha/commit/6b7eec33c5d0d096ed746009b866b9a64db80b5f))
* **deps:** update anthropics/claude-code-action action to v1.0.233 ([#424](https://github.com/rknightion/meraki-dashboard-ha/issues/424)) ([c128a33](https://github.com/rknightion/meraki-dashboard-ha/commit/c128a337e7c9e451d2f41c7a172131748f2ba399))
* **deps:** update anthropics/claude-code-action action to v1.0.234 ([#425](https://github.com/rknightion/meraki-dashboard-ha/issues/425)) ([f0cb0b4](https://github.com/rknightion/meraki-dashboard-ha/commit/f0cb0b47f978e33062696b5f716508a0e1ef48a1))
* **deps:** update anthropics/claude-code-action action to v1.0.235 ([#426](https://github.com/rknightion/meraki-dashboard-ha/issues/426)) ([b9a9a44](https://github.com/rknightion/meraki-dashboard-ha/commit/b9a9a44b68c96e4dacc38b983bafde3686364996))
* **deps:** update anthropics/claude-code-action action to v1.0.236 ([#429](https://github.com/rknightion/meraki-dashboard-ha/issues/429)) ([c8a0e99](https://github.com/rknightion/meraki-dashboard-ha/commit/c8a0e999250c7ea1690bf5a3a5a642c1b54fb523))
* **deps:** update anthropics/claude-code-action action to v1.0.237 ([#430](https://github.com/rknightion/meraki-dashboard-ha/issues/430)) ([293537e](https://github.com/rknightion/meraki-dashboard-ha/commit/293537e2e36b691fdf4c8e66ec36c9cca3cfb5d4))
* **deps:** update anthropics/claude-code-action action to v1.0.238 ([#431](https://github.com/rknightion/meraki-dashboard-ha/issues/431)) ([b1af239](https://github.com/rknightion/meraki-dashboard-ha/commit/b1af23991a2687880d1abe38f9f2b4c80f354040))
* **deps:** update anthropics/claude-code-action action to v1.0.239 ([#432](https://github.com/rknightion/meraki-dashboard-ha/issues/432)) ([05e82a1](https://github.com/rknightion/meraki-dashboard-ha/commit/05e82a1bddf7814438634844403263211453785e))
* **deps:** update anthropics/claude-code-action action to v1.0.240 ([#433](https://github.com/rknightion/meraki-dashboard-ha/issues/433)) ([6db868c](https://github.com/rknightion/meraki-dashboard-ha/commit/6db868cf68eafc9d21134414a0551ffc648de9ef))
* **deps:** update anthropics/claude-code-action action to v1.0.241 ([#435](https://github.com/rknightion/meraki-dashboard-ha/issues/435)) ([e9dd346](https://github.com/rknightion/meraki-dashboard-ha/commit/e9dd3466b834570e7301c9cad6ff2edcfe9000b1))
* **deps:** update anthropics/claude-code-action action to v1.0.242 ([#437](https://github.com/rknightion/meraki-dashboard-ha/issues/437)) ([1a649f1](https://github.com/rknightion/meraki-dashboard-ha/commit/1a649f1ec35bde54544f2f9415f47271f423b482))
* **deps:** update anthropics/claude-code-action action to v1.0.243 ([#438](https://github.com/rknightion/meraki-dashboard-ha/issues/438)) ([d38cf71](https://github.com/rknightion/meraki-dashboard-ha/commit/d38cf71356c6d43e501566791238a5bd760e11c7))
* **deps:** update anthropics/claude-code-action action to v1.0.244 ([#440](https://github.com/rknightion/meraki-dashboard-ha/issues/440)) ([cdc6466](https://github.com/rknightion/meraki-dashboard-ha/commit/cdc64669dd9292b8c0e97142a3bcb5db65847c11))
* **deps:** update anthropics/claude-code-action action to v1.0.245 ([#442](https://github.com/rknightion/meraki-dashboard-ha/issues/442)) ([4f5de1b](https://github.com/rknightion/meraki-dashboard-ha/commit/4f5de1b34b9ffee51d11e370fdd17ec81fa35d4f))
* **deps:** update anthropics/claude-code-action action to v1.0.246 ([#444](https://github.com/rknightion/meraki-dashboard-ha/issues/444)) ([e73032f](https://github.com/rknightion/meraki-dashboard-ha/commit/e73032fd90361fb69ae6fe05e1db7618b861f1c4))
* **deps:** update anthropics/claude-code-action action to v1.0.247 ([#445](https://github.com/rknightion/meraki-dashboard-ha/issues/445)) ([3d2d421](https://github.com/rknightion/meraki-dashboard-ha/commit/3d2d421129287d7147c5c633bc5f678ed09b6537))
* **deps:** update anthropics/claude-code-action action to v1.0.248 ([#446](https://github.com/rknightion/meraki-dashboard-ha/issues/446)) ([1c74207](https://github.com/rknightion/meraki-dashboard-ha/commit/1c74207a573da7b734fbe69d71b3de002b642652))
* **deps:** update anthropics/claude-code-action action to v1.0.249 ([#450](https://github.com/rknightion/meraki-dashboard-ha/issues/450)) ([97f5be0](https://github.com/rknightion/meraki-dashboard-ha/commit/97f5be0a9be654cec1af24d46cdf7f62aae8617e))
* **deps:** update anthropics/claude-code-action action to v1.0.250 ([#451](https://github.com/rknightion/meraki-dashboard-ha/issues/451)) ([b30b452](https://github.com/rknightion/meraki-dashboard-ha/commit/b30b45211b8db0af229a658d7756775a59b39d5a))
* **deps:** update anthropics/claude-code-action action to v1.0.251 ([#453](https://github.com/rknightion/meraki-dashboard-ha/issues/453)) ([f985592](https://github.com/rknightion/meraki-dashboard-ha/commit/f985592f1ce2a304bc3f83c01c4daf9f28a6ef13))
* **deps:** update anthropics/claude-code-action action to v1.0.252 ([#454](https://github.com/rknightion/meraki-dashboard-ha/issues/454)) ([984f262](https://github.com/rknightion/meraki-dashboard-ha/commit/984f2628fe6beeff7959cc859f74d8e2a2711c3f))
* **deps:** update anthropics/claude-code-action action to v1.0.253 ([#456](https://github.com/rknightion/meraki-dashboard-ha/issues/456)) ([dca4901](https://github.com/rknightion/meraki-dashboard-ha/commit/dca4901207609ddf11c29a45233d7c2b26b27f9b))
* **deps:** update anthropics/claude-code-action action to v1.0.254 ([#458](https://github.com/rknightion/meraki-dashboard-ha/issues/458)) ([796a2e7](https://github.com/rknightion/meraki-dashboard-ha/commit/796a2e7d808522d850c7cfadda055a69ceb4d548))
* **deps:** update anthropics/claude-code-action action to v1.0.255 ([#459](https://github.com/rknightion/meraki-dashboard-ha/issues/459)) ([3ac45c2](https://github.com/rknightion/meraki-dashboard-ha/commit/3ac45c23dcc30d804735f16e7fa560418e540e40))
* **deps:** update anthropics/claude-code-action action to v1.0.256 ([#460](https://github.com/rknightion/meraki-dashboard-ha/issues/460)) ([5a0c553](https://github.com/rknightion/meraki-dashboard-ha/commit/5a0c5538b88e6aa536c38abc48e915d3c3427c31))
* **deps:** update astral-sh/setup-uv action to v10 ([#354](https://github.com/rknightion/meraki-dashboard-ha/issues/354)) ([17e8e2d](https://github.com/rknightion/meraki-dashboard-ha/commit/17e8e2d10283cd918866ae95fba25a4db74e9d17))
* **deps:** update astral-sh/setup-uv action to v10.0.1 ([#356](https://github.com/rknightion/meraki-dashboard-ha/issues/356)) ([bb3aa31](https://github.com/rknightion/meraki-dashboard-ha/commit/bb3aa315f0fed5e9fa162c8e48eced221140a854))
* **deps:** update astral-sh/setup-uv action to v10.1.0 ([#404](https://github.com/rknightion/meraki-dashboard-ha/issues/404)) ([29b5521](https://github.com/rknightion/meraki-dashboard-ha/commit/29b552161df27ffb6f472bd73d311b396a81775c))
* **deps:** update astral-sh/setup-uv action to v10.2.0 ([#421](https://github.com/rknightion/meraki-dashboard-ha/issues/421)) ([372fc9e](https://github.com/rknightion/meraki-dashboard-ha/commit/372fc9e0f8d8f22f75157456ca9f662c4db4b702))
* **deps:** update astral-sh/setup-uv action to v10.3.0 ([#447](https://github.com/rknightion/meraki-dashboard-ha/issues/447)) ([0fe482f](https://github.com/rknightion/meraki-dashboard-ha/commit/0fe482ff8e6e747ac9c8cb8f80cc26bae6801b76))
* **deps:** update astral-sh/setup-uv action to v8.3.0 ([#310](https://github.com/rknightion/meraki-dashboard-ha/issues/310)) ([fd76158](https://github.com/rknightion/meraki-dashboard-ha/commit/fd761581d2582b66d2763d8d802a0bf3932f6b5d))
* **deps:** update astral-sh/setup-uv action to v8.3.1 ([#313](https://github.com/rknightion/meraki-dashboard-ha/issues/313)) ([90456c7](https://github.com/rknightion/meraki-dashboard-ha/commit/90456c7fdb0db9b74a7143936a4656fe22f98da2))
* **deps:** update astral-sh/setup-uv action to v8.3.2 ([#317](https://github.com/rknightion/meraki-dashboard-ha/issues/317)) ([ae3ac48](https://github.com/rknightion/meraki-dashboard-ha/commit/ae3ac48c91850776e4b17ce3926392938885b261))
* **deps:** update astral-sh/setup-uv action to v9 ([#336](https://github.com/rknightion/meraki-dashboard-ha/issues/336)) ([3ad3e6a](https://github.com/rknightion/meraki-dashboard-ha/commit/3ad3e6a1045615a09d307f20dc658954ddd2fe6b))
* **deps:** update codecov/codecov-action action to v7.1.0 ([#411](https://github.com/rknightion/meraki-dashboard-ha/issues/411)) ([0c0f6f6](https://github.com/rknightion/meraki-dashboard-ha/commit/0c0f6f6700e17bb4f84f79d3d8e3f7b5c5651d47))
* **deps:** update codecov/codecov-action action to v7.1.1 ([#414](https://github.com/rknightion/meraki-dashboard-ha/issues/414)) ([970413f](https://github.com/rknightion/meraki-dashboard-ha/commit/970413ffdadc7b57cd88c4421d92ba1ae2b187ca))
* **deps:** update dependency just to v1.59.0 ([#452](https://github.com/rknightion/meraki-dashboard-ha/issues/452)) ([f13af1c](https://github.com/rknightion/meraki-dashboard-ha/commit/f13af1cad38aa034c1d1a4fb8d73137448058860))
* **deps:** update rknightion/.github action to v1.10.0 ([#381](https://github.com/rknightion/meraki-dashboard-ha/issues/381)) ([ae91952](https://github.com/rknightion/meraki-dashboard-ha/commit/ae919524ad9946895c170f0a32b5417e52a83514))
* **deps:** update rknightion/.github action to v1.10.1 ([#382](https://github.com/rknightion/meraki-dashboard-ha/issues/382)) ([e06b475](https://github.com/rknightion/meraki-dashboard-ha/commit/e06b475bab31dc93bc66d2017737416644bc161c))
* **deps:** update rknightion/.github action to v1.13.0 ([#383](https://github.com/rknightion/meraki-dashboard-ha/issues/383)) ([9d79551](https://github.com/rknightion/meraki-dashboard-ha/commit/9d7955147a43656e6d2d16fe52e1dec5a9ef2f4a))
* **deps:** update rknightion/.github action to v1.15.0 ([#384](https://github.com/rknightion/meraki-dashboard-ha/issues/384)) ([044ffab](https://github.com/rknightion/meraki-dashboard-ha/commit/044ffaba00d49839586cb9d417f0ed5da46c2879))
* **deps:** update rknightion/.github action to v1.15.1 ([#385](https://github.com/rknightion/meraki-dashboard-ha/issues/385)) ([8fb63b3](https://github.com/rknightion/meraki-dashboard-ha/commit/8fb63b3a436aba7c74144f5e1abf3b0412510001))
* **deps:** update rknightion/.github action to v1.17.0 ([#386](https://github.com/rknightion/meraki-dashboard-ha/issues/386)) ([0ef02b2](https://github.com/rknightion/meraki-dashboard-ha/commit/0ef02b20bcd38072551c42100b4cbfcd43ae32f6))
* **deps:** update rknightion/.github action to v1.17.1 ([#387](https://github.com/rknightion/meraki-dashboard-ha/issues/387)) ([04f8134](https://github.com/rknightion/meraki-dashboard-ha/commit/04f8134f27f68bb89533bb73a26602c6bf99f1fa))
* **deps:** update rknightion/.github action to v1.18.0 ([#393](https://github.com/rknightion/meraki-dashboard-ha/issues/393)) ([1f93b8d](https://github.com/rknightion/meraki-dashboard-ha/commit/1f93b8d5d4301bcc079c4a1275f6d11641929298))
* **deps:** update rknightion/.github action to v1.20.0 ([#395](https://github.com/rknightion/meraki-dashboard-ha/issues/395)) ([31b420d](https://github.com/rknightion/meraki-dashboard-ha/commit/31b420d16bd85a5cbdd0befa182b88b1c4d6e54d))
* **deps:** update rknightion/.github action to v1.20.1 ([#398](https://github.com/rknightion/meraki-dashboard-ha/issues/398)) ([bbea09b](https://github.com/rknightion/meraki-dashboard-ha/commit/bbea09bff4851f0f6e21d230f4230e181449a591))
* **deps:** update rknightion/.github action to v1.21.0 ([#399](https://github.com/rknightion/meraki-dashboard-ha/issues/399)) ([1c91085](https://github.com/rknightion/meraki-dashboard-ha/commit/1c910854c4c3eedd267f413f1bbd273171abaa62))
* **deps:** update rknightion/.github action to v1.21.1 ([#408](https://github.com/rknightion/meraki-dashboard-ha/issues/408)) ([7fab814](https://github.com/rknightion/meraki-dashboard-ha/commit/7fab814493275777c59c9331b2ff0fbbd02f4f17))
* **deps:** update rknightion/.github action to v1.22.0 ([#417](https://github.com/rknightion/meraki-dashboard-ha/issues/417)) ([2adef22](https://github.com/rknightion/meraki-dashboard-ha/commit/2adef22d1fa892c63d110c588c7943908ec23426))
* **deps:** update rknightion/.github action to v1.23.0 ([#420](https://github.com/rknightion/meraki-dashboard-ha/issues/420)) ([1794fa4](https://github.com/rknightion/meraki-dashboard-ha/commit/1794fa46b740d37215ec45028fc9bc212d531c82))
* **deps:** update rknightion/.github action to v1.24.0 ([#423](https://github.com/rknightion/meraki-dashboard-ha/issues/423)) ([bcf03b4](https://github.com/rknightion/meraki-dashboard-ha/commit/bcf03b45868a51c58a4559b70cce766f4b672462))
* **deps:** update rknightion/.github action to v1.25.2 ([#427](https://github.com/rknightion/meraki-dashboard-ha/issues/427)) ([cbd12a6](https://github.com/rknightion/meraki-dashboard-ha/commit/cbd12a6caf126ecb0f2e6548369f53e2cb3d430d))
* **deps:** update rknightion/.github action to v1.25.3 ([#428](https://github.com/rknightion/meraki-dashboard-ha/issues/428)) ([a7d1c12](https://github.com/rknightion/meraki-dashboard-ha/commit/a7d1c12961188d78f4c243f51c99a7e9c47e0d00))
* **deps:** update rknightion/.github action to v1.25.4 ([#434](https://github.com/rknightion/meraki-dashboard-ha/issues/434)) ([5673067](https://github.com/rknightion/meraki-dashboard-ha/commit/567306739efe50471376feefce3bccb6714f797f))
* **deps:** update rknightion/.github action to v1.25.5 ([#436](https://github.com/rknightion/meraki-dashboard-ha/issues/436)) ([f1f459e](https://github.com/rknightion/meraki-dashboard-ha/commit/f1f459e0db76b6339415eb05dc11080269df78a0))
* **deps:** update rknightion/.github action to v1.25.7 ([#448](https://github.com/rknightion/meraki-dashboard-ha/issues/448)) ([41c305a](https://github.com/rknightion/meraki-dashboard-ha/commit/41c305a4050b609a205533017bc8a2c90e1b656e))
* **deps:** update rknightion/.github action to v1.25.8 ([#449](https://github.com/rknightion/meraki-dashboard-ha/issues/449)) ([1b68cc3](https://github.com/rknightion/meraki-dashboard-ha/commit/1b68cc3f0f2f2b67691104d12b5fb4a1fcfb3fe4))
* **deps:** update rknightion/.github action to v1.9.10 ([#380](https://github.com/rknightion/meraki-dashboard-ha/issues/380)) ([41c081a](https://github.com/rknightion/meraki-dashboard-ha/commit/41c081ad8762715fc28febbbc9a5450034500106))
* **deps:** update rknightion/.github action to v1.9.8 ([#378](https://github.com/rknightion/meraki-dashboard-ha/issues/378)) ([93a65a2](https://github.com/rknightion/meraki-dashboard-ha/commit/93a65a28961c091561919bd317b5ac4166f83794))
* **deps:** update rknightion/.github action to v1.9.9 ([#379](https://github.com/rknightion/meraki-dashboard-ha/issues/379)) ([7cffa5f](https://github.com/rknightion/meraki-dashboard-ha/commit/7cffa5fc3d55ba9f50cd51ace1cd2e8a1f6e5585))
* **deps:** update step-security/harden-runner action to v2.20.0 ([#314](https://github.com/rknightion/meraki-dashboard-ha/issues/314)) ([d263340](https://github.com/rknightion/meraki-dashboard-ha/commit/d263340253b319fad21b6cf72783ad291407fc40))
* **deps:** update step-security/harden-runner action to v2.20.1 ([#345](https://github.com/rknightion/meraki-dashboard-ha/issues/345)) ([e1714fc](https://github.com/rknightion/meraki-dashboard-ha/commit/e1714fc58862f5546737c9806b8fb9c272b3734d))
* **deps:** update step-security/harden-runner action to v2.21.0 ([#358](https://github.com/rknightion/meraki-dashboard-ha/issues/358)) ([e4cb81c](https://github.com/rknightion/meraki-dashboard-ha/commit/e4cb81cf83bf696f6ddedcbe914468fa1d3b1c0d))
* **deps:** update step-security/harden-runner action to v2.21.1 ([#389](https://github.com/rknightion/meraki-dashboard-ha/issues/389)) ([33dbace](https://github.com/rknightion/meraki-dashboard-ha/commit/33dbaced29df0eba2eabc9e90d61845dc25c5ee2))
* **deps:** update step-security/harden-runner action to v2.22.0 ([#439](https://github.com/rknightion/meraki-dashboard-ha/issues/439)) ([08142c9](https://github.com/rknightion/meraki-dashboard-ha/commit/08142c90d83e31815d673c21f84f98a7aafecdf2))
* **deps:** update step-security/harden-runner action to v2.22.1 ([#443](https://github.com/rknightion/meraki-dashboard-ha/issues/443)) ([c22655c](https://github.com/rknightion/meraki-dashboard-ha/commit/c22655c0574c2edefa5ce5ea0a9f0f56f536283e))
* **deps:** update step-security/harden-runner action to v2.22.2 ([#457](https://github.com/rknightion/meraki-dashboard-ha/issues/457)) ([ec4e129](https://github.com/rknightion/meraki-dashboard-ha/commit/ec4e1297bbc5cc554f0f2998d789ce2de5586f83))
* **docs:** drop the dead [backlog] table from docs.toml ([c807de3](https://github.com/rknightion/meraki-dashboard-ha/commit/c807de3d994bead3fcfd959e797e7783b3416e37))
* drop the per-repo Backlog.md guard, now global in the agent config ([dc0e0a1](https://github.com/rknightion/meraki-dashboard-ha/commit/dc0e0a13c03e4cbffb9c0b9531da0792b7c0a2c9))
* gitignore .pi/ for loop-pi runs [skip ci] ([f5c16fd](https://github.com/rknightion/meraki-dashboard-ha/commit/f5c16fd5b13df28d4c8387e055fe49a2fae724fc))
* gitignore the build artifacts the hub injects ([cead27a](https://github.com/rknightion/meraki-dashboard-ha/commit/cead27a7cf88658f407b15b04907b572a404bab1))
* ignore machine-local codex/ ([15f33f4](https://github.com/rknightion/meraki-dashboard-ha/commit/15f33f4109f061ed088e3e9e0d64875b02810cdb))
* migrate issue tracking to Backlog.md ([45e8b3d](https://github.com/rknightion/meraki-dashboard-ha/commit/45e8b3d3f648fcd43b04d3ade4b3c9fbb706c5fe))
* remove the retired fan-out/wave loop protocol ([12fce24](https://github.com/rknightion/meraki-dashboard-ha/commit/12fce2433c57f5f13b5eb39d1170eb7adbb30e15))
* **reviews:** declare linked repositories for cross-repo review context ([3b836db](https://github.com/rknightion/meraki-dashboard-ha/commit/3b836db81317876a83704250f518b50ed793dcff))

## [0.39.1](https://github.com/rknightion/meraki-dashboard-ha/compare/v0.39.0...v0.39.1) (2026-07-04)


### Bug Fixes

* **mt:** read gateway RSSI/last-seen from nested sensor.serial (entities were blank) ([db8d84e](https://github.com/rknightion/meraki-dashboard-ha/commit/db8d84ed8277508f61617ab3c828980c14475b84))


### Miscellaneous Chores

* **deps:** update anthropics/claude-code-action action to v1.0.164 ([#307](https://github.com/rknightion/meraki-dashboard-ha/issues/307)) ([83e890b](https://github.com/rknightion/meraki-dashboard-ha/commit/83e890b6acc608db246c3f2fd47d14f130df89e5))

## [0.39.0](https://github.com/rknightion/meraki-dashboard-ha/compare/v0.38.1...v0.39.0) (2026-07-03)


### Features

* **mt:** enable gateway RSSI + last-seen diagnostics by default ([b2f30ec](https://github.com/rknightion/meraki-dashboard-ha/commit/b2f30ec3e37212fd3163d8eb05001042130d1455))

## [0.38.1](https://github.com/rknightion/meraki-dashboard-ha/compare/v0.38.0...v0.38.1) (2026-07-03)


### Bug Fixes

* **mt:** stop spamming ERROR every cycle when a sensor has no available gateway ([b29dccd](https://github.com/rknightion/meraki-dashboard-ha/commit/b29dccd41750e2ca2eaa530d85d0a16ca8956ab6))
* **mt:** survive gateway-connections {items,meta} envelope that stopped all readings ([ac76e8a](https://github.com/rknightion/meraki-dashboard-ha/commit/ac76e8a7df1ff2a17321fde76b5425390b23c297)), closes [#303](https://github.com/rknightion/meraki-dashboard-ha/issues/303)

## [0.38.0](https://github.com/rknightion/meraki-dashboard-ha/compare/v0.37.4...v0.38.0) (2026-07-03)


### ⚠ BREAKING CHANGES

* This major version supports only Meraki MT environmental sensors. MR, MS, and MV devices are no longer supported; their entities are removed automatically on upgrade with a repair notice. The HA domain (meraki_dashboard) is unchanged, so no manual reconfiguration is required.

### Features

* **ci:** add Meraki API + SDK drift early-warning; un-vendor SDK to upstream v3 ([1ad9b00](https://github.com/rknightion/meraki-dashboard-ha/commit/1ad9b00ed8778134b8491e9855f38fab5c85d68f))
* **docs:** align docs site with m7kni.io brand + server-side SEO/LLM metadata ([e2d160c](https://github.com/rknightion/meraki-dashboard-ha/commit/e2d160cb9f2d53ac7009ea1ea96800e65af65624)), closes [#293](https://github.com/rknightion/meraki-dashboard-ha/issues/293)
* MT-only major version — strip MR/MS/MV, overhaul MT API calling ([a820159](https://github.com/rknightion/meraki-dashboard-ha/commit/a82015989133432a42cc4a354d2eb8efad5b605e)), closes [#295](https://github.com/rknightion/meraki-dashboard-ha/issues/295) [#296](https://github.com/rknightion/meraki-dashboard-ha/issues/296) [#297](https://github.com/rknightion/meraki-dashboard-ha/issues/297) [#298](https://github.com/rknightion/meraki-dashboard-ha/issues/298) [#299](https://github.com/rknightion/meraki-dashboard-ha/issues/299) [#300](https://github.com/rknightion/meraki-dashboard-ha/issues/300) [#301](https://github.com/rknightion/meraki-dashboard-ha/issues/301)
* **mt:** add NO2, O3, and PM10 air-quality sensors ([b29c33e](https://github.com/rknightion/meraki-dashboard-ha/commit/b29c33e2463b7b7543badf2786b0859a430ab155)), closes [#302](https://github.com/rknightion/meraki-dashboard-ha/issues/302)


### Bug Fixes

* **deps:** update dependency meraki to v3.3.0 ([#279](https://github.com/rknightion/meraki-dashboard-ha/issues/279)) ([1f2e696](https://github.com/rknightion/meraki-dashboard-ha/commit/1f2e696ba60ca79f6ab3ebfb004d5a1cd9e59528))
* **docs:** remove glightbox slide_effect option (rejected by zensical 0.0.44) ([283babb](https://github.com/rknightion/meraki-dashboard-ha/commit/283babb2e1a5b4a9985695c1cff353b5673acdc0))


### Documentation

* **geo:** content-shape pass for LLM/search retrievability ([8d54cc1](https://github.com/rknightion/meraki-dashboard-ha/commit/8d54cc193b17f18434cccc8f92545f65779b29dd))


### Miscellaneous Chores

* automerge Renovate vulnerability-fix PRs ([8bb46fb](https://github.com/rknightion/meraki-dashboard-ha/commit/8bb46fb070ec382a5074fee79bbc70a19450c543))
* **deps:** lock file maintenance ([#267](https://github.com/rknightion/meraki-dashboard-ha/issues/267)) ([62a1731](https://github.com/rknightion/meraki-dashboard-ha/commit/62a17315bd13b493909d3000326d4ba64f0c41db))
* **deps:** lock file maintenance ([#270](https://github.com/rknightion/meraki-dashboard-ha/issues/270)) ([e0caa6c](https://github.com/rknightion/meraki-dashboard-ha/commit/e0caa6c0ec16487a30bf5d46f02abf3a2d6c04fd))
* **deps:** lock file maintenance ([#274](https://github.com/rknightion/meraki-dashboard-ha/issues/274)) ([ca97736](https://github.com/rknightion/meraki-dashboard-ha/commit/ca97736e2b05a5e8220b0192e7b32d8e22513aaa))
* **deps:** lock file maintenance ([#275](https://github.com/rknightion/meraki-dashboard-ha/issues/275)) ([228788f](https://github.com/rknightion/meraki-dashboard-ha/commit/228788f6699ac6137e21dc44b0fee3a2c307c4bb))
* **deps:** lock file maintenance ([#276](https://github.com/rknightion/meraki-dashboard-ha/issues/276)) ([9bb3fb2](https://github.com/rknightion/meraki-dashboard-ha/commit/9bb3fb26ffdceccc0cb3f516f4503f726db34bd1))
* **deps:** lock file maintenance ([#278](https://github.com/rknightion/meraki-dashboard-ha/issues/278)) ([078b373](https://github.com/rknightion/meraki-dashboard-ha/commit/078b37331b54b6e75df3e563460924a00b846b5e))
* **deps:** lock file maintenance ([#280](https://github.com/rknightion/meraki-dashboard-ha/issues/280)) ([689eeeb](https://github.com/rknightion/meraki-dashboard-ha/commit/689eeeb08fe958a280c07e96a0711b7a1253825d))
* **deps:** lock file maintenance ([#281](https://github.com/rknightion/meraki-dashboard-ha/issues/281)) ([f76fde2](https://github.com/rknightion/meraki-dashboard-ha/commit/f76fde2312b7d62973549ee3814af029d8a258ad))
* **deps:** lock file maintenance ([#289](https://github.com/rknightion/meraki-dashboard-ha/issues/289)) ([d7810bf](https://github.com/rknightion/meraki-dashboard-ha/commit/d7810bf3addfb2d441628da81d43587a6da13977))
* **deps:** pin rknightion/.github action to 8629ccb ([#287](https://github.com/rknightion/meraki-dashboard-ha/issues/287)) ([7d45860](https://github.com/rknightion/meraki-dashboard-ha/commit/7d458602a1b8b24a29a4c771901a6b5f7922cb56))
* **deps:** update anthropics/claude-code-action action to v1.0.159 ([#284](https://github.com/rknightion/meraki-dashboard-ha/issues/284)) ([9a49850](https://github.com/rknightion/meraki-dashboard-ha/commit/9a498501039de7ebe8a0751e205263f8cabb6768))
* **deps:** update anthropics/claude-code-action action to v1.0.159 ([#286](https://github.com/rknightion/meraki-dashboard-ha/issues/286)) ([a8c282d](https://github.com/rknightion/meraki-dashboard-ha/commit/a8c282d48d6ceae0fe8fbfd43bda48ff1b305af9))
* **deps:** update anthropics/claude-code-action action to v1.0.160 ([#290](https://github.com/rknightion/meraki-dashboard-ha/issues/290)) ([562f02b](https://github.com/rknightion/meraki-dashboard-ha/commit/562f02bd028dacc4410d0813b95f652ca109d1bd))
* **deps:** update anthropics/claude-code-action action to v1.0.161 ([#291](https://github.com/rknightion/meraki-dashboard-ha/issues/291)) ([c01774d](https://github.com/rknightion/meraki-dashboard-ha/commit/c01774da6b0daddf6e14945399144402f472c43e))
* **deps:** update anthropics/claude-code-action action to v1.0.162 ([#292](https://github.com/rknightion/meraki-dashboard-ha/issues/292)) ([0de3966](https://github.com/rknightion/meraki-dashboard-ha/commit/0de3966ac0b678722275721ae68b31a57594cccf))
* **deps:** update anthropics/claude-code-action action to v1.0.163 ([#294](https://github.com/rknightion/meraki-dashboard-ha/issues/294)) ([199e2f7](https://github.com/rknightion/meraki-dashboard-ha/commit/199e2f770f3a45a97ea3ae0a12113423d9ee09cc))
* **deps:** update anthropics/claude-code-action digest to 6e2bd52 ([#271](https://github.com/rknightion/meraki-dashboard-ha/issues/271)) ([7738554](https://github.com/rknightion/meraki-dashboard-ha/commit/7738554e8c4e6d4275aeebb525905605c4e9fe2a))
* **deps:** update anthropics/claude-code-action digest to 88c168b ([#268](https://github.com/rknightion/meraki-dashboard-ha/issues/268)) ([77070be](https://github.com/rknightion/meraki-dashboard-ha/commit/77070be5d72b6eb08e60e16cc16d3eea85feac2f))
* **deps:** update anthropics/claude-code-action digest to e7b588b ([#265](https://github.com/rknightion/meraki-dashboard-ha/issues/265)) ([2e6d6d7](https://github.com/rknightion/meraki-dashboard-ha/commit/2e6d6d723a9629f98cab0cb775822b6947cb54c0))
* **deps:** update astral-sh/setup-uv action to v8 ([#266](https://github.com/rknightion/meraki-dashboard-ha/issues/266)) ([e257b32](https://github.com/rknightion/meraki-dashboard-ha/commit/e257b32ba5eb94f5e4e6d8b13a776b520acaefe9))
* **deps:** update codecov/codecov-action action to v6 ([#261](https://github.com/rknightion/meraki-dashboard-ha/issues/261)) ([b1fbace](https://github.com/rknightion/meraki-dashboard-ha/commit/b1fbace1a04a1f9dfb644132d9c8710894752e8e))
* **deps:** update github actions ([#269](https://github.com/rknightion/meraki-dashboard-ha/issues/269)) ([53569f4](https://github.com/rknightion/meraki-dashboard-ha/commit/53569f440812dcf7e9fc2ab2c47ccb24f8ffe5b5))
* **deps:** update github actions ([#272](https://github.com/rknightion/meraki-dashboard-ha/issues/272)) ([ff88650](https://github.com/rknightion/meraki-dashboard-ha/commit/ff88650fc7ae4216ec0e31fc927b2c3ca5792174))
* **deps:** update github actions ([#273](https://github.com/rknightion/meraki-dashboard-ha/issues/273)) ([70a0536](https://github.com/rknightion/meraki-dashboard-ha/commit/70a05360de0a6f31e5f19d136168afedf8f698c5))
* **deps:** update github actions ([#282](https://github.com/rknightion/meraki-dashboard-ha/issues/282)) ([3f98a79](https://github.com/rknightion/meraki-dashboard-ha/commit/3f98a796ab83e24eb34b418249e378da6401fc80))
* **deps:** update github actions ([#283](https://github.com/rknightion/meraki-dashboard-ha/issues/283)) ([0e9de46](https://github.com/rknightion/meraki-dashboard-ha/commit/0e9de4638bb383970564114a34e41305445ca948))
* **deps:** update googleapis/release-please-action action to v5 ([#277](https://github.com/rknightion/meraki-dashboard-ha/issues/277)) ([5fb277f](https://github.com/rknightion/meraki-dashboard-ha/commit/5fb277ff6a683b9f038f439d1816ac36834dd0b1))
* **deps:** update rknightion/.github digest to 17626c1 ([#288](https://github.com/rknightion/meraki-dashboard-ha/issues/288)) ([2866180](https://github.com/rknightion/meraki-dashboard-ha/commit/28661807f782050118b5fcf2942b3f6d089fc73f))
* **renovate:** slim to repo-specific overrides ([98279b7](https://github.com/rknightion/meraki-dashboard-ha/commit/98279b7ae704f37e1b92897ae9e09a97c66e0390))
* stop tracking accidentally-committed Codacy summary artifact ([73e3ccf](https://github.com/rknightion/meraki-dashboard-ha/commit/73e3ccf11cbf7f126878c67d7e0a3d32f881d6d4))
* trigger CI re-run (reconcile zizmor alerts on current reusable) ([6ea345a](https://github.com/rknightion/meraki-dashboard-ha/commit/6ea345ae4bbea7946e9bb322c0c58fb1c735fa65))


### Build System

* require Python 3.14 to match Home Assistant ([0f89f1b](https://github.com/rknightion/meraki-dashboard-ha/commit/0f89f1b66b66bf86a1e1173e409ccb84544cebb1))

## [0.37.4](https://github.com/rknightion/meraki-dashboard-ha/compare/v0.37.3...v0.37.4) (2026-03-27)


### Bug Fixes

* exclude vendor directory from linting and add strict=False to zip calls ([8ee60af](https://github.com/rknightion/meraki-dashboard-ha/commit/8ee60af50f329963adc4031613a3e54c1bc101c6))
* lint ([41fd66b](https://github.com/rknightion/meraki-dashboard-ha/commit/41fd66b623ba9fba6b03990409d87c5937a33926))


### Miscellaneous Chores

* **deps:** lock file maintenance ([#259](https://github.com/rknightion/meraki-dashboard-ha/issues/259)) ([735d5b5](https://github.com/rknightion/meraki-dashboard-ha/commit/735d5b5d4ebc20207566743c5d7c6a2c13ced8fe))

## [0.37.3](https://github.com/rknightion/meraki-dashboard-ha/compare/v0.37.2...v0.37.3) (2026-03-27)


### Bug Fixes

* vendor meraki SDK to bypass broken setuptools constraint ([6cfaaab](https://github.com/rknightion/meraki-dashboard-ha/commit/6cfaaab1b5c159950adcd5bc4c84c0dcda2b2a1c))


### Miscellaneous Chores

* **deps:** update github actions ([#260](https://github.com/rknightion/meraki-dashboard-ha/issues/260)) ([6c45995](https://github.com/rknightion/meraki-dashboard-ha/commit/6c45995e61e6319b1732c6b9dd3efea04e027598))

## [0.37.2](https://github.com/rknightion/meraki-dashboard-ha/compare/v0.37.1...v0.37.2) (2026-03-27)


### Bug Fixes

* bump meraki SDK to 2.2.0 to fix setuptools compatibility ([8c5d61c](https://github.com/rknightion/meraki-dashboard-ha/commit/8c5d61cb03a8a3ff160348b222ee86ab210c1bd1))

## [0.37.1](https://github.com/rknightion/meraki-dashboard-ha/compare/v0.37.0...v0.37.1) (2026-03-27)


### Bug Fixes

* broken dep ([3293149](https://github.com/rknightion/meraki-dashboard-ha/commit/329314920235f515bd7227e8f4cb0ce4e2655dcc))
* replace URLs in translation strings with description placeholders ([e2ac848](https://github.com/rknightion/meraki-dashboard-ha/commit/e2ac84867fb63799eb7a11b1f0cfab3a8de7fc19))


### Miscellaneous Chores

* **deps:** lock file maintenance ([#234](https://github.com/rknightion/meraki-dashboard-ha/issues/234)) ([d575066](https://github.com/rknightion/meraki-dashboard-ha/commit/d57506613a4accc3e38949a712f19e58f5f7757c))
* **deps:** lock file maintenance ([#236](https://github.com/rknightion/meraki-dashboard-ha/issues/236)) ([12e117d](https://github.com/rknightion/meraki-dashboard-ha/commit/12e117dcc129ed9482c0dc47fa2ff7f72fbc85c3))
* **deps:** lock file maintenance ([#243](https://github.com/rknightion/meraki-dashboard-ha/issues/243)) ([f4529cc](https://github.com/rknightion/meraki-dashboard-ha/commit/f4529cc5c0a1038b2469a468810b5437d63b7adb))
* **deps:** update actions/checkout action to v6.0.2 ([#239](https://github.com/rknightion/meraki-dashboard-ha/issues/239)) ([2a15d48](https://github.com/rknightion/meraki-dashboard-ha/commit/2a15d486ca6e2d1b15923b87de31ee24a5d2fb31))
* **deps:** update actions/setup-python action to v6.2.0 ([#238](https://github.com/rknightion/meraki-dashboard-ha/issues/238)) ([4f7d33c](https://github.com/rknightion/meraki-dashboard-ha/commit/4f7d33c85e0c0eaef841a463bd96d5f28f7088b1))
* **deps:** update anthropics/claude-code-action digest to 1b8ee3b ([#232](https://github.com/rknightion/meraki-dashboard-ha/issues/232)) ([7c1ba01](https://github.com/rknightion/meraki-dashboard-ha/commit/7c1ba01bde4653484b8c8d837beaa886e76cd814))
* **deps:** update anthropics/claude-code-action digest to 2316a9a ([#237](https://github.com/rknightion/meraki-dashboard-ha/issues/237)) ([c8c82fa](https://github.com/rknightion/meraki-dashboard-ha/commit/c8c82faf781514d6388dc9b57a581df46325d72e))
* **deps:** update anthropics/claude-code-action digest to 231bd75 ([#247](https://github.com/rknightion/meraki-dashboard-ha/issues/247)) ([afb6354](https://github.com/rknightion/meraki-dashboard-ha/commit/afb63546ff676a89f3365d9416f9b413a21a7ec9))
* **deps:** update anthropics/claude-code-action digest to 2804b41 ([#240](https://github.com/rknightion/meraki-dashboard-ha/issues/240)) ([b2de2c6](https://github.com/rknightion/meraki-dashboard-ha/commit/b2de2c6b91c482c678607ed3dd1f41e2928a8822))
* **deps:** update anthropics/claude-code-action digest to 2817c54 ([#248](https://github.com/rknightion/meraki-dashboard-ha/issues/248)) ([188c32a](https://github.com/rknightion/meraki-dashboard-ha/commit/188c32a10a2e35edd7a6265e7b29d4e2dce6d304))
* **deps:** update anthropics/claude-code-action digest to 4126f9d ([#246](https://github.com/rknightion/meraki-dashboard-ha/issues/246)) ([1eeb4a5](https://github.com/rknightion/meraki-dashboard-ha/commit/1eeb4a55c8c64041df23a6d778dc29c794289d0f))
* **deps:** update anthropics/claude-code-action digest to 8341a56 ([#241](https://github.com/rknightion/meraki-dashboard-ha/issues/241)) ([70c0401](https://github.com/rknightion/meraki-dashboard-ha/commit/70c040178b7a0a7eada8ec169ab1af30ec12cce1))
* **deps:** update anthropics/claude-code-action digest to a017b83 ([#235](https://github.com/rknightion/meraki-dashboard-ha/issues/235)) ([1e317cb](https://github.com/rknightion/meraki-dashboard-ha/commit/1e317cb56ebe2c77cea43b452d1c0625244555a5))
* **deps:** update anthropics/claude-code-action digest to f642197 ([#242](https://github.com/rknightion/meraki-dashboard-ha/issues/242)) ([a7fa5bb](https://github.com/rknightion/meraki-dashboard-ha/commit/a7fa5bb154be09d4d9aa9f10a610b532b8ab7f99))
* **deps:** update home-assistant/actions digest to 55b4a5d ([#245](https://github.com/rknightion/meraki-dashboard-ha/issues/245)) ([6d6db0a](https://github.com/rknightion/meraki-dashboard-ha/commit/6d6db0a0728d72e8d47f5d97755cd45e8cceaed7))
* **deps:** update step-security/harden-runner action to v2.14.1 ([#244](https://github.com/rknightion/meraki-dashboard-ha/issues/244)) ([2d55e4b](https://github.com/rknightion/meraki-dashboard-ha/commit/2d55e4b4903692802a84b933c0682ce91aafc7ed))

## [0.37.0](https://github.com/rknightion/meraki-dashboard-ha/compare/v0.36.0...v0.37.0) (2026-01-08)


### Features

* **config:** Add MS port exclusion safety ([f9b8ff9](https://github.com/rknightion/meraki-dashboard-ha/commit/f9b8ff9c92b7e22f54acccca4e9c07c061021fe7))
* **config:** add MS port exclusions option ([d0b832c](https://github.com/rknightion/meraki-dashboard-ha/commit/d0b832c34b86a34e3abea96060e3a8c27858956c))
* **const:** add MS port constants ([7ed803d](https://github.com/rknightion/meraki-dashboard-ha/commit/7ed803db08e04948ee55a3b22c41af143534ab19))
* **hub:** fetch port profiles and update ports ([73fd88a](https://github.com/rknightion/meraki-dashboard-ha/commit/73fd88a011666dd1833b7d68cd5adbf7ec1146ba))
* **i18n:** add service schema and translations ([ff7e3ef](https://github.com/rknightion/meraki-dashboard-ha/commit/ff7e3efc06300969fe0ffaa2d4a3dec990ac40ac))
* **service:** add cycle_switch_port_poe service ([1826703](https://github.com/rknightion/meraki-dashboard-ha/commit/1826703a8fc09f7e01c87e66d5dc2230e9572ed2))
* **switch:** add MS switch port control entities ([056043b](https://github.com/rknightion/meraki-dashboard-ha/commit/056043bb3685eadc9336afeb51b69cc97a1e4b34))
* **types:** add switch port typed defs ([b927a1e](https://github.com/rknightion/meraki-dashboard-ha/commit/b927a1e7b918d42920f6b48882b55547efc8cd0a))


### Miscellaneous Chores

* chore:  ([bad8db1](https://github.com/rknightion/meraki-dashboard-ha/commit/bad8db18f13a44b821f501ab2855521b82b353ab))
* **manifest:** normalize manifest formatting ([190eda5](https://github.com/rknightion/meraki-dashboard-ha/commit/190eda501e2b2309760077bc1b2cf476b380c0dc))
* secrets baseline ([3b02edc](https://github.com/rknightion/meraki-dashboard-ha/commit/3b02edcf4ba7560a939bdca048289b299b4dadf8))


### Code Refactoring

* **rate_limiter:** improve queue typing ([e1fe17d](https://github.com/rknightion/meraki-dashboard-ha/commit/e1fe17dcda91f29429c9447be3f80c1380bb84d8))

## [0.36.0](https://github.com/rknightion/meraki-dashboard-ha/compare/v0.35.0...v0.36.0) (2026-01-08)


### Features

* add camera platform support ([31920a6](https://github.com/rknightion/meraki-dashboard-ha/commit/31920a6df0793fe473ca8a9e25a00714f2bd5961))
* add MV camera data transformer ([0580a0c](https://github.com/rknightion/meraki-dashboard-ha/commit/0580a0cec87bb6781ef44705538793ba4d98dbb6))
* add MV camera hub data handling ([ec5ea47](https://github.com/rknightion/meraki-dashboard-ha/commit/ec5ea478644abdfc1c67e912dbd204d55f38a031))
* add MV camera support to const and types ([84dede4](https://github.com/rknightion/meraki-dashboard-ha/commit/84dede43018511c4b67a537ce016e11af8e34d11))
* add MV capability detection ([0cb8222](https://github.com/rknightion/meraki-dashboard-ha/commit/0cb8222579f12598d27f2c266ebde12dfc67ffda))
* add MV coordinator and sensor setup ([e402a58](https://github.com/rknightion/meraki-dashboard-ha/commit/e402a588b711ac58a0b14d377ef612a6c92a41e6))
* add MV device sensor entities ([a6316f8](https://github.com/rknightion/meraki-dashboard-ha/commit/a6316f85a4fc7528d2551a63e9f73d0070b3ea85))
* add MV entity factory registrations ([d590e93](https://github.com/rknightion/meraki-dashboard-ha/commit/d590e932aa321294eacf4fdd9476ce73b56c16e7))
* add MV support to config and discovery ([90d3e6e](https://github.com/rknightion/meraki-dashboard-ha/commit/90d3e6ecebb0a59a5c5a7b23d844d82d9b0c12cd))
* add MV support to platform registration ([55f6cdb](https://github.com/rknightion/meraki-dashboard-ha/commit/55f6cdb461c380610a811e1a2793ced6ce8f1601))
* add MV switch entity for RTSP control ([353b44b](https://github.com/rknightion/meraki-dashboard-ha/commit/353b44b5d4944a9e91a37742df7cbbc0394c81a4))
* add set_camera_rtsp service ([c6fba9f](https://github.com/rknightion/meraki-dashboard-ha/commit/c6fba9fa0da35021ac3d63652db455519688bdd4))
* **config:** use async Meraki client and robust error handling ([149390d](https://github.com/rknightion/meraki-dashboard-ha/commit/149390d4d6a8ea7ba1d2ae12b6e9cac3f1246d84))
* **const:** define new MV/org metrics and rate limits ([d24a2ba](https://github.com/rknightion/meraki-dashboard-ha/commit/d24a2ba52b602dad7164f5cd7e83112ae2d36375))
* **devices:** add MV sensor descriptions and org rate sensors ([ac7fd3c](https://github.com/rknightion/meraki-dashboard-ha/commit/ac7fd3c2d64493f439b059538d2021c2bd7110db))
* **mv:** add MV binary sensors and camera init docstrings ([4250a84](https://github.com/rknightion/meraki-dashboard-ha/commit/4250a842ac585b53c633c77a7af05a8e49ce0727))
* **rate:** add async Meraki rate limiter utility ([2be2ae0](https://github.com/rknightion/meraki-dashboard-ha/commit/2be2ae01a0febd7a11f478649e8fc0b68fb507fc))
* **transform:** extend MV transformers and org metrics ([a6231fe](https://github.com/rknightion/meraki-dashboard-ha/commit/a6231fe8c11c849c5b71b35fa416fbd56857d637))


### Performance Improvements

* **coordinator:** entity cleanup and event timeouts ([ec3e626](https://github.com/rknightion/meraki-dashboard-ha/commit/ec3e626c488d067d71c2db8af10031969ce1c916))


### Documentation

* add camera service documentation ([136c3b2](https://github.com/rknightion/meraki-dashboard-ha/commit/136c3b2328cdfc7abcb0a0ddd575d4eb140788a4))
* update supported entities documentation ([3e33b14](https://github.com/rknightion/meraki-dashboard-ha/commit/3e33b14fa79bb79b5430467f35709e2c9247df57))
* update translation documentation ([e9c6d94](https://github.com/rknightion/meraki-dashboard-ha/commit/e9c6d94460476c053903befefb31844ad981e9f3))


### Miscellaneous Chores

* add cache and stats config translations ([6ef0a69](https://github.com/rknightion/meraki-dashboard-ha/commit/6ef0a698296dc78b01704e041a0435bc5cac26c5))
* bits ([dabd294](https://github.com/rknightion/meraki-dashboard-ha/commit/dabd294bc550053655a2096478ecec4104d7261a))
* **core:** registry cleanup and unload hooks ([55e3f51](https://github.com/rknightion/meraki-dashboard-ha/commit/55e3f518f4e8f37c5be6e4c289897976ea56ba13))
* **deps:** lock file maintenance ([#227](https://github.com/rknightion/meraki-dashboard-ha/issues/227)) ([05b8a2e](https://github.com/rknightion/meraki-dashboard-ha/commit/05b8a2e9aeccd36d1cd4b16f00f5ccc42b1b6b70))
* **deps:** lock file maintenance ([#228](https://github.com/rknightion/meraki-dashboard-ha/issues/228)) ([c782913](https://github.com/rknightion/meraki-dashboard-ha/commit/c782913cf5c98c2aa8f12c07a52cb9f6e01acdc8))
* **deps:** update anthropics/claude-code-action digest to c9ec2b0 ([#229](https://github.com/rknightion/meraki-dashboard-ha/issues/229)) ([528d3a1](https://github.com/rknightion/meraki-dashboard-ha/commit/528d3a1dcc1558fd2753000556dd7ce44e870527))
* **deps:** update astral-sh/setup-uv action to v7.2.0 ([#230](https://github.com/rknightion/meraki-dashboard-ha/issues/230)) ([000a17c](https://github.com/rknightion/meraki-dashboard-ha/commit/000a17c862f869a93d007259c7a41c89d3e95b43))
* docs ([52f9583](https://github.com/rknightion/meraki-dashboard-ha/commit/52f9583a81c3d8e223c5c915773067e64b87116c))
* migrate changelog to docs directory ([80bcfcc](https://github.com/rknightion/meraki-dashboard-ha/commit/80bcfcccceb38703784b9a4fb986354a76364c55))
* secs ([9ba72d9](https://github.com/rknightion/meraki-dashboard-ha/commit/9ba72d98667a14e73cbe2884ebea6288d71c7893))
* updates ([f9eb060](https://github.com/rknightion/meraki-dashboard-ha/commit/f9eb0606e1b1aa0721c75a320541ed8df505e9d4))


### Code Refactoring

* **api:** async API call routing and batch invocation ([2135d11](https://github.com/rknightion/meraki-dashboard-ha/commit/2135d11e633faf230226824cbaabbc0a69291734))
* improve config flow hub settings UI ([7d107e0](https://github.com/rknightion/meraki-dashboard-ha/commit/7d107e043dc16e11aae50f67bc386e66032af5b0))

## [0.35.0](https://github.com/rknightion/meraki-dashboard-ha/compare/v0.34.0...v0.35.0) (2025-12-22)


### Features

* add cache and batch API helpers ([88973f2](https://github.com/rknightion/meraki-dashboard-ha/commit/88973f26045b9a3fd619e345271e0f4822e5ff1a))
* add cache TTL config options ([89b1d2a](https://github.com/rknightion/meraki-dashboard-ha/commit/89b1d2adafd3b95479fe8c623dd74279ad1b394c))
* add config flow UI for cache settings ([902fecf](https://github.com/rknightion/meraki-dashboard-ha/commit/902fecf54892c0424da3de7580883a5bb0a5316c))
* optimize MR device data with caching ([f00ea17](https://github.com/rknightion/meraki-dashboard-ha/commit/f00ea176c876997058f188b1a6ddc042d4fdf5af))
* optimize MR statistics with caching ([45c3938](https://github.com/rknightion/meraki-dashboard-ha/commit/45c393818866a3cf3308fe741d27e846369e2e88))
* optimize MS device data with caching ([4a8f10d](https://github.com/rknightion/meraki-dashboard-ha/commit/4a8f10d969a09e4c9c26533fbbd4f058d331a77c))
* optimize MS statistics with caching ([84edb92](https://github.com/rknightion/meraki-dashboard-ha/commit/84edb92832d28b9d6915ea2b59fdea49135fff19))


### Documentation

* add cache and metric config help text ([9fbe466](https://github.com/rknightion/meraki-dashboard-ha/commit/9fbe466020489b51c883f68997200e46664fe94b))
* regenerate entity documentation ([7f8203c](https://github.com/rknightion/meraki-dashboard-ha/commit/7f8203ccee50f96ede49f8e05c01f31eb2beb9e4))


### Miscellaneous Chores

* claude ([f476702](https://github.com/rknightion/meraki-dashboard-ha/commit/f476702718dbbf7d63bf6c153a188bf0f9fef2b5))
* clean up config files and docs ([bdf72a0](https://github.com/rknightion/meraki-dashboard-ha/commit/bdf72a0262234624783377794b4bc1561d225441))
* **deps:** lock file maintenance ([#225](https://github.com/rknightion/meraki-dashboard-ha/issues/225)) ([482a8ab](https://github.com/rknightion/meraki-dashboard-ha/commit/482a8ab2df231970634734e2e659c69e16aea990))
* doc ([3959160](https://github.com/rknightion/meraki-dashboard-ha/commit/39591604b182c329ed00c2e24b9c5086deb90a0f))
* docfix ([4dc80f6](https://github.com/rknightion/meraki-dashboard-ha/commit/4dc80f65c0bc9ee61aa4bfb1d9e0d05f1a7f1483))
* fix docbuild ([5f540cb](https://github.com/rknightion/meraki-dashboard-ha/commit/5f540cbdaf53520e9f6e754365a9f538ace3ccc5))
* update dependencies and add zensical config ([392f85b](https://github.com/rknightion/meraki-dashboard-ha/commit/392f85b4101419a72341d1cb49a085a91259f162))

## [0.34.0](https://github.com/rknightion/meraki-dashboard-ha/compare/v0.33.0...v0.34.0) (2025-12-20)


### Features

* add comprehensive startup summary with detailed hub information ([79040fc](https://github.com/rknightion/meraki-dashboard-ha/commit/79040fc4696a4632d1f57b377765daf6cac75fa3))
* add CW device support for wireless APs ([8b0491a](https://github.com/rknightion/meraki-dashboard-ha/commit/8b0491af98c030a47017b774ec1c0e20371a45e4)), closes [#218](https://github.com/rknightion/meraki-dashboard-ha/issues/218)
* add device type mapping system ([90e7bc2](https://github.com/rknightion/meraki-dashboard-ha/commit/90e7bc2c2b295a7cbce14bea7df73978795526a3))


### Documentation

* add agent guidance for meraki api documentation ([2281907](https://github.com/rknightion/meraki-dashboard-ha/commit/22819079f10e616863a038f37b1ef12388203aa5))
* add comprehensive todo list for integration improvements ([212fdee](https://github.com/rknightion/meraki-dashboard-ha/commit/212fdeedccccadc1f4d3f9756acbc03ffc35fe84))
* improve SEO meta tags robustness ([b1ea29d](https://github.com/rknightion/meraki-dashboard-ha/commit/b1ea29d143ff6c73c4d33f50b45836dfdb6636b2))


### Miscellaneous Chores

* **deps:** lock file maintenance ([#219](https://github.com/rknightion/meraki-dashboard-ha/issues/219)) ([99d7bb1](https://github.com/rknightion/meraki-dashboard-ha/commit/99d7bb1facf08459c2d58e1bfae5a54e05e40482))
* **deps:** update anthropics/claude-code-action digest to 0d19335 ([#221](https://github.com/rknightion/meraki-dashboard-ha/issues/221)) ([9afc269](https://github.com/rknightion/meraki-dashboard-ha/commit/9afc269bd3f7f4472053e7961b1ffb97e7f0af12))
* **deps:** update anthropics/claude-code-action digest to 7145c3e ([#222](https://github.com/rknightion/meraki-dashboard-ha/issues/222)) ([6b5e150](https://github.com/rknightion/meraki-dashboard-ha/commit/6b5e1507fd6e6982f9b1eb8ec085985fa52c1ab0))
* **deps:** update anthropics/claude-code-action digest to d7b6d50 ([#220](https://github.com/rknightion/meraki-dashboard-ha/issues/220)) ([4e6879d](https://github.com/rknightion/meraki-dashboard-ha/commit/4e6879d481aeca8dded4b3e1496a21b29c5eb222))
* **deps:** update dependency pytest-homeassistant-custom-component to v0.13.301 ([#223](https://github.com/rknightion/meraki-dashboard-ha/issues/223)) ([8a8f0cc](https://github.com/rknightion/meraki-dashboard-ha/commit/8a8f0cc43a2f0baabf8dd61e8c2df7c5c6e24d57))
* disable debug logging in dev config ([b74bfbf](https://github.com/rknightion/meraki-dashboard-ha/commit/b74bfbffcd838613768445bbf1dadfd4ce1e1bbc))
* remove documentation build dependencies and configuration ([36c4d13](https://github.com/rknightion/meraki-dashboard-ha/commit/36c4d1397b504628a350b3823386e4a40ece8ee7))
* tidy up unneded workflows ([f9a1fe4](https://github.com/rknightion/meraki-dashboard-ha/commit/f9a1fe4011b0ff981aa9ff6fdc1208444bb707c4))
* update development dependencies and container packages ([52a1b99](https://github.com/rknightion/meraki-dashboard-ha/commit/52a1b9901ad3a0b4f5ff6607f95e75a758a7639d))
* update documentation links and build configuration ([927af63](https://github.com/rknightion/meraki-dashboard-ha/commit/927af63d6fb4441e124ed1c7901fae7f0586fb8f))
* update secrets baseline timestamps ([25494a2](https://github.com/rknightion/meraki-dashboard-ha/commit/25494a2e10d74a57efdb7c840b92435758f175bb))


### Code Refactoring

* improve startup summary formatting ([f70acef](https://github.com/rknightion/meraki-dashboard-ha/commit/f70acef0453d2a496df74784649405a157629cd5))
* reduce logging verbosity for network hub operations ([fbb3a8e](https://github.com/rknightion/meraki-dashboard-ha/commit/fbb3a8e59485543f19ed806708c5f2e68682dc49))
* use centralized device type detection ([3dd91c7](https://github.com/rknightion/meraki-dashboard-ha/commit/3dd91c7c35e564c3dfd3b5cedfcf780a0fce8c8d))

## [0.33.0](https://github.com/rknightion/meraki-dashboard-ha/compare/v0.32.3...v0.33.0) (2025-12-13)


### Features

* add control character sanitization to protect against database injection ([495c867](https://github.com/rknightion/meraki-dashboard-ha/commit/495c867600988d1db94fbca2d37f260d8407b293))
* apply sanitization to device sensor entity attributes ([43f3d91](https://github.com/rknightion/meraki-dashboard-ha/commit/43f3d9159be1e3c2018744b663e0137ba9faaa00))
* sanitize base entity attributes and device info ([69a0be6](https://github.com/rknightion/meraki-dashboard-ha/commit/69a0be6c959a2ec3ee1bb7cf9aeccb9103b015fc))


### Bug Fixes

* improve datetime handling and test framework usage ([b7c317c](https://github.com/rknightion/meraki-dashboard-ha/commit/b7c317c4ecf198b5a24bbc7158826c89dd06e71d))


### Documentation

* clarify HACS default repository availability ([830f014](https://github.com/rknightion/meraki-dashboard-ha/commit/830f014b38368c80e0c7d93b2aeaccc5771d7de1))


### Miscellaneous Chores

* **config:** migrate config renovate.json ([30fd40f](https://github.com/rknightion/meraki-dashboard-ha/commit/30fd40f957b4ce7d91436b16be7e38bd84e01fdf))
* **config:** migrate Renovate config ([c8dde03](https://github.com/rknightion/meraki-dashboard-ha/commit/c8dde03e8472351be857e0808ddced85d85bfc13))
* **deps:** lock file maintenance ([#167](https://github.com/rknightion/meraki-dashboard-ha/issues/167)) ([48a1af0](https://github.com/rknightion/meraki-dashboard-ha/commit/48a1af01ec11e724b020a35a9b14c04315feb338))
* **deps:** lock file maintenance ([#175](https://github.com/rknightion/meraki-dashboard-ha/issues/175)) ([9ffe528](https://github.com/rknightion/meraki-dashboard-ha/commit/9ffe528c95c342430b9990c49c11809746eaf23e))
* **deps:** lock file maintenance ([#185](https://github.com/rknightion/meraki-dashboard-ha/issues/185)) ([6814674](https://github.com/rknightion/meraki-dashboard-ha/commit/6814674d0dc945037393475da41f43407bde9fde))
* **deps:** lock file maintenance ([#190](https://github.com/rknightion/meraki-dashboard-ha/issues/190)) ([f6282c1](https://github.com/rknightion/meraki-dashboard-ha/commit/f6282c142ad5509267982fcbdbd048d41211ee2e))
* **deps:** lock file maintenance ([#201](https://github.com/rknightion/meraki-dashboard-ha/issues/201)) ([5075184](https://github.com/rknightion/meraki-dashboard-ha/commit/5075184394c50b549574b0ac26deeb6a51098c8d))
* **deps:** pin anthropics/claude-code-action action to 6337623 ([2406b54](https://github.com/rknightion/meraki-dashboard-ha/commit/2406b5441bdede89f6fc8e7f06e632cef5e9ed5f))
* **deps:** pin dependencies ([#204](https://github.com/rknightion/meraki-dashboard-ha/issues/204)) ([4fb04bf](https://github.com/rknightion/meraki-dashboard-ha/commit/4fb04bfdcf7223bcd0598d6cb62e83bfdde34287))
* **deps:** update actions/checkout action to v5.0.1 ([#177](https://github.com/rknightion/meraki-dashboard-ha/issues/177)) ([a202ad9](https://github.com/rknightion/meraki-dashboard-ha/commit/a202ad9264fea5ca3eda9265bcc6077d8f369551))
* **deps:** update actions/checkout action to v6 ([f2031e2](https://github.com/rknightion/meraki-dashboard-ha/commit/f2031e29f242675ebc7dd71edff86eb361ad1fa3))
* **deps:** update actions/checkout action to v6 ([#180](https://github.com/rknightion/meraki-dashboard-ha/issues/180)) ([3c5f3b5](https://github.com/rknightion/meraki-dashboard-ha/commit/3c5f3b502f527f490c3e8bb8e480b33e07598347))
* **deps:** update actions/checkout action to v6.0.1 ([#195](https://github.com/rknightion/meraki-dashboard-ha/issues/195)) ([8d57b9c](https://github.com/rknightion/meraki-dashboard-ha/commit/8d57b9cca4274deca6a09dacd7a4f76a932747c6))
* **deps:** update actions/checkout digest to 8e8c483 ([#194](https://github.com/rknightion/meraki-dashboard-ha/issues/194)) ([7cc4d04](https://github.com/rknightion/meraki-dashboard-ha/commit/7cc4d044666ef58c2d78c60689df80bd682bdbe1))
* **deps:** update actions/checkout digest to 93cb6ef ([#176](https://github.com/rknightion/meraki-dashboard-ha/issues/176)) ([1e54e95](https://github.com/rknightion/meraki-dashboard-ha/commit/1e54e959f10f293a053afe69393e89a0b305c750))
* **deps:** update actions/dependency-review-action action to v4.8.2 ([#169](https://github.com/rknightion/meraki-dashboard-ha/issues/169)) ([d4a04a3](https://github.com/rknightion/meraki-dashboard-ha/commit/d4a04a38124770e172de8126e0d1126423d6b3e2))
* **deps:** update actions/setup-python action to v6.1.0 ([#189](https://github.com/rknightion/meraki-dashboard-ha/issues/189)) ([9c5a02c](https://github.com/rknightion/meraki-dashboard-ha/commit/9c5a02c6e2248ef460dd34a1dde0159020fc8f0d))
* **deps:** update actions/stale action to v10.1.1 ([#196](https://github.com/rknightion/meraki-dashboard-ha/issues/196)) ([7ea4966](https://github.com/rknightion/meraki-dashboard-ha/commit/7ea49669e8d8e7798bbd65ad0df241942309e719))
* **deps:** update actions/upload-artifact action to v6 ([#213](https://github.com/rknightion/meraki-dashboard-ha/issues/213)) ([263e080](https://github.com/rknightion/meraki-dashboard-ha/commit/263e0809519c842b483e478f5eb817e35b40e7c3))
* **deps:** update anthropics/claude-code-action digest to f0c8eb2 ([#207](https://github.com/rknightion/meraki-dashboard-ha/issues/207)) ([81778e0](https://github.com/rknightion/meraki-dashboard-ha/commit/81778e02b81cf7bf689006aeb56674d456e6c0ad))
* **deps:** update astral-sh/setup-uv action to v7.1.3 ([#170](https://github.com/rknightion/meraki-dashboard-ha/issues/170)) ([36799a2](https://github.com/rknightion/meraki-dashboard-ha/commit/36799a280adae6bf91a95cc4ab236a183f6348bf))
* **deps:** update astral-sh/setup-uv action to v7.1.4 ([#181](https://github.com/rknightion/meraki-dashboard-ha/issues/181)) ([0de0a2b](https://github.com/rknightion/meraki-dashboard-ha/commit/0de0a2b097d6ac07326f0c831b122ab47388053a))
* **deps:** update astral-sh/setup-uv action to v7.1.5 ([#200](https://github.com/rknightion/meraki-dashboard-ha/issues/200)) ([87116bd](https://github.com/rknightion/meraki-dashboard-ha/commit/87116bdda43f335f080917db5ab1e6cc3de4b01c))
* **deps:** update astral-sh/setup-uv action to v7.1.6 ([#214](https://github.com/rknightion/meraki-dashboard-ha/issues/214)) ([7fe7134](https://github.com/rknightion/meraki-dashboard-ha/commit/7fe71340f5299713450a17cb5a5a28bb4fadcc32))
* **deps:** update codecov/codecov-action action to v5.5.2 ([#208](https://github.com/rknightion/meraki-dashboard-ha/issues/208)) ([34d5872](https://github.com/rknightion/meraki-dashboard-ha/commit/34d5872f3df41afdec6a95c9d2abbeb3f70f6f83))
* **deps:** update dependency homeassistant-stubs to v2025.11.2 ([#174](https://github.com/rknightion/meraki-dashboard-ha/issues/174)) ([5bd8162](https://github.com/rknightion/meraki-dashboard-ha/commit/5bd8162e207eacc7d6048726dfa755f6d2361b28))
* **deps:** update dependency homeassistant-stubs to v2025.11.3 ([#183](https://github.com/rknightion/meraki-dashboard-ha/issues/183)) ([f2bbe6d](https://github.com/rknightion/meraki-dashboard-ha/commit/f2bbe6d501cde7f6d77d581626a8686069df43af))
* **deps:** update dependency homeassistant-stubs to v2025.12.1 ([6650e6f](https://github.com/rknightion/meraki-dashboard-ha/commit/6650e6f1e18af64edfa53ccaed6c298c4bfdb77e))
* **deps:** update dependency pytest-homeassistant-custom-component to v0.13.300 ([a861cb3](https://github.com/rknightion/meraki-dashboard-ha/commit/a861cb3247473ddb847587759d7ccb205e37752d))
* **deps:** update dependency pytest-homeassistant-custom-component to v0.13.300 ([da74251](https://github.com/rknightion/meraki-dashboard-ha/commit/da742518ef03535ebb7d87de32fa9651d887a795))
* **deps:** update github/codeql-action action to v4.31.3 ([#172](https://github.com/rknightion/meraki-dashboard-ha/issues/172)) ([faf682a](https://github.com/rknightion/meraki-dashboard-ha/commit/faf682aea77e689ace7821b42ed768308c9169cd))
* **deps:** update github/codeql-action action to v4.31.4 ([#179](https://github.com/rknightion/meraki-dashboard-ha/issues/179)) ([1a85f18](https://github.com/rknightion/meraki-dashboard-ha/commit/1a85f18033183b8ed51b47d3942cf8d72a66d87c))
* **deps:** update github/codeql-action action to v4.31.5 ([#188](https://github.com/rknightion/meraki-dashboard-ha/issues/188)) ([88964fb](https://github.com/rknightion/meraki-dashboard-ha/commit/88964fbee566ad0453b595423e173709c8a59d78))
* **deps:** update github/codeql-action action to v4.31.6 ([#192](https://github.com/rknightion/meraki-dashboard-ha/issues/192)) ([cfd49fc](https://github.com/rknightion/meraki-dashboard-ha/commit/cfd49fcdb2318c9a35a986b7cef4a6d76f99d0ad))
* **deps:** update github/codeql-action action to v4.31.7 ([#199](https://github.com/rknightion/meraki-dashboard-ha/issues/199)) ([a9e8125](https://github.com/rknightion/meraki-dashboard-ha/commit/a9e8125af770fc8d2c0451fa7491dfc166fd9bec))
* **deps:** update github/codeql-action action to v4.31.8 ([#212](https://github.com/rknightion/meraki-dashboard-ha/issues/212)) ([d5c78bb](https://github.com/rknightion/meraki-dashboard-ha/commit/d5c78bb1bbe9be451ae53ca2456b27a0e6d7b058))
* **deps:** update github/codeql-action digest to 014f16e ([#171](https://github.com/rknightion/meraki-dashboard-ha/issues/171)) ([432ba25](https://github.com/rknightion/meraki-dashboard-ha/commit/432ba25417d1649ccc089be3163bd2a41949bb83))
* **deps:** update github/codeql-action digest to 1b168cd ([#211](https://github.com/rknightion/meraki-dashboard-ha/issues/211)) ([d7d44c2](https://github.com/rknightion/meraki-dashboard-ha/commit/d7d44c2cad2350dd7e796d864b8f1607d339b00a))
* **deps:** update github/codeql-action digest to cf1bb45 ([#198](https://github.com/rknightion/meraki-dashboard-ha/issues/198)) ([a0d8f97](https://github.com/rknightion/meraki-dashboard-ha/commit/a0d8f97cb0b5d3f63bbad8b0935c2d86771fd992))
* **deps:** update github/codeql-action digest to e12f017 ([#178](https://github.com/rknightion/meraki-dashboard-ha/issues/178)) ([724bfa9](https://github.com/rknightion/meraki-dashboard-ha/commit/724bfa91dce1d272099f18a9e20164548ca1f784))
* **deps:** update github/codeql-action digest to fdbfb4d ([#187](https://github.com/rknightion/meraki-dashboard-ha/issues/187)) ([14fc149](https://github.com/rknightion/meraki-dashboard-ha/commit/14fc14958d67400d389453494724b9864301d675))
* **deps:** update github/codeql-action digest to fe4161a ([#191](https://github.com/rknightion/meraki-dashboard-ha/issues/191)) ([f0a03ad](https://github.com/rknightion/meraki-dashboard-ha/commit/f0a03ad6650344f7614ddcff2c6e6f6c3b61e7bf))
* **deps:** update home-assistant/actions digest to 01a62fa ([#182](https://github.com/rknightion/meraki-dashboard-ha/issues/182)) ([e87c06f](https://github.com/rknightion/meraki-dashboard-ha/commit/e87c06f5aefd4940e572363a1c7c74a16a9e15e8))
* **deps:** update home-assistant/actions digest to 6778c32 ([#186](https://github.com/rknightion/meraki-dashboard-ha/issues/186)) ([260c9bb](https://github.com/rknightion/meraki-dashboard-ha/commit/260c9bb9138b27783835a58d5e824dad18ed0395))
* **deps:** update home-assistant/actions digest to 87c064c ([#202](https://github.com/rknightion/meraki-dashboard-ha/issues/202)) ([9b076b0](https://github.com/rknightion/meraki-dashboard-ha/commit/9b076b0fcdb2fffa8f2cfa2e9b3391c5235f6855))
* **deps:** update peter-evans/repository-dispatch digest to 28959ce ([#173](https://github.com/rknightion/meraki-dashboard-ha/issues/173)) ([c0797c7](https://github.com/rknightion/meraki-dashboard-ha/commit/c0797c7a2a0f9fc7d5ea54ec9fb99ca72e3b201b))
* **deps:** update step-security/harden-runner action to v2.13.3 ([#193](https://github.com/rknightion/meraki-dashboard-ha/issues/193)) ([3b6c1f4](https://github.com/rknightion/meraki-dashboard-ha/commit/3b6c1f486170d79e2288b7b51efd751600c61fb2))
* **deps:** update step-security/harden-runner action to v2.14.0 ([#210](https://github.com/rknightion/meraki-dashboard-ha/issues/210)) ([50b5f55](https://github.com/rknightion/meraki-dashboard-ha/commit/50b5f55d4f443e9b0fc153f18692afd3735f6869))
* **deps:** update zizmorcore/zizmor-action action to v0.3.0 ([#184](https://github.com/rknightion/meraki-dashboard-ha/issues/184)) ([23c1a43](https://github.com/rknightion/meraki-dashboard-ha/commit/23c1a43a8f49bab163c34d2abea370034a54fb97))
* override pytest constraint in meraki dependency ([e21b78d](https://github.com/rknightion/meraki-dashboard-ha/commit/e21b78d7a8d025bcf20237dcf4f1d2e786643683))
* **seo:** add comprehensive SEO enhancements for Home Assistant integration docs ([957b7a9](https://github.com/rknightion/meraki-dashboard-ha/commit/957b7a90e6fe25394167315275496018c8b90286))
* update development dependencies and package versions ([baa77bc](https://github.com/rknightion/meraki-dashboard-ha/commit/baa77bca7e82b53fba6f9f32532a3fc05a6a613b))
* update urllib3 dependency from 2.6.0 to 2.6.1 ([fe2f130](https://github.com/rknightion/meraki-dashboard-ha/commit/fe2f130758ca20dfef5dce345b92712741e2e34a))

## [0.32.3](https://github.com/rknightion/meraki-dashboard-ha/compare/v0.32.2...v0.32.3) (2025-11-08)


### Miscellaneous Chores

* **deps:** update dependency homeassistant-stubs to v2025.11.1 ([#164](https://github.com/rknightion/meraki-dashboard-ha/issues/164)) ([c0264f0](https://github.com/rknightion/meraki-dashboard-ha/commit/c0264f0c70257b546d0f4e0eff00e97e08373dc2))


### Code Refactoring

* **ci:** fix zip creation process in release workflow ([43fcd0a](https://github.com/rknightion/meraki-dashboard-ha/commit/43fcd0ab38d178e860b10ae4a51ba4f425451c07))

## [0.32.2](https://github.com/rknightion/meraki-dashboard-ha/compare/v0.32.1...v0.32.2) (2025-11-08)


### Miscellaneous Chores

* **deps:** update dbus-fast to version 2.44.6 ([d3650cc](https://github.com/rknightion/meraki-dashboard-ha/commit/d3650cc04df60a9ef46c7a900468aeced517d49c))

## [0.32.1](https://github.com/rknightion/meraki-dashboard-ha/compare/v0.32.0...v0.32.1) (2025-11-07)


### Miscellaneous Chores

* deps ([3ac803a](https://github.com/rknightion/meraki-dashboard-ha/commit/3ac803a3eab7003de620ae20ad953106d89572eb))

## [0.32.0](https://github.com/rknightion/meraki-dashboard-ha/compare/v0.31.0...v0.32.0) (2025-11-07)


### Features

* add automatic energy sensors for MT devices ([4a06d8f](https://github.com/rknightion/meraki-dashboard-ha/commit/4a06d8feaba16fe2d69603296088185fed0653fb)), closes [#123](https://github.com/rknightion/meraki-dashboard-ha/issues/123)
* add comprehensive VS Code debug configurations for Home Assistant development ([df0d76c](https://github.com/rknightion/meraki-dashboard-ha/commit/df0d76c134185662dd6ccfb9adb427fd5d528c37))
* add configurable API base URL and improve logging ([6f6c022](https://github.com/rknightion/meraki-dashboard-ha/commit/6f6c02223e1770771c39f845259a465d63e6861b)), closes [#123](https://github.com/rknightion/meraki-dashboard-ha/issues/123)
* Add configurable tiered refresh intervals for data ([bf02f0b](https://github.com/rknightion/meraki-dashboard-ha/commit/bf02f0bdf1986e8bdfbd089a580dd1460288eab9))
* add daily Jekyll deployment schedule ([4a98467](https://github.com/rknightion/meraki-dashboard-ha/commit/4a98467abab801e9011e65d6336c0ac8750f9878))
* add device type filtering options ([aa2f0af](https://github.com/rknightion/meraki-dashboard-ha/commit/aa2f0afe1f71221944ccbc10d424a4e6a17d2790))
* add diagnostics and repair flows for Meraki Dashboard integration ([d87eee5](https://github.com/rknightion/meraki-dashboard-ha/commit/d87eee563f20403964ed068f0adade1b5364d1d1))
* add fixable attribute to error messages ([7b1cebf](https://github.com/rknightion/meraki-dashboard-ha/commit/7b1cebf4d3ab0ff4e9989adacf1794b41db34685))
* add historical data handling and coordinator enhancements ([8b2ef44](https://github.com/rknightion/meraki-dashboard-ha/commit/8b2ef444702a1afdaf98df50ac9fb1e07f3ac799))
* add memory usage metrics for MR and MS devices ([b91ec46](https://github.com/rknightion/meraki-dashboard-ha/commit/b91ec466af4c9a44688b632d3cc67d80a2d62dda))
* add MT refresh service configuration and interval validation ([d86ffa7](https://github.com/rknightion/meraki-dashboard-ha/commit/d86ffa7eadf93dd61344e2cb17a3ba5918643c27))
* add new sensors for Meraki MR and MS devices ([e52a9d6](https://github.com/rknightion/meraki-dashboard-ha/commit/e52a9d6dcffba1136cb6e88d9389bb02095167df))
* add organization-level ethernet status caching for wireless devices ([d07e68a](https://github.com/rknightion/meraki-dashboard-ha/commit/d07e68a37ffa8b2fd916a45bdaf944cd8a1ef9f9))
* add USB Powered binary sensor support ([17d7b23](https://github.com/rknightion/meraki-dashboard-ha/commit/17d7b2337d40cb85fe7d0bf8f05f1d062010259b))
* add VS Code workspace settings template for Home Assistant development ([aada45a](https://github.com/rknightion/meraki-dashboard-ha/commit/aada45a0f28f7597a4f3b74586a17ccfd63bab0d))
* Adds Bluetooth clients sensor and related data handling ([4203748](https://github.com/rknightion/meraki-dashboard-ha/commit/42037486b55889c288a47bc0d13af9d42f249b62))
* **api:** increase MR and MS device refresh intervals to 10 minutes ([d0e53e5](https://github.com/rknightion/meraki-dashboard-ha/commit/d0e53e5e6131616b9f3404a6335c7420e2624e4d))
* auto-run release notes generation on pushes to main ([1c7ceb7](https://github.com/rknightion/meraki-dashboard-ha/commit/1c7ceb7b1b9015b18ac9214e95df0895cdde11d5))
* auto-trigger Jekyll deployment after changelog updates ([b713888](https://github.com/rknightion/meraki-dashboard-ha/commit/b7138880300e3b3bae5528d9b066a2a5b0c287f5))
* **config:** initialize domain and add manifest ([b8258f3](https://github.com/rknightion/meraki-dashboard-ha/commit/b8258f35667a004365c5c31262be503342bf3f6d))
* Enable automatic application of API guidelines and code style rules ([715dc99](https://github.com/rknightion/meraki-dashboard-ha/commit/715dc994c1924ea380c99e65f88754980a6ef0d4))
* enhance changelog and release configuration ([5242fe1](https://github.com/rknightion/meraki-dashboard-ha/commit/5242fe1538c15c3ad68a0b258dc8dff17131b750))
* enhance config flow with MT refresh settings and improved UX ([72f4fd5](https://github.com/rknightion/meraki-dashboard-ha/commit/72f4fd5f23829323e8da0ca64d469b2806d2ccba))
* enhance device monitoring and traffic handling ([0853961](https://github.com/rknightion/meraki-dashboard-ha/commit/08539610ac139b48b6c67af7eff8d908c22d5d43))
* Enhance device status information retrieval ([f23a7eb](https://github.com/rknightion/meraki-dashboard-ha/commit/f23a7ebf5d225749c3be247fcf04a1be5723a642))
* enhance energy sensor precision and add reset logic ([3db1459](https://github.com/rknightion/meraki-dashboard-ha/commit/3db145979008b8da083a5532b6b55f48bfb7e62b))
* enhance error logging and improve statistic handling ([04827fd](https://github.com/rknightion/meraki-dashboard-ha/commit/04827fd134a2d3a463bfccf349cd11451e239329))
* enhance Home Assistant development configuration ([57f7a0a](https://github.com/rknightion/meraki-dashboard-ha/commit/57f7a0a23d557251cc7a6b54fc3f1e02538aba63))
* enhance logging and discovery configurations ([3a44805](https://github.com/rknightion/meraki-dashboard-ha/commit/3a4480520f72bc77dca87b28987e911bef753516)), closes [#123](https://github.com/rknightion/meraki-dashboard-ha/issues/123)
* enhance release note generation for direct commits ([e61bd2c](https://github.com/rknightion/meraki-dashboard-ha/commit/e61bd2ca4edeb2caa6a9155884c7278f5c7cc7ce))
* enhance sensor update with live and historical data ([d6201bb](https://github.com/rknightion/meraki-dashboard-ha/commit/d6201bb81c1b00243fc2df5a39170849f9e22cca))
* enhance version update workflow ([5743c48](https://github.com/rknightion/meraki-dashboard-ha/commit/5743c486eaf6e46e8e0df1b0ddff1a73c2f226d1))
* expand device type support in device selection flow ([231b5f6](https://github.com/rknightion/meraki-dashboard-ha/commit/231b5f685923d5b03dbe4cc0a790a618049ba8e7))
* historical data collection ([41165a8](https://github.com/rknightion/meraki-dashboard-ha/commit/41165a88e1155be2c40cd004668366c3ed011416))
* **i18n:** enhance user interface strings with detailed descriptions and MT sensor support ([3818d4a](https://github.com/rknightion/meraki-dashboard-ha/commit/3818d4a899a92eb67b5529bef037af59974bf4be))
* implement configurable MT refresh service with interval support ([f591616](https://github.com/rknightion/meraki-dashboard-ha/commit/f591616021b019dbae8626677564af44aae7e3cb))
* implement dynamic MT device capability discovery ([7817f1c](https://github.com/rknightion/meraki-dashboard-ha/commit/7817f1c5d535daec52a20aae27ee41c28ebf0947))
* improve graceful handling of missing sensor readings ([c01b38e](https://github.com/rknightion/meraki-dashboard-ha/commit/c01b38e6e14509849544654e2bbba425dfb0d14f))
* Introduces Meraki Dashboard integration with multi-device support ([ea6d2d8](https://github.com/rknightion/meraki-dashboard-ha/commit/ea6d2d899897833d95b41494cd8c9b0e8685cee2))
* **mt:** implement fast refresh mode for MT15/MT40 devices ([54ddccd](https://github.com/rknightion/meraki-dashboard-ha/commit/54ddccdf8d9b5785bd805803eca2002841eb7ae1))
* **options:** improve device-specific configuration UI ([26e2afc](https://github.com/rknightion/meraki-dashboard-ha/commit/26e2afca68b7a07e86f77d5d9053c3201b18a1ca))
* remove all-checks-pass job and update dependencies ([1f546e6](https://github.com/rknightion/meraki-dashboard-ha/commit/1f546e6a5f62c594e69e4de6d39aad9693998873)), closes [#789](https://github.com/rknightion/meraki-dashboard-ha/issues/789)
* remove duplicate statistics and adjust power factor representation ([62c87e3](https://github.com/rknightion/meraki-dashboard-ha/commit/62c87e3a05afca7b1626eb3d540233e392c2f6d0)), closes [#123](https://github.com/rknightion/meraki-dashboard-ha/issues/123)
* remove redundant 'fixable' attribute from strings ([a24b85d](https://github.com/rknightion/meraki-dashboard-ha/commit/a24b85d122c45b0b89e141a81f36d2b24dacb598))
* revamp documentation structure and update workflows ([aa3dede](https://github.com/rknightion/meraki-dashboard-ha/commit/aa3dede97ee5d1e81d479bb7ca61dc561eeae1e4)), closes [#185](https://github.com/rknightion/meraki-dashboard-ha/issues/185)
* **workflow:** enable auto-merge for release PRs ([064dbf9](https://github.com/rknightion/meraki-dashboard-ha/commit/064dbf9d083b66d5d29c4b11e2698ab3ccf59c89))
* **workflow:** enhance release process with asset management ([3e2b3a4](https://github.com/rknightion/meraki-dashboard-ha/commit/3e2b3a45bb9c283242ac85eedd12e41720e6da44))


### Bug Fixes

* add checkout step to enable auto-merge ([e527f6d](https://github.com/rknightion/meraki-dashboard-ha/commit/e527f6dc8532218f0b8a6c8a841ffce39f6130a4))
* add delay to prevent premature PR merge checks ([1df72a7](https://github.com/rknightion/meraki-dashboard-ha/commit/1df72a7194c92edd6d9354cfb2ecaf6ccf784a40))
* add some sleeps ([30c553d](https://github.com/rknightion/meraki-dashboard-ha/commit/30c553d7390cf50ffb11543efb6966bc49a4a075))
* address duplicate statistics in Meraki integration ([6d5a244](https://github.com/rknightion/meraki-dashboard-ha/commit/6d5a2448f0a1b9003e6eff8182bc168af4550097)), closes [#1234](https://github.com/rknightion/meraki-dashboard-ha/issues/1234)
* adjust minimum scan interval to 30 seconds for better responsiveness ([6ff4d0c](https://github.com/rknightion/meraki-dashboard-ha/commit/6ff4d0c41fbe8df0754efd1c332928f69a6bb032))
* Adjust test file patterns and convert energy units to kWh ([f5dc7e2](https://github.com/rknightion/meraki-dashboard-ha/commit/f5dc7e2d3848e066581498f24e57eaf1a3a45b8b))
* adjust version update and energy sensor logic ([0dcf06f](https://github.com/rknightion/meraki-dashboard-ha/commit/0dcf06fe090d2e1f368ec14df964dba0c4695cd6))
* adjust workflow for release events ([8b76cab](https://github.com/rknightion/meraki-dashboard-ha/commit/8b76cab7f01c9f73925673876b1f5377b7ef0557))
* codecov ([d9dbcbd](https://github.com/rknightion/meraki-dashboard-ha/commit/d9dbcbd29f65136ea22cae56960174bf2aafaa12))
* **config:** refine config flow domain initialization ([712fd33](https://github.com/rknightion/meraki-dashboard-ha/commit/712fd330d9c8032b58448c660a650305da3aef1e))
* consolidate release workflows and fix auto-merge logic ([72605d3](https://github.com/rknightion/meraki-dashboard-ha/commit/72605d307762848022fd72a89f1e55732d7700b7))
* convert energy state from kWh to Wh during restoration ([8bbe29f](https://github.com/rknightion/meraki-dashboard-ha/commit/8bbe29f4fb12ac6ad4b8d9abbd9dddacfb11341e))
* correct dictionary key access for data sorting ([333555d](https://github.com/rknightion/meraki-dashboard-ha/commit/333555dfa8235a61e227fbddc1cbb1edadb0a219))
* correct variable interpolation in GitHub workflows ([c4f2693](https://github.com/rknightion/meraki-dashboard-ha/commit/c4f2693bc0de9c4e3c13ebde1e931ae5de52e59e))
* correct water sensor data extraction and add memory usage metrics ([b5f90f8](https://github.com/rknightion/meraki-dashboard-ha/commit/b5f90f83cdbfce7ebb1b6ffcb98d52511622bc6a))
* **energy:** optimize energy calculation with data change detection ([da617bb](https://github.com/rknightion/meraki-dashboard-ha/commit/da617bb59201b942df9f3aabcd88642ee0385e60))
* enhance duplicate statistics cleanup description ([c2c5dfc](https://github.com/rknightion/meraki-dashboard-ha/commit/c2c5dfcb60d97080d59e29b23d1ded8a203024f7))
* Enhance performance and consistency in Meraki integration ([3a4f2fa](https://github.com/rknightion/meraki-dashboard-ha/commit/3a4f2fae8b8239b1d3cd3265c02b748d3bcbeb1f))
* enhance release workflow and remove obsolete sensor ([2a8ce0f](https://github.com/rknightion/meraki-dashboard-ha/commit/2a8ce0f681f65eb7d1e5232a8d978b7a9b2f3ade))
* ensure compatibility with older HA versions ([5c5a4cd](https://github.com/rknightion/meraki-dashboard-ha/commit/5c5a4cd76082e1daf882dad7429445808bea7f51))
* ensure version updates happen on main branch ([3673680](https://github.com/rknightion/meraki-dashboard-ha/commit/3673680cd68de17187d9ddcf112aa784b44c62af))
* fix indentation in GitHub release body template ([6b89aea](https://github.com/rknightion/meraki-dashboard-ha/commit/6b89aea5cc5122b0125e67cfb2a9df1bebd91dd3))
* fresh checkout before Jekyll deployment to include updated changelog ([e68ebf3](https://github.com/rknightion/meraki-dashboard-ha/commit/e68ebf35e6850831e0b71d7bf7d1f026b95f6897))
* gh pages maybe ([7e1fdd4](https://github.com/rknightion/meraki-dashboard-ha/commit/7e1fdd4c63789b23042f95003cdd252f86870067))
* **github-actions:** update permissions and config references ([88bde65](https://github.com/rknightion/meraki-dashboard-ha/commit/88bde65b1cf8bd3e3b32e7b96942d364ed49c677))
* handle existing tags in release note generation ([ade73b9](https://github.com/rknightion/meraki-dashboard-ha/commit/ade73b959d115c81a5ddd31681ac923c6486951b))
* improve auto-merge command for release PRs ([884cd2c](https://github.com/rknightion/meraki-dashboard-ha/commit/884cd2c6eb981fa16b70da07f259f00b191cd40d))
* improve configuration migration process ([a0dbdb0](https://github.com/rknightion/meraki-dashboard-ha/commit/a0dbdb0377f0d7d5c5c1adf0311176fe2fa853e0))
* improve GitHub Actions authentication for workflows ([59a7404](https://github.com/rknightion/meraki-dashboard-ha/commit/59a74040a70ee0339798deb9a206b542304ba519))
* improve reauth flow entry lookup mechanism ([f5a2353](https://github.com/rknightion/meraki-dashboard-ha/commit/f5a235349c3bb8c10b9ca9b008df2051ba4db3a9))
* include missing env var for release assets ([0a39bd3](https://github.com/rknightion/meraki-dashboard-ha/commit/0a39bd3e8585c36acb588cc1f4bca9b2f4e18d56))
* integrate Jekyll deployment directly into release workflow ([bcfc80a](https://github.com/rknightion/meraki-dashboard-ha/commit/bcfc80a5b92869b35aba39025dd7264d89fc3887))
* manual sleepz ([0c4bda2](https://github.com/rknightion/meraki-dashboard-ha/commit/0c4bda27c311ba5f46c0707d3c0fd336bcd793df))
* **mt-devices:** increase minimum update interval from 7.5s to 30s ([a76eaad](https://github.com/rknightion/meraki-dashboard-ha/commit/a76eaad6732cc4acb7fd634ba38b21b1b9cc61c4))
* ordering ([f5c0011](https://github.com/rknightion/meraki-dashboard-ha/commit/f5c00115d965f6a95098c800e2796c3ef6d2938c))
* Pin pytest-asyncio version ([1afa3d2](https://github.com/rknightion/meraki-dashboard-ha/commit/1afa3d2c42261d2400d1bc2c2d166f6e82241c6c))
* pr labeller ([a747a02](https://github.com/rknightion/meraki-dashboard-ha/commit/a747a0216d8229df63209fa732ce09891a5f4224))
* reduce scan and refresh intervals to 1 minute ([fc7b9ad](https://github.com/rknightion/meraki-dashboard-ha/commit/fc7b9adf9b36c82b304325dc1fd0068af585a690))
* Refactor and improve project structure and documentation ([5b5f58c](https://github.com/rknightion/meraki-dashboard-ha/commit/5b5f58c8ab882841a942abe517ef4602574aaa46))
* refactor sensor via_device identification ([5a278ae](https://github.com/rknightion/meraki-dashboard-ha/commit/5a278ae9a7b4e433bf549d35dc8698e816e9bae4))
* release ([397069d](https://github.com/rknightion/meraki-dashboard-ha/commit/397069d449e1ce127e1467c01ece5dd9d4406d8e))
* release notes generation with reliable versioning ([cf2adf4](https://github.com/rknightion/meraki-dashboard-ha/commit/cf2adf4141c1071a3e03adb09f9235ccec7dd73d))
* remove await from async_add_external_statistics call ([34c1ab6](https://github.com/rknightion/meraki-dashboard-ha/commit/34c1ab6b0d159587c9647e169d5be27fb52b4d4c))
* remove duplicate statistics check and repair flow ([92b1932](https://github.com/rknightion/meraki-dashboard-ha/commit/92b1932d316c4723913d054403620f4a5b0ea32c))
* Remove quotes from heredoc to allow variable interpolation ([fe1a216](https://github.com/rknightion/meraki-dashboard-ha/commit/fe1a2167dc46e562a586136f9ceafa0963a67fcf))
* remove self-approval from release-please workflow ([3913cd7](https://github.com/rknightion/meraki-dashboard-ha/commit/3913cd7b4ea03e03ab5f3a7927be888e2efd899b))
* reset release-please manifest to sync with actual releases ([be4ba25](https://github.com/rknightion/meraki-dashboard-ha/commit/be4ba2567b4ebdf3ee8036dc2e7bdbf28928a1ef))
* reset release-please state to bypass stuck 0.13.0 ([b968caa](https://github.com/rknightion/meraki-dashboard-ha/commit/b968caa6e11ceafdeda3e8e2e81cae910605b494))
* resolve workflow conflicts and shell injection issues ([f02026e](https://github.com/rknightion/meraki-dashboard-ha/commit/f02026e0086a8f64494c0f85c43f454f2be6a5ae))
* rp ([828c8dc](https://github.com/rknightion/meraki-dashboard-ha/commit/828c8dcb5c396b428410774de6dcd555b11c15f8))
* rp ([5ebd728](https://github.com/rknightion/meraki-dashboard-ha/commit/5ebd7282d53dd8d892efeab24f3e4f1a9983405d))
* rp ([e775542](https://github.com/rknightion/meraki-dashboard-ha/commit/e77554265297281eedee8e5b76285f88e0935ab8))
* rp ([a34ea74](https://github.com/rknightion/meraki-dashboard-ha/commit/a34ea7474ca0cfcb3069208ae9bdd1580009ca2b))
* rp ([d800970](https://github.com/rknightion/meraki-dashboard-ha/commit/d80097019f5702a417b864a3958067311270ba67))
* rp ([31d5bd5](https://github.com/rknightion/meraki-dashboard-ha/commit/31d5bd54be454aaa9740252cbbb50d26ccedf6ef))
* rp ([9d864ac](https://github.com/rknightion/meraki-dashboard-ha/commit/9d864acda1f77bfd24c352d99337cccf96a9643a))
* **sensors:** correct MT device model capabilities mapping ([c93df09](https://github.com/rknightion/meraki-dashboard-ha/commit/c93df096fbced5ef261f97ee500547828f56e392))
* **sensors:** fox indoor air quality support and expand fallback capabilities ([9255697](https://github.com/rknightion/meraki-dashboard-ha/commit/92556974ab9b7304c3827b621afafe4786c2ffc2))
* **sensor:** update TVOC unit to micrograms per cubic meter ([9e4be93](https://github.com/rknightion/meraki-dashboard-ha/commit/9e4be93bf2e2103f85a7400dd682a8d47d81c5d3)), closes [#123](https://github.com/rknightion/meraki-dashboard-ha/issues/123)
* test ([104d043](https://github.com/rknightion/meraki-dashboard-ha/commit/104d0432678e5652de7f7169c663f3000a4ed467))
* typo ([93b81a7](https://github.com/rknightion/meraki-dashboard-ha/commit/93b81a7a3fd84e6ec8ae2e0c6c5a3ac686ef0048))
* update formatting of strings in JSON ([19b37e5](https://github.com/rknightion/meraki-dashboard-ha/commit/19b37e5d2ea9d3e7d36cac44aef0b6925d379281))
* update measurement units and improve event logging ([67d53c7](https://github.com/rknightion/meraki-dashboard-ha/commit/67d53c72ef088b43c4eb05cc6a695c4d3f5e66e5))
* update permissions and add checkout step ([820b9e1](https://github.com/rknightion/meraki-dashboard-ha/commit/820b9e1afce9bc5022aa6fd3e2201b1cf5c30d0b))
* update release drafter to capture direct commits and enable manual trigger ([a78287d](https://github.com/rknightion/meraki-dashboard-ha/commit/a78287d1bd2b4a1bdb0615851a49800e8d8282af))
* update release-please manifest to acknowledge v0.13.0 release ([5734f94](https://github.com/rknightion/meraki-dashboard-ha/commit/5734f94e2fd7b3dcfc8a47ebeab8a6893b34e7da))
* update tests to match corrected MT device capabilities ([328f6eb](https://github.com/rknightion/meraki-dashboard-ha/commit/328f6eb75dcbb6b92198a21303c4c92360d7c66e))


### Performance Improvements

* optimize caching strategy in network hub data retrieval ([2dbc5e4](https://github.com/rknightion/meraki-dashboard-ha/commit/2dbc5e46114013aca6cd227bd0be2d0311493f9c))


### Documentation

* add AGENTS.md with project guidelines and architecture ([b57b8c3](https://github.com/rknightion/meraki-dashboard-ha/commit/b57b8c3ad2d2e2fec8d1817d1a08359e05f4dfc7))
* fix documentation links and update Cloudflare domain ([a28ca46](https://github.com/rknightion/meraki-dashboard-ha/commit/a28ca46e0ab025aab186d95a78a6d29339446f6e))
* restructure documentation with focused CLAUDE.md guidance ([63c4bbf](https://github.com/rknightion/meraki-dashboard-ha/commit/63c4bbf93399af8e16e4e08bb1695f0603120857))
* update CHANGELOG.md for release 0.24.7 ([9004afb](https://github.com/rknightion/meraki-dashboard-ha/commit/9004afb65f84216b3ac95d676aef98182d14889c))
* update mermaid diagram syntax in documentation ([9cf572e](https://github.com/rknightion/meraki-dashboard-ha/commit/9cf572edbc11df429cdc637b127afd05d9d9b4f0))


### Miscellaneous Chores

* add secrets baseline configuration for security scanning ([a1936f4](https://github.com/rknightion/meraki-dashboard-ha/commit/a1936f4d10a63b320eda3dd0619e1bd4b55e4ecc))
* change license from MIT to Apache 2.0 ([90f7bdb](https://github.com/rknightion/meraki-dashboard-ha/commit/90f7bdbf7a9d0927c3f38eb6eaa8e9e32fbef9af))
* **deps:** bump actions/ai-inference from 1.2.3 to 1.2.4 ([679fe2b](https://github.com/rknightion/meraki-dashboard-ha/commit/679fe2b3c55e4c2a730c170bdc0e1a6286d26c17))
* **deps:** bump actions/ai-inference from 1.2.3 to 1.2.4 ([ee1930b](https://github.com/rknightion/meraki-dashboard-ha/commit/ee1930b1078ac5a69bc39a74deed15c6758e82df))
* **deps:** bump actions/ai-inference from 1.2.4 to 1.2.7 ([58a345a](https://github.com/rknightion/meraki-dashboard-ha/commit/58a345a64f8dd4886698f759b25f9f0e2dfc62d3))
* **deps:** bump actions/ai-inference from 1.2.4 to 1.2.7 ([b8fcb12](https://github.com/rknightion/meraki-dashboard-ha/commit/b8fcb129e91093ba586282de0ae723f3c8da1f6c))
* **deps:** bump actions/ai-inference from 1.2.7 to 1.2.8 ([62e50d3](https://github.com/rknightion/meraki-dashboard-ha/commit/62e50d34d5a4d57d2a864d1b7abb7fe9a5614e1e))
* **deps:** bump actions/ai-inference from 1.2.7 to 1.2.8 ([b604f13](https://github.com/rknightion/meraki-dashboard-ha/commit/b604f13cdfaf6e517e4c5b614de4d004c2d82610))
* **deps:** bump actions/ai-inference from 1.2.8 to 2.0.0 ([57b1564](https://github.com/rknightion/meraki-dashboard-ha/commit/57b1564ef7090875cb80b6f31b8d855c934cd0bc))
* **deps:** bump actions/checkout from 4 to 5 ([3016abf](https://github.com/rknightion/meraki-dashboard-ha/commit/3016abf0369d6f30a595ab7e30227e996e7cc394))
* **deps:** bump actions/dependency-review-action from 4.7.1 to 4.7.2 ([85b0976](https://github.com/rknightion/meraki-dashboard-ha/commit/85b0976ea97b89e73195bfa97880ab25203ef55e))
* **deps:** bump actions/dependency-review-action from 4.7.1 to 4.7.2 ([ade020f](https://github.com/rknightion/meraki-dashboard-ha/commit/ade020f342e6e5284ad3dab924f74bfb8299b4a3))
* **deps:** bump astral-sh/setup-uv from 6.4.3 to 6.5.0 ([d04ec8b](https://github.com/rknightion/meraki-dashboard-ha/commit/d04ec8bfc936229a583223b94c68947cd934c2c9))
* **deps:** bump astral-sh/setup-uv from 6.4.3 to 6.5.0 ([c9cb0ef](https://github.com/rknightion/meraki-dashboard-ha/commit/c9cb0ef19ac62ed0860032099a1e71d11ea2c0b4))
* **deps:** bump astral-sh/setup-uv from 6.5.0 to 6.6.0 ([df3abea](https://github.com/rknightion/meraki-dashboard-ha/commit/df3abea06b01e1c5e0f3f2661133a2c08a64c9b1))
* **deps:** bump astral-sh/setup-uv from 6.5.0 to 6.6.0 ([2c39a24](https://github.com/rknightion/meraki-dashboard-ha/commit/2c39a24d8d0e6b6cf16b6417d6d6f8288ff77e2a))
* **deps:** bump codecov/codecov-action from 5.4.3 to 5.5.0 ([42fe343](https://github.com/rknightion/meraki-dashboard-ha/commit/42fe34336a650613c3335be604f42edb4cda9cad))
* **deps:** bump codecov/codecov-action from 5.4.3 to 5.5.0 ([7fcb027](https://github.com/rknightion/meraki-dashboard-ha/commit/7fcb027c575ba3ce522f3eb83d2cfad77a975089))
* **deps:** bump homeassistant-stubs from 2025.7.3 to 2025.8.0 ([32becaa](https://github.com/rknightion/meraki-dashboard-ha/commit/32becaa965ec41374969d132a7ab3b2270c82e2b))
* **deps:** bump homeassistant-stubs from 2025.7.3 to 2025.8.0 ([2379bc2](https://github.com/rknightion/meraki-dashboard-ha/commit/2379bc2abcbf5488444a502b95b5d64c2539ddd9))
* **deps:** bump homeassistant-stubs from 2025.8.0 to 2025.8.1 ([a891450](https://github.com/rknightion/meraki-dashboard-ha/commit/a891450c0e6647cfe026af521693ddc3601c3140))
* **deps:** bump homeassistant-stubs from 2025.8.0 to 2025.8.1 ([a46b9bc](https://github.com/rknightion/meraki-dashboard-ha/commit/a46b9bcf1d0978b9a1c37006049f3c66c4ae0295))
* **deps:** bump homeassistant-stubs from 2025.8.1 to 2025.8.2 ([e6845d9](https://github.com/rknightion/meraki-dashboard-ha/commit/e6845d91d836e07d47de711f6e198fd884a8b46c))
* **deps:** bump homeassistant-stubs from 2025.8.1 to 2025.8.2 ([c0665b0](https://github.com/rknightion/meraki-dashboard-ha/commit/c0665b0f34dee1dc2a2777be2d955d42b62652b5))
* **deps:** bump homeassistant-stubs from 2025.8.2 to 2025.8.3 ([4c2811a](https://github.com/rknightion/meraki-dashboard-ha/commit/4c2811adbd91cc2ecd6df506e1b4c0f90a9d2481))
* **deps:** bump homeassistant-stubs from 2025.8.2 to 2025.8.3 ([d35def3](https://github.com/rknightion/meraki-dashboard-ha/commit/d35def355a6e11bd59b02f4e49b3ed3717af0521))
* **deps:** bump mkdocs-material from 9.6.16 to 9.6.17 ([0a6c4fc](https://github.com/rknightion/meraki-dashboard-ha/commit/0a6c4fc7744880e07e19b3ae871afca2151ab731))
* **deps:** bump mkdocs-material from 9.6.16 to 9.6.17 ([26fb0e8](https://github.com/rknightion/meraki-dashboard-ha/commit/26fb0e8895516d257a713833c61748fa3d1a9b5d))
* **deps:** bump mkdocs-material from 9.6.17 to 9.6.18 ([6f69ae6](https://github.com/rknightion/meraki-dashboard-ha/commit/6f69ae651b2298de55cadf0a4358a6ff66bf1a3f))
* **deps:** bump mkdocs-material from 9.6.17 to 9.6.18 ([3e95716](https://github.com/rknightion/meraki-dashboard-ha/commit/3e95716840eddde537298a9eb59d5f18c0b8ca81))
* **deps:** bump ossf/scorecard-action from 2.4.0 to 2.4.2 ([68012e6](https://github.com/rknightion/meraki-dashboard-ha/commit/68012e6152aea1b323342b2f43395800705841d3))
* **deps:** bump ossf/scorecard-action from 2.4.0 to 2.4.2 ([395d056](https://github.com/rknightion/meraki-dashboard-ha/commit/395d056d48443010e912d8b61e3bf2ddd6a6bc4e))
* **deps:** bump pytest-homeassistant-custom-component ([d1e1791](https://github.com/rknightion/meraki-dashboard-ha/commit/d1e17913ce1bb827eb8ab7985f8706d74e5c1241))
* **deps:** bump pytest-homeassistant-custom-component from 0.13.263 to 0.13.266 ([1eb09f9](https://github.com/rknightion/meraki-dashboard-ha/commit/1eb09f92a4ba3bfdcd9772f8ce240f8a74142179))
* **deps:** bump ruff from 0.12.5 to 0.12.7 ([e9175d4](https://github.com/rknightion/meraki-dashboard-ha/commit/e9175d43889c679623ab851cdebc9b54781783d5))
* **deps:** bump ruff from 0.12.5 to 0.12.7 ([ee22490](https://github.com/rknightion/meraki-dashboard-ha/commit/ee2249085f884becc957e1a1e1982336772afe7c))
* **deps:** bump ruff from 0.12.7 to 0.12.8 ([f55d7a0](https://github.com/rknightion/meraki-dashboard-ha/commit/f55d7a081b4b10110f6f1587001b450ae3ed4dc7))
* **deps:** bump ruff from 0.12.7 to 0.12.8 ([60796d0](https://github.com/rknightion/meraki-dashboard-ha/commit/60796d057e49463d2ffd3b064da9495a136bdb6d))
* **deps:** bump ruff from 0.12.9 to 0.12.10 ([55fbfa4](https://github.com/rknightion/meraki-dashboard-ha/commit/55fbfa4adb88b1c4df8f9d1a79a782df5e353278))
* **deps:** bump ruff from 0.12.9 to 0.12.10 ([372d112](https://github.com/rknightion/meraki-dashboard-ha/commit/372d1122b409fc11d373195cbb1785465902d0c2))
* **deps:** bump zizmorcore/zizmor-action from 0.1.1 to 0.1.2 ([fc22186](https://github.com/rknightion/meraki-dashboard-ha/commit/fc22186be168a1d54c3f90a14d1c396f93c8fb74))
* **deps:** lock file maintenance ([9645394](https://github.com/rknightion/meraki-dashboard-ha/commit/9645394596fe51af2e52c60f692e7c5d4a63e44d))
* **deps:** lock file maintenance ([bde285b](https://github.com/rknightion/meraki-dashboard-ha/commit/bde285b628e0fe3b293bed45aea7542636135196))
* **deps:** lock file maintenance ([#104](https://github.com/rknightion/meraki-dashboard-ha/issues/104)) ([cfc04a5](https://github.com/rknightion/meraki-dashboard-ha/commit/cfc04a54c6adea4a4555f339e07f5e670e993488))
* **deps:** lock file maintenance ([#113](https://github.com/rknightion/meraki-dashboard-ha/issues/113)) ([ed52957](https://github.com/rknightion/meraki-dashboard-ha/commit/ed529575ce72d1d1c26ddc4cebd196de191171fa))
* **deps:** lock file maintenance ([#116](https://github.com/rknightion/meraki-dashboard-ha/issues/116)) ([476a173](https://github.com/rknightion/meraki-dashboard-ha/commit/476a173769c0e6e89aa3f511fe1c6fe8af90c1ec))
* **deps:** lock file maintenance ([#122](https://github.com/rknightion/meraki-dashboard-ha/issues/122)) ([a1e82cb](https://github.com/rknightion/meraki-dashboard-ha/commit/a1e82cbfa3e5f11d72e70b7efa9872adafed777f))
* **deps:** lock file maintenance ([#130](https://github.com/rknightion/meraki-dashboard-ha/issues/130)) ([030331e](https://github.com/rknightion/meraki-dashboard-ha/commit/030331e71fb041a4a12fcc904940d3aa2645d4a6))
* **deps:** lock file maintenance ([#142](https://github.com/rknightion/meraki-dashboard-ha/issues/142)) ([c059a47](https://github.com/rknightion/meraki-dashboard-ha/commit/c059a47256bea6e1a1de269763cedefe7485563b))
* **deps:** lock file maintenance ([#94](https://github.com/rknightion/meraki-dashboard-ha/issues/94)) ([e5d3f12](https://github.com/rknightion/meraki-dashboard-ha/commit/e5d3f12efc46f598982b6174288bc32f7c44117d))
* **deps:** pin dependencies ([#93](https://github.com/rknightion/meraki-dashboard-ha/issues/93)) ([74f882e](https://github.com/rknightion/meraki-dashboard-ha/commit/74f882eb1369f5a0cc8c2878c58b430e3e8239c0))
* **deps:** update actions/ai-inference action to v2.0.1 ([#95](https://github.com/rknightion/meraki-dashboard-ha/issues/95)) ([87eb4d5](https://github.com/rknightion/meraki-dashboard-ha/commit/87eb4d56215f8d07f8259c22371e73eeae0618b9))
* **deps:** update actions/dependency-review-action action to v4.7.3 ([#96](https://github.com/rknightion/meraki-dashboard-ha/issues/96)) ([351a508](https://github.com/rknightion/meraki-dashboard-ha/commit/351a5083067b22249e6b2c3564b3f7a23ba75896))
* **deps:** update actions/dependency-review-action action to v4.8.0 ([#121](https://github.com/rknightion/meraki-dashboard-ha/issues/121)) ([53816de](https://github.com/rknightion/meraki-dashboard-ha/commit/53816de24714b56c69c604867c5d2587230533b7))
* **deps:** update actions/dependency-review-action action to v4.8.1 ([#139](https://github.com/rknightion/meraki-dashboard-ha/issues/139)) ([faa74cb](https://github.com/rknightion/meraki-dashboard-ha/commit/faa74cbda349cd61b9da9869a59098d492a5eec4))
* **deps:** update actions/setup-python action to v6 ([#102](https://github.com/rknightion/meraki-dashboard-ha/issues/102)) ([cb8422c](https://github.com/rknightion/meraki-dashboard-ha/commit/cb8422cb9d97440aabd6aadccdd11fae3aa36c7d))
* **deps:** update actions/stale action to v10 ([#103](https://github.com/rknightion/meraki-dashboard-ha/issues/103)) ([97e549a](https://github.com/rknightion/meraki-dashboard-ha/commit/97e549a71d7a571680abb3d9eda55558912c55f1))
* **deps:** update actions/stale action to v10.1.0 ([#129](https://github.com/rknightion/meraki-dashboard-ha/issues/129)) ([04cc8b8](https://github.com/rknightion/meraki-dashboard-ha/commit/04cc8b89eb31754699143644aa9929559c75e4d6))
* **deps:** update actions/upload-artifact action to v5 ([24a3fdd](https://github.com/rknightion/meraki-dashboard-ha/commit/24a3fdd7eb6b7e91e2128f1aeb65d3b323e45994))
* **deps:** update actions/upload-artifact action to v5 ([1b4c9eb](https://github.com/rknightion/meraki-dashboard-ha/commit/1b4c9eb5145c1c5eeffd22fc2a80b4efe752ec73))
* **deps:** update astral-sh/setup-uv action to v6.6.1 ([#98](https://github.com/rknightion/meraki-dashboard-ha/issues/98)) ([ea8cf9d](https://github.com/rknightion/meraki-dashboard-ha/commit/ea8cf9df5bc5498e75786485169e0aebf5a36fd6))
* **deps:** update astral-sh/setup-uv action to v6.7.0 ([#112](https://github.com/rknightion/meraki-dashboard-ha/issues/112)) ([95e3f17](https://github.com/rknightion/meraki-dashboard-ha/commit/95e3f17dd2bf10756819880892b6873c0ba0fd39))
* **deps:** update astral-sh/setup-uv action to v6.8.0 ([#123](https://github.com/rknightion/meraki-dashboard-ha/issues/123)) ([35f2ca0](https://github.com/rknightion/meraki-dashboard-ha/commit/35f2ca0e2d234b53a300f785888b298f6f846307))
* **deps:** update astral-sh/setup-uv action to v7 ([#135](https://github.com/rknightion/meraki-dashboard-ha/issues/135)) ([d538ae6](https://github.com/rknightion/meraki-dashboard-ha/commit/d538ae6f04568bdbe3403afd6a7b4916b5f96d0f))
* **deps:** update astral-sh/setup-uv action to v7.1.0 ([#141](https://github.com/rknightion/meraki-dashboard-ha/issues/141)) ([05914bc](https://github.com/rknightion/meraki-dashboard-ha/commit/05914bcd53e79171c08594320b7f75eaecd0069a))
* **deps:** update astral-sh/setup-uv action to v7.1.2 ([e0e79c3](https://github.com/rknightion/meraki-dashboard-ha/commit/e0e79c35632e99bb98fd7901841aa669dcb761c9))
* **deps:** update astral-sh/setup-uv action to v7.1.2 ([82a77a1](https://github.com/rknightion/meraki-dashboard-ha/commit/82a77a132619479ed8c2daffb96cb4c8decde4ee))
* **deps:** update codecov/codecov-action action to v5.5.1 ([#99](https://github.com/rknightion/meraki-dashboard-ha/issues/99)) ([3e7ec1a](https://github.com/rknightion/meraki-dashboard-ha/commit/3e7ec1a4fa387e2384fb8725887beb1ec8f69b3e))
* **deps:** update dependency homeassistant-stubs to v2025.10.1 ([#126](https://github.com/rknightion/meraki-dashboard-ha/issues/126)) ([e1b8b89](https://github.com/rknightion/meraki-dashboard-ha/commit/e1b8b890e1dc270548dd56cd43a51dcc39d62c72))
* **deps:** update dependency homeassistant-stubs to v2025.10.2 ([#140](https://github.com/rknightion/meraki-dashboard-ha/issues/140)) ([b9513cd](https://github.com/rknightion/meraki-dashboard-ha/commit/b9513cdf9ac148d4bd781feaed4d485c31d79271))
* **deps:** update dependency homeassistant-stubs to v2025.10.3 ([70293a4](https://github.com/rknightion/meraki-dashboard-ha/commit/70293a41e911719ad2679097147ec83d473137a8))
* **deps:** update dependency homeassistant-stubs to v2025.11.0 ([c8feb18](https://github.com/rknightion/meraki-dashboard-ha/commit/c8feb1829203312e602141a49e314ff059d0a662))
* **deps:** update dependency homeassistant-stubs to v2025.11.0 ([f4a5e03](https://github.com/rknightion/meraki-dashboard-ha/commit/f4a5e031bfd7d457c25371f5e3d054fcbbf35c65))
* **deps:** update dependency homeassistant-stubs to v2025.9.1 ([#100](https://github.com/rknightion/meraki-dashboard-ha/issues/100)) ([cf3fe02](https://github.com/rknightion/meraki-dashboard-ha/commit/cf3fe0251732d08feef15872852f9c26573f4803))
* **deps:** update dependency homeassistant-stubs to v2025.9.3 ([#111](https://github.com/rknightion/meraki-dashboard-ha/issues/111)) ([2a310b3](https://github.com/rknightion/meraki-dashboard-ha/commit/2a310b3b1672e1ef99dee6ff81b3a557d9742fa3))
* **deps:** update dependency homeassistant-stubs to v2025.9.4 ([#115](https://github.com/rknightion/meraki-dashboard-ha/issues/115)) ([ed6db0d](https://github.com/rknightion/meraki-dashboard-ha/commit/ed6db0d13bacc5521e8903f97b33a1a1c36d1b3b))
* **deps:** update dependency http_parser.rb to "~&gt; 0.8.0" ([62b9fa7](https://github.com/rknightion/meraki-dashboard-ha/commit/62b9fa759a63577c2375bdf09574bc4e471a689f))
* **deps:** update dependency http_parser.rb to "~&gt; 0.8.0" ([1a07dfd](https://github.com/rknightion/meraki-dashboard-ha/commit/1a07dfdf60f06a220e99f3671dd60866b081430c))
* **deps:** update dependency wdm to "~&gt; 0.2.0" ([8977150](https://github.com/rknightion/meraki-dashboard-ha/commit/8977150b67c6f5327ccd00430b47d03f458a2956))
* **deps:** update dependency wdm to "~&gt; 0.2.0" ([c6435a5](https://github.com/rknightion/meraki-dashboard-ha/commit/c6435a52cc2ad507c85c0127d71f942964c1cbde))
* **deps:** update dependency wrangler to v4 ([334c7cc](https://github.com/rknightion/meraki-dashboard-ha/commit/334c7cc652065896eb99a220911a09f674da1e2b))
* **deps:** update development dependencies and format code ([87f66fb](https://github.com/rknightion/meraki-dashboard-ha/commit/87f66fbf45415bf23afbe5d6998a18ea91ef315c))
* **deps:** update github/codeql-action action to v3.29.11 ([#81](https://github.com/rknightion/meraki-dashboard-ha/issues/81)) ([a920082](https://github.com/rknightion/meraki-dashboard-ha/commit/a92008270ad48359fd2c67d6e98137b26564f7a3))
* **deps:** update github/codeql-action action to v3.29.8 ([ca63404](https://github.com/rknightion/meraki-dashboard-ha/commit/ca6340406a6de36f635a8b45f38ea8290e567b4a))
* **deps:** update github/codeql-action action to v3.29.8 ([df05769](https://github.com/rknightion/meraki-dashboard-ha/commit/df057692bd7aeee3a36594c3383189c2de06f96c))
* **deps:** update github/codeql-action action to v3.29.9 ([2b37db0](https://github.com/rknightion/meraki-dashboard-ha/commit/2b37db02edc7504f2b2d60f88627b4613cf7b231))
* **deps:** update github/codeql-action action to v3.30.1 ([#101](https://github.com/rknightion/meraki-dashboard-ha/issues/101)) ([2353fd6](https://github.com/rknightion/meraki-dashboard-ha/commit/2353fd68b8e7e59c0c2a40c25047d5c578e49f9b))
* **deps:** update github/codeql-action action to v3.30.2 ([#106](https://github.com/rknightion/meraki-dashboard-ha/issues/106)) ([ca9576b](https://github.com/rknightion/meraki-dashboard-ha/commit/ca9576b34e5426283a615af41e98fab8334e24eb))
* **deps:** update github/codeql-action action to v3.30.3 ([#109](https://github.com/rknightion/meraki-dashboard-ha/issues/109)) ([3dc4602](https://github.com/rknightion/meraki-dashboard-ha/commit/3dc46020f9dedbd60f1e79ed0f7853d991f062ad))
* **deps:** update github/codeql-action action to v3.30.4 ([#118](https://github.com/rknightion/meraki-dashboard-ha/issues/118)) ([07ed54c](https://github.com/rknightion/meraki-dashboard-ha/commit/07ed54c9df0f63eda76fa13fb344695caf6ccfc0))
* **deps:** update github/codeql-action action to v3.30.5 ([#120](https://github.com/rknightion/meraki-dashboard-ha/issues/120)) ([d902fc0](https://github.com/rknightion/meraki-dashboard-ha/commit/d902fc0dd617258fc65ac3f6bb541aea33e94a7e))
* **deps:** update github/codeql-action action to v3.30.6 ([#128](https://github.com/rknightion/meraki-dashboard-ha/issues/128)) ([fdb636d](https://github.com/rknightion/meraki-dashboard-ha/commit/fdb636dc67272399db21a9d9b7e5e0534e897ed0))
* **deps:** update github/codeql-action action to v3.30.7 ([#134](https://github.com/rknightion/meraki-dashboard-ha/issues/134)) ([e9e1be4](https://github.com/rknightion/meraki-dashboard-ha/commit/e9e1be4fa1180bc202e7db76a94f8a3b4f936493))
* **deps:** update github/codeql-action action to v4 ([#136](https://github.com/rknightion/meraki-dashboard-ha/issues/136)) ([3b0209d](https://github.com/rknightion/meraki-dashboard-ha/commit/3b0209d6e13480623dcbd06e25f0c23c1692633a))
* **deps:** update github/codeql-action action to v4.30.8 ([#138](https://github.com/rknightion/meraki-dashboard-ha/issues/138)) ([3bbd594](https://github.com/rknightion/meraki-dashboard-ha/commit/3bbd594b1070f4cfc98ba4c19a3d6b4c503a3604))
* **deps:** update github/codeql-action action to v4.30.9 ([43be414](https://github.com/rknightion/meraki-dashboard-ha/commit/43be41446ba9d737ba59fbdec003816f68a08d07))
* **deps:** update github/codeql-action action to v4.30.9 ([3860490](https://github.com/rknightion/meraki-dashboard-ha/commit/3860490d45be0465d3da00c74cf6de4ba37f64cd))
* **deps:** update github/codeql-action action to v4.31.2 ([#152](https://github.com/rknightion/meraki-dashboard-ha/issues/152)) ([694c7d8](https://github.com/rknightion/meraki-dashboard-ha/commit/694c7d808720df4f9f10624a2f045d510b9632ca))
* **deps:** update github/codeql-action digest to 0499de3 ([#151](https://github.com/rknightion/meraki-dashboard-ha/issues/151)) ([f93d596](https://github.com/rknightion/meraki-dashboard-ha/commit/f93d59609665fa9c8bfafc65e96dae40106a52bc))
* **deps:** update github/codeql-action digest to 16140ae ([#145](https://github.com/rknightion/meraki-dashboard-ha/issues/145)) ([121f936](https://github.com/rknightion/meraki-dashboard-ha/commit/121f936ec577cf37ca95a1ce785251b67234499c))
* **deps:** update github/codeql-action digest to 192325c ([#108](https://github.com/rknightion/meraki-dashboard-ha/issues/108)) ([151b383](https://github.com/rknightion/meraki-dashboard-ha/commit/151b3833ebbf7b7d61a0137eb9ecc5325aea4156))
* **deps:** update github/codeql-action digest to 303c0ae ([#117](https://github.com/rknightion/meraki-dashboard-ha/issues/117)) ([7a64d5b](https://github.com/rknightion/meraki-dashboard-ha/commit/7a64d5b8b9921038aa32d8b7cbf480e12b2b94e5))
* **deps:** update github/codeql-action digest to 3599b3b ([#119](https://github.com/rknightion/meraki-dashboard-ha/issues/119)) ([abd45c0](https://github.com/rknightion/meraki-dashboard-ha/commit/abd45c027ffa0a1ae0845f85a9c6ba741e830ba5))
* **deps:** update github/codeql-action digest to 64d10c1 ([#127](https://github.com/rknightion/meraki-dashboard-ha/issues/127)) ([22aa593](https://github.com/rknightion/meraki-dashboard-ha/commit/22aa593d09fb9d9659c824dde5e7fb7348323858))
* **deps:** update github/codeql-action digest to a8d1ac4 ([#133](https://github.com/rknightion/meraki-dashboard-ha/issues/133)) ([7026902](https://github.com/rknightion/meraki-dashboard-ha/commit/70269024f3ad2a476462ef260a0fccb3fe31b17c))
* **deps:** update github/codeql-action digest to d3678e2 ([#105](https://github.com/rknightion/meraki-dashboard-ha/issues/105)) ([89eabd3](https://github.com/rknightion/meraki-dashboard-ha/commit/89eabd332e99b9402168b23873cc04e025186c4f))
* **deps:** update github/codeql-action digest to f1f6e5f ([#97](https://github.com/rknightion/meraki-dashboard-ha/issues/97)) ([217b5ad](https://github.com/rknightion/meraki-dashboard-ha/commit/217b5ad0bb8dd2079afb3a485c117f41a34c3e90))
* **deps:** update github/codeql-action digest to f443b60 ([#137](https://github.com/rknightion/meraki-dashboard-ha/issues/137)) ([61ad7ac](https://github.com/rknightion/meraki-dashboard-ha/commit/61ad7ac41e3d119e82aee00520043265d97db901))
* **deps:** update googleapis/release-please-action action to v4.4.0 ([#160](https://github.com/rknightion/meraki-dashboard-ha/issues/160)) ([d30e330](https://github.com/rknightion/meraki-dashboard-ha/commit/d30e330edad76387b41793f5f30668cf5ff503e8))
* **deps:** update home-assistant/actions digest to 342664e ([#110](https://github.com/rknightion/meraki-dashboard-ha/issues/110)) ([9ac1dae](https://github.com/rknightion/meraki-dashboard-ha/commit/9ac1daea4d411c211093e5c9751537c252184385))
* **deps:** update home-assistant/actions digest to 72e1db9 ([#80](https://github.com/rknightion/meraki-dashboard-ha/issues/80)) ([4300718](https://github.com/rknightion/meraki-dashboard-ha/commit/4300718280d49e9eb6476b498baa67e7d5cf306e))
* **deps:** update home-assistant/actions digest to 8ca6e13 ([#155](https://github.com/rknightion/meraki-dashboard-ha/issues/155)) ([e263b81](https://github.com/rknightion/meraki-dashboard-ha/commit/e263b81dbce49571801a08bb8167f3056282b643))
* **deps:** update home-assistant/actions digest to e5c9826 ([#131](https://github.com/rknightion/meraki-dashboard-ha/issues/131)) ([c438dc3](https://github.com/rknightion/meraki-dashboard-ha/commit/c438dc3ded2cddeaefecbaccd5bdbe74f1788816))
* **deps:** update mcr.microsoft.com/devcontainers/python docker tag to v3.14 ([64be4d5](https://github.com/rknightion/meraki-dashboard-ha/commit/64be4d532f3935384cd1cd7066a340d467f01e17))
* **deps:** update mcr.microsoft.com/devcontainers/python docker tag to v3.14 ([a696e5b](https://github.com/rknightion/meraki-dashboard-ha/commit/a696e5bcfc9a2464dfa3a124d57fc9cb68fa8be1))
* **deps:** update ossf/scorecard-action action to v2.4.3 ([#124](https://github.com/rknightion/meraki-dashboard-ha/issues/124)) ([4d52988](https://github.com/rknightion/meraki-dashboard-ha/commit/4d529881063146a51567c62ef15f7334405059a9))
* **deps:** update peter-evans/repository-dispatch action to v4 ([#125](https://github.com/rknightion/meraki-dashboard-ha/issues/125)) ([09f3d01](https://github.com/rknightion/meraki-dashboard-ha/commit/09f3d0130adf598726be963370975c198245e5ca))
* **deps:** update step-security/harden-runner action to v2.13.1 ([#107](https://github.com/rknightion/meraki-dashboard-ha/issues/107)) ([296e4e0](https://github.com/rknightion/meraki-dashboard-ha/commit/296e4e0bf0a1de6fe26d230092318d6e3891bd99))
* **deps:** update step-security/harden-runner action to v2.13.2 ([1bf5877](https://github.com/rknightion/meraki-dashboard-ha/commit/1bf5877ec59df2c48f6f43b41a92cfb76c6f8376))
* **deps:** update step-security/harden-runner action to v2.13.2 ([f9f32aa](https://github.com/rknightion/meraki-dashboard-ha/commit/f9f32aa3044151fefd444f9cb4fda63a8c0f01f1))
* **deps:** update zizmorcore/zizmor-action action to v0.1.2 ([26072b6](https://github.com/rknightion/meraki-dashboard-ha/commit/26072b621f417dd239c7f29ac4194d090ec08e10))
* **deps:** update zizmorcore/zizmor-action action to v0.2.0 ([#114](https://github.com/rknightion/meraki-dashboard-ha/issues/114)) ([a6b5e06](https://github.com/rknightion/meraki-dashboard-ha/commit/a6b5e06fb183cf834c438a1858d5bce0e957f747))
* email ([7c265e4](https://github.com/rknightion/meraki-dashboard-ha/commit/7c265e4b2a1548aa66ae47bf9bdc30a7c48a9665))
* enhance CI workflow and improve test coverage ([fa972a8](https://github.com/rknightion/meraki-dashboard-ha/commit/fa972a85717343593660b4684de21ec14e921fb4))
* enhance configuration migration and validation ([adff896](https://github.com/rknightion/meraki-dashboard-ha/commit/adff896b308dfe8fc52d5bcd99da9652e25ae983))
* enhance development environment support ([c823bdd](https://github.com/rknightion/meraki-dashboard-ha/commit/c823bdd37597719dd13904dc78010070b1523849))
* fix ([6cc5804](https://github.com/rknightion/meraki-dashboard-ha/commit/6cc58040dadadfb3f1059b725633587105210c0b))
* fix ci ([56c146f](https://github.com/rknightion/meraki-dashboard-ha/commit/56c146f1a2a085c6f29a7ac35852f9fd8ac4e3f4))
* improve type safety and code quality ([fd2602e](https://github.com/rknightion/meraki-dashboard-ha/commit/fd2602ead2f3697132640ca06d530290c6bb52e4))
* **main:** release 0.10.0 ([f6f37c5](https://github.com/rknightion/meraki-dashboard-ha/commit/f6f37c571ad3c307392d7d693fd815280cc86d0a))
* **main:** release 0.10.0 ([37326c7](https://github.com/rknightion/meraki-dashboard-ha/commit/37326c7143ef0c49af191105fe32f40132ad0d36))
* **main:** release 0.11.0 ([cdaa0fb](https://github.com/rknightion/meraki-dashboard-ha/commit/cdaa0fb3312963c2dfcd9fab024a7092a4a3bf02))
* **main:** release 0.11.0 ([d6f0f11](https://github.com/rknightion/meraki-dashboard-ha/commit/d6f0f11c389788454232a939e95769c373925052))
* **main:** release 0.12.0 ([#20](https://github.com/rknightion/meraki-dashboard-ha/issues/20)) ([3853329](https://github.com/rknightion/meraki-dashboard-ha/commit/3853329c804cc4e79ca8d6d643d34596d3ef9020))
* **main:** release 0.12.1 ([#21](https://github.com/rknightion/meraki-dashboard-ha/issues/21)) ([8b9311b](https://github.com/rknightion/meraki-dashboard-ha/commit/8b9311bb2cb2b41c408632e286a41c9a3792eda9))
* **main:** release 0.12.2 ([#22](https://github.com/rknightion/meraki-dashboard-ha/issues/22)) ([27db1a0](https://github.com/rknightion/meraki-dashboard-ha/commit/27db1a0dcff9a6e4e45cd1b6de644aa8c2cc8645))
* **main:** release 0.12.3 ([#23](https://github.com/rknightion/meraki-dashboard-ha/issues/23)) ([29bf0eb](https://github.com/rknightion/meraki-dashboard-ha/commit/29bf0eb7a605f78d8dae9279d935f156cdcbe8bf))
* **main:** release 0.13.0 ([#24](https://github.com/rknightion/meraki-dashboard-ha/issues/24)) ([03ba4a1](https://github.com/rknightion/meraki-dashboard-ha/commit/03ba4a1295ee74d466456be0fb66f2c172c1263a))
* **main:** release 0.4.0 ([e50aaa5](https://github.com/rknightion/meraki-dashboard-ha/commit/e50aaa50ad057cd1b03a4e0786236f7ae33005b7))
* **main:** release 0.4.0 ([2d6ffd6](https://github.com/rknightion/meraki-dashboard-ha/commit/2d6ffd660e255c768d4ed9f76f0c0f86bb6891d3))
* **main:** release 0.5.0 ([e2ffbbb](https://github.com/rknightion/meraki-dashboard-ha/commit/e2ffbbbe4e13ed644922ee4422b5fa128c008543))
* **main:** release 0.5.0 ([ca1e073](https://github.com/rknightion/meraki-dashboard-ha/commit/ca1e07329cc8ad609fb0d5fd76e17c04c6fcf336))
* **main:** release 0.6.0 ([21d3617](https://github.com/rknightion/meraki-dashboard-ha/commit/21d361704e10832c68d5ee18d655076951542a77))
* **main:** release 0.6.0 ([8174d3a](https://github.com/rknightion/meraki-dashboard-ha/commit/8174d3ab5caa41fc05f23978e6e5c6807b5fa8a0))
* **main:** release 0.7.0 ([72b250d](https://github.com/rknightion/meraki-dashboard-ha/commit/72b250d34e2f6735cd1ba7c276467a6fce82dd5d))
* **main:** release 0.7.0 ([9d8f445](https://github.com/rknightion/meraki-dashboard-ha/commit/9d8f4451d360481c74dc474b987bc7b7773ef4d9))
* **main:** release 0.8.0 ([27ba9f1](https://github.com/rknightion/meraki-dashboard-ha/commit/27ba9f106763dd1aebfd780078e0528dfcac8e0e))
* **main:** release 0.8.0 ([50f8ade](https://github.com/rknightion/meraki-dashboard-ha/commit/50f8ade23d42bb8c7e136cefe95fd52ca8199aa7))
* **main:** release 0.9.0 ([618490a](https://github.com/rknightion/meraki-dashboard-ha/commit/618490a6e0dc30b0d1e88c597477cac7ebc57b83))
* **main:** release 0.9.0 ([12c7b98](https://github.com/rknightion/meraki-dashboard-ha/commit/12c7b9838650f4428393d33ea08a962579ab8e3c))
* **main:** release 0.9.1 ([cc5b4c3](https://github.com/rknightion/meraki-dashboard-ha/commit/cc5b4c3a57805ca73df79fee853ee31fa7e1f92e))
* **main:** release 0.9.1 ([b729224](https://github.com/rknightion/meraki-dashboard-ha/commit/b7292242ca23b1046931949f69fe71a067a9692f))
* **main:** release 0.9.2 ([789a640](https://github.com/rknightion/meraki-dashboard-ha/commit/789a64043cd07f05cca427febd62c5679501f722))
* **main:** release 0.9.2 ([391c531](https://github.com/rknightion/meraki-dashboard-ha/commit/391c531e4cfa648a6ca67abf2cfbdd81d06850f8))
* **main:** release 0.9.3 ([c5c22f9](https://github.com/rknightion/meraki-dashboard-ha/commit/c5c22f9eaab91962f4a52599c8c236769b131555))
* **main:** release 0.9.3 ([abc516a](https://github.com/rknightion/meraki-dashboard-ha/commit/abc516aaddb712dd0da6a3ca0a6a390d6d543631))
* **main:** release 0.9.4 ([7d1872c](https://github.com/rknightion/meraki-dashboard-ha/commit/7d1872ca13c03382cc2edfdebdc8457a9b7a6309))
* **main:** release 0.9.4 ([bd1f6ac](https://github.com/rknightion/meraki-dashboard-ha/commit/bd1f6acbe07d04a2f84c664883d51f3a9efa0f62))
* **main:** release meraki-dashboard-ha 0.13.0 ([#25](https://github.com/rknightion/meraki-dashboard-ha/issues/25)) ([37725cc](https://github.com/rknightion/meraki-dashboard-ha/commit/37725cc38b4b1282dee4f91ac9cc37a1ae3cceaa))
* **main:** release meraki-dashboard-ha 0.14.0 ([#26](https://github.com/rknightion/meraki-dashboard-ha/issues/26)) ([ede09e3](https://github.com/rknightion/meraki-dashboard-ha/commit/ede09e3040ebc310f539605c4ea3714a70caa891))
* **main:** release meraki-dashboard-ha 0.15.0 ([#27](https://github.com/rknightion/meraki-dashboard-ha/issues/27)) ([ecebf6e](https://github.com/rknightion/meraki-dashboard-ha/commit/ecebf6e2e8761c1d9a8de77f1151596f42d03b47))
* **main:** release meraki-dashboard-ha 0.16.0 ([#28](https://github.com/rknightion/meraki-dashboard-ha/issues/28)) ([a76a6e6](https://github.com/rknightion/meraki-dashboard-ha/commit/a76a6e6c319684d4b194b3467ef48d63825c16a4))
* **main:** release meraki-dashboard-ha 0.17.0 ([#29](https://github.com/rknightion/meraki-dashboard-ha/issues/29)) ([97b3110](https://github.com/rknightion/meraki-dashboard-ha/commit/97b3110f338949d08b28f8df45974a5a8f091837))
* **main:** release meraki-dashboard-ha 0.18.0 ([#30](https://github.com/rknightion/meraki-dashboard-ha/issues/30)) ([560552b](https://github.com/rknightion/meraki-dashboard-ha/commit/560552b4af68300d65f1fa4cae6e6097aeea5cd1))
* **main:** release meraki-dashboard-ha 0.19.0 ([#31](https://github.com/rknightion/meraki-dashboard-ha/issues/31)) ([c59a365](https://github.com/rknightion/meraki-dashboard-ha/commit/c59a3657e16b57802bcac193342b0749e2d5f364))
* **main:** release meraki-dashboard-ha 0.20.0 ([#32](https://github.com/rknightion/meraki-dashboard-ha/issues/32)) ([47fc9c3](https://github.com/rknightion/meraki-dashboard-ha/commit/47fc9c322712f55ded9e5a31a9f43e3541a5f9e3))
* **main:** release meraki-dashboard-ha 0.21.0 ([#33](https://github.com/rknightion/meraki-dashboard-ha/issues/33)) ([8085e4c](https://github.com/rknightion/meraki-dashboard-ha/commit/8085e4c505ab1fac0db9b5c4cd4184a7f0119afe))
* **main:** release meraki-dashboard-ha 0.22.0 ([71c6b58](https://github.com/rknightion/meraki-dashboard-ha/commit/71c6b589e8ab451094e5bfdeecf2b9b565532e4c))
* **main:** release meraki-dashboard-ha 0.22.0 ([e545a60](https://github.com/rknightion/meraki-dashboard-ha/commit/e545a605cc6ebe1ebfa22f0a5d165ca5ab0ad1ee))
* **main:** release meraki-dashboard-ha 0.23.0 ([#35](https://github.com/rknightion/meraki-dashboard-ha/issues/35)) ([615dc8e](https://github.com/rknightion/meraki-dashboard-ha/commit/615dc8e3e58b82caf7dc040192e588bbaefe0b47))
* Refactors Meraki integration for improved type safety ([2a63ce0](https://github.com/rknightion/meraki-dashboard-ha/commit/2a63ce06e0f2787ed58eb84d34bfc1c86626b301)), closes [#123](https://github.com/rknightion/meraki-dashboard-ha/issues/123)
* reintroduce comprehensive test suite and CI workflow ([648714d](https://github.com/rknightion/meraki-dashboard-ha/commit/648714db4a1f53e3e27e69a456386b848e709624))
* release 0.31.0 ([b07c507](https://github.com/rknightion/meraki-dashboard-ha/commit/b07c507ddd660d075c1dfeb59ee39a2ac766eee6))
* release 0.31.0 ([30d064b](https://github.com/rknightion/meraki-dashboard-ha/commit/30d064b1ff44f254ced834729b8f3d4f297b887b))
* **release:** remove pull request header from config ([5595d0c](https://github.com/rknightion/meraki-dashboard-ha/commit/5595d0cb3ba8252ffdba023f1c4c8262c9f6a35a))
* remove deprecated guidelines and rules files ([55db31b](https://github.com/rknightion/meraki-dashboard-ha/commit/55db31b2c3e2f8608c42f0fcd6750aa40aeef737))
* remove node_modules from search exclusion ([d837613](https://github.com/rknightion/meraki-dashboard-ha/commit/d8376131b3743d6df59b31f26df979037c31ef60))
* remove redundant pre-commit hooks ([1d92d86](https://github.com/rknightion/meraki-dashboard-ha/commit/1d92d8683f3edc4e32f70bfe356c07865b598cf3))
* replace custom release workflow with release-please ([e40a2b9](https://github.com/rknightion/meraki-dashboard-ha/commit/e40a2b94a3f5fc51639251813a22e3fa1562dbff))
* replace custom release workflow with release-please ([9c2e808](https://github.com/rknightion/meraki-dashboard-ha/commit/9c2e808be48acb24802eaeeeefacad15f8a15f3f))
* simplify workflow permissions ([f6a5551](https://github.com/rknightion/meraki-dashboard-ha/commit/f6a5551c9ec4204de8ca2e72f3ec326c85e99f91))
* update gitignore to track VS Code defaults while ignoring user settings ([4b02b62](https://github.com/rknightion/meraki-dashboard-ha/commit/4b02b62b1bae7805027422fc3e6585ba621b58f7))
* update permissions in workflows ([862cfee](https://github.com/rknightion/meraki-dashboard-ha/commit/862cfeea570bc0d641677b0b63884ad1ca8be2a3))
* update project dependencies to latest versions ([e19a9e1](https://github.com/rknightion/meraki-dashboard-ha/commit/e19a9e15bf09ac4af7a6e62eafb0b5d21e3fc0b1))
* update project name and domain pattern ([5a69c0a](https://github.com/rknightion/meraki-dashboard-ha/commit/5a69c0a535f366a64c882ab1ec347f37fe7b4c1d))
* update release-please configuration ([bbc212c](https://github.com/rknightion/meraki-dashboard-ha/commit/bbc212c19e06324213009597c9b1044aecfdad50))
* update ruff pre-commit hook to v0.14.4 ([ac98af7](https://github.com/rknightion/meraki-dashboard-ha/commit/ac98af7b8fde5ebb9068785ccfdab9ba8f344523))
* update ruff version and enhance config flow options ([2e0d1f1](https://github.com/rknightion/meraki-dashboard-ha/commit/2e0d1f15a1b5d148686b2950f69b2bf779024e55))
* update version to 0.23.5 and sync docs changelog ([d4047d7](https://github.com/rknightion/meraki-dashboard-ha/commit/d4047d7533bb09606428588e7aaca46ca0f26276))
* update version to 0.23.6 and sync docs changelog ([8f0415a](https://github.com/rknightion/meraki-dashboard-ha/commit/8f0415a014553ce233546a5b7e773d582b8f9e17))
* update version to 0.23.7 and sync docs changelog ([0fc234f](https://github.com/rknightion/meraki-dashboard-ha/commit/0fc234fa7e86d04db32192bd6706dc6677b95ee0))
* update version to 0.24.0 and sync docs changelog ([10b2b71](https://github.com/rknightion/meraki-dashboard-ha/commit/10b2b7131db1974b7af3581f33af6212376b6662))
* update version to 0.24.1 and sync docs changelog ([1b504d2](https://github.com/rknightion/meraki-dashboard-ha/commit/1b504d2b1bb52749d4c89d729f52237bb6ec37e3))
* update version to 0.24.10 and sync changelog ([a466460](https://github.com/rknightion/meraki-dashboard-ha/commit/a4664605c026ef94a91e475e3ae0b6d220059242))
* update version to 0.24.11 and sync changelog ([080f98f](https://github.com/rknightion/meraki-dashboard-ha/commit/080f98f0c762516b4b78afc4ed8dad38bb3db260))
* update version to 0.24.12 and sync changelog ([904f854](https://github.com/rknightion/meraki-dashboard-ha/commit/904f8542c16d3a96fb73f81b501c681a8971af3d))
* update version to 0.24.13 and sync changelog ([23b0318](https://github.com/rknightion/meraki-dashboard-ha/commit/23b0318ca1b5c74e8770e4ee73f697fdc8307a2d))
* update version to 0.24.14 and sync changelog ([d4d179e](https://github.com/rknightion/meraki-dashboard-ha/commit/d4d179e48c30dd33fd5d37b8226a5926bfa66094))
* update version to 0.24.15 and sync changelog ([bc3544c](https://github.com/rknightion/meraki-dashboard-ha/commit/bc3544c408e673253ba9c4b89a1f5284e2693e2c))
* update version to 0.24.16 and sync changelog ([bc80ee1](https://github.com/rknightion/meraki-dashboard-ha/commit/bc80ee17f773faf11c32383d2dbe596a56a37190))
* update version to 0.24.17 and sync changelog ([915838c](https://github.com/rknightion/meraki-dashboard-ha/commit/915838cb7e6b9c78e2e9c801fe7e0718038e328d))
* update version to 0.24.18 and sync changelog ([1c8fe8e](https://github.com/rknightion/meraki-dashboard-ha/commit/1c8fe8eeef8f93a47eb9505960e435c28cc17b16))
* update version to 0.24.19 and sync changelog ([8fb9eeb](https://github.com/rknightion/meraki-dashboard-ha/commit/8fb9eeb61db8d0e2fd490c31634dc500a4875af6))
* update version to 0.24.2 and sync docs changelog ([e513953](https://github.com/rknightion/meraki-dashboard-ha/commit/e5139537079f95b5906fa63df8c40a2c8cf6d24d))
* update version to 0.24.20 and sync changelog ([aeed62a](https://github.com/rknightion/meraki-dashboard-ha/commit/aeed62aa697913c30a33aaaeeb308c43fd5e5428))
* update version to 0.24.21 and sync changelog ([86f0ca8](https://github.com/rknightion/meraki-dashboard-ha/commit/86f0ca850b038c3534b297699b7281077bb1795d))
* update version to 0.24.22 and sync changelog ([8a27a55](https://github.com/rknightion/meraki-dashboard-ha/commit/8a27a55608aeb276a301542e610a6cb9901603c2))
* update version to 0.24.23 and sync changelog ([c717106](https://github.com/rknightion/meraki-dashboard-ha/commit/c7171062cac50dea54a6d8556f4f714a191f71df))
* update version to 0.24.24 and sync changelog ([e4d5ac4](https://github.com/rknightion/meraki-dashboard-ha/commit/e4d5ac4a8c993aa56f5886391f5e35f35da19252))
* update version to 0.24.28 and sync changelog ([83aebf4](https://github.com/rknightion/meraki-dashboard-ha/commit/83aebf4bace3ef6ad6779f89a7225839425ace2f))
* update version to 0.24.29 and sync changelog ([354cc77](https://github.com/rknightion/meraki-dashboard-ha/commit/354cc770c51cc856bc110018fbe95f8ef9e7bf26))
* update version to 0.24.3 and sync docs changelog ([d97b3a0](https://github.com/rknightion/meraki-dashboard-ha/commit/d97b3a008c7d72df731acd1613b943363e245f23))
* update version to 0.24.30 and sync changelog ([0a43c48](https://github.com/rknightion/meraki-dashboard-ha/commit/0a43c486c2283e53f91b2b175be2740929a580a7))
* update version to 0.24.4 and sync docs changelog ([859fd9e](https://github.com/rknightion/meraki-dashboard-ha/commit/859fd9ef234846f8ce803f3beead6b47448e5f8e))
* update version to 0.24.6 and sync changelog ([04bd1a2](https://github.com/rknightion/meraki-dashboard-ha/commit/04bd1a27d1918d4f2ef6acae51beba380bc4a6fe))
* update version to 0.24.8 and sync changelog ([0ee73e4](https://github.com/rknightion/meraki-dashboard-ha/commit/0ee73e4d302500e1aec278d5c22491b98663c591))
* update version to 0.24.9 and sync changelog ([8a46870](https://github.com/rknightion/meraki-dashboard-ha/commit/8a468704b6a397a6f262e8ba6fd6f482104e3931))
* update version to 0.25.0 and sync changelog ([b648ec1](https://github.com/rknightion/meraki-dashboard-ha/commit/b648ec169b672e49b6a51439d06cfd30e36a7590))
* update version to 0.25.1 and sync changelog ([b81b39d](https://github.com/rknightion/meraki-dashboard-ha/commit/b81b39d8669e391aa654e5a514026a178974b301))
* update version to 0.25.4 and sync changelog ([567c1ee](https://github.com/rknightion/meraki-dashboard-ha/commit/567c1ee2645e3ca0f7d6111fbde262c3bfafeeeb))
* update version to 0.25.5 and sync changelog ([d91cd42](https://github.com/rknightion/meraki-dashboard-ha/commit/d91cd42729832920baf7dc872689863381744189))
* update version to 0.25.6 and sync changelog ([a1fadef](https://github.com/rknightion/meraki-dashboard-ha/commit/a1fadef8d479e56e2b1b3e0e8b0e419038388916))
* update version to 0.26.0 and sync changelog ([94aca6b](https://github.com/rknightion/meraki-dashboard-ha/commit/94aca6bf81ea81cb6495d6f3e8d936ec80d8f75f))
* update version to 0.27.0 and sync changelog ([ed06e06](https://github.com/rknightion/meraki-dashboard-ha/commit/ed06e067c085ee039f052dcaade06cb4bc41cd8e))
* update version to 0.27.1 and sync changelog ([ef1cb60](https://github.com/rknightion/meraki-dashboard-ha/commit/ef1cb60cbf10e562cb572fdcf22c3f9763f10f65))
* update version to 0.27.2 and sync changelog ([93ed58b](https://github.com/rknightion/meraki-dashboard-ha/commit/93ed58b2b70c2d9045c95adcfec2d92b0371c727))
* update version to 0.28.0 and sync changelog ([80ecd47](https://github.com/rknightion/meraki-dashboard-ha/commit/80ecd4716f730810dd8b61552fb4dde7ef3f1337))
* update version to 0.28.1 and sync changelog ([655a4de](https://github.com/rknightion/meraki-dashboard-ha/commit/655a4de08bf7a4956c0bf831614d32c480d417af))
* update version to 0.28.2 and sync changelog ([924f5c2](https://github.com/rknightion/meraki-dashboard-ha/commit/924f5c2db4d56ddc6de1e8a8171827f97ea5e51b))
* update version to 0.30.0 and sync changelog ([293344b](https://github.com/rknightion/meraki-dashboard-ha/commit/293344bde63e8202746696444605d929cdd20a3f))
* update zizmor hook to v1.10.0 ([418855d](https://github.com/rknightion/meraki-dashboard-ha/commit/418855d2e79712619082fa40d3f091a9d60c3245))
* Updates pre-commit hooks ([c880baa](https://github.com/rknightion/meraki-dashboard-ha/commit/c880baa113082d81ff5f18e64d334ca06d5cfa10))


### Code Refactoring

* **config_flow:** move domain to class level for registration ([5028305](https://github.com/rknightion/meraki-dashboard-ha/commit/50283056888e41f5f3d6238cff358220163201a0))
* **config:** improve options flow UI and add API key update capability ([61d8650](https://github.com/rknightion/meraki-dashboard-ha/commit/61d86504feea0242c1c280f4526bfa1478187f6c))
* enhance error handling and refactor energy sensor logic ([ea69143](https://github.com/rknightion/meraki-dashboard-ha/commit/ea691435f852b50fe165d7afb77aa9fa604ca586))
* enhance hub option processing and precision settings ([3a913da](https://github.com/rknightion/meraki-dashboard-ha/commit/3a913da3e3dff384b4906449b233781e0b71f304)), closes [#123](https://github.com/rknightion/meraki-dashboard-ha/issues/123)
* enhance Meraki dashboard sensor logic and structure ([919c3c3](https://github.com/rknightion/meraki-dashboard-ha/commit/919c3c3afd92d5fa746edb7a674d5ba7145ed874))
* enhance styles and update links ([b810d9f](https://github.com/rknightion/meraki-dashboard-ha/commit/b810d9f611e36e0700b86172d09ac90e4df3c1bf))
* migrate MT refresh service from per-device to batch API ([747f1dc](https://github.com/rknightion/meraki-dashboard-ha/commit/747f1dc4f8431f51d4fcf3239286a2ec064f61e7))
* modernize development script to use uv and improve Home Assistant setup ([e79ae2b](https://github.com/rknightion/meraki-dashboard-ha/commit/e79ae2b2340374c10c247237867a7edc8ee4902b))
* move MkDocs dependencies to dev requirements ([0167387](https://github.com/rknightion/meraki-dashboard-ha/commit/0167387a85e6326ed62fd81edc8bfc016c987e1b))
* remove obsolete PoE sensor and enhance data retrieval ([c6624a1](https://github.com/rknightion/meraki-dashboard-ha/commit/c6624a1cc31757b4b719436058d94f5f87ef92dc))
* remove problematic release-drafter in favor of generate-release-notes ([32b8d4d](https://github.com/rknightion/meraki-dashboard-ha/commit/32b8d4d09d90e45f6d07dd7c1e606ddd2f0c591e))
* remove unused port statistics collection for switch devices ([6a9976c](https://github.com/rknightion/meraki-dashboard-ha/commit/6a9976c0fda438fd26c718608720fa2a0391a696))
* remove unused translation strings ([ccd5ce9](https://github.com/rknightion/meraki-dashboard-ha/commit/ccd5ce9b200baf36eb16d98e20282861e3c901c4))
* replace direct API calls with organization hub cache for ethernet status ([c6e63c6](https://github.com/rknightion/meraki-dashboard-ha/commit/c6e63c6a12e3a5ec2a35170d6a640f9f650bd11a))
* **sensors:** change MT energy sensor from TOTAL to TOTAL_INCREASING ([27513de](https://github.com/rknightion/meraki-dashboard-ha/commit/27513de24263b474cb076349c9a58821dfbdb833))
* **sensor:** update MT refresh service to use official SDK method ([2564a0e](https://github.com/rknightion/meraki-dashboard-ha/commit/2564a0e4328caabd829fad1cb1f5fc4ac131f032))
* simplify statistics metadata handling ([e764f0c](https://github.com/rknightion/meraki-dashboard-ha/commit/e764f0cfa388c335755a578c2d661e9e99723c4b))
* split release workflows for asset management ([318a729](https://github.com/rknightion/meraki-dashboard-ha/commit/318a729db1908852b872b33c43ee4ac47c938f53))
* streamline changelog update script ([9274fad](https://github.com/rknightion/meraki-dashboard-ha/commit/9274fada1a09b206f76addb560f4bdc0e9ad4a43))
* streamline VS Code extensions and tasks configuration ([d5a89cd](https://github.com/rknightion/meraki-dashboard-ha/commit/d5a89cd0ebb0a90449998ae9004c4949988b494f))
* switch energy sensor to Wh measurement ([22a64f3](https://github.com/rknightion/meraki-dashboard-ha/commit/22a64f3ad6864672269dde38e685bc45e9fbc1a9))
* update bandit workflow and simplify MS/MR device implementations ([92403ab](https://github.com/rknightion/meraki-dashboard-ha/commit/92403ab8e6bfc66f4092b4038e592e0ffb213ade))
* update device identifier logic ([41742dd](https://github.com/rknightion/meraki-dashboard-ha/commit/41742dd276ed6af8f1c516f22dcf8a9d90230050))


### Build System

* add Home Assistant as development dependency ([4f1c016](https://github.com/rknightion/meraki-dashboard-ha/commit/4f1c016883e18b5beb93b98d324545e31d4ec1d5))

## [0.31.0](https://github.com/rknightion/meraki-dashboard-ha/compare/v0.30.0...v0.31.0) (2025-11-07)


### Features

* expand device type support in device selection flow ([231b5f6](https://github.com/rknightion/meraki-dashboard-ha/commit/231b5f685923d5b03dbe4cc0a790a618049ba8e7))


### Bug Fixes

* adjust minimum scan interval to 30 seconds for better responsiveness ([6ff4d0c](https://github.com/rknightion/meraki-dashboard-ha/commit/6ff4d0c41fbe8df0754efd1c332928f69a6bb032))
* correct water sensor data extraction and add memory usage metrics ([b5f90f8](https://github.com/rknightion/meraki-dashboard-ha/commit/b5f90f83cdbfce7ebb1b6ffcb98d52511622bc6a))
* improve reauth flow entry lookup mechanism ([f5a2353](https://github.com/rknightion/meraki-dashboard-ha/commit/f5a235349c3bb8c10b9ca9b008df2051ba4db3a9))


### Performance Improvements

* optimize caching strategy in network hub data retrieval ([2dbc5e4](https://github.com/rknightion/meraki-dashboard-ha/commit/2dbc5e46114013aca6cd227bd0be2d0311493f9c))


### Miscellaneous Chores

* add secrets baseline configuration for security scanning ([a1936f4](https://github.com/rknightion/meraki-dashboard-ha/commit/a1936f4d10a63b320eda3dd0619e1bd4b55e4ecc))
* **deps:** lock file maintenance ([9645394](https://github.com/rknightion/meraki-dashboard-ha/commit/9645394596fe51af2e52c60f692e7c5d4a63e44d))
* **deps:** lock file maintenance ([bde285b](https://github.com/rknightion/meraki-dashboard-ha/commit/bde285b628e0fe3b293bed45aea7542636135196))
* **deps:** update actions/upload-artifact action to v5 ([24a3fdd](https://github.com/rknightion/meraki-dashboard-ha/commit/24a3fdd7eb6b7e91e2128f1aeb65d3b323e45994))
* **deps:** update actions/upload-artifact action to v5 ([1b4c9eb](https://github.com/rknightion/meraki-dashboard-ha/commit/1b4c9eb5145c1c5eeffd22fc2a80b4efe752ec73))
* **deps:** update astral-sh/setup-uv action to v7.1.2 ([e0e79c3](https://github.com/rknightion/meraki-dashboard-ha/commit/e0e79c35632e99bb98fd7901841aa669dcb761c9))
* **deps:** update astral-sh/setup-uv action to v7.1.2 ([82a77a1](https://github.com/rknightion/meraki-dashboard-ha/commit/82a77a132619479ed8c2daffb96cb4c8decde4ee))
* **deps:** update dependency homeassistant-stubs to v2025.11.0 ([c8feb18](https://github.com/rknightion/meraki-dashboard-ha/commit/c8feb1829203312e602141a49e314ff059d0a662))
* **deps:** update dependency homeassistant-stubs to v2025.11.0 ([f4a5e03](https://github.com/rknightion/meraki-dashboard-ha/commit/f4a5e031bfd7d457c25371f5e3d054fcbbf35c65))
* **deps:** update github/codeql-action action to v4.31.2 ([#152](https://github.com/rknightion/meraki-dashboard-ha/issues/152)) ([694c7d8](https://github.com/rknightion/meraki-dashboard-ha/commit/694c7d808720df4f9f10624a2f045d510b9632ca))
* **deps:** update github/codeql-action digest to 0499de3 ([#151](https://github.com/rknightion/meraki-dashboard-ha/issues/151)) ([f93d596](https://github.com/rknightion/meraki-dashboard-ha/commit/f93d59609665fa9c8bfafc65e96dae40106a52bc))
* **deps:** update googleapis/release-please-action action to v4.4.0 ([#160](https://github.com/rknightion/meraki-dashboard-ha/issues/160)) ([d30e330](https://github.com/rknightion/meraki-dashboard-ha/commit/d30e330edad76387b41793f5f30668cf5ff503e8))
* **deps:** update home-assistant/actions digest to 8ca6e13 ([#155](https://github.com/rknightion/meraki-dashboard-ha/issues/155)) ([e263b81](https://github.com/rknightion/meraki-dashboard-ha/commit/e263b81dbce49571801a08bb8167f3056282b643))
* **deps:** update mcr.microsoft.com/devcontainers/python docker tag to v3.14 ([64be4d5](https://github.com/rknightion/meraki-dashboard-ha/commit/64be4d532f3935384cd1cd7066a340d467f01e17))
* **deps:** update mcr.microsoft.com/devcontainers/python docker tag to v3.14 ([a696e5b](https://github.com/rknightion/meraki-dashboard-ha/commit/a696e5bcfc9a2464dfa3a124d57fc9cb68fa8be1))
* **deps:** update step-security/harden-runner action to v2.13.2 ([1bf5877](https://github.com/rknightion/meraki-dashboard-ha/commit/1bf5877ec59df2c48f6f43b41a92cfb76c6f8376))
* **deps:** update step-security/harden-runner action to v2.13.2 ([f9f32aa](https://github.com/rknightion/meraki-dashboard-ha/commit/f9f32aa3044151fefd444f9cb4fda63a8c0f01f1))
* improve type safety and code quality ([fd2602e](https://github.com/rknightion/meraki-dashboard-ha/commit/fd2602ead2f3697132640ca06d530290c6bb52e4))
* **release:** remove pull request header from config ([5595d0c](https://github.com/rknightion/meraki-dashboard-ha/commit/5595d0cb3ba8252ffdba023f1c4c8262c9f6a35a))
* remove redundant pre-commit hooks ([1d92d86](https://github.com/rknightion/meraki-dashboard-ha/commit/1d92d8683f3edc4e32f70bfe356c07865b598cf3))
* replace custom release workflow with release-please ([e40a2b9](https://github.com/rknightion/meraki-dashboard-ha/commit/e40a2b94a3f5fc51639251813a22e3fa1562dbff))
* replace custom release workflow with release-please ([9c2e808](https://github.com/rknightion/meraki-dashboard-ha/commit/9c2e808be48acb24802eaeeeefacad15f8a15f3f))


### Code Refactoring

* remove unused port statistics collection for switch devices ([6a9976c](https://github.com/rknightion/meraki-dashboard-ha/commit/6a9976c0fda438fd26c718608720fa2a0391a696))

## [Unreleased]


## [0.30.0] - 2025-11-07


### 🚀 Features
- add organization-level ethernet status caching for wireless devices
- enhance user interface strings with detailed descriptions and MT sensor support
- implement configurable MT refresh service with interval support
- enhance config flow with MT refresh settings and improved UX
- add MT refresh service configuration and interval validation

### 🧰 Maintenance
747f1dc refactor: migrate MT refresh service from per-device to batch API
ac98af7 chore: update ruff pre-commit hook to v0.14.4
c6e63c6 refactor: replace direct API calls with organization hub cache for ethernet status

### 📚 Documentation
- restructure documentation with focused CLAUDE.md guidance

### ✅ Tests
- update transformer tests to reflect actual behavior
- fix wireless data transformer client count assertion
- add test fixtures and unit tests for wireless ethernet status functionality
- replace mock fixtures with real API response data
- add comprehensive test suite with fixtures and coverage improvements
- expand configuration schema tests with MT refresh validation
- add comprehensive MT refresh service test coverage

### 📋 Other Changes
- (i18n): add German, Spanish, and French translations


## [0.28.2] - 2025-10-18



### 🐛 Bug Fixes
- fox indoor air quality support and expand fallback capabilities

### 🧰 Maintenance
e19a9e1 chore: update project dependencies to latest versions
e79ae2b refactor: modernize development script to use uv and improve Home Assistant setup
4f1c016 build: add Home Assistant as development dependency
d5a89cd refactor: streamline VS Code extensions and tasks configuration
4b02b62 chore: update gitignore to track VS Code defaults while ignoring user settings

### 🚀 Dev Features
- enhance Home Assistant development configuration
- add VS Code workspace settings template for Home Assistant development
- add comprehensive VS Code debug configurations for Home Assistant development

### 📋 Other Changes
- Merge remote-tracking branch 'origin/main'


## [0.28.1] - 2025-10-18


### 🐛 Bug Fixes
- correct MT device model capabilities mapping

### 🧰 Maintenance
70293a4 chore(deps): update dependency homeassistant-stubs to v2025.10.3
121f936 chore(deps): update github/codeql-action digest to 16140ae (#145)
3860490 chore(deps): update github/codeql-action action to v4.30.9
c059a47 chore(deps): lock file maintenance (#142)
05914bc chore(deps): update astral-sh/setup-uv action to v7.1.0 (#141)
b9513cd chore(deps): update dependency homeassistant-stubs to v2025.10.2 (#140)
faa74cb chore(deps): update actions/dependency-review-action action to v4.8.1 (#139)
3bbd594 chore(deps): update github/codeql-action action to v4.30.8 (#138)
61ad7ac chore(deps): update github/codeql-action digest to f443b60 (#137)
3b0209d chore(deps): update github/codeql-action action to v4 (#136)
d538ae6 chore(deps): update astral-sh/setup-uv action to v7 (#135)
e9e1be4 chore(deps): update github/codeql-action action to v3.30.7 (#134)
7026902 chore(deps): update github/codeql-action digest to a8d1ac4 (#133)
c438dc3 chore(deps): update home-assistant/actions digest to e5c9826 (#131)
030331e chore(deps): lock file maintenance (#130)
e1b8b89 chore(deps): update dependency homeassistant-stubs to v2025.10.1 (#126)
04cc8b8 chore(deps): update actions/stale action to v10.1.0 (#129)
fdb636d chore(deps): update github/codeql-action action to v3.30.6 (#128)
22aa593 chore(deps): update github/codeql-action digest to 64d10c1 (#127)
09f3d01 chore(deps): update peter-evans/repository-dispatch action to v4 (#125)
4d52988 chore(deps): update ossf/scorecard-action action to v2.4.3 (#124)
35f2ca0 chore(deps): update astral-sh/setup-uv action to v6.8.0 (#123)
a1e82cb chore(deps): lock file maintenance (#122)
53816de chore(deps): update actions/dependency-review-action action to v4.8.0 (#121)
d902fc0 chore(deps): update github/codeql-action action to v3.30.5 (#120)
abd45c0 chore(deps): update github/codeql-action digest to 3599b3b (#119)
07ed54c chore(deps): update github/codeql-action action to v3.30.4 (#118)
7a64d5b chore(deps): update github/codeql-action digest to 303c0ae (#117)
476a173 chore(deps): lock file maintenance (#116)
ed6db0d chore(deps): update dependency homeassistant-stubs to v2025.9.4 (#115)
a6b5e06 chore(deps): update zizmorcore/zizmor-action action to v0.2.0 (#114)
ed52957 chore(deps): lock file maintenance (#113)
2a310b3 chore(deps): update dependency homeassistant-stubs to v2025.9.3 (#111)
95e3f17 chore(deps): update astral-sh/setup-uv action to v6.7.0 (#112)
9ac1dae chore(deps): update home-assistant/actions digest to 342664e (#110)
3dc4602 chore(deps): update github/codeql-action action to v3.30.3 (#109)
151b383 chore(deps): update github/codeql-action digest to 192325c (#108)
296e4e0 chore(deps): update step-security/harden-runner action to v2.13.1 (#107)
ca9576b chore(deps): update github/codeql-action action to v3.30.2 (#106)
89eabd3 chore(deps): update github/codeql-action digest to d3678e2 (#105)
cfc04a5 chore(deps): lock file maintenance (#104)
97e549a chore(deps): update actions/stale action to v10 (#103)
cb8422c chore(deps): update actions/setup-python action to v6 (#102)
2353fd6 chore(deps): update github/codeql-action action to v3.30.1 (#101)
cf3fe02 chore(deps): update dependency homeassistant-stubs to v2025.9.1 (#100)
3e7ec1a chore(deps): update codecov/codecov-action action to v5.5.1 (#99)
ea8cf9d chore(deps): update astral-sh/setup-uv action to v6.6.1 (#98)
217b5ad chore(deps): update github/codeql-action digest to f1f6e5f (#97)

### 📋 Other Changes
- Merge remote-tracking branch 'origin/renovate/homeassistant-stubs-2025.x'
- Merge pull request #146 from rknightion/renovate/github-codeql-action-4.x


## [0.28.0] - 2025-08-29


### 🚀 Features
- increase MR and MS device refresh intervals to 10 minutes (it's what they were previously and it reduces the chance of getting rate limited with the increased MT polling frequency)


## [0.27.2] - 2025-08-29


### 🐛 Bug Fixes
- increase minimum update interval from 7.5s to 30s


## [0.27.1] - 2025-08-29


### 🧰 Maintenance
2564a0e refactor(sensor): update MT refresh service to use official SDK method


## [0.27.0] - 2025-08-29


### 🚀 Features
- improve device-specific configuration UI
- implement fast refresh mode for MT15/MT40 devices which will force them to get much more realtime data (~15 second polling)

### 🧰 Maintenance
351a508 chore(deps): update actions/dependency-review-action action to v4.7.3 (#96)
87eb4d5 chore(deps): update actions/ai-inference action to v2.0.1 (#95)
e5d3f12 chore(deps): lock file maintenance (#94)
a920082 chore(deps): update github/codeql-action action to v3.29.11 (#81)
74f882e chore(deps): pin dependencies (#93)
4300718 chore(deps): update home-assistant/actions digest to 72e1db9 (#80)
2c39a24 chore(deps): bump astral-sh/setup-uv from 6.5.0 to 6.6.0
3e95716 chore(deps): bump mkdocs-material from 9.6.17 to 9.6.18
d35def3 chore(deps): bump homeassistant-stubs from 2025.8.2 to 2025.8.3
372d112 chore(deps): bump ruff from 0.12.9 to 0.12.10
7fcb027 chore(deps): bump codecov/codecov-action from 5.4.3 to 5.5.0
c0665b0 chore(deps): bump homeassistant-stubs from 2025.8.1 to 2025.8.2
ade020f chore(deps): bump actions/dependency-review-action from 4.7.1 to 4.7.2
26fb0e8 chore(deps): bump mkdocs-material from 9.6.16 to 9.6.17
57b1564 chore(deps): bump actions/ai-inference from 1.2.8 to 2.0.0
fc22186 chore(deps): bump zizmorcore/zizmor-action from 0.1.1 to 0.1.2
26072b6 chore(deps): update zizmorcore/zizmor-action action to v0.1.2
2b37db0 chore(deps): update github/codeql-action action to v3.29.9
3016abf chore(deps): bump actions/checkout from 4 to 5

### 📋 Other Changes
- set all-checks job
- disable dependabot
- update renovate config
- Merge pull request #92 from rknightion/dependabot/github_actions/astral-sh/setup-uv-6.6.0
- Merge pull request #91 from rknightion/dependabot/uv/mkdocs-material-9.6.18
- Merge pull request #90 from rknightion/dependabot/uv/homeassistant-stubs-2025.8.3
- Merge pull request #89 from rknightion/dependabot/uv/ruff-0.12.10
- Merge pull request #87 from rknightion/dependabot/github_actions/codecov/codecov-action-5.5.0
- Merge pull request #85 from rknightion/dependabot/uv/homeassistant-stubs-2025.8.2
- Merge pull request #83 from rknightion/dependabot/github_actions/actions/dependency-review-action-4.7.2
- Merge pull request #79 from rknightion/dependabot/uv/mkdocs-material-9.6.17
- Merge remote-tracking branch 'origin/dependabot/github_actions/actions/ai-inference-2.0.0'
- Merge remote-tracking branch 'origin/main'
- Merge remote-tracking branch 'origin/dependabot/github_actions/zizmorcore/zizmor-action-0.1.2'
- Merge remote-tracking branch 'origin/dependabot/github_actions/actions/checkout-5'
- Merge remote-tracking branch 'origin/renovate/github-codeql-action-3.x'
- Merge remote-tracking branch 'origin/renovate/zizmorcore-zizmor-action-0.x'


## [0.26.0] - 2025-08-14


### 🚀 Fixes
- FIx energy total sensors to avoid energy dashboard negative usage
- remove all-checks-pass job and update dependencies

### 🧰 Maintenance
87f66fb chore(deps): update development dependencies and format code
27513de refactor(sensors): change MT energy sensor from TOTAL to TOTAL_INCREASING
c9cb0ef chore(deps): bump astral-sh/setup-uv from 6.4.3 to 6.5.0
a46b9bc chore(deps): bump homeassistant-stubs from 2025.8.0 to 2025.8.1
df05769 chore(deps): update github/codeql-action action to v3.29.8
b604f13 chore(deps): bump actions/ai-inference from 1.2.7 to 1.2.8
60796d0 chore(deps): bump ruff from 0.12.7 to 0.12.8
2379bc2 chore(deps): bump homeassistant-stubs from 2025.7.3 to 2025.8.0
b8fcb12 chore(deps): bump actions/ai-inference from 1.2.4 to 1.2.7
d1e1791 chore(deps): bump pytest-homeassistant-custom-component
ee1930b chore(deps): bump actions/ai-inference from 1.2.3 to 1.2.4
55db31b chore: remove deprecated guidelines and rules files
ee22490 chore(deps): bump ruff from 0.12.5 to 0.12.7

### 📋 Other Changes
- Merge pull request #75 from rknightion/dependabot/github_actions/astral-sh/setup-uv-6.5.0
- Merge pull request #72 from rknightion/dependabot/uv/homeassistant-stubs-2025.8.1
- Merge pull request #58 from rknightion/renovate/github-codeql-action-3.x
- Merge pull request #67 from rknightion/dependabot/github_actions/actions/ai-inference-1.2.8
- Merge pull request #66 from rknightion/dependabot/uv/ruff-0.12.8
- Merge pull request #65 from rknightion/dependabot/uv/homeassistant-stubs-2025.8.0
- Merge pull request #64 from rknightion/dependabot/github_actions/actions/ai-inference-1.2.7
- Merge pull request #63 from rknightion/dependabot/uv/pytest-homeassistant-custom-component-0.13.266
- Merge pull request #62 from rknightion/dependabot/github_actions/actions/ai-inference-1.2.4
- fix robot
- add robots.txt
- Merge pull request #59 from rknightion/dependabot/uv/ruff-0.12.7


## [0.25.6] - 2025-07-30


### 🐛 Bug Fixes
- optimize energy calculation with data change detection


## [0.25.5] - 2025-07-30


### 🧰 Maintenance
ccd5ce9 refactor: remove unused translation strings
61d8650 refactor(config): improve options flow UI and add API key update capability
62191ac ci: add documentation sync workflow
5a69c0a chore: update project name and domain pattern
0167387 refactor: move MkDocs dependencies to dev requirements
90f7bdb chore: change license from MIT to Apache 2.0

### 📚 Documentation
- update mermaid diagram syntax in documentation
- fix documentation links and update Cloudflare domain

### ✅ Tests
- extend coverage for config migration

### 📋 Other Changes
- Merge remote-tracking branch 'origin/main'
- Update README.md
- docs updates
- remove 404
- build
- fix
- fix
- fix missing /
- fix site routing
- fix route
- fix wrangler proj name
- remove polyfill
- Merge pull request #57 from rknightion/codex/increase-test-coverage-for-custom-component
- Merge branch 'main' into codex/increase-test-coverage-for-custom-component
- Merge remote-tracking branch 'origin/main'


## [0.25.4] - 2025-07-27


### 🐛 Bug Fixes
- improve GitHub Actions authentication for workflows


## [0.25.1] - 2025-07-27


### 🧰 Maintenance
92403ab refactor: update bandit workflow and simplify MS/MR device implementations


## [0.25.0] - 2025-07-27


### 🚀 Features
- add device type filtering options

### 🧰 Maintenance
65696c8 ci: improve draft release cleanup in GitHub workflow
8c7051c ci: enhance GitHub workflows for release management
700d44d ci: remove redundant build job from update-version workflow


## [0.24.30] - 2025-07-27


### 🧰 Maintenance
fb1feff ci: remove GitHub Pages deployment from version update workflow

### 📋 Other Changes
- Merge remote-tracking branch 'origin/main'


## [0.24.29] - 2025-07-27


### 🚀 Features
- add new sensors for Meraki MR and MS devices


## [0.24.28] - 2025-07-27


### 🧰 Maintenance
334c7cc chore(deps): update dependency wrangler to v4

### 📚 Documentation
- add AGENTS.md with project guidelines and architecture

### 📋 Other Changes
- Merge remote-tracking branch 'origin/renovate/wrangler-4.x'
- Remove markdownlint and fix Lambda functions
- Auto stash before merge of "main" and "origin/main"
- Auto stash before merge of "main" and "origin/main"
- Merge remote-tracking branch 'origin/main'
- enhance: expand integration with comprehensive documentation and new device metrics


## [0.24.24] - 2025-07-27


### 🐛 Bug Fixes
- improve configuration migration process

### 📋 Other Changes
- Merge remote-tracking branch 'origin/main'


## [0.24.23] - 2025-07-27


### 🚀 Features
- add memory usage metrics for MR and MS devices
- Enhance device status information retrieval
- Adds Bluetooth clients sensor and related data handling
- enhance device monitoring and traffic handling
- improve graceful handling of missing sensor readings
- implement dynamic MT device capability discovery
- Add configurable tiered refresh intervals for data
- Introduces Meraki Dashboard integration with multi-device support
- Enable automatic application of API guidelines and code style rules

### 🐛 Bug Fixes
- release notes generation with reliable versioning
- Pin pytest-asyncio version
- Refactor and improve project structure and documentation
- update measurement units and improve event logging
- reduce scan and refresh intervals to 1 minute
- refactor sensor via_device identification
- update tests to match corrected MT device capabilities
- Enhance performance and consistency in Meraki integration

### 🧰 Maintenance
6cc5804 chore: fix
c6435a5 chore(deps): update dependency wdm to "~> 0.2.0"
1a07dfd chore(deps): update dependency http_parser.rb to "~> 0.8.0"
5866bd6 ci: Configures CodeQL advanced code scanning
c880baa chore: Updates pre-commit hooks
395d056 chore(deps): bump ossf/scorecard-action from 2.4.0 to 2.4.2
f12125c ci(deps): bump actions/first-interaction from 1 to 2
919c3c3 refactor: enhance Meraki dashboard sensor logic and structure
56c146f chore: fix ci
adff896 chore: enhance configuration migration and validation
2a63ce0 chore: Refactors Meraki integration for improved type safety
c6624a1 refactor: remove obsolete PoE sensor and enhance data retrieval
41742dd refactor: update device identifier logic

### 📋 Other Changes
- Merge pull request #52 from rknightion/renovate/wdm-0.x
- Merge pull request #51 from rknightion/renovate/http_parser.rb-0.x
- Create codeql.yml
- no codeql
- Merge pull request #55 from rknightion/dependabot/github_actions/ossf/scorecard-action-2.4.2
- Merge pull request #54 from step-security-bot/chore/GHA-270956-stepsecurity-remediation
- [StepSecurity] Apply security best practices
- Migrates from Poetry to uv for dependency management, resulting in faster and more efficient dependency resolution.
- Merge pull request #47 from rknightion/dependabot/pip/ruff-0.12.5
- Merge pull request #45 from rknightion/dependabot/github_actions/actions/first-interaction-2
- Merge pull request #44 from rknightion/dependabot/pip/mypy-1.17.0
- Merge pull request #42 from rknightion/dependabot/pip/bandit-1.8.6
- Create renovate.json
- Merge pull request #39 from rknightion/dependabot/pip/pip-2c7469b053
- Merge pull request #41 from fossabot/add-license-scan-badge
- deps(deps-dev): bump ruff from 0.12.1 to 0.12.5
- deps(deps-dev): bump mypy from 1.16.1 to 1.17.0
- deps(deps-dev): bump bandit from 1.8.5 to 1.8.6
- Add license scan report and status
- Refactors constants handling for Meraki integration
- Add advanced channel utilization metrics for MR devices
- Refactors sensor data handling and improves configuration intervals
- backup
- Enhances logging and coordination handling
- Refactors Meraki Dashboard integration with base classes and factories
- update refactor
- Adds new sensors for client data usage in organization hubs
- deps(deps): bump urllib3 from 1.26.20 to 2.5.0 in the pip group
- Refactors alert handling to use network-level summaries
- Enhance test workflow and improve device data handling
- Add enhanced error handling and testing improvements
- Improve device matching and event processing
- Add and update documentation for API optimization strategies
- update lockfile
- Refactors configuration handling and updates licensing model logic


## [0.24.22] - 2025-06-28

### 🧰 Maintenance
- update ruff version and enhance config flow options


## [0.24.21] - 2025-06-27

### 🐛 Bug Fixes
- pr labeller


## [0.24.20] - 2025-06-26

### 🧰 Maintenance
- switch energy sensor to Wh measurement


## [0.24.19] - 2025-06-26

### 🐛 Bug Fixes
- adjust version update and energy sensor logic


## [0.24.18] - 2025-06-26

### 🐛 Bug Fixes
- codecov


## [0.24.17] - 2025-06-26

### 🚀 Features
- enhance energy sensor precision and add reset logic
### 🐛 Bug Fixes
- convert energy state from kWh to Wh during restoration
### 🧰 Maintenance
- update zizmor hook to v1.10.0


## [0.24.16] - 2025-06-25

proper hacky


## [0.24.15] - 2025-06-25

### 🐛 Bug Fixes
- manual sleepz


## [0.24.14] - 2025-06-25

### 🐛 Bug Fixes
- ordering


## [0.24.13] - 2025-06-25

### 🐛 Bug Fixes
- gh pages maybe
- add some sleeps


## [0.24.12] - 2025-06-25

### 🚀 Features
- add daily Jekyll deployment schedule


## [0.24.11] - 2025-06-25

### 🚀 Features
- auto-run release notes generation on pushes to main
- enhance release note generation for direct commits
### 🐛 Bug Fixes
- handle existing tags in release note generation
### 🧰 Maintenance
- remove node_modules from search exclusion
- remove problematic release-drafter in favor of generate-release-notes


## [0.24.10] - 2025-06-25

* No changes


## [0.24.9] - 2025-06-25

* No changes


## [0.24.8] - 2025-06-25

* No changes


## [0.24.7] - 2025-06-25

**Full Changelog**: https://github.com/rknightion/meraki-dashboard-ha/compare/v0.24.6...v0.24.7


## [0.24.6] - 2025-06-25

* No changes


## [0.23.0] - 2025-06-22

### Fixed
- Enhanced release workflow and removed obsolete sensor


## [0.22.0] - 2025-06-22

### Fixed
- Enhanced release workflow and removed obsolete sensor

---

For releases prior to v0.22.0, see the [GitHub Releases page](https://github.com/rknightion/meraki-dashboard-ha/releases).

---

## Support

- Check the [FAQ](faq.md) or the [troubleshooting guide](troubleshooting.md).
- [Ask a question or report a bug on GitHub](https://github.com/rknightion/meraki-dashboard-ha/issues).

## Links

- [Download a release or read its notes](https://github.com/rknightion/meraki-dashboard-ha/releases).
