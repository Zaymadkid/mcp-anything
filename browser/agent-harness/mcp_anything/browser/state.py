"""Browser MCP state management."""
import copy
import json
import os
from typing import Optional


class BrowserState:
    """Stateful session manager for the Browser MCP server.
    
    The browser state is a plain dict — every page, element, form, cookie,
    and network event lives here. Actual Playwright execution is separate.
    """

    def __init__(self):
        self._page: dict = {
            "current_url": "about:blank",
            "title": "",
            "history": [],
            "forward": [],
            "elements": [],
            "forms": [],
            "cookies": {},
            "local_storage": {},
            "session_storage": {},
            "network_log": [],
            "interceptors": [],
            "screenshots": [],
            "tables": {},
            "viewport": {"width": 1280, "height": 720},
        }
        self._undo_stack: list = []
        self._redo_stack: list = []
        self._session_name: Optional[str] = None

    # ── Undo / Redo ─────────────────────────────────────────────

    def snapshot(self, description: str = "") -> None:
        """Save current page state to undo stack."""
        self._undo_stack.append({
            "desc": description,
            "data": copy.deepcopy(self._page),
        })
        if len(self._undo_stack) > 50:
            self._undo_stack.pop(0)
        self._redo_stack.clear()

    def undo(self) -> str:
        if not self._undo_stack:
            raise RuntimeError("Nothing to undo")
        entry = self._undo_stack.pop()
        self._redo_stack.append({
            "desc": entry["desc"],
            "data": copy.deepcopy(self._page),
        })
        self._page = entry["data"]
        return entry["desc"]

    def redo(self) -> str:
        if not self._redo_stack:
            raise RuntimeError("Nothing to redo")
        entry = self._redo_stack.pop()
        self._undo_stack.append({
            "desc": entry["desc"],
            "data": copy.deepcopy(self._page),
        })
        self._page = entry["data"]
        return entry["desc"]

    # ── Page accessor ────────────────────────────────────────────

    @property
    def page(self) -> dict:
        """The live page state dict. Pass this to all core module functions."""
        return self._page

    def reset(self) -> None:
        """Reset to a fresh browser session."""
        self._page = {
            "current_url": "about:blank",
            "title": "",
            "history": [],
            "forward": [],
            "elements": [],
            "forms": [],
            "cookies": {},
            "local_storage": {},
            "session_storage": {},
            "network_log": [],
            "interceptors": [],
            "screenshots": [],
            "tables": {},
            "viewport": {"width": 1280, "height": 720},
        }
        self._undo_stack.clear()
        self._redo_stack.clear()

    # ── Status ───────────────────────────────────────────────────

    def status(self) -> dict:
        return {
            "current_url": self._page.get("current_url", "about:blank"),
            "title": self._page.get("title", ""),
            "session_name": self._session_name,
            "undo_levels": len(self._undo_stack),
            "redo_levels": len(self._redo_stack),
            "element_count": len(self._page.get("elements", [])),
            "form_count": len(self._page.get("forms", [])),
            "cookie_count": len(self._page.get("cookies", {})),
            "network_log_count": len(self._page.get("network_log", [])),
            "viewport": self._page.get("viewport", {"width": 1280, "height": 720}),
        }

    def export_state(self) -> dict:
        """Export the full page state (for debugging or persistence)."""
        return copy.deepcopy(self._page)

    def import_state(self, data: dict) -> None:
        """Import a previously exported page state."""
        self._page = copy.deepcopy(data)
