"""Godot MCP state management."""
import copy, json, os
from typing import Optional

class GodotState:
    def __init__(self):
        self._project: dict = {}
        self._project_path: Optional[str] = None
        self._active_scene_index: int = 0
        self._undo_stack: list = []
        self._redo_stack: list = []
        self._modified: bool = False

    def snapshot(self, description: str = "") -> None:
        self._undo_stack.append({"desc": description, "data": copy.deepcopy(self._project)})
        if len(self._undo_stack) > 50:
            self._undo_stack.pop(0)
        self._redo_stack.clear()
        self._modified = True

    def undo(self) -> str:
        if not self._undo_stack:
            raise RuntimeError("Nothing to undo")
        entry = self._undo_stack.pop()
        self._redo_stack.append({"desc": entry["desc"], "data": copy.deepcopy(self._project)})
        self._project = entry["data"]
        return entry["desc"]

    def redo(self) -> str:
        if not self._redo_stack:
            raise RuntimeError("Nothing to redo")
        entry = self._redo_stack.pop()
        self._undo_stack.append({"desc": entry["desc"], "data": copy.deepcopy(self._project)})
        self._project = entry["data"]
        return entry["desc"]

    @property
    def project(self) -> dict:
        return self._project

    def has_project(self) -> bool:
        return bool(self._project)

    def set_project(self, data: dict, path: Optional[str] = None):
        self._project = data
        self._project_path = path
        self._modified = False

    def active_scene(self) -> Optional[dict]:
        scenes = self._project.get("scenes", [])
        if not scenes:
            return None
        idx = min(self._active_scene_index, len(scenes) - 1)
        return scenes[idx]

    def set_active_scene(self, index: int):
        self._active_scene_index = index

    def save(self, path: Optional[str] = None) -> str:
        save_path = path or self._project_path
        if not save_path:
            raise RuntimeError("No save path")
        os.makedirs(os.path.dirname(os.path.abspath(save_path)), exist_ok=True)
        with open(save_path, "w") as f:
            json.dump(self._project, f, indent=2)
        self._project_path = save_path
        self._modified = False
        return save_path

    def status(self) -> dict:
        return {
            "has_project": self.has_project(),
            "project_path": self._project_path,
            "modified": self._modified,
            "undo_levels": len(self._undo_stack),
            "redo_levels": len(self._redo_stack),
            "active_scene": self._active_scene_index,
        }
