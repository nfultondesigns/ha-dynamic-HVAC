"""Feature-specific configuration steps for dynamic thermostat."""

from .backup_heater import BackupHeaterSteps
from .climate_control import ClimateControlSteps
from .fan import FanSteps
from .floor import FloorSteps
from .humidity import HumiditySteps
from .openings import OpeningsSteps
from .presets import PresetsSteps
from .temperature_average import TemperatureAverageSteps

__all__ = [
    "TemperatureAverageSteps",
    "BackupHeaterSteps",
    "OpeningsSteps",
    "FanSteps",
    "ClimateControlSteps",
    "HumiditySteps",
    "PresetsSteps",
    "FloorSteps",
]
