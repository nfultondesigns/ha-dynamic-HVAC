"""Clearer setup text for doors and windows, for up to 20 of them."""
import glob, json

D = "custom_components/dynamic_thermostat/translations/"
COUNT = 20

TITLE = "Doors and windows: how long before the heat turns off"
DESCRIPTION = (
    "For each door or window, set how many seconds it must stay open before the "
    "heat (or AC) turns off, and how many seconds it must be closed again before "
    "it comes back on. 0 means right away. Examples: front door 120 (2 minutes), "
    "bedroom window 1800 (30 minutes).\n\n{selected_entities}"
)
SELECT_DESCRIPTION = (
    "Pick the door and window sensors that should pause heating or cooling. Each "
    "one gets its own delay on the next page. To treat several windows as one, "
    "make a group helper for them in Home Assistant and pick the group."
)


def labels():
    data, help_ = {}, {}
    for n in range(1, COUNT + 1):
        data[f"opening_{n}_label"] = f"Door/window {n}"
        data[f"opening_{n}_timeout_open"] = f"{n}: seconds open before turning off"
        data[f"opening_{n}_timeout_close"] = f"{n}: seconds closed before turning back on"
        help_[f"opening_{n}_timeout_open"] = (
            f"How long door/window {n} must stay open before the heat or AC turns off."
        )
        help_[f"opening_{n}_timeout_close"] = (
            f"How long door/window {n} must be closed again before the heat or AC comes back on."
        )
    return data, help_


for path in sorted(glob.glob(D + "*.json")):
    raw = open(path, encoding="utf-8").read()
    indent = len(raw.splitlines()[1]) - len(raw.splitlines()[1].lstrip())
    data = json.loads(raw)
    english = path.endswith("/en.json")
    new_data, new_help = labels()
    for section in ("config", "options"):
        step = data[section]["step"].get("openings_config")
        if step is None:
            continue
        fields = step.setdefault("data", {})
        helps = step.setdefault("data_description", {})
        for key, text in new_data.items():
            if english or key not in fields:
                fields[key] = text
        for key, text in new_help.items():
            if english or key not in helps:
                helps[key] = text
        if english:
            step["title"] = TITLE
            step["description"] = DESCRIPTION
    if english:
        data["config"]["step"]["openings_selection"]["description"] = SELECT_DESCRIPTION
    open(path, "w", encoding="utf-8").write(json.dumps(data, ensure_ascii=False, indent=indent) + "\n")
