"""LibreOffice MCP state management — undo/redo, save/load."""
import copy
import json
import os
from typing import Optional


class LibreOfficeState:
    """Stateful session manager for the LibreOffice MCP server.

    Holds one active document (writer, calc, or impress) at a time.
    Supports snapshot-based undo/redo and JSON serialization.
    """

    def __init__(self):
        self._document: dict = {}
        self._document_path: Optional[str] = None
        self._undo_stack: list = []  # list of {"desc": str, "data": dict}
        self._redo_stack: list = []
        self._modified: bool = False

    # ── Snapshot / Undo / Redo ────────────────────────────────────

    def snapshot(self, description: str = "") -> None:
        """Save current state to undo stack before a mutating operation."""
        self._undo_stack.append(
            {"desc": description, "data": copy.deepcopy(self._document)}
        )
        if len(self._undo_stack) > 50:
            self._undo_stack.pop(0)
        self._redo_stack.clear()
        self._modified = True

    def undo(self) -> str:
        """Restore the previous snapshot. Returns the operation description."""
        if not self._undo_stack:
            raise RuntimeError("Nothing to undo")
        entry = self._undo_stack.pop()
        self._redo_stack.append(
            {"desc": entry["desc"], "data": copy.deepcopy(self._document)}
        )
        self._document = entry["data"]
        return entry["desc"]

    def redo(self) -> str:
        """Re-apply the last undone operation. Returns the operation description."""
        if not self._redo_stack:
            raise RuntimeError("Nothing to redo")
        entry = self._redo_stack.pop()
        self._undo_stack.append(
            {"desc": entry["desc"], "data": copy.deepcopy(self._document)}
        )
        self._document = entry["data"]
        return entry["desc"]

    def list_history(self) -> list:
        """Return undo stack descriptions (oldest → newest)."""
        return [e["desc"] for e in self._undo_stack]

    # ── Document Access ───────────────────────────────────────────

    @property
    def document(self) -> dict:
        return self._document

    def has_document(self) -> bool:
        return bool(self._document)

    def set_document(self, data: dict, path: Optional[str] = None) -> None:
        self._document = data
        self._document_path = path
        self._undo_stack.clear()
        self._redo_stack.clear()
        self._modified = False

    # ── Persistence ───────────────────────────────────────────────

    def save(self, path: Optional[str] = None) -> str:
        save_path = path or self._document_path
        if not save_path:
            raise RuntimeError("No save path specified")
        os.makedirs(os.path.dirname(os.path.abspath(save_path)), exist_ok=True)
        with open(save_path, "w", encoding="utf-8") as f:
            json.dump(self._document, f, indent=2)
        self._document_path = save_path
        self._modified = False
        return save_path

    def load(self, path: str) -> dict:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        self.set_document(data, path)
        return data

    # ── Status ────────────────────────────────────────────────────

    def status(self) -> dict:
        return {
            "has_document": self.has_document(),
            "doc_type": self._document.get("type") if self._document else None,
            "document_path": self._document_path,
            "modified": self._modified,
            "undo_levels": len(self._undo_stack),
            "redo_levels": len(self._redo_stack),
        }
