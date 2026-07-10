"""Manage persistent CLI-Anything REPL sessions."""
import json
import shutil
import shlex
import subprocess
import time
import uuid
from typing import Dict, Optional

_sessions: Dict[str, dict] = {}


def create_session(cli_name: str) -> dict:
    """Create a new persistent REPL session for a CLI-Anything harness."""
    entry = shutil.which(f"cli-anything-{cli_name}")
    if not entry:
        # Try dash variant
        entry = shutil.which(f"cli-anything-{cli_name.replace('_', '-')}")
    if not entry:
        raise RuntimeError(f"CLI '{cli_name}' is not installed.")

    session_id = str(uuid.uuid4())[:8]

    _sessions[session_id] = {
        "id": session_id,
        "cli": cli_name,
        "entry": entry,
        "created_at": time.time(),
        "commands": [],
        "active": True,
    }

    return {
        "session_id": session_id,
        "cli": cli_name,
        "status": "created",
        "note": f"Use send_command('{session_id}', 'your command') to interact",
    }


def send_command(session_id: str, command: str, timeout: int = 30) -> dict:
    """Send a command to a REPL session (runs as one-shot with project context)."""
    if session_id not in _sessions:
        raise KeyError(f"Session '{session_id}' not found. Use create_session() first.")

    session = _sessions[session_id]
    if not session.get("active"):
        raise RuntimeError(f"Session '{session_id}' is no longer active.")

    entry = session["entry"]

    parts = shlex.split(command)
    try:
        result = subprocess.run(
            [entry, "--json"] + parts,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        session["commands"].append(
            {
                "command": command,
                "return_code": result.returncode,
                "timestamp": time.time(),
            }
        )

        parsed = None
        if result.stdout.strip():
            try:
                parsed = json.loads(result.stdout.strip())
            except Exception:
                parsed = {"raw": result.stdout.strip()}

        return {
            "session_id": session_id,
            "command": command,
            "result": parsed,
            "stdout": result.stdout,
            "stderr": result.stderr,
            "return_code": result.returncode,
        }
    except subprocess.TimeoutExpired:
        return {
            "session_id": session_id,
            "command": command,
            "error": "timeout",
            "return_code": -1,
        }


def get_session_info(session_id: str) -> dict:
    """Get info about a session."""
    if session_id not in _sessions:
        raise KeyError(f"Session '{session_id}' not found.")
    session = dict(_sessions[session_id])
    session["command_count"] = len(session.get("commands", []))
    return session


def close_session(session_id: str) -> dict:
    """Close a REPL session."""
    if session_id not in _sessions:
        raise KeyError(f"Session '{session_id}' not found.")
    _sessions[session_id]["active"] = False
    return {"session_id": session_id, "status": "closed"}


def list_sessions() -> list:
    """List all sessions."""
    return [
        {
            "id": s["id"],
            "cli": s["cli"],
            "active": s["active"],
            "command_count": len(s.get("commands", [])),
            "created_at": s["created_at"],
        }
        for s in _sessions.values()
    ]


def clear_sessions() -> None:
    """Clear all sessions (for testing)."""
    _sessions.clear()
