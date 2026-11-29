"""Version 1.2.0: changelog and README notes for the new features."""
import json

p = "custom_components/dynamic_thermostat/manifest.json"
m = json.load(open(p))
m["version"] = "v1.2.0"
open(p, "w").write(json.dumps(m, indent=2) + "\n")

p = "CHANGELOG.md"
s = open(p, encoding="utf-8").read()
entry = """## v1.2.0

- Heater and AC control by set temperature: for a thermostat-controlled heater or AC, Dynamic Thermostat decides when to run it and switches it by changing its set temperature (for example 85°F to heat and 65°F to stop). Pick "On/off by set temperature" in setup.
- Backup heater: a second heat source that turns on when the room falls a set number of degrees below the target, and off once the room reaches the target. On/off or by set temperature.
- Average several temperature sensors: the thermostat can use a weighted average of several rooms' sensors. Sensors that stop reporting are left out.
- Doors and windows: clearer setup with each sensor's name, delays of up to 2 hours, and labels for up to 20 sensors.

"""
s = s.replace("## v1.1.0", entry + "## v1.1.0", 1)
open(p, "w", encoding="utf-8").write(s)

p = "README.md"
s = open(p, encoding="utf-8").read()
section = """## What Dynamic Thermostat adds

- **Control by set temperature.** If your heater or AC is run by its own thermostat, pick "On/off by set temperature". Dynamic Thermostat decides when heat or cooling is needed from your room sensors, and switches the device by setting its thermostat to an "on" temperature (for example 85°F) or an "off" temperature (for example 65°F). The device stays in heat or cool mode.
- **Backup heater.** A second heat source that turns on when the room drops a set number of degrees below the target (for example 5°F) and off again once the room reaches the target. Useful when the main heat can't keep up or has failed. It can be a switch or a thermostat.
- **Several temperature sensors.** Pick two or more sensors and give each a weight; the thermostat uses their weighted average. A sensor with weight 2 counts twice as much as one with weight 1. The average shows up as its own sensor, `sensor.<name>_average_temperature`.
- **Doors and windows.** Each door or window sensor gets its own delay before the heat or AC turns off (for example 120 seconds for a door, 1800 seconds for a window) and its own delay before it comes back on.
- **Fahrenheit setup.** All setup examples and defaults are in °F when Home Assistant is set to °F.

"""
s = s.replace("## Table of contents", section + "## Table of contents", 1)
open(p, "w", encoding="utf-8").write(s)
