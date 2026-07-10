"""GIMP selection operations."""
from typing import Optional

SELECTION_MODES = ["replace", "add", "subtract", "intersect"]


def _validate_bounds(project: dict, x: int, y: int, width: int, height: int):
    if x < 0 or y < 0:
        raise ValueError("Selection origin must be non-negative")
    if width <= 0 or height <= 0:
        raise ValueError("Selection dimensions must be positive")
    if x + width > project["width"] or y + height > project["height"]:
        raise ValueError("Selection exceeds image bounds")


def select_rectangle(
    project: dict,
    x: int,
    y: int,
    width: int,
    height: int,
    feather: float = 0.0,
    mode: str = "replace",
) -> dict:
    _validate_bounds(project, x, y, width, height)
    if mode not in SELECTION_MODES:
        raise ValueError(f"Unknown mode: {mode}")
    sel = {
        "type": "rectangle",
        "x": x,
        "y": y,
        "width": width,
        "height": height,
        "feather": feather,
        "mode": mode,
    }
    project["selections"] = [sel]
    return sel


def select_ellipse(
    project: dict,
    x: int,
    y: int,
    width: int,
    height: int,
    feather: float = 0.0,
    mode: str = "replace",
) -> dict:
    _validate_bounds(project, x, y, width, height)
    if mode not in SELECTION_MODES:
        raise ValueError(f"Unknown mode: {mode}")
    sel = {
        "type": "ellipse",
        "x": x,
        "y": y,
        "width": width,
        "height": height,
        "feather": feather,
        "mode": mode,
    }
    project["selections"] = [sel]
    return sel


def select_all(project: dict) -> dict:
    sel = {
        "type": "all",
        "x": 0,
        "y": 0,
        "width": project["width"],
        "height": project["height"],
    }
    project["selections"] = [sel]
    return sel


def select_none(project: dict) -> dict:
    project["selections"] = []
    return {"selected": False}


def invert_selection(project: dict) -> dict:
    sels = project.get("selections", [])
    if not sels:
        return select_all(project)
    project["selections"] = [{"type": "inverted", "original": sels}]
    return {"inverted": True, "original_count": len(sels)}


def grow_selection(project: dict, pixels: int) -> dict:
    if pixels <= 0:
        raise ValueError("Pixels must be positive")
    sels = project.get("selections", [])
    if not sels:
        raise RuntimeError("No active selection to grow")
    for sel in sels:
        sel["feather"] = sel.get("feather", 0) + pixels
    return {"grown_by": pixels}


def shrink_selection(project: dict, pixels: int) -> dict:
    if pixels <= 0:
        raise ValueError("Pixels must be positive")
    sels = project.get("selections", [])
    if not sels:
        raise RuntimeError("No active selection to shrink")
    return {"shrunk_by": pixels}


def feather_selection(project: dict, radius: float) -> dict:
    if radius < 0:
        raise ValueError("Radius must be non-negative")
    sels = project.get("selections", [])
    if not sels:
        raise RuntimeError("No active selection to feather")
    for sel in sels:
        sel["feather"] = radius
    return {"feathered": radius}
