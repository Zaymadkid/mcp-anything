"""
GIMP MCP Server — Control GIMP via MCP protocol.

Run:
    python -m mcp_anything.gimp
    python -m mcp_anything.gimp.server

Install and run via Claude Desktop or OpenCode MCP config.
"""

from fastmcp import FastMCP
from typing import Optional, Annotated
from pydantic import Field
import json
import os

from mcp_anything.gimp.state import GIMPState
from mcp_anything.gimp.core import image as image_mod
from mcp_anything.gimp.core import layers as layers_mod
from mcp_anything.gimp.core import filters as filters_mod
from mcp_anything.gimp.core import selection as selection_mod
from mcp_anything.gimp.core import text as text_mod
from mcp_anything.gimp.core import export as export_mod

# ── Server & State ──────────────────────────────────────────────
mcp = FastMCP(
    "GIMP",
    version="1.0.0",
    instructions=(
        "Control GIMP via MCP — create images, manage layers, apply filters, "
        "make selections, add text, and export images"
    ),
)
_state = GIMPState()


def _require_project() -> dict:
    if not _state.has_project():
        raise RuntimeError("No active image. Call image_create or image_open first.")
    return _state.project


# ── Image Tools ─────────────────────────────────────────────────

@mcp.tool()
def image_create(
    width: Annotated[int, Field(description="Image width in pixels", ge=1)] = 800,
    height: Annotated[int, Field(description="Image height in pixels", ge=1)] = 600,
    mode: Annotated[str, Field(description="Color mode: RGB, RGBA, L, LA, CMYK, P")] = "RGB",
    background: Annotated[str, Field(description="Background color as hex (e.g. #ffffff)")] = "#ffffff",
    name: Annotated[str, Field(description="Image name")] = "untitled",
    save_path: Annotated[Optional[str], Field(description="Path to save image JSON (optional)")] = None,
) -> dict:
    """Create a new GIMP image. Returns image info."""
    project = image_mod.create_image(width=width, height=height, mode=mode, background=background, name=name)
    _state.set_project(project, save_path)
    if save_path:
        _state.save(save_path)
    return image_mod.get_image_info(project)


@mcp.tool()
def image_open(
    path: Annotated[str, Field(description="Path to .gimp-mcp.json image file")],
) -> dict:
    """Open an existing GIMP image from a JSON file."""
    project = _state.load(path)
    return image_mod.get_image_info(project)


@mcp.tool()
def image_save(
    path: Annotated[Optional[str], Field(description="Save path (uses last path if omitted)")] = None,
) -> dict:
    """Save the current image to JSON."""
    _require_project()
    saved_path = _state.save(path)
    return {"saved": True, "path": saved_path}


@mcp.tool()
def image_info() -> dict:
    """Get information about the current image."""
    project = _require_project()
    return image_mod.get_image_info(project)


@mcp.tool()
def image_resize(
    width: Annotated[int, Field(description="New width in pixels", ge=1)],
    height: Annotated[int, Field(description="New height in pixels", ge=1)],
    resample: Annotated[str, Field(description="Resampling: NEAREST, BOX, BILINEAR, HAMMING, BICUBIC, LANCZOS")] = "LANCZOS",
) -> dict:
    """Resize the current image."""
    project = _require_project()
    _state.snapshot(f"Resize to {width}x{height}")
    return image_mod.resize_image(project, width, height, resample)


@mcp.tool()
def image_crop(
    x: Annotated[int, Field(description="Left edge of crop region", ge=0)],
    y: Annotated[int, Field(description="Top edge of crop region", ge=0)],
    width: Annotated[int, Field(description="Width of crop region", ge=1)],
    height: Annotated[int, Field(description="Height of crop region", ge=1)],
) -> dict:
    """Crop the current image."""
    project = _require_project()
    _state.snapshot(f"Crop to {width}x{height} at {x},{y}")
    return image_mod.crop_image(project, x, y, width, height)


@mcp.tool()
def image_rotate(
    angle: Annotated[float, Field(description="Rotation angle in degrees")],
    expand: Annotated[bool, Field(description="Expand canvas to fit rotated image")] = False,
) -> dict:
    """Rotate the current image."""
    project = _require_project()
    _state.snapshot(f"Rotate {angle}°")
    return image_mod.rotate_image(project, angle, expand)


@mcp.tool()
def image_flip(
    axis: Annotated[str, Field(description="Flip axis: 'horizontal' or 'vertical'")],
) -> dict:
    """Flip the current image horizontally or vertically."""
    project = _require_project()
    _state.snapshot(f"Flip {axis}")
    return image_mod.flip_image(project, axis)


@mcp.tool()
def image_flatten() -> dict:
    """Flatten all layers into one background layer."""
    project = _require_project()
    _state.snapshot("Flatten image")
    return image_mod.flatten_image(project)


@mcp.tool()
def image_scale_canvas(
    width: Annotated[int, Field(description="New canvas width", ge=1)],
    height: Annotated[int, Field(description="New canvas height", ge=1)],
    anchor: Annotated[str, Field(description="Anchor position: center, top-left, top-right, etc.")] = "center",
) -> dict:
    """Scale the canvas without scaling the image content."""
    project = _require_project()
    _state.snapshot(f"Scale canvas to {width}x{height}")
    return image_mod.scale_canvas(project, width, height, anchor)


@mcp.tool()
def image_set_dpi(
    dpi: Annotated[int, Field(description="DPI (dots per inch)", ge=1)],
) -> dict:
    """Set the image DPI/resolution."""
    project = _require_project()
    _state.snapshot(f"Set DPI to {dpi}")
    return image_mod.set_dpi(project, dpi)


# ── Layer Tools ─────────────────────────────────────────────────

@mcp.tool()
def layer_add(
    name: Annotated[Optional[str], Field(description="Layer name (auto-generated if omitted)")] = None,
    layer_type: Annotated[str, Field(description="Layer type: raster, vector")] = "raster",
    width: Annotated[Optional[int], Field(description="Layer width (defaults to image width)")] = None,
    height: Annotated[Optional[int], Field(description="Layer height (defaults to image height)")] = None,
    x: Annotated[int, Field(description="Layer x offset")] = 0,
    y: Annotated[int, Field(description="Layer y offset")] = 0,
    opacity: Annotated[int, Field(description="Layer opacity 0-100", ge=0, le=100)] = 100,
    mode: Annotated[str, Field(description="Blend mode: normal, multiply, screen, overlay, etc.")] = "normal",
) -> dict:
    """Add a new layer to the current image."""
    project = _require_project()
    _state.snapshot(f"Add layer: {name or 'new layer'}")
    return layers_mod.add_layer(project, name=name, layer_type=layer_type,
                                width=width, height=height, x=x, y=y,
                                opacity=opacity, mode=mode)


@mcp.tool()
def layer_remove(
    index: Annotated[int, Field(description="Index of the layer to remove", ge=0)],
) -> dict:
    """Remove a layer by index."""
    project = _require_project()
    _state.snapshot(f"Remove layer {index}")
    return layers_mod.remove_layer(project, index)


@mcp.tool()
def layer_list() -> list:
    """List all layers in the current image."""
    project = _require_project()
    return layers_mod.list_layers(project)


@mcp.tool()
def layer_get(
    index: Annotated[int, Field(description="Layer index", ge=0)],
) -> dict:
    """Get detailed info about a specific layer."""
    project = _require_project()
    return layers_mod.get_layer(project, index)


@mcp.tool()
def layer_set_opacity(
    index: Annotated[int, Field(description="Layer index", ge=0)],
    opacity: Annotated[int, Field(description="Opacity 0-100", ge=0, le=100)],
) -> dict:
    """Set layer opacity."""
    project = _require_project()
    _state.snapshot(f"Set layer {index} opacity to {opacity}")
    return layers_mod.set_layer_opacity(project, index, opacity)


@mcp.tool()
def layer_set_mode(
    index: Annotated[int, Field(description="Layer index", ge=0)],
    mode: Annotated[str, Field(description="Blend mode: normal, multiply, screen, overlay, etc.")],
) -> dict:
    """Set layer blend mode."""
    project = _require_project()
    _state.snapshot(f"Set layer {index} mode to {mode}")
    return layers_mod.set_layer_mode(project, index, mode)


@mcp.tool()
def layer_set_visibility(
    index: Annotated[int, Field(description="Layer index", ge=0)],
    visible: Annotated[bool, Field(description="Whether the layer is visible")],
) -> dict:
    """Show or hide a layer."""
    project = _require_project()
    _state.snapshot(f"Set layer {index} visible={visible}")
    return layers_mod.set_layer_visibility(project, index, visible)


@mcp.tool()
def layer_duplicate(
    index: Annotated[int, Field(description="Layer index to duplicate", ge=0)],
) -> dict:
    """Duplicate a layer."""
    project = _require_project()
    _state.snapshot(f"Duplicate layer {index}")
    return layers_mod.duplicate_layer(project, index)


@mcp.tool()
def layer_merge_visible() -> dict:
    """Merge all visible layers into one."""
    project = _require_project()
    _state.snapshot("Merge visible layers")
    return layers_mod.merge_visible(project)


@mcp.tool()
def layer_reorder(
    from_index: Annotated[int, Field(description="Current layer index", ge=0)],
    to_index: Annotated[int, Field(description="Target layer index", ge=0)],
) -> list:
    """Move a layer to a different position in the stack."""
    project = _require_project()
    _state.snapshot(f"Reorder layer {from_index} to {to_index}")
    return layers_mod.reorder_layer(project, from_index, to_index)


@mcp.tool()
def layer_lock(
    index: Annotated[int, Field(description="Layer index", ge=0)],
    locked: Annotated[bool, Field(description="Whether to lock the layer")] = True,
) -> dict:
    """Lock or unlock a layer to prevent edits."""
    project = _require_project()
    _state.snapshot(f"{'Lock' if locked else 'Unlock'} layer {index}")
    return layers_mod.lock_layer(project, index, locked)


# ── Filter Tools ────────────────────────────────────────────────

@mcp.tool()
def filter_apply(
    layer_index: Annotated[int, Field(description="Layer index to apply filter to", ge=0)],
    filter_name: Annotated[str, Field(description="Filter name (use filter_list_available to see options)")],
    params: Annotated[Optional[str], Field(description="Filter parameters as JSON string (optional)")] = None,
) -> dict:
    """Apply a filter to a layer."""
    project = _require_project()
    _state.snapshot(f"Apply filter {filter_name} to layer {layer_index}")
    kwargs = json.loads(params) if params else {}
    return filters_mod.apply_filter(project, layer_index, filter_name, **kwargs)


@mcp.tool()
def filter_remove(
    layer_index: Annotated[int, Field(description="Layer index", ge=0)],
    filter_index: Annotated[int, Field(description="Filter index within the layer", ge=0)],
) -> dict:
    """Remove a filter from a layer."""
    project = _require_project()
    _state.snapshot(f"Remove filter {filter_index} from layer {layer_index}")
    return filters_mod.remove_filter(project, layer_index, filter_index)


@mcp.tool()
def filter_list(
    layer_index: Annotated[int, Field(description="Layer index", ge=0)],
) -> list:
    """List filters applied to a specific layer."""
    project = _require_project()
    return filters_mod.list_layer_filters(project, layer_index)


@mcp.tool()
def filter_list_available() -> list:
    """List all available GIMP filters."""
    return filters_mod.list_filters()


@mcp.tool()
def filter_blur(
    layer_index: Annotated[int, Field(description="Layer index", ge=0)],
    radius: Annotated[float, Field(description="Blur radius in pixels", gt=0)] = 2.0,
) -> dict:
    """Apply Gaussian blur to a layer."""
    project = _require_project()
    _state.snapshot(f"Blur layer {layer_index} (radius={radius})")
    return filters_mod.blur(project, layer_index, radius)


@mcp.tool()
def filter_sharpen(
    layer_index: Annotated[int, Field(description="Layer index", ge=0)],
    amount: Annotated[int, Field(description="Sharpen amount 0-100", ge=0, le=100)] = 50,
) -> dict:
    """Sharpen a layer."""
    project = _require_project()
    _state.snapshot(f"Sharpen layer {layer_index} (amount={amount})")
    return filters_mod.sharpen(project, layer_index, amount)


@mcp.tool()
def filter_brightness_contrast(
    layer_index: Annotated[int, Field(description="Layer index", ge=0)],
    brightness: Annotated[int, Field(description="Brightness adjustment -127 to 127", ge=-127, le=127)] = 0,
    contrast: Annotated[int, Field(description="Contrast adjustment -127 to 127", ge=-127, le=127)] = 0,
) -> dict:
    """Adjust brightness and contrast of a layer."""
    project = _require_project()
    _state.snapshot(f"Brightness/contrast on layer {layer_index}")
    return filters_mod.adjust_brightness_contrast(project, layer_index, brightness, contrast)


@mcp.tool()
def filter_hue_saturation(
    layer_index: Annotated[int, Field(description="Layer index", ge=0)],
    hue: Annotated[int, Field(description="Hue rotation -180 to 180", ge=-180, le=180)] = 0,
    saturation: Annotated[int, Field(description="Saturation adjustment")] = 0,
    lightness: Annotated[int, Field(description="Lightness adjustment")] = 0,
) -> dict:
    """Adjust hue, saturation and lightness of a layer."""
    project = _require_project()
    _state.snapshot(f"Hue/saturation on layer {layer_index}")
    return filters_mod.adjust_hue_saturation(project, layer_index, hue, saturation, lightness)


# ── Selection Tools ─────────────────────────────────────────────

@mcp.tool()
def selection_rectangle(
    x: Annotated[int, Field(description="Left edge of selection", ge=0)],
    y: Annotated[int, Field(description="Top edge of selection", ge=0)],
    width: Annotated[int, Field(description="Selection width", ge=1)],
    height: Annotated[int, Field(description="Selection height", ge=1)],
    feather: Annotated[float, Field(description="Feather radius in pixels", ge=0)] = 0.0,
    mode: Annotated[str, Field(description="Selection mode: replace, add, subtract, intersect")] = "replace",
) -> dict:
    """Create a rectangular selection."""
    project = _require_project()
    _state.snapshot("Rectangle selection")
    return selection_mod.select_rectangle(project, x, y, width, height, feather, mode)


@mcp.tool()
def selection_ellipse(
    x: Annotated[int, Field(description="Left edge of ellipse bounding box", ge=0)],
    y: Annotated[int, Field(description="Top edge of ellipse bounding box", ge=0)],
    width: Annotated[int, Field(description="Ellipse bounding width", ge=1)],
    height: Annotated[int, Field(description="Ellipse bounding height", ge=1)],
    feather: Annotated[float, Field(description="Feather radius in pixels", ge=0)] = 0.0,
    mode: Annotated[str, Field(description="Selection mode: replace, add, subtract, intersect")] = "replace",
) -> dict:
    """Create an elliptical selection."""
    project = _require_project()
    _state.snapshot("Ellipse selection")
    return selection_mod.select_ellipse(project, x, y, width, height, feather, mode)


@mcp.tool()
def selection_all() -> dict:
    """Select the entire image."""
    project = _require_project()
    return selection_mod.select_all(project)


@mcp.tool()
def selection_none() -> dict:
    """Deselect all (remove active selection)."""
    project = _require_project()
    return selection_mod.select_none(project)


@mcp.tool()
def selection_invert() -> dict:
    """Invert the current selection."""
    project = _require_project()
    _state.snapshot("Invert selection")
    return selection_mod.invert_selection(project)


@mcp.tool()
def selection_grow(
    pixels: Annotated[int, Field(description="Number of pixels to grow the selection", ge=1)],
) -> dict:
    """Grow the current selection by a number of pixels."""
    project = _require_project()
    _state.snapshot(f"Grow selection by {pixels}px")
    return selection_mod.grow_selection(project, pixels)


@mcp.tool()
def selection_feather(
    radius: Annotated[float, Field(description="Feather radius in pixels", ge=0)],
) -> dict:
    """Feather the edges of the current selection."""
    project = _require_project()
    _state.snapshot(f"Feather selection by {radius}px")
    return selection_mod.feather_selection(project, radius)


# ── Text Tools ──────────────────────────────────────────────────

@mcp.tool()
def text_add(
    text: Annotated[str, Field(description="Text content")],
    x: Annotated[int, Field(description="X position")] = 0,
    y: Annotated[int, Field(description="Y position")] = 0,
    font: Annotated[str, Field(description="Font family name")] = "Sans",
    size: Annotated[int, Field(description="Font size in pixels", ge=1)] = 24,
    color: Annotated[str, Field(description="Text color as hex (e.g. #000000)")] = "#000000",
    antialias: Annotated[bool, Field(description="Enable antialiasing")] = True,
    name: Annotated[Optional[str], Field(description="Layer name (auto-generated if omitted)")] = None,
) -> dict:
    """Add a text layer to the current image."""
    project = _require_project()
    _state.snapshot(f"Add text: {text[:20]}")
    return text_mod.add_text_layer(project, text=text, x=x, y=y, font=font,
                                   size=size, color=color, antialias=antialias, name=name)


@mcp.tool()
def text_set_content(
    layer_index: Annotated[int, Field(description="Text layer index", ge=0)],
    text: Annotated[str, Field(description="New text content")],
) -> dict:
    """Change the text content of a text layer."""
    project = _require_project()
    _state.snapshot(f"Update text on layer {layer_index}")
    return text_mod.set_text_content(project, layer_index, text)


@mcp.tool()
def text_set_font(
    layer_index: Annotated[int, Field(description="Text layer index", ge=0)],
    font: Annotated[str, Field(description="Font family name")],
    size: Annotated[Optional[int], Field(description="New font size in pixels (optional)", ge=1)] = None,
) -> dict:
    """Change the font and/or size of a text layer."""
    project = _require_project()
    _state.snapshot(f"Set font on layer {layer_index}")
    return text_mod.set_text_font(project, layer_index, font, size)


@mcp.tool()
def text_set_color(
    layer_index: Annotated[int, Field(description="Text layer index", ge=0)],
    color: Annotated[str, Field(description="Text color as hex (e.g. #ff0000)")],
) -> dict:
    """Change the color of a text layer."""
    project = _require_project()
    _state.snapshot(f"Set text color on layer {layer_index}")
    return text_mod.set_text_color(project, layer_index, color)


# ── Export Tools ────────────────────────────────────────────────

@mcp.tool()
def export_image(
    output_path: Annotated[str, Field(description="Output file path (e.g. /tmp/image.png)")],
    fmt: Annotated[str, Field(description="Export format: PNG, JPEG, WEBP, BMP, TIFF, GIF, ICO")] = "PNG",
) -> dict:
    """Generate a GIMP Script-Fu export script. Returns the script and command to run it."""
    project = _require_project()
    return export_mod.export_info(project, output_path, fmt)


@mcp.tool()
def export_list_formats() -> list:
    """List all supported export formats."""
    return export_mod.list_formats()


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
    """Get current session status (image loaded, modified, undo/redo levels)."""
    return _state.status()


# ── Resources ───────────────────────────────────────────────────

@mcp.resource("gimp://image/current")
def resource_current_image() -> str:
    """Current image state as JSON."""
    if not _state.has_project():
        return json.dumps({"error": "No active image"})
    return json.dumps(image_mod.get_image_info(_state.project), indent=2)


@mcp.resource("gimp://layers/list")
def resource_layers() -> str:
    """All layers in current image as JSON."""
    if not _state.has_project():
        return json.dumps([])
    return json.dumps(layers_mod.list_layers(_state.project), indent=2)


@mcp.resource("gimp://selection/active")
def resource_selection() -> str:
    """Active selection in current image as JSON."""
    if not _state.has_project():
        return json.dumps([])
    return json.dumps(_state.project.get("selections", []), indent=2)


# ── Prompts ─────────────────────────────────────────────────────

@mcp.prompt()
def photo_retouch_workflow(output_path: str = "/tmp/retouched.png") -> str:
    """Guide the agent through a photo retouching workflow."""
    return f"""You are retouching a photo with GIMP via MCP tools. Follow this workflow:

1. Open the image: image_open(path="/path/to/photo.gimp-mcp.json")
   Or create a new one: image_create(width=1920, height=1080, mode="RGB")

2. Duplicate the background layer: layer_duplicate(index=0)

3. Adjust brightness/contrast: filter_brightness_contrast(layer_index=1, brightness=10, contrast=20)

4. Improve colors: filter_hue_saturation(layer_index=1, saturation=15, lightness=5)

5. Reduce noise: filter_apply(layer_index=1, filter_name="noise_reduction")

6. Sharpen the image: filter_sharpen(layer_index=1, amount=30)

7. Add a vignette: filter_apply(layer_index=1, filter_name="vignette", params='{{"radius": 0.7, "softness": 0.4}}')

8. Flatten and export: 
   image_flatten()
   export_image(output_path="{output_path}", fmt="PNG")
   Run the returned command to actually export via GIMP

Available tools: image_create, image_open, image_save, image_info, image_resize, image_crop, image_rotate, image_flip, image_flatten, layer_add, layer_remove, layer_list, layer_set_opacity, layer_set_mode, filter_apply, filter_blur, filter_sharpen, filter_brightness_contrast, filter_hue_saturation, selection_rectangle, selection_all, text_add, export_image, session_undo, session_status
"""


@mcp.prompt()
def composite_workflow(output_path: str = "/tmp/composite.png") -> str:
    """Guide the agent through a layer compositing workflow."""
    return f"""GIMP layer compositing workflow:

1. Create canvas: image_create(width=1920, height=1080, name="Composite")

2. Add base layer: layer_add(name="Background", opacity=100, mode="normal")

3. Add overlay layer: layer_add(name="Overlay", opacity=75, mode="multiply")

4. Add text: text_add(text="Hello World", x=100, y=100, font="Sans Bold", size=72, color="#ffffff")

5. Add selection and fill: 
   selection_rectangle(x=0, y=0, width=960, height=540)
   
6. Adjust individual layers:
   layer_set_opacity(index=1, opacity=60)
   layer_set_mode(index=1, mode="screen")
   filter_blur(layer_index=1, radius=3.0)

7. Merge and export:
   layer_merge_visible()
   export_image(output_path="{output_path}", fmt="PNG")
   Run the returned command with GIMP to export

Use layer_list() to see all layers and their indices.
Use filter_list_available() to see all available filters.
"""


# ── Entry Point ─────────────────────────────────────────────────
if __name__ == "__main__":
    mcp.run()
