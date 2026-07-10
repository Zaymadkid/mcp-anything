# MCP-Anything Inkscape / SVG Skill

## Purpose

Create and edit SVG documents — add shapes, style them, apply transforms,
and export — via MCP tools. No Inkscape installation required.

## Quick Start

```bash
cd inkscape/agent-harness
pip install -e .
python -m mcp_anything.inkscape    # starts the stdio MCP server
```

## Architecture

All document state is a single `dict` managed by `InkscapeState`:
- `name`, `width`, `height`, `units` — canvas metadata
- `viewBox` — SVG viewBox string
- `elements` — list of element dicts (rect, circle, ellipse, line, path, text, polygon)
- `groups`, `defs` — grouping and reusable definitions

Each element dict has: `index`, `type`, `id`, geometry fields, `style` dict, `transform` string, `group`.

Undo/redo stacks let you revert any mutation.

## Workflow

```
doc_new(width=800, height=600, units="px", name="Logo")
elem_add_rect(x=10, y=10, width=200, height=100)
elem_add_circle(cx=400, cy=300, r=150)
elem_add_text(x=50, y=50, text="Hello SVG", font_size=24)
style_set_fill(index=0, color="#4488ff")
style_set_stroke(index=0, color="#000000", width=2)
transform_translate(index=0, dx=20, dy=10)
transform_rotate(index=1, angle=30, cx=400, cy=300)
export_generate_svg()          # returns full SVG XML string
export_info(output_path="/tmp/logo.png", fmt="PNG")
```

## Tool Reference

| Group | Tools |
|-------|-------|
| Document | `doc_new`, `doc_info`, `doc_set_canvas`, `doc_set_viewbox`, `doc_list_elements`, `doc_get_element`, `doc_remove_element` |
| Elements | `elem_add_rect`, `elem_add_circle`, `elem_add_ellipse`, `elem_add_line`, `elem_add_path`, `elem_add_text`, `elem_add_polygon`, `elem_duplicate` |
| Transform | `transform_translate`, `transform_scale`, `transform_rotate`, `transform_reset`, `transform_flip_h`, `transform_flip_v` |
| Style | `style_set_fill`, `style_set_stroke`, `style_set_opacity`, `style_set_fill_none`, `style_set_stroke_dash`, `style_set_stroke_linecap` |
| Export | `export_generate_svg`, `export_info`, `export_list_formats` |
| Session | `session_undo`, `session_redo`, `session_status` |

## Element Types

`rect` · `circle` · `ellipse` · `line` · `path` · `text` · `polygon`

## Supported Units

`px` · `mm` · `cm` · `in` · `pt`

## Export Formats

`PNG` · `PDF` · `EPS` · `EMF` · `SVG`

## Style Values

- Colors: any CSS color — `#rrggbb`, `rgb(r,g,b)`, named colors like `red`
- Opacity: `0.0` (transparent) to `1.0` (opaque)
- Stroke linecap: `butt` · `round` · `square`
- Stroke linejoin: `miter` · `round` · `bevel`

## Rules

1. Always call `doc_new()` before any other tool.
2. Elements are referenced by zero-based `index` — check `doc_list_elements()` if unsure.
3. Transforms accumulate (each call appends to the transform string); use `transform_reset()` to clear.
4. `export_generate_svg()` returns the SVG string directly — no file I/O required.
5. Use `session_undo()` to roll back unwanted changes.
