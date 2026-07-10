"""Base state management for MCP-Anything harnesses."""
import copy
import json
import os
from typing import Any, Optional

class MCPState:
    """
    Stateful session manager for MCP server harnesses.
    
    Provides:
    - Project data storage (dict-based)
    - 50-level undo/redo with deep-copy snapshots  
    - Project file persistence (JSON)
    - Modified tracking
    """
    def __init__(self):
        self._project: dict = {}
        self._project_path: Optional[str] = None
        self._undo_stack: list[dict] = []
        self._redo_stack: list[dict] = []
        self._modified: bool = False

    def snapshot(self, description: str = "") -> None:
        """Take a snapshot before a mutating operation."""
        self._undo_stack.append({
            "desc": description,
            "data": copy.deepcopy(self._project),
        })
        if len(self._undo_stack) > 50:
            self._undo_stack.pop(0)
        self._redo_stack.clear()
        self._modified = True

    def undo(self) -> str:
        """Undo the last operation. Returns description."""
        if not self._undo_stack:
            raise RuntimeError("Nothing to undo")
        entry = self._undo_stack.pop()
        self._redo_stack.append({
            "desc": entry["desc"],
            "data": copy.deepcopy(self._project),
        })
        self._project = entry["data"]
        return entry["desc"]

    def redo(self) -> str:
        """Redo the last undone operation. Returns description."""
        if not self._redo_stack:
            raise RuntimeError("Nothing to redo")
        entry = self._redo_stack.pop()
        self._undo_stack.append({
            "desc": entry["desc"],
            "data": copy.deepcopy(self._project),
        })
        self._project = entry["data"]
        return entry["desc"]

    def list_history(self) -> list[dict]:
        """Return the undo history."""
        return [{"index": i, "desc": e["desc"]} for i, e in enumerate(self._undo_stack)]

    @property
    def project(self) -> dict:
        return self._project

    @property
    def project_path(self) -> Optional[str]:
        return self._project_path

    @property
    def modified(self) -> bool:
        return self._modified

    def has_project(self) -> bool:
        return bool(self._project)

    def set_project(self, data: dict, path: Optional[str] = None) -> None:
        """Set the active project data."""
        self._project = data
        self._project_path = path
        self._modified = False

    def save(self, path: Optional[str] = None) -> str:
        """Save project to JSON file."""
        save_path = path or self._project_path
        if not save_path:
            raise RuntimeError("No save path specified")
        os.makedirs(os.path.dirname(os.path.abspath(save_path)), exist_ok=True)
        with open(save_path, "w", encoding="utf-8") as f:
            json.dump(self._project, f, indent=2, default=str)
        self._project_path = save_path
        self._modified = False
        return save_path

    def load(self, path: str) -> dict:
        """Load project from JSON file."""
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        self.set_project(data, path)
        return data

    def status(self) -> dict:
        """Return session status dict."""
        return {
            "has_project": self.has_project(),
            "project_path": self._project_path,
            "modified": self._modified,
            "undo_levels": len(self._undo_stack),
            "redo_levels": len(self._redo_stack),
        }
