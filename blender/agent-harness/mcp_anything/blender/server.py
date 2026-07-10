"""
Blender MCP Server — Control Blender via MCP protocol.

Run:
    python -m mcp_anything.blender
    python -m mcp_anything.blender.server

Install and run via Claude Desktop or OpenCode MCP config.
"""

from fastmcp import FastMCP, Context
from typing import Optional, Annotated
from pydantic import Field
import asyncio
import json
import os

from mcp_anything.blender.state import BlenderState
from mcp_anything.blender.core import scene as scene_mod
from mcp_anything.blender.core import objects as obj_mod
from mcp_anything.blender.core import materials as mat_mod
from mcp_anything.blender.core import render as render_mod
from mcp_anything.blender.core import lighting as lighting_mod
from mcp_anything.blender.core import animation as animation_mod
from mcp_anything.blender.core import session as session_mod

# ── Server & State ──────────────────────────────────────────────
mcp = FastMCP(
    "Blender",
    # FastMCP 3.x: description is set via instructions kwarg; version via version kwarg.
    # Pass only what the installed version accepts.
    instructions="Control Blender 3D scenes via MCP — create scenes, add objects, set materials, render",
)
_state = BlenderState()


def _require_project() -> dict:
    if not _state.has_project():
        raise RuntimeError("No active project. Call scene_create or scene_open first.")
    return _state.project


# ── Scene Tools ─────────────────────────────────────────────────

@mcp.tool()
def scene_create(
    name: Annotated[str, Field(description="Scene name")] = "untitled",
    engine: Annotated[str, Field(description="Render engine: CYCLES, EEVEE, or WORKBENCH")] = "CYCLES",
    resolution_x: Annotated[int, Field(description="Horizontal resolution in pixels", ge=1)] = 1920,
    resolution_y: Annotated[int, Field(description="Vertical resolution in pixels", ge=1)] = 1080,
    samples: Annotated[int, Field(description="Render samples", ge=1)] = 128,
    fps: Annotated[int, Field(description="Frames per second", ge=1)] = 24,
    save_path: Annotated[Optional[str], Field(description="Path to save scene JSON (optional)")] = None,
) -> dict:
    """Create a new Blender 3D scene. Returns scene info."""
    project = scene_mod.create_scene(
        name=name, engine=engine, resolution_x=resolution_x,
        resolution_y=resolution_y, samples=samples, fps=fps,
    )
    _state.set_project(project, save_path)
    if save_path:
        _state.save(save_path)
    return scene_mod.get_scene_info(project)


@mcp.tool()
def scene_open(
    path: Annotated[str, Field(description="Path to .blend-mcp.json scene file")],
) -> dict:
    """Open an existing Blender scene from a JSON file."""
    project = _state.load(path)
    return scene_mod.get_scene_info(project)


@mcp.tool()
def scene_save(
    path: Annotated[Optional[str], Field(description="Save path (uses last path if omitted)")] = None,
) -> dict:
    """Save the current scene to JSON."""
    _require_project()
    saved_path = _state.save(path)
    return {"saved": True, "path": saved_path}


@mcp.tool()
def scene_info() -> dict:
    """Get information about the current scene."""
    project = _require_project()
    return scene_mod.get_scene_info(project)


# ── Object Tools ────────────────────────────────────────────────

@mcp.tool()
def object_add(
    mesh_type: Annotated[str, Field(description="Mesh type: cube, sphere, cylinder, cone, plane, torus, monkey, empty")],
    name: Annotated[Optional[str], Field(description="Object name (auto-generated if omitted)")] = None,
    location: Annotated[Optional[str], Field(description="Location as 'x,y,z' (default: 0,0,0)")] = None,
    rotation: Annotated[Optional[str], Field(description="Rotation in degrees as 'x,y,z' (default: 0,0,0)")] = None,
    scale: Annotated[Optional[str], Field(description="Scale as 'x,y,z' (default: 1,1,1)")] = None,
) -> dict:
    """Add a 3D primitive object to the scene. Returns the created object."""
    project = _require_project()
    _state.snapshot(f"Add object: {mesh_type}")
    
    loc = [float(x) for x in location.split(",")] if location else None
    rot = [float(x) for x in rotation.split(",")] if rotation else None
    scl = [float(x) for x in scale.split(",")] if scale else None
    
    obj = obj_mod.add_object(project, mesh_type=mesh_type, name=name,
                              location=loc, rotation=rot, scale=scl)
    return obj


@mcp.tool()
def object_remove(
    index: Annotated[int, Field(description="Index of the object to remove", ge=0)],
) -> dict:
    """Remove an object from the scene by index."""
    project = _require_project()
    _state.snapshot(f"Remove object {index}")
    return obj_mod.remove_object(project, index)


@mcp.tool()
def object_transform(
    index: Annotated[int, Field(description="Object index", ge=0)],
    translate: Annotated[Optional[str], Field(description="Translation delta as 'dx,dy,dz'")] = None,
    rotate: Annotated[Optional[str], Field(description="Rotation delta in degrees as 'rx,ry,rz'")] = None,
    scale: Annotated[Optional[str], Field(description="Scale multiplier as 'sx,sy,sz'")] = None,
) -> dict:
    """Transform an object (translate, rotate, scale delta)."""
    project = _require_project()
    _state.snapshot(f"Transform object {index}")
    
    trans = [float(x) for x in translate.split(",")] if translate else None
    rot = [float(x) for x in rotate.split(",")] if rotate else None
    scl = [float(x) for x in scale.split(",")] if scale else None
    
    return obj_mod.transform_object(project, index, translate=trans, rotate=rot, scale=scl)


@mcp.tool()
def object_list() -> list:
    """List all objects in the current scene."""
    project = _require_project()
    return obj_mod.list_objects(project)


@mcp.tool()
def object_get(
    index: Annotated[int, Field(description="Object index", ge=0)],
) -> dict:
    """Get detailed info about a specific object."""
    project = _require_project()
    return obj_mod.get_object(project, index)


# ── Material Tools ──────────────────────────────────────────────

@mcp.tool()
def material_create(
    name: Annotated[str, Field(description="Material name")] = "Material",
    color: Annotated[Optional[str], Field(description="Base color as 'R,G,B,A' (0.0-1.0)")] = None,
    metallic: Annotated[float, Field(description="Metallic factor (0.0-1.0)", ge=0, le=1)] = 0.0,
    roughness: Annotated[float, Field(description="Roughness factor (0.0-1.0)", ge=0, le=1)] = 0.5,
    specular: Annotated[float, Field(description="Specular factor (0.0-1.0)", ge=0, le=1)] = 0.5,
) -> dict:
    """Create a new Principled BSDF material."""
    project = _require_project()
    _state.snapshot(f"Create material: {name}")
    
    col = [float(x) for x in color.split(",")] if color else None
    return mat_mod.create_material(project, name=name, color=col,
                                    metallic=metallic, roughness=roughness, specular=specular)


@mcp.tool()
def material_assign(
    material_index: Annotated[int, Field(description="Material index", ge=0)],
    object_index: Annotated[int, Field(description="Object index to assign material to", ge=0)],
) -> dict:
    """Assign a material to an object."""
    project = _require_project()
    _state.snapshot(f"Assign material {material_index} to object {object_index}")
    return mat_mod.assign_material(project, material_index, object_index)


@mcp.tool()
def material_list() -> list:
    """List all materials in the current scene."""
    project = _require_project()
    return mat_mod.list_materials(project)


# ── Render Tools ────────────────────────────────────────────────

@mcp.tool()
def render_settings(
    engine: Annotated[Optional[str], Field(description="Render engine: CYCLES, EEVEE, WORKBENCH")] = None,
    resolution_x: Annotated[Optional[int], Field(description="Horizontal resolution", ge=1)] = None,
    resolution_y: Annotated[Optional[int], Field(description="Vertical resolution", ge=1)] = None,
    samples: Annotated[Optional[int], Field(description="Render samples", ge=1)] = None,
    output_path: Annotated[Optional[str], Field(description="Output file path")] = None,
    preset: Annotated[Optional[str], Field(description="Preset name: cycles_default, cycles_high, eevee_default, etc.")] = None,
) -> dict:
    """Configure render settings."""
    project = _require_project()
    _state.snapshot("Update render settings")
    return render_mod.set_render_settings(
        project, engine=engine, resolution_x=resolution_x,
        resolution_y=resolution_y, samples=samples,
        output_path=output_path, preset=preset,
    )


@mcp.tool()
def render_execute(
    output_path: Annotated[str, Field(description="Output file path for the rendered image")],
    frame: Annotated[Optional[int], Field(description="Specific frame to render (renders frame 1 if omitted)")] = None,
) -> dict:
    """Generate a Blender bpy script and instruction for rendering. Returns the script content and a command to execute it."""
    project = _require_project()
    script = render_mod.generate_bpy_script(project, output_path, frame=frame)
    
    # Save script to temp file
    import tempfile
    script_path = os.path.join(tempfile.gettempdir(), "mcp_blender_render.py")
    with open(script_path, "w") as f:
        f.write(script)
    
    return {
        "script_path": script_path,
        "command": f"blender --background --python {script_path}",
        "output_path": output_path,
        "frame": frame,
        "script_preview": script[:500] + "..." if len(script) > 500 else script,
    }


@mcp.tool()
def render_list_presets() -> dict:
    """List all available render presets."""
    return render_mod.list_presets()


# ── Session Tools ───────────────────────────────────────────────

@mcp.tool()
def session_undo() -> dict:
    """Undo the last operation."""
    desc = _state.undo()
    return {"undone": desc, **_state.status()}


@mcp.tool()
def session_redo() -> dict:
    """Redo the last undone operation."""
    desc = _state.redo()
    return {"redone": desc, **_state.status()}


@mcp.tool()
def session_status() -> dict:
    """Get current session status (project loaded, modified, undo/redo levels)."""
    return _state.status()


@mcp.tool()
def session_history() -> list:
    """List the undo history (index + description for each snapshot)."""
    return session_mod.list_history(_state)


# ── Streaming Render Tool ───────────────────────────────────────

@mcp.tool()
async def render_execute_stream(
    output_path: Annotated[str, Field(description="Output file path for the rendered image")],
    ctx: Context,
) -> dict:
    """Generate a Blender bpy render script with streaming progress updates.

    Reports progress at each stage (analyse → generate → write → finalise).
    Works best with SSE or streamable-http transport; falls back gracefully on stdio.
    """
    project = _require_project()

    await ctx.report_progress(0, 4)          # stage 0: analyse scene
    render = project.get("render", {})
    objects = project.get("objects", [])
    materials = project.get("materials", [])
    await asyncio.sleep(0)

    await ctx.report_progress(1, 4)          # stage 1: generate script
    script = render_mod.generate_bpy_script(project, output_path)
    await asyncio.sleep(0)

    await ctx.report_progress(2, 4)          # stage 2: write to disk
    import tempfile
    script_path = os.path.join(tempfile.gettempdir(), "mcp_blender_render_stream.py")
    with open(script_path, "w", encoding="utf-8") as fh:
        fh.write(script)
    await asyncio.sleep(0)

    await ctx.report_progress(3, 4)          # stage 3: finalise
    await asyncio.sleep(0)

    await ctx.report_progress(4, 4)          # done

    return {
        "script_path": script_path,
        "command": f"blender --background --python {script_path}",
        "output_path": output_path,
        "engine": render.get("engine", "CYCLES"),
        "objects_count": len(objects),
        "materials_count": len(materials),
    }


# ── Lighting Tools ──────────────────────────────────────────────

@mcp.tool()
def camera_add(
    camera_type: Annotated[str, Field(description="Camera type: PERSP, ORTHO, or PANO")] = "PERSP",
    name: Annotated[Optional[str], Field(description="Camera name")] = None,
    focal_length: Annotated[float, Field(description="Focal length in mm", gt=0)] = 50.0,
    set_active: Annotated[bool, Field(description="Make this the active camera")] = True,
) -> dict:
    """Add a camera to the scene."""
    project = _require_project()
    _state.snapshot(f"Add camera: {camera_type}")
    return lighting_mod.add_camera(project, name=name, camera_type=camera_type,
                                    focal_length=focal_length, set_active=set_active)


@mcp.tool()
def light_add(
    light_type: Annotated[str, Field(description="Light type: POINT, SUN, SPOT, or AREA")] = "POINT",
    name: Annotated[Optional[str], Field(description="Light name")] = None,
    energy: Annotated[float, Field(description="Light energy/strength", ge=0)] = 1000.0,
) -> dict:
    """Add a light source to the scene."""
    project = _require_project()
    _state.snapshot(f"Add light: {light_type}")
    return lighting_mod.add_light(project, light_type=light_type, name=name, energy=energy)


@mcp.tool()
def camera_list() -> list:
    """List all cameras in the scene."""
    return lighting_mod.list_cameras(_require_project())


@mcp.tool()
def light_list() -> list:
    """List all lights in the scene."""
    return lighting_mod.list_lights(_require_project())


@mcp.tool()
def camera_set_active(
    index: Annotated[int, Field(description="Camera index to make active", ge=0)],
) -> dict:
    """Set the active camera by index."""
    project = _require_project()
    _state.snapshot(f"Set active camera {index}")
    return lighting_mod.set_active_camera(project, index)


# ── Animation Tools ─────────────────────────────────────────────

@mcp.tool()
def animation_set_frame_range(
    start: Annotated[int, Field(description="Start frame")],
    end: Annotated[int, Field(description="End frame (must be > start)")],
) -> dict:
    """Set the animation frame range."""
    project = _require_project()
    _state.snapshot("Set frame range")
    return animation_mod.set_frame_range(project, start, end)


@mcp.tool()
def animation_set_fps(
    fps: Annotated[int, Field(description="Frames per second", gt=0)],
) -> dict:
    """Set the animation frame rate."""
    project = _require_project()
    _state.snapshot(f"Set FPS: {fps}")
    return animation_mod.set_fps(project, fps)


@mcp.tool()
def animation_add_keyframe(
    object_index: Annotated[int, Field(description="Object index", ge=0)],
    frame: Annotated[int, Field(description="Frame number")],
    prop: Annotated[str, Field(description="Property to keyframe (e.g. 'location', 'rotation')")],
    value: Annotated[str, Field(description="Value as JSON (e.g. '[0,0,1]' or '90.0')")],
    interpolation: Annotated[str, Field(description="Interpolation type")] = "BEZIER",
) -> dict:
    """Add a keyframe to an object property."""
    import json as _json
    project = _require_project()
    _state.snapshot(f"Add keyframe frame={frame} prop={prop}")
    parsed_value = _json.loads(value)
    return animation_mod.add_keyframe(project, object_index, frame, prop, parsed_value, interpolation)


@mcp.tool()
def animation_list_keyframes(
    object_index: Annotated[int, Field(description="Object index", ge=0)],
    prop: Annotated[Optional[str], Field(description="Filter by property name (optional)")] = None,
) -> list:
    """List keyframes for an object, optionally filtered by property."""
    project = _require_project()
    return animation_mod.list_keyframes(project, object_index, prop)


# ── Resources ───────────────────────────────────────────────────

@mcp.resource("blender://scene/current")
def resource_current_scene() -> str:
    """Current scene state as JSON."""
    if not _state.has_project():
        return json.dumps({"error": "No active project"})
    return json.dumps(scene_mod.get_scene_info(_state.project), indent=2)


@mcp.resource("blender://objects/list")
def resource_objects() -> str:
    """All objects in current scene as JSON."""
    if not _state.has_project():
        return json.dumps([])
    return json.dumps(obj_mod.list_objects(_state.project), indent=2)


@mcp.resource("blender://materials/list")
def resource_materials() -> str:
    """All materials in current scene as JSON."""
    if not _state.has_project():
        return json.dumps([])
    return json.dumps(mat_mod.list_materials(_state.project), indent=2)


@mcp.resource("blender://render/settings")
def resource_render_settings() -> str:
    """Current render settings as JSON."""
    if not _state.has_project():
        return json.dumps({})
    return json.dumps(render_mod.get_render_settings(_state.project), indent=2)


# ── Prompts ─────────────────────────────────────────────────────

@mcp.prompt()
def render_workflow(output_path: str = "/tmp/render.png") -> str:
    """Guide the agent through a complete scene creation and render workflow."""
    return f"""You are controlling Blender via MCP tools. Complete this render workflow:

1. Create a scene: scene_create(name="MyScene", engine="CYCLES")
2. Add objects: object_add(mesh_type="cube", location="0,0,0")
3. Add lighting: object_add(mesh_type="empty") — then configure a sun lamp via render_settings
4. Create materials: material_create(name="Red", color="1,0,0,1")
5. Assign materials: material_assign(material_index=0, object_index=0)
6. Configure render: render_settings(samples=128, output_path="{output_path}")
7. Execute render: render_execute(output_path="{output_path}")
8. Run the returned command in bash to actually render

Available tools: scene_create, scene_open, scene_save, scene_info, object_add, object_remove, object_transform, object_list, object_get, material_create, material_assign, material_list, render_settings, render_execute, render_list_presets, session_undo, session_redo, session_status
"""


@mcp.prompt()
def modeling_workflow(scene_name: str = "ModelingScene") -> str:
    """Guide the agent through a 3D modeling workflow."""
    return f"""Blender 3D modeling workflow for scene '{scene_name}':

1. scene_create(name="{scene_name}")
2. object_add(mesh_type="cube") — creates your base mesh
3. object_add(mesh_type="sphere", location="3,0,0") — add more objects
4. object_transform(index=0, translate="0,0,1") — move objects
5. material_create(name="Metal", metallic=1.0, roughness=0.2)
6. material_assign(material_index=0, object_index=0)
7. scene_save(path="/tmp/{scene_name}.blend-mcp.json")

Always check object_list() to see current objects and their indices.
"""


# ── Entry Point ─────────────────────────────────────────────────
if __name__ == "__main__":
    mcp.run()
