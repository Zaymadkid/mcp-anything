"""Unity GameObject management."""
from typing import Optional

PRIMITIVE_TYPES = ["cube", "sphere", "capsule", "cylinder", "plane", "quad", "empty"]
BUILT_IN_TAGS = ["Untagged", "Respawn", "Finish", "EditorOnly", "MainCamera", "Player", "GameController"]

def create_gameobject(scene: dict, name: str, primitive: str = "empty",
                      tag: str = "Untagged", position: Optional[list] = None,
                      rotation: Optional[list] = None, scale: Optional[list] = None) -> dict:
    if primitive not in PRIMITIVE_TYPES:
        raise ValueError(f"Unknown primitive: {primitive}. Must be one of {PRIMITIVE_TYPES}")
    if not name:
        raise ValueError("GameObject name cannot be empty")
    gos = scene.setdefault("gameobjects", [])
    idx = len(gos)
    go = {
        "index": idx, "name": name, "primitive": primitive, "tag": tag,
        "active": True,
        "transform": {
            "position": position or [0.0, 0.0, 0.0],
            "rotation": rotation or [0.0, 0.0, 0.0],
            "scale": scale or [1.0, 1.0, 1.0],
        },
        "components": [], "children": [],
    }
    gos.append(go)
    return go

def list_gameobjects(scene: dict) -> list:
    return scene.get("gameobjects", [])

def get_gameobject(scene: dict, index: int) -> dict:
    gos = scene.get("gameobjects", [])
    if index < 0 or index >= len(gos):
        raise IndexError(f"GameObject index {index} out of range")
    return gos[index]

def remove_gameobject(scene: dict, index: int) -> dict:
    gos = scene.get("gameobjects", [])
    if index < 0 or index >= len(gos):
        raise IndexError(f"GameObject index {index} out of range")
    removed = gos.pop(index)
    for i, g in enumerate(gos):
        g["index"] = i
    return removed

def set_transform(scene: dict, go_index: int, position: Optional[list] = None,
                  rotation: Optional[list] = None, scale: Optional[list] = None) -> dict:
    go = get_gameobject(scene, go_index)
    if position:
        go["transform"]["position"] = position
    if rotation:
        go["transform"]["rotation"] = rotation
    if scale:
        go["transform"]["scale"] = scale
    return go

def set_active(scene: dict, go_index: int, active: bool) -> dict:
    go = get_gameobject(scene, go_index)
    go["active"] = active
    return go

def set_tag(scene: dict, go_index: int, tag: str) -> dict:
    go = get_gameobject(scene, go_index)
    go["tag"] = tag
    return go
