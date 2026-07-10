"""Godot project operations."""
import time
from typing import Optional

RENDER_ENGINES = ["forward_plus", "mobile", "gl_compatibility"]

def create_project(name: str, path: str = "/tmp/godot_project", version: str = "4.3",
                   renderer: str = "forward_plus") -> dict:
    if not name:
        raise ValueError("Project name cannot be empty")
    if renderer not in RENDER_ENGINES:
        raise ValueError(f"Unknown renderer: {renderer}. Must be one of {RENDER_ENGINES}")
    return {
        "name": name, "path": path, "godot_version": version, "renderer": renderer,
        "created_at": time.time(), "scenes": [], "scripts": [], "assets": [],
        "export_presets": [],
        "settings": {
            "application/name": name,
            "application/run/main_scene": "",
            "display/window/size/width": 1920,
            "display/window/size/height": 1080,
        }
    }

def get_project_info(project: dict) -> dict:
    return {
        "name": project.get("name"), "godot_version": project.get("godot_version"),
        "renderer": project.get("renderer"), "path": project.get("path"),
        "scene_count": len(project.get("scenes", [])),
        "script_count": len(project.get("scripts", [])),
        "asset_count": len(project.get("assets", [])),
    }

def update_setting(project: dict, key: str, value) -> dict:
    project.setdefault("settings", {})[key] = value
    return {"key": key, "value": value}
