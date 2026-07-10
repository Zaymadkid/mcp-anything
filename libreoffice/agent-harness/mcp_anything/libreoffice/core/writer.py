"""LibreOffice Writer document operations."""
import time
from typing import Optional

HEADING_LEVELS = [1, 2, 3, 4, 5, 6]
TEXT_ALIGNMENTS = ["left", "center", "right", "justify"]


def create_document(title: str = "Untitled", author: str = "", template: str = "default") -> dict:
    return {
        "type": "writer",
        "title": title,
        "author": author,
        "template": template,
        "created_at": time.time(),
        "paragraphs": [],
        "styles": {},
        "page": {"width": 21.0, "height": 29.7, "margin": 2.5},
        "metadata": {"title": title, "author": author, "description": ""},
    }


def add_paragraph(
    doc: dict,
    text: str,
    style: str = "Default Paragraph Style",
    alignment: str = "left",
    bold: bool = False,
    italic: bool = False,
    font_size: int = 12,
    color: str = "#000000",
) -> dict:
    if alignment not in TEXT_ALIGNMENTS:
        raise ValueError(f"Unknown alignment: {alignment}")
    if font_size <= 0:
        raise ValueError("Font size must be positive")
    paragraphs = doc.setdefault("paragraphs", [])
    idx = len(paragraphs)
    para = {
        "index": idx,
        "type": "paragraph",
        "text": text,
        "style": style,
        "alignment": alignment,
        "bold": bold,
        "italic": italic,
        "font_size": font_size,
        "color": color,
    }
    paragraphs.append(para)
    return para


def add_heading(doc: dict, text: str, level: int = 1) -> dict:
    if level not in HEADING_LEVELS:
        raise ValueError(f"Invalid heading level: {level}. Must be 1-6")
    paragraphs = doc.setdefault("paragraphs", [])
    idx = len(paragraphs)
    para = {
        "index": idx,
        "type": "heading",
        "text": text,
        "level": level,
        "style": f"Heading {level}",
    }
    paragraphs.append(para)
    return para


def add_table(
    doc: dict,
    rows: int,
    cols: int,
    headers: Optional[list] = None,
    name: str = "",
) -> dict:
    if rows <= 0 or cols <= 0:
        raise ValueError("Table dimensions must be positive")
    if headers and len(headers) != cols:
        raise ValueError(f"Headers count ({len(headers)}) must match cols ({cols})")
    paragraphs = doc.setdefault("paragraphs", [])
    idx = len(paragraphs)
    table = {
        "index": idx,
        "type": "table",
        "name": name or f"Table{idx}",
        "rows": rows,
        "cols": cols,
        "headers": headers or [f"Col{i+1}" for i in range(cols)],
        "data": [[""] * cols for _ in range(rows)],
    }
    paragraphs.append(table)
    return table


def set_table_cell(doc: dict, table_index: int, row: int, col: int, value: str) -> dict:
    paras = doc.get("paragraphs", [])
    if table_index < 0 or table_index >= len(paras):
        raise IndexError(f"Paragraph index {table_index} out of range")
    table = paras[table_index]
    if table.get("type") != "table":
        raise ValueError(f"Paragraph {table_index} is not a table")
    if row < 0 or row >= table["rows"]:
        raise IndexError(f"Row {row} out of range")
    if col < 0 or col >= table["cols"]:
        raise IndexError(f"Col {col} out of range")
    table["data"][row][col] = value
    return {"set": f"[{row},{col}]", "value": value}


def add_page_break(doc: dict) -> dict:
    paragraphs = doc.setdefault("paragraphs", [])
    idx = len(paragraphs)
    pb = {"index": idx, "type": "page_break"}
    paragraphs.append(pb)
    return pb


def get_paragraph(doc: dict, index: int) -> dict:
    paragraphs = doc.get("paragraphs", [])
    if index < 0 or index >= len(paragraphs):
        raise IndexError(f"Paragraph index {index} out of range")
    return paragraphs[index]


def list_paragraphs(doc: dict) -> list:
    return doc.get("paragraphs", [])


def remove_paragraph(doc: dict, index: int) -> dict:
    paragraphs = doc.get("paragraphs", [])
    if index < 0 or index >= len(paragraphs):
        raise IndexError(f"Paragraph index {index} out of range")
    removed = paragraphs.pop(index)
    for i, p in enumerate(paragraphs):
        p["index"] = i
    return removed


def get_document_info(doc: dict) -> dict:
    paras = doc.get("paragraphs", [])
    return {
        "title": doc.get("title"),
        "type": "writer",
        "paragraph_count": len(paras),
        "heading_count": sum(1 for p in paras if p.get("type") == "heading"),
        "table_count": sum(1 for p in paras if p.get("type") == "table"),
        "word_count": sum(len(p.get("text", "").split()) for p in paras if "text" in p),
    }


def set_page_settings(
    doc: dict,
    width: float = 21.0,
    height: float = 29.7,
    margin: float = 2.5,
) -> dict:
    if width <= 0 or height <= 0:
        raise ValueError("Page dimensions must be positive")
    if margin < 0:
        raise ValueError("Margin must be non-negative")
    doc["page"] = {"width": width, "height": height, "margin": margin}
    return doc["page"]
