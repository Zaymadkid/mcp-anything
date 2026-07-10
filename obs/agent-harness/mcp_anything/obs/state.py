"""OBS Studio MCP state management."""
import copy
import json
import os
from typing import Optional


class OBSState:
    """Stateful session manager for the OBS Studio MCP server."""

    def __init__(self):
        self._session: dict = {}
        self._session_path: Optional[str] = None
        self._undo_stack: list = []
        self._redo_stack: list = []
        self._modified: bool = False

    def snapshot(self, description: str = "") -> None:
        self._undo_stack.append({"desc": description, "data": copy.deepcopy(self._session)})
        if len(self._undo_stack) > 50:
            self._undo_stack.pop(0)
        self._redo_stack.clear()
        self._modified = True

    def undo(self) -> str:
        if not self._undo_stack:
            raise RuntimeError("Nothing to undo")
        entry = self._undo_stack.pop()
        self._redo_stack.append({"desc": entry["desc"], "data": copy.deepcopy(self._session)})
        self._session = entry["data"]
        return entry["desc"]

    def redo(self) -> str:
        if not self._redo_stack:
            raise RuntimeError("Nothing to redo")
        entry = self._redo_stack.pop()
        self._undo_stack.append({"desc": entry["desc"], "data": copy.deepcopy(self._session)})
        self._session = entry["data"]
        return entry["desc"]

    @property
    def session(self) -> dict:
        return self._session

    def has_session(self) -> bool:
        return bool(self._session)

    def set_session(self, data: dict, path: Optional[str] = None):
        self._session = data
        self._session_path = path
        self._modified = False

    def save(self, path: Optional[str] = None) -> str:
        save_path = path or self._session_path
        if not save_path:
            raise RuntimeError("No save path specified")
        os.makedirs(os.path.dirname(os.path.abspath(save_path)), exist_ok=True)
        with open(save_path, "w", encoding="utf-8") as f:
            json.dump(self._session, f, indent=2)
        self._session_path = save_path
        self._modified = False
        return save_path

    def load(self, path: str) -> dict:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        self.set_session(data, path)
        return data

    def status(self) -> dict:
        return {
            "has_session": self.has_session(),
            "session_path": self._session_path,
            "modified": self._modified,
            "undo_levels": len(self._undo_stack),
            "redo_levels": len(self._redo_stack),
        }
