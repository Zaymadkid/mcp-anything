"""Blender render operations."""
import os
import textwrap
from typing import Optional

RENDER_PRESETS = {
    "cycles_default": {"engine": "CYCLES", "samples": 128, "use_denoising": True},
    "cycles_high": {"engine": "CYCLES", "samples": 4096, "use_denoising": True},
    "cycles_preview": {"engine": "CYCLES", "samples": 32, "use_denoising": False},
    "eevee_default": {"engine": "EEVEE", "samples": 64},
    "eevee_high": {"engine": "EEVEE", "samples": 256},
    "workbench": {"engine": "WORKBENCH", "samples": 1},
}

def get_render_settings(project: dict) -> dict:
    return project.get("render", {})

def set_render_settings(project: dict, **kwargs) -> dict:
    render = project.setdefault("render", {})
    preset_name = kwargs.pop("preset", None)
    if preset_name:
        preset = RENDER_PRESETS.get(preset_name)
        if not preset:
            raise ValueError(f"Unknown preset: {preset_name}. Available: {list(RENDER_PRESETS)}")
        render.update(preset)
    for k, v in kwargs.items():
        if v is not None:
            render[k] = v
    return render

def list_presets() -> dict:
    return RENDER_PRESETS

def generate_bpy_script(project: dict, output_path: str, frame: Optional[int] = None) -> str:
    """Generate a Blender bpy Python script for rendering."""
    render = project.get("render", {})
    objects = project.get("objects", [])
    materials = project.get("materials", [])
    
    lines = ["import bpy", "", "# Clear scene", "bpy.ops.wm.read_homefile(use_empty=True)", ""]
    
    # Render settings
    lines += [
        f"# Render settings",
        f"bpy.context.scene.render.engine = '{render.get('engine', 'CYCLES')}'",
        f"bpy.context.scene.render.resolution_x = {render.get('resolution_x', 1920)}",
        f"bpy.context.scene.render.resolution_y = {render.get('resolution_y', 1080)}",
        f"bpy.context.scene.render.filepath = '{output_path}'",
        f"bpy.context.scene.render.image_settings.file_format = '{render.get('output_format', 'PNG')}'",
        "",
    ]
    
    # Objects
    for obj in objects:
        mt = obj["mesh_type"]
        loc = obj["location"]
        if mt == "cube":
            lines.append(f"bpy.ops.mesh.primitive_cube_add(location=({loc[0]}, {loc[1]}, {loc[2]}))")
        elif mt == "sphere":
            lines.append(f"bpy.ops.mesh.primitive_uv_sphere_add(location=({loc[0]}, {loc[1]}, {loc[2]}))")
        elif mt == "plane":
            lines.append(f"bpy.ops.mesh.primitive_plane_add(location=({loc[0]}, {loc[1]}, {loc[2]}))")
        else:
            lines.append(f"# TODO: add {mt} at {loc}")
        lines.append(f"bpy.context.active_object.name = '{obj['name']}'")
    
    lines += ["", "# Render"]
    if frame is not None:
        lines.append(f"bpy.context.scene.frame_set({frame})")
    lines.append("bpy.ops.render.render(write_still=True)")
    
    return "\n".join(lines)
