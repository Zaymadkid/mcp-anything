"""
OBS Studio MCP Server — Control OBS via MCP protocol.

Run:
    python -m mcp_anything.obs
    python -m mcp_anything.obs.server

Install and run via Claude Desktop or OpenCode MCP config.
"""

from fastmcp import FastMCP
from typing import Optional, Annotated
from pydantic import Field
import json

from mcp_anything.obs.state import OBSState
from mcp_anything.obs.core import scenes as scenes_mod
from mcp_anything.obs.core import sources as sources_mod
from mcp_anything.obs.core import recording as recording_mod
from mcp_anything.obs.core import streaming as streaming_mod
from mcp_anything.obs.core import filters as filters_mod

# ── Server & State ──────────────────────────────────────────────
mcp = FastMCP(
    "OBS",
    version="1.0.0",
    instructions="Control OBS Studio via MCP — manage scenes, sources, recording and streaming",
)
_state = OBSState()


def _require_session() -> dict:
    if not _state.has_session():
        raise RuntimeError("No active OBS session. Call session_init first.")
    return _state.session


# ── Session Tools ────────────────────────────────────────────────

@mcp.tool()
def session_init() -> dict:
    """Initialize a new OBS session. Creates an empty state ready for scenes."""
    data: dict = {"scenes": [], "active_scene": None, "recording": {}, "streaming": {}}
    _state.set_session(data)
    return {"initialized": True, **_state.status()}


@mcp.tool()
def session_undo() -> dict:
    """Undo the last operation."""
    desc = _state.undo()
    return {"undone": desc, **_state.status()}


@mcp.tool()
def session_redo() -> dict:
    """Redo the last undone operation."""
    desc = _state.redo()
    return {"redone": desc, **_state.status()}


@mcp.tool()
def session_status() -> dict:
    """Get current session status (initialized, modified, undo/redo levels)."""
    return _state.status()


# ── Scene Tools ──────────────────────────────────────────────────

@mcp.tool()
def scene_create(
    name: Annotated[str, Field(description="Scene name")],
) -> dict:
    """Create a new OBS scene."""
    session = _require_session()
    _state.snapshot(f"Create scene: {name}")
    return scenes_mod.create_scene(session, name)


@mcp.tool()
def scene_get(
    name: Annotated[str, Field(description="Scene name")],
) -> dict:
    """Get details of a scene by name."""
    session = _require_session()
    return scenes_mod.get_scene(session, name)


@mcp.tool()
def scene_list() -> list:
    """List all OBS scenes."""
    session = _require_session()
    return scenes_mod.list_scenes(session)


@mcp.tool()
def scene_remove(
    name: Annotated[str, Field(description="Scene name to remove")],
) -> dict:
    """Remove a scene by name."""
    session = _require_session()
    _state.snapshot(f"Remove scene: {name}")
    return scenes_mod.remove_scene(session, name)


@mcp.tool()
def scene_switch(
    name: Annotated[str, Field(description="Scene name to make active")],
) -> dict:
    """Switch the active/live scene."""
    session = _require_session()
    _state.snapshot(f"Switch scene to: {name}")
    return scenes_mod.switch_scene(session, name)


@mcp.tool()
def scene_active() -> dict:
    """Get the currently active scene name."""
    session = _require_session()
    active = scenes_mod.get_active_scene(session)
    return {"active_scene": active}


@mcp.tool()
def scene_rename(
    old_name: Annotated[str, Field(description="Current scene name")],
    new_name: Annotated[str, Field(description="New scene name")],
) -> dict:
    """Rename a scene."""
    session = _require_session()
    _state.snapshot(f"Rename scene: {old_name} -> {new_name}")
    return scenes_mod.rename_scene(session, old_name, new_name)


@mcp.tool()
def scene_duplicate(
    name: Annotated[str, Field(description="Scene to duplicate")],
    new_name: Annotated[str, Field(description="Name for the duplicate")],
) -> dict:
    """Duplicate a scene with all its sources."""
    session = _require_session()
    _state.snapshot(f"Duplicate scene: {name}")
    return scenes_mod.duplicate_scene(session, name, new_name)


# ── Source Tools ─────────────────────────────────────────────────

@mcp.tool()
def source_add(
    scene_name: Annotated[str, Field(description="Scene to add source to")],
    source_type: Annotated[str, Field(description="Source type: video_capture, audio_capture, display_capture, image, browser, media_source, text, color_source, game_capture, window_capture")],
    name: Annotated[str, Field(description="Source name")],
) -> dict:
    """Add a source to a scene."""
    session = _require_session()
    _state.snapshot(f"Add source: {name}")
    return sources_mod.add_source(session, scene_name, source_type, name)


@mcp.tool()
def source_remove(
    scene_name: Annotated[str, Field(description="Scene name")],
    source_name: Annotated[str, Field(description="Source name to remove")],
) -> dict:
    """Remove a source from a scene."""
    session = _require_session()
    _state.snapshot(f"Remove source: {source_name}")
    return sources_mod.remove_source(session, scene_name, source_name)


@mcp.tool()
def source_get(
    scene_name: Annotated[str, Field(description="Scene name")],
    source_name: Annotated[str, Field(description="Source name")],
) -> dict:
    """Get details of a specific source."""
    session = _require_session()
    return sources_mod.get_source(session, scene_name, source_name)


@mcp.tool()
def source_list(
    scene_name: Annotated[str, Field(description="Scene name")],
) -> list:
    """List all sources in a scene."""
    session = _require_session()
    return sources_mod.list_sources(session, scene_name)


@mcp.tool()
def source_set_visibility(
    scene_name: Annotated[str, Field(description="Scene name")],
    source_name: Annotated[str, Field(description="Source name")],
    visible: Annotated[bool, Field(description="True to show, False to hide")],
) -> dict:
    """Show or hide a source."""
    session = _require_session()
    _state.snapshot(f"Set visibility: {source_name}")
    return sources_mod.set_source_visibility(session, scene_name, source_name, visible)


@mcp.tool()
def source_set_position(
    scene_name: Annotated[str, Field(description="Scene name")],
    source_name: Annotated[str, Field(description="Source name")],
    x: Annotated[int, Field(description="X position in pixels")],
    y: Annotated[int, Field(description="Y position in pixels")],
) -> dict:
    """Set source position on canvas."""
    session = _require_session()
    _state.snapshot(f"Set position: {source_name}")
    return sources_mod.set_source_position(session, scene_name, source_name, x, y)


@mcp.tool()
def source_set_size(
    scene_name: Annotated[str, Field(description="Scene name")],
    source_name: Annotated[str, Field(description="Source name")],
    width: Annotated[int, Field(description="Width in pixels", ge=1)],
    height: Annotated[int, Field(description="Height in pixels", ge=1)],
) -> dict:
    """Set source size on canvas."""
    session = _require_session()
    _state.snapshot(f"Set size: {source_name}")
    return sources_mod.set_source_size(session, scene_name, source_name, width, height)


@mcp.tool()
def source_mute(
    scene_name: Annotated[str, Field(description="Scene name")],
    source_name: Annotated[str, Field(description="Source name")],
    muted: Annotated[bool, Field(description="True to mute, False to unmute")] = True,
) -> dict:
    """Mute or unmute a source."""
    session = _require_session()
    _state.snapshot(f"Mute source: {source_name}")
    return sources_mod.mute_source(session, scene_name, source_name, muted)


@mcp.tool()
def source_configure(
    scene_name: Annotated[str, Field(description="Scene name")],
    source_name: Annotated[str, Field(description="Source name")],
    settings: Annotated[str, Field(description="Settings as JSON string")],
) -> dict:
    """Update source settings."""
    session = _require_session()
    _state.snapshot(f"Configure source: {source_name}")
    s = json.loads(settings)
    return sources_mod.configure_source(session, scene_name, source_name, s)


# ── Recording Tools ──────────────────────────────────────────────

@mcp.tool()
def recording_start(
    output_path: Annotated[Optional[str], Field(description="Output file path (e.g. /tmp/stream.mkv)")] = None,
) -> dict:
    """Start recording."""
    session = _require_session()
    _state.snapshot("Start recording")
    return recording_mod.start_recording(session, output_path)


@mcp.tool()
def recording_stop() -> dict:
    """Stop the current recording."""
    session = _require_session()
    _state.snapshot("Stop recording")
    return recording_mod.stop_recording(session)


@mcp.tool()
def recording_pause() -> dict:
    """Pause the current recording."""
    session = _require_session()
    return recording_mod.pause_recording(session)


@mcp.tool()
def recording_resume() -> dict:
    """Resume a paused recording."""
    session = _require_session()
    return recording_mod.resume_recording(session)


@mcp.tool()
def recording_status() -> dict:
    """Get current recording status."""
    session = _require_session()
    return recording_mod.get_recording_status(session)


@mcp.tool()
def recording_set_output(
    output_path: Annotated[str, Field(description="Output file path")],
    fmt: Annotated[str, Field(description="File format: mkv, mp4, flv, ts, mov, avi")] = "mkv",
) -> dict:
    """Configure recording output path and format."""
    session = _require_session()
    _state.snapshot("Set recording output")
    return recording_mod.set_recording_output(session, output_path, fmt)


# ── Streaming Tools ──────────────────────────────────────────────

@mcp.tool()
def stream_configure(
    service: Annotated[str, Field(description="Stream service: twitch, youtube, facebook, twitter, kick, custom")],
    server: Annotated[str, Field(description="RTMP server URL (optional)")] = "",
    key: Annotated[str, Field(description="Stream key (will be masked)")] = "",
) -> dict:
    """Configure streaming service and credentials."""
    session = _require_session()
    _state.snapshot(f"Configure stream: {service}")
    return streaming_mod.configure_stream(session, service, server, key)


@mcp.tool()
def stream_start() -> dict:
    """Start streaming (requires stream_configure first)."""
    session = _require_session()
    _state.snapshot("Start streaming")
    return streaming_mod.start_streaming(session)


@mcp.tool()
def stream_stop() -> dict:
    """Stop the current stream."""
    session = _require_session()
    _state.snapshot("Stop streaming")
    return streaming_mod.stop_streaming(session)


@mcp.tool()
def stream_status() -> dict:
    """Get current streaming status."""
    session = _require_session()
    return streaming_mod.get_streaming_status(session)


@mcp.tool()
def stream_list_services() -> list:
    """List supported streaming services."""
    return streaming_mod.list_services()


# ── Filter Tools ─────────────────────────────────────────────────

@mcp.tool()
def filter_add(
    scene_name: Annotated[str, Field(description="Scene name")],
    source_name: Annotated[str, Field(description="Source name")],
    filter_type: Annotated[str, Field(description="Filter type: color_correction, crop, gain, noise_suppression, noise_gate, compressor, limiter, expander, scroll, color_grade, lut, sharpness")],
    filter_name: Annotated[str, Field(description="Filter name")],
) -> dict:
    """Add a filter to a source."""
    session = _require_session()
    _state.snapshot(f"Add filter: {filter_name}")
    return filters_mod.add_filter(session, scene_name, source_name, filter_type, filter_name)


@mcp.tool()
def filter_remove(
    scene_name: Annotated[str, Field(description="Scene name")],
    source_name: Annotated[str, Field(description="Source name")],
    filter_name: Annotated[str, Field(description="Filter name to remove")],
) -> dict:
    """Remove a filter from a source."""
    session = _require_session()
    _state.snapshot(f"Remove filter: {filter_name}")
    return filters_mod.remove_filter(session, scene_name, source_name, filter_name)


@mcp.tool()
def filter_list_types() -> list:
    """List all available filter types."""
    return filters_mod.list_filter_types()


# ── Resources ────────────────────────────────────────────────────

@mcp.resource("obs://scenes/list")
def resource_scenes() -> str:
    """All OBS scenes as JSON."""
    if not _state.has_session():
        return json.dumps([])
    return json.dumps(scenes_mod.list_scenes(_state.session), indent=2)


@mcp.resource("obs://recording/status")
def resource_recording() -> str:
    """Current recording status as JSON."""
    if not _state.has_session():
        return json.dumps({"active": False})
    return json.dumps(recording_mod.get_recording_status(_state.session), indent=2)


@mcp.resource("obs://streaming/status")
def resource_streaming() -> str:
    """Current streaming status as JSON."""
    if not _state.has_session():
        return json.dumps({"active": False})
    return json.dumps(streaming_mod.get_streaming_status(_state.session), indent=2)


# ── Prompts ──────────────────────────────────────────────────────

@mcp.prompt()
def streaming_workflow(service: str = "twitch", stream_key: str = "live_xxx") -> str:
    """Guide the agent through a complete OBS streaming workflow."""
    return f"""You are controlling OBS Studio via MCP tools. Complete this streaming workflow:

1. Initialize session: session_init()
2. Create scenes: scene_create(name="Main"), scene_create(name="BRB")
3. Add display capture: source_add(scene_name="Main", source_type="display_capture", name="Screen")
4. Add microphone: source_add(scene_name="Main", source_type="audio_capture", name="Mic")
5. Configure stream: stream_configure(service="{service}", key="{stream_key}")
6. Start streaming: stream_start()
7. Check status: stream_status()
8. When done: stream_stop()

Available tools: session_init, session_undo, session_redo, session_status,
scene_create, scene_get, scene_list, scene_remove, scene_switch, scene_active,
scene_rename, scene_duplicate, source_add, source_remove, source_get, source_list,
source_set_visibility, source_set_position, source_set_size, source_mute, source_configure,
recording_start, recording_stop, recording_pause, recording_resume, recording_status,
recording_set_output, stream_configure, stream_start, stream_stop, stream_status,
stream_list_services, filter_add, filter_remove, filter_list_types
"""


# ── Entry Point ──────────────────────────────────────────────────
if __name__ == "__main__":
    mcp.run()
