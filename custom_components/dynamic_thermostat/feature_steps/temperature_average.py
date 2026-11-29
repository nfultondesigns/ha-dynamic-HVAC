"""Several temperature sensors with a weight each, for the config and options flows.

Page 1 picks the sensors. Page 2 gives each one a weight: a sensor with weight 2
counts twice as much as one with weight 1.
"""

from __future__ import annotations

from typing import Any

from homeassistant.components.sensor import DOMAIN as SENSOR_DOMAIN, SensorDeviceClass
from homeassistant.data_entry_flow import FlowResult
from homeassistant.helpers import selector
import voluptuous as vol

from ..average_temperature import ATTR_ENTITY_ID, ATTR_WEIGHT, DEFAULT_WEIGHT
from ..const import CONF_SENSOR, CONF_TEMP_SENSORS

SELECTED = "selected_temperature_sensors"


def _current_weights(config: dict) -> dict[str, float]:
    weights = {}
    for item in config.get(CONF_TEMP_SENSORS) or []:
        if isinstance(item, str):
            weights[item] = DEFAULT_WEIGHT
        elif item.get(ATTR_ENTITY_ID):
            weights[item[ATTR_ENTITY_ID]] = float(item.get(ATTR_WEIGHT, DEFAULT_WEIGHT))
    return weights


def _friendly(hass, entity_id: str) -> str:
    state = hass.states.get(entity_id) if hass is not None else None
    name = state.attributes.get("friendly_name") if state is not None else None
    return f"{name} ({entity_id})" if name else entity_id


class TemperatureAverageSteps:
    """The sensor and weight pages."""

    async def async_step_sensors(
        self,
        step_id: str,
        weights_step_id: str,
        flow_instance,
        user_input: dict[str, Any] | None,
        collected_config: dict,
        next_step_handler,
        defaults: dict,
    ) -> FlowResult:
        """Page 1: which temperature sensors to average."""
        errors: dict[str, str] = {}
        if user_input is not None:
            chosen = list(dict.fromkeys(user_input.get(SELECTED) or []))
            if len(chosen) < 2:
                errors[SELECTED] = "pick_two_sensors"
            else:
                collected_config[SELECTED] = chosen
                return await self.async_step_weights(
                    weights_step_id,
                    flow_instance,
                    None,
                    collected_config,
                    next_step_handler,
                    defaults,
                )
        current = list(_current_weights(defaults)) or [
            s for s in [defaults.get(CONF_SENSOR)] if s
        ]
        schema = vol.Schema(
            {
                vol.Required(SELECTED, default=current): selector.EntitySelector(
                    selector.EntitySelectorConfig(
                        domain=SENSOR_DOMAIN,
                        device_class=SensorDeviceClass.TEMPERATURE,
                        multiple=True,
                    )
                )
            }
        )
        return flow_instance.async_show_form(
            step_id=step_id, data_schema=schema, errors=errors
        )

    async def async_step_weights(
        self,
        step_id: str,
        flow_instance,
        user_input: dict[str, Any] | None,
        collected_config: dict,
        next_step_handler,
        defaults: dict,
    ) -> FlowResult:
        """Page 2: a weight for each chosen sensor."""
        chosen = collected_config.get(SELECTED) or list(_current_weights(defaults))
        if user_input is not None:
            collected_config[CONF_TEMP_SENSORS] = [
                {
                    ATTR_ENTITY_ID: entity_id,
                    ATTR_WEIGHT: float(user_input.get(entity_id, DEFAULT_WEIGHT)),
                }
                for entity_id in chosen
            ]
            collected_config.pop(SELECTED, None)
            return await next_step_handler()
        weights = _current_weights(defaults)
        schema = vol.Schema(
            {
                vol.Required(
                    entity_id, default=weights.get(entity_id, DEFAULT_WEIGHT)
                ): selector.NumberSelector(
                    selector.NumberSelectorConfig(
                        min=0.1, max=10, step=0.1, mode=selector.NumberSelectorMode.BOX
                    )
                )
                for entity_id in chosen
            }
        )
        return flow_instance.async_show_form(
            step_id=step_id,
            data_schema=schema,
            description_placeholders={
                "sensors": "\n".join(
                    f"• {_friendly(flow_instance.hass, e)}" for e in chosen
                )
            },
        )
