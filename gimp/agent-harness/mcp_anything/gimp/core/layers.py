"""GIMP layer operations."""
import copy
from typing import Optional

BLEND_MODES = [
    "normal", "multiply", "screen", "overlay", "darken", "lighten",
    "color-dodge", "color-burn", "hard-light", "soft-light",
    "difference", "exclusion", "hue", "saturation", "color", "luminosity",
]


def add_layer(
    project: dict,
    name: Optional[str] = None,
    layer_type: str = "raster",
    width: Optional[int] = None,
    height: Optional[int] = None,
    x: int = 0,
    y: int = 0,
    opacity: int = 100,
    mode: str = "normal",
) -> dict:
    if mode not in BLEND_MODES:
        raise ValueError(f"Unknown blend mode: {mode}")
    if opacity < 0 or opacity > 100:
        raise ValueError("Opacity must be 0-100")
    layers = project.setdefault("layers", [])
    idx = len(layers)
    layer = {
        "index": idx,
        "name": name or f"Layer {idx}",
        "type": layer_type,
        "width": width or project["width"],
        "height": height or project["height"],
        "x": x,
        "y": y,
        "opacity": opacity,
        "mode": mode,
        "visible": True,
        "locked": False,
        "fill": None,
        "text": None,
        "filters": [],
    }
    layers.append(layer)
    return layer


def remove_layer(project: dict, index: int) -> dict:
    layers = project.get("layers", [])
    if index < 0 or index >= len(layers):
        raise IndexError(f"Layer index {index} out of range")
    removed = layers.pop(index)
    for i, layer in enumerate(layers):
        layer["index"] = i
    return removed


def get_layer(project: dict, index: int) -> dict:
    layers = project.get("layers", [])
    if index < 0 or index >= len(layers):
        raise IndexError(f"Layer index {index} out of range")
    return layers[index]


def list_layers(project: dict) -> list:
    return project.get("layers", [])


def set_layer_opacity(project: dict, index: int, opacity: int) -> dict:
    if opacity < 0 or opacity > 100:
        raise ValueError("Opacity must be 0-100")
    layer = get_layer(project, index)
    layer["opacity"] = opacity
    return layer


def set_layer_mode(project: dict, index: int, mode: str) -> dict:
    if mode not in BLEND_MODES:
        raise ValueError(f"Unknown blend mode: {mode}")
    layer = get_layer(project, index)
    layer["mode"] = mode
    return layer


def set_layer_visibility(project: dict, index: int, visible: bool) -> dict:
    layer = get_layer(project, index)
    layer["visible"] = visible
    return layer


def duplicate_layer(project: dict, index: int) -> dict:
    original = get_layer(project, index)
    dup = copy.deepcopy(original)
    layers = project.get("layers", [])
    dup["index"] = len(layers)
    dup["name"] = f"{original['name']} copy"
    layers.append(dup)
    return dup


def merge_visible(project: dict) -> dict:
    layers = project.get("layers", [])
    visible = [l for l in layers if l.get("visible", True)]
    hidden = [l for l in layers if not l.get("visible", True)]
    merged_layer = {
        "index": 0,
        "name": "Merged",
        "type": "raster",
        "width": project["width"],
        "height": project["height"],
        "x": 0,
        "y": 0,
        "opacity": 100,
        "mode": "normal",
        "visible": True,
        "locked": False,
        "fill": None,
        "text": None,
        "filters": [],
    }
    project["layers"] = hidden + [merged_layer]
    for i, l in enumerate(project["layers"]):
        l["index"] = i
    return {"merged": len(visible), "remaining": len(project["layers"])}


def reorder_layer(project: dict, from_index: int, to_index: int) -> list:
    layers = project.get("layers", [])
    if from_index < 0 or from_index >= len(layers):
        raise IndexError(f"from_index {from_index} out of range")
    if to_index < 0 or to_index >= len(layers):
        raise IndexError(f"to_index {to_index} out of range")
    layer = layers.pop(from_index)
    layers.insert(to_index, layer)
    for i, l in enumerate(layers):
        l["index"] = i
    return layers


def lock_layer(project: dict, index: int, locked: bool = True) -> dict:
    layer = get_layer(project, index)
    layer["locked"] = locked
    return layer
