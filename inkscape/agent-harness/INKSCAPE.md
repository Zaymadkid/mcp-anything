# Inkscape / SVG: MCP-Anything SOP

## Architecture

Inkscape is a professional vector graphics editor using SVG as its native format.
This MCP harness controls SVG documents via a dict-based state model — no actual
Inkscape installation required.

## State Model

Document state is stored as a JSON dict:
- `name`: document name
- `width`, `height`, `units`: canvas dimensions
- `viewBox`: SVG viewBox attribute
- `elements`: list of SVG element objects (rect, circle, ellipse, line, path, text, polygon)
- `groups`: list of element group definitions
- `defs`: list of reusable definitions (gradients, patterns, etc.)

## Tool Groups

| Group | Tools |
|-------|-------|
| Document | doc_new, doc_info, doc_set_canvas, doc_set_viewbox, doc_list_elements, doc_get_element, doc_remove_element |
| Elements | elem_add_rect, elem_add_circle, elem_add_ellipse, elem_add_line, elem_add_path, elem_add_text, elem_add_polygon, elem_duplicate |
| Transform | transform_translate, transform_scale, transform_rotate, transform_reset, transform_flip_h, transform_flip_v |
| Style | style_set_fill, style_set_stroke, style_set_opacity, style_set_fill_none, style_set_stroke_dash, style_set_stroke_linecap |
| Export | export_generate_svg, export_info, export_list_formats |
| Session | session_undo, session_redo, session_status |

## Element Types

`rect`, `circle`, `ellipse`, `line`, `path`, `text`, `polygon`

## Export Formats

`PNG`, `PDF`, `EPS`, `EMF`, `SVG`

## Supported Units

`px`, `mm`, `cm`, `in`, `pt`

## Installation

```bash
cd inkscape/agent-harness
pip install -e .
python -m mcp_anything.inkscape  # starts stdio MCP server
```

## Example Workflow

```python
# 1. Create a new document
doc_new(width=800, height=600, units="px", name="Logo")

# 2. Add shapes
elem_add_rect(x=10, y=10, width=200, height=100)
elem_add_circle(cx=400, cy=300, r=150)
elem_add_text(x=50, y=50, text="Hello SVG", font_size=24)

# 3. Style elements
style_set_fill(index=0, color="#ff0000")
style_set_stroke(index=0, color="#000000", width=2)
style_set_opacity(index=1, opacity=0.8)

# 4. Transform
transform_translate(index=0, dx=50, dy=20)
transform_rotate(index=1, angle=45)

# 5. Export
export_generate_svg()   # returns SVG XML string
export_info(output_path="/tmp/logo.png", fmt="PNG")
```
