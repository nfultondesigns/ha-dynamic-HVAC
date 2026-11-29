"""Tests for averaging several temperature sensors with a weight each."""

from homeassistant.components.climate import DOMAIN as CLIMATE, HVACMode
from homeassistant.const import ATTR_UNIT_OF_MEASUREMENT, STATE_UNAVAILABLE
from homeassistant.core import HomeAssistant
from homeassistant.setup import async_setup_component
from homeassistant.util.unit_system import METRIC_SYSTEM

from custom_components.dynamic_thermostat.average_temperature import (
    sensor_sources,
    weighted_average,
)
from custom_components.dynamic_thermostat.const import DOMAIN
from tests import setup_switch

BEDROOM = "sensor.bedroom_temperature"
LIVING = "sensor.living_room_temperature"
HEATER = "switch.heater"


def _set(hass, entity_id, value, unit="°C"):
    hass.states.async_set(entity_id, value, {ATTR_UNIT_OF_MEASUREMENT: unit})


async def test_weighted_average(hass: HomeAssistant) -> None:
    """Weight 3 counts three times as much as weight 1."""
    hass.config.units = METRIC_SYSTEM
    _set(hass, BEDROOM, 18.0)
    _set(hass, LIVING, 22.0)
    value, details = weighted_average(hass, [(BEDROOM, 3.0), (LIVING, 1.0)])
    assert value == 19.0
    assert details[BEDROOM] == {"temperature": 18.0, "weight": 3.0}


async def test_unavailable_sensor_is_left_out(hass: HomeAssistant) -> None:
    """A sensor that is not reporting is skipped; none reporting gives None."""
    hass.config.units = METRIC_SYSTEM
    _set(hass, BEDROOM, STATE_UNAVAILABLE)
    _set(hass, LIVING, 22.0)
    value, _ = weighted_average(hass, [(BEDROOM, 3.0), (LIVING, 1.0)])
    assert value == 22.0

    _set(hass, LIVING, STATE_UNAVAILABLE)
    value, _ = weighted_average(hass, [(BEDROOM, 3.0), (LIVING, 1.0)])
    assert value is None


async def test_fahrenheit_sensor_is_converted(hass: HomeAssistant) -> None:
    """A sensor reporting in °F is converted to Home Assistant's unit."""
    hass.config.units = METRIC_SYSTEM
    _set(hass, BEDROOM, 68.0, "°F")
    _set(hass, LIVING, 20.0)
    value, _ = weighted_average(hass, [(BEDROOM, 1.0), (LIVING, 1.0)])
    assert value == 20.0


def test_sensor_sources_accepts_plain_ids_and_weights() -> None:
    """Plain entity ids get weight 1; zero weights are dropped."""
    config = {
        "temperature_sensors": [
            BEDROOM,
            {"entity_id": LIVING, "weight": 2},
            {"entity_id": "sensor.garage", "weight": 0},
        ]
    }
    assert sensor_sources(config) == [(BEDROOM, 1.0), (LIVING, 2.0)]


async def test_thermostat_reads_the_weighted_average(hass: HomeAssistant) -> None:
    """End to end: the thermostat's current temperature is the average."""
    hass.config.units = METRIC_SYSTEM
    setup_switch(hass, False, HEATER)
    _set(hass, BEDROOM, 18.0)
    _set(hass, LIVING, 22.0)
    assert await async_setup_component(
        hass,
        CLIMATE,
        {
            CLIMATE: {
                "platform": DOMAIN,
                "name": "test",
                "target_sensor": BEDROOM,
                "heater": HEATER,
                "initial_hvac_mode": HVACMode.HEAT,
                "temperature_sensors": [
                    {"entity_id": BEDROOM, "weight": 3},
                    {"entity_id": LIVING, "weight": 1},
                ],
            }
        },
    )
    await hass.async_block_till_done()

    average = hass.states.get("sensor.test_average_temperature")
    assert average is not None
    assert float(average.state) == 19.0
    assert average.attributes["sensors_reporting"] == 2
    assert hass.states.get("climate.test").attributes["current_temperature"] == 19.0

    _set(hass, BEDROOM, STATE_UNAVAILABLE)
    await hass.async_block_till_done()
    assert float(hass.states.get("sensor.test_average_temperature").state) == 22.0
    assert hass.states.get("climate.test").attributes["current_temperature"] == 22.0
