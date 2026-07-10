"""Godot export/build management."""
from typing import Optional

EXPORT_PLATFORMS = ["windows", "linux", "macos", "android", "ios", "web", "server"]

def add_export_preset(project: dict, platform: str, name: Optional[str] = None,
                      options: Optional[dict] = None) -> dict:
    if platform not in EXPORT_PLATFORMS:
        raise ValueError(f"Unknown platform: {platform}. Must be one of {EXPORT_PLATFORMS}")
    presets = project.setdefault("export_presets", [])
    idx = len(presets)
    preset = {
        "index": idx, "name": name or f"{platform.title()} Export",
        "platform": platform, "options": options or {}, "enabled": True,
    }
    presets.append(preset)
    return preset

def list_presets(project: dict) -> list:
    return project.get("export_presets", [])

def remove_preset(project: dict, index: int) -> dict:
    presets = project.get("export_presets", [])
    if index < 0 or index >= len(presets):
        raise IndexError(f"Preset index {index} out of range")
    removed = presets.pop(index)
    for i, p in enumerate(presets):
        p["index"] = i
    return removed

def generate_export_command(project: dict, preset_index: int, output_path: str) -> dict:
    presets = project.get("export_presets", [])
    if preset_index < 0 or preset_index >= len(presets):
        raise IndexError(f"Preset index {preset_index} out of range")
    preset = presets[preset_index]
    return {
        "command": f'godot --headless --export-release "{preset["name"]}" {output_path}',
        "platform": preset["platform"],
        "note": "Requires Godot 4.x installed with export templates",
    }

def list_platforms() -> list:
    return EXPORT_PLATFORMS
