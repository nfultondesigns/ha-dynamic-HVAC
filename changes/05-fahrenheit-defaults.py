"""Default values in the user's unit: Celsius defaults are converted for Fahrenheit."""
D = "custom_components/dynamic_thermostat/"


def edit(path, pairs):
    s = open(D + path, encoding="utf-8").read()
    for a, b in pairs:
        if s.count(a) != 1:
            raise SystemExit(f"{path}: expected one match for {a[:70]!r}, found {s.count(a)}")
        s = s.replace(a, b)
    open(D + path, "w", encoding="utf-8").write(s)


HELPERS = '''def _uses_fahrenheit(hass: HomeAssistant | None) -> bool:
    """Whether Home Assistant is set to Fahrenheit."""
    return (
        hass is not None
        and hass.config.units.temperature_unit == UnitOfTemperature.FAHRENHEIT
    )


def default_temperature(hass: HomeAssistant | None, celsius: float) -> float:
    """A default temperature, written in Celsius, in the user's unit.

    Fahrenheit defaults are rounded to whole degrees (20°C becomes 68°F).
    """
    if _uses_fahrenheit(hass):
        return float(round(celsius * 9 / 5 + 32))
    return celsius


def default_tolerance(hass: HomeAssistant | None, celsius_delta: float) -> float:
    """A default temperature difference, written in Celsius, in the user's unit.

    Fahrenheit defaults are rounded to the nearest half degree (0.3°C becomes
    0.5°F).
    """
    if _uses_fahrenheit(hass):
        return round(celsius_delta * 1.8 * 2) / 2
    return celsius_delta


'''
edit("schema_utils.py", [("def get_temperature_selector(", HELPERS + "def get_temperature_selector(")])

pairs = [
    ("from .schema_utils import (\n    get_boolean_selector,",
     "from .schema_utils import (\n    default_temperature,\n    default_tolerance,\n    get_boolean_selector,"),
    ("    cold_tol_value = defaults.get(CONF_COLD_TOLERANCE, DEFAULT_TOLERANCE)\n    hot_tol_value = defaults.get(CONF_HOT_TOLERANCE, DEFAULT_TOLERANCE)\n",
     "    cold_tol_value = defaults.get(CONF_COLD_TOLERANCE, default_tolerance(hass, DEFAULT_TOLERANCE))\n    hot_tol_value = defaults.get(CONF_HOT_TOLERANCE, default_tolerance(hass, DEFAULT_TOLERANCE))\n"),
    ("default=defaults.get(CONF_MAX_FLOOR_TEMP, 28)", "default=defaults.get(CONF_MAX_FLOOR_TEMP, default_temperature(hass, 28))"),
    ("default=defaults.get(CONF_MIN_FLOOR_TEMP, 5)", "default=defaults.get(CONF_MIN_FLOOR_TEMP, default_temperature(hass, 5))"),
    ("                    CONF_COMFORT_FLOOR_MAX_AIR_OVERSHOOT,\n                    DEFAULT_COMFORT_FLOOR_MAX_AIR_OVERSHOOT,\n",
     "                    CONF_COMFORT_FLOOR_MAX_AIR_OVERSHOOT,\n                    default_tolerance(hass, DEFAULT_COMFORT_FLOOR_MAX_AIR_OVERSHOOT),\n"),
    ("            default=defaults.get(CONF_COLD_TOLERANCE, DEFAULT_TOLERANCE),\n",
     "            default=defaults.get(CONF_COLD_TOLERANCE, default_tolerance(hass, DEFAULT_TOLERANCE)),\n"),
    ("            default=defaults.get(CONF_HOT_TOLERANCE, DEFAULT_TOLERANCE),\n",
     "            default=defaults.get(CONF_HOT_TOLERANCE, default_tolerance(hass, DEFAULT_TOLERANCE)),\n"),
    ("default=defaults.get(CONF_FAN_HOT_TOLERANCE, 0.5),", "default=defaults.get(CONF_FAN_HOT_TOLERANCE, default_tolerance(hass, 0.5)),"),
    ("vol.Optional(CONF_MIN_TEMP, default=7)", "vol.Optional(CONF_MIN_TEMP, default=default_temperature(hass, 7))"),
    ("vol.Optional(CONF_MAX_TEMP, default=35)", "vol.Optional(CONF_MAX_TEMP, default=default_temperature(hass, 35))"),
    ("vol.Optional(CONF_TARGET_TEMP, default=20)", "vol.Optional(CONF_TARGET_TEMP, default=default_temperature(hass, 20))"),
    ("vol.Optional(CONF_TARGET_TEMP_HIGH, default=26)", "vol.Optional(CONF_TARGET_TEMP_HIGH, default=default_temperature(hass, 26))"),
    ("vol.Optional(CONF_TARGET_TEMP_LOW, default=21)", "vol.Optional(CONF_TARGET_TEMP_LOW, default=default_temperature(hass, 21))"),
]
for key in ("CONF_COLD_TOLERANCE", "CONF_HOT_TOLERANCE", "CONF_HEAT_TOLERANCE", "CONF_COOL_TOLERANCE"):
    pairs.append((f"                {key}, default=DEFAULT_TOLERANCE\n",
                  f"                {key}, default=default_tolerance(hass, DEFAULT_TOLERANCE)\n"))
edit("schemas.py", pairs)
