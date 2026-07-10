"""OBS filter operations."""
from typing import Optional

FILTER_TYPES = [
    "color_correction", "crop", "gain", "noise_suppression", "noise_gate",
    "compressor", "limiter", "expander", "scroll", "color_grade", "lut", "sharpness",
]


def add_filter(
    state: dict,
    scene_name: str,
    source_name: str,
    filter_type: str,
    filter_name: str,
    settings: Optional[dict] = None,
) -> dict:
    if filter_type not in FILTER_TYPES:
        raise ValueError(f"Unknown filter type: {filter_type}. Valid: {FILTER_TYPES}")
    from .sources import get_source
    source = get_source(state, scene_name, source_name)
    filters = source.setdefault("filters", [])
    flt = {
        "name": filter_name,
        "type": filter_type,
        "settings": settings or {},
        "enabled": True,
    }
    filters.append(flt)
    return flt


def remove_filter(state: dict, scene_name: str, source_name: str, filter_name: str) -> dict:
    from .sources import get_source
    source = get_source(state, scene_name, source_name)
    filters = source.get("filters", [])
    for i, flt in enumerate(filters):
        if flt["name"] == filter_name:
            return filters.pop(i)
    raise KeyError(f"Filter '{filter_name}' not found on source '{source_name}'")


def get_filter(state: dict, scene_name: str, source_name: str, filter_name: str) -> dict:
    from .sources import get_source
    source = get_source(state, scene_name, source_name)
    for flt in source.get("filters", []):
        if flt["name"] == filter_name:
            return flt
    raise KeyError(f"Filter '{filter_name}' not found on source '{source_name}'")


def list_filters(state: dict, scene_name: str, source_name: str) -> list:
    from .sources import get_source
    source = get_source(state, scene_name, source_name)
    return source.get("filters", [])


def set_filter_enabled(
    state: dict, scene_name: str, source_name: str, filter_name: str, enabled: bool
) -> dict:
    flt = get_filter(state, scene_name, source_name, filter_name)
    flt["enabled"] = enabled
    return flt


def list_filter_types() -> list:
    return FILTER_TYPES
