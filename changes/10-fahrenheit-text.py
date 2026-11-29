"""Setup text in Fahrenheit, and plain wording for floor heating."""
import glob, json, re

D = "custom_components/dynamic_thermostat/translations/"

# Per field: Celsius value in the text -> Fahrenheit value to show.
TOL = {"25": "72", "24.5": "71", "25.5": "73", "0.5": "1", "0.3": "0.5"}
MAPS = {
    "cold_tolerance": TOL,
    "hot_tolerance": TOL,
    "max_floor_temp": {"28": "82"},
    "min_floor_temp": {"5": "41"},
    "fan_hot_tolerance": {"25": "72", "1": "2", "0.5": "1", "26": "74", "26.5": "75"},
    "target_temp_step": {"0.5": "0.5", "1": "1"},
}
NUM = re.compile(r"(\d+(?:[.,]\d+)?)(\s?)°C")


def convert(key, text):
    if key == "auto_outside_delta_boost":
        return re.sub(r"8\s?°C\s?/\s?14\s?°F", "14°F", text)
    if key == "use_apparent_temp":
        return re.sub(r"27\s?°C\s?/\s?80\s?°F", "80°F", text)
    table = MAPS.get(key)
    if not table:
        return text

    def rep(m):
        raw = m.group(1)
        comma = "," in raw
        f = table.get(raw.replace(",", "."))
        if f is None:
            raise SystemExit(f"no Fahrenheit value for {raw}°C in {key}")
        if comma:
            f = f.replace(".", ",")
        return f + m.group(2) + "°F"

    return NUM.sub(rep, text)


def walk(node, key=None):
    if isinstance(node, dict):
        return {k: walk(v, k) for k, v in node.items()}
    if isinstance(node, str) and "°C" in node:
        return convert(key, node)
    return node


EN_FLOOR = {
    ("features", "data", "configure_floor_heating"): "Floor heating (only for heat built into the floor)",
    ("features", "data_description", "configure_floor_heating"): "Only for radiant heat built into the floor, with its own floor temperature sensor. Leave this off to skip it. When it's on, you can stop the heat before the floor gets hot enough to damage it, and keep the floor from getting too cold.",
    ("floor_config", "title"): "Floor heating (heat built into the floor)",
    ("floor_config", "description"): "Only needed if you have radiant heat built into the floor with a temperature sensor in the floor. Maximum floor temperature: heating stops when the floor reaches it, even if the room is still cold, so the flooring isn't damaged. Minimum floor temperature: heating comes on when the floor drops below it, even if the room is warm enough.",
    ("floor_options", "title"): "Floor heating (heat built into the floor)",
    ("floor_options", "description"): "Only needed if you have radiant heat built into the floor with a temperature sensor in the floor.",
}

for path in sorted(glob.glob(D + "*.json")):
    raw = open(path, encoding="utf-8").read()
    indent = len(raw.splitlines()[1]) - len(raw.splitlines()[1].lstrip())
    data = json.loads(raw)
    data = walk(data)
    if path.endswith("/en.json"):
        for section in ("config", "options"):
            steps = data[section]["step"]
            for keys, text in EN_FLOOR.items():
                node = steps.get(keys[0])
                if node is None:
                    continue
                for k in keys[1:-1]:
                    node = node.setdefault(k, {})
                if keys[-1] in node or len(keys) == 2:
                    node[keys[-1]] = text
    out = json.dumps(data, ensure_ascii=False, indent=indent) + "\n"
    leftover = [m for m in re.findall(r"[^\"]{0,40}°C", out)]
    if leftover:
        raise SystemExit(f"{path} still has Celsius text: {leftover[:3]}")
    open(path, "w", encoding="utf-8").write(out)
