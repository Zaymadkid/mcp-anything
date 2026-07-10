"""LibreOffice Impress presentation operations."""
import time
from typing import Optional

SLIDE_LAYOUTS = ["title", "title-content", "blank", "two-column", "title-only", "centered-text"]
TRANSITIONS = ["none", "fade", "slide", "push", "wipe", "blinds", "dissolve"]


def create_presentation(title: str = "Untitled Presentation", theme: str = "default") -> dict:
    return {
        "type": "impress",
        "title": title,
        "theme": theme,
        "created_at": time.time(),
        "slides": [],
        "slide_size": {"width": 25.4, "height": 19.05},
    }


def add_slide(
    pres: dict,
    layout: str = "title-content",
    title: str = "",
    position: Optional[int] = None,
) -> dict:
    if layout not in SLIDE_LAYOUTS:
        raise ValueError(f"Unknown layout: {layout}")
    slides = pres.setdefault("slides", [])
    idx = position if position is not None else len(slides)
    slide = {
        "index": idx,
        "layout": layout,
        "title": title,
        "elements": [],
        "transition": "none",
        "duration": 0,
        "notes": "",
    }
    if position is not None:
        slides.insert(position, slide)
        for i, s in enumerate(slides):
            s["index"] = i
    else:
        slides.append(slide)
    return slide


def remove_slide(pres: dict, index: int) -> dict:
    slides = pres.get("slides", [])
    if index < 0 or index >= len(slides):
        raise IndexError(f"Slide index {index} out of range")
    removed = slides.pop(index)
    for i, s in enumerate(slides):
        s["index"] = i
    return removed


def get_slide(pres: dict, index: int) -> dict:
    slides = pres.get("slides", [])
    if index < 0 or index >= len(slides):
        raise IndexError(f"Slide index {index} out of range")
    return slides[index]


def add_text_box(
    pres: dict,
    slide_index: int,
    text: str,
    x: float = 2.0,
    y: float = 2.0,
    width: float = 20.0,
    height: float = 5.0,
    font_size: int = 24,
    bold: bool = False,
    alignment: str = "left",
) -> dict:
    slide = get_slide(pres, slide_index)
    elem = {
        "type": "text",
        "text": text,
        "x": x,
        "y": y,
        "width": width,
        "height": height,
        "font_size": font_size,
        "bold": bold,
        "alignment": alignment,
    }
    slide["elements"].append(elem)
    return elem


def add_image_placeholder(
    pres: dict,
    slide_index: int,
    path: str = "",
    x: float = 2.0,
    y: float = 5.0,
    width: float = 10.0,
    height: float = 8.0,
) -> dict:
    slide = get_slide(pres, slide_index)
    elem = {
        "type": "image",
        "path": path,
        "x": x,
        "y": y,
        "width": width,
        "height": height,
    }
    slide["elements"].append(elem)
    return elem


def set_slide_transition(
    pres: dict, slide_index: int, transition: str, duration: float = 1.0
) -> dict:
    if transition not in TRANSITIONS:
        raise ValueError(f"Unknown transition: {transition}")
    slide = get_slide(pres, slide_index)
    slide["transition"] = transition
    slide["duration"] = duration
    return {"slide": slide_index, "transition": transition, "duration": duration}


def set_slide_notes(pres: dict, slide_index: int, notes: str) -> dict:
    slide = get_slide(pres, slide_index)
    slide["notes"] = notes
    return {"slide": slide_index, "notes": notes}


def move_slide(pres: dict, from_index: int, to_index: int) -> list:
    slides = pres.get("slides", [])
    if from_index < 0 or from_index >= len(slides):
        raise IndexError(f"from_index {from_index} out of range")
    if to_index < 0 or to_index >= len(slides):
        raise IndexError(f"to_index {to_index} out of range")
    slide = slides.pop(from_index)
    slides.insert(to_index, slide)
    for i, s in enumerate(slides):
        s["index"] = i
    return slides


def get_presentation_info(pres: dict) -> dict:
    slides = pres.get("slides", [])
    return {
        "title": pres.get("title"),
        "type": "impress",
        "slide_count": len(slides),
        "theme": pres.get("theme"),
        "total_elements": sum(len(s.get("elements", [])) for s in slides),
    }


def list_slides(pres: dict) -> list:
    return [
        {
            "index": s["index"],
            "layout": s["layout"],
            "title": s.get("title", ""),
            "element_count": len(s.get("elements", [])),
        }
        for s in pres.get("slides", [])
    ]
