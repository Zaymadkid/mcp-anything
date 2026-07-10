"""
Godot Engine MCP Server — Create and manage Godot game projects via MCP.

Run: python -m mcp_anything.godot
"""
from fastmcp import FastMCP
from typing import Annotated, Optional
from pydantic import Field
import json

from mcp_anything.godot.state import GodotState
from mcp_anything.godot.core import project as proj_mod
from mcp_anything.godot.core import scenes as scene_mod
from mcp_anything.godot.core import nodes as node_mod
from mcp_anything.godot.core import scripts as script_mod
from mcp_anything.godot.core import export as export_mod

mcp = FastMCP("Godot", version="1.0.0",
              instructions="Create and manage Godot 4 game projects: scenes, nodes, GDScripts, and export builds via MCP tools.")
_state = GodotState()

def _require_project() -> dict:
    if not _state.has_project():
        raise RuntimeError("No active project. Call project_create first.")
    return _state.project

def _require_scene(scene_index: Optional[int] = None) -> dict:
    project = _require_project()
    if scene_index is not None:
        return scene_mod.get_scene(project, scene_index)
    scene = _state.active_scene()
    if scene is None:
        raise RuntimeError("No scenes in project. Call scene_create first.")
    return scene

# ── Project Tools ────────────────────────────────────────────────

@mcp.tool()
def project_create(
    name: Annotated[str, Field(description="Project name")],
    path: Annotated[str, Field(description="Local path for the project")] = "/tmp/godot_project",
    version: Annotated[str, Field(description="Godot version (e.g. '4.3')")] = "4.3",
    renderer: Annotated[str, Field(description="Renderer: forward_plus, mobile, or gl_compatibility")] = "forward_plus",
) -> dict:
    """Create a new Godot game project."""
    project = proj_mod.create_project(name=name, path=path, version=version, renderer=renderer)
    _state.set_project(project)
    return proj_mod.get_project_info(project)

@mcp.tool()
def project_info() -> dict:
    """Get current Godot project info."""
    return proj_mod.get_project_info(_require_project())

@mcp.tool()
def project_update_setting(
    key: Annotated[str, Field(description="Setting key (e.g. 'display/window/size/width')")],
    value: Annotated[str, Field(description="Setting value (will be parsed as int/float/bool/str)")],
) -> dict:
    """Update a project setting."""
    project = _require_project()
    _state.snapshot(f"Update setting {key}")
    parsed: object = value
    for conv in (int, float):
        try:
            parsed = conv(value)
            break
        except ValueError:
            pass
    if value.lower() in ("true", "false"):
        parsed = value.lower() == "true"
    return proj_mod.update_setting(project, key, parsed)

# ── Scene Tools ──────────────────────────────────────────────────

@mcp.tool()
def scene_create(
    name: Annotated[str, Field(description="Scene name (used as filename)")],
    scene_type: Annotated[str, Field(description="Scene type: 2d, 3d, ui, or empty")] = "2d",
    root_node: Annotated[Optional[str], Field(description="Root node type (e.g. Node2D, CharacterBody2D)")] = None,
) -> dict:
    """Create a new Godot scene."""
    project = _require_project()
    _state.snapshot(f"Create scene: {name}")
    scene = scene_mod.create_scene(project, name=name, scene_type=scene_type, root_node=root_node)
    _state.set_active_scene(scene["index"])
    return scene

@mcp.tool()
def scene_list() -> list:
    """List all scenes in the project."""
    return scene_mod.list_scenes(_require_project())

@mcp.tool()
def scene_set_main(
    index: Annotated[int, Field(description="Scene index to set as the main/startup scene", ge=0)],
) -> dict:
    """Set the main scene that runs when the game starts."""
    _state.snapshot("Set main scene")
    return scene_mod.set_main_scene(_require_project(), index)

@mcp.tool()
def scene_remove(
    index: Annotated[int, Field(description="Scene index to remove", ge=0)],
) -> dict:
    """Remove a scene from the project."""
    _state.snapshot(f"Remove scene {index}")
    return scene_mod.remove_scene(_require_project(), index)

# ── Node Tools ───────────────────────────────────────────────────

@mcp.tool()
def node_add(
    node_type: Annotated[str, Field(description="Godot node type (e.g. Sprite2D, RigidBody2D, Camera3D, Label)")],
    name: Annotated[Optional[str], Field(description="Node name (auto-generated if omitted)")] = None,
    scene_index: Annotated[Optional[int], Field(description="Scene index (uses active scene if omitted)")] = None,
) -> dict:
    """Add a node to a scene."""
    scene = _require_scene(scene_index)
    _state.snapshot(f"Add node: {node_type}")
    return node_mod.add_node(scene, node_type=node_type, name=name)

@mcp.tool()
def node_remove(
    node_index: Annotated[int, Field(description="Node index to remove", ge=0)],
    scene_index: Annotated[Optional[int], Field(description="Scene index (uses active scene if omitted)")] = None,
) -> dict:
    """Remove a node from a scene."""
    scene = _require_scene(scene_index)
    _state.snapshot(f"Remove node {node_index}")
    return node_mod.remove_node(scene, node_index)

@mcp.tool()
def node_list(
    scene_index: Annotated[Optional[int], Field(description="Scene index (uses active scene if omitted)")] = None,
) -> list:
    """List all nodes in a scene."""
    return node_mod.list_nodes(_require_scene(scene_index))

@mcp.tool()
def node_set_property(
    node_index: Annotated[int, Field(description="Node index", ge=0)],
    prop: Annotated[str, Field(description="Property name (e.g. position, scale, rotation)")],
    value: Annotated[str, Field(description="Property value as string (e.g. '1.5', 'true', 'Vector2(10,20)')")],
    scene_index: Annotated[Optional[int], Field(description="Scene index")] = None,
) -> dict:
    """Set a node property."""
    scene = _require_scene(scene_index)
    _state.snapshot(f"Set node property {prop}")
    return node_mod.set_property(scene, node_index, prop, value)

@mcp.tool()
def node_attach_script(
    node_index: Annotated[int, Field(description="Node index", ge=0)],
    script_path: Annotated[str, Field(description="Script res:// path (e.g. res://scripts/Player.gd)")],
    scene_index: Annotated[Optional[int], Field(description="Scene index")] = None,
) -> dict:
    """Attach a GDScript to a node."""
    scene = _require_scene(scene_index)
    _state.snapshot("Attach script")
    return node_mod.attach_script(scene, node_index, script_path)

@mcp.tool()
def node_add_to_group(
    node_index: Annotated[int, Field(description="Node index", ge=0)],
    group: Annotated[str, Field(description="Group name (e.g. 'enemies', 'collectibles')")],
    scene_index: Annotated[Optional[int], Field(description="Scene index")] = None,
) -> dict:
    """Add a node to a group for easy bulk lookup."""
    scene = _require_scene(scene_index)
    return node_mod.add_to_group(scene, node_index, group)

# ── Script Tools ─────────────────────────────────────────────────

@mcp.tool()
def script_create(
    name: Annotated[str, Field(description="Script name (without .gd extension)")],
    extends: Annotated[str, Field(description="Base class (e.g. Node2D, CharacterBody2D, Area2D)")] = "Node2D",
    template: Annotated[str, Field(description="Template: default, player_controller, enemy, singleton, state_machine")] = "default",
) -> dict:
    """Create a GDScript file."""
    project = _require_project()
    _state.snapshot(f"Create script: {name}")
    return script_mod.create_script(project, name=name, extends=extends, template=template)

@mcp.tool()
def script_list() -> list:
    """List all scripts in the project."""
    return script_mod.list_scripts(_require_project())

@mcp.tool()
def script_get(
    index: Annotated[int, Field(description="Script index", ge=0)],
) -> dict:
    """Get a script including its full code."""
    return script_mod.get_script(_require_project(), index)

@mcp.tool()
def script_set_code(
    index: Annotated[int, Field(description="Script index", ge=0)],
    code: Annotated[str, Field(description="Complete GDScript source code")],
) -> dict:
    """Replace a script's code entirely."""
    _state.snapshot(f"Set script {index} code")
    return script_mod.set_code(_require_project(), index, code)

@mcp.tool()
def script_remove(
    index: Annotated[int, Field(description="Script index", ge=0)],
) -> dict:
    """Remove a script from the project."""
    _state.snapshot(f"Remove script {index}")
    return script_mod.remove_script(_require_project(), index)

# ── Export Tools ─────────────────────────────────────────────────

@mcp.tool()
def export_add_preset(
    platform: Annotated[str, Field(description="Export platform: windows, linux, macos, android, ios, web, server")],
    name: Annotated[Optional[str], Field(description="Preset name")] = None,
) -> dict:
    """Add an export preset for a target platform."""
    _state.snapshot(f"Add export preset: {platform}")
    return export_mod.add_export_preset(_require_project(), platform=platform, name=name)

@mcp.tool()
def export_list_presets() -> list:
    """List all export presets."""
    return export_mod.list_presets(_require_project())

@mcp.tool()
def export_build(
    preset_index: Annotated[int, Field(description="Export preset index", ge=0)],
    output_path: Annotated[str, Field(description="Output file path")],
) -> dict:
    """Generate the Godot export command for a preset."""
    return export_mod.generate_export_command(_require_project(), preset_index, output_path)

@mcp.tool()
def export_list_platforms() -> list:
    """List all supported export platforms."""
    return export_mod.list_platforms()

# ── Session Tools ────────────────────────────────────────────────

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
    """Get current session status."""
    return _state.status()

# ── Resources ────────────────────────────────────────────────────

@mcp.resource("godot://project/info")
def resource_project_info() -> str:
    if not _state.has_project():
        return json.dumps({"error": "No active project"})
    return json.dumps(proj_mod.get_project_info(_state.project), indent=2)

@mcp.resource("godot://scenes/list")
def resource_scenes() -> str:
    if not _state.has_project():
        return json.dumps([])
    return json.dumps(scene_mod.list_scenes(_state.project), indent=2)

@mcp.resource("godot://scripts/list")
def resource_scripts() -> str:
    if not _state.has_project():
        return json.dumps([])
    return json.dumps(script_mod.list_scripts(_state.project), indent=2)

# ── Prompts ──────────────────────────────────────────────────────

@mcp.prompt()
def platformer_workflow(player_name: str = "Player") -> str:
    return f"""Create a 2D platformer game with Godot MCP:

1. project_create(name="MyPlatformer")
2. scene_create(name="MainLevel", scene_type="2d")
3. node_add(node_type="TileMapLayer", name="Ground")
4. node_add(node_type="CharacterBody2D", name="{player_name}")
5. node_add(node_type="CollisionShape2D", name="{player_name}Shape", scene_index=0)
6. node_add(node_type="Sprite2D", name="{player_name}Sprite")
7. script_create(name="{player_name}", extends="CharacterBody2D", template="player_controller")
8. node_attach_script(node_index=1, script_path="res://scripts/{player_name}.gd")
9. scene_create(name="HUD", scene_type="ui")
10. node_add(node_type="Label", name="ScoreLabel")
11. export_add_preset(platform="windows")
12. export_build(preset_index=0, output_path="/tmp/MyPlatformer.exe")
"""

@mcp.prompt()
def rpg_workflow(game_name: str = "MyRPG") -> str:
    return f"""Create a top-down RPG with Godot MCP:

1. project_create(name="{game_name}")
2. script_create(name="GameManager", extends="Node", template="singleton")
3. scene_create(name="World", scene_type="2d")
4. node_add(node_type="TileMapLayer", name="Tilemap")
5. node_add(node_type="CharacterBody2D", name="Hero")
6. script_create(name="Hero", extends="CharacterBody2D", template="player_controller")
7. node_attach_script(node_index=1, script_path="res://scripts/Hero.gd")
8. node_add(node_type="Area2D", name="EnemySpawner")
9. script_create(name="Enemy", extends="CharacterBody2D", template="enemy")
10. scene_create(name="UI", scene_type="ui")
11. node_add(node_type="ProgressBar", name="HealthBar")
"""

if __name__ == "__main__":
    mcp.run()
