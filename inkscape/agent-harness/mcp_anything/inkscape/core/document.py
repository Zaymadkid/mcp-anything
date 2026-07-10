"""SVG document operations."""
import time
from typing import Optional

UNITS = ["px", "mm", "cm", "in", "pt"]


def create_document(
    width: float = 800.0,
    height: float = 600.0,
    units: str = "px",
    name: str = "untitled",
) -> dict:
    if units not in UNITS:
        raise ValueError(f"Unknown units: {units}. Valid: {UNITS}")
    if width <= 0 or height <= 0:
        raise ValueError("Document dimensions must be positive")
    return {
        "name": name,
        "width": width,
        "height": height,
        "units": units,
        "created_at": time.time(),
        "elements": [],
        "defs": [],
        "groups": [],
        "viewBox": f"0 0 {width} {height}",
        "namespace": "http://www.w3.org/2000/svg",
    }


def get_document_info(doc: dict) -> dict:
    return {
        "name": doc.get("name"),
        "width": doc.get("width"),
        "height": doc.get("height"),
        "units": doc.get("units"),
        "viewBox": doc.get("viewBox"),
        "element_count": len(doc.get("elements", [])),
        "group_count": len(doc.get("groups", [])),
    }


def set_canvas(doc: dict, width: float, height: float) -> dict:
    if width <= 0 or height <= 0:
        raise ValueError("Canvas dimensions must be positive")
    doc["width"] = width
    doc["height"] = height
    doc["viewBox"] = f"0 0 {width} {height}"
    return {"width": width, "height": height, "viewBox": doc["viewBox"]}


def set_viewbox(doc: dict, x: float, y: float, width: float, height: float) -> dict:
    doc["viewBox"] = f"{x} {y} {width} {height}"
    return {"viewBox": doc["viewBox"]}


def list_elements(doc: dict) -> list:
    return doc.get("elements", [])


def get_element(doc: dict, index: int) -> dict:
    elements = doc.get("elements", [])
    if index < 0 or index >= len(elements):
        raise IndexError(f"Element index {index} out of range (count={len(elements)})")
    return elements[index]


def remove_element(doc: dict, index: int) -> dict:
    elements = doc.get("elements", [])
    if index < 0 or index >= len(elements):
        raise IndexError(f"Element index {index} out of range (count={len(elements)})")
    removed = elements.pop(index)
    for i, e in enumerate(elements):
        e["index"] = i
    return removed
