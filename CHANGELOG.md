# Changelog

## v1.0.0

First release of Dynamic Thermostat.

- Based on Dual Smart Thermostat v0.14.0 (upstream commit 21723a7) by Miklos Szanyi (swingerman).
- New integration domain `dynamic_thermostat`. It installs next to, not over, Dual Smart Thermostat, and thermostats from Dual Smart Thermostat need to be set up again.
- Uses the Home Assistant native temperature API, which removes the deprecation warnings that would stop working in Home Assistant 2027.11.
- Requires Home Assistant 2026.11.0 or newer.

The changelog of the original project is kept in [docs/upstream/CHANGELOG.md](docs/upstream/CHANGELOG.md).
