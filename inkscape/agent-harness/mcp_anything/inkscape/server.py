"""
Inkscape/SVG MCP Server — Create and edit SVG documents via MCP protocol.

Run:
    python -m mcp_anything.inkscape
    python -m mcp_anything.inkscape.server

Install and run via Claude Desktop or OpenCode MCP config.
"""

from fastmcp import FastMCP
from typing import Optional, Annotated
from pydantic import Field
import json

from mcp_anything.inkscape.state import InkscapeState
from mcp_anything.inkscape.core import document as doc_mod
from mcp_anything.inkscape.core import elements as elem_mod
from mcp_anything.inkscape.core import transform as transform_mod
from mcp_anything.inkscape.core import style as style_mod
from mcp_anything.inkscape.core import export as export_mod

# ── Server & State ──────────────────────────────────────────────
mcp = FastMCP(
    "Inkscape",
    version="1.0.0",
    instructions="Create and edit SVG documents via MCP — add shapes, apply styles, transform, and export",
)
_state = InkscapeState()


def _require_doc() -> dict:
    if not _state.has_doc():
        raise RuntimeError("No active document. Call doc_new first.")
    return _state.doc


# ── Document Tools ───────────────────────────────────────────────

@mcp.tool()
def doc_new(
    width: Annotated[float, Field(description="Canvas width", gt=0)] = 800.0,
    height: Annotated[float, Field(description="Canvas height", gt=0)] = 600.0,
    units: Annotated[str, Field(description="Units: px, mm, cm, in, pt")] = "px",
    name: Annotated[str, Field(description="Document name")] = "untitled",
) -> dict:
    """Create a new SVG document."""
    data = doc_mod.create_document(width=width, height=height, units=units, name=name)
    _state.set_doc(data)
    return doc_mod.get_document_info(data)


@mcp.tool()
def doc_info() -> dict:
    """Get information about the current document."""
    d = _require_doc()
    return doc_mod.get_document_info(d)


@mcp.tool()
def doc_set_canvas(
    width: Annotated[float, Field(description="New width", gt=0)],
    height: Annotated[float, Field(description="New height", gt=0)],
) -> dict:
    """Resize the canvas."""
    d = _require_doc()
    _state.snapshot("Resize canvas")
    return doc_mod.set_canvas(d, width, height)


@mcp.tool()
def doc_set_viewbox(
    width: Annotated[float, Field(description="ViewBox width")] = 800,
    height: Annotated[float, Field(description="ViewBox height")] = 600,
    x: Annotated[float, Field(description="ViewBox origin X")] = 0,
    y: Annotated[float, Field(description="ViewBox origin Y")] = 0,
) -> dict:
    """Set the SVG viewBox attribute."""
    d = _require_doc()
    _state.snapshot("Set viewBox")
    return doc_mod.set_viewbox(d, x, y, width, height)


@mcp.tool()
def doc_list_elements() -> list:
    """List all elements in the document."""
    d = _require_doc()
    return doc_mod.list_elements(d)


@mcp.tool()
def doc_get_element(
    index: Annotated[int, Field(description="Element index (0-based)", ge=0)],
) -> dict:
    """Get a specific element by index."""
    d = _require_doc()
    return doc_mod.get_element(d, index)


@mcp.tool()
def doc_remove_element(
    index: Annotated[int, Field(description="Element index to remove", ge=0)],
) -> dict:
    """Remove an element from the document."""
    d = _require_doc()
    _state.snapshot(f"Remove element {index}")
    return doc_mod.remove_element(d, index)


# ── Element Tools ────────────────────────────────────────────────

@mcp.tool()
def elem_add_rect(
    x: Annotated[float, Field(description="X position")] = 0,
    y: Annotated[float, Field(description="Y position")] = 0,
    width: Annotated[float, Field(description="Width", gt=0)] = 100,
    height: Annotated[float, Field(description="Height", gt=0)] = 100,
    rx: Annotated[float, Field(description="Corner radius X", ge=0)] = 0,
    ry: Annotated[float, Field(description="Corner radius Y", ge=0)] = 0,
    id: Annotated[Optional[str], Field(description="Element ID (auto-generated if omitted)")] = None,
) -> dict:
    """Add a rectangle to the document."""
    d = _require_doc()
    _state.snapshot("Add rect")
    return elem_mod.add_rect(d, x=x, y=y, width=width, height=height, rx=rx, ry=ry, id=id)


@mcp.tool()
def elem_add_circle(
    cx: Annotated[float, Field(description="Center X")] = 0,
    cy: Annotated[float, Field(description="Center Y")] = 0,
    r: Annotated[float, Field(description="Radius", gt=0)] = 50,
    id: Annotated[Optional[str], Field(description="Element ID")] = None,
) -> dict:
    """Add a circle to the document."""
    d = _require_doc()
    _state.snapshot("Add circle")
    return elem_mod.add_circle(d, cx=cx, cy=cy, r=r, id=id)


@mcp.tool()
def elem_add_ellipse(
    cx: Annotated[float, Field(description="Center X")] = 0,
    cy: Annotated[float, Field(description="Center Y")] = 0,
    rx: Annotated[float, Field(description="X radius", gt=0)] = 100,
    ry: Annotated[float, Field(description="Y radius", gt=0)] = 50,
    id: Annotated[Optional[str], Field(description="Element ID")] = None,
) -> dict:
    """Add an ellipse to the document."""
    d = _require_doc()
    _state.snapshot("Add ellipse")
    return elem_mod.add_ellipse(d, cx=cx, cy=cy, rx=rx, ry=ry, id=id)


@mcp.tool()
def elem_add_line(
    x1: Annotated[float, Field(description="Start X")] = 0,
    y1: Annotated[float, Field(description="Start Y")] = 0,
    x2: Annotated[float, Field(description="End X")] = 100,
    y2: Annotated[float, Field(description="End Y")] = 100,
    id: Annotated[Optional[str], Field(description="Element ID")] = None,
) -> dict:
    """Add a line to the document."""
    d = _require_doc()
    _state.snapshot("Add line")
    return elem_mod.add_line(d, x1=x1, y1=y1, x2=x2, y2=y2, id=id)


@mcp.tool()
def elem_add_path(
    d: Annotated[str, Field(description="SVG path data (e.g. 'M 0 0 L 100 100')")],
    id: Annotated[Optional[str], Field(description="Element ID")] = None,
) -> dict:
    """Add a path element to the document."""
    doc = _require_doc()
    _state.snapshot("Add path")
    return elem_mod.add_path(doc, d=d, id=id)


@mcp.tool()
def elem_add_text(
    text: Annotated[str, Field(description="Text content")] = "Text",
    x: Annotated[float, Field(description="X position")] = 0,
    y: Annotated[float, Field(description="Y position")] = 0,
    font_family: Annotated[str, Field(description="Font family")] = "sans-serif",
    font_size: Annotated[float, Field(description="Font size in pixels", gt=0)] = 16,
    id: Annotated[Optional[str], Field(description="Element ID")] = None,
) -> dict:
    """Add a text element to the document."""
    d = _require_doc()
    _state.snapshot("Add text")
    return elem_mod.add_text(d, x=x, y=y, text=text, font_family=font_family,
                              font_size=font_size, id=id)


@mcp.tool()
def elem_add_polygon(
    points: Annotated[str, Field(description="Points as 'x1,y1 x2,y2 x3,y3 ...'")],
    id: Annotated[Optional[str], Field(description="Element ID")] = None,
) -> dict:
    """Add a polygon to the document."""
    d = _require_doc()
    _state.snapshot("Add polygon")
    return elem_mod.add_polygon(d, points=points, id=id)


@mcp.tool()
def elem_duplicate(
    index: Annotated[int, Field(description="Element index to duplicate", ge=0)],
) -> dict:
    """Duplicate an element."""
    d = _require_doc()
    _state.snapshot(f"Duplicate element {index}")
    return elem_mod.duplicate_element(d, index)


# ── Transform Tools ──────────────────────────────────────────────

@mcp.tool()
def transform_translate(
    index: Annotated[int, Field(description="Element index", ge=0)],
    dx: Annotated[float, Field(description="X offset")] = 0,
    dy: Annotated[float, Field(description="Y offset")] = 0,
) -> dict:
    """Translate (move) an element."""
    d = _require_doc()
    _state.snapshot(f"Translate element {index}")
    return transform_mod.translate(d, index, dx=dx, dy=dy)


@mcp.tool()
def transform_scale(
    index: Annotated[int, Field(description="Element index", ge=0)],
    sx: Annotated[float, Field(description="X scale factor")] = 1.0,
    sy: Annotated[Optional[float], Field(description="Y scale factor (uses sx if omitted)")] = None,
) -> dict:
    """Scale an element."""
    d = _require_doc()
    _state.snapshot(f"Scale element {index}")
    return transform_mod.scale_element(d, index, sx=sx, sy=sy)


@mcp.tool()
def transform_rotate(
    index: Annotated[int, Field(description="Element index", ge=0)],
    angle: Annotated[float, Field(description="Rotation angle in degrees")],
    cx: Annotated[Optional[float], Field(description="Rotation center X")] = None,
    cy: Annotated[Optional[float], Field(description="Rotation center Y")] = None,
) -> dict:
    """Rotate an element."""
    d = _require_doc()
    _state.snapshot(f"Rotate element {index}")
    return transform_mod.rotate_element(d, index, angle=angle, cx=cx, cy=cy)


@mcp.tool()
def transform_reset(
    index: Annotated[int, Field(description="Element index", ge=0)],
) -> dict:
    """Reset all transforms on an element."""
    d = _require_doc()
    _state.snapshot(f"Reset transform on element {index}")
    return transform_mod.reset_transform(d, index)


@mcp.tool()
def transform_flip_h(
    index: Annotated[int, Field(description="Element index", ge=0)],
) -> dict:
    """Flip an element horizontally."""
    d = _require_doc()
    _state.snapshot(f"Flip horizontal element {index}")
    return transform_mod.flip_horizontal(d, index)


@mcp.tool()
def transform_flip_v(
    index: Annotated[int, Field(description="Element index", ge=0)],
) -> dict:
    """Flip an element vertically."""
    d = _require_doc()
    _state.snapshot(f"Flip vertical element {index}")
    return transform_mod.flip_vertical(d, index)


# ── Style Tools ──────────────────────────────────────────────────

@mcp.tool()
def style_set_fill(
    index: Annotated[int, Field(description="Element index", ge=0)],
    color: Annotated[str, Field(description="Fill color (e.g. '#ff0000', 'red', 'rgb(255,0,0)')")],
    opacity: Annotated[float, Field(description="Fill opacity 0.0-1.0", ge=0, le=1)] = 1.0,
) -> dict:
    """Set fill color and opacity on an element."""
    d = _require_doc()
    _state.snapshot(f"Set fill on element {index}")
    return style_mod.set_fill(d, index, color=color, opacity=opacity)


@mcp.tool()
def style_set_stroke(
    index: Annotated[int, Field(description="Element index", ge=0)],
    color: Annotated[str, Field(description="Stroke color")],
    width: Annotated[float, Field(description="Stroke width in pixels", ge=0)] = 1.0,
    opacity: Annotated[float, Field(description="Stroke opacity 0.0-1.0", ge=0, le=1)] = 1.0,
) -> dict:
    """Set stroke color, width and opacity on an element."""
    d = _require_doc()
    _state.snapshot(f"Set stroke on element {index}")
    return style_mod.set_stroke(d, index, color=color, width=width, opacity=opacity)


@mcp.tool()
def style_set_opacity(
    index: Annotated[int, Field(description="Element index", ge=0)],
    opacity: Annotated[float, Field(description="Overall opacity 0.0-1.0", ge=0, le=1)],
) -> dict:
    """Set overall opacity on an element."""
    d = _require_doc()
    _state.snapshot(f"Set opacity on element {index}")
    return style_mod.set_opacity(d, index, opacity=opacity)


@mcp.tool()
def style_set_fill_none(
    index: Annotated[int, Field(description="Element index", ge=0)],
) -> dict:
    """Remove fill from an element (fill: none)."""
    d = _require_doc()
    _state.snapshot(f"Set fill none on element {index}")
    return style_mod.set_fill_none(d, index)


@mcp.tool()
def style_set_stroke_dash(
    index: Annotated[int, Field(description="Element index", ge=0)],
    dasharray: Annotated[str, Field(description="Dash array (e.g. '5,3' or '10,5,2,5')")],
) -> dict:
    """Set stroke dash pattern on an element."""
    d = _require_doc()
    _state.snapshot(f"Set stroke dash on element {index}")
    return style_mod.set_stroke_dash(d, index, dasharray=dasharray)


@mcp.tool()
def style_set_stroke_linecap(
    index: Annotated[int, Field(description="Element index", ge=0)],
    linecap: Annotated[str, Field(description="Line cap: butt, round, square")],
) -> dict:
    """Set stroke line cap style."""
    d = _require_doc()
    _state.snapshot(f"Set linecap on element {index}")
    return style_mod.set_stroke_linecap(d, index, linecap=linecap)


# ── Export Tools ─────────────────────────────────────────────────

@mcp.tool()
def export_generate_svg() -> str:
    """Generate and return the full SVG XML string for the current document."""
    d = _require_doc()
    return export_mod.generate_svg(d)


@mcp.tool()
def export_info(
    output_path: Annotated[str, Field(description="Output file path (e.g. /tmp/image.png)")],
    fmt: Annotated[str, Field(description="Export format: PNG, PDF, EPS, EMF, SVG")] = "PNG",
) -> dict:
    """Get export command info for the current document."""
    d = _require_doc()
    return export_mod.export_info(d, output_path, fmt=fmt)


@mcp.tool()
def export_list_formats() -> list:
    """List supported export formats."""
    return export_mod.list_export_formats()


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

@mcp.resource("inkscape://document/info")
def resource_doc_info() -> str:
    """Current document info as JSON."""
    if not _state.has_doc():
        return json.dumps({"error": "No active document"})
    return json.dumps(doc_mod.get_document_info(_state.doc), indent=2)


@mcp.resource("inkscape://document/svg")
def resource_svg() -> str:
    """Current document as SVG XML."""
    if not _state.has_doc():
        return '<svg xmlns="http://www.w3.org/2000/svg"/>'
    return export_mod.generate_svg(_state.doc)


@mcp.resource("inkscape://elements/list")
def resource_elements() -> str:
    """All elements as JSON."""
    if not _state.has_doc():
        return json.dumps([])
    return json.dumps(doc_mod.list_elements(_state.doc), indent=2)


# ── Prompts ──────────────────────────────────────────────────────

@mcp.prompt()
def svg_workflow(output_path: str = "/tmp/output.png") -> str:
    """Guide the agent through a complete SVG creation workflow."""
    return f"""You are creating an SVG document via MCP tools. Complete this workflow:

1. Create document: doc_new(width=800, height=600, units="px", name="MyDoc")
2. Add shapes: elem_add_rect(x=10, y=10, width=200, height=100)
3. Add circle: elem_add_circle(cx=400, cy=300, r=100)
4. Add text: elem_add_text(x=50, y=250, text="Hello SVG", font_size=32)
5. Style: style_set_fill(index=0, color="#4488ff")
6. Style: style_set_stroke(index=0, color="#000000", width=2)
7. Transform: transform_translate(index=0, dx=20, dy=10)
8. Export: export_generate_svg()  — returns the SVG XML
9. Save info: export_info(output_path="{output_path}", fmt="PNG")

Available tools: doc_new, doc_info, doc_set_canvas, doc_set_viewbox, doc_list_elements,
doc_get_element, doc_remove_element, elem_add_rect, elem_add_circle, elem_add_ellipse,
elem_add_line, elem_add_path, elem_add_text, elem_add_polygon, elem_duplicate,
transform_translate, transform_scale, transform_rotate, transform_reset,
transform_flip_h, transform_flip_v, style_set_fill, style_set_stroke, style_set_opacity,
style_set_fill_none, style_set_stroke_dash, style_set_stroke_linecap,
export_generate_svg, export_info, export_list_formats, session_undo, session_redo, session_status
"""


# ── Entry Point ──────────────────────────────────────────────────
if __name__ == "__main__":
    mcp.run()
