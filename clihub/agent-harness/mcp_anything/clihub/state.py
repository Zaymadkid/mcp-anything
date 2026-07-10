"""CLI-Hub state management — tracks active sessions and registry cache."""
import time
from typing import Dict, Optional


class CLIHubState:
    """Stateful session/registry manager for the CLI-Hub MCP server."""

    def __init__(self) -> None:
        self._sessions: Dict[str, dict] = {}
        self._registry_cache: Optional[dict] = None
        self._registry_fetched_at: Optional[float] = None
        self._registry_ttl: int = 3600  # 1 hour

    # ── Registry cache ──────────────────────────────────────────

    def set_registry_cache(self, data: dict) -> None:
        self._registry_cache = data
        self._registry_fetched_at = time.time()

    def get_registry_cache(self) -> Optional[dict]:
        if self._registry_cache is None or self._registry_fetched_at is None:
            return None
        if time.time() - self._registry_fetched_at > self._registry_ttl:
            return None
        return self._registry_cache

    def clear_registry_cache(self) -> None:
        self._registry_cache = None
        self._registry_fetched_at = None

    # ── Session tracking ────────────────────────────────────────

    def add_session(self, session_id: str, cli_name: str) -> None:
        self._sessions[session_id] = {
            "id": session_id,
            "cli": cli_name,
            "created_at": time.time(),
            "active": True,
            "command_count": 0,
        }

    def mark_session_active(self, session_id: str, active: bool) -> None:
        if session_id in self._sessions:
            self._sessions[session_id]["active"] = active

    def increment_command_count(self, session_id: str) -> None:
        if session_id in self._sessions:
            self._sessions[session_id]["command_count"] += 1

    def get_session(self, session_id: str) -> Optional[dict]:
        return self._sessions.get(session_id)

    def list_sessions(self) -> list:
        return list(self._sessions.values())

    def session_count(self) -> int:
        return len(self._sessions)

    def active_session_count(self) -> int:
        return sum(1 for s in self._sessions.values() if s.get("active"))

    def status(self) -> dict:
        return {
            "session_count": self.session_count(),
            "active_sessions": self.active_session_count(),
            "registry_cached": self._registry_cache is not None,
            "registry_age_seconds": (
                round(time.time() - self._registry_fetched_at, 1)
                if self._registry_fetched_at
                else None
            ),
        }
