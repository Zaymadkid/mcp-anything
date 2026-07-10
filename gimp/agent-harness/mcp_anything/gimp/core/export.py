"""GIMP export operations."""
from typing import Optional
import os

FORMATS = ["PNG", "JPEG", "WEBP", "BMP", "TIFF", "GIF", "ICO"]


def generate_gimp_script(project: dict, output_path: str, fmt: str = "PNG") -> str:
    """Generate a GIMP Script-Fu script for export."""
    if fmt.upper() not in FORMATS:
        raise ValueError(f"Unknown format: {fmt}. Must be one of {FORMATS}")

    w = project["width"]
    h = project["height"]
    mode = project.get("mode", "RGB")
    layers = project.get("layers", [])

    lines = [
        "(let* (",
        f"  (image (car (gimp-image-new {w} {h} RGB)))",
    ]

    for i, layer in enumerate(layers):
        var = f"layer{i}"
        lines.append(
            f"  ({var} (car (gimp-layer-new image {layer.get('width', w)} "
            f"{layer.get('height', h)} RGBA-IMAGE \"{layer['name']}\" "
            f"{layer.get('opacity', 100)} LAYER-MODE-NORMAL)))"
        )

    lines.append("  )")  # close let* bindings
    lines.append("  (gimp-image-resize-to-layers image)")

    if fmt.upper() == "PNG":
        lines.append(
            f"  (file-png-save RUN-NONINTERACTIVE image "
            f"(car (gimp-image-get-active-drawable image)) "
            f"\"{output_path}\" \"{output_path}\" 0 9 1 1 1 1 1)"
        )
    elif fmt.upper() == "JPEG":
        lines.append(
            f"  (file-jpeg-save RUN-NONINTERACTIVE image "
            f"(car (gimp-image-get-active-drawable image)) "
            f"\"{output_path}\" \"{output_path}\" 0.9 0 0 0 \"\" 0 1 0 2 0)"
        )
    else:
        lines.append(
            f"  (gimp-file-overwrite-png image "
            f"(car (gimp-image-get-active-drawable image)) \"{output_path}\")"
        )

    lines.append(")")
    return "\n".join(lines)


def export_info(project: dict, output_path: str, fmt: str = "PNG") -> dict:
    """Get export info without writing files."""
    if fmt.upper() not in FORMATS:
        raise ValueError(f"Unknown format: {fmt}")
    script = generate_gimp_script(project, output_path, fmt)
    script_path = output_path.rsplit(".", 1)[0] + "_script.scm"
    return {
        "output_path": output_path,
        "format": fmt.upper(),
        "image_size": f"{project['width']}x{project['height']}",
        "layer_count": len(project.get("layers", [])),
        "script_path": script_path,
        "command": f"gimp -i -b '(load \"{script_path}\")' -b '(gimp-quit 0)'",
        "script_preview": script[:300] + "..." if len(script) > 300 else script,
    }


def list_formats() -> list:
    return FORMATS
