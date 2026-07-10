"""Blender animation and keyframe operations."""
from typing import Optional

INTERPOLATION_TYPES = [
    "CONSTANT", "LINEAR", "BEZIER", "SINE", "QUAD", "CUBIC",
    "QUART", "QUINT", "EXPO", "CIRC", "BACK", "BOUNCE", "ELASTIC",
]


def set_frame_range(project: dict, start: int, end: int) -> dict:
    if start >= end:
        raise ValueError(
            f"Frame start ({start}) must be less than end ({end})"
        )
    anim = project.setdefault("animation", {})
    anim["frame_start"] = start
    anim["frame_end"] = end
    return anim


def get_frame_range(project: dict) -> dict:
    return project.get("animation", {"frame_start": 1, "frame_end": 250})


def set_fps(project: dict, fps: int) -> dict:
    if fps <= 0:
        raise ValueError("FPS must be positive")
    anim = project.setdefault("animation", {})
    anim["fps"] = fps
    return {"fps": fps}


def add_keyframe(
    project: dict,
    object_index: int,
    frame: int,
    prop: str,
    value,
    interpolation: str = "BEZIER",
) -> dict:
    if interpolation not in INTERPOLATION_TYPES:
        raise ValueError(
            f"Unknown interpolation: {interpolation}. Must be one of {INTERPOLATION_TYPES}"
        )
    objects = project.get("objects", [])
    if object_index < 0 or object_index >= len(objects):
        raise IndexError(
            f"Object index {object_index} out of range (0-{len(objects) - 1})"
        )
    keyframes = project.setdefault("keyframes", {})
    obj_key = str(object_index)
    kfs = keyframes.setdefault(obj_key, [])
    kf = {
        "frame": frame,
        "property": prop,
        "value": value,
        "interpolation": interpolation,
    }
    kfs.append(kf)
    return kf


def remove_keyframe(
    project: dict,
    object_index: int,
    frame: int,
    prop: Optional[str] = None,
) -> list:
    keyframes = project.get("keyframes", {})
    obj_key = str(object_index)
    kfs = keyframes.get(obj_key, [])
    if prop:
        removed = [
            kf for kf in kfs
            if kf["frame"] == frame and kf["property"] == prop
        ]
        keyframes[obj_key] = [
            kf for kf in kfs
            if not (kf["frame"] == frame and kf["property"] == prop)
        ]
    else:
        removed = [kf for kf in kfs if kf["frame"] == frame]
        keyframes[obj_key] = [kf for kf in kfs if kf["frame"] != frame]
    return removed


def list_keyframes(
    project: dict,
    object_index: int,
    prop: Optional[str] = None,
) -> list:
    keyframes = project.get("keyframes", {}).get(str(object_index), [])
    if prop:
        return [kf for kf in keyframes if kf["property"] == prop]
    return keyframes


def get_total_frames(project: dict) -> int:
    anim = project.get("animation", {})
    return anim.get("frame_end", 250) - anim.get("frame_start", 1) + 1
