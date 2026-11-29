"""Setup text for the backup heater."""
import glob, json

D = "custom_components/dynamic_thermostat/translations/"

DEVICE = {
    "title": "Backup heater",
    "description": "A second heat source for when the main heat can't keep up or has stopped working. It turns on when the room drops a set number of degrees below the target, and off again once the room reaches the target. It stays off while a door or window that pauses heating is open.",
    "data": {
        "backup_heater": "Backup heater",
        "backup_heater_delta": "Degrees below target to turn it on",
        "backup_heater_control": "How is the backup heater controlled?",
    },
    "data_description": {
        "backup_heater": "The switch, smart plug or thermostat that runs the backup heat. It must be a different device from your main heater.",
        "backup_heater_delta": "How far the room has to fall below the target before the backup heater comes on. Example: with a 70°F target and 5°F here, it comes on at 65°F.",
        "backup_heater_control": "On/off: the device is switched on and off. On/off by set temperature: for a thermostat, it is set to an on temperature to heat and an off temperature to stop; you pick both on the next page.",
    },
}
SETPOINTS = {
    "title": "Backup heater set temperatures",
    "description": "The set temperatures that make the backup heater's thermostat run and stop.",
    "data": {
        "backup_heater_on_temp": "Backup heater on temperature",
        "backup_heater_off_temp": "Backup heater off temperature",
    },
    "data_description": {
        "backup_heater_on_temp": "Set temperature that makes the backup heater run. Pick one well above any room temperature. Example: 85°F.",
        "backup_heater_off_temp": "Set temperature that makes the backup heater stop. Pick one well below the room temperature. Example: 65°F.",
    },
}
ERRORS = {
    "backup_heater_is_main_heater": "The backup heater must be a different device from the main heater.",
    "backup_setpoint_needs_climate": "On/off by set temperature only works with a thermostat (climate) device. Pick On/off for a switch or plug.",
}
FEATURE = "Backup heater"
FEATURE_HELP = "Add a second heat source that turns on when the room falls well below the target, for when the main heat can't keep up or has failed."
OPTIONS = {
    "on_off": "On/off",
    "setpoint_switch": "On/off by set temperature (thermostat)",
}


def copy(d):
    return json.loads(json.dumps(d))


for path in sorted(glob.glob(D + "*.json")):
    raw = open(path, encoding="utf-8").read()
    indent = len(raw.splitlines()[1]) - len(raw.splitlines()[1].lstrip())
    data = json.loads(raw)
    steps = data["config"]["step"]
    steps["backup_heater"] = copy(DEVICE)
    steps["backup_heater_setpoints"] = copy(SETPOINTS)
    opt = data["options"]["step"]
    opt["backup_heater_options"] = copy(DEVICE)
    opt["backup_heater_setpoints_options"] = copy(SETPOINTS)
    for section in ("config", "options"):
        data[section].setdefault("error", {}).update(ERRORS)
        features = data[section]["step"].get("features")
        if features is not None:
            features.setdefault("data", {})["configure_backup_heater"] = FEATURE
            features.setdefault("data_description", {})["configure_backup_heater"] = FEATURE_HELP
    data["selector"]["backup_heater_control"] = {"options": dict(OPTIONS)}
    open(path, "w", encoding="utf-8").write(json.dumps(data, ensure_ascii=False, indent=indent) + "\n")
