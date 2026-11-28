"""One-time rename of this repository to Dynamic Thermostat. Removes itself when done."""
import json, re, subprocess

def run(*a):
    subprocess.check_call(list(a))

REMOVE = [".claude", ".specify", "specs", "docs/superpowers", "docs/plans",
  ".copilot-instructions.md", "CLAUDE.md",
  "custom_components/dual_smart_thermostat/hvac_device/CLAUDE.md",
  ".github/prompts", ".github/DEPENDABOT_AUTO_MERGE.md", ".github/SECURITY_REMEDIATION.md",
  ".github/FUNDING.yml", "sonar-project.properties", "RELEASE_NOTES_v0.11.0.md",
  "pcap.py", "demo_translations.py", "demo_openings_translations.py",
  "__pycache__", "pytest.log", "test-results", "action", "manage"]
run("git", "rm", "-r", "-q", *REMOVE)
run("mkdir", "-p", "docs/upstream")
run("git", "mv", "CHANGELOG.md", "docs/upstream/CHANGELOG.md")
run("git", "mv", "custom_components/dual_smart_thermostat", "custom_components/dynamic_thermostat")
with open(".gitignore", "a") as f:
    f.write("pytest.log\ntest-results/\n")
files = subprocess.check_output(["git", "ls-files"]).decode().split("\n")
skip = {"LICENSE", "LICENSE.md", "NOTICE", "README.md", "docs/upstream/CHANGELOG.md", "tools/apply_rename.py", ".github/workflows/apply-rename.yml"}
reps = [("dual_smart_thermostat", "dynamic_thermostat"), ("DualSmartThermostat", "DynamicThermostat"),
  ("Dual Smart THermostat", "Dynamic Thermostat"), ("Dual Smart Thermostat", "Dynamic Thermostat"),
  ("Dual smart thermostat", "Dynamic thermostat"), ("dual smart thermostat", "dynamic thermostat"),
  ("DUAL_SMART_THERMOSTAT", "DYNAMIC_THERMOSTAT"), ("Dual Smart)", "Dynamic Thermostat)")]
for f in files:
    if not f or f in skip:
        continue
    try:
        s = open(f, encoding="utf-8").read()
    except Exception:
        continue
    out = []
    for line in s.splitlines(keepends=True):
        if "swingerman" not in line:
            for a, b in reps:
                line = line.replace(a, b)
            line = re.sub(r"(?<!ha-)dual-smart-thermostat", "dynamic-thermostat", line)
        out.append(line)
    n = "".join(out)
    if n != s:
        open(f, "w", encoding="utf-8").write(n)

# README: upstream documentation, renamed, with this project's header.
r = subprocess.check_output(["git", "show", "21723a71fc87a3b4eb8fa7665f684e17f1891ab5:README.md"]).decode()
head_end = r.index("## Table of contents")
head = """# Dynamic Thermostat

Dynamic Thermostat is a Home Assistant integration by [nfultondesigns](https://github.com/nfultondesigns). It is based on [Dual Smart Thermostat](https://github.com/swingerman/ha-dual-smart-thermostat), developed by Miklos Szanyi (swingerman), and keeps its license ([LICENSE](LICENSE), [LICENSE.md](LICENSE.md)). [NOTICE](NOTICE) lists what changed.

![Release](https://img.shields.io/github/v/release/nfultondesigns/ha-dynamic-HVAC?style=for-the-badge)

[![Open your Home Assistant instance and add this repository in the Marketplace.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=nfultondesigns&repository=ha-dynamic-HVAC&category=integration)

The `dynamic_thermostat` integration is an enhanced version of the generic thermostat implemented in Home Assistant. One climate entity can drive a heater, a cooler, a heat pump, a fan and a dehumidifier, with tolerances, minimum cycle times, open window and door handling, and presets.

It runs entirely inside Home Assistant: it has no Python package requirements, makes no network or cloud calls, and keeps working with no internet connection.

"""
body = r[head_end:]
a = body.index("## Installation\n"); b = body.index("## Heater Mode Example")
body = body[:a] + """## Installation

Dynamic Thermostat is not in the Marketplace catalog. Add it as a custom repository (Home Assistant 2026.11 or newer):

1. Open **Settings** > **Marketplace**, select **Add from link**, enter `nfultondesigns/ha-dynamic-HVAC` and choose **Integration**. Or use the button at the top of this page.
2. Install **Dynamic Thermostat** and restart Home Assistant.
3. Add a thermostat in **Settings** > **Devices & services** > **Add integration** > **Dynamic Thermostat**, or configure it in YAML with `platform: dynamic_thermostat`.

Dynamic Thermostat is a separate integration from Dual Smart Thermostat (domain `dynamic_thermostat`). Thermostats made with Dual Smart Thermostat are not carried over and need to be set up again.

The Marketplace installs from this repository's GitHub releases.

""" + body[b:]
a = body.index("### Donate\n"); b = body.index("### Development\n")
body = body[:a] + """### Credits

Dynamic Thermostat is based on Dual Smart Thermostat, written by Miklos Szanyi (swingerman). If it is useful to you, consider supporting the original author: [PayPal](https://www.paypal.com/cgi-bin/webscr?cmd=_s-xclick&hosted_button_id=S6NC9BYVDDJMA&source=url) or [Buy Me a Coffee](https://www.buymeacoffee.com/swingerman).

""" + body[b:]
body = body.replace("- **[GitHub Issues](https://github.com/swingerman/ha-dual-smart-thermostat/issues)** - Bug reports and feature requests", "- **[GitHub Issues](https://github.com/nfultondesigns/ha-dynamic-HVAC/issues)** - Bug reports and feature requests")
body = body.replace("- **[CLAUDE.md](CLAUDE.md)** - Architecture, development rules, and testing strategy\n", "")
rr = [("dual_smart_thermostat", "dynamic_thermostat"), ("DualSmartThermostat", "DynamicThermostat"), ("Dual Smart Thermostat", "Dynamic Thermostat"), ("Dual smart thermostat", "Dynamic thermostat"), ("dual smart thermostat", "dynamic thermostat")]
out = []
for line in body.splitlines(keepends=True):
    if "swingerman" not in line:
        for x, y in rr:
            line = line.replace(x, y)
    out.append(line)
body = "".join(out)
body = body.replace("  _default: Dual Smart_", "  _default: Dynamic Thermostat_")
body = body.replace("\U0001F4CB **[Development Guidelines](CLAUDE.md)** - Detailed coding standards, architecture overview, and contribution requirements.\n\n", "")
body = body.replace("5. ✅ Follow the patterns in [CLAUDE.md](CLAUDE.md)\n", "")
body = body.replace(" See [CLAUDE.md Configuration Flow Integration](CLAUDE.md#configuration-flow-integration) for detailed requirements.", "")
open("README.md", "w", encoding="utf-8").write(head + body)


def edit(path, pairs):
    t = open(path, encoding="utf-8").read()
    for a, b in pairs:
        if a not in t:
            raise SystemExit("missing text in " + path + ": " + a[:60])
        t = t.replace(a, b, 1)
    open(path, "w", encoding="utf-8").write(t)


CREDIT = "Dynamic Thermostat is based on [Dual Smart Thermostat](https://github.com/swingerman/ha-dual-smart-thermostat), developed by Miklos Szanyi (swingerman). Modified by nfultondesigns."

t = open(".github/RELEASE_TEMPLATE.md", encoding="utf-8").read()
t = t[:t.index("## Installation & Upgrade")] + """## Installation & Upgrade

Install or update it in **Settings** > **Marketplace** in Home Assistant. If you're upgrading from a previous version, please review the breaking changes section above.

[![Open your Home Assistant instance and add this repository in the Marketplace.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=nfultondesigns&repository=ha-dynamic-HVAC&category=integration)

---

## Credits

""" + CREDIT + "\n"
open(".github/RELEASE_TEMPLATE.md", "w", encoding="utf-8").write(t)

t = open(".github/release.yml", encoding="utf-8").read()
t = t[:t.index("  footer: |")] + "  footer: |\n    ## Credits\n\n    " + CREDIT + "\n"
open(".github/release.yml", "w", encoding="utf-8").write(t)

edit("README-DOCKER.md", [("- [Project CLAUDE.md](./CLAUDE.md) - Development guidelines\n", "")])
edit("examples/README.md", [("https://github.com/swingerman/ha-dual-smart-thermostat/issues) for support", "https://github.com/nfultondesigns/ha-dynamic-HVAC/issues) for support")])
edit("custom_components/dynamic_thermostat/climate.py", [
    ('"""Adds support for dynamic thermostat units."""\n', '"""Adds support for dynamic thermostat units."""\n\n# Dynamic Thermostat, modified by nfultondesigns\n# (https://github.com/nfultondesigns/ha-dynamic-HVAC). See NOTICE.\n# Based on Dual Smart Thermostat, developed by Miklos Szanyi (swingerman).\n'),
    ('"""Set up the smart dual thermostat platform."""', '"""Set up the dynamic thermostat platform."""'),
    ('"""Set up the smart dual thermostat platform. Returns the sensor_key."""', '"""Set up the dynamic thermostat platform. Returns the sensor_key."""'),
    ("self._attr_temperature_unit = unit", "self._attr_native_temperature_unit = unit"),
    ("def current_temperature(self) -> float | None:", "def native_current_temperature(self) -> float | None:"),
    ("def target_temperature(self) -> float | None:", "def native_target_temperature(self) -> float | None:"),
    ("def target_temperature_high(self) -> float | None:", "def native_target_temperature_high(self) -> float | None:"),
    ("def target_temperature_low(self) -> float | None:", "def native_target_temperature_low(self) -> float | None:"),
])
h = json.load(open("hacs.json"))
h["homeassistant"] = "2026.11.0"
open("hacs.json", "w").write(json.dumps(h, indent=2) + "\n")

open("NOTICE", "w", encoding="utf-8").write("""Dynamic Thermostat
https://github.com/nfultondesigns/ha-dynamic-HVAC
Modified by nfultondesigns.

Based on Dual Smart Thermostat, developed by Miklos Szanyi (swingerman):
https://github.com/swingerman/ha-dual-smart-thermostat
Copyright 2020 Miklos Szanyi. Licensed under the Apache License, Version 2.0
(see LICENSE), with the original MIT notice kept in LICENSE.md.

Dynamic Thermostat starts from upstream commit
21723a71fc87a3b4eb8fa7665f684e17f1891ab5 (upstream version v0.14.0).

Changes made by nfultondesigns:
- Renamed the integration to Dynamic Thermostat: domain dynamic_thermostat,
  folder custom_components/dynamic_thermostat, class DynamicThermostat, and all
  names in the code, translations, tests, examples and documentation.
- custom_components/dynamic_thermostat/climate.py: moved the climate entity to
  the Home Assistant native temperature API (native_current_temperature,
  native_target_temperature, native_target_temperature_high,
  native_target_temperature_low, _attr_native_temperature_unit).
- manifest.json and hacs.json: name, code owner, links, version, minimum
  Home Assistant version 2026.11.0.
- README.md, release notes templates and examples: credits and links for this
  repository.
- Removed the upstream project's development and AI assistant files (.claude,
  .specify, specs, docs/plans, docs/superpowers, CLAUDE.md files, Copilot
  instructions, Claude and Dependabot auto-merge workflows, SonarCloud setup,
  funding file, old HACS action and manage scripts, and stray debug files).
- Moved the upstream changelog to docs/upstream/CHANGELOG.md.
""")
open("CHANGELOG.md", "w", encoding="utf-8").write("""# Changelog

## v1.0.0

First release of Dynamic Thermostat.

- Based on Dual Smart Thermostat v0.14.0 (upstream commit 21723a7) by Miklos Szanyi (swingerman).
- New integration domain `dynamic_thermostat`. It installs next to, not over, Dual Smart Thermostat, and thermostats from Dual Smart Thermostat need to be set up again.
- Uses the Home Assistant native temperature API, which removes the deprecation warnings that would stop working in Home Assistant 2027.11.
- Requires Home Assistant 2026.11.0 or newer.

The changelog of the original project is kept in [docs/upstream/CHANGELOG.md](docs/upstream/CHANGELOG.md).
""")
run("git", "rm", "-q", "-f", "--cached", "tools/apply_rename.py")
run("rm", "-f", "tools/apply_rename.py")
run("git", "add", "-A")
