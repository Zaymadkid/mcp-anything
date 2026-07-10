"""Blender object operations."""
from typing import Optional

MESH_TYPES = ["cube", "sphere", "cylinder", "cone", "plane", "torus", "monkey", "empty"]

def _default_mesh_params(mesh_type: str) -> dict:
    defaults = {
        "cube": {"size": 2.0},
        "sphere": {"radius": 1.0, "segments": 32, "rings": 16},
        "cylinder": {"radius": 1.0, "depth": 2.0, "vertices": 32},
        "cone": {"radius1": 1.0, "radius2": 0.0, "depth": 2.0, "vertices": 32},
        "plane": {"size": 2.0},
        "torus": {"major_radius": 1.0, "minor_radius": 0.25, "major_segments": 48, "minor_segments": 12},
        "monkey": {},
        "empty": {"empty_display_type": "PLAIN_AXES", "empty_display_size": 1.0},
    }
    return defaults.get(mesh_type, {})

def add_object(
    project: dict,
    mesh_type: str,
    name: Optional[str] = None,
    location: Optional[list] = None,
    rotation: Optional[list] = None,
    scale: Optional[list] = None,
    mesh_params: Optional[dict] = None,
) -> dict:
    if mesh_type not in MESH_TYPES:
        raise ValueError(f"Unknown mesh type: {mesh_type}. Must be one of {MESH_TYPES}")
    
    objects = project.setdefault("objects", [])
    idx = len(objects)
    obj_name = name or f"{mesh_type.capitalize()}.{idx:03d}"
    
    params = _default_mesh_params(mesh_type)
    if mesh_params:
        params.update(mesh_params)
    
    obj = {
        "index": idx,
        "name": obj_name,
        "mesh_type": mesh_type,
        "location": location or [0.0, 0.0, 0.0],
        "rotation": rotation or [0.0, 0.0, 0.0],
        "scale": scale or [1.0, 1.0, 1.0],
        "mesh_params": params,
        "material_index": None,
        "modifiers": [],
        "visible": True,
    }
    objects.append(obj)
    return obj

def remove_object(project: dict, index: int) -> dict:
    objects = project.get("objects", [])
    if index < 0 or index >= len(objects):
        raise IndexError(f"Object index {index} out of range (0-{len(objects)-1})")
    removed = objects.pop(index)
    # Re-index
    for i, obj in enumerate(objects):
        obj["index"] = i
    return removed

def list_objects(project: dict) -> list:
    return project.get("objects", [])

def get_object(project: dict, index: int) -> dict:
    objects = project.get("objects", [])
    if index < 0 or index >= len(objects):
        raise IndexError(f"Object index {index} out of range")
    return objects[index]

def transform_object(
    project: dict,
    index: int,
    translate: Optional[list] = None,
    rotate: Optional[list] = None,
    scale: Optional[list] = None,
) -> dict:
    obj = get_object(project, index)
    if translate:
        obj["location"] = [obj["location"][i] + translate[i] for i in range(3)]
    if rotate:
        obj["rotation"] = [obj["rotation"][i] + rotate[i] for i in range(3)]
    if scale:
        obj["scale"] = [obj["scale"][i] * scale[i] for i in range(3)]
    return obj
