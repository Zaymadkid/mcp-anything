"""
Comprehensive tests for the LibreOffice MCP harness.

Test count target: 120+ tests covering:
  - LibreOfficeState (10 tests)
  - Writer / core/writer.py (37 tests)
  - Calc / core/calc.py (30 tests)
  - Impress / core/impress.py (30 tests)
  - Export / core/export.py (13 tests)
"""

import copy
import pytest

from mcp_anything.libreoffice.state import LibreOfficeState
from mcp_anything.libreoffice.core import writer as writer_mod
from mcp_anything.libreoffice.core import calc as calc_mod
from mcp_anything.libreoffice.core import impress as impress_mod
from mcp_anything.libreoffice.core import export as export_mod


# ══════════════════════════════════════════════════════════════════
# LibreOfficeState tests  (10 tests)
# ══════════════════════════════════════════════════════════════════

class TestLibreOfficeState:

    def test_state_initial_has_no_document(self):
        state = LibreOfficeState()
        assert state.has_document() is False

    def test_state_set_document(self):
        state = LibreOfficeState()
        doc = writer_mod.create_document("Test")
        state.set_document(doc)
        assert state.has_document() is True
        assert state.document["title"] == "Test"

    def test_state_snapshot_undo_restores(self):
        state = LibreOfficeState()
        doc = writer_mod.create_document("Original")
        state.set_document(doc)
        state.snapshot("before change")
        state.document["title"] = "Changed"
        state.undo()
        assert state.document["title"] == "Original"

    def test_state_undo_empty_raises(self):
        state = LibreOfficeState()
        with pytest.raises(RuntimeError, match="Nothing to undo"):
            state.undo()

    def test_state_redo_after_undo(self):
        state = LibreOfficeState()
        doc = writer_mod.create_document("A")
        state.set_document(doc)
        state.snapshot("before")
        state.document["title"] = "B"
        state.undo()
        assert state.document["title"] == "A"
        state.redo()
        assert state.document["title"] == "B"

    def test_state_redo_empty_raises(self):
        state = LibreOfficeState()
        with pytest.raises(RuntimeError, match="Nothing to redo"):
            state.redo()

    def test_state_snapshot_clears_redo(self):
        state = LibreOfficeState()
        doc = writer_mod.create_document("X")
        state.set_document(doc)
        state.snapshot("s1")
        state.document["title"] = "Y"
        state.undo()
        # Now redo stack has one entry — take another snapshot which should clear it
        state.snapshot("s2")
        with pytest.raises(RuntimeError):
            state.redo()

    def test_state_status_fields(self):
        state = LibreOfficeState()
        status = state.status()
        assert "has_document" in status
        assert "undo_levels" in status
        assert "redo_levels" in status
        assert "modified" in status

    def test_state_modified_after_snapshot(self):
        state = LibreOfficeState()
        doc = writer_mod.create_document("D")
        state.set_document(doc)
        assert state.status()["modified"] is False
        state.snapshot("change")
        assert state.status()["modified"] is True

    def test_state_list_history(self):
        state = LibreOfficeState()
        doc = writer_mod.create_document("H")
        state.set_document(doc)
        state.snapshot("op1")
        state.snapshot("op2")
        history = state.list_history()
        assert "op1" in history
        assert "op2" in history


# ══════════════════════════════════════════════════════════════════
# Writer tests  (37 tests)
# ══════════════════════════════════════════════════════════════════

class TestWriter:

    # ── create_document ──────────────────────────────────────────

    def test_create_document_defaults(self):
        doc = writer_mod.create_document()
        assert doc["type"] == "writer"
        assert doc["title"] == "Untitled"
        assert doc["author"] == ""
        assert doc["template"] == "default"
        assert doc["paragraphs"] == []

    def test_create_document_with_title_and_author(self):
        doc = writer_mod.create_document(title="Report", author="Alice")
        assert doc["title"] == "Report"
        assert doc["author"] == "Alice"

    def test_create_document_with_template(self):
        doc = writer_mod.create_document(template="letter")
        assert doc["template"] == "letter"

    def test_create_document_has_page_settings(self):
        doc = writer_mod.create_document()
        assert "page" in doc
        assert doc["page"]["width"] == 21.0
        assert doc["page"]["height"] == 29.7

    def test_create_document_metadata(self):
        doc = writer_mod.create_document(title="T", author="A")
        assert doc["metadata"]["title"] == "T"
        assert doc["metadata"]["author"] == "A"

    # ── add_paragraph ─────────────────────────────────────────────

    def test_add_paragraph_basic(self):
        doc = writer_mod.create_document()
        para = writer_mod.add_paragraph(doc, "Hello World")
        assert para["text"] == "Hello World"
        assert para["type"] == "paragraph"
        assert para["index"] == 0

    def test_add_paragraph_bold(self):
        doc = writer_mod.create_document()
        para = writer_mod.add_paragraph(doc, "Bold", bold=True)
        assert para["bold"] is True

    def test_add_paragraph_italic(self):
        doc = writer_mod.create_document()
        para = writer_mod.add_paragraph(doc, "Italic", italic=True)
        assert para["italic"] is True

    def test_add_paragraph_font_size(self):
        doc = writer_mod.create_document()
        para = writer_mod.add_paragraph(doc, "Big", font_size=24)
        assert para["font_size"] == 24

    def test_add_paragraph_color(self):
        doc = writer_mod.create_document()
        para = writer_mod.add_paragraph(doc, "Red", color="#FF0000")
        assert para["color"] == "#FF0000"

    def test_add_paragraph_alignment_center(self):
        doc = writer_mod.create_document()
        para = writer_mod.add_paragraph(doc, "Centered", alignment="center")
        assert para["alignment"] == "center"

    def test_add_paragraph_alignment_right(self):
        doc = writer_mod.create_document()
        para = writer_mod.add_paragraph(doc, "Right", alignment="right")
        assert para["alignment"] == "right"

    def test_add_paragraph_alignment_justify(self):
        doc = writer_mod.create_document()
        para = writer_mod.add_paragraph(doc, "Justified", alignment="justify")
        assert para["alignment"] == "justify"

    def test_add_paragraph_invalid_alignment_raises(self):
        doc = writer_mod.create_document()
        with pytest.raises(ValueError, match="Unknown alignment"):
            writer_mod.add_paragraph(doc, "Bad", alignment="sideways")

    def test_add_paragraph_invalid_font_size_raises(self):
        doc = writer_mod.create_document()
        with pytest.raises(ValueError, match="Font size must be positive"):
            writer_mod.add_paragraph(doc, "Bad", font_size=0)

    def test_add_paragraph_negative_font_size_raises(self):
        doc = writer_mod.create_document()
        with pytest.raises(ValueError):
            writer_mod.add_paragraph(doc, "Bad", font_size=-5)

    def test_add_multiple_paragraphs_increments_index(self):
        doc = writer_mod.create_document()
        writer_mod.add_paragraph(doc, "P1")
        writer_mod.add_paragraph(doc, "P2")
        assert len(doc["paragraphs"]) == 2
        assert doc["paragraphs"][1]["index"] == 1

    # ── add_heading ───────────────────────────────────────────────

    def test_add_heading_level1(self):
        doc = writer_mod.create_document()
        h = writer_mod.add_heading(doc, "Title", level=1)
        assert h["type"] == "heading"
        assert h["level"] == 1
        assert h["style"] == "Heading 1"

    def test_add_heading_level3(self):
        doc = writer_mod.create_document()
        h = writer_mod.add_heading(doc, "Sub", level=3)
        assert h["level"] == 3
        assert h["style"] == "Heading 3"

    def test_add_heading_level6(self):
        doc = writer_mod.create_document()
        h = writer_mod.add_heading(doc, "Deep", level=6)
        assert h["level"] == 6

    def test_add_heading_invalid_level_zero_raises(self):
        doc = writer_mod.create_document()
        with pytest.raises(ValueError, match="Invalid heading level"):
            writer_mod.add_heading(doc, "Bad", level=0)

    def test_add_heading_invalid_level_seven_raises(self):
        doc = writer_mod.create_document()
        with pytest.raises(ValueError, match="Invalid heading level"):
            writer_mod.add_heading(doc, "Bad", level=7)

    # ── add_table ─────────────────────────────────────────────────

    def test_add_table_basic(self):
        doc = writer_mod.create_document()
        table = writer_mod.add_table(doc, rows=3, cols=4)
        assert table["type"] == "table"
        assert table["rows"] == 3
        assert table["cols"] == 4
        assert len(table["data"]) == 3
        assert len(table["data"][0]) == 4

    def test_add_table_auto_headers(self):
        doc = writer_mod.create_document()
        table = writer_mod.add_table(doc, rows=2, cols=3)
        assert table["headers"] == ["Col1", "Col2", "Col3"]

    def test_add_table_with_headers(self):
        doc = writer_mod.create_document()
        table = writer_mod.add_table(doc, rows=2, cols=2, headers=["Name", "Value"])
        assert table["headers"] == ["Name", "Value"]

    def test_add_table_invalid_headers_count_raises(self):
        doc = writer_mod.create_document()
        with pytest.raises(ValueError, match="Headers count"):
            writer_mod.add_table(doc, rows=2, cols=3, headers=["A", "B"])

    def test_add_table_invalid_rows_raises(self):
        doc = writer_mod.create_document()
        with pytest.raises(ValueError, match="dimensions must be positive"):
            writer_mod.add_table(doc, rows=0, cols=3)

    def test_add_table_invalid_cols_raises(self):
        doc = writer_mod.create_document()
        with pytest.raises(ValueError, match="dimensions must be positive"):
            writer_mod.add_table(doc, rows=2, cols=0)

    def test_add_table_named(self):
        doc = writer_mod.create_document()
        table = writer_mod.add_table(doc, rows=1, cols=1, name="DataTable")
        assert table["name"] == "DataTable"

    # ── set_table_cell ────────────────────────────────────────────

    def test_set_table_cell_basic(self):
        doc = writer_mod.create_document()
        writer_mod.add_table(doc, rows=3, cols=3)
        result = writer_mod.set_table_cell(doc, table_index=0, row=1, col=2, value="Hello")
        assert result["value"] == "Hello"
        assert doc["paragraphs"][0]["data"][1][2] == "Hello"

    def test_set_table_cell_row_out_of_range_raises(self):
        doc = writer_mod.create_document()
        writer_mod.add_table(doc, rows=2, cols=2)
        with pytest.raises(IndexError, match="Row"):
            writer_mod.set_table_cell(doc, table_index=0, row=5, col=0, value="x")

    def test_set_table_cell_col_out_of_range_raises(self):
        doc = writer_mod.create_document()
        writer_mod.add_table(doc, rows=2, cols=2)
        with pytest.raises(IndexError, match="Col"):
            writer_mod.set_table_cell(doc, table_index=0, row=0, col=5, value="x")

    def test_set_table_cell_wrong_type_raises(self):
        doc = writer_mod.create_document()
        writer_mod.add_paragraph(doc, "Not a table")
        with pytest.raises(ValueError, match="not a table"):
            writer_mod.set_table_cell(doc, table_index=0, row=0, col=0, value="x")

    def test_set_table_cell_invalid_table_index_raises(self):
        doc = writer_mod.create_document()
        with pytest.raises(IndexError):
            writer_mod.set_table_cell(doc, table_index=99, row=0, col=0, value="x")

    # ── get/list/remove paragraph ─────────────────────────────────

    def test_get_paragraph(self):
        doc = writer_mod.create_document()
        writer_mod.add_paragraph(doc, "Para 1")
        writer_mod.add_paragraph(doc, "Para 2")
        para = writer_mod.get_paragraph(doc, 1)
        assert para["text"] == "Para 2"

    def test_get_paragraph_out_of_range_raises(self):
        doc = writer_mod.create_document()
        with pytest.raises(IndexError, match="out of range"):
            writer_mod.get_paragraph(doc, 0)

    def test_list_paragraphs_empty(self):
        doc = writer_mod.create_document()
        assert writer_mod.list_paragraphs(doc) == []

    def test_list_paragraphs_multiple(self):
        doc = writer_mod.create_document()
        writer_mod.add_paragraph(doc, "A")
        writer_mod.add_heading(doc, "B", level=2)
        result = writer_mod.list_paragraphs(doc)
        assert len(result) == 2

    def test_remove_paragraph(self):
        doc = writer_mod.create_document()
        writer_mod.add_paragraph(doc, "First")
        writer_mod.add_paragraph(doc, "Second")
        removed = writer_mod.remove_paragraph(doc, 0)
        assert removed["text"] == "First"
        assert len(doc["paragraphs"]) == 1

    def test_remove_paragraph_reindexes(self):
        doc = writer_mod.create_document()
        writer_mod.add_paragraph(doc, "A")
        writer_mod.add_paragraph(doc, "B")
        writer_mod.add_paragraph(doc, "C")
        writer_mod.remove_paragraph(doc, 0)
        assert doc["paragraphs"][0]["index"] == 0
        assert doc["paragraphs"][1]["index"] == 1

    def test_remove_paragraph_out_of_range_raises(self):
        doc = writer_mod.create_document()
        with pytest.raises(IndexError):
            writer_mod.remove_paragraph(doc, 0)

    # ── page_break / page_settings ────────────────────────────────

    def test_add_page_break(self):
        doc = writer_mod.create_document()
        pb = writer_mod.add_page_break(doc)
        assert pb["type"] == "page_break"
        assert len(doc["paragraphs"]) == 1

    def test_add_page_break_increments_index(self):
        doc = writer_mod.create_document()
        writer_mod.add_paragraph(doc, "Before")
        pb = writer_mod.add_page_break(doc)
        assert pb["index"] == 1

    def test_set_page_settings_basic(self):
        doc = writer_mod.create_document()
        page = writer_mod.set_page_settings(doc, width=29.7, height=21.0, margin=1.5)
        assert page["width"] == 29.7
        assert page["height"] == 21.0
        assert page["margin"] == 1.5

    def test_set_page_settings_zero_margin(self):
        doc = writer_mod.create_document()
        page = writer_mod.set_page_settings(doc, margin=0)
        assert page["margin"] == 0

    def test_set_page_settings_invalid_width_raises(self):
        doc = writer_mod.create_document()
        with pytest.raises(ValueError, match="dimensions must be positive"):
            writer_mod.set_page_settings(doc, width=0)

    def test_set_page_settings_invalid_height_raises(self):
        doc = writer_mod.create_document()
        with pytest.raises(ValueError, match="dimensions must be positive"):
            writer_mod.set_page_settings(doc, height=-1)

    def test_set_page_settings_negative_margin_raises(self):
        doc = writer_mod.create_document()
        with pytest.raises(ValueError, match="Margin must be non-negative"):
            writer_mod.set_page_settings(doc, margin=-0.5)

    # ── document_info ─────────────────────────────────────────────

    def test_document_info_empty(self):
        doc = writer_mod.create_document(title="Info Test")
        info = writer_mod.get_document_info(doc)
        assert info["title"] == "Info Test"
        assert info["paragraph_count"] == 0
        assert info["heading_count"] == 0
        assert info["table_count"] == 0
        assert info["word_count"] == 0

    def test_document_info_counts(self):
        doc = writer_mod.create_document()
        writer_mod.add_heading(doc, "Chapter 1", level=1)
        writer_mod.add_paragraph(doc, "Some text here")
        writer_mod.add_table(doc, rows=2, cols=2)
        info = writer_mod.get_document_info(doc)
        assert info["paragraph_count"] == 3
        assert info["heading_count"] == 1
        assert info["table_count"] == 1

    def test_document_info_word_count(self):
        doc = writer_mod.create_document()
        writer_mod.add_paragraph(doc, "one two three four")
        writer_mod.add_heading(doc, "five six", level=1)
        info = writer_mod.get_document_info(doc)
        assert info["word_count"] == 6


# ══════════════════════════════════════════════════════════════════
# Calc tests  (30 tests)
# ══════════════════════════════════════════════════════════════════

class TestCalc:

    # ── create_spreadsheet ────────────────────────────────────────

    def test_create_spreadsheet_defaults(self):
        ss = calc_mod.create_spreadsheet()
        assert ss["type"] == "calc"
        assert ss["name"] == "Untitled"
        assert len(ss["sheets"]) == 1
        assert ss["active_sheet"] == 0

    def test_create_spreadsheet_named(self):
        ss = calc_mod.create_spreadsheet(name="Budget")
        assert ss["name"] == "Budget"

    def test_create_spreadsheet_multiple_sheets(self):
        ss = calc_mod.create_spreadsheet(sheets=3)
        assert len(ss["sheets"]) == 3
        assert ss["sheets"][0]["name"] == "Sheet1"
        assert ss["sheets"][2]["name"] == "Sheet3"

    def test_create_spreadsheet_invalid_sheets_raises(self):
        with pytest.raises(ValueError, match="at least 1 sheet"):
            calc_mod.create_spreadsheet(sheets=0)

    def test_create_spreadsheet_negative_sheets_raises(self):
        with pytest.raises(ValueError):
            calc_mod.create_spreadsheet(sheets=-1)

    # ── set_cell / get_cell ───────────────────────────────────────

    def test_set_cell_string(self):
        ss = calc_mod.create_spreadsheet()
        result = calc_mod.set_cell(ss, "A1", "Hello")
        assert result["cell"] == "A1"
        assert result["value"] == "Hello"

    def test_set_cell_numeric(self):
        ss = calc_mod.create_spreadsheet()
        calc_mod.set_cell(ss, "B2", 42)
        data = calc_mod.get_cell(ss, "B2")
        assert data["value"] == 42

    def test_set_cell_lowercase_normalized(self):
        ss = calc_mod.create_spreadsheet()
        calc_mod.set_cell(ss, "a1", "lower")
        data = calc_mod.get_cell(ss, "A1")
        assert data["value"] == "lower"

    def test_set_cell_invalid_ref_raises(self):
        ss = calc_mod.create_spreadsheet()
        with pytest.raises(ValueError, match="Invalid cell reference"):
            calc_mod.set_cell(ss, "INVALID", "x")

    def test_set_cell_digits_only_raises(self):
        ss = calc_mod.create_spreadsheet()
        with pytest.raises(ValueError):
            calc_mod.set_cell(ss, "123", "x")

    def test_get_cell_nonexistent_returns_none(self):
        ss = calc_mod.create_spreadsheet()
        data = calc_mod.get_cell(ss, "Z99")
        assert data["value"] is None
        assert data["formula"] is None

    def test_get_cell_sheet_index_out_of_range_raises(self):
        ss = calc_mod.create_spreadsheet()
        with pytest.raises(IndexError):
            calc_mod.get_cell(ss, "A1", sheet_index=5)

    # ── set_formula ───────────────────────────────────────────────

    def test_set_formula_valid(self):
        ss = calc_mod.create_spreadsheet()
        result = calc_mod.set_formula(ss, "C3", "=SUM(A1:A10)")
        assert result["formula"] == "=SUM(A1:A10)"
        assert result["cell"] == "C3"

    def test_set_formula_without_equals_raises(self):
        ss = calc_mod.create_spreadsheet()
        with pytest.raises(ValueError, match="Formula must start with"):
            calc_mod.set_formula(ss, "A1", "SUM(A1:A5)")

    def test_set_formula_stores_none_value(self):
        ss = calc_mod.create_spreadsheet()
        calc_mod.set_formula(ss, "D4", "=A1+B1")
        data = calc_mod.get_cell(ss, "D4")
        assert data["formula"] == "=A1+B1"
        assert data["value"] is None

    # ── format_cell ───────────────────────────────────────────────

    def test_format_cell_existing(self):
        ss = calc_mod.create_spreadsheet()
        calc_mod.set_cell(ss, "A1", 1234.5)
        result = calc_mod.format_cell(ss, "A1", "#,##0.00")
        assert result["format"] == "#,##0.00"

    def test_format_cell_creates_entry_if_absent(self):
        ss = calc_mod.create_spreadsheet()
        calc_mod.format_cell(ss, "B2", "YYYY-MM-DD")
        data = calc_mod.get_cell(ss, "B2")
        assert data["format"] == "YYYY-MM-DD"

    # ── add/rename/delete sheet ───────────────────────────────────

    def test_add_sheet_auto_named(self):
        ss = calc_mod.create_spreadsheet()
        sheet = calc_mod.add_sheet(ss)
        assert sheet["name"] == "Sheet2"
        assert len(ss["sheets"]) == 2

    def test_add_sheet_custom_name(self):
        ss = calc_mod.create_spreadsheet()
        sheet = calc_mod.add_sheet(ss, name="Summary")
        assert sheet["name"] == "Summary"

    def test_rename_sheet(self):
        ss = calc_mod.create_spreadsheet()
        result = calc_mod.rename_sheet(ss, index=0, name="Revenue")
        assert result["renamed"] == "Sheet1"
        assert result["to"] == "Revenue"
        assert ss["sheets"][0]["name"] == "Revenue"

    def test_delete_sheet(self):
        ss = calc_mod.create_spreadsheet(sheets=2)
        result = calc_mod.delete_sheet(ss, index=0)
        assert "deleted" in result
        assert len(ss["sheets"]) == 1

    def test_delete_last_sheet_raises(self):
        ss = calc_mod.create_spreadsheet(sheets=1)
        with pytest.raises(RuntimeError, match="Cannot delete the last sheet"):
            calc_mod.delete_sheet(ss, index=0)

    def test_delete_sheet_reindexes(self):
        ss = calc_mod.create_spreadsheet(sheets=3)
        calc_mod.delete_sheet(ss, index=0)
        assert ss["sheets"][0]["index"] == 0
        assert ss["sheets"][1]["index"] == 1

    def test_delete_sheet_adjusts_active_sheet(self):
        ss = calc_mod.create_spreadsheet(sheets=2)
        ss["active_sheet"] = 1
        calc_mod.delete_sheet(ss, index=1)
        assert ss["active_sheet"] == 0

    # ── list_sheets / get_spreadsheet_info ────────────────────────

    def test_list_sheets(self):
        ss = calc_mod.create_spreadsheet(sheets=2)
        sheets = calc_mod.list_sheets(ss)
        assert len(sheets) == 2
        assert sheets[0]["name"] == "Sheet1"
        assert "cell_count" in sheets[0]

    def test_spreadsheet_info(self):
        ss = calc_mod.create_spreadsheet(name="MyBook", sheets=3)
        info = calc_mod.get_spreadsheet_info(ss)
        assert info["name"] == "MyBook"
        assert info["type"] == "calc"
        assert info["sheet_count"] == 3

    def test_spreadsheet_info_total_cells(self):
        ss = calc_mod.create_spreadsheet(sheets=2)
        calc_mod.set_cell(ss, "A1", 1, sheet_index=0)
        calc_mod.set_cell(ss, "B1", 2, sheet_index=0)
        calc_mod.set_cell(ss, "A1", 3, sheet_index=1)
        info = calc_mod.get_spreadsheet_info(ss)
        assert info["total_cells"] == 3

    # ── set_active_sheet ──────────────────────────────────────────

    def test_set_active_sheet(self):
        ss = calc_mod.create_spreadsheet(sheets=3)
        result = calc_mod.set_active_sheet(ss, 2)
        assert result["active_sheet"] == 2
        assert ss["active_sheet"] == 2

    def test_set_active_sheet_out_of_range_raises(self):
        ss = calc_mod.create_spreadsheet(sheets=2)
        with pytest.raises(IndexError):
            calc_mod.set_active_sheet(ss, 5)

    # ── fill_range ────────────────────────────────────────────────

    def test_fill_range_down(self):
        ss = calc_mod.create_spreadsheet()
        result = calc_mod.fill_range(ss, "A1", [10, 20, 30], direction="down")
        assert result["filled"] == 3
        assert calc_mod.get_cell(ss, "A1")["value"] == 10
        assert calc_mod.get_cell(ss, "A2")["value"] == 20
        assert calc_mod.get_cell(ss, "A3")["value"] == 30

    def test_fill_range_right(self):
        ss = calc_mod.create_spreadsheet()
        calc_mod.fill_range(ss, "B2", ["Jan", "Feb", "Mar"], direction="right")
        assert calc_mod.get_cell(ss, "B2")["value"] == "Jan"
        assert calc_mod.get_cell(ss, "C2")["value"] == "Feb"
        assert calc_mod.get_cell(ss, "D2")["value"] == "Mar"

    def test_fill_range_invalid_direction_raises(self):
        ss = calc_mod.create_spreadsheet()
        with pytest.raises(ValueError, match="direction must be"):
            calc_mod.fill_range(ss, "A1", [1, 2], direction="diagonal")

    def test_fill_range_single_value(self):
        ss = calc_mod.create_spreadsheet()
        result = calc_mod.fill_range(ss, "C5", [99], direction="down")
        assert result["filled"] == 1
        assert calc_mod.get_cell(ss, "C5")["value"] == 99

    def test_cells_in_different_sheets_are_independent(self):
        ss = calc_mod.create_spreadsheet(sheets=2)
        calc_mod.set_cell(ss, "A1", "Sheet0", sheet_index=0)
        calc_mod.set_cell(ss, "A1", "Sheet1", sheet_index=1)
        assert calc_mod.get_cell(ss, "A1", sheet_index=0)["value"] == "Sheet0"
        assert calc_mod.get_cell(ss, "A1", sheet_index=1)["value"] == "Sheet1"


# ══════════════════════════════════════════════════════════════════
# Impress tests  (30 tests)
# ══════════════════════════════════════════════════════════════════

class TestImpress:

    # ── create_presentation ───────────────────────────────────────

    def test_create_presentation_defaults(self):
        pres = impress_mod.create_presentation()
        assert pres["type"] == "impress"
        assert pres["title"] == "Untitled Presentation"
        assert pres["theme"] == "default"
        assert pres["slides"] == []

    def test_create_presentation_with_title(self):
        pres = impress_mod.create_presentation(title="Q4 Review")
        assert pres["title"] == "Q4 Review"

    def test_create_presentation_with_theme(self):
        pres = impress_mod.create_presentation(theme="dark")
        assert pres["theme"] == "dark"

    def test_create_presentation_has_slide_size(self):
        pres = impress_mod.create_presentation()
        assert "slide_size" in pres
        assert pres["slide_size"]["width"] == 25.4

    # ── add_slide ─────────────────────────────────────────────────

    def test_add_slide_default_layout(self):
        pres = impress_mod.create_presentation()
        slide = impress_mod.add_slide(pres)
        assert slide["layout"] == "title-content"
        assert slide["index"] == 0

    def test_add_slide_title_layout(self):
        pres = impress_mod.create_presentation()
        slide = impress_mod.add_slide(pres, layout="title")
        assert slide["layout"] == "title"

    def test_add_slide_blank_layout(self):
        pres = impress_mod.create_presentation()
        slide = impress_mod.add_slide(pres, layout="blank")
        assert slide["layout"] == "blank"

    def test_add_slide_all_layouts(self):
        pres = impress_mod.create_presentation()
        layouts = impress_mod.SLIDE_LAYOUTS
        for layout in layouts:
            impress_mod.add_slide(pres, layout=layout)
        assert len(pres["slides"]) == len(layouts)

    def test_add_slide_invalid_layout_raises(self):
        pres = impress_mod.create_presentation()
        with pytest.raises(ValueError, match="Unknown layout"):
            impress_mod.add_slide(pres, layout="grid")

    def test_add_slide_with_title(self):
        pres = impress_mod.create_presentation()
        slide = impress_mod.add_slide(pres, title="My Slide")
        assert slide["title"] == "My Slide"

    def test_add_slide_at_position(self):
        pres = impress_mod.create_presentation()
        impress_mod.add_slide(pres, layout="blank", title="First")
        impress_mod.add_slide(pres, layout="blank", title="Third")
        # Insert at position 1
        impress_mod.add_slide(pres, layout="title", title="Second", position=1)
        assert pres["slides"][1]["title"] == "Second"
        assert pres["slides"][0]["index"] == 0
        assert pres["slides"][1]["index"] == 1
        assert pres["slides"][2]["index"] == 2

    def test_add_slide_has_defaults(self):
        pres = impress_mod.create_presentation()
        slide = impress_mod.add_slide(pres)
        assert slide["transition"] == "none"
        assert slide["duration"] == 0
        assert slide["notes"] == ""
        assert slide["elements"] == []

    # ── remove_slide ──────────────────────────────────────────────

    def test_remove_slide(self):
        pres = impress_mod.create_presentation()
        impress_mod.add_slide(pres, title="A")
        impress_mod.add_slide(pres, title="B")
        removed = impress_mod.remove_slide(pres, 0)
        assert removed["title"] == "A"
        assert len(pres["slides"]) == 1

    def test_remove_slide_reindexes(self):
        pres = impress_mod.create_presentation()
        impress_mod.add_slide(pres, title="A")
        impress_mod.add_slide(pres, title="B")
        impress_mod.add_slide(pres, title="C")
        impress_mod.remove_slide(pres, 0)
        assert pres["slides"][0]["index"] == 0
        assert pres["slides"][1]["index"] == 1

    def test_remove_slide_out_of_range_raises(self):
        pres = impress_mod.create_presentation()
        with pytest.raises(IndexError, match="out of range"):
            impress_mod.remove_slide(pres, 0)

    # ── get_slide ─────────────────────────────────────────────────

    def test_get_slide(self):
        pres = impress_mod.create_presentation()
        impress_mod.add_slide(pres, title="Specific")
        slide = impress_mod.get_slide(pres, 0)
        assert slide["title"] == "Specific"

    def test_get_slide_out_of_range_raises(self):
        pres = impress_mod.create_presentation()
        with pytest.raises(IndexError, match="out of range"):
            impress_mod.get_slide(pres, 5)

    # ── add_text_box ──────────────────────────────────────────────

    def test_add_text_box_basic(self):
        pres = impress_mod.create_presentation()
        impress_mod.add_slide(pres)
        elem = impress_mod.add_text_box(pres, slide_index=0, text="Hello")
        assert elem["type"] == "text"
        assert elem["text"] == "Hello"

    def test_add_text_box_bold(self):
        pres = impress_mod.create_presentation()
        impress_mod.add_slide(pres)
        elem = impress_mod.add_text_box(pres, slide_index=0, text="Bold", bold=True)
        assert elem["bold"] is True

    def test_add_text_box_font_size(self):
        pres = impress_mod.create_presentation()
        impress_mod.add_slide(pres)
        elem = impress_mod.add_text_box(pres, slide_index=0, text="Big", font_size=48)
        assert elem["font_size"] == 48

    def test_add_text_box_position(self):
        pres = impress_mod.create_presentation()
        impress_mod.add_slide(pres)
        elem = impress_mod.add_text_box(pres, slide_index=0, text="Pos", x=5.0, y=10.0)
        assert elem["x"] == 5.0
        assert elem["y"] == 10.0

    def test_add_text_box_appends_to_slide(self):
        pres = impress_mod.create_presentation()
        impress_mod.add_slide(pres)
        impress_mod.add_text_box(pres, slide_index=0, text="First")
        impress_mod.add_text_box(pres, slide_index=0, text="Second")
        assert len(pres["slides"][0]["elements"]) == 2

    # ── add_image_placeholder ─────────────────────────────────────

    def test_add_image_placeholder(self):
        pres = impress_mod.create_presentation()
        impress_mod.add_slide(pres)
        elem = impress_mod.add_image_placeholder(pres, slide_index=0, path="/img/logo.png")
        assert elem["type"] == "image"
        assert elem["path"] == "/img/logo.png"

    def test_add_image_placeholder_dimensions(self):
        pres = impress_mod.create_presentation()
        impress_mod.add_slide(pres)
        elem = impress_mod.add_image_placeholder(
            pres, slide_index=0, x=3.0, y=4.0, width=12.0, height=9.0
        )
        assert elem["width"] == 12.0
        assert elem["height"] == 9.0

    # ── set_slide_transition ──────────────────────────────────────

    def test_set_transition(self):
        pres = impress_mod.create_presentation()
        impress_mod.add_slide(pres)
        result = impress_mod.set_slide_transition(pres, slide_index=0, transition="fade")
        assert result["transition"] == "fade"
        assert pres["slides"][0]["transition"] == "fade"

    def test_set_transition_duration(self):
        pres = impress_mod.create_presentation()
        impress_mod.add_slide(pres)
        impress_mod.set_slide_transition(pres, slide_index=0, transition="push", duration=2.5)
        assert pres["slides"][0]["duration"] == 2.5

    def test_set_transition_invalid_raises(self):
        pres = impress_mod.create_presentation()
        impress_mod.add_slide(pres)
        with pytest.raises(ValueError, match="Unknown transition"):
            impress_mod.set_slide_transition(pres, slide_index=0, transition="zoom_explode")

    def test_set_transition_all_valid(self):
        pres = impress_mod.create_presentation()
        for t in impress_mod.TRANSITIONS:
            impress_mod.add_slide(pres)
        for i, t in enumerate(impress_mod.TRANSITIONS):
            impress_mod.set_slide_transition(pres, slide_index=i, transition=t)
            assert pres["slides"][i]["transition"] == t

    # ── set_slide_notes ───────────────────────────────────────────

    def test_set_notes(self):
        pres = impress_mod.create_presentation()
        impress_mod.add_slide(pres)
        result = impress_mod.set_slide_notes(pres, slide_index=0, notes="Speaker notes here")
        assert result["notes"] == "Speaker notes here"
        assert pres["slides"][0]["notes"] == "Speaker notes here"

    def test_notes_empty_by_default(self):
        pres = impress_mod.create_presentation()
        slide = impress_mod.add_slide(pres)
        assert slide["notes"] == ""

    # ── move_slide ────────────────────────────────────────────────

    def test_move_slide(self):
        pres = impress_mod.create_presentation()
        impress_mod.add_slide(pres, title="A")
        impress_mod.add_slide(pres, title="B")
        impress_mod.add_slide(pres, title="C")
        impress_mod.move_slide(pres, from_index=2, to_index=0)
        assert pres["slides"][0]["title"] == "C"
        assert pres["slides"][1]["title"] == "A"

    def test_move_slide_reindexes(self):
        pres = impress_mod.create_presentation()
        impress_mod.add_slide(pres, title="A")
        impress_mod.add_slide(pres, title="B")
        impress_mod.move_slide(pres, from_index=0, to_index=1)
        for i, s in enumerate(pres["slides"]):
            assert s["index"] == i

    def test_move_slide_from_out_of_range_raises(self):
        pres = impress_mod.create_presentation()
        impress_mod.add_slide(pres)
        with pytest.raises(IndexError, match="from_index"):
            impress_mod.move_slide(pres, from_index=5, to_index=0)

    def test_move_slide_to_out_of_range_raises(self):
        pres = impress_mod.create_presentation()
        impress_mod.add_slide(pres)
        with pytest.raises(IndexError, match="to_index"):
            impress_mod.move_slide(pres, from_index=0, to_index=5)

    # ── presentation_info / list_slides ───────────────────────────

    def test_presentation_info(self):
        pres = impress_mod.create_presentation(title="Big Deck", theme="modern")
        impress_mod.add_slide(pres)
        impress_mod.add_slide(pres)
        info = impress_mod.get_presentation_info(pres)
        assert info["title"] == "Big Deck"
        assert info["type"] == "impress"
        assert info["slide_count"] == 2
        assert info["theme"] == "modern"

    def test_presentation_info_total_elements(self):
        pres = impress_mod.create_presentation()
        impress_mod.add_slide(pres)
        impress_mod.add_slide(pres)
        impress_mod.add_text_box(pres, slide_index=0, text="T1")
        impress_mod.add_text_box(pres, slide_index=0, text="T2")
        impress_mod.add_text_box(pres, slide_index=1, text="T3")
        info = impress_mod.get_presentation_info(pres)
        assert info["total_elements"] == 3

    def test_list_slides(self):
        pres = impress_mod.create_presentation()
        impress_mod.add_slide(pres, layout="title", title="Cover")
        impress_mod.add_slide(pres, layout="blank", title="")
        slides = impress_mod.list_slides(pres)
        assert len(slides) == 2
        assert slides[0]["layout"] == "title"
        assert slides[0]["title"] == "Cover"
        assert "element_count" in slides[0]


# ══════════════════════════════════════════════════════════════════
# Export tests  (13 tests)
# ══════════════════════════════════════════════════════════════════

class TestExport:

    # ── generate_export_command ───────────────────────────────────

    def test_export_writer_pdf(self):
        doc = writer_mod.create_document()
        result = export_mod.generate_export_command(doc, "/tmp/out", "PDF")
        assert result["format"] == "PDF"
        assert result["doc_type"] == "writer"
        assert "soffice" in result["command"]

    def test_export_writer_docx(self):
        doc = writer_mod.create_document()
        result = export_mod.generate_export_command(doc, "/tmp/out", "DOCX")
        assert result["format"] == "DOCX"

    def test_export_writer_odt(self):
        doc = writer_mod.create_document()
        result = export_mod.generate_export_command(doc, "/tmp", "ODT")
        assert result["format"] == "ODT"

    def test_export_writer_txt(self):
        doc = writer_mod.create_document()
        result = export_mod.generate_export_command(doc, "/tmp", "TXT")
        assert result["format"] == "TXT"

    def test_export_writer_invalid_format_raises(self):
        doc = writer_mod.create_document()
        with pytest.raises(ValueError, match="not supported"):
            export_mod.generate_export_command(doc, "/tmp", "PPTX")

    def test_export_calc_xlsx(self):
        doc = calc_mod.create_spreadsheet()
        result = export_mod.generate_export_command(doc, "/tmp", "XLSX")
        assert result["format"] == "XLSX"
        assert result["doc_type"] == "calc"

    def test_export_calc_csv(self):
        doc = calc_mod.create_spreadsheet()
        result = export_mod.generate_export_command(doc, "/tmp", "CSV")
        assert result["format"] == "CSV"

    def test_export_calc_invalid_format_raises(self):
        doc = calc_mod.create_spreadsheet()
        with pytest.raises(ValueError, match="not supported"):
            export_mod.generate_export_command(doc, "/tmp", "PPTX")

    def test_export_impress_pptx(self):
        doc = impress_mod.create_presentation()
        result = export_mod.generate_export_command(doc, "/tmp", "PPTX")
        assert result["format"] == "PPTX"
        assert result["doc_type"] == "impress"

    def test_export_impress_png(self):
        doc = impress_mod.create_presentation()
        result = export_mod.generate_export_command(doc, "/tmp", "PNG")
        assert result["format"] == "PNG"

    def test_export_impress_invalid_format_raises(self):
        doc = impress_mod.create_presentation()
        with pytest.raises(ValueError, match="not supported"):
            export_mod.generate_export_command(doc, "/tmp", "DOCX")

    def test_export_unknown_doc_type_raises(self):
        doc = {"type": "unknown"}
        with pytest.raises(ValueError, match="Unknown document type"):
            export_mod.generate_export_command(doc, "/tmp", "PDF")

    def test_export_list_writer_formats(self):
        formats = export_mod.list_export_formats("writer")
        assert "PDF" in formats
        assert "DOCX" in formats
        assert "ODT" in formats

    def test_export_list_calc_formats(self):
        formats = export_mod.list_export_formats("calc")
        assert "XLSX" in formats
        assert "CSV" in formats

    def test_export_list_impress_formats(self):
        formats = export_mod.list_export_formats("impress")
        assert "PPTX" in formats
        assert "PNG" in formats

    def test_export_list_unknown_type_raises(self):
        with pytest.raises(ValueError, match="Unknown document type"):
            export_mod.list_export_formats("draw")

    def test_export_format_case_insensitive(self):
        doc = writer_mod.create_document()
        result = export_mod.generate_export_command(doc, "/tmp", "pdf")
        assert result["format"] == "PDF"

    def test_export_to_pdf_info(self):
        doc = writer_mod.create_document()
        result = export_mod.export_to_pdf_info(doc, "/output")
        assert result["format"] == "PDF"
        assert "command" in result
