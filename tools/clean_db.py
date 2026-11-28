#!/usr/bin/env python3
"""Clean dynamic_thermostat entries from Home Assistant storage files."""

import json
import os


def clean_entity_registry():
    """Remove dynamic_thermostat entities from entity registry."""
    file_path = "/workspaces/dynamic_thermostat/config/.storage/core.entity_registry"

    # Read the current file
    with open(file_path, "r") as f:
        data = json.load(f)

    # Filter out dynamic_thermostat entities
    original_count = len(data["data"]["entities"])
    data["data"]["entities"] = [
        entity
        for entity in data["data"]["entities"]
        if entity.get("platform") != "dynamic_thermostat"
    ]
    new_count = len(data["data"]["entities"])

    # Write back the cleaned data
    with open(file_path, "w") as f:
        json.dump(data, f, indent=2)

    print(
        f"Removed {original_count - new_count} dynamic_thermostat entities from entity registry"
    )


def clean_device_registry():
    """Remove dynamic_thermostat devices from device registry."""
    file_path = "/workspaces/dynamic_thermostat/config/.storage/core.device_registry"

    if not os.path.exists(file_path):
        print("Device registry file not found")
        return

    # Read the current file
    with open(file_path, "r") as f:
        data = json.load(f)

    # Filter out dynamic_thermostat devices
    original_count = len(data["data"]["devices"])
    data["data"]["devices"] = [
        device
        for device in data["data"]["devices"]
        if not any(
            "dynamic_thermostat" in entry_id
            for entry_id in device.get("config_entries", [])
        )
    ]
    new_count = len(data["data"]["devices"])

    # Write back the cleaned data
    with open(file_path, "w") as f:
        json.dump(data, f, indent=2)

    print(
        f"Removed {original_count - new_count} dynamic_thermostat devices from device registry"
    )


def clean_restore_state():
    """Remove dynamic_thermostat entities from restore state."""
    file_path = "/workspaces/dynamic_thermostat/config/.storage/core.restore_state"

    if not os.path.exists(file_path):
        print("Restore state file not found")
        return

    # Read the current file
    with open(file_path, "r") as f:
        data = json.load(f)

    # Filter out dynamic_thermostat entities
    original_count = len(data["data"])
    filtered_data = []
    for state_entry in data["data"]:
        entity_id = state_entry.get("state", {}).get("entity_id", "")
        # Keep entities that are not climate entities or don't belong to dynamic_thermostat
        if not entity_id.startswith("climate.") or "dynamic_thermostat" not in str(
            state_entry
        ):
            filtered_data.append(state_entry)

    data["data"] = filtered_data
    new_count = len(data["data"])

    # Write back the cleaned data
    with open(file_path, "w") as f:
        json.dump(data, f, indent=2)

    print(
        f"Removed {original_count - new_count} dynamic_thermostat states from restore state"
    )


if __name__ == "__main__":
    print("Cleaning Home Assistant database of dynamic_thermostat entries...")
    clean_entity_registry()
    clean_device_registry()
    clean_restore_state()
    print("Cleanup complete!")
