"""Tests for control by set temperature (control_style setpoint_switch).

The thermostat decides when to run a climate device and switches it by changing
its set temperature: an "on" temperature (for example 85°F) and an "off" one
(for example 65°F). The device stays in its heat or cool mode.
"""

from homeassistant.components.climate import DOMAIN as CLIMATE, HVACMode
from homeassistant.core import HomeAssistant
from homeassistant.setup import async_setup_component
from homeassistant.util.unit_system import METRIC_SYSTEM

from custom_components.dynamic_thermostat.climate_roles import (
    climate_role_errors,
    drop_inapplicable,
    setpoint_switch_keys,
)
from custom_components.dynamic_thermostat.const import DOMAIN, ControlStyle
from custom_components.dynamic_thermostat.hvac_device.climate_port import ClimatePort
from custom_components.dynamic_thermostat.hvac_device.entity_port import make_port
from custom_components.dynamic_thermostat.hvac_device.setpoint_switch_port import (
    SetpointSwitchPort,
)
from tests import common

HEATER = "climate.furnace"
AC = "climate.window_ac"
SENSOR = "sensor.room_temperature"
SWITCH = ControlStyle.SETPOINT_SWITCH


class _Device:
    """What the port asks its device for."""

    def __init__(self, entity_id, mode=HVACMode.HEAT, temps=(29.5, 18.5)):
        self.entity_id = entity_id
        self.features = object()
        self.hvac_mode = mode
        self._mode = mode
        self._temps = temps

    def role_modes(self):
        return (self._mode,)

    def control_style(self):
        return SWITCH

    def switch_setpoints(self):
        return self._temps

    def setpoint_offset(self):
        return 0.0

    def climate_target(self):
        return None

    def fan_speed(self):
        return None


async def test_make_port_builds_setpoint_switch_port(hass: HomeAssistant) -> None:
    """A climate heater with setpoint_switch gets the set temperature port."""
    port = make_port(hass, _Device(HEATER))
    assert isinstance(port, SetpointSwitchPort)
    assert not isinstance(port, ClimatePort)


async def test_heater_turn_on_sets_heat_and_on_temperature(
    hass: HomeAssistant,
) -> None:
    """Turning on puts the device in heat and sets the on temperature."""
    child = await common.add_fake_climate(hass, HEATER, mode=HVACMode.OFF)
    port = make_port(hass, _Device(HEATER))
    assert port.is_active is False

    await port.async_turn_on(None)
    await hass.async_block_till_done()

    state = hass.states.get(HEATER)
    assert state.state == HVACMode.HEAT
    assert state.attributes["temperature"] == 29.5
    assert ("set_hvac_mode", {"hvac_mode": HVACMode.HEAT}) in child.calls
    assert port.is_active is True


async def test_heater_turn_off_keeps_heat_mode(hass: HomeAssistant) -> None:
    """Turning off sets the off temperature and leaves the mode alone."""
    await common.add_fake_climate(hass, HEATER, mode=HVACMode.HEAT)
    port = make_port(hass, _Device(HEATER))
    await port.async_turn_on(None)
    await hass.async_block_till_done()

    await port.async_turn_off(None)
    await hass.async_block_till_done()

    state = hass.states.get(HEATER)
    assert state.state == HVACMode.HEAT
    assert state.attributes["temperature"] == 18.5
    assert port.is_active is False


async def test_keep_alive_while_off_leaves_idle_device_alone(
    hass: HomeAssistant,
) -> None:
    """A keep-alive tick while Off sends nothing to a device already off."""
    child = await common.add_fake_climate(hass, HEATER, mode=HVACMode.HEAT)
    port = make_port(hass, _Device(HEATER))
    await port.async_turn_off(None)
    await hass.async_block_till_done()
    calls = len(child.calls)

    await port.async_stop(None, keep_alive=True)
    await hass.async_block_till_done()

    assert len(child.calls) == calls


async def test_cooler_on_is_the_low_temperature(hass: HomeAssistant) -> None:
    """For cooling, on is the low set temperature and off the high one."""
    await common.add_fake_climate(hass, AC, mode=HVACMode.OFF)
    port = make_port(hass, _Device(AC, HVACMode.COOL, temps=(16.0, 30.0)))

    await port.async_turn_on(None)
    await hass.async_block_till_done()
    assert hass.states.get(AC).state == HVACMode.COOL
    assert hass.states.get(AC).attributes["temperature"] == 16.0
    assert port.is_active is True

    await port.async_turn_off(None)
    await hass.async_block_till_done()
    assert hass.states.get(AC).attributes["temperature"] == 30.0
    assert port.is_active is False


async def test_unavailable_device_gets_no_command(hass: HomeAssistant) -> None:
    """Nothing is sent to an unavailable device."""
    calls = common.async_mock_service(hass, CLIMATE, "set_temperature")
    hass.states.async_set(HEATER, "unavailable")
    port = make_port(hass, _Device(HEATER))

    await port.async_turn_on(None)
    await port.async_turn_off(None)

    assert calls == []


def test_setpoint_switch_keys_per_role() -> None:
    """Each climate role gets its own on/off pair, only for setpoint_switch."""
    config = {"heater": HEATER, "cooler": AC, "control_style": SWITCH}
    assert setpoint_switch_keys(config) == [
        "heater_on_temp",
        "heater_off_temp",
        "cooler_on_temp",
        "cooler_off_temp",
    ]
    assert setpoint_switch_keys({**config, "control_style": "on_off"}) == []
    assert setpoint_switch_keys(
        {"heater": "switch.relay", "cooler": AC, "control_style": SWITCH}
    ) == ["cooler_on_temp", "cooler_off_temp"]


def test_on_temperature_must_be_on_the_running_side() -> None:
    """Heat: on above off. Cooling: on below off."""
    config = {
        "heater": HEATER,
        "cooler": AC,
        "target_sensor": SENSOR,
        "control_style": SWITCH,
        "heater_on_temp": 18,
        "heater_off_temp": 29,
        "cooler_on_temp": 30,
        "cooler_off_temp": 16,
    }
    codes = {code for _, code in climate_role_errors(config)}
    assert "heater_on_not_above_off" in codes
    assert "cooler_on_not_below_off" in codes


def test_setpoint_switch_rejects_one_climate_for_both_roles() -> None:
    """One climate as heater and cooler would fight over one set temperature."""
    config = {
        "heater": HEATER,
        "cooler": HEATER,
        "target_sensor": SENSOR,
        "control_style": SWITCH,
    }
    codes = {code for _, code in climate_role_errors(config)}
    assert "setpoint_switch_shared_climate" in codes


def test_drop_inapplicable_keeps_the_temperatures() -> None:
    """The on/off temperatures survive while setpoint_switch is chosen."""
    config = {
        "heater": HEATER,
        "control_style": SWITCH,
        "heater_on_temp": 29.5,
        "heater_off_temp": 18.5,
    }
    assert drop_inapplicable(config)["heater_on_temp"] == 29.5
    dropped = drop_inapplicable({**config, "control_style": "on_off"})
    assert "heater_on_temp" not in dropped


async def test_thermostat_heats_by_set_temperature(hass: HomeAssistant) -> None:
    """End to end: the furnace thermostat is set to on, then to off."""
    hass.config.units = METRIC_SYSTEM
    hass.states.async_set(SENSOR, 18.0)
    assert await async_setup_component(
        hass,
        CLIMATE,
        {
            CLIMATE: {
                "platform": DOMAIN,
                "name": "test",
                "target_sensor": SENSOR,
                "heater": HEATER,
                "control_style": "setpoint_switch",
                "heater_on_temp": 29.5,
                "heater_off_temp": 18.5,
                "cold_tolerance": 0.3,
                "hot_tolerance": 0.3,
                "initial_hvac_mode": HVACMode.HEAT,
            }
        },
    )
    await hass.async_block_till_done()
    child = await common.add_fake_climate(hass, HEATER, mode=HVACMode.OFF)
    await common.async_set_temperature(hass, 21, "climate.test")
    await hass.async_block_till_done()

    furnace = hass.states.get(HEATER)
    assert furnace.state == HVACMode.HEAT
    assert furnace.attributes["temperature"] == 29.5
    assert hass.states.get("climate.test").attributes["hvac_action"] == "heating"

    hass.states.async_set(SENSOR, 22.0)  # warm enough
    await hass.async_block_till_done()

    furnace = hass.states.get(HEATER)
    assert furnace.state == HVACMode.HEAT  # never switched off
    assert furnace.attributes["temperature"] == 18.5
    assert hass.states.get("climate.test").attributes["hvac_action"] != "heating"
    # The thermostat's own target was never touched by the device's 29.5.
    assert hass.states.get("climate.test").attributes["temperature"] == 21
    assert ("turn_off", {}) not in child.calls
