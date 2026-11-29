"""Weighted average of several temperature sensors.

When more than one temperature sensor is chosen, the thermostat reads one
combined temperature: a weighted average of the sensors that are reporting. A
sensor with weight 2 counts twice as much as one with weight 1. A sensor that is
unavailable is left out and the others are averaged on their own; with none
reporting, the average is unavailable too.

The average is its own sensor entity (sensor.<name>_average_temperature), so
the thermostat, its stale-sensor safety and the history graphs all see one
temperature like any other sensor.

Dynamic Thermostat. Modified by nfultondesigns, based on Dual Smart Thermostat
by Miklos Szanyi (swingerman).
"""

from __future__ import annotations

from collections.abc import Iterable
import logging
from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.const import (
    ATTR_UNIT_OF_MEASUREMENT,
    STATE_UNAVAILABLE,
    STATE_UNKNOWN,
    UnitOfTemperature,
)
from homeassistant.core import Event, EventStateChangedData, HomeAssistant, callback
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.event import async_track_state_change_event
from homeassistant.util import slugify
from homeassistant.util.unit_conversion import TemperatureConverter

from .const import CONF_TEMP_SENSORS, DOMAIN

_LOGGER = logging.getLogger(__name__)

ATTR_ENTITY_ID = "entity_id"
ATTR_WEIGHT = "weight"
DEFAULT_WEIGHT = 1.0


def sensor_sources(config: dict[str, Any]) -> list[tuple[str, float]]:
    """(entity_id, weight) for each configured sensor with a positive weight."""
    sources = []
    for item in config.get(CONF_TEMP_SENSORS) or []:
        if isinstance(item, str):
            entity_id, weight = item, DEFAULT_WEIGHT
        else:
            entity_id = item.get(ATTR_ENTITY_ID)
            weight = item.get(ATTR_WEIGHT, DEFAULT_WEIGHT)
        try:
            weight = float(weight)
        except (TypeError, ValueError):
            weight = DEFAULT_WEIGHT
        if entity_id and weight > 0:
            sources.append((entity_id, weight))
    return sources


def uses_average(config: dict[str, Any]) -> bool:
    """True when the thermostat reads a weighted average of several sensors."""
    return len(sensor_sources(config)) > 0


def average_unique_id(sensor_key: str) -> str:
    return f"{sensor_key}_average_temperature"


def average_entity_id(hass: HomeAssistant, sensor_key: str, name: str) -> str:
    """The average sensor's entity id, reserved in the entity registry.

    Reserving it here means the thermostat and the sensor agree on the id even
    when the thermostat is set up first, and a rename in the UI is followed.
    """
    registry = er.async_get(hass)
    entry = registry.async_get_or_create(
        "sensor",
        DOMAIN,
        average_unique_id(sensor_key),
        suggested_object_id=f"{slugify(name)}_average_temperature",
    )
    return entry.entity_id


def _reading(hass: HomeAssistant, entity_id: str) -> float | None:
    """A sensor's temperature in Home Assistant's unit, or None."""
    state = hass.states.get(entity_id)
    if state is None or state.state in (STATE_UNAVAILABLE, STATE_UNKNOWN, ""):
        return None
    try:
        value = float(state.state)
    except (TypeError, ValueError):
        return None
    unit = state.attributes.get(ATTR_UNIT_OF_MEASUREMENT)
    target = hass.config.units.temperature_unit
    if (
        unit in (UnitOfTemperature.CELSIUS, UnitOfTemperature.FAHRENHEIT)
        and unit != target
    ):
        value = TemperatureConverter.convert(value, unit, target)
    return value


def weighted_average(
    hass: HomeAssistant, sources: Iterable[tuple[str, float]]
) -> tuple[float | None, dict[str, dict[str, Any]]]:
    """The weighted average of the reporting sensors, and each sensor's part."""
    total = weights = 0.0
    details: dict[str, dict[str, Any]] = {}
    for entity_id, weight in sources:
        value = _reading(hass, entity_id)
        details[entity_id] = {"temperature": value, "weight": weight}
        if value is None:
            continue
        total += value * weight
        weights += weight
    if not weights:
        return None, details
    return round(total / weights, 2), details


class AverageTemperatureSensor(SensorEntity):
    """The weighted average of several temperature sensors."""

    _attr_device_class = SensorDeviceClass.TEMPERATURE
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_should_poll = False
    _attr_has_entity_name = False

    def __init__(
        self,
        hass: HomeAssistant,
        sensor_key: str,
        name: str,
        sources: list[tuple[str, float]],
    ) -> None:
        self._sources = sources
        self._attr_name = f"{name} Average Temperature"
        self._attr_unique_id = average_unique_id(sensor_key)
        self._attr_native_unit_of_measurement = hass.config.units.temperature_unit
        self._attr_icon = "mdi:home-thermometer"
        self._details: dict[str, dict[str, Any]] = {}

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        used = [e for e, d in self._details.items() if d["temperature"] is not None]
        return {
            "sensors": self._details,
            "sensors_reporting": len(used),
            "sensors_configured": len(self._sources),
        }

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        self._update()
        self.async_on_remove(
            async_track_state_change_event(
                self.hass, [e for e, _ in self._sources], self._changed
            )
        )

    @callback
    def _changed(self, event: Event[EventStateChangedData]) -> None:
        self._update()
        self.async_write_ha_state()

    @callback
    def _update(self) -> None:
        value, self._details = weighted_average(self.hass, self._sources)
        self._attr_native_value = value
        self._attr_available = value is not None
