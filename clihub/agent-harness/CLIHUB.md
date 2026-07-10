# CLI-Hub: MCP-Anything SOP

## Architecture

CLI-Hub bridges the entire [CLI-Anything](https://clianything.cc) ecosystem into MCP.  
CLI-Anything has 50+ harnesses for popular applications (Blender, GIMP, Audacity,
LibreOffice, Ollama, ComfyUI, and more). Each harness exposes a consistent CLI interface
with `--json` output for machine-readable results.

This MCP server lets agents:
1. **Browse** the live CLI-Anything registry from GitHub
2. **Install** any CLI-Anything harness via pip
3. **Run** any installed harness via subprocess, returning structured JSON
4. **Manage** persistent REPL sessions for stateful workflows

## Tool Groups

| Group | Tools |
|-------|-------|
| Registry | `cli_list`, `cli_search`, `cli_info`, `cli_categories`, `cli_by_category`, `cli_registry_stats` |
| Install | `cli_install`, `cli_uninstall`, `cli_list_installed`, `cli_is_installed` |
| Run | `cli_run`, `cli_help`, `cli_command_help` |
| Sessions | `session_create`, `session_send`, `session_info`, `session_close`, `session_list` |

## Resources

- `clihub://registry/all` — Full CLI-Anything registry JSON
- `clihub://registry/stats` — Registry statistics (total, by category)
- `clihub://installed/all` — Currently installed harnesses

## Prompts

- `discover_and_use_cli(task)` — Step-by-step guide for any task
- `blender_via_cli()` — Blender workflow through CLI-Anything
- `workflow_image_editing()` — GIMP/Inkscape/Darktable workflows
- `workflow_ai_tools()` — Ollama/ComfyUI/Bark workflows

## Usage Pattern

```python
# 1. Find the right tool
cli_search("image editor")   # → [gimp, krita, inkscape, ...]

# 2. Get details
cli_info("gimp")             # → {name, description, install_cmd, entry_point, ...}

# 3. Install
cli_install("gimp")          # → {status: "installed", entry_point: "cli-anything-gimp"}

# 4. Explore commands
cli_help("gimp")             # → full --help output
cli_command_help("gimp", "layer") # → help for the 'layer' subcommand

# 5. Run commands
cli_run("gimp", "project new --width 1920 --height 1080")
cli_run("gimp", "layer add --name Background")
cli_run("gimp", "image export --path /tmp/output.png")
```

## Session Management

For stateful workflows that need context across multiple commands:

```python
s = session_create("gimp")               # creates a session
session_send(s["session_id"], "project new --width 800 --height 600")
session_send(s["session_id"], "layer add --name BG")
session_close(s["session_id"])
```

## CLI-Anything Categories

| Category | Examples |
|----------|---------|
| 3d       | blender, freecad |
| image    | gimp, krita, inkscape, darktable |
| audio    | audacity, ardour |
| video    | kdenlive, shotcut, obs |
| office   | libreoffice, zotero |
| ai       | ollama, comfyui, bark, whisper |
| devops   | pm2, jumpserver, portainer |
| web      | browser, exa, firecrawl |
| dev      | code, cursor, zed |

## Installation

```bash
cd clihub/agent-harness
pip install -e .
python -m mcp_anything.clihub  # starts stdio MCP server
```

## Running Tests

```bash
cd clihub/agent-harness
pytest mcp_anything/clihub/tests/ -v
```
