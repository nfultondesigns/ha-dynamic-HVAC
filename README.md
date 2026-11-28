# Dynamic Thermostat

Based on Dual Smart Thermostat, developed by [Miklos Szanyi (swingerman)](https://github.com/swingerman/ha-dual-smart-thermostat). Modified by [nfultondesigns](https://github.com/nfultondesigns).

![Release](https://img.shields.io/github/v/release/nfultondesigns/ha-dynamic-HVAC?style=for-the-badge)

[![Open your Home Assistant instance and add this repository in the Marketplace.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=nfultondesigns&repository=ha-dynamic-HVAC&category=integration)

This repository is a fork of [swingerman/ha-dual-smart-thermostat](https://github.com/swingerman/ha-dual-smart-thermostat), based on upstream commit [`21723a7`](https://github.com/swingerman/ha-dual-smart-thermostat/commit/21723a71fc87a3b4eb8fa7665f684e17f1891ab5) (upstream version v0.14.0). All credit for the original integration goes to its author. The original license files ([LICENSE](LICENSE) and [LICENSE.md](LICENSE.md)) are kept unchanged, and [NOTICE](NOTICE) lists what this fork changed.

The `dual_smart_thermostat` integration is an enhanced version of Home Assistant's generic thermostat. One climate entity can drive a heater, a cooler, a heat pump, a fan and a dehumidifier, with tolerances, minimum cycle times, open window and door handling, and presets.

## Works offline

The integration runs entirely inside Home Assistant. It has no Python package requirements, makes no network or cloud calls, and only depends on core Home Assistant components (climate, sensor, switch, template, binary_sensor and input helpers). It keeps working with no internet connection.

## Installation

This fork is not in the Marketplace catalog. Add it as a custom repository:

1. Take a backup of Home Assistant.
2. If the original Dual Smart Thermostat is installed, uninstall it in **Settings** > **Marketplace**. Do not delete your thermostats under **Devices**. This fork uses the same `dual_smart_thermostat` domain, so existing thermostats are picked up again after the restart. Do not install both at the same time.
3. Use the button at the top of this page, or open **Settings** > **Marketplace**, select **Add from link**, enter `nfultondesigns/ha-dynamic-HVAC` and choose **Integration**.
4. Install it and restart Home Assistant.

The Marketplace installs from this repository's GitHub releases, so a release must be published before it can be installed or updated.

## Changes in this fork

- Renamed to "Dynamic Thermostat" in the integration manifest and the Marketplace listing. The integration domain is still `dual_smart_thermostat`.
- Documentation, issue tracker and install links point at this repository.
- Version numbering restarts at v1.0.0 for this fork.

The thermostat code itself is unchanged from upstream commit `21723a7`.

## Documentation

Configuration and feature documentation is the upstream documentation: see the [original README](https://github.com/swingerman/ha-dual-smart-thermostat/blob/21723a71fc87a3b4eb8fa7665f684e17f1891ab5/README.md), plus the [docs](docs/) and [examples](examples/) folders in this repository.

## Issues

Report problems with this fork in [this repository's issues](https://github.com/nfultondesigns/ha-dynamic-HVAC/issues). Problems that also happen with the original integration can be reported [upstream](https://github.com/swingerman/ha-dual-smart-thermostat/issues).

## Support the original author

The original integration was written by Miklos Szanyi (swingerman) in his free time. If it is useful to you, consider supporting him:

[![Donate](https://img.shields.io/badge/Donate-PayPal-yellowgreen?style=for-the-badge&logo=paypal)](https://www.paypal.com/cgi-bin/webscr?cmd=_s-xclick&hosted_button_id=S6NC9BYVDDJMA&source=url)
[![coffee](https://www.buymeacoffee.com/assets/img/custom_images/black_img.png)](https://www.buymeacoffee.com/swingerman)

## License

Apache License 2.0, see [LICENSE](LICENSE). The original MIT notice is kept in [LICENSE.md](LICENSE.md).
