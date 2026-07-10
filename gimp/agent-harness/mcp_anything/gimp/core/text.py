"""GIMP text operations."""
from typing import Optional


def add_text_layer(
    project: dict,
    text: str,
    x: int = 0,
    y: int = 0,
    font: str = "Sans",
    size: int = 24,
    color: str = "#000000",
    antialias: bool = True,
    name: Optional[str] = None,
) -> dict:
    if not text:
        raise ValueError("Text cannot be empty")
    if size <= 0:
        raise ValueError("Font size must be positive")
    layers = project.setdefault("layers", [])
    idx = len(layers)
    layer = {
        "index": idx,
        "name": name or f"Text: {text[:20]}",
        "type": "text",
        "text": text,
        "font": font,
        "size": size,
        "color": color,
        "antialias": antialias,
        "x": x,
        "y": y,
        "width": len(text) * size // 2,  # approximate
        "height": size + 4,
        "opacity": 100,
        "mode": "normal",
        "visible": True,
        "locked": False,
        "filters": [],
    }
    layers.append(layer)
    return layer


def set_text_content(project: dict, layer_index: int, text: str) -> dict:
    from .layers import get_layer
    layer = get_layer(project, layer_index)
    if layer.get("type") != "text":
        raise ValueError(f"Layer {layer_index} is not a text layer")
    layer["text"] = text
    return layer


def set_text_font(project: dict, layer_index: int, font: str, size: Optional[int] = None) -> dict:
    from .layers import get_layer
    layer = get_layer(project, layer_index)
    if layer.get("type") != "text":
        raise ValueError(f"Layer {layer_index} is not a text layer")
    layer["font"] = font
    if size is not None:
        if size <= 0:
            raise ValueError("Font size must be positive")
        layer["size"] = size
    return layer


def set_text_color(project: dict, layer_index: int, color: str) -> dict:
    from .layers import get_layer
    layer = get_layer(project, layer_index)
    if layer.get("type") != "text":
        raise ValueError(f"Layer {layer_index} is not a text layer")
    layer["color"] = color
    return layer
