"""Setup text for control by set temperature (setpoint_switch)."""
import glob, json

D = "custom_components/dynamic_thermostat/translations/"

STEP = {
    "title": "On and off set temperatures",
    "description": "This thermostat decides when to heat or cool, then switches your device by changing its set temperature. Pick a set temperature that makes the device run, and one that makes it stop.",
    "data": {
        "heater_on_temp": "Heater on temperature",
        "heater_off_temp": "Heater off temperature",
        "cooler_on_temp": "AC on temperature",
        "cooler_off_temp": "AC off temperature",
    },
    "data_description": {
        "heater_on_temp": "Set temperature that makes the heater run. Pick one well above any room temperature, so it keeps heating until this thermostat turns it off. Example: 85°F.",
        "heater_off_temp": "Set temperature that makes the heater stop. Pick one well below the room temperature. Example: 65°F.",
        "cooler_on_temp": "Set temperature that makes the AC run. Pick one well below any room temperature. Example: 60°F.",
        "cooler_off_temp": "Set temperature that makes the AC stop. Pick one well above the room temperature. Example: 86°F.",
    },
}
ERRORS = {
    "setpoint_switch_shared_climate": "On/off by set temperature needs separate devices for heating and cooling. It doesn't work with a heat pump or with one thermostat used as both heater and AC.",
    "heater_on_not_above_off": "The heater on temperature must be higher than the heater off temperature.",
    "cooler_on_not_below_off": "The AC on temperature must be lower than the AC off temperature.",
}
OPTION = "On/off by set temperature (this thermostat decides)"
STYLE_HELP = "On/off: this thermostat decides when to run the device and switches it on and off. On/off by set temperature: this thermostat decides when to run the device and switches it by changing its set temperature (for example 85°F to heat, 65°F to stop); you pick both temperatures on the next page. Setpoint: the device stays on and regulates itself; this thermostat mirrors target, mode, presets and openings to it."

for path in sorted(glob.glob(D + "*.json")):
    raw = open(path, encoding="utf-8").read()
    indent = len(raw.splitlines()[1]) - len(raw.splitlines()[1].lstrip())
    data = json.loads(raw)
    english = path.endswith("/en.json")
    data["config"]["step"]["climate_setpoints"] = json.loads(json.dumps(STEP))
    data["options"]["step"]["climate_setpoints_options"] = json.loads(json.dumps(STEP))
    for section in ("config", "options"):
        data[section].setdefault("error", {}).update(ERRORS)
    data["selector"]["control_style"]["options"]["setpoint_switch"] = OPTION
    if english:
        data["config"]["step"]["climate_control"]["data_description"]["control_style"] = STYLE_HELP
        data["options"]["step"]["climate_control_options"]["data_description"]["control_style"] = STYLE_HELP
    open(path, "w", encoding="utf-8").write(json.dumps(data, ensure_ascii=False, indent=indent) + "\n")
