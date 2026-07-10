# MCP-Anything OBS Studio Skill

## Purpose

Control OBS Studio scenes, sources, recording, and streaming via MCP tools.
All state is dict-based; no actual OBS installation is required.

## Quick Start

```bash
cd obs/agent-harness
pip install -e .
python -m mcp_anything.obs    # starts the stdio MCP server
```

## Architecture

State flows through a single `dict` object managed by `OBSState`:
- `scenes` — list of named scene dicts, each with `sources` and `filters`
- `active_scene` — name of the currently live scene
- `recording` — dict with `active`, `paused`, `output_path`, `format`
- `streaming` — dict with `active`, `service`, `started_at`
- `stream_config` — dict with `service`, `server`, `key`

Undo/redo stacks let you revert any mutation.

## Workflow

```
session_init()                            # initialize empty state
scene_create(name="Main")                 # create scenes
source_add(scene_name="Main",             # add sources
           source_type="display_capture",
           name="Screen")
stream_configure(service="twitch",        # configure streaming
                 key="live_xxx")
stream_start()                            # go live
recording_start(output_path="/tmp/s.mkv") # also record locally
scene_switch(name="BRB")                  # switch scenes
stream_stop()                             # end stream
recording_stop()
```

## Tool Reference

| Group | Tools |
|-------|-------|
| Session | `session_init`, `session_undo`, `session_redo`, `session_status` |
| Scenes | `scene_create`, `scene_get`, `scene_list`, `scene_remove`, `scene_switch`, `scene_active`, `scene_rename`, `scene_duplicate` |
| Sources | `source_add`, `source_remove`, `source_get`, `source_list`, `source_set_visibility`, `source_set_position`, `source_set_size`, `source_mute`, `source_configure` |
| Recording | `recording_start`, `recording_stop`, `recording_pause`, `recording_resume`, `recording_status`, `recording_set_output` |
| Streaming | `stream_configure`, `stream_start`, `stream_stop`, `stream_status`, `stream_list_services` |
| Filters | `filter_add`, `filter_remove`, `filter_list_types` |

## Source Types

`video_capture` · `audio_capture` · `display_capture` · `image` · `browser`
`media_source` · `text` · `color_source` · `game_capture` · `window_capture`

## Filter Types

`color_correction` · `crop` · `gain` · `noise_suppression` · `noise_gate`
`compressor` · `limiter` · `expander` · `scroll` · `color_grade` · `lut` · `sharpness`

## Stream Services

`twitch` · `youtube` · `facebook` · `twitter` · `kick` · `custom`

## Recording Formats

`mkv` · `mp4` · `flv` · `ts` · `mov` · `avi`

## Rules

1. Always call `session_init()` before any other tool.
2. Create at least one scene before adding sources.
3. Call `stream_configure()` before `stream_start()`.
4. Use `session_undo()` to roll back unwanted changes.
5. Stream key values are masked (`***`) in state for security.
