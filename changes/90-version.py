"""Version 1.1.0 and changelog entry."""
import json

p = "custom_components/dynamic_thermostat/manifest.json"
m = json.load(open(p))
m["version"] = "v1.1.0"
open(p, "w").write(json.dumps(m, indent=2) + "\n")

p = "CHANGELOG.md"
s = open(p, encoding="utf-8").read()
entry = """## v1.1.0

- Setup works in Fahrenheit: every example and default in the setup screens is shown in °F, and the default values filled in for °F users are real °F values (for example a 68°F target instead of 20).
- New Dynamic Thermostat icon, with a dark mode version.
- Clearer wording for the floor heating section, which is only for heat built into the floor and can be left off.

"""
s = s.replace("## v1.0.0", entry + "## v1.0.0", 1)
open(p, "w", encoding="utf-8").write(s)
