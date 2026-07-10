---
name: mcp-anything
description: >
  Use this skill when you need to control any software (Blender, GIMP, OBS, etc.) via MCP tools,
  or when you need to generate an MCP server harness for software that doesn't have one yet.
  Trigger on: "control blender via MCP", "generate MCP server for X", "make X agent-native",
  "install mcp-anything-X", "use MCP-Anything harness".
---

# MCP-Anything Skill

MCP-Anything makes any software MCP-native — so AI agents can control it directly via typed MCP tools.

## Quick Start

### Use an existing MCP server harness

1. Check the registry:
   ```bash
   mcp-hub list
   mcp-hub search blender
   ```

2. Install:
   ```bash
   pip install mcp-anything-blender
   ```

3. Add to your MCP client config and start using the tools.

### Generate a new MCP server harness

Read HARNESS.md and follow the 7-phase process:
1. Analyze the target software
2. Design the MCP server architecture
3. Implement using FastMCP
4. Write tests
5. Generate SKILL.md
6. Publish

## Available Servers

| Name | Software | Key Tools |
|------|----------|-----------|
| blender | Blender 3D | scene_create, object_add, render_execute |
| gimp | GIMP | image_create, layer_add, filter_apply, export_image |
| obs | OBS Studio | scene_create, source_add, recording_start |

## Using the Blender MCP Server

After installing `mcp-anything-blender` and configuring it as an MCP server:

```
# Create a scene
scene_create(name="MyScene", engine="CYCLES")

# Add objects
object_add(mesh_type="cube", location="0,0,1")
object_add(mesh_type="sphere", location="3,0,0")

# Create and assign materials
material_create(name="Red", color="1,0,0,1")
material_assign(material_index=0, object_index=0)

# Render
render_execute(output_path="/tmp/render.png")
# Then run the returned blender --background --python command
```

## Tool Naming Convention

All MCP-Anything tools follow `{domain}_{verb}` naming:
- `scene_create`, `scene_open`, `scene_save`, `scene_info`
- `object_add`, `object_remove`, `object_transform`, `object_list`
- `material_create`, `material_assign`, `material_list`
- `render_settings`, `render_execute`, `render_list_presets`
- `session_undo`, `session_redo`, `session_status`

## State Management

All harnesses maintain stateful sessions with:
- Undo/redo (50-level stack)
- Project persistence (JSON files)
- Modified tracking

Use `session_undo()` to revert any mistake.

## Generating a New Harness

To make new software MCP-native:
1. Read `HARNESS.md` in this repository
2. Follow the 7-phase methodology
3. Use FastMCP (`pip install fastmcp`)
4. Name the package `mcp-anything-<software>`
5. Submit a PR to add to the registry

## MCP Client Configuration

### Claude Desktop
```json
{
  "mcpServers": {
    "blender": {
      "command": "python",
      "args": ["-m", "mcp_anything.blender"]
    }
  }
}
```

### OpenCode
```json
{
  "mcp": {
    "blender": {
      "type": "local",
      "command": ["python", "-m", "mcp_anything.blender"]
    }
  }
}
```
