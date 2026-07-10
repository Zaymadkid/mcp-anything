"""LibreOffice export operations."""
from typing import Optional

WRITER_FORMATS = ["DOCX", "ODT", "PDF", "TXT", "HTML", "RTF"]
CALC_FORMATS = ["XLSX", "ODS", "PDF", "CSV", "HTML"]
IMPRESS_FORMATS = ["PPTX", "ODP", "PDF", "HTML", "PNG"]


def generate_export_command(doc: dict, output_path: str, fmt: str) -> dict:
    doc_type = doc.get("type", "writer")
    if doc_type == "writer":
        valid = WRITER_FORMATS
    elif doc_type == "calc":
        valid = CALC_FORMATS
    elif doc_type == "impress":
        valid = IMPRESS_FORMATS
    else:
        raise ValueError(f"Unknown document type: {doc_type}")

    if fmt.upper() not in valid:
        raise ValueError(
            f"Format {fmt} not supported for {doc_type}. Valid: {valid}"
        )

    return {
        "command": f"soffice --headless --convert-to {fmt.lower()} --outdir {output_path} input.odf",
        "format": fmt.upper(),
        "doc_type": doc_type,
        "note": "LibreOffice must be installed. Save doc as ODF first, then convert.",
    }


def export_to_pdf_info(doc: dict, output_path: str) -> dict:
    return generate_export_command(doc, output_path, "PDF")


def list_export_formats(doc_type: str) -> list:
    if doc_type == "writer":
        return WRITER_FORMATS
    elif doc_type == "calc":
        return CALC_FORMATS
    elif doc_type == "impress":
        return IMPRESS_FORMATS
    raise ValueError(f"Unknown document type: {doc_type}")
