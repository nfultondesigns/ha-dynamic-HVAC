"""Port for a climate entity switched on and off by its set temperature.

control_style setpoint_switch: this thermostat decides when the device runs, like
on/off, but instead of turning the climate entity on and off it changes the
entity's set temperature. "On" is a set temperature that makes the device run
(for example 85°F for a furnace thermostat) and "off" one that makes it stop
(for example 65°F). The climate entity stays in its heat or cool mode.

Dynamic Thermostat. Modified by nfultondesigns, based on Dual Smart Thermostat
by Miklos Szanyi (swingerman).
"""

from __future__ import annotations

from datetime import datetime, timedelta
import logging

from homeassistant.components.climate import (
    ATTR_HVAC_MODE,
    ATTR_HVAC_MODES,
    DOMAIN as CLIMATE_DOMAIN,
    SERVICE_SET_HVAC_MODE,
    SERVICE_SET_TEMPERATURE,
    HVACMode,
)
from homeassistant.const import ATTR_ENTITY_ID, ATTR_TEMPERATURE
from homeassistant.core import Context, HomeAssistant, State
from homeassistant.util import dt as dt_util

from .entity_port import EntityPort, _call_service, is_unavailable

_LOGGER = logging.getLogger(__name__)


class SetpointSwitchPort(EntityPort):
    """A climate entity used like a switch, through its set temperature."""

    def __init__(self, hass: HomeAssistant, device) -> None:
        super().__init__(hass, device)
        # When this thermostat last switched the device, and to what.
        self._switched_at: datetime | None = None
        self._switched_on: bool | None = None

    @property
    def _state(self) -> State | None:
        return self.hass.states.get(self.entity_id)

    @property
    def _mode(self) -> HVACMode:
        """The mode the device runs in for this role (heat or cool)."""
        return self._device.role_modes()[0]

    @property
    def _temps(self) -> tuple[float, float]:
        """(on, off) set temperatures."""
        return self._device.switch_setpoints()

    def _target_means_on(self, target: float) -> bool:
        """Whether a set temperature is on the "on" side (closer to on than off)."""
        on, off = self._temps
        middle = (on + off) / 2
        return target >= middle if on > off else target <= middle

    @property
    def is_active(self) -> bool:
        state = self._state
        if is_unavailable(state) or state.state != self._mode:
            return False
        target = state.attributes.get(ATTR_TEMPERATURE)
        if target is None:
            # A device that does not report its set temperature: trust what was sent.
            return bool(self._switched_on)
        try:
            return self._target_means_on(float(target))
        except (TypeError, ValueError):
            return bool(self._switched_on)

    def ran_long_enough(self, min_cycle: timedelta) -> bool:
        if not min_cycle:
            return True
        since = self._switched_at
        if since is None:
            state = self._state
            since = state.last_updated if state is not None else None
        return since is None or dt_util.utcnow() - since >= min_cycle

    async def async_turn_on(self, context: Context | None) -> None:
        state = self._state
        if is_unavailable(state):
            _LOGGER.debug("Skipping turn on for unavailable %s", self.entity_id)
            return
        if state.state != self._mode:
            supported = state.attributes.get(ATTR_HVAC_MODES)
            if supported is not None and self._mode not in supported:
                _LOGGER.warning(
                    "%s does not support hvac mode %s", self.entity_id, self._mode
                )
                return
            await self._send(
                SERVICE_SET_HVAC_MODE, {ATTR_HVAC_MODE: self._mode}, context
            )
        on, _ = self._temps
        if await self._send(SERVICE_SET_TEMPERATURE, {ATTR_TEMPERATURE: on}, context):
            self._note(True)
        await self._reapply_fan_speed()

    async def async_turn_off(self, context: Context | None) -> None:
        state = self._state
        if is_unavailable(state):
            _LOGGER.debug("Skipping turn off for unavailable %s", self.entity_id)
            return
        if state.state != self._mode:
            # The device is not in this role's mode (switched off by hand, or in
            # another mode): it is not running for this role, leave it alone.
            return
        _, off = self._temps
        if await self._send(
            SERVICE_SET_TEMPERATURE, {ATTR_TEMPERATURE: off}, context
        ):
            self._note(False)

    async def async_stop(
        self, context: Context | None, *, keep_alive: bool = False
    ) -> None:
        # Off means off: the device gets its "off" set temperature. A keep-alive
        # tick while Off only acts when the device is on the "on" side.
        if keep_alive and not self.is_active:
            return
        await self.async_turn_off(context)

    def _note(self, on: bool) -> None:
        if self._switched_on != on:
            self._switched_at = dt_util.utcnow()
        self._switched_on = on

    async def _send(self, service: str, data: dict, context: Context | None) -> bool:
        _LOGGER.info("Calling %s %s on %s", service, data, self.entity_id)
        return await _call_service(
            self.hass,
            CLIMATE_DOMAIN,
            service,
            {ATTR_ENTITY_ID: self.entity_id, **data},
            context,
            "Error calling %s on %s",
            service,
            self.entity_id,
        )
