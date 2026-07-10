"""GIMP filter operations."""
from typing import Optional

FILTERS = {
    "gaussian_blur": {"radius": 2.0},
    "motion_blur": {"angle": 0.0, "length": 10},
    "sharpen": {"amount": 50},
    "unsharp_mask": {"radius": 2.0, "amount": 0.5, "threshold": 0},
    "brightness_contrast": {"brightness": 0, "contrast": 0},
    "hue_saturation": {"hue": 0, "saturation": 0, "lightness": 0},
    "curves": {"channel": "all"},
    "levels": {
        "channel": "all",
        "input_min": 0,
        "input_max": 255,
        "gamma": 1.0,
        "output_min": 0,
        "output_max": 255,
    },
    "color_balance": {
        "shadows": [0, 0, 0],
        "midtones": [0, 0, 0],
        "highlights": [0, 0, 0],
    },
    "invert": {},
    "desaturate": {"mode": "luminosity"},
    "posterize": {"levels": 4},
    "threshold": {"value": 127},
    "edge_detect": {"algorithm": "sobel", "amount": 1.0},
    "emboss": {"azimuth": 315.0, "elevation": 45.0, "depth": 7},
    "noise_reduction": {"iterations": 1},
    "add_noise": {"type": "gaussian", "amount": 25},
    "pixelize": {"width": 10, "height": 10},
    "vignette": {"radius": 0.8, "softness": 0.5},
}


def apply_filter(project: dict, layer_index: int, filter_name: str, **params) -> dict:
    if filter_name not in FILTERS:
        raise ValueError(f"Unknown filter: {filter_name}. Available: {list(FILTERS)}")
    from .layers import get_layer
    layer = get_layer(project, layer_index)
    defaults = dict(FILTERS[filter_name])
    defaults.update(params)
    entry = {"filter": filter_name, "params": defaults}
    layer.setdefault("filters", []).append(entry)
    return {"applied": filter_name, "layer": layer["name"], "params": defaults}


def remove_filter(project: dict, layer_index: int, filter_index: int) -> dict:
    from .layers import get_layer
    layer = get_layer(project, layer_index)
    filters = layer.get("filters", [])
    if filter_index < 0 or filter_index >= len(filters):
        raise IndexError(f"Filter index {filter_index} out of range")
    removed = filters.pop(filter_index)
    return {"removed": removed["filter"], "layer": layer["name"]}


def list_filters() -> list:
    return list(FILTERS.keys())


def list_layer_filters(project: dict, layer_index: int) -> list:
    from .layers import get_layer
    return get_layer(project, layer_index).get("filters", [])


def adjust_brightness_contrast(
    project: dict, layer_index: int, brightness: int = 0, contrast: int = 0
) -> dict:
    if not (-127 <= brightness <= 127):
        raise ValueError("Brightness must be -127 to 127")
    if not (-127 <= contrast <= 127):
        raise ValueError("Contrast must be -127 to 127")
    return apply_filter(project, layer_index, "brightness_contrast", brightness=brightness, contrast=contrast)


def adjust_hue_saturation(
    project: dict, layer_index: int, hue: int = 0, saturation: int = 0, lightness: int = 0
) -> dict:
    if not (-180 <= hue <= 180):
        raise ValueError("Hue must be -180 to 180")
    return apply_filter(project, layer_index, "hue_saturation", hue=hue, saturation=saturation, lightness=lightness)


def blur(project: dict, layer_index: int, radius: float = 2.0) -> dict:
    if radius <= 0:
        raise ValueError("Radius must be positive")
    return apply_filter(project, layer_index, "gaussian_blur", radius=radius)


def sharpen(project: dict, layer_index: int, amount: int = 50) -> dict:
    if not (0 <= amount <= 100):
        raise ValueError("Amount must be 0-100")
    return apply_filter(project, layer_index, "sharpen", amount=amount)
