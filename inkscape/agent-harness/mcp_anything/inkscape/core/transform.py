"""SVG transform operations."""
from typing import Optional


def _get_elem(doc: dict, index: int) -> dict:
    elements = doc.get("elements", [])
    if index < 0 or index >= len(elements):
        raise IndexError(f"Element {index} not found (count={len(elements)})")
    return elements[index]


def translate(doc: dict, index: int, dx: float = 0, dy: float = 0) -> dict:
    elem = _get_elem(doc, index)
    current = elem.get("transform") or ""
    new_t = f"translate({dx},{dy})"
    elem["transform"] = (current + " " + new_t).strip() if current else new_t
    return elem


def scale_element(doc: dict, index: int, sx: float = 1.0, sy: Optional[float] = None) -> dict:
    if sx == 0:
        raise ValueError("Scale cannot be zero")
    elem = _get_elem(doc, index)
    sy_val = sy if sy is not None else sx
    current = elem.get("transform") or ""
    new_t = f"scale({sx},{sy_val})"
    elem["transform"] = (current + " " + new_t).strip() if current else new_t
    return elem


def rotate_element(
    doc: dict,
    index: int,
    angle: float,
    cx: Optional[float] = None,
    cy: Optional[float] = None,
) -> dict:
    elem = _get_elem(doc, index)
    current = elem.get("transform") or ""
    if cx is not None and cy is not None:
        transform_str = f"rotate({angle},{cx},{cy})"
    else:
        transform_str = f"rotate({angle})"
    elem["transform"] = (current + " " + transform_str).strip() if current else transform_str
    return elem


def reset_transform(doc: dict, index: int) -> dict:
    elem = _get_elem(doc, index)
    elem["transform"] = None
    return elem


def flip_horizontal(doc: dict, index: int) -> dict:
    return scale_element(doc, index, sx=-1, sy=1)


def flip_vertical(doc: dict, index: int) -> dict:
    return scale_element(doc, index, sx=1, sy=-1)


def skew_x(doc: dict, index: int, angle: float) -> dict:
    elem = _get_elem(doc, index)
    current = elem.get("transform") or ""
    new_t = f"skewX({angle})"
    elem["transform"] = (current + " " + new_t).strip() if current else new_t
    return elem


def skew_y(doc: dict, index: int, angle: float) -> dict:
    elem = _get_elem(doc, index)
    current = elem.get("transform") or ""
    new_t = f"skewY({angle})"
    elem["transform"] = (current + " " + new_t).strip() if current else new_t
    return elem
