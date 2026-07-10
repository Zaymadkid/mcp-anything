"""Blender scene operations."""
import time
from typing import Optional

RENDER_ENGINES = ["CYCLES", "EEVEE", "WORKBENCH"]

def create_scene(
    name: str = "untitled",
    engine: str = "CYCLES",
    resolution_x: int = 1920,
    resolution_y: int = 1080,
    samples: int = 128,
    fps: int = 24,
) -> dict:
    if engine not in RENDER_ENGINES:
        raise ValueError(f"Unknown engine: {engine}. Must be one of {RENDER_ENGINES}")
    return {
        "name": name,
        "created_at": time.time(),
        "render": {
            "engine": engine,
            "resolution_x": resolution_x,
            "resolution_y": resolution_y,
            "samples": samples,
            "fps": fps,
            "output_format": "PNG",
            "output_path": "/tmp/render",
        },
        "objects": [],
        "materials": [],
        "cameras": [],
        "lights": [],
        "animation": {
            "frame_start": 1,
            "frame_end": 250,
            "fps": fps,
        },
        "keyframes": {},
    }

def get_scene_info(project: dict) -> dict:
    return {
        "name": project.get("name"),
        "render_engine": project.get("render", {}).get("engine"),
        "resolution": f"{project.get('render', {}).get('resolution_x')}x{project.get('render', {}).get('resolution_y')}",
        "object_count": len(project.get("objects", [])),
        "material_count": len(project.get("materials", [])),
        "camera_count": len(project.get("cameras", [])),
        "light_count": len(project.get("lights", [])),
    }
