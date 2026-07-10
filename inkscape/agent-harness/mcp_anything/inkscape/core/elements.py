"""SVG element creation."""
import copy
from typing import Optional


def _next_index(doc: dict) -> int:
    return len(doc.get("elements", []))


def _add_element(doc: dict, elem: dict) -> dict:
    doc.setdefault("elements", []).append(elem)
    return elem


def add_rect(
    doc: dict,
    x: float = 0,
    y: float = 0,
    width: float = 100,
    height: float = 100,
    rx: float = 0,
    ry: float = 0,
    id: Optional[str] = None,
) -> dict:
    if width <= 0 or height <= 0:
        raise ValueError("Rect dimensions must be positive")
    if rx < 0 or ry < 0:
        raise ValueError("Corner radius must be non-negative")
    idx = _next_index(doc)
    elem = {
        "index": idx,
        "type": "rect",
        "id": id or f"rect{idx}",
        "x": x,
        "y": y,
        "width": width,
        "height": height,
        "rx": rx,
        "ry": ry,
        "style": {},
        "transform": None,
        "group": None,
    }
    return _add_element(doc, elem)


def add_circle(
    doc: dict,
    cx: float = 0,
    cy: float = 0,
    r: float = 50,
    id: Optional[str] = None,
) -> dict:
    if r <= 0:
        raise ValueError("Radius must be positive")
    idx = _next_index(doc)
    elem = {
        "index": idx,
        "type": "circle",
        "id": id or f"circle{idx}",
        "cx": cx,
        "cy": cy,
        "r": r,
        "style": {},
        "transform": None,
        "group": None,
    }
    return _add_element(doc, elem)


def add_ellipse(
    doc: dict,
    cx: float = 0,
    cy: float = 0,
    rx: float = 100,
    ry: float = 50,
    id: Optional[str] = None,
) -> dict:
    if rx <= 0 or ry <= 0:
        raise ValueError("Ellipse radii must be positive")
    idx = _next_index(doc)
    elem = {
        "index": idx,
        "type": "ellipse",
        "id": id or f"ellipse{idx}",
        "cx": cx,
        "cy": cy,
        "rx": rx,
        "ry": ry,
        "style": {},
        "transform": None,
        "group": None,
    }
    return _add_element(doc, elem)


def add_line(
    doc: dict,
    x1: float = 0,
    y1: float = 0,
    x2: float = 100,
    y2: float = 100,
    id: Optional[str] = None,
) -> dict:
    idx = _next_index(doc)
    elem = {
        "index": idx,
        "type": "line",
        "id": id or f"line{idx}",
        "x1": x1,
        "y1": y1,
        "x2": x2,
        "y2": y2,
        "style": {},
        "transform": None,
        "group": None,
    }
    return _add_element(doc, elem)


def add_path(doc: dict, d: str, id: Optional[str] = None) -> dict:
    if not d:
        raise ValueError("Path data cannot be empty")
    idx = _next_index(doc)
    elem = {
        "index": idx,
        "type": "path",
        "id": id or f"path{idx}",
        "d": d,
        "style": {},
        "transform": None,
        "group": None,
    }
    return _add_element(doc, elem)


def add_text(
    doc: dict,
    x: float = 0,
    y: float = 0,
    text: str = "",
    font_family: str = "sans-serif",
    font_size: float = 16,
    id: Optional[str] = None,
) -> dict:
    if not text:
        raise ValueError("Text content cannot be empty")
    if font_size <= 0:
        raise ValueError("Font size must be positive")
    idx = _next_index(doc)
    elem = {
        "index": idx,
        "type": "text",
        "id": id or f"text{idx}",
        "x": x,
        "y": y,
        "text": text,
        "font_family": font_family,
        "font_size": font_size,
        "style": {},
        "transform": None,
        "group": None,
    }
    return _add_element(doc, elem)


def add_polygon(doc: dict, points: str, id: Optional[str] = None) -> dict:
    """points: 'x1,y1 x2,y2 x3,y3 ...'"""
    if not points:
        raise ValueError("Points cannot be empty")
    idx = _next_index(doc)
    elem = {
        "index": idx,
        "type": "polygon",
        "id": id or f"polygon{idx}",
        "points": points,
        "style": {},
        "transform": None,
        "group": None,
    }
    return _add_element(doc, elem)


def duplicate_element(doc: dict, index: int) -> dict:
    elements = doc.get("elements", [])
    if index < 0 or index >= len(elements):
        raise IndexError(f"Element {index} not found")
    dup = copy.deepcopy(elements[index])
    dup["index"] = _next_index(doc)
    dup["id"] = f"{elements[index]['id']}_copy"
    doc.setdefault("elements", []).append(dup)
    return dup
