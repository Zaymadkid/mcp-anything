# Skill: mcp-anything-libreoffice

Use this skill when controlling LibreOffice Writer, Calc, or Impress via the MCP-Anything LibreOffice server.

## What This Skill Covers

This MCP server lets you create and edit office documents entirely through MCP tools, with no LibreOffice installation required for authoring. Export to DOCX/XLSX/PPTX/PDF requires LibreOffice on the host system.

## One Document At A Time

The server holds **one active document** at a time (Writer, Calc, or Impress). Creating a new document with `doc_create`, `sheet_create`, or `pres_create` replaces the current document.

## Workflow: Writer (Documents)

```
doc_create(title="Report", author="Me")
  → doc_heading_add(text="Introduction", level=1)
  → doc_paragraph_add(text="...", alignment="justify")
  → doc_table_add(rows=3, cols=3, headers="Name,Value,Notes")
  → doc_table_cell_set(table_index=2, row=0, col=0, value="Item 1")
  → doc_page_break_add()
  → doc_save(path="/tmp/report.lo-mcp.json")   # optional
  → export_document(output_path="/tmp", fmt="DOCX")
  → [run returned command in bash]
```

## Workflow: Calc (Spreadsheets)

```
sheet_create(name="Budget", sheets=2)
  → sheet_cell_set(cell="A1", value="Month")
  → sheet_fill_range(start_cell="A2", values="Jan,Feb,Mar,Apr", direction="down")
  → sheet_formula_set(cell="B6", formula="=SUM(B2:B5)")
  → sheet_cell_format(cell="B2", fmt="#,##0.00")
  → sheet_add(name="Summary")
  → export_document(output_path="/tmp", fmt="XLSX")
```

## Workflow: Impress (Presentations)

```
pres_create(title="Q4 Review", theme="default")
  → pres_slide_add(layout="title", title="Q4 Review")
  → pres_text_box_add(slide_index=0, text="Q4 Review", font_size=40, bold=True)
  → pres_slide_add(layout="title-content", title="Agenda")
  → pres_text_box_add(slide_index=1, text="• Revenue\n• Expenses\n• Outlook")
  → pres_transition_set(slide_index=0, transition="fade", duration=0.5)
  → pres_notes_set(slide_index=0, notes="Welcome everyone...")
  → export_document(output_path="/tmp", fmt="PPTX")
```

## Key Tool Reference

| Tool | Purpose |
|------|---------|
| `doc_create` | New Writer document |
| `doc_paragraph_add` | Add paragraph (bold, italic, color, alignment) |
| `doc_heading_add` | Add heading (level 1–6) |
| `doc_table_add` | Add table (rows, cols, headers) |
| `doc_table_cell_set` | Set table cell value |
| `doc_paragraphs_list` | See all content elements and their indices |
| `sheet_create` | New Calc spreadsheet |
| `sheet_cell_set` | Set cell value (auto-coerces numbers) |
| `sheet_formula_set` | Set formula (must start with =) |
| `sheet_fill_range` | Fill column (down) or row (right) with values |
| `pres_create` | New Impress presentation |
| `pres_slide_add` | Add slide with layout |
| `pres_text_box_add` | Add text to a slide |
| `pres_transition_set` | Set slide transition effect |
| `export_document` | Generate soffice conversion command |
| `session_undo` / `session_redo` | Navigate history (up to 50 steps) |

## Slide Layouts
`title`, `title-content`, `blank`, `two-column`, `title-only`, `centered-text`

## Slide Transitions
`none`, `fade`, `slide`, `push`, `wipe`, `blinds`, `dissolve`

## Export Formats
- **Writer**: DOCX, ODT, PDF, TXT, HTML, RTF
- **Calc**: XLSX, ODS, PDF, CSV, HTML
- **Impress**: PPTX, ODP, PDF, HTML, PNG

## Cell Reference Rules
- Always uppercase: `A1`, `B3`, `Z99`
- Formulas must start with `=`: `=SUM(A1:A10)`, `=A1*B1`
- Fill direction: `"down"` (same column) or `"right"` (same row)

## Paragraphs Are Zero-Indexed
All paragraphs, headings, tables, and page breaks share a single ordered list. Use
`doc_paragraphs_list()` to see indices before calling `doc_table_cell_set` or `doc_paragraph_remove`.

## Common Mistakes
- Calling Writer tools when a Calc doc is active → RuntimeError
- Passing `headers` with wrong count → ValueError
- Formula without `=` → ValueError
- Heading level outside 1–6 → ValueError
- Transition name not in allowed list → ValueError
