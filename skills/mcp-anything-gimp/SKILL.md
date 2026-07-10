# Skill: mcp-anything-gimp

Use the GIMP MCP server to create and edit images through natural language. Controls GIMP-compatible image operations via MCP tools — no GIMP binary required for state management.

## When to use this skill

Load this skill when the user wants to:
- Create or edit images programmatically
- Composite layers or apply photo effects
- Generate retouched photos or design assets
- Export images in various formats
- Build image pipelines with AI-driven edits

## Quick Reference

### Starting a session

Always start with `image_create` or `image_open`:

```
image_create(width=1920, height=1080, mode="RGB", name="MyProject")
```

Or open a saved session:
```
image_open(path="/path/to/project.gimp-mcp.json")
```

### Core workflow pattern

1. **Create image** → `image_create`
2. **Add layers** → `layer_add` (name, opacity, mode)
3. **Apply adjustments** → `filter_brightness_contrast`, `filter_blur`, etc.
4. **Add text if needed** → `text_add`
5. **Make selections if needed** → `selection_rectangle`, `selection_ellipse`
6. **Flatten** → `image_flatten` (optional)
7. **Export** → `export_image` → run the returned command

### Available tools (40+)

**Image:** `image_create`, `image_open`, `image_save`, `image_info`, `image_resize`, `image_crop`, `image_rotate`, `image_flip`, `image_flatten`, `image_scale_canvas`, `image_set_dpi`

**Layers:** `layer_add`, `layer_remove`, `layer_list`, `layer_get`, `layer_set_opacity`, `layer_set_mode`, `layer_set_visibility`, `layer_duplicate`, `layer_merge_visible`, `layer_reorder`, `layer_lock`

**Filters:** `filter_apply`, `filter_remove`, `filter_list`, `filter_list_available`, `filter_blur`, `filter_sharpen`, `filter_brightness_contrast`, `filter_hue_saturation`

**Selection:** `selection_rectangle`, `selection_ellipse`, `selection_all`, `selection_none`, `selection_invert`, `selection_grow`, `selection_feather`

**Text:** `text_add`, `text_set_content`, `text_set_font`, `text_set_color`

**Export:** `export_image`, `export_list_formats`

**Session:** `session_undo`, `session_redo`, `session_status`

### Common filter names

Use `filter_list_available()` to see all 19 filters:
- `gaussian_blur` — soften/blur
- `sharpen` — enhance edges
- `brightness_contrast` — tonal adjustment
- `hue_saturation` — color adjustment
- `invert` — negate colors
- `desaturate` — convert to grayscale
- `vignette` — darken edges
- `edge_detect` — outline edges
- `noise_reduction` — denoise
- `add_noise` — add grain/texture

### Blend modes for layers

`normal`, `multiply`, `screen`, `overlay`, `darken`, `lighten`, `color-dodge`, `color-burn`, `hard-light`, `soft-light`, `difference`, `exclusion`

## Workflow Examples

### Photo retouching

Use the built-in prompt:
```
photo_retouch_workflow(output_path="/tmp/retouched.png")
```

Or manually:
```
image_create(width=2400, height=1600)
layer_add(name="Photo")
layer_duplicate(index=0)
filter_brightness_contrast(layer_index=1, brightness=15, contrast=25)
filter_hue_saturation(layer_index=1, saturation=20)
filter_sharpen(layer_index=1, amount=40)
image_flatten()
export_image(output_path="/tmp/retouched.png", fmt="JPEG")
```

### Layer compositing

Use the built-in prompt:
```
composite_workflow(output_path="/tmp/composite.png")
```

Or manually:
```
image_create(width=1920, height=1080)
layer_add(name="Background")
layer_add(name="Overlay", opacity=60, mode="screen")
text_add(text="Title", x=200, y=200, font="Sans Bold", size=96, color="#ffffff")
layer_merge_visible()
export_image(output_path="/tmp/composite.png")
```

## Tips

- Use `session_undo()` to revert any operation — up to 50 levels
- Use `layer_list()` to see current layers and their indices before applying operations
- Use `filter_list_available()` to see all available filters
- Use `export_list_formats()` to see supported export formats
- The `export_image` tool generates a Script-Fu script + command — run the command with GIMP installed to actually write the file
- Save your work with `image_save(path="/path/to/project.json")` to preserve the session
- All operations work without GIMP installed; only the final export requires GIMP

## Resources

Read these resources for current state:
- `gimp://image/current` — current image info
- `gimp://layers/list` — all layers
- `gimp://selection/active` — active selection
