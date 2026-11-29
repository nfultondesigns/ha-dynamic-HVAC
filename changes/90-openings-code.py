"""Doors and windows: show each sensor's name and allow delays up to 2 hours."""
import os, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
shutil.copy(
    os.path.join(HERE, "new/openings.py"),
    "custom_components/dynamic_thermostat/feature_steps/openings.py",
)
