# GIMP MCP Server Harness

Control GIMP image editing via the MCP protocol. Part of the **MCP-Anything** project — generating MCP servers for software tools.

## Overview

This harness lets AI agents create, edit, and export images using GIMP operations — all through structured MCP tool calls. The **actual GIMP binary is optional**: all state operations work on pure Python dicts; GIMP is only needed when you actually render/export.

## Capabilities

| Category | Tools |
|---|---|
| **Image** | create, open, save, info, resize, crop, rotate, flip, flatten, scale canvas, set DPI |
| **Layers** | add, remove, get, list, set opacity/mode/visibility, duplicate, merge visible, reorder, lock |
| **Filters** | apply, remove, list (19 filters), blur, sharpen, brightness/contrast, hue/saturation |
| **Selection** | rectangle, ellipse, all, none, invert, grow, feather |
| **Text** | add text layer, set content, set font, set color |
| **Export** | PNG, JPEG, WEBP, BMP, TIFF, GIF, ICO (Script-Fu generation) |
| **Session** | undo, redo, status |

## Quick Start

### Install

```bash
cd gimp/agent-harness
pip install -e .
```

### Add to OpenCode

```json
{
  "mcp": {
    "gimp": {
      "type": "local",
      "command": ["python", "-m", "mcp_anything.gimp"]
    }
  }
}
```

### Add to Claude Desktop

```json
{
  "mcpServers": {
    "gimp": {
      "command": "python",
      "args": ["-m", "mcp_anything.gimp"]
    }
  }
}
```

## Example Workflow

```
# Create a new image
image_create(width=1920, height=1080, mode="RGB", name="MyPhoto")

# Add layers
layer_add(name="Background")
layer_add(name="Overlay", opacity=75, mode="multiply")

# Add text
text_add(text="Hello World", x=100, y=100, font="Sans Bold", size=72, color="#ffffff")

# Apply filters
filter_blur(layer_index=0, radius=2.0)
filter_brightness_contrast(layer_index=1, brightness=20, contrast=10)

# Select a region
selection_rectangle(x=0, y=0, width=960, height=540)

# Export — generates Script-Fu command for GIMP
export_image(output_path="/tmp/output.png", fmt="PNG")
# Run the returned 'command' with GIMP to actually write the file
```

## Architecture

```
gimp/agent-harness/
├── GIMP.md                      ← This file
├── setup.py                     ← Package setup
├── mcp-config.json              ← MCP client config snippets
└── mcp_anything/
    └── gimp/
        ├── __init__.py
        ├── __main__.py          ← Entry point: python -m mcp_anything.gimp
        ├── server.py            ← FastMCP server with 40+ tools
        ├── state.py             ← GIMPState: undo/redo, save/load
        ├── core/
        │   ├── image.py         ← Image create/resize/crop/rotate/flip
        │   ├── layers.py        ← Layer CRUD, opacity, blend modes
        │   ├── filters.py       ← 19 GIMP-equivalent filters
        │   ├── selection.py     ← Rect/ellipse/all/invert selections
        │   ├── text.py          ← Text layer creation and editing
        │   └── export.py        ← Script-Fu script generation for export
        └── tests/
            └── test_tools.py    ← 120+ tests (no GIMP required)
```

## Filters Available

`gaussian_blur`, `motion_blur`, `sharpen`, `unsharp_mask`, `brightness_contrast`,
`hue_saturation`, `curves`, `levels`, `color_balance`, `invert`, `desaturate`,
`posterize`, `threshold`, `edge_detect`, `emboss`, `noise_reduction`, `add_noise`,
`pixelize`, `vignette`

## Blend Modes

`normal`, `multiply`, `screen`, `overlay`, `darken`, `lighten`,
`color-dodge`, `color-burn`, `hard-light`, `soft-light`,
`difference`, `exclusion`, `hue`, `saturation`, `color`, `luminosity`

## Export Formats

`PNG`, `JPEG`, `WEBP`, `BMP`, `TIFF`, `GIF`, `ICO`

## Running Tests

```bash
cd gimp/agent-harness
pip install -e ".[dev]"
python -m pytest mcp_anything/gimp/tests/ -v
```

No GIMP binary required. All 120+ tests work on pure Python dicts.

## Export Flow

The `export_image` tool generates a GIMP **Script-Fu** script (`.scm`) and returns the command to run it:

```python
result = export_image(output_path="/tmp/output.png", fmt="PNG")
# result["command"] -> "gimp -i -b '(load \"/tmp/output_script.scm\")' -b '(gimp-quit 0)'"
# Run this command with GIMP installed to produce the actual image file
```

## Resources

- `gimp://image/current` — Current image metadata as JSON
- `gimp://layers/list` — All layers as JSON  
- `gimp://selection/active` — Active selection as JSON

## Prompts

- `photo_retouch_workflow` — Step-by-step photo retouching guide
- `composite_workflow` — Layer compositing guide
