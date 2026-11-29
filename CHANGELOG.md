# Changelog

## v1.2.0

- Heater and AC control by set temperature: for a thermostat-controlled heater or AC, Dynamic Thermostat decides when to run it and switches it by changing its set temperature (for example 85°F to heat and 65°F to stop). Pick "On/off by set temperature" in setup.
- Backup heater: a second heat source that turns on when the room falls a set number of degrees below the target, and off once the room reaches the target. On/off or by set temperature.
- Average several temperature sensors: the thermostat can use a weighted average of several rooms' sensors. Sensors that stop reporting are left out.
- Doors and windows: clearer setup with each sensor's name, delays of up to 2 hours, and labels for up to 20 sensors.

## v1.1.0

- Setup works in Fahrenheit: every example and default in the setup screens is shown in °F, and the default values filled in for °F users are real °F values (for example a 68°F target instead of 20).
- New Dynamic Thermostat icon, with a dark mode version.
- Clearer wording for the floor heating section, which is only for heat built into the floor and can be left off.

## v1.0.0

First release of Dynamic Thermostat.

- Based on Dual Smart Thermostat v0.14.0 (upstream commit 21723a7) by Miklos Szanyi (swingerman).
- New integration domain `dynamic_thermostat`. It installs next to, not over, Dual Smart Thermostat, and thermostats from Dual Smart Thermostat need to be set up again.
- Uses the Home Assistant native temperature API, which removes the deprecation warnings that would stop working in Home Assistant 2027.11.
- Requires Home Assistant 2026.11.0 or newer.

The changelog of the original project is kept in [docs/upstream/CHANGELOG.md](docs/upstream/CHANGELOG.md).
