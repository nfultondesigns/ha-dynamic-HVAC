"""Backup heater: extra heat when the room falls well below the target.

For a second heat source (a space heater, a wood stove blower, an old furnace)
that should only run when the main heat can't keep up or has failed. It turns on
when the room is a set number of degrees below the heating target and turns off
again once the room reaches the target. It is controlled on/off (a switch, or a
climate entity's heat mode) or by set temperature (a climate entity set to an
"on" and an "off" temperature, like the main heater can be).

Dynamic Thermostat. Modified by nfultondesigns, based on Dual Smart Thermostat
by Miklos Szanyi (swingerman).
"""

from __future__ import annotations

import logging
from typing import Any

from homeassistant.components.climate import (
    ATTR_HVAC_MODE,
    DOMAIN as CLIMATE_DOMAIN,
    SERVICE_SET_HVAC_MODE,
    SERVICE_SET_TEMPERATURE,
    HVACMode,
)
from homeassistant.const import (
    ATTR_ENTITY_ID,
    ATTR_TEMPERATURE,
    SERVICE_TURN_OFF,
    SERVICE_TURN_ON,
    STATE_ON,
    STATE_UNAVAILABLE,
    STATE_UNKNOWN,
)
from homeassistant.core import DOMAIN as HA_DOMAIN, Context, HomeAssistant

from ..const import (
    BACKUP_CONTROL_ON_OFF,
    BACKUP_CONTROL_SETPOINT,
    CONF_BACKUP_HEATER,
    CONF_BACKUP_HEATER_CONTROL,
    CONF_BACKUP_HEATER_DELTA,
    CONF_BACKUP_HEATER_OFF_TEMP,
    CONF_BACKUP_HEATER_ON_TEMP,
    DEFAULT_BACKUP_HEATER_DELTA,
    DEFAULT_HEATER_OFF_TEMP,
    DEFAULT_HEATER_ON_TEMP,
)

_LOGGER = logging.getLogger(__name__)

# Thermostat modes in which the backup may heat, and which target it heats to.
_HEAT_TARGET = {
    HVACMode.HEAT: "target_temp",
    HVACMode.HEAT_COOL: "target_temp_low",
}


def _fahrenheit(hass: HomeAssistant | None) -> bool:
    return hass is not None and hass.config.units.temperature_unit == "°F"


def _temp(hass, value: Any, default_celsius: float) -> float:
    """A configured temperature, or the Celsius default in the user's unit."""
    if value is not None:
        return float(value)
    if _fahrenheit(hass):
        return float(round(default_celsius * 9 / 5 + 32))
    return default_celsius


def _delta(hass, value: Any) -> float:
    """A configured temperature difference, or the default in the user's unit."""
    if value is not None:
        return float(value)
    if _fahrenheit(hass):
        return round(DEFAULT_BACKUP_HEATER_DELTA * 1.8 * 2) / 2
    return DEFAULT_BACKUP_HEATER_DELTA


class BackupHeaterManager:
    """Turns the backup heater on and off from the room temperature."""

    def __init__(self, hass: HomeAssistant, config: dict[str, Any]) -> None:
        self.hass = hass
        self.entity_id: str | None = config.get(CONF_BACKUP_HEATER)
        self.delta = _delta(hass, config.get(CONF_BACKUP_HEATER_DELTA))
        self.control = config.get(CONF_BACKUP_HEATER_CONTROL, BACKUP_CONTROL_ON_OFF)
        self.on_temp = _temp(
            hass, config.get(CONF_BACKUP_HEATER_ON_TEMP), DEFAULT_HEATER_ON_TEMP
        )
        self.off_temp = _temp(
            hass, config.get(CONF_BACKUP_HEATER_OFF_TEMP), DEFAULT_HEATER_OFF_TEMP
        )

    @property
    def configured(self) -> bool:
        return bool(self.entity_id)

    @property
    def _is_climate(self) -> bool:
        return bool(self.entity_id) and self.entity_id.startswith(f"{CLIMATE_DOMAIN}.")

    @property
    def _by_setpoint(self) -> bool:
        return self._is_climate and self.control == BACKUP_CONTROL_SETPOINT

    @property
    def is_active(self) -> bool:
        """Whether the backup heater is running, read from its entity."""
        if not self.configured:
            return False
        state = self.hass.states.get(self.entity_id)
        if state is None or state.state in (STATE_UNAVAILABLE, STATE_UNKNOWN):
            return False
        if not self._is_climate:
            return state.state == STATE_ON
        if state.state != HVACMode.HEAT:
            return False
        if not self._by_setpoint:
            return True
        target = state.attributes.get(ATTR_TEMPERATURE)
        if target is None:
            return False
        try:
            return float(target) >= (self.on_temp + self.off_temp) / 2
        except (TypeError, ValueError):
            return False

    def heat_target(self, environment, hvac_mode) -> float | None:
        """The heating target for this thermostat mode, if the mode heats."""
        attr = _HEAT_TARGET.get(hvac_mode)
        return getattr(environment, attr, None) if attr else None

    def wants_on(
        self,
        hvac_mode,
        cur_temp: float | None,
        target: float | None,
        opening_open: bool,
        sensor_stalled: bool,
    ) -> bool | None:
        """True: turn on. False: turn off. None: leave it as it is.

        On at target minus delta, off at the target: in between it keeps running
        once started, so it does not cycle on every small change.
        """
        if (
            hvac_mode not in _HEAT_TARGET
            or cur_temp is None
            or target is None
            or opening_open
            or sensor_stalled
        ):
            return False
        if cur_temp <= target - self.delta:
            return True
        if cur_temp >= target:
            return False
        return None

    async def async_update(
        self,
        hvac_mode,
        cur_temp: float | None,
        target: float | None,
        opening_open: bool = False,
        sensor_stalled: bool = False,
        context: Context | None = None,
    ) -> None:
        if not self.configured:
            return
        want = self.wants_on(hvac_mode, cur_temp, target, opening_open, sensor_stalled)
        if want is True and not self.is_active:
            _LOGGER.info(
                "Room at %s, %s or more below target %s: turning on backup heater %s",
                cur_temp,
                self.delta,
                target,
                self.entity_id,
            )
            await self.async_turn_on(context)
        elif want is False and self.is_active:
            _LOGGER.info("Turning off backup heater %s", self.entity_id)
            await self.async_turn_off(context)

    async def async_turn_on(self, context: Context | None = None) -> None:
        if not self._available():
            return
        if not self._is_climate:
            await self._call(HA_DOMAIN, SERVICE_TURN_ON, {}, context)
            return
        state = self.hass.states.get(self.entity_id)
        if state.state != HVACMode.HEAT:
            await self._call(
                CLIMATE_DOMAIN,
                SERVICE_SET_HVAC_MODE,
                {ATTR_HVAC_MODE: HVACMode.HEAT},
                context,
            )
        if self._by_setpoint:
            await self._call(
                CLIMATE_DOMAIN,
                SERVICE_SET_TEMPERATURE,
                {ATTR_TEMPERATURE: self.on_temp},
                context,
            )

    async def async_turn_off(self, context: Context | None = None) -> None:
        if not self._available():
            return
        if not self._is_climate:
            await self._call(HA_DOMAIN, SERVICE_TURN_OFF, {}, context)
        elif self._by_setpoint:
            await self._call(
                CLIMATE_DOMAIN,
                SERVICE_SET_TEMPERATURE,
                {ATTR_TEMPERATURE: self.off_temp},
                context,
            )
        else:
            await self._call(
                CLIMATE_DOMAIN,
                SERVICE_SET_HVAC_MODE,
                {ATTR_HVAC_MODE: HVACMode.OFF},
                context,
            )

    def _available(self) -> bool:
        state = self.hass.states.get(self.entity_id)
        return state is not None and state.state not in (
            STATE_UNAVAILABLE,
            STATE_UNKNOWN,
        )

    async def _call(
        self, domain: str, service: str, data: dict, context: Context | None
    ) -> None:
        try:
            await self.hass.services.async_call(
                domain,
                service,
                {ATTR_ENTITY_ID: self.entity_id, **data},
                blocking=True,
                context=context,
            )
        except Exception as err:  # noqa: BLE001
            _LOGGER.error(
                "Error calling %s.%s on backup heater %s: %s",
                domain,
                service,
                self.entity_id,
                err,
            )
