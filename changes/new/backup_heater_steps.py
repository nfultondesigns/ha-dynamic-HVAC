"""Backup heater steps, shared by the config and options flows.

First page: the backup heater device, how far below the target it comes on, and
whether it is switched on/off or by set temperature. A climate device switched
by set temperature gets a second page for its on and off temperatures.
"""

from __future__ import annotations

from typing import Any

from homeassistant.data_entry_flow import FlowResult

from ..const import (
    BACKUP_CONTROL_SETPOINT,
    CONF_BACKUP_HEATER,
    CONF_BACKUP_HEATER_CONTROL,
    CONF_BACKUP_HEATER_OFF_TEMP,
    CONF_BACKUP_HEATER_ON_TEMP,
    CONF_HEATER,
)
from ..schemas import get_backup_heater_schema, get_backup_heater_setpoints_schema


def _is_climate(entity_id: Any) -> bool:
    return isinstance(entity_id, str) and entity_id.startswith("climate.")


class BackupHeaterSteps:
    """The backup heater pages."""

    async def async_step_device(
        self,
        step_id: str,
        setpoints_step_id: str,
        flow_instance,
        user_input: dict[str, Any] | None,
        collected_config: dict,
        next_step_handler,
        defaults: dict,
    ) -> FlowResult:
        """Page 1: device, degrees below target, control type."""
        errors: dict[str, str] = {}
        if user_input is not None:
            entity = user_input.get(CONF_BACKUP_HEATER)
            control = user_input.get(CONF_BACKUP_HEATER_CONTROL)
            if entity and entity == defaults.get(CONF_HEATER):
                errors[CONF_BACKUP_HEATER] = "backup_heater_is_main_heater"
            elif control == BACKUP_CONTROL_SETPOINT and not _is_climate(entity):
                errors[CONF_BACKUP_HEATER_CONTROL] = "backup_setpoint_needs_climate"
            else:
                collected_config.update(user_input)
                if control == BACKUP_CONTROL_SETPOINT:
                    return await self.async_step_setpoints(
                        setpoints_step_id,
                        flow_instance,
                        None,
                        collected_config,
                        next_step_handler,
                        defaults,
                    )
                collected_config.pop(CONF_BACKUP_HEATER_ON_TEMP, None)
                collected_config.pop(CONF_BACKUP_HEATER_OFF_TEMP, None)
                return await next_step_handler()
        return flow_instance.async_show_form(
            step_id=step_id,
            data_schema=get_backup_heater_schema(
                flow_instance.hass, {**defaults, **(user_input or {})}
            ),
            errors=errors,
        )

    async def async_step_setpoints(
        self,
        step_id: str,
        flow_instance,
        user_input: dict[str, Any] | None,
        collected_config: dict,
        next_step_handler,
        defaults: dict,
    ) -> FlowResult:
        """Page 2: the backup heater's on and off set temperatures."""
        errors: dict[str, str] = {}
        if user_input is not None:
            on = user_input.get(CONF_BACKUP_HEATER_ON_TEMP)
            off = user_input.get(CONF_BACKUP_HEATER_OFF_TEMP)
            if on is not None and off is not None and float(on) <= float(off):
                errors[CONF_BACKUP_HEATER_ON_TEMP] = "heater_on_not_above_off"
            else:
                collected_config.update(user_input)
                return await next_step_handler()
        return flow_instance.async_show_form(
            step_id=step_id,
            data_schema=get_backup_heater_setpoints_schema(
                flow_instance.hass,
                {**defaults, **collected_config, **(user_input or {})},
            ),
            errors=errors,
        )
