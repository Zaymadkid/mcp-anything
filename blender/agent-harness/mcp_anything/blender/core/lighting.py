"""Blender camera and lighting operations."""
from typing import Optional

CAMERA_TYPES = ["PERSP", "ORTHO", "PANO"]
LIGHT_TYPES = ["POINT", "SUN", "SPOT", "AREA"]


def add_camera(
    project: dict,
    name: Optional[str] = None,
    camera_type: str = "PERSP",
    location: Optional[list] = None,
    rotation: Optional[list] = None,
    focal_length: float = 50.0,
    set_active: bool = True,
) -> dict:
    if camera_type not in CAMERA_TYPES:
        raise ValueError(f"Unknown camera type: {camera_type}. Must be one of {CAMERA_TYPES}")
    if focal_length <= 0:
        raise ValueError("Focal length must be positive")
    cameras = project.setdefault("cameras", [])
    idx = len(cameras)
    cam = {
        "index": idx,
        "name": name or f"Camera.{idx:03d}",
        "type": camera_type,
        "location": location or [0.0, -10.0, 5.0],
        "rotation": rotation or [60.0, 0.0, 0.0],
        "focal_length": focal_length,
        "active": False,
    }
    cameras.append(cam)
    if set_active:
        for c in cameras:
            c["active"] = False
        cam["active"] = True
    return cam


def add_light(
    project: dict,
    light_type: str = "POINT",
    name: Optional[str] = None,
    location: Optional[list] = None,
    energy: float = 1000.0,
    color: Optional[list] = None,
) -> dict:
    if light_type not in LIGHT_TYPES:
        raise ValueError(f"Unknown light type: {light_type}. Must be one of {LIGHT_TYPES}")
    if energy < 0:
        raise ValueError("Energy must be non-negative")
    lights = project.setdefault("lights", [])
    idx = len(lights)
    light = {
        "index": idx,
        "name": name or f"{light_type.title()}.{idx:03d}",
        "type": light_type,
        "location": location or [0.0, 0.0, 5.0],
        "energy": energy,
        "color": color or [1.0, 1.0, 1.0],
    }
    lights.append(light)
    return light


def list_cameras(project: dict) -> list:
    return project.get("cameras", [])


def list_lights(project: dict) -> list:
    return project.get("lights", [])


def get_active_camera(project: dict) -> Optional[dict]:
    for cam in project.get("cameras", []):
        if cam.get("active"):
            return cam
    return None


def set_active_camera(project: dict, index: int) -> dict:
    cameras = project.get("cameras", [])
    if index < 0 or index >= len(cameras):
        raise IndexError(f"Camera index {index} out of range (0-{len(cameras) - 1})")
    for cam in cameras:
        cam["active"] = False
    cameras[index]["active"] = True
    return cameras[index]


def remove_camera(project: dict, index: int) -> dict:
    cameras = project.get("cameras", [])
    if index < 0 or index >= len(cameras):
        raise IndexError(f"Camera index {index} out of range (0-{len(cameras) - 1})")
    removed = cameras.pop(index)
    for i, c in enumerate(cameras):
        c["index"] = i
    return removed


def remove_light(project: dict, index: int) -> dict:
    lights = project.get("lights", [])
    if index < 0 or index >= len(lights):
        raise IndexError(f"Light index {index} out of range (0-{len(lights) - 1})")
    removed = lights.pop(index)
    for i, lt in enumerate(lights):
        lt["index"] = i
    return removed


def set_light_energy(project: dict, index: int, energy: float) -> dict:
    if energy < 0:
        raise ValueError("Energy must be non-negative")
    lights = project.get("lights", [])
    if index < 0 or index >= len(lights):
        raise IndexError(f"Light index {index} out of range (0-{len(lights) - 1})")
    lights[index]["energy"] = energy
    return lights[index]


def set_light_color(project: dict, index: int, color: list) -> dict:
    if len(color) not in (3, 4):
        raise ValueError("Color must be [R, G, B] or [R, G, B, A]")
    lights = project.get("lights", [])
    if index < 0 or index >= len(lights):
        raise IndexError(f"Light index {index} out of range (0-{len(lights) - 1})")
    lights[index]["color"] = color
    return lights[index]
