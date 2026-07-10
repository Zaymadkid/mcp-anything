"""OBS Studio scene management."""
import time
import copy
from typing import Optional


def create_scene(state: dict, name: str) -> dict:
    if not name:
        raise ValueError("Scene name cannot be empty")
    scenes = state.setdefault("scenes", [])
    if any(s["name"] == name for s in scenes):
        raise ValueError(f"Scene '{name}' already exists")
    idx = len(scenes)
    scene = {
        "index": idx,
        "name": name,
        "sources": [],
        "filters": [],
        "created_at": time.time(),
    }
    scenes.append(scene)
    if not state.get("active_scene"):
        state["active_scene"] = name
    return scene


def get_scene(state: dict, name: str) -> dict:
    for scene in state.get("scenes", []):
        if scene["name"] == name:
            return scene
    raise KeyError(f"Scene '{name}' not found")


def list_scenes(state: dict) -> list:
    return state.get("scenes", [])


def remove_scene(state: dict, name: str) -> dict:
    scenes = state.get("scenes", [])
    for i, scene in enumerate(scenes):
        if scene["name"] == name:
            removed = scenes.pop(i)
            for j, s in enumerate(scenes):
                s["index"] = j
            if state.get("active_scene") == name:
                state["active_scene"] = scenes[0]["name"] if scenes else None
            return removed
    raise KeyError(f"Scene '{name}' not found")


def switch_scene(state: dict, name: str) -> dict:
    scene = get_scene(state, name)
    old = state.get("active_scene")
    state["active_scene"] = name
    return {"switched_from": old, "switched_to": name, "scene": scene}


def get_active_scene(state: dict) -> Optional[str]:
    return state.get("active_scene")


def rename_scene(state: dict, old_name: str, new_name: str) -> dict:
    if not new_name:
        raise ValueError("New name cannot be empty")
    scene = get_scene(state, old_name)
    if any(s["name"] == new_name for s in state.get("scenes", []) if s["name"] != old_name):
        raise ValueError(f"Scene '{new_name}' already exists")
    scene["name"] = new_name
    if state.get("active_scene") == old_name:
        state["active_scene"] = new_name
    return scene


def duplicate_scene(state: dict, name: str, new_name: str) -> dict:
    original = get_scene(state, name)
    if any(s["name"] == new_name for s in state.get("scenes", [])):
        raise ValueError(f"Scene '{new_name}' already exists")
    dup = copy.deepcopy(original)
    dup["name"] = new_name
    dup["index"] = len(state.get("scenes", []))
    state.setdefault("scenes", []).append(dup)
    return dup
