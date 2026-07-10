"""GIMP image operations."""
import time
from typing import Optional

IMAGE_MODES = ["RGB", "RGBA", "L", "LA", "CMYK", "P"]


def create_image(
    width: int = 800,
    height: int = 600,
    mode: str = "RGB",
    background: str = "#ffffff",
    name: str = "untitled",
) -> dict:
    if width <= 0 or height <= 0:
        raise ValueError(f"Invalid dimensions: {width}x{height}")
    if mode not in IMAGE_MODES:
        raise ValueError(f"Unknown mode: {mode}. Must be one of {IMAGE_MODES}")
    return {
        "name": name,
        "width": width,
        "height": height,
        "mode": mode,
        "background": background,
        "created_at": time.time(),
        "layers": [],
        "selections": [],
        "guides": [],
        "history": [],
        "dpi": 72,
    }


def get_image_info(project: dict) -> dict:
    return {
        "name": project.get("name"),
        "width": project.get("width"),
        "height": project.get("height"),
        "mode": project.get("mode"),
        "dpi": project.get("dpi", 72),
        "layer_count": len(project.get("layers", [])),
    }


def resize_image(project: dict, width: int, height: int, resample: str = "LANCZOS") -> dict:
    RESAMPLE_METHODS = ["NEAREST", "BOX", "BILINEAR", "HAMMING", "BICUBIC", "LANCZOS"]
    if resample not in RESAMPLE_METHODS:
        raise ValueError(f"Unknown resample: {resample}")
    if width <= 0 or height <= 0:
        raise ValueError(f"Invalid dimensions: {width}x{height}")
    old_w, old_h = project["width"], project["height"]
    project["width"] = width
    project["height"] = height
    return {"resized_from": f"{old_w}x{old_h}", "resized_to": f"{width}x{height}", "resample": resample}


def crop_image(project: dict, x: int, y: int, width: int, height: int) -> dict:
    if x < 0 or y < 0:
        raise ValueError("Crop origin must be non-negative")
    if width <= 0 or height <= 0:
        raise ValueError("Crop dimensions must be positive")
    if x + width > project["width"] or y + height > project["height"]:
        raise ValueError("Crop region exceeds image bounds")
    old_dims = f"{project['width']}x{project['height']}"
    project["width"] = width
    project["height"] = height
    # Adjust layers
    for layer in project.get("layers", []):
        layer["x"] = max(0, layer.get("x", 0) - x)
        layer["y"] = max(0, layer.get("y", 0) - y)
    return {"cropped_from": old_dims, "cropped_to": f"{width}x{height}", "origin": f"{x},{y}"}


def rotate_image(project: dict, angle: float, expand: bool = False) -> dict:
    old_w, old_h = project["width"], project["height"]
    if expand and angle in (90, 270, -90, -270):
        project["width"], project["height"] = old_h, old_w
    project.setdefault("history", []).append(f"rotate:{angle}")
    return {"rotated_by": angle, "expand": expand, "new_size": f"{project['width']}x{project['height']}"}


def flip_image(project: dict, axis: str) -> dict:
    if axis not in ("horizontal", "vertical"):
        raise ValueError("axis must be 'horizontal' or 'vertical'")
    project.setdefault("history", []).append(f"flip:{axis}")
    return {"flipped": axis}


def flatten_image(project: dict) -> dict:
    """Merge all layers into one."""
    layers = project.get("layers", [])
    if not layers:
        return {"flattened": 0}
    project["layers"] = [
        {
            "name": "Background",
            "index": 0,
            "type": "raster",
            "opacity": 100,
            "mode": "normal",
            "visible": True,
            "x": 0,
            "y": 0,
            "width": project["width"],
            "height": project["height"],
        }
    ]
    return {"flattened": len(layers), "merged_into": "Background"}


def scale_canvas(project: dict, width: int, height: int, anchor: str = "center") -> dict:
    ANCHORS = [
        "center", "top-left", "top-right", "bottom-left", "bottom-right",
        "top", "bottom", "left", "right",
    ]
    if anchor not in ANCHORS:
        raise ValueError(f"Unknown anchor: {anchor}")
    old = f"{project['width']}x{project['height']}"
    project["width"] = width
    project["height"] = height
    return {"from": old, "to": f"{width}x{height}", "anchor": anchor}


def set_dpi(project: dict, dpi: int) -> dict:
    if dpi <= 0:
        raise ValueError("DPI must be positive")
    old_dpi = project.get("dpi", 72)
    project["dpi"] = dpi
    return {"dpi_changed": True, "from": old_dpi, "to": dpi}
