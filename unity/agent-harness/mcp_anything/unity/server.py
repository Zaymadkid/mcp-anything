"""Unity Engine MCP Server. Run: python -m mcp_anything.unity"""
from fastmcp import FastMCP
from typing import Annotated, Optional
from pydantic import Field
import json

from mcp_anything.unity.state import UnityState
from mcp_anything.unity.core import project as proj_mod
from mcp_anything.unity.core import scenes as scene_mod
from mcp_anything.unity.core import gameobjects as go_mod
from mcp_anything.unity.core import components as comp_mod
from mcp_anything.unity.core import scripts as script_mod
from mcp_anything.unity.core import build as build_mod

mcp = FastMCP("Unity", version="1.0.0",
              instructions="Create Unity game projects: scenes, GameObjects, components, C# scripts, and builds via MCP.")
_state = UnityState()

def _p() -> dict:
    if not _state.has_project():
        raise RuntimeError("No active project. Call project_create first.")
    return _state.project

def _s(index: Optional[int] = None) -> dict:
    project = _p()
    if index is not None:
        return scene_mod.get_scene(project, index)
    scene = _state.active_scene()
    if scene is None:
        raise RuntimeError("No scenes. Call scene_create first.")
    return scene

@mcp.tool()
def project_create(
    name: Annotated[str, Field(description="Project name")],
    path: Annotated[str, Field(description="Local project path")] = "/tmp/unity_project",
    unity_version: Annotated[str, Field(description="Unity version e.g. '2022.3'")] = "2022.3",
    render_pipeline: Annotated[str, Field(description="Render pipeline: builtin, urp, or hdrp")] = "urp",
) -> dict:
    """Create a new Unity project."""
    project = proj_mod.create_project(name=name, path=path, unity_version=unity_version, render_pipeline=render_pipeline)
    _state.set_project(project)
    return proj_mod.get_project_info(project)

@mcp.tool()
def project_info() -> dict:
    """Get current Unity project info."""
    return proj_mod.get_project_info(_p())

@mcp.tool()
def project_add_package(
    package_name: Annotated[str, Field(description="Unity package name (e.g. com.unity.cinemachine)")],
    version: Annotated[str, Field(description="Package version")] = "latest",
) -> dict:
    """Add a Unity package to the project."""
    _state.snapshot(f"Add package: {package_name}")
    return proj_mod.add_package(_p(), package_name, version)

@mcp.tool()
def scene_create(
    name: Annotated[str, Field(description="Scene name")],
    path: Annotated[Optional[str], Field(description="Asset path (auto-generated if omitted)")] = None,
) -> dict:
    """Create a new Unity scene."""
    _state.snapshot(f"Create scene: {name}")
    scene = scene_mod.create_scene(_p(), name=name, path=path)
    _state.set_active_scene(scene["index"])
    return scene

@mcp.tool()
def scene_list() -> list:
    """List all scenes in the project."""
    return scene_mod.list_scenes(_p())

@mcp.tool()
def scene_set_active(
    index: Annotated[int, Field(description="Scene index", ge=0)],
) -> dict:
    """Set the active scene."""
    _state.snapshot("Set active scene")
    return scene_mod.set_active_scene(_p(), index)

@mcp.tool()
def gameobject_create(
    name: Annotated[str, Field(description="GameObject name")],
    primitive: Annotated[str, Field(description="Primitive type: cube, sphere, capsule, cylinder, plane, quad, empty")] = "empty",
    tag: Annotated[str, Field(description="Tag (e.g. Player, Enemy, MainCamera)")] = "Untagged",
    position: Annotated[Optional[str], Field(description="Position as 'x,y,z'")] = None,
    scene_index: Annotated[Optional[int], Field(description="Scene index")] = None,
) -> dict:
    """Create a GameObject in a scene."""
    scene = _s(scene_index)
    _state.snapshot(f"Create GameObject: {name}")
    pos = [float(x) for x in position.split(",")] if position else None
    return go_mod.create_gameobject(scene, name=name, primitive=primitive, tag=tag, position=pos)

@mcp.tool()
def gameobject_list(
    scene_index: Annotated[Optional[int], Field(description="Scene index")] = None,
) -> list:
    """List all GameObjects in a scene."""
    return go_mod.list_gameobjects(_s(scene_index))

@mcp.tool()
def gameobject_set_transform(
    go_index: Annotated[int, Field(description="GameObject index", ge=0)],
    position: Annotated[Optional[str], Field(description="Position as 'x,y,z'")] = None,
    rotation: Annotated[Optional[str], Field(description="Rotation as 'x,y,z'")] = None,
    scale: Annotated[Optional[str], Field(description="Scale as 'x,y,z'")] = None,
    scene_index: Annotated[Optional[int], Field(description="Scene index")] = None,
) -> dict:
    """Set a GameObject's transform."""
    scene = _s(scene_index)
    _state.snapshot("Set transform")
    pos = [float(x) for x in position.split(",")] if position else None
    rot = [float(x) for x in rotation.split(",")] if rotation else None
    scl = [float(x) for x in scale.split(",")] if scale else None
    return go_mod.set_transform(scene, go_index, position=pos, rotation=rot, scale=scl)

@mcp.tool()
def gameobject_set_active(
    go_index: Annotated[int, Field(description="GameObject index", ge=0)],
    active: Annotated[bool, Field(description="Whether the GameObject is active")] = True,
    scene_index: Annotated[Optional[int], Field(description="Scene index")] = None,
) -> dict:
    """Enable or disable a GameObject."""
    return go_mod.set_active(_s(scene_index), go_index, active)

@mcp.tool()
def component_add(
    go_index: Annotated[int, Field(description="GameObject index", ge=0)],
    component_type: Annotated[str, Field(description="Component type (e.g. Rigidbody, BoxCollider, AudioSource, Camera)")],
    scene_index: Annotated[Optional[int], Field(description="Scene index")] = None,
) -> dict:
    """Add a component to a GameObject."""
    scene = _s(scene_index)
    _state.snapshot(f"Add {component_type}")
    return comp_mod.add_component(scene, go_index, component_type)

@mcp.tool()
def component_list(
    go_index: Annotated[int, Field(description="GameObject index", ge=0)],
    scene_index: Annotated[Optional[int], Field(description="Scene index")] = None,
) -> list:
    """List all components on a GameObject."""
    return comp_mod.list_components(_s(scene_index), go_index)

@mcp.tool()
def component_remove(
    go_index: Annotated[int, Field(description="GameObject index", ge=0)],
    component_type: Annotated[str, Field(description="Component type to remove")],
    scene_index: Annotated[Optional[int], Field(description="Scene index")] = None,
) -> dict:
    """Remove a component from a GameObject."""
    scene = _s(scene_index)
    _state.snapshot(f"Remove {component_type}")
    return comp_mod.remove_component(scene, go_index, component_type)

@mcp.tool()
def script_create(
    class_name: Annotated[str, Field(description="C# class name")],
    namespace: Annotated[str, Field(description="C# namespace")] = "Game",
    template: Annotated[str, Field(description="Template: monobehaviour, scriptableobject, interface, enum, static, singleton")] = "monobehaviour",
) -> dict:
    """Create a C# script."""
    _state.snapshot(f"Create script: {class_name}")
    return script_mod.create_script(_p(), class_name=class_name, namespace=namespace, template=template)

@mcp.tool()
def script_list() -> list:
    """List all scripts in the project."""
    return script_mod.list_scripts(_p())

@mcp.tool()
def script_get(index: Annotated[int, Field(description="Script index", ge=0)]) -> dict:
    """Get a script including its full C# code."""
    return script_mod.get_script(_p(), index)

@mcp.tool()
def script_set_code(
    index: Annotated[int, Field(description="Script index", ge=0)],
    code: Annotated[str, Field(description="Complete C# source code")],
) -> dict:
    """Replace a script's code."""
    _state.snapshot(f"Set script {index} code")
    return script_mod.set_code(_p(), index, code)

@mcp.tool()
def build_configure(
    platform: Annotated[str, Field(description="Build target: StandaloneWindows64, StandaloneLinux64, Android, iOS, WebGL")] = "StandaloneWindows64",
    mode: Annotated[str, Field(description="Build mode: release, development, debug")] = "release",
    output_path: Annotated[str, Field(description="Output path for the build")] = "/tmp/unity_build",
) -> dict:
    """Configure build settings."""
    _state.snapshot("Configure build")
    return build_mod.configure_build(_p(), platform=platform, mode=mode, output_path=output_path)

@mcp.tool()
def build_run() -> dict:
    """Generate the Unity build command."""
    return build_mod.generate_build_command(_p())

@mcp.tool()
def build_list_targets() -> list:
    """List all supported build targets."""
    return build_mod.list_build_targets()

@mcp.tool()
def session_undo() -> dict:
    """Undo the last operation."""
    return {"undone": _state.undo(), **_state.status()}

@mcp.tool()
def session_redo() -> dict:
    """Redo the last undone operation."""
    return {"redone": _state.redo(), **_state.status()}

@mcp.tool()
def session_status() -> dict:
    """Get current session status."""
    return _state.status()

@mcp.resource("unity://project/info")
def resource_project() -> str:
    if not _state.has_project():
        return json.dumps({"error": "No project"})
    return json.dumps(proj_mod.get_project_info(_state.project), indent=2)

@mcp.resource("unity://scenes/list")
def resource_scenes() -> str:
    if not _state.has_project():
        return json.dumps([])
    return json.dumps(scene_mod.list_scenes(_state.project), indent=2)

@mcp.prompt()
def fps_game_workflow(game_name: str = "MyFPS") -> str:
    return f"""Create a first-person shooter with Unity MCP:
1. project_create(name="{game_name}", render_pipeline="urp")
2. scene_create(name="Level1")
3. gameobject_create(name="Ground", primitive="plane")
4. gameobject_set_transform(go_index=0, scale="10,1,10")
5. gameobject_create(name="Player", primitive="capsule", tag="Player")
6. gameobject_set_transform(go_index=1, position="0,1,0")
7. component_add(go_index=1, component_type="CharacterController")
8. component_add(go_index=1, component_type="AudioSource")
9. script_create(class_name="PlayerController", template="monobehaviour")
10. gameobject_create(name="MainCamera", primitive="empty", tag="MainCamera")
11. component_add(go_index=3, component_type="Camera")
12. build_configure(platform="StandaloneWindows64")
13. build_run()
"""

if __name__ == "__main__":
    mcp.run()
