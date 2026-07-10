"""OBS Studio source management."""
from typing import Optional

SOURCE_TYPES = [
    "video_capture", "audio_capture", "display_capture", "image", "browser",
    "media_source", "text", "color_source", "game_capture", "window_capture",
]


def add_source(
    state: dict,
    scene_name: str,
    source_type: str,
    name: str,
    settings: Optional[dict] = None,
) -> dict:
    if source_type not in SOURCE_TYPES:
        raise ValueError(f"Unknown source type: {source_type}. Valid: {SOURCE_TYPES}")
    from .scenes import get_scene
    scene = get_scene(state, scene_name)
    sources = scene.setdefault("sources", [])
    idx = len(sources)
    source = {
        "index": idx,
        "name": name,
        "type": source_type,
        "settings": settings or {},
        "visible": True,
        "muted": False,
        "x": 0,
        "y": 0,
        "width": 1920,
        "height": 1080,
        "filters": [],
    }
    sources.append(source)
    return source


def remove_source(state: dict, scene_name: str, source_name: str) -> dict:
    from .scenes import get_scene
    scene = get_scene(state, scene_name)
    sources = scene.get("sources", [])
    for i, src in enumerate(sources):
        if src["name"] == source_name:
            removed = sources.pop(i)
            for j, s in enumerate(sources):
                s["index"] = j
            return removed
    raise KeyError(f"Source '{source_name}' not found in scene '{scene_name}'")


def get_source(state: dict, scene_name: str, source_name: str) -> dict:
    from .scenes import get_scene
    scene = get_scene(state, scene_name)
    for src in scene.get("sources", []):
        if src["name"] == source_name:
            return src
    raise KeyError(f"Source '{source_name}' not found in scene '{scene_name}'")


def list_sources(state: dict, scene_name: str) -> list:
    from .scenes import get_scene
    return get_scene(state, scene_name).get("sources", [])


def set_source_visibility(state: dict, scene_name: str, source_name: str, visible: bool) -> dict:
    src = get_source(state, scene_name, source_name)
    src["visible"] = visible
    return src


def set_source_position(state: dict, scene_name: str, source_name: str, x: int, y: int) -> dict:
    src = get_source(state, scene_name, source_name)
    src["x"] = x
    src["y"] = y
    return src


def set_source_size(
    state: dict, scene_name: str, source_name: str, width: int, height: int
) -> dict:
    if width <= 0 or height <= 0:
        raise ValueError("Dimensions must be positive")
    src = get_source(state, scene_name, source_name)
    src["width"] = width
    src["height"] = height
    return src


def mute_source(state: dict, scene_name: str, source_name: str, muted: bool = True) -> dict:
    src = get_source(state, scene_name, source_name)
    src["muted"] = muted
    return src


def configure_source(state: dict, scene_name: str, source_name: str, settings: dict) -> dict:
    src = get_source(state, scene_name, source_name)
    src["settings"].update(settings)
    return src
