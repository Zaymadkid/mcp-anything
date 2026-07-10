"""Inkscape/SVG MCP state management."""
import copy
import json
import os
from typing import Optional


class InkscapeState:
    """Stateful session manager for the Inkscape/SVG MCP server."""

    def __init__(self):
        self._doc: dict = {}
        self._doc_path: Optional[str] = None
        self._undo_stack: list = []
        self._redo_stack: list = []
        self._modified: bool = False

    def snapshot(self, description: str = "") -> None:
        self._undo_stack.append({"desc": description, "data": copy.deepcopy(self._doc)})
        if len(self._undo_stack) > 50:
            self._undo_stack.pop(0)
        self._redo_stack.clear()
        self._modified = True

    def undo(self) -> str:
        if not self._undo_stack:
            raise RuntimeError("Nothing to undo")
        entry = self._undo_stack.pop()
        self._redo_stack.append({"desc": entry["desc"], "data": copy.deepcopy(self._doc)})
        self._doc = entry["data"]
        return entry["desc"]

    def redo(self) -> str:
        if not self._redo_stack:
            raise RuntimeError("Nothing to redo")
        entry = self._redo_stack.pop()
        self._undo_stack.append({"desc": entry["desc"], "data": copy.deepcopy(self._doc)})
        self._doc = entry["data"]
        return entry["desc"]

    @property
    def doc(self) -> dict:
        return self._doc

    def has_doc(self) -> bool:
        return bool(self._doc)

    def set_doc(self, data: dict, path: Optional[str] = None):
        self._doc = data
        self._doc_path = path
        self._modified = False

    def save(self, path: Optional[str] = None) -> str:
        save_path = path or self._doc_path
        if not save_path:
            raise RuntimeError("No save path specified")
        os.makedirs(os.path.dirname(os.path.abspath(save_path)), exist_ok=True)
        with open(save_path, "w", encoding="utf-8") as f:
            json.dump(self._doc, f, indent=2)
        self._doc_path = save_path
        self._modified = False
        return save_path

    def load(self, path: str) -> dict:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        self.set_doc(data, path)
        return data

    def status(self) -> dict:
        return {
            "has_doc": self.has_doc(),
            "doc_path": self._doc_path,
            "modified": self._modified,
            "undo_levels": len(self._undo_stack),
            "redo_levels": len(self._redo_stack),
        }
