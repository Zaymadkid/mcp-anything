"""
LibreOffice MCP Server — Writer, Calc, and Impress via MCP protocol.

Run:
    python -m mcp_anything.libreoffice
    python -m mcp_anything.libreoffice.server

Install and run via Claude Desktop or OpenCode MCP config.
"""

from fastmcp import FastMCP
from typing import Optional, Annotated
from pydantic import Field
import json

from mcp_anything.libreoffice.state import LibreOfficeState
from mcp_anything.libreoffice.core import writer as writer_mod
from mcp_anything.libreoffice.core import calc as calc_mod
from mcp_anything.libreoffice.core import impress as impress_mod
from mcp_anything.libreoffice.core import export as export_mod

# ── Server & State ──────────────────────────────────────────────
mcp = FastMCP(
    "LibreOffice",
    version="1.0.0",
    instructions=(
        "Control LibreOffice Writer, Calc, and Impress via MCP — "
        "create documents, spreadsheets, and presentations without "
        "needing LibreOffice installed for authoring."
    ),
)
_state = LibreOfficeState()


def _require_document() -> dict:
    if not _state.has_document():
        raise RuntimeError(
            "No active document. Call doc_create, sheet_create, or pres_create first."
        )
    return _state.document


def _require_writer() -> dict:
    doc = _require_document()
    if doc.get("type") != "writer":
        raise RuntimeError("Active document is not a Writer document.")
    return doc


def _require_calc() -> dict:
    doc = _require_document()
    if doc.get("type") != "calc":
        raise RuntimeError("Active document is not a Calc spreadsheet.")
    return doc


def _require_impress() -> dict:
    doc = _require_document()
    if doc.get("type") != "impress":
        raise RuntimeError("Active document is not an Impress presentation.")
    return doc


# ══════════════════════════════════════════════════════════════════
# WRITER TOOLS
# ══════════════════════════════════════════════════════════════════

@mcp.tool()
def doc_create(
    title: Annotated[str, Field(description="Document title")] = "Untitled",
    author: Annotated[str, Field(description="Document author")] = "",
    template: Annotated[str, Field(description="Template name: default, report, letter, resume")] = "default",
    save_path: Annotated[Optional[str], Field(description="Optional path to save document JSON")] = None,
) -> dict:
    """Create a new LibreOffice Writer document. Returns document info."""
    doc = writer_mod.create_document(title=title, author=author, template=template)
    _state.set_document(doc, save_path)
    if save_path:
        _state.save(save_path)
    return writer_mod.get_document_info(doc)


@mcp.tool()
def doc_info() -> dict:
    """Get information about the current Writer document (title, paragraph/heading/table counts, word count)."""
    doc = _require_writer()
    return writer_mod.get_document_info(doc)


@mcp.tool()
def doc_paragraph_add(
    text: Annotated[str, Field(description="Paragraph text content")],
    style: Annotated[str, Field(description="Paragraph style name")] = "Default Paragraph Style",
    alignment: Annotated[str, Field(description="Text alignment: left, center, right, justify")] = "left",
    bold: Annotated[bool, Field(description="Bold text")] = False,
    italic: Annotated[bool, Field(description="Italic text")] = False,
    font_size: Annotated[int, Field(description="Font size in points", ge=1)] = 12,
    color: Annotated[str, Field(description="Text color as hex #RRGGBB")] = "#000000",
) -> dict:
    """Add a paragraph to the active Writer document."""
    doc = _require_writer()
    _state.snapshot("Add paragraph")
    return writer_mod.add_paragraph(
        doc, text=text, style=style, alignment=alignment,
        bold=bold, italic=italic, font_size=font_size, color=color,
    )


@mcp.tool()
def doc_heading_add(
    text: Annotated[str, Field(description="Heading text")],
    level: Annotated[int, Field(description="Heading level 1-6", ge=1, le=6)] = 1,
) -> dict:
    """Add a heading to the active Writer document."""
    doc = _require_writer()
    _state.snapshot(f"Add heading level {level}")
    return writer_mod.add_heading(doc, text=text, level=level)


@mcp.tool()
def doc_table_add(
    rows: Annotated[int, Field(description="Number of rows", ge=1)],
    cols: Annotated[int, Field(description="Number of columns", ge=1)],
    headers: Annotated[Optional[str], Field(description="Comma-separated column headers (must match cols count)")] = None,
    name: Annotated[str, Field(description="Table name (auto-generated if omitted)")] = "",
) -> dict:
    """Add a table to the active Writer document."""
    doc = _require_writer()
    _state.snapshot(f"Add table {rows}x{cols}")
    header_list = [h.strip() for h in headers.split(",")] if headers else None
    return writer_mod.add_table(doc, rows=rows, cols=cols, headers=header_list, name=name)


@mcp.tool()
def doc_table_cell_set(
    table_index: Annotated[int, Field(description="Index of the table paragraph", ge=0)],
    row: Annotated[int, Field(description="Row index (0-based)", ge=0)],
    col: Annotated[int, Field(description="Column index (0-based)", ge=0)],
    value: Annotated[str, Field(description="Cell value")],
) -> dict:
    """Set a cell value in a table within the active Writer document."""
    doc = _require_writer()
    _state.snapshot(f"Set table cell [{row},{col}]")
    return writer_mod.set_table_cell(doc, table_index=table_index, row=row, col=col, value=value)


@mcp.tool()
def doc_paragraph_get(
    index: Annotated[int, Field(description="Paragraph index (0-based)", ge=0)],
) -> dict:
    """Get a specific paragraph/element by index from the active Writer document."""
    doc = _require_writer()
    return writer_mod.get_paragraph(doc, index)


@mcp.tool()
def doc_paragraphs_list() -> list:
    """List all paragraphs, headings, tables, and page breaks in the active Writer document."""
    doc = _require_writer()
    return writer_mod.list_paragraphs(doc)


@mcp.tool()
def doc_paragraph_remove(
    index: Annotated[int, Field(description="Paragraph index to remove (0-based)", ge=0)],
) -> dict:
    """Remove a paragraph/element by index from the active Writer document."""
    doc = _require_writer()
    _state.snapshot(f"Remove paragraph {index}")
    return writer_mod.remove_paragraph(doc, index)


@mcp.tool()
def doc_page_break_add() -> dict:
    """Insert a page break into the active Writer document."""
    doc = _require_writer()
    _state.snapshot("Add page break")
    return writer_mod.add_page_break(doc)


@mcp.tool()
def doc_page_settings(
    width: Annotated[float, Field(description="Page width in cm", gt=0)] = 21.0,
    height: Annotated[float, Field(description="Page height in cm", gt=0)] = 29.7,
    margin: Annotated[float, Field(description="Page margin in cm", ge=0)] = 2.5,
) -> dict:
    """Set page dimensions for the active Writer document."""
    doc = _require_writer()
    _state.snapshot("Set page settings")
    return writer_mod.set_page_settings(doc, width=width, height=height, margin=margin)


# ══════════════════════════════════════════════════════════════════
# CALC TOOLS
# ══════════════════════════════════════════════════════════════════

@mcp.tool()
def sheet_create(
    name: Annotated[str, Field(description="Spreadsheet name")] = "Untitled",
    sheets: Annotated[int, Field(description="Initial number of sheets", ge=1)] = 1,
    save_path: Annotated[Optional[str], Field(description="Optional path to save spreadsheet JSON")] = None,
) -> dict:
    """Create a new LibreOffice Calc spreadsheet. Returns spreadsheet info."""
    doc = calc_mod.create_spreadsheet(name=name, sheets=sheets)
    _state.set_document(doc, save_path)
    if save_path:
        _state.save(save_path)
    return calc_mod.get_spreadsheet_info(doc)


@mcp.tool()
def sheet_info() -> dict:
    """Get information about the current Calc spreadsheet (name, sheet count, cell count)."""
    doc = _require_calc()
    return calc_mod.get_spreadsheet_info(doc)


@mcp.tool()
def sheet_cell_set(
    cell: Annotated[str, Field(description="Cell reference e.g. A1, B3, Z99")],
    value: Annotated[str, Field(description="Cell value (string, number, or boolean as string)")],
    sheet_index: Annotated[int, Field(description="Sheet index (0-based)", ge=0)] = 0,
) -> dict:
    """Set a cell value in the active Calc spreadsheet."""
    doc = _require_calc()
    _state.snapshot(f"Set cell {cell}")
    # Try to coerce numeric values
    coerced: object = value
    try:
        coerced = int(value)
    except ValueError:
        try:
            coerced = float(value)
        except ValueError:
            pass
    return calc_mod.set_cell(doc, cell=cell, value=coerced, sheet_index=sheet_index)


@mcp.tool()
def sheet_cell_get(
    cell: Annotated[str, Field(description="Cell reference e.g. A1")],
    sheet_index: Annotated[int, Field(description="Sheet index (0-based)", ge=0)] = 0,
) -> dict:
    """Get a cell value from the active Calc spreadsheet."""
    doc = _require_calc()
    return calc_mod.get_cell(doc, cell=cell, sheet_index=sheet_index)


@mcp.tool()
def sheet_formula_set(
    cell: Annotated[str, Field(description="Cell reference e.g. A1")],
    formula: Annotated[str, Field(description="Formula starting with '=' e.g. =SUM(A1:A10)")],
    sheet_index: Annotated[int, Field(description="Sheet index (0-based)", ge=0)] = 0,
) -> dict:
    """Set a formula in a cell of the active Calc spreadsheet."""
    doc = _require_calc()
    _state.snapshot(f"Set formula {cell}")
    return calc_mod.set_formula(doc, cell=cell, formula=formula, sheet_index=sheet_index)


@mcp.tool()
def sheet_cell_format(
    cell: Annotated[str, Field(description="Cell reference e.g. A1")],
    fmt: Annotated[str, Field(description="Format string e.g. #,##0.00 or YYYY-MM-DD")],
    sheet_index: Annotated[int, Field(description="Sheet index (0-based)", ge=0)] = 0,
) -> dict:
    """Apply a number format to a cell in the active Calc spreadsheet."""
    doc = _require_calc()
    _state.snapshot(f"Format cell {cell}")
    return calc_mod.format_cell(doc, cell=cell, fmt=fmt, sheet_index=sheet_index)


@mcp.tool()
def sheet_add(
    name: Annotated[Optional[str], Field(description="Sheet name (auto-generated if omitted)")] = None,
) -> dict:
    """Add a new sheet to the active Calc spreadsheet."""
    doc = _require_calc()
    _state.snapshot("Add sheet")
    return calc_mod.add_sheet(doc, name=name)


@mcp.tool()
def sheet_rename(
    index: Annotated[int, Field(description="Sheet index to rename (0-based)", ge=0)],
    name: Annotated[str, Field(description="New sheet name")],
) -> dict:
    """Rename a sheet in the active Calc spreadsheet."""
    doc = _require_calc()
    _state.snapshot(f"Rename sheet {index}")
    return calc_mod.rename_sheet(doc, index=index, name=name)


@mcp.tool()
def sheet_delete(
    index: Annotated[int, Field(description="Sheet index to delete (0-based)", ge=0)],
) -> dict:
    """Delete a sheet from the active Calc spreadsheet. Cannot delete the last sheet."""
    doc = _require_calc()
    _state.snapshot(f"Delete sheet {index}")
    return calc_mod.delete_sheet(doc, index=index)


@mcp.tool()
def sheet_list() -> list:
    """List all sheets in the active Calc spreadsheet."""
    doc = _require_calc()
    return calc_mod.list_sheets(doc)


@mcp.tool()
def sheet_active_set(
    index: Annotated[int, Field(description="Sheet index to activate (0-based)", ge=0)],
) -> dict:
    """Set the active sheet in the active Calc spreadsheet."""
    doc = _require_calc()
    return calc_mod.set_active_sheet(doc, index=index)


@mcp.tool()
def sheet_fill_range(
    start_cell: Annotated[str, Field(description="Starting cell reference e.g. A1")],
    values: Annotated[str, Field(description="Comma-separated values to fill")],
    direction: Annotated[str, Field(description="Fill direction: down or right")] = "down",
    sheet_index: Annotated[int, Field(description="Sheet index (0-based)", ge=0)] = 0,
) -> dict:
    """Fill a range of cells starting at start_cell with a list of values."""
    doc = _require_calc()
    _state.snapshot(f"Fill range {start_cell}")
    value_list = [v.strip() for v in values.split(",")]
    # Coerce numeric values
    coerced = []
    for v in value_list:
        try:
            coerced.append(int(v))
        except ValueError:
            try:
                coerced.append(float(v))
            except ValueError:
                coerced.append(v)
    return calc_mod.fill_range(doc, start_cell=start_cell, values=coerced,
                               direction=direction, sheet_index=sheet_index)


# ══════════════════════════════════════════════════════════════════
# IMPRESS TOOLS
# ══════════════════════════════════════════════════════════════════

@mcp.tool()
def pres_create(
    title: Annotated[str, Field(description="Presentation title")] = "Untitled Presentation",
    theme: Annotated[str, Field(description="Presentation theme: default, modern, corporate, dark")] = "default",
    save_path: Annotated[Optional[str], Field(description="Optional path to save presentation JSON")] = None,
) -> dict:
    """Create a new LibreOffice Impress presentation. Returns presentation info."""
    doc = impress_mod.create_presentation(title=title, theme=theme)
    _state.set_document(doc, save_path)
    if save_path:
        _state.save(save_path)
    return impress_mod.get_presentation_info(doc)


@mcp.tool()
def pres_info() -> dict:
    """Get information about the current Impress presentation (title, slide count, theme)."""
    doc = _require_impress()
    return impress_mod.get_presentation_info(doc)


@mcp.tool()
def pres_slide_add(
    layout: Annotated[str, Field(description="Slide layout: title, title-content, blank, two-column, title-only, centered-text")] = "title-content",
    title: Annotated[str, Field(description="Slide title text")] = "",
    position: Annotated[Optional[int], Field(description="Insert at this index (appends if omitted)")] = None,
) -> dict:
    """Add a slide to the active Impress presentation."""
    doc = _require_impress()
    _state.snapshot(f"Add slide: {layout}")
    return impress_mod.add_slide(doc, layout=layout, title=title, position=position)


@mcp.tool()
def pres_slide_remove(
    index: Annotated[int, Field(description="Slide index to remove (0-based)", ge=0)],
) -> dict:
    """Remove a slide from the active Impress presentation."""
    doc = _require_impress()
    _state.snapshot(f"Remove slide {index}")
    return impress_mod.remove_slide(doc, index=index)


@mcp.tool()
def pres_slide_get(
    index: Annotated[int, Field(description="Slide index (0-based)", ge=0)],
) -> dict:
    """Get details of a specific slide in the active Impress presentation."""
    doc = _require_impress()
    return impress_mod.get_slide(doc, index=index)


@mcp.tool()
def pres_slides_list() -> list:
    """List all slides in the active Impress presentation."""
    doc = _require_impress()
    return impress_mod.list_slides(doc)


@mcp.tool()
def pres_text_box_add(
    slide_index: Annotated[int, Field(description="Slide index (0-based)", ge=0)],
    text: Annotated[str, Field(description="Text content")],
    x: Annotated[float, Field(description="X position in cm")] = 2.0,
    y: Annotated[float, Field(description="Y position in cm")] = 2.0,
    width: Annotated[float, Field(description="Width in cm")] = 20.0,
    height: Annotated[float, Field(description="Height in cm")] = 5.0,
    font_size: Annotated[int, Field(description="Font size in points", ge=1)] = 24,
    bold: Annotated[bool, Field(description="Bold text")] = False,
    alignment: Annotated[str, Field(description="Text alignment: left, center, right")] = "left",
) -> dict:
    """Add a text box to a slide in the active Impress presentation."""
    doc = _require_impress()
    _state.snapshot(f"Add text box on slide {slide_index}")
    return impress_mod.add_text_box(
        doc, slide_index=slide_index, text=text, x=x, y=y,
        width=width, height=height, font_size=font_size, bold=bold, alignment=alignment,
    )


@mcp.tool()
def pres_image_add(
    slide_index: Annotated[int, Field(description="Slide index (0-based)", ge=0)],
    path: Annotated[str, Field(description="Image file path (placeholder if file doesn't exist)")] = "",
    x: Annotated[float, Field(description="X position in cm")] = 2.0,
    y: Annotated[float, Field(description="Y position in cm")] = 5.0,
    width: Annotated[float, Field(description="Width in cm")] = 10.0,
    height: Annotated[float, Field(description="Height in cm")] = 8.0,
) -> dict:
    """Add an image placeholder to a slide in the active Impress presentation."""
    doc = _require_impress()
    _state.snapshot(f"Add image on slide {slide_index}")
    return impress_mod.add_image_placeholder(
        doc, slide_index=slide_index, path=path, x=x, y=y, width=width, height=height,
    )


@mcp.tool()
def pres_transition_set(
    slide_index: Annotated[int, Field(description="Slide index (0-based)", ge=0)],
    transition: Annotated[str, Field(description="Transition effect: none, fade, slide, push, wipe, blinds, dissolve")],
    duration: Annotated[float, Field(description="Transition duration in seconds", gt=0)] = 1.0,
) -> dict:
    """Set the slide transition effect for a slide in the active Impress presentation."""
    doc = _require_impress()
    _state.snapshot(f"Set transition on slide {slide_index}")
    return impress_mod.set_slide_transition(doc, slide_index=slide_index,
                                             transition=transition, duration=duration)


@mcp.tool()
def pres_notes_set(
    slide_index: Annotated[int, Field(description="Slide index (0-based)", ge=0)],
    notes: Annotated[str, Field(description="Speaker notes text")],
) -> dict:
    """Set speaker notes for a slide in the active Impress presentation."""
    doc = _require_impress()
    _state.snapshot(f"Set notes on slide {slide_index}")
    return impress_mod.set_slide_notes(doc, slide_index=slide_index, notes=notes)


@mcp.tool()
def pres_slide_move(
    from_index: Annotated[int, Field(description="Source slide index (0-based)", ge=0)],
    to_index: Annotated[int, Field(description="Destination slide index (0-based)", ge=0)],
) -> list:
    """Move a slide to a new position in the active Impress presentation."""
    doc = _require_impress()
    _state.snapshot(f"Move slide {from_index} → {to_index}")
    return impress_mod.move_slide(doc, from_index=from_index, to_index=to_index)


# ══════════════════════════════════════════════════════════════════
# EXPORT TOOLS
# ══════════════════════════════════════════════════════════════════

@mcp.tool()
def export_document(
    output_path: Annotated[str, Field(description="Output directory path")],
    fmt: Annotated[str, Field(description="Export format. Writer: DOCX,ODT,PDF,TXT,HTML,RTF. Calc: XLSX,ODS,PDF,CSV,HTML. Impress: PPTX,ODP,PDF,HTML,PNG")],
) -> dict:
    """Generate the LibreOffice CLI export command for the active document. Returns command to run."""
    doc = _require_document()
    return export_mod.generate_export_command(doc, output_path=output_path, fmt=fmt)


@mcp.tool()
def export_formats_list(
    doc_type: Annotated[str, Field(description="Document type: writer, calc, or impress")],
) -> list:
    """List all supported export formats for a given document type."""
    return export_mod.list_export_formats(doc_type)


# ══════════════════════════════════════════════════════════════════
# SESSION / PERSISTENCE TOOLS
# ══════════════════════════════════════════════════════════════════

@mcp.tool()
def doc_open(
    path: Annotated[str, Field(description="Path to .lo-mcp.json document file")],
) -> dict:
    """Open an existing LibreOffice document from a JSON file."""
    doc = _state.load(path)
    doc_type = doc.get("type", "unknown")
    if doc_type == "writer":
        return writer_mod.get_document_info(doc)
    elif doc_type == "calc":
        return calc_mod.get_spreadsheet_info(doc)
    elif doc_type == "impress":
        return impress_mod.get_presentation_info(doc)
    return {"type": doc_type, "loaded": True, "path": path}


@mcp.tool()
def doc_save(
    path: Annotated[Optional[str], Field(description="Save path (uses last path if omitted)")] = None,
) -> dict:
    """Save the current document to a JSON file."""
    _require_document()
    saved_path = _state.save(path)
    return {"saved": True, "path": saved_path}


@mcp.tool()
def session_undo() -> dict:
    """Undo the last document operation."""
    desc = _state.undo()
    return {"undone": desc, **_state.status()}


@mcp.tool()
def session_redo() -> dict:
    """Redo the last undone document operation."""
    desc = _state.redo()
    return {"redone": desc, **_state.status()}


@mcp.tool()
def session_status() -> dict:
    """Get current session status (document type, loaded, modified, undo/redo levels)."""
    return _state.status()


# ══════════════════════════════════════════════════════════════════
# RESOURCES
# ══════════════════════════════════════════════════════════════════

@mcp.resource("libreoffice://document/current")
def resource_current_document() -> str:
    """Current document state as JSON."""
    if not _state.has_document():
        return json.dumps({"error": "No active document"})
    doc = _state.document
    doc_type = doc.get("type")
    if doc_type == "writer":
        return json.dumps(writer_mod.get_document_info(doc), indent=2)
    elif doc_type == "calc":
        return json.dumps(calc_mod.get_spreadsheet_info(doc), indent=2)
    elif doc_type == "impress":
        return json.dumps(impress_mod.get_presentation_info(doc), indent=2)
    return json.dumps(doc, indent=2)


@mcp.resource("libreoffice://session/status")
def resource_session_status() -> str:
    """Current session status as JSON."""
    return json.dumps(_state.status(), indent=2)


@mcp.resource("libreoffice://export/formats")
def resource_export_formats() -> str:
    """All export formats grouped by document type."""
    return json.dumps({
        "writer": export_mod.WRITER_FORMATS,
        "calc": export_mod.CALC_FORMATS,
        "impress": export_mod.IMPRESS_FORMATS,
    }, indent=2)


# ══════════════════════════════════════════════════════════════════
# PROMPTS
# ══════════════════════════════════════════════════════════════════

@mcp.prompt()
def writer_workflow(title: str = "My Document") -> str:
    """Guide the agent through creating a complete Writer document."""
    return f"""You are controlling LibreOffice Writer via MCP tools. Create a complete document:

1. Create document: doc_create(title="{title}", author="Your Name")
2. Add a title heading: doc_heading_add(text="{title}", level=1)
3. Add an introduction paragraph: doc_paragraph_add(text="Introduction...", bold=False)
4. Add a section heading: doc_heading_add(text="Section 1", level=2)
5. Add content paragraphs with formatting: doc_paragraph_add(text="Content...", alignment="justify")
6. Add a data table: doc_table_add(rows=3, cols=3, headers="Name,Value,Notes")
7. Set table cells: doc_table_cell_set(table_index=2, row=0, col=0, value="Item 1")
8. Add page break if needed: doc_page_break_add()
9. Export when done: export_document(output_path="/tmp", fmt="DOCX")
10. Run the returned command to actually convert via LibreOffice

Available Writer tools: doc_create, doc_info, doc_paragraph_add, doc_heading_add, doc_table_add,
doc_table_cell_set, doc_paragraph_get, doc_paragraphs_list, doc_paragraph_remove,
doc_page_break_add, doc_page_settings
"""


@mcp.prompt()
def calc_workflow(name: str = "MySpreadsheet") -> str:
    """Guide the agent through creating a complete Calc spreadsheet."""
    return f"""You are controlling LibreOffice Calc via MCP tools. Create a spreadsheet:

1. Create spreadsheet: sheet_create(name="{name}", sheets=2)
2. Set headers: sheet_cell_set(cell="A1", value="Month"), sheet_cell_set(cell="B1", value="Revenue")
3. Fill data down: sheet_fill_range(start_cell="A2", values="Jan,Feb,Mar,Apr", direction="down")
4. Add formulas: sheet_formula_set(cell="B6", formula="=SUM(B2:B5)")
5. Format cells: sheet_cell_format(cell="B2", fmt="#,##0.00")
6. Add more sheets: sheet_add(name="Summary")
7. Export: export_document(output_path="/tmp", fmt="XLSX")

Available Calc tools: sheet_create, sheet_info, sheet_cell_set, sheet_cell_get, sheet_formula_set,
sheet_cell_format, sheet_add, sheet_rename, sheet_delete, sheet_list, sheet_active_set, sheet_fill_range
"""


@mcp.prompt()
def impress_workflow(title: str = "My Presentation") -> str:
    """Guide the agent through creating a complete Impress presentation."""
    return f"""You are controlling LibreOffice Impress via MCP tools. Create a presentation:

1. Create presentation: pres_create(title="{title}", theme="default")
2. Add title slide: pres_slide_add(layout="title", title="{title}")
3. Add title text box: pres_text_box_add(slide_index=0, text="{title}", font_size=40, bold=True)
4. Add content slide: pres_slide_add(layout="title-content", title="Overview")
5. Add bullet points: pres_text_box_add(slide_index=1, text="• Point 1\\n• Point 2\\n• Point 3")
6. Add image placeholder: pres_image_add(slide_index=1, path="/images/diagram.png")
7. Set transitions: pres_transition_set(slide_index=0, transition="fade", duration=0.5)
8. Add speaker notes: pres_notes_set(slide_index=0, notes="Welcome everyone...")
9. Export: export_document(output_path="/tmp", fmt="PPTX")

Available Impress tools: pres_create, pres_info, pres_slide_add, pres_slide_remove, pres_slide_get,
pres_slides_list, pres_text_box_add, pres_image_add, pres_transition_set, pres_notes_set, pres_slide_move
"""


# ── Entry Point ─────────────────────────────────────────────────
if __name__ == "__main__":
    mcp.run()
