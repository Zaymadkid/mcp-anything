# LibreOffice: MCP-Anything SOP

## Architecture

LibreOffice is an open-source office suite. This MCP harness controls Writer (documents),
Calc (spreadsheets), and Impress (presentations) through pure Python dict-based state
management — no LibreOffice installation required for authoring.

Export operations generate `soffice --headless` commands that require LibreOffice to actually
convert documents to DOCX, XLSX, PPTX, PDF, etc.

## State Model

All document state is stored in a single JSON dict held by `LibreOfficeState`:

### Writer document
```json
{
  "type": "writer",
  "title": "My Report",
  "author": "Alice",
  "paragraphs": [
    {"index": 0, "type": "heading", "text": "Introduction", "level": 1},
    {"index": 1, "type": "paragraph", "text": "...", "alignment": "justify"},
    {"index": 2, "type": "table", "rows": 3, "cols": 3, "data": [...]},
    {"index": 3, "type": "page_break"}
  ],
  "page": {"width": 21.0, "height": 29.7, "margin": 2.5}
}
```

### Calc spreadsheet
```json
{
  "type": "calc",
  "name": "Budget",
  "sheets": [
    {"name": "Sheet1", "index": 0, "cells": {"A1": {"value": 100, "formula": null, "format": null}}}
  ],
  "active_sheet": 0
}
```

### Impress presentation
```json
{
  "type": "impress",
  "title": "Q4 Review",
  "slides": [
    {
      "index": 0,
      "layout": "title-content",
      "title": "Overview",
      "elements": [{"type": "text", "text": "..."}, {"type": "image", "path": "..."}],
      "transition": "fade",
      "duration": 1.0,
      "notes": "Speaker notes..."
    }
  ]
}
```

## Tool Groups

| Group | Tools |
|-------|-------|
| Writer | doc_create, doc_info, doc_paragraph_add, doc_heading_add, doc_table_add, doc_table_cell_set, doc_paragraph_get, doc_paragraphs_list, doc_paragraph_remove, doc_page_break_add, doc_page_settings |
| Calc | sheet_create, sheet_info, sheet_cell_set, sheet_cell_get, sheet_formula_set, sheet_cell_format, sheet_add, sheet_rename, sheet_delete, sheet_list, sheet_active_set, sheet_fill_range |
| Impress | pres_create, pres_info, pres_slide_add, pres_slide_remove, pres_slide_get, pres_slides_list, pres_text_box_add, pres_image_add, pres_transition_set, pres_notes_set, pres_slide_move |
| Export | export_document, export_formats_list |
| Session | doc_open, doc_save, session_undo, session_redo, session_status |

**Total: 41 tools**

## Slide Layouts

`title`, `title-content`, `blank`, `two-column`, `title-only`, `centered-text`

## Slide Transitions

`none`, `fade`, `slide`, `push`, `wipe`, `blinds`, `dissolve`

## Export Formats

| Type | Formats |
|------|---------|
| Writer | DOCX, ODT, PDF, TXT, HTML, RTF |
| Calc | XLSX, ODS, PDF, CSV, HTML |
| Impress | PPTX, ODP, PDF, HTML, PNG |

## Exporting

`export_document` generates the shell command — the agent must execute it:
```
soffice --headless --convert-to docx --outdir /output/ input.odf
```
LibreOffice must be installed on the system running the command.

## Undo / Redo

Every mutating tool calls `_state.snapshot()` before applying changes. Up to 50 snapshots
are kept. Use `session_undo` / `session_redo` to travel through history.

## Installation

```bash
cd libreoffice/agent-harness
pip install -e .
python -m mcp_anything.libreoffice   # starts stdio MCP server
```

## Running Tests

```bash
cd libreoffice/agent-harness
pip install pytest
pytest mcp_anything/libreoffice/tests/test_tools.py -v
```

Expected: **120+ passing tests**. No LibreOffice installation required.
