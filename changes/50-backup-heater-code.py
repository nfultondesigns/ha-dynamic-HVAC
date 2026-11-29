"""Backup heater: code and tests."""
import os, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
C = "custom_components/dynamic_thermostat/"
shutil.copy(os.path.join(HERE, "new/backup_heater_manager.py"), C + "managers/backup_heater_manager.py")
shutil.copy(os.path.join(HERE, "new/backup_heater_steps.py"), C + "feature_steps/backup_heater.py")
shutil.copy(os.path.join(HERE, "new/test_backup_heater.py"), "tests/features/test_backup_heater.py")



def edit(path, pairs):
    s = open(path, encoding="utf-8").read()
    for a, b in pairs:
        if s.count(a) != 1:
            raise SystemExit(f"{path}: expected one match for {a[:70]!r}, found {s.count(a)}")
        s = s.replace(a, b)
    open(path, "w", encoding="utf-8").write(s)


edit('custom_components/dynamic_thermostat/climate.py', [
    ('from .const import (\n    ATTR_CLOSING_TIMEOUT,\n',
     'from .const import (\n    BACKUP_CONTROLS,\n    CONF_BACKUP_HEATER,\n    CONF_BACKUP_HEATER_CONTROL,\n    CONF_BACKUP_HEATER_DELTA,\n    CONF_BACKUP_HEATER_OFF_TEMP,\n    CONF_BACKUP_HEATER_ON_TEMP,\n    ATTR_CLOSING_TIMEOUT,\n'),
    ('from .managers.hvac_power_manager import HvacPowerManager\nfrom .managers.opening_manager import OpeningHvacModeScope, OpeningManager\n',
     'from .managers.hvac_power_manager import HvacPowerManager\nfrom .managers.backup_heater_manager import BackupHeaterManager\nfrom .managers.opening_manager import OpeningHvacModeScope, OpeningManager\n'),
    ('            vol.Optional(CONF_HEATER_ON_TEMP): vol.Coerce(float),\n            vol.Optional(CONF_HEATER_OFF_TEMP): vol.Coerce(float),\n',
     '            vol.Optional(CONF_HEATER_ON_TEMP): vol.Coerce(float),\n            vol.Optional(CONF_BACKUP_HEATER): cv.entity_id,\n            vol.Optional(CONF_BACKUP_HEATER_DELTA): vol.Coerce(float),\n            vol.Optional(CONF_BACKUP_HEATER_CONTROL): vol.In(BACKUP_CONTROLS),\n            vol.Optional(CONF_BACKUP_HEATER_ON_TEMP): vol.Coerce(float),\n            vol.Optional(CONF_BACKUP_HEATER_OFF_TEMP): vol.Coerce(float),\n            vol.Optional(CONF_HEATER_OFF_TEMP): vol.Coerce(float),\n'),
    ('    thermostat._action_reason_sensor_key = sensor_key\n    async_add_entities([thermostat])\n',
     '    thermostat._action_reason_sensor_key = sensor_key\n    thermostat._backup_heater = BackupHeaterManager(hass, config)\n    async_add_entities([thermostat])\n'),
    ('        self.openings = opening_manager\n\n',
     '        self.openings = opening_manager\n\n        # backup heater (set up after the entity is built)\n        self._backup_heater: BackupHeaterManager | None = None\n\n'),
    ('\n        # Persist the last active (non-off) HVAC mode so it can be resumed on\n',
     '\n        if self._backup_heater is not None and self._backup_heater.configured:\n            attributes["backup_heater_active"] = self._backup_heater.is_active\n\n        # Persist the last active (non-off) HVAC mode so it can be resumed on\n'),
    ('        await self.hvac_device.async_set_hvac_mode(hvac_mode)\n\n',
     '        await self.hvac_device.async_set_hvac_mode(hvac_mode)\n        await self._async_control_backup_heater()\n\n'),
    ('                await self._async_evaluate_auto_and_dispatch(time=time, force=force)\n                return\n',
     '                await self._async_evaluate_auto_and_dispatch(time=time, force=force)\n                await self._async_control_backup_heater()\n                return\n'),
    ('                _LOGGER.debug("Climate is off, skipping control")\n                return\n',
     '                _LOGGER.debug("Climate is off, skipping control")\n                await self._async_control_backup_heater()\n                return\n'),
    ('                _LOGGER.debug("Sensor stalled, skipping control")\n                return\n',
     '                _LOGGER.debug("Sensor stalled, skipping control")\n                await self._async_control_backup_heater()\n                return\n'),
    ('            await self.hvac_device.async_control_hvac(time, force)\n\n',
     '            await self.hvac_device.async_control_hvac(time, force)\n            await self._async_control_backup_heater()\n\n'),
    ('            self._hvac_action_reason = self.hvac_device.HVACActionReason\n            self._publish_hvac_action_reason(self._hvac_action_reason)\n\n    async def _async_control_climate_forced(self, time=None) -> None:\n',
     '            self._hvac_action_reason = self.hvac_device.HVACActionReason\n            self._publish_hvac_action_reason(self._hvac_action_reason)\n\n    async def _async_control_backup_heater(self) -> None:\n        """Bring the backup heater on or off from the room temperature."""\n        backup = self._backup_heater\n        if backup is None or not backup.configured:\n            return\n        mode = self.hvac_device.hvac_mode\n        target = backup.heat_target(self.environment, mode)\n        opening_open = target is not None and self.openings.any_opening_open(mode)\n        await backup.async_update(\n            mode,\n            self.environment.cur_temp,\n            target,\n            opening_open=opening_open,\n            sensor_stalled=self._sensor_stalled,\n        )\n\n    async def _async_control_climate_forced(self, time=None) -> None:\n'),
])

edit('custom_components/dynamic_thermostat/config_flow.py', [
    ('from .const import (\n    CONF_AC_MODE,\n',
     'from .const import (\n    BACKUP_HEATER_KEYS,\n    CONF_BACKUP_HEATER,\n    CONF_AC_MODE,\n'),
    ('from .feature_steps import (\n    ClimateControlSteps,\n',
     'from .feature_steps import (\n    BackupHeaterSteps,\n    ClimateControlSteps,\n'),
    ('        self.floor_steps = FloorSteps()\n\n',
     '        self.floor_steps = FloorSteps()\n        self.backup_heater_steps = BackupHeaterSteps()\n\n'),
    ('            "configure_floor_heating",\n            "system_type_changed",\n',
     '            "configure_floor_heating",\n            "configure_backup_heater",\n            "backup_heater_options_shown",\n            "system_type_changed",\n'),
    ('\n    async def async_step_fan_toggle(\n',
     '\n    async def async_step_backup_heater(\n        self, user_input: dict[str, Any] | None = None\n    ) -> FlowResult:\n        """Backup heater: device, degrees below target, control type."""\n        return await self.backup_heater_steps.async_step_device(\n            "backup_heater",\n            "backup_heater_setpoints",\n            self,\n            user_input,\n            self.collected_config,\n            self._determine_next_step,\n            self.collected_config,\n        )\n\n    async def async_step_backup_heater_setpoints(\n        self, user_input: dict[str, Any] | None = None\n    ) -> FlowResult:\n        """Backup heater controlled by set temperature: on and off temperatures."""\n        return await self.backup_heater_steps.async_step_setpoints(\n            "backup_heater_setpoints",\n            self,\n            user_input,\n            self.collected_config,\n            self._determine_next_step,\n            self.collected_config,\n        )\n\n    async def async_step_fan_toggle(\n'),
    ('\n        # Floor heating configuration is handled earlier where required.\n',
     '\n        # Backup heater, when chosen on the features page.\n        if (\n            self.collected_config.get("configure_backup_heater")\n            and CONF_BACKUP_HEATER not in self.collected_config\n        ):\n            return await self.async_step_backup_heater()\n\n        # Floor heating configuration is handled earlier where required.\n'),
    ('\n        # Fan: detected by presence of fan entity\n',
     '\n        # Backup heater: detected by presence of the backup heater entity\n        if CONF_BACKUP_HEATER in self.collected_config:\n            feature_defaults["configure_backup_heater"] = True\n\n        # Fan: detected by presence of fan entity\n'),
    ('            _LOGGER.debug("Floor heating unchecked - clearing floor sensor config")\n\n',
     '            _LOGGER.debug("Floor heating unchecked - clearing floor sensor config")\n\n        # Backup heater unchecked - clear its settings\n        if not user_input.get("configure_backup_heater", False):\n            for key in BACKUP_HEATER_KEYS:\n                self.collected_config.pop(key, None)\n\n'),
])

edit('custom_components/dynamic_thermostat/const.py', [
    ('DEFAULT_COOLER_OFF_TEMP = 30.0\n',
     'DEFAULT_COOLER_OFF_TEMP = 30.0\n\n# Backup heater: extra heat when the room falls well below the target.\nCONF_BACKUP_HEATER = "backup_heater"\nCONF_BACKUP_HEATER_DELTA = "backup_heater_delta"\nCONF_BACKUP_HEATER_CONTROL = "backup_heater_control"\nCONF_BACKUP_HEATER_ON_TEMP = "backup_heater_on_temp"\nCONF_BACKUP_HEATER_OFF_TEMP = "backup_heater_off_temp"\nBACKUP_CONTROL_ON_OFF = "on_off"\nBACKUP_CONTROL_SETPOINT = "setpoint_switch"\nBACKUP_CONTROLS = (BACKUP_CONTROL_ON_OFF, BACKUP_CONTROL_SETPOINT)\n# Degrees below the target that bring the backup heater on (Celsius, about 5°F).\nDEFAULT_BACKUP_HEATER_DELTA = 2.8\nBACKUP_HEATER_KEYS = (\n    CONF_BACKUP_HEATER,\n    CONF_BACKUP_HEATER_DELTA,\n    CONF_BACKUP_HEATER_CONTROL,\n    CONF_BACKUP_HEATER_ON_TEMP,\n    CONF_BACKUP_HEATER_OFF_TEMP,\n)\n'),
])

edit('custom_components/dynamic_thermostat/feature_steps/__init__.py', [
    ('\nfrom .climate_control import ClimateControlSteps\n',
     '\nfrom .backup_heater import BackupHeaterSteps\nfrom .climate_control import ClimateControlSteps\n'),
    ('__all__ = [\n    "OpeningsSteps",\n',
     '__all__ = [\n    "BackupHeaterSteps",\n    "OpeningsSteps",\n'),
])

edit('custom_components/dynamic_thermostat/options_flow.py', [
    ('from .const import (\n    CONF_AC_MODE,\n',
     'from .const import (\n    CONF_BACKUP_HEATER,\n    CONF_AC_MODE,\n'),
    ('from .feature_steps import (\n    ClimateControlSteps,\n',
     'from .feature_steps import (\n    BackupHeaterSteps,\n    ClimateControlSteps,\n'),
    ('        self.floor_steps = FloorSteps()\n\n',
     '        self.floor_steps = FloorSteps()\n        self.backup_heater_steps = BackupHeaterSteps()\n\n'),
    ('            "floor_options_shown",\n            "features_shown",\n',
     '            "floor_options_shown",\n            "backup_heater_options_shown",\n            "configure_backup_heater",\n            "features_shown",\n'),
    ('\n        # Show fan options if fan is configured\n',
     '\n        # Show backup heater options if a backup heater is configured\n        if (\n            current_config.get(CONF_BACKUP_HEATER)\n            and "backup_heater_options_shown" not in self.collected_config\n        ):\n            self.collected_config["backup_heater_options_shown"] = True\n            return await self.async_step_backup_heater_options()\n\n        # Show fan options if fan is configured\n'),
    ('\n    async def async_step_climate_setpoints_options(\n',
     '\n    async def async_step_backup_heater_options(\n        self, user_input: dict[str, Any] | None = None\n    ) -> FlowResult:\n        """Backup heater: device, degrees below target, control type."""\n        current_config = {**self._get_current_config(), **self.collected_config}\n        return await self.backup_heater_steps.async_step_device(\n            "backup_heater_options",\n            "backup_heater_setpoints_options",\n            self,\n            user_input,\n            self.collected_config,\n            self._determine_options_next_step,\n            current_config,\n        )\n\n    async def async_step_backup_heater_setpoints_options(\n        self, user_input: dict[str, Any] | None = None\n    ) -> FlowResult:\n        """Backup heater controlled by set temperature: on and off temperatures."""\n        current_config = {**self._get_current_config(), **self.collected_config}\n        return await self.backup_heater_steps.async_step_setpoints(\n            "backup_heater_setpoints_options",\n            self,\n            user_input,\n            self.collected_config,\n            self._determine_options_next_step,\n            current_config,\n        )\n\n    async def async_step_climate_setpoints_options(\n'),
])

edit('custom_components/dynamic_thermostat/schemas.py', [
    ('from homeassistant.components.binary_sensor import DOMAIN as BINARY_SENSOR_DOMAIN\nfrom homeassistant.components.input_boolean import DOMAIN as INPUT_BOOLEAN_DOMAIN\n',
     'from homeassistant.components.binary_sensor import DOMAIN as BINARY_SENSOR_DOMAIN\nfrom homeassistant.components.climate import DOMAIN as CLIMATE_DOMAIN\nfrom homeassistant.components.input_boolean import DOMAIN as INPUT_BOOLEAN_DOMAIN\n'),
    ('from .const import (\n    CONF_AC_MODE,\n',
     'from .const import (\n    BACKUP_CONTROL_ON_OFF,\n    BACKUP_CONTROLS,\n    CONF_BACKUP_HEATER,\n    CONF_BACKUP_HEATER_CONTROL,\n    CONF_BACKUP_HEATER_DELTA,\n    CONF_BACKUP_HEATER_OFF_TEMP,\n    CONF_BACKUP_HEATER_ON_TEMP,\n    DEFAULT_BACKUP_HEATER_DELTA,\n    CONF_AC_MODE,\n'),
    ('\ndef get_openings_toggle_schema():\n',
     '\ndef get_backup_heater_schema(hass=None, defaults: dict[str, Any] | None = None):\n    """Backup heater: the device, how far below target it comes on, how to control it."""\n    defaults = defaults or {}\n    return vol.Schema(\n        {\n            vol.Required(\n                CONF_BACKUP_HEATER,\n                description={"suggested_value": defaults.get(CONF_BACKUP_HEATER)},\n            ): get_entity_selector(\n                [SWITCH_DOMAIN, INPUT_BOOLEAN_DOMAIN, CLIMATE_DOMAIN]\n            ),\n            vol.Required(\n                CONF_BACKUP_HEATER_DELTA,\n                default=defaults.get(\n                    CONF_BACKUP_HEATER_DELTA,\n                    default_tolerance(hass, DEFAULT_BACKUP_HEATER_DELTA),\n                ),\n            ): get_tolerance_selector(hass=hass, min_value=0.5, max_value=10, step=0.5),\n            vol.Required(\n                CONF_BACKUP_HEATER_CONTROL,\n                default=defaults.get(CONF_BACKUP_HEATER_CONTROL, BACKUP_CONTROL_ON_OFF),\n            ): get_select_selector(\n                list(BACKUP_CONTROLS), translation_key="backup_heater_control"\n            ),\n        }\n    )\n\n\ndef get_backup_heater_setpoints_schema(\n    hass=None, defaults: dict[str, Any] | None = None\n):\n    """Backup heater controlled by set temperature: its on and off temperatures."""\n    defaults = defaults or {}\n    return vol.Schema(\n        {\n            vol.Required(\n                CONF_BACKUP_HEATER_ON_TEMP,\n                default=defaults.get(\n                    CONF_BACKUP_HEATER_ON_TEMP,\n                    default_temperature(hass, DEFAULT_HEATER_ON_TEMP),\n                ),\n            ): get_temperature_selector(hass=hass, min_value=5, max_value=35, step=0.5),\n            vol.Required(\n                CONF_BACKUP_HEATER_OFF_TEMP,\n                default=defaults.get(\n                    CONF_BACKUP_HEATER_OFF_TEMP,\n                    default_temperature(hass, DEFAULT_HEATER_OFF_TEMP),\n                ),\n            ): get_temperature_selector(hass=hass, min_value=5, max_value=35, step=0.5),\n        }\n    )\n\n\ndef get_openings_toggle_schema():\n'),
    ('        SystemType.AC_ONLY: ["fan", "humidity", "openings", "presets"],\n        SystemType.SIMPLE_HEATER: ["floor_heating", "openings", "presets"],\n        SystemType.HEATER_COOLER: [\n            "floor_heating",\n            "fan",\n',
     '        SystemType.AC_ONLY: ["fan", "humidity", "openings", "presets"],\n        SystemType.SIMPLE_HEATER: [\n            "floor_heating",\n            "backup_heater",\n            "openings",\n            "presets",\n        ],\n        SystemType.HEATER_COOLER: [\n            "floor_heating",\n            "backup_heater",\n            "fan",\n'),
    ('        SystemType.HEAT_PUMP: [\n            "floor_heating",\n            "fan",\n            "humidity",\n',
     '        SystemType.HEAT_PUMP: [\n            "floor_heating",\n            "backup_heater",\n            "fan",\n            "humidity",\n'),
    ('        ],\n        SystemType.DUAL_STAGE: ["floor_heating", "openings", "presets"],\n    }\n',
     '        ],\n        SystemType.DUAL_STAGE: [\n            "floor_heating",\n            "backup_heater",\n            "openings",\n            "presets",\n        ],\n    }\n'),
    ('        "floor_heating",\n        "fan",\n',
     '        "floor_heating",\n        "backup_heater",\n        "fan",\n'),
])

edit('tests/config_flow/test_heat_pump_features_integration.py', [
    ('            "configure_floor_heating",\n            "configure_fan",\n',
     '            "configure_floor_heating",\n            "configure_backup_heater",\n            "configure_fan",\n'),
])

edit('tests/config_flow/test_heater_cooler_features_integration.py', [
    ('            "configure_floor_heating",\n            "configure_fan",\n',
     '            "configure_floor_heating",\n            "configure_backup_heater",\n            "configure_fan",\n'),
])

edit('tests/config_flow/test_simple_heater_features_integration.py', [
    ('            "configure_floor_heating",\n            "configure_openings",\n',
     '            "configure_floor_heating",\n            "configure_backup_heater",\n            "configure_openings",\n'),
])

edit('tests/contracts/test_feature_availability_contracts.py', [
    ('                SYSTEM_TYPE_SIMPLE_HEATER,\n                ["configure_floor_heating", "configure_openings", "configure_presets"],\n            ),\n',
     '                SYSTEM_TYPE_SIMPLE_HEATER,\n                [\n                    "configure_floor_heating",\n                    "configure_backup_heater",\n                    "configure_openings",\n                    "configure_presets",\n                ],\n            ),\n'),
    ('                SYSTEM_TYPE_HEATER_COOLER,\n                [\n                    "configure_floor_heating",\n                    "configure_fan",\n                    "configure_humidity",\n                    "configure_openings",\n',
     '                SYSTEM_TYPE_HEATER_COOLER,\n                [\n                    "configure_floor_heating",\n                    "configure_backup_heater",\n                    "configure_fan",\n                    "configure_humidity",\n                    "configure_openings",\n'),
    ('                SYSTEM_TYPE_HEAT_PUMP,\n                [\n                    "configure_floor_heating",\n                    "configure_fan",\n                    "configure_humidity",\n                    "configure_openings",\n',
     '                SYSTEM_TYPE_HEAT_PUMP,\n                [\n                    "configure_floor_heating",\n                    "configure_backup_heater",\n                    "configure_fan",\n                    "configure_humidity",\n                    "configure_openings",\n'),
])

edit('tests/features/test_feature_hvac_mode_interactions.py', [
    ('            "configure_floor_heating",\n            "configure_openings",\n',
     '            "configure_floor_heating",\n            "configure_backup_heater",\n            "configure_openings",\n'),
])
