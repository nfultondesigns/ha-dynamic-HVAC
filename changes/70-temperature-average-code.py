"""Several temperature sensors with weights: code and tests."""
import os, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
C = "custom_components/dynamic_thermostat/"
shutil.copy(os.path.join(HERE, "new/average_temperature.py"), C + "average_temperature.py")
shutil.copy(os.path.join(HERE, "new/temperature_average_steps.py"), C + "feature_steps/temperature_average.py")
shutil.copy(os.path.join(HERE, "new/test_temperature_average.py"), "tests/features/test_temperature_average.py")



def edit(path, pairs):
    s = open(path, encoding="utf-8").read()
    for a, b in pairs:
        if s.count(a) != 1:
            raise SystemExit(f"{path}: expected one match for {a[:70]!r}, found {s.count(a)}")
        s = s.replace(a, b)
    open(path, "w", encoding="utf-8").write(s)


edit('custom_components/dynamic_thermostat/climate.py', [
    ('from .const import (\n    ATTR_CLOSING_TIMEOUT,\n',
     'from .const import (\n    CONF_TEMP_SENSORS,\n    ATTR_CLOSING_TIMEOUT,\n'),
    ('from .managers.auto_mode_evaluator import AutoDecision, AutoModeEvaluator\nfrom .managers.backup_heater_manager import BackupHeaterManager\n',
     'from .managers.auto_mode_evaluator import AutoDecision, AutoModeEvaluator\nfrom .average_temperature import average_entity_id, uses_average\nfrom .managers.backup_heater_manager import BackupHeaterManager\n'),
    ('            vol.Optional(CONF_BACKUP_HEATER): cv.entity_id,\n            vol.Optional(CONF_BACKUP_HEATER_DELTA): vol.Coerce(float),\n',
     '            vol.Optional(CONF_BACKUP_HEATER): cv.entity_id,\n            vol.Optional(CONF_TEMP_SENSORS): vol.All(\n                cv.ensure_list,\n                [\n                    vol.Any(\n                        cv.entity_id,\n                        vol.Schema(\n                            {\n                                vol.Required("entity_id"): cv.entity_id,\n                                vol.Optional("weight", default=1.0): vol.All(\n                                    vol.Coerce(float), vol.Range(min=0)\n                                ),\n                            }\n                        ),\n                    )\n                ],\n            ),\n            vol.Optional(CONF_BACKUP_HEATER_DELTA): vol.Coerce(float),\n'),
    ('            DOMAIN,\n            {"name": config[CONF_NAME], "sensor_key": sensor_key},\n            config,\n',
     '            DOMAIN,\n            {\n                "name": config[CONF_NAME],\n                "sensor_key": sensor_key,\n                CONF_TEMP_SENSORS: config.get(CONF_TEMP_SENSORS),\n            },\n            config,\n'),
    ('            config.get(CONF_NAME, "thermostat"),\n        )\n\n    name = config[CONF_NAME]\n',
     '            config.get(CONF_NAME, "thermostat"),\n        )\n\n    # Several sensors: the thermostat reads their weighted average, a sensor\n    # entity of its own (see average_temperature.py).\n    if uses_average(config):\n        config = {\n            **config,\n            CONF_SENSOR: average_entity_id(\n                hass, unique_id or config[CONF_NAME], config[CONF_NAME]\n            ),\n        }\n\n    name = config[CONF_NAME]\n'),
])

edit('custom_components/dynamic_thermostat/config_flow.py', [
    ('from .const import (\n    BACKUP_HEATER_KEYS,\n',
     'from .const import (\n    CONF_TEMP_SENSORS,\n    BACKUP_HEATER_KEYS,\n'),
    ('    PresetsSteps,\n)\n',
     '    PresetsSteps,\n    TemperatureAverageSteps,\n)\n'),
    ('        self.backup_heater_steps = BackupHeaterSteps()\n\n',
     '        self.backup_heater_steps = BackupHeaterSteps()\n        self.temperature_average_steps = TemperatureAverageSteps()\n\n'),
    ('            "backup_heater_options_shown",\n            "system_type_changed",\n',
     '            "backup_heater_options_shown",\n            "configure_temperature_average",\n            "temperature_average_options_shown",\n            "selected_temperature_sensors",\n            "system_type_changed",\n'),
    ('\n    async def async_step_backup_heater(\n',
     '\n    async def async_step_temperature_sensors(\n        self, user_input: dict[str, Any] | None = None\n    ) -> FlowResult:\n        """Several temperature sensors: which ones."""\n        return await self.temperature_average_steps.async_step_sensors(\n            "temperature_sensors",\n            "temperature_weights",\n            self,\n            user_input,\n            self.collected_config,\n            self._determine_next_step,\n            self.collected_config,\n        )\n\n    async def async_step_temperature_weights(\n        self, user_input: dict[str, Any] | None = None\n    ) -> FlowResult:\n        """Several temperature sensors: a weight for each."""\n        return await self.temperature_average_steps.async_step_weights(\n            "temperature_weights",\n            self,\n            user_input,\n            self.collected_config,\n            self._determine_next_step,\n            self.collected_config,\n        )\n\n    async def async_step_backup_heater(\n'),
    ('\n        # Show floor heating toggle for systems that support floor heating\n',
     '\n        # Several temperature sensors, when chosen on the features page.\n        if (\n            self.collected_config.get("configure_temperature_average")\n            and CONF_TEMP_SENSORS not in self.collected_config\n        ):\n            return await self.async_step_temperature_sensors()\n\n        # Show floor heating toggle for systems that support floor heating\n'),
    ('\n        # Backup heater: detected by presence of the backup heater entity\n',
     '\n        # Several temperature sensors: detected by the sensor list\n        if self.collected_config.get(CONF_TEMP_SENSORS):\n            feature_defaults["configure_temperature_average"] = True\n\n        # Backup heater: detected by presence of the backup heater entity\n'),
    ('            _LOGGER.debug("Floor heating unchecked - clearing floor sensor config")\n\n',
     '            _LOGGER.debug("Floor heating unchecked - clearing floor sensor config")\n\n        # Averaging unchecked - back to the one temperature sensor\n        if not user_input.get("configure_temperature_average", False):\n            self.collected_config.pop(CONF_TEMP_SENSORS, None)\n\n'),
])

edit('custom_components/dynamic_thermostat/const.py', [
    ('\n# Backup heater: extra heat when the room falls well below the target.\n',
     '\n# Several temperature sensors, averaged with a weight per sensor.\nCONF_TEMP_SENSORS = "temperature_sensors"\n\n# Backup heater: extra heat when the room falls well below the target.\n'),
])

edit('custom_components/dynamic_thermostat/feature_steps/__init__.py', [
    ('from .presets import PresetsSteps\n\n',
     'from .presets import PresetsSteps\nfrom .temperature_average import TemperatureAverageSteps\n\n'),
    ('__all__ = [\n    "BackupHeaterSteps",\n',
     '__all__ = [\n    "TemperatureAverageSteps",\n    "BackupHeaterSteps",\n'),
])

edit('custom_components/dynamic_thermostat/options_flow.py', [
    ('from .const import (\n    CONF_AC_MODE,\n',
     'from .const import (\n    CONF_TEMP_SENSORS,\n    CONF_AC_MODE,\n'),
    ('    PresetsSteps,\n)\n',
     '    PresetsSteps,\n    TemperatureAverageSteps,\n)\n'),
    ('        self.backup_heater_steps = BackupHeaterSteps()\n\n',
     '        self.backup_heater_steps = BackupHeaterSteps()\n        self.temperature_average_steps = TemperatureAverageSteps()\n\n'),
    ('            "configure_backup_heater",\n            "features_shown",\n',
     '            "configure_backup_heater",\n            "temperature_average_options_shown",\n            "configure_temperature_average",\n            "selected_temperature_sensors",\n            "features_shown",\n'),
    ('\n        # Show dual stage options if aux heater is configured\n',
     '\n        # Several temperature sensors: which ones, and their weights\n        if (\n            current_config.get(CONF_TEMP_SENSORS)\n            and "temperature_average_options_shown" not in self.collected_config\n        ):\n            self.collected_config["temperature_average_options_shown"] = True\n            return await self.async_step_temperature_sensors_options()\n\n        # Show dual stage options if aux heater is configured\n'),
    ('        return await self.floor_steps.async_step_options(\n            self,\n',
     '        return await self.floor_steps.async_step_options(\n            self,\n            user_input,\n            self.collected_config,\n            self._determine_options_next_step,\n            current_config,\n        )\n\n    async def async_step_temperature_sensors_options(\n        self, user_input: dict[str, Any] | None = None\n    ) -> FlowResult:\n        """Several temperature sensors: which ones."""\n        current_config = {**self._get_current_config(), **self.collected_config}\n        return await self.temperature_average_steps.async_step_sensors(\n            "temperature_sensors_options",\n            "temperature_weights_options",\n            self,\n            user_input,\n            self.collected_config,\n            self._determine_options_next_step,\n            current_config,\n        )\n\n    async def async_step_temperature_weights_options(\n        self, user_input: dict[str, Any] | None = None\n    ) -> FlowResult:\n        """Several temperature sensors: a weight for each."""\n        current_config = {**self._get_current_config(), **self.collected_config}\n        return await self.temperature_average_steps.async_step_weights(\n            "temperature_weights_options",\n            self,\n'),
])

edit('custom_components/dynamic_thermostat/schemas.py', [
    ('    system_features = {\n        SystemType.AC_ONLY: ["fan", "humidity", "openings", "presets"],\n        SystemType.SIMPLE_HEATER: [\n            "floor_heating",\n',
     '    system_features = {\n        SystemType.AC_ONLY: [\n            "temperature_average",\n            "fan",\n            "humidity",\n            "openings",\n            "presets",\n        ],\n        SystemType.SIMPLE_HEATER: [\n            "temperature_average",\n            "floor_heating",\n'),
    ('        SystemType.HEATER_COOLER: [\n            "floor_heating",\n',
     '        SystemType.HEATER_COOLER: [\n            "temperature_average",\n            "floor_heating",\n'),
    ('        SystemType.HEAT_PUMP: [\n            "floor_heating",\n',
     '        SystemType.HEAT_PUMP: [\n            "temperature_average",\n            "floor_heating",\n'),
    ('        SystemType.DUAL_STAGE: [\n            "floor_heating",\n',
     '        SystemType.DUAL_STAGE: [\n            "temperature_average",\n            "floor_heating",\n'),
    ('    feature_order = [\n        "floor_heating",\n',
     '    feature_order = [\n        "temperature_average",\n        "floor_heating",\n'),
])

edit('custom_components/dynamic_thermostat/sensor.py', [
    ('\nfrom .const import SET_HVAC_ACTION_REASON_SENSOR_SIGNAL\nfrom .hvac_action_reason.hvac_action_reason import HVACActionReason\n',
     '\nfrom .average_temperature import AverageTemperatureSensor, sensor_sources\nfrom .const import CONF_TEMP_SENSORS, SET_HVAC_ACTION_REASON_SENSOR_SIGNAL\nfrom .hvac_action_reason.hvac_action_reason import HVACActionReason\n'),
    (') -> None:\n    """Create the companion action-reason sensor for a config entry."""\n    del hass  # HA passes hass positionally but this platform doesn\'t need it\n    config = {**config_entry.data, **config_entry.options}\n',
     ') -> None:\n    """Create the companion sensors for a config entry."""\n    config = {**config_entry.data, **config_entry.options}\n'),
    ('\n    async_add_entities([HvacActionReasonSensor(sensor_key=sensor_key, name=name)])\n\n',
     '\n    entities: list[SensorEntity] = [\n        HvacActionReasonSensor(sensor_key=sensor_key, name=name)\n    ]\n    if sources := sensor_sources(config):\n        entities.append(AverageTemperatureSensor(hass, sensor_key, name, sources))\n    async_add_entities(entities)\n\n'),
    (') -> None:\n    """Create the companion action-reason sensor for a YAML-discovered climate."""\n    # HA passes both positionally but this platform only uses discovery_info.\n    del hass\n    del config\n',
     ') -> None:\n    """Create the companion sensors for a YAML-discovered climate."""\n    del config\n'),
    ('    sensor_key = discovery_info["sensor_key"]\n\n    async_add_entities([HvacActionReasonSensor(sensor_key=sensor_key, name=name)])\n',
     '    sensor_key = discovery_info["sensor_key"]\n\n    entities: list[SensorEntity] = [\n        HvacActionReasonSensor(sensor_key=sensor_key, name=name)\n    ]\n    sources = sensor_sources({CONF_TEMP_SENSORS: discovery_info.get(CONF_TEMP_SENSORS)})\n    if sources:\n        entities.append(AverageTemperatureSensor(hass, sensor_key, name, sources))\n    async_add_entities(entities)\n'),
])

edit('tests/config_flow/test_ac_only_features_integration.py', [
    ('        expected_features = [\n            "configure_fan",\n',
     '        expected_features = [\n            "configure_temperature_average",\n            "configure_fan",\n'),
])

edit('tests/config_flow/test_heat_pump_features_integration.py', [
    ('        expected_features = [\n            "configure_floor_heating",\n',
     '        expected_features = [\n            "configure_temperature_average",\n            "configure_floor_heating",\n'),
])

edit('tests/config_flow/test_heater_cooler_features_integration.py', [
    ('        expected_features = [\n            "configure_floor_heating",\n',
     '        expected_features = [\n            "configure_temperature_average",\n            "configure_floor_heating",\n'),
])

edit('tests/config_flow/test_simple_heater_features_integration.py', [
    ('        expected_features = [\n            "configure_floor_heating",\n',
     '        expected_features = [\n            "configure_temperature_average",\n            "configure_floor_heating",\n'),
])

edit('tests/contracts/test_feature_availability_contracts.py', [
    ('                SYSTEM_TYPE_SIMPLE_HEATER,\n                [\n                    "configure_floor_heating",\n                    "configure_backup_heater",\n',
     '                SYSTEM_TYPE_SIMPLE_HEATER,\n                [\n                    "configure_temperature_average",\n                    "configure_floor_heating",\n                    "configure_backup_heater",\n'),
    ('                [\n                    "configure_fan",\n',
     '                [\n                    "configure_temperature_average",\n                    "configure_fan",\n'),
    ('                SYSTEM_TYPE_HEATER_COOLER,\n                [\n                    "configure_floor_heating",\n                    "configure_backup_heater",\n',
     '                SYSTEM_TYPE_HEATER_COOLER,\n                [\n                    "configure_temperature_average",\n                    "configure_floor_heating",\n                    "configure_backup_heater",\n'),
    ('                SYSTEM_TYPE_HEAT_PUMP,\n                [\n                    "configure_floor_heating",\n                    "configure_backup_heater",\n',
     '                SYSTEM_TYPE_HEAT_PUMP,\n                [\n                    "configure_temperature_average",\n                    "configure_floor_heating",\n                    "configure_backup_heater",\n'),
])

edit('tests/features/test_feature_hvac_mode_interactions.py', [
    ('        expected_features = [\n            "configure_floor_heating",\n',
     '        expected_features = [\n            "configure_temperature_average",\n            "configure_floor_heating",\n'),
])
