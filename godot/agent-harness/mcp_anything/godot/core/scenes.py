"""Godot scene management."""
import time
from typing import Optional

SCENE_TYPES = ["2d", "3d", "ui", "empty"]
DEFAULT_ROOTS = {"2d": "Node2D", "3d": "Node3D", "ui": "Control", "empty": "Node"}

def create_scene(project: dict, name: str, scene_type: str = "2d",
                 root_node: Optional[str] = None) -> dict:
    if scene_type not in SCENE_TYPES:
        raise ValueError(f"Unknown scene type: {scene_type}. Must be one of {SCENE_TYPES}")
    if not name:
        raise ValueError("Scene name cannot be empty")
    scenes = project.setdefault("scenes", [])
    idx = len(scenes)
    root = root_node or DEFAULT_ROOTS[scene_type]
    scene = {
        "index": idx, "name": name, "path": f"res://scenes/{name}.tscn",
        "type": scene_type, "is_main": idx == 0, "created_at": time.time(),
        "root": {"name": name, "type": root, "children": [], "properties": {}},
    }
    scenes.append(scene)
    if idx == 0:
        project.setdefault("settings", {})["application/run/main_scene"] = scene["path"]
    return scene

def get_scene(project: dict, index: int) -> dict:
    scenes = project.get("scenes", [])
    if index < 0 or index >= len(scenes):
        raise IndexError(f"Scene index {index} out of range (0-{len(scenes)-1})")
    return scenes[index]

def list_scenes(project: dict) -> list:
    return project.get("scenes", [])

def remove_scene(project: dict, index: int) -> dict:
    scenes = project.get("scenes", [])
    if index < 0 or index >= len(scenes):
        raise IndexError(f"Scene index {index} out of range")
    removed = scenes.pop(index)
    for i, s in enumerate(scenes):
        s["index"] = i
    return removed

def set_main_scene(project: dict, index: int) -> dict:
    scenes = project.get("scenes", [])
    if index < 0 or index >= len(scenes):
        raise IndexError(f"Scene index {index} out of range")
    for s in scenes:
        s["is_main"] = False
    scenes[index]["is_main"] = True
    project.setdefault("settings", {})["application/run/main_scene"] = scenes[index]["path"]
    return scenes[index]
