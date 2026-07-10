"""Blender session / undo-redo helpers (thin wrappers around BlenderState)."""
from mcp_anything.blender.state import BlenderState


def undo(state: BlenderState) -> dict:
    desc = state.undo()
    return {"undone": desc, **state.status()}


def redo(state: BlenderState) -> dict:
    desc = state.redo()
    return {"redone": desc, **state.status()}


def status(state: BlenderState) -> dict:
    return state.status()


# ── Convenience aliases ─────────────────────────────────────────

def get_status(state: BlenderState) -> dict:
    """Alias for status — returns session status dict."""
    return state.status()


def list_history(state: BlenderState) -> list:
    """Return the undo stack as an indexed list of descriptions."""
    return [
        {"index": i, "desc": e["desc"]}
        for i, e in enumerate(state._undo_stack)
    ]
