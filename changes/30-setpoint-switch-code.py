"""Control by set temperature (setpoint_switch): code and tests."""
import os, shutil

C = "custom_components/dynamic_thermostat/"
HERE = os.path.dirname(os.path.abspath(__file__))

shutil.copy(os.path.join(HERE, "new/hvac_device/setpoint_switch_port.py"), C + "hvac_device/setpoint_switch_port.py")
shutil.copy(os.path.join(HERE, "new/tests/test_setpoint_switch.py"), "tests/features/test_setpoint_switch.py")


def edit(path, pairs):
    s = open(path, encoding="utf-8").read()
    for a, b in pairs:
        if s.count(a) != 1:
            raise SystemExit(f"{path}: expected one match for {a[:70]!r}, found {s.count(a)}")
        s = s.replace(a, b)
    open(path, "w", encoding="utf-8").write(s)


edit(C + "const.py", [
    ('    ON_OFF = "on_off"\n    SETPOINT = "setpoint"\n',
     '    ON_OFF = "on_off"\n    SETPOINT = "setpoint"\n'
     '    # This thermostat decides when to run the device, and switches it on and off\n'
     '    # by changing its set temperature (an "on" and an "off" temperature).\n'
     '    SETPOINT_SWITCH = "setpoint_switch"\n'),
    ("DEFAULT_SETPOINT_OFFSET = 0.0  # per role: heater_/cooler_setpoint_offset\n",
     "DEFAULT_SETPOINT_OFFSET = 0.0  # per role: heater_/cooler_setpoint_offset\n"
     "\n"
     "# setpoint_switch: the temperatures that switch a climate device on and off.\n"
     'CONF_HEATER_ON_TEMP = "heater_on_temp"\n'
     'CONF_HEATER_OFF_TEMP = "heater_off_temp"\n'
     'CONF_COOLER_ON_TEMP = "cooler_on_temp"\n'
     'CONF_COOLER_OFF_TEMP = "cooler_off_temp"\n'
     "# Defaults in Celsius (85°F / 65°F for heat, 60°F / 86°F for cooling).\n"
     "DEFAULT_HEATER_ON_TEMP = 29.5\n"
     "DEFAULT_HEATER_OFF_TEMP = 18.5\n"
     "DEFAULT_COOLER_ON_TEMP = 15.5\n"
     "DEFAULT_COOLER_OFF_TEMP = 30.0\n"),
])

edit(C + "climate_roles.py", [
    ("    CONF_COOLER,\n    CONF_COOLER_SETPOINT_OFFSET,\n",
     "    CONF_COOLER,\n    CONF_COOLER_OFF_TEMP,\n    CONF_COOLER_ON_TEMP,\n    CONF_COOLER_SETPOINT_OFFSET,\n"),
    ("    CONF_HEATER,\n    CONF_HEATER_SETPOINT_OFFSET,\n",
     "    CONF_HEATER,\n    CONF_HEATER_OFF_TEMP,\n    CONF_HEATER_ON_TEMP,\n    CONF_HEATER_SETPOINT_OFFSET,\n"),
    ("    CONF_HEATER_SETPOINT_OFFSET,\n    CONF_COOLER_SETPOINT_OFFSET,\n)\n",
     "    CONF_HEATER_SETPOINT_OFFSET,\n    CONF_COOLER_SETPOINT_OFFSET,\n    CONF_HEATER_ON_TEMP,\n"
     "    CONF_HEATER_OFF_TEMP,\n    CONF_COOLER_ON_TEMP,\n    CONF_COOLER_OFF_TEMP,\n)\n"),
    ('def drop_inapplicable(config: Mapping[str, Any]) -> dict[str, Any]:\n'
     '    """A copy without the climate options that no longer apply to the roles."""\n'
     '    keep = climate_control_keys(config)\n',
     '''def setpoint_switch_keys(config: Mapping[str, Any]) -> list[str]:
    """The on and off temperatures that mean something for these roles.

    Only with control_style setpoint_switch: a climate heater (that heats) gets the
    heater pair, a climate cooler (or a climate heater used as the AC) the cooler
    pair.
    """
    if config.get(CONF_CONTROL_STYLE) != ControlStyle.SETPOINT_SWITCH:
        return []
    heater_is_climate = is_climate_entity(config.get(CONF_HEATER))
    ac_only = bool(config.get(CONF_AC_MODE)) and not config.get(CONF_COOLER)
    keys = []
    if heater_is_climate and not ac_only:
        keys += [CONF_HEATER_ON_TEMP, CONF_HEATER_OFF_TEMP]
    if is_climate_entity(config.get(CONF_COOLER)) or (heater_is_climate and ac_only):
        keys += [CONF_COOLER_ON_TEMP, CONF_COOLER_OFF_TEMP]
    return keys


def setpoint_switch_shared(config: Mapping[str, Any]) -> bool:
    """setpoint_switch needs one climate per role: not a heat pump, not shared.

    Heating and cooling through the same climate would fight over its one set
    temperature.
    """
    if config.get(CONF_CONTROL_STYLE) != ControlStyle.SETPOINT_SWITCH:
        return False
    heater = config.get(CONF_HEATER)
    if not is_climate_entity(heater):
        return False
    return bool(config.get(CONF_HEAT_PUMP_COOLING)) or heater == config.get(
        CONF_COOLER
    )


def setpoint_switch_order_errors(config: Mapping[str, Any]) -> list[tuple[str, str]]:
    """The on temperature must be the one that makes the device run.

    Heat: on above off. Cooling: on below off.
    """
    keys = setpoint_switch_keys(config)
    errors = []
    heat_on, heat_off = config.get(CONF_HEATER_ON_TEMP), config.get(CONF_HEATER_OFF_TEMP)
    if (
        CONF_HEATER_ON_TEMP in keys
        and heat_on is not None
        and heat_off is not None
        and float(heat_on) <= float(heat_off)
    ):
        errors.append((CONF_HEATER_ON_TEMP, "heater_on_not_above_off"))
    cool_on, cool_off = config.get(CONF_COOLER_ON_TEMP), config.get(CONF_COOLER_OFF_TEMP)
    if (
        CONF_COOLER_ON_TEMP in keys
        and cool_on is not None
        and cool_off is not None
        and float(cool_on) >= float(cool_off)
    ):
        errors.append((CONF_COOLER_ON_TEMP, "cooler_on_not_below_off"))
    return errors


def drop_inapplicable(config: Mapping[str, Any]) -> dict[str, Any]:
    """A copy without the climate options that no longer apply to the roles."""
    keep = climate_control_keys(config) + setpoint_switch_keys(config)
'''),
    ('    "offset_needs_role": "needs the matching role to be a climate entity",\n}',
     '    "offset_needs_role": "needs the matching role to be a climate entity",\n'
     '    "setpoint_switch_shared_climate": (\n'
     '        "setpoint_switch needs separate climate entities for heating and cooling "\n'
     '        "(not a heat pump, not one climate as both heater and cooler)"\n'
     '    ),\n'
     '    "heater_on_not_above_off": "heater_on_temp must be above heater_off_temp",\n'
     '    "cooler_on_not_below_off": "cooler_on_temp must be below cooler_off_temp",\n}'),
    ('        errors.append((CONF_CONTROL_STYLE, "setpoint_heat_cool_shared_climate"))\n',
     '        errors.append((CONF_CONTROL_STYLE, "setpoint_heat_cool_shared_climate"))\n'
     '    if setpoint_switch_shared(config):\n'
     '        errors.append((CONF_CONTROL_STYLE, "setpoint_switch_shared_climate"))\n'
     '    errors += setpoint_switch_order_errors(config)\n'),
    ("        and config.get(CONF_CONTROL_STYLE) == ControlStyle.SETPOINT\n        and not has_setpoint_role(config)",
     "        and config.get(CONF_CONTROL_STYLE)\n        in (ControlStyle.SETPOINT, ControlStyle.SETPOINT_SWITCH)\n"
     "        and not has_setpoint_role(config)"),
])

edit(C + "managers/feature_manager.py", [
    ("    CONF_COOLER_SETPOINT_OFFSET,\n",
     "    CONF_COOLER_OFF_TEMP,\n    CONF_COOLER_ON_TEMP,\n    CONF_COOLER_SETPOINT_OFFSET,\n"),
    ("    CONF_HEATER_SETPOINT_OFFSET,\n",
     "    CONF_HEATER_OFF_TEMP,\n    CONF_HEATER_ON_TEMP,\n    CONF_HEATER_SETPOINT_OFFSET,\n"),
    ("    DEFAULT_SETPOINT_OFFSET,\n",
     "    DEFAULT_COOLER_OFF_TEMP,\n    DEFAULT_COOLER_ON_TEMP,\n    DEFAULT_HEATER_OFF_TEMP,\n"
     "    DEFAULT_HEATER_ON_TEMP,\n    DEFAULT_SETPOINT_OFFSET,\n"),
    ("        self._cooler_setpoint_offset = float(\n"
     "            config.get(CONF_COOLER_SETPOINT_OFFSET, DEFAULT_SETPOINT_OFFSET)\n"
     "        )\n",
     "        self._cooler_setpoint_offset = float(\n"
     "            config.get(CONF_COOLER_SETPOINT_OFFSET, DEFAULT_SETPOINT_OFFSET)\n"
     "        )\n"
     "        # setpoint_switch: (on, off) temperatures per role, in the user's unit.\n"
     "        self._heater_switch_temps = (\n"
     "            self._unit_temp(hass, config.get(CONF_HEATER_ON_TEMP), DEFAULT_HEATER_ON_TEMP),\n"
     "            self._unit_temp(hass, config.get(CONF_HEATER_OFF_TEMP), DEFAULT_HEATER_OFF_TEMP),\n"
     "        )\n"
     "        self._cooler_switch_temps = (\n"
     "            self._unit_temp(hass, config.get(CONF_COOLER_ON_TEMP), DEFAULT_COOLER_ON_TEMP),\n"
     "            self._unit_temp(hass, config.get(CONF_COOLER_OFF_TEMP), DEFAULT_COOLER_OFF_TEMP),\n"
     "        )\n"),
    ("    @property\n    def heater_setpoint_offset(self) -> float:",
     '''    @staticmethod
    def _unit_temp(hass, value, default_celsius: float) -> float:
        """A configured temperature, or the Celsius default in the user's unit."""
        if value is not None:
            return float(value)
        if hass is not None and hass.config.units.temperature_unit == "°F":
            return float(round(default_celsius * 9 / 5 + 32))
        return default_celsius

    def setpoint_switch_temps(self, mode) -> tuple[float, float] | None:
        """The (on, off) set temperatures for a role running in this mode."""
        if mode == "heat":
            return self._heater_switch_temps
        if mode == "cool":
            return self._cooler_switch_temps
        return None

    @property
    def heater_setpoint_offset(self) -> float:'''),
])

edit(C + "hvac_device/generic_hvac_device.py", [
    ("    def setpoint_offset(self) -> float:",
     '    def switch_setpoints(self) -> tuple[float, float] | None:\n'
     '        """setpoint_switch: the (on, off) set temperatures for this role."""\n'
     "        return self.features.setpoint_switch_temps(self.role_modes()[0])\n"
     "\n"
     "    def setpoint_offset(self) -> float:"),
])

edit(C + "hvac_device/entity_port.py", [
    ("    from .climate_port import ClimatePort\n    from .switch_port import SwitchPort\n\n"
     "    if is_climate_entity(device.entity_id):\n        return ClimatePort(hass, device)",
     "    from ..const import ControlStyle\n    from .climate_port import ClimatePort\n"
     "    from .setpoint_switch_port import SetpointSwitchPort\n    from .switch_port import SwitchPort\n\n"
     "    if is_climate_entity(device.entity_id):\n"
     "        if (\n"
     "            device.control_style() == ControlStyle.SETPOINT_SWITCH\n"
     "            and device.switch_setpoints() is not None\n"
     "        ):\n"
     "            return SetpointSwitchPort(hass, device)\n"
     "        return ClimatePort(hass, device)"),
])

edit(C + "climate.py", [
    ("            vol.Optional(CONF_COOLER_SETPOINT_OFFSET): vol.Coerce(float),\n",
     "            vol.Optional(CONF_COOLER_SETPOINT_OFFSET): vol.Coerce(float),\n"
     "            vol.Optional(CONF_HEATER_ON_TEMP): vol.Coerce(float),\n"
     "            vol.Optional(CONF_HEATER_OFF_TEMP): vol.Coerce(float),\n"
     "            vol.Optional(CONF_COOLER_ON_TEMP): vol.Coerce(float),\n"
     "            vol.Optional(CONF_COOLER_OFF_TEMP): vol.Coerce(float),\n"),
    ("    CONF_COOLER_SETPOINT_OFFSET,\n",
     "    CONF_COOLER_OFF_TEMP,\n    CONF_COOLER_ON_TEMP,\n    CONF_COOLER_SETPOINT_OFFSET,\n"),
    ("    CONF_HEATER_SETPOINT_OFFSET,\n",
     "    CONF_HEATER_OFF_TEMP,\n    CONF_HEATER_ON_TEMP,\n    CONF_HEATER_SETPOINT_OFFSET,\n"),
])

edit(C + "schemas.py", [
    ("    CONF_CONTROL_STYLE,\n",
     "    CONF_CONTROL_STYLE,\n    CONF_COOLER_OFF_TEMP,\n    CONF_COOLER_ON_TEMP,\n"
     "    CONF_HEATER_OFF_TEMP,\n    CONF_HEATER_ON_TEMP,\n"),
    ("    fan_shares_heater,\n)", "    fan_shares_heater,\n    setpoint_switch_keys,\n)"),
    ("    DEFAULT_SETPOINT_OFFSET,\n",
     "    DEFAULT_COOLER_OFF_TEMP,\n    DEFAULT_COOLER_ON_TEMP,\n    DEFAULT_HEATER_OFF_TEMP,\n"
     "    DEFAULT_HEATER_ON_TEMP,\n    DEFAULT_SETPOINT_OFFSET,\n"),
    ("def get_openings_toggle_schema():",
     '''def get_climate_setpoints_schema(
    config: dict[str, Any] | None = None, hass=None
) -> vol.Schema:
    """setpoint_switch: the set temperatures that switch each device on and off."""
    config = config or {}
    defaults = {
        CONF_HEATER_ON_TEMP: DEFAULT_HEATER_ON_TEMP,
        CONF_HEATER_OFF_TEMP: DEFAULT_HEATER_OFF_TEMP,
        CONF_COOLER_ON_TEMP: DEFAULT_COOLER_ON_TEMP,
        CONF_COOLER_OFF_TEMP: DEFAULT_COOLER_OFF_TEMP,
    }
    schema: dict[Any, Any] = {}
    for key in setpoint_switch_keys(config):
        schema[
            vol.Required(
                key, default=config.get(key, default_temperature(hass, defaults[key]))
            )
        ] = get_temperature_selector(hass=hass, min_value=5, max_value=35, step=0.5)
    return vol.Schema(schema)


def get_openings_toggle_schema():'''),
])

edit(C + "feature_steps/climate_control.py", [
    ("from ..climate_roles import climate_role_errors\nfrom ..const import CONF_CONTROL_STYLE\n"
     "from ..schemas import get_climate_control_schema\n",
     "from ..climate_roles import climate_role_errors, setpoint_switch_keys\n"
     "from ..const import CONF_CONTROL_STYLE\n"
     "from ..schemas import get_climate_control_schema, get_climate_setpoints_schema\n"),
    ('    "setpoint_needs_heater_or_cooler": "setpoint_needs_heater_or_cooler",\n}\n',
     '    "setpoint_needs_heater_or_cooler": "setpoint_needs_heater_or_cooler",\n'
     '    "setpoint_switch_shared_climate": "setpoint_switch_shared_climate",\n}\n'
     "# The on/off temperature rules, judged on the follow-up step.\n"
     '_SETPOINT_ERRORS = ("heater_on_not_above_off", "cooler_on_not_below_off")\n'
     "# Control step -> its follow-up step for the on/off temperatures.\n"
     "_SETPOINTS_STEP = {\n"
     '    "climate_control": "climate_setpoints",\n'
     '    "climate_control_options": "climate_setpoints_options",\n'
     "}\n"),
    ("            if broken:\n                errors[\"base\"] = broken[0]\n            else:\n"
     "                collected_config.update(user_input)\n                return await next_step_handler()\n",
     "            if broken:\n                errors[\"base\"] = broken[0]\n            else:\n"
     "                collected_config.update(user_input)\n"
     "                if setpoint_switch_keys({**defaults, **collected_config}):\n"
     "                    return await self._async_setpoints_step(\n"
     "                        _SETPOINTS_STEP[step_id],\n"
     "                        flow_instance,\n"
     "                        None,\n"
     "                        collected_config,\n"
     "                        next_step_handler,\n"
     "                        defaults,\n"
     "                    )\n"
     "                return await next_step_handler()\n"),
    ("    async def async_step_config(\n"
     "        self, flow_instance, user_input, collected_config, next_step_handler\n"
     "    ) -> FlowResult:\n"
     '        """Handle the step in the config and reconfigure flows."""',
     '''    async def _async_setpoints_step(
        self,
        step_id: str,
        flow_instance,
        user_input: dict[str, Any] | None,
        collected_config: dict,
        next_step_handler,
        defaults: dict,
    ) -> FlowResult:
        """setpoint_switch: ask for the on and off set temperatures."""
        errors: dict[str, str] = {}
        if user_input is not None:
            candidate = {**defaults, **collected_config, **user_input}
            for field, code in climate_role_errors(candidate):
                if code in _SETPOINT_ERRORS:
                    errors[field] = code
            if not errors:
                collected_config.update(user_input)
                return await next_step_handler()
        return flow_instance.async_show_form(
            step_id=step_id,
            data_schema=get_climate_setpoints_schema(
                {**defaults, **collected_config, **(user_input or {})},
                flow_instance.hass,
            ),
            errors=errors,
        )

    async def async_step_setpoints_config(
        self, flow_instance, user_input, collected_config, next_step_handler
    ) -> FlowResult:
        """The on/off temperatures in the config and reconfigure flows."""
        return await self._async_setpoints_step(
            "climate_setpoints",
            flow_instance,
            user_input,
            collected_config,
            next_step_handler,
            collected_config,
        )

    async def async_step_setpoints_options(
        self,
        flow_instance,
        user_input,
        collected_config,
        next_step_handler,
        current_config,
    ) -> FlowResult:
        """The on/off temperatures in the options flow."""
        return await self._async_setpoints_step(
            "climate_setpoints_options",
            flow_instance,
            user_input,
            collected_config,
            next_step_handler,
            current_config,
        )

    async def async_step_config(
        self, flow_instance, user_input, collected_config, next_step_handler
    ) -> FlowResult:
        """Handle the step in the config and reconfigure flows."""'''),
])

edit(C + "config_flow.py", [
    ("    async def async_step_fan_toggle(",
     '''    async def async_step_climate_setpoints(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """The on and off set temperatures for setpoint_switch control."""
        return await self.climate_control_steps.async_step_setpoints_config(
            self, user_input, self.collected_config, self._determine_next_step
        )

    async def async_step_fan_toggle('''),
])

edit(C + "options_flow.py", [
    ("    async def async_step_climate_control_options(",
     '''    async def async_step_climate_setpoints_options(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """The on and off set temperatures for setpoint_switch control."""
        current_config = {**self._get_current_config(), **self.collected_config}
        return await self.climate_control_steps.async_step_setpoints_options(
            self,
            user_input,
            self.collected_config,
            self._determine_options_next_step,
            current_config,
        )

    async def async_step_climate_control_options('''),
])
