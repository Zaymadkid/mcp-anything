"""Unity scene management."""
import time
from typing import Optional

def create_scene(project: dict, name: str, path: Optional[str] = None) -> dict:
    if not name:
        raise ValueError("Scene name cannot be empty")
    scenes = project.setdefault("scenes", [])
    idx = len(scenes)
    scene = {
        "index": idx, "name": name,
        "path": path or f"Assets/Scenes/{name}.unity",
        "gameobjects": [], "active": idx == 0, "created_at": time.time(),
    }
    scenes.append(scene)
    if scene["active"]:
        project.setdefault("build_settings", {}).setdefault("scenes", []).append(scene["path"])
    return scene

def list_scenes(project: dict) -> list:
    return project.get("scenes", [])

def get_scene(project: dict, index: int) -> dict:
    scenes = project.get("scenes", [])
    if index < 0 or index >= len(scenes):
        raise IndexError(f"Scene index {index} out of range")
    return scenes[index]

def remove_scene(project: dict, index: int) -> dict:
    scenes = project.get("scenes", [])
    if index < 0 or index >= len(scenes):
        raise IndexError(f"Scene index {index} out of range")
    removed = scenes.pop(index)
    for i, s in enumerate(scenes):
        s["index"] = i
    return removed

def set_active_scene(project: dict, index: int) -> dict:
    scenes = project.get("scenes", [])
    if index < 0 or index >= len(scenes):
        raise IndexError(f"Scene index {index} out of range")
    for s in scenes:
        s["active"] = False
    scenes[index]["active"] = True
    return scenes[index]
