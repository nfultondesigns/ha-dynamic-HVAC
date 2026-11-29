"""Setup text for averaging several temperature sensors."""
import glob, json

D = "custom_components/dynamic_thermostat/translations/"

SENSORS = {
    "title": "Temperature sensors to average",
    "description": "Pick two or more temperature sensors. The thermostat uses their weighted average instead of a single sensor. You set how much each one counts on the next page.",
    "data": {"selected_temperature_sensors": "Temperature sensors"},
    "data_description": {
        "selected_temperature_sensors": "For example the bedrooms and the living room. A sensor that stops reporting is left out, and the others are averaged without it."
    },
}
WEIGHTS = {
    "title": "How much each sensor counts",
    "description": "Give each sensor a weight. A sensor with weight 2 counts twice as much as one with weight 1, and 0.5 counts half as much. Example: bedrooms 2, living room 1, kitchen 0.5.\n\n{sensors}",
}
ERRORS = {"pick_two_sensors": "Pick at least two temperature sensors to average."}
FEATURE = "Average several temperature sensors"
FEATURE_HELP = "Use a weighted average of several rooms' temperature sensors instead of one sensor, so the rooms that matter most count the most."


def copy(d):
    return json.loads(json.dumps(d))


for path in sorted(glob.glob(D + "*.json")):
    raw = open(path, encoding="utf-8").read()
    indent = len(raw.splitlines()[1]) - len(raw.splitlines()[1].lstrip())
    data = json.loads(raw)
    data["config"]["step"]["temperature_sensors"] = copy(SENSORS)
    data["config"]["step"]["temperature_weights"] = copy(WEIGHTS)
    data["options"]["step"]["temperature_sensors_options"] = copy(SENSORS)
    data["options"]["step"]["temperature_weights_options"] = copy(WEIGHTS)
    for section in ("config", "options"):
        data[section].setdefault("error", {}).update(ERRORS)
        features = data[section]["step"].get("features")
        if features is not None:
            features.setdefault("data", {})["configure_temperature_average"] = FEATURE
            features.setdefault("data_description", {})["configure_temperature_average"] = FEATURE_HELP
    open(path, "w", encoding="utf-8").write(json.dumps(data, ensure_ascii=False, indent=indent) + "\n")
