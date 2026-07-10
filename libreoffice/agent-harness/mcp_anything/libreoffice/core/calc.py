"""LibreOffice Calc spreadsheet operations."""
import time
from typing import Optional


def create_spreadsheet(name: str = "Untitled", sheets: int = 1) -> dict:
    if sheets <= 0:
        raise ValueError("Must have at least 1 sheet")
    return {
        "type": "calc",
        "name": name,
        "created_at": time.time(),
        "sheets": [
            {"name": f"Sheet{i+1}", "index": i, "cells": {}, "charts": []}
            for i in range(sheets)
        ],
        "active_sheet": 0,
    }


def _get_sheet(spreadsheet: dict, sheet_index: int) -> dict:
    sheets = spreadsheet.get("sheets", [])
    if sheet_index < 0 or sheet_index >= len(sheets):
        raise IndexError(f"Sheet index {sheet_index} out of range (0-{len(sheets)-1})")
    return sheets[sheet_index]


def set_cell(spreadsheet: dict, cell: str, value, sheet_index: int = 0) -> dict:
    """Set a cell value. cell = 'A1', 'B3', etc."""
    cell = cell.upper()
    if not cell or not any(c.isalpha() for c in cell) or not any(c.isdigit() for c in cell):
        raise ValueError(f"Invalid cell reference: {cell}")
    sheet = _get_sheet(spreadsheet, sheet_index)
    sheet["cells"][cell] = {"value": value, "formula": None, "format": None}
    return {"cell": cell, "value": value, "sheet": sheet["name"]}


def get_cell(spreadsheet: dict, cell: str, sheet_index: int = 0) -> dict:
    cell = cell.upper()
    sheet = _get_sheet(spreadsheet, sheet_index)
    return sheet["cells"].get(cell, {"value": None, "formula": None, "format": None})


def set_formula(spreadsheet: dict, cell: str, formula: str, sheet_index: int = 0) -> dict:
    if not formula.startswith("="):
        raise ValueError("Formula must start with '='")
    cell = cell.upper()
    sheet = _get_sheet(spreadsheet, sheet_index)
    sheet["cells"][cell] = {"value": None, "formula": formula, "format": None}
    return {"cell": cell, "formula": formula, "sheet": sheet["name"]}


def format_cell(spreadsheet: dict, cell: str, fmt: str, sheet_index: int = 0) -> dict:
    cell = cell.upper()
    sheet = _get_sheet(spreadsheet, sheet_index)
    if cell not in sheet["cells"]:
        sheet["cells"][cell] = {"value": None, "formula": None, "format": None}
    sheet["cells"][cell]["format"] = fmt
    return {"cell": cell, "format": fmt}


def add_sheet(spreadsheet: dict, name: Optional[str] = None) -> dict:
    sheets = spreadsheet.setdefault("sheets", [])
    idx = len(sheets)
    sheet_name = name or f"Sheet{idx+1}"
    sheet = {"name": sheet_name, "index": idx, "cells": {}, "charts": []}
    sheets.append(sheet)
    return sheet


def rename_sheet(spreadsheet: dict, index: int, name: str) -> dict:
    sheet = _get_sheet(spreadsheet, index)
    old_name = sheet["name"]
    sheet["name"] = name
    return {"renamed": old_name, "to": name}


def delete_sheet(spreadsheet: dict, index: int) -> dict:
    sheets = spreadsheet.get("sheets", [])
    if len(sheets) <= 1:
        raise RuntimeError("Cannot delete the last sheet")
    removed = sheets.pop(index)
    for i, s in enumerate(sheets):
        s["index"] = i
    if spreadsheet["active_sheet"] >= len(sheets):
        spreadsheet["active_sheet"] = len(sheets) - 1
    return {"deleted": removed["name"]}


def list_sheets(spreadsheet: dict) -> list:
    return [
        {"index": s["index"], "name": s["name"], "cell_count": len(s["cells"])}
        for s in spreadsheet.get("sheets", [])
    ]


def get_spreadsheet_info(spreadsheet: dict) -> dict:
    sheets = spreadsheet.get("sheets", [])
    total_cells = sum(len(s["cells"]) for s in sheets)
    return {
        "name": spreadsheet.get("name"),
        "type": "calc",
        "sheet_count": len(sheets),
        "active_sheet": spreadsheet.get("active_sheet", 0),
        "total_cells": total_cells,
    }


def set_active_sheet(spreadsheet: dict, index: int) -> dict:
    _get_sheet(spreadsheet, index)
    spreadsheet["active_sheet"] = index
    return {"active_sheet": index}


def fill_range(
    spreadsheet: dict,
    start_cell: str,
    values: list,
    direction: str = "down",
    sheet_index: int = 0,
) -> dict:
    """Fill a range starting at start_cell with values."""
    if direction not in ("down", "right"):
        raise ValueError("direction must be 'down' or 'right'")
    # Parse start cell
    col = "".join(c for c in start_cell if c.isalpha()).upper()
    row = int("".join(c for c in start_cell if c.isdigit()))
    sheet = _get_sheet(spreadsheet, sheet_index)

    for i, val in enumerate(values):
        if direction == "down":
            cell = f"{col}{row + i}"
        else:
            col_num = ord(col) - ord("A") + i
            if col_num > 25:
                col_char = (
                    chr(ord("A") + col_num // 26 - 1)
                    + chr(ord("A") + col_num % 26)
                )
            else:
                col_char = chr(ord("A") + col_num)
            cell = f"{col_char}{row}"
        sheet["cells"][cell] = {"value": val, "formula": None, "format": None}

    return {"filled": len(values), "start": start_cell, "direction": direction}
