"""Tests for the backup heater.

It turns on when the room is a set number of degrees below the heating target,
and off once the room reaches the target, the thermostat is turned off, or a
window or door that pauses heating is open.
"""

from homeassistant.components.climate import DOMAIN as CLIMATE, HVACMode
from homeassistant.const import STATE_OFF, STATE_ON
from homeassistant.core import HomeAssistant
from homeassistant.setup import async_setup_component
from homeassistant.util.unit_system import METRIC_SYSTEM, US_CUSTOMARY_SYSTEM

from custom_components.dynamic_thermostat.const import DOMAIN
from custom_components.dynamic_thermostat.managers.backup_heater_manager import (
    BackupHeaterManager,
)
from tests import common, setup_switch

SENSOR = "sensor.room_temperature"
HEATER = "switch.main_heater"
BACKUP = "switch.space_heater"
BACKUP_CLIMATE = "climate.backup_stove"


def test_on_below_target_minus_delta_off_at_target(hass: HomeAssistant) -> None:
    """On at target minus delta, off at the target, unchanged in between."""
    backup = BackupHeaterManager(
        hass, {"backup_heater": BACKUP, "backup_heater_delta": 3}
    )
    assert backup.wants_on(HVACMode.HEAT, 17.0, 20.0, False, False) is True
    assert backup.wants_on(HVACMode.HEAT, 18.5, 20.0, False, False) is None
    assert backup.wants_on(HVACMode.HEAT, 20.0, 20.0, False, False) is False


def test_never_on_outside_heating(hass: HomeAssistant) -> None:
    """Off, cooling, an open window or a stalled sensor keep it off."""
    backup = BackupHeaterManager(
        hass, {"backup_heater": BACKUP, "backup_heater_delta": 3}
    )
    assert backup.wants_on(HVACMode.OFF, 10.0, 20.0, False, False) is False
    assert backup.wants_on(HVACMode.COOL, 10.0, 20.0, False, False) is False
    assert backup.wants_on(HVACMode.HEAT, 10.0, 20.0, True, False) is False
    assert backup.wants_on(HVACMode.HEAT, 10.0, 20.0, False, True) is False
    assert backup.wants_on(HVACMode.HEAT, None, 20.0, False, False) is False


def test_defaults_follow_the_unit(hass: HomeAssistant) -> None:
    """Defaults are about 5°F below target, and 85/65°F set temperatures."""
    hass.config.units = US_CUSTOMARY_SYSTEM
    backup = BackupHeaterManager(hass, {"backup_heater": BACKUP_CLIMATE})
    assert backup.delta == 5.0
    assert (backup.on_temp, backup.off_temp) == (85.0, 65.0)

    hass.config.units = METRIC_SYSTEM
    backup = BackupHeaterManager(hass, {"backup_heater": BACKUP_CLIMATE})
    assert backup.delta == 2.8
    assert (backup.on_temp, backup.off_temp) == (29.5, 18.5)


def _backup_calls(calls, service):
    return [
        c
        for c in calls
        if c.service == service and BACKUP in str(c.data.get("entity_id"))
    ]


async def _setup(hass, **config):
    hass.config.units = METRIC_SYSTEM
    base = {
        "platform": DOMAIN,
        "name": "test",
        "target_sensor": SENSOR,
        "heater": HEATER,
        "cold_tolerance": 0.3,
        "hot_tolerance": 0.3,
        "initial_hvac_mode": HVACMode.HEAT,
        "target_temp": 20,
    }
    assert await async_setup_component(hass, CLIMATE, {CLIMATE: {**base, **config}})
    await hass.async_block_till_done()


async def test_switch_backup_heater_end_to_end(hass: HomeAssistant) -> None:
    """A switch backup comes on well below target and goes off at the target."""
    calls = setup_switch(hass, False, HEATER)
    hass.states.async_set(BACKUP, STATE_OFF)
    hass.states.async_set(SENSOR, 19.0)
    await _setup(hass, backup_heater=BACKUP, backup_heater_delta=3)

    # 1 degree below: only the main heater's job.
    assert not _backup_calls(calls, "turn_on")

    hass.states.async_set(SENSOR, 16.5)  # 3.5 below target
    await hass.async_block_till_done()
    assert _backup_calls(calls, "turn_on")
    attrs = hass.states.get("climate.test").attributes
    assert "backup_heater_active" in attrs


async def test_switch_backup_turns_off_at_target(hass: HomeAssistant) -> None:
    """A running backup switch is turned off once the room reaches the target."""
    calls = setup_switch(hass, False, HEATER)
    hass.states.async_set(BACKUP, STATE_ON)
    hass.states.async_set(SENSOR, 16.0)
    await _setup(hass, backup_heater=BACKUP, backup_heater_delta=3)

    hass.states.async_set(SENSOR, 20.5)
    await hass.async_block_till_done()
    assert _backup_calls(calls, "turn_off")


async def test_climate_backup_by_set_temperature(hass: HomeAssistant) -> None:
    """A thermostat backup is set to its on temperature, then its off one."""
    setup_switch(hass, False, HEATER)
    hass.states.async_set(SENSOR, 19.0)
    await _setup(
        hass,
        backup_heater=BACKUP_CLIMATE,
        backup_heater_delta=3,
        backup_heater_control="setpoint_switch",
        backup_heater_on_temp=29.5,
        backup_heater_off_temp=18.5,
    )
    await common.add_fake_climate(hass, BACKUP_CLIMATE, mode=HVACMode.OFF)

    hass.states.async_set(SENSOR, 16.0)
    await hass.async_block_till_done()
    stove = hass.states.get(BACKUP_CLIMATE)
    assert stove.state == HVACMode.HEAT
    assert stove.attributes["temperature"] == 29.5
    assert hass.states.get("climate.test").attributes["backup_heater_active"] is True

    hass.states.async_set(SENSOR, 20.5)
    await hass.async_block_till_done()
    stove = hass.states.get(BACKUP_CLIMATE)
    assert stove.state == HVACMode.HEAT
    assert stove.attributes["temperature"] == 18.5


async def test_thermostat_off_turns_backup_off(hass: HomeAssistant) -> None:
    """Turning the thermostat off turns a running thermostat backup off."""
    setup_switch(hass, False, HEATER)
    hass.states.async_set(SENSOR, 16.0)
    await _setup(hass, backup_heater=BACKUP_CLIMATE, backup_heater_delta=3)
    await common.add_fake_climate(hass, BACKUP_CLIMATE, mode=HVACMode.OFF)
    hass.states.async_set(SENSOR, 15.9)
    await hass.async_block_till_done()
    assert hass.states.get(BACKUP_CLIMATE).state == HVACMode.HEAT

    await common.async_set_hvac_mode(hass, HVACMode.OFF, "climate.test")
    await hass.async_block_till_done()

    assert hass.states.get(BACKUP_CLIMATE).state == HVACMode.OFF
