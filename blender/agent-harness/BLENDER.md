# Blender: MCP-Anything SOP

## Architecture

Blender is a 3D creation suite. This MCP harness controls it via bpy script generation.

## State Model

Scene state is stored in a JSON dict:
- `objects`: list of 3D primitives
- `materials`: list of Principled BSDF materials
- `cameras`: list of camera objects
- `lights`: list of light objects
- `render`: render engine settings
- `animation`: keyframe and timeline settings

## Tool Groups

| Group | Tools |
|-------|-------|
| Scene | scene_create, scene_open, scene_save, scene_info |
| Objects | object_add, object_remove, object_transform, object_list, object_get |
| Materials | material_create, material_assign, material_list |
| Render | render_settings, render_execute, render_list_presets |
| Session | session_undo, session_redo, session_status, session_history |

## Rendering

`render_execute` generates a `bpy` Python script then returns the command:
```
blender --background --python /tmp/mcp_blender_render.py
```
The agent must execute this command to actually render.

## Installation

```bash
cd blender/agent-harness
pip install -e .
python -m mcp_anything.blender  # starts stdio MCP server
```
