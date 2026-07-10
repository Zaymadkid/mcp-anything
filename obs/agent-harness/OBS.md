# OBS Studio: MCP-Anything SOP

## Architecture

OBS Studio is a free, open-source streaming and recording application. This MCP harness
controls it via a simulated dict-based state model — no actual OBS installation required.

## State Model

Session state is stored in a JSON dict:
- `scenes`: list of scene objects, each with name, sources, and filters
- `active_scene`: name of the currently active/live scene
- `recording`: recording state (active, paused, path, format)
- `streaming`: streaming state (active, service, config)
- `stream_config`: stream service configuration

## Tool Groups

| Group | Tools |
|-------|-------|
| Scenes | scene_create, scene_get, scene_list, scene_remove, scene_switch, scene_rename, scene_duplicate, scene_active |
| Sources | source_add, source_remove, source_get, source_list, source_set_visibility, source_set_position, source_set_size, source_mute, source_configure |
| Recording | recording_start, recording_stop, recording_pause, recording_resume, recording_status, recording_set_output |
| Streaming | stream_configure, stream_start, stream_stop, stream_status, stream_list_services |
| Filters | filter_add, filter_remove, filter_list_types |
| Session | session_undo, session_redo, session_status |

## Source Types

`video_capture`, `audio_capture`, `display_capture`, `image`, `browser`,
`media_source`, `text`, `color_source`, `game_capture`, `window_capture`

## Filter Types

`color_correction`, `crop`, `gain`, `noise_suppression`, `noise_gate`,
`compressor`, `limiter`, `expander`, `scroll`, `color_grade`, `lut`, `sharpness`

## Stream Services

`twitch`, `youtube`, `facebook`, `twitter`, `kick`, `custom`

## Installation

```bash
cd obs/agent-harness
pip install -e .
python -m mcp_anything.obs  # starts stdio MCP server
```

## Example Workflow

```python
# 1. Create scenes
scene_create(name="Main")
scene_create(name="BRB")

# 2. Add sources to Main scene
source_add(scene_name="Main", source_type="display_capture", name="Screen")
source_add(scene_name="Main", source_type="audio_capture", name="Microphone")

# 3. Configure streaming
stream_configure(service="twitch", key="live_abc123")
stream_start()

# 4. Record locally too
recording_start(output_path="/tmp/session.mkv")

# 5. Switch scenes
scene_switch(name="BRB")
```
