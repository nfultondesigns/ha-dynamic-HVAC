"""Climate-backed device control steps."""

from __future__ import annotations

from typing import Any

from homeassistant.data_entry_flow import FlowResult

from ..climate_roles import climate_role_errors, setpoint_switch_keys
from ..const import CONF_CONTROL_STYLE
from ..schemas import get_climate_control_schema, get_climate_setpoints_schema

# role-rule code -> translation key, for the rules this step can break
_STEP_ERRORS = {
    "setpoint_heat_pump_unsupported": "setpoint_heat_pump_unsupported",
    "setpoint_heat_cool_shared_climate": "setpoint_heat_cool_shared_climate",
    "setpoint_needs_heater_or_cooler": "setpoint_needs_heater_or_cooler",
    "setpoint_switch_shared_climate": "setpoint_switch_shared_climate",
}
# The on/off temperature rules, judged on the follow-up step.
_SETPOINT_ERRORS = ("heater_on_not_above_off", "cooler_on_not_below_off")
# Control step -> its follow-up step for the on/off temperatures.
_SETPOINTS_STEP = {
    "climate_control": "climate_setpoints",
    "climate_control_options": "climate_setpoints_options",
}


class ClimateControlSteps:
    """control_style and per-role offsets, shared by the config and options flows."""

    async def _async_step(
        self,
        step_id: str,
        flow_instance,
        user_input: dict[str, Any] | None,
        collected_config: dict,
        next_step_handler,
        defaults: dict,
    ) -> FlowResult:
        errors: dict[str, str] = {}
        if user_input is not None:
            # The same rules YAML validation uses (climate_roles.py).
            candidate = {**collected_config, **user_input}
            broken = [
                _STEP_ERRORS[code]
                for field, code in climate_role_errors(candidate)
                if field == CONF_CONTROL_STYLE and code in _STEP_ERRORS
            ]
            if broken:
                errors["base"] = broken[0]
            else:
                collected_config.update(user_input)
                if setpoint_switch_keys({**defaults, **collected_config}):
                    return await self._async_setpoints_step(
                        _SETPOINTS_STEP[step_id],
                        flow_instance,
                        None,
                        collected_config,
                        next_step_handler,
                        defaults,
                    )
                return await next_step_handler()
        return flow_instance.async_show_form(
            step_id=step_id,
            data_schema=get_climate_control_schema(
                {**defaults, **(user_input or {})}, flow_instance.hass
            ),
            errors=errors,
        )

    async def _async_setpoints_step(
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
        """Handle the step in the config and reconfigure flows."""
        return await self._async_step(
            "climate_control",
            flow_instance,
            user_input,
            collected_config,
            next_step_handler,
            collected_config,
        )

    async def async_step_options(
        self,
        flow_instance,
        user_input,
        collected_config,
        next_step_handler,
        current_config,
    ) -> FlowResult:
        """Handle the step in the options flow."""
        return await self._async_step(
            "climate_control_options",
            flow_instance,
            user_input,
            collected_config,
            next_step_handler,
            current_config,
        )
