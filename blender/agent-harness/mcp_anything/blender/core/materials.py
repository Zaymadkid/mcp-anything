"""Blender material operations."""
from typing import Optional

def create_material(
    project: dict,
    name: str = "Material",
    color: Optional[list] = None,
    metallic: float = 0.0,
    roughness: float = 0.5,
    specular: float = 0.5,
    alpha: float = 1.0,
) -> dict:
    materials = project.setdefault("materials", [])
    idx = len(materials)
    mat = {
        "index": idx,
        "name": name or f"Material.{idx:03d}",
        "color": color or [0.8, 0.8, 0.8, 1.0],
        "metallic": metallic,
        "roughness": roughness,
        "specular": specular,
        "alpha": alpha,
        "emission_color": [0.0, 0.0, 0.0, 1.0],
        "emission_strength": 0.0,
    }
    materials.append(mat)
    return mat

def assign_material(project: dict, material_index: int, object_index: int) -> dict:
    materials = project.get("materials", [])
    objects = project.get("objects", [])
    if material_index < 0 or material_index >= len(materials):
        raise IndexError(f"Material index {material_index} out of range")
    if object_index < 0 or object_index >= len(objects):
        raise IndexError(f"Object index {object_index} out of range")
    objects[object_index]["material_index"] = material_index
    return {
        "object": objects[object_index]["name"],
        "material": materials[material_index]["name"],
    }

def list_materials(project: dict) -> list:
    return project.get("materials", [])
