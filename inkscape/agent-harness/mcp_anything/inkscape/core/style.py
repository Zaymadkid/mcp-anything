"""SVG style operations."""
from typing import Optional

LINECAPS = ["butt", "round", "square"]
LINEJOINS = ["miter", "round", "bevel"]


def _get_elem(doc: dict, index: int) -> dict:
    elements = doc.get("elements", [])
    if index < 0 or index >= len(elements):
        raise IndexError(f"Element {index} not found (count={len(elements)})")
    return elements[index]


def set_fill(doc: dict, index: int, color: str, opacity: float = 1.0) -> dict:
    if opacity < 0 or opacity > 1:
        raise ValueError("Opacity must be 0.0-1.0")
    elem = _get_elem(doc, index)
    elem.setdefault("style", {}).update({"fill": color, "fill-opacity": opacity})
    return elem


def set_stroke(
    doc: dict,
    index: int,
    color: str,
    width: float = 1.0,
    opacity: float = 1.0,
) -> dict:
    if width < 0:
        raise ValueError("Stroke width must be non-negative")
    if opacity < 0 or opacity > 1:
        raise ValueError("Opacity must be 0.0-1.0")
    elem = _get_elem(doc, index)
    elem.setdefault("style", {}).update({
        "stroke": color,
        "stroke-width": width,
        "stroke-opacity": opacity,
    })
    return elem


def set_opacity(doc: dict, index: int, opacity: float) -> dict:
    if opacity < 0 or opacity > 1:
        raise ValueError("Opacity must be 0.0-1.0")
    elem = _get_elem(doc, index)
    elem.setdefault("style", {})["opacity"] = opacity
    return elem


def set_fill_none(doc: dict, index: int) -> dict:
    elem = _get_elem(doc, index)
    elem.setdefault("style", {})["fill"] = "none"
    return elem


def set_stroke_dash(doc: dict, index: int, dasharray: str) -> dict:
    elem = _get_elem(doc, index)
    elem.setdefault("style", {})["stroke-dasharray"] = dasharray
    return elem


def set_stroke_linecap(doc: dict, index: int, linecap: str) -> dict:
    if linecap not in LINECAPS:
        raise ValueError(f"Unknown linecap: {linecap}. Valid: {LINECAPS}")
    elem = _get_elem(doc, index)
    elem.setdefault("style", {})["stroke-linecap"] = linecap
    return elem


def set_stroke_linejoin(doc: dict, index: int, linejoin: str) -> dict:
    if linejoin not in LINEJOINS:
        raise ValueError(f"Unknown linejoin: {linejoin}. Valid: {LINEJOINS}")
    elem = _get_elem(doc, index)
    elem.setdefault("style", {})["stroke-linejoin"] = linejoin
    return elem


def set_font_size(doc: dict, index: int, size: float) -> dict:
    if size <= 0:
        raise ValueError("Font size must be positive")
    elem = _get_elem(doc, index)
    elem.setdefault("style", {})["font-size"] = size
    return elem


def set_font_family(doc: dict, index: int, family: str) -> dict:
    elem = _get_elem(doc, index)
    elem.setdefault("style", {})["font-family"] = family
    return elem
