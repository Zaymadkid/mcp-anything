"""SVG export operations."""

SVG_FORMATS = ["PNG", "PDF", "EPS", "EMF", "SVG"]


def generate_svg(doc: dict) -> str:
    """Render the document dict as an SVG XML string."""
    width = doc.get("width", 800)
    height = doc.get("height", 600)
    viewbox = doc.get("viewBox", f"0 0 {width} {height}")
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" '
        f'height="{height}" viewBox="{viewbox}">'
    ]
    for elem in doc.get("elements", []):
        style_str = "; ".join(f"{k}: {v}" for k, v in elem.get("style", {}).items())
        transform_str = f' transform="{elem["transform"]}"' if elem.get("transform") else ""
        style_attr = f' style="{style_str}"' if style_str else ""
        etype = elem.get("type", "rect")
        eid = elem.get("id", "")
        if etype == "rect":
            lines.append(
                f'  <rect id="{eid}" x="{elem["x"]}" y="{elem["y"]}" '
                f'width="{elem["width"]}" height="{elem["height"]}"'
                f'{style_attr}{transform_str}/>'
            )
        elif etype == "circle":
            lines.append(
                f'  <circle id="{eid}" cx="{elem["cx"]}" cy="{elem["cy"]}" '
                f'r="{elem["r"]}"{style_attr}{transform_str}/>'
            )
        elif etype == "ellipse":
            lines.append(
                f'  <ellipse id="{eid}" cx="{elem["cx"]}" cy="{elem["cy"]}" '
                f'rx="{elem["rx"]}" ry="{elem["ry"]}"{style_attr}{transform_str}/>'
            )
        elif etype == "line":
            lines.append(
                f'  <line id="{eid}" x1="{elem["x1"]}" y1="{elem["y1"]}" '
                f'x2="{elem["x2"]}" y2="{elem["y2"]}"{style_attr}{transform_str}/>'
            )
        elif etype == "path":
            lines.append(
                f'  <path id="{eid}" d="{elem["d"]}"{style_attr}{transform_str}/>'
            )
        elif etype == "text":
            lines.append(
                f'  <text id="{eid}" x="{elem["x"]}" y="{elem["y"]}"'
                f'{style_attr}{transform_str}>{elem["text"]}</text>'
            )
        elif etype == "polygon":
            lines.append(
                f'  <polygon id="{eid}" points="{elem["points"]}"{style_attr}{transform_str}/>'
            )
    lines.append("</svg>")
    return "\n".join(lines)


def export_info(doc: dict, output_path: str, fmt: str = "PNG") -> dict:
    if fmt.upper() not in SVG_FORMATS:
        raise ValueError(f"Unknown format: {fmt}. Must be one of {SVG_FORMATS}")
    svg_path = output_path.rsplit(".", 1)[0] + ".svg"
    return {
        "output_path": output_path,
        "format": fmt.upper(),
        "svg_path": svg_path,
        "command": (
            f"inkscape --export-type={fmt.lower()} "
            f"--export-filename={output_path} {svg_path}"
        ),
        "element_count": len(doc.get("elements", [])),
        "canvas": f"{doc.get('width')}x{doc.get('height')} {doc.get('units', 'px')}",
    }


def list_export_formats() -> list:
    return SVG_FORMATS
